#!/usr/bin/env python3
"""Backfills the Museum Safe's signer history on Ethereum mainnet and reads each signer's 6529-chain identity.

Reads only, through the repository's pinned fetch policy (scripts/safe_fetch.py). Writes safe-signers.json and
manifest.json into the folder given as the first argument, for example
evidence/museum-safe-signers-2026-12-06.

It reads the Safe's SafeSetup, AddedOwner, RemovedOwner and ChangedThreshold events since its creation
transaction, in block windows, from rpc1.6529.io; replays them into owner sets; reads getOwners(), getThreshold()
and nonce() at the observed block and checks that the replay matches them; then reads gateway.6529.io's identity
for each address that was ever an owner. --block reads at a given block instead of the latest one, so a past
snapshot's owners, threshold, nonce and changes can be read again.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from safe_fetch import FetchPolicyError, SafeHTTPSFetcher

RPC = "https://rpc1.6529.io"
GATEWAY = "https://gateway.6529.io/v1/identities/by-wallet/"
SAFE = "0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c"
SAFE_VERSION = "1.4.1"
CREATION_TX = "0x786dcdc63c88ce3ebd96701f24a6ed46a65e177492593ecf0b07c79dba729da2"
TOPICS = {
    "0x141df868a6331af528e38c83b7aa03edc19be66e37ae67f9285bf4f8e3c6a1a8": "SafeSetup",
    "0x9465fa0c962cc76958e6373a993326400c1c94f8be2fe3a952adfa7f60b2ea26": "AddedOwner",
    "0xf8d49fc529812e9a7c5c50e69c20f0dccc0db8fa95c98bc58cc9a4f1c1299eaf": "RemovedOwner",
    "0x610f7ff2b304ae8903c3de74c60c6ab1f7d6226b3f52c5161905bb5ad4039c93": "ChangedThreshold",
}
USER_AGENT = "6529-network-museum-records/1.0"
IDENTITY_FIELDS = ("handle", "kind", "primary", "anchor", "founder", "createdHeight")


class AcquireError(RuntimeError):
    pass


def utc(seconds: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(seconds))


def fetch_json(fetcher: SafeHTTPSFetcher, url: str, body: bytes | None = None) -> Any:
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    result = fetcher.fetch(
        url,
        method="POST" if body is not None else "GET",
        body=body,
        headers=headers,
        expires_at=datetime.now(UTC) + timedelta(seconds=60),
    )
    if result.observation.status == 404 and body is None:
        return None
    if result.observation.status != 200:
        raise AcquireError(f"HTTP status {result.observation.status} from {url}")
    return json.loads(result.body.decode("utf-8"))


def rpc(fetcher: SafeHTTPSFetcher, method: str, params: list[Any], tries: int = 5) -> Any:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for attempt in range(tries):
        try:
            reply = fetch_json(fetcher, RPC, body)
            if not isinstance(reply, dict) or ("result" not in reply and "error" not in reply):
                raise AcquireError(f"{method}: malformed JSON-RPC reply")
            if "error" in reply:
                raise AcquireError(f"{method}: {reply['error']}")
            return reply["result"]
        except (AcquireError, FetchPolicyError, OSError, ValueError):
            if attempt == tries - 1:
                raise
            time.sleep(2 + 3 * attempt)
    raise AcquireError(f"{method}: no reply")


def word(hexdata: str, i: int) -> str:
    return hexdata[2 + 64 * i: 2 + 64 * (i + 1)]


def addr(w: str) -> str:
    return "0x" + w[-40:]


def block_time(fetcher: SafeHTTPSFetcher, cache: dict[int, int], number: int) -> int:
    if number not in cache:
        cache[number] = int(rpc(fetcher, "eth_getBlockByNumber", [hex(number), False])["timestamp"], 16)
    return cache[number]


def read_events(fetcher: SafeHTTPSFetcher, start: int, end: int, times: dict[int, int]) -> list[dict[str, Any]]:
    logs: list[dict[str, Any]] = []
    window, b = 50_000, start
    while b <= end:
        e = min(b + window - 1, end)
        try:
            got = rpc(fetcher, "eth_getLogs", [{"address": SAFE, "fromBlock": hex(b), "toBlock": hex(e),
                                                 "topics": [list(TOPICS)]}], tries=2)
        except (AcquireError, FetchPolicyError, OSError, ValueError):
            if window > 2_000:
                window //= 2
                continue
            raise
        logs += got
        b = e + 1
    events = []
    for lg in sorted(logs, key=lambda x: (int(x["blockNumber"], 16), int(x["logIndex"], 16))):
        number = int(lg["blockNumber"], 16)
        name = TOPICS[lg["topics"][0]]
        ev: dict[str, Any] = {"event": name, "block": number, "time": utc(block_time(fetcher, times, number)),
                              "transaction": lg["transactionHash"], "log_index": int(lg["logIndex"], 16)}
        data = lg["data"]
        if name == "SafeSetup":
            # data: owners offset, threshold, initializer, fallbackHandler; the owners array at the offset
            offset = int(word(data, 0), 16) // 32
            count = int(word(data, offset), 16)
            ev["owners"] = [addr(word(data, offset + 1 + k)) for k in range(count)]
            ev["threshold"] = int(word(data, 1), 16)
        elif name in ("AddedOwner", "RemovedOwner"):
            ev["owner"] = addr(lg["topics"][1]) if len(lg["topics"]) > 1 else addr(word(data, 0))
        else:
            ev["threshold"] = int(word(data, 0), 16)
        events.append(ev)
    return events


def replay(events: list[dict[str, Any]]) -> tuple[list[str], int | None, list[dict[str, Any]]]:
    owners: list[str] = []
    threshold: int | None = None
    changes = []
    for ev in events:
        if ev["event"] == "SafeSetup":
            owners, threshold = list(ev["owners"]), ev["threshold"]
        elif ev["event"] == "AddedOwner":
            owners.append(ev["owner"])
        elif ev["event"] == "RemovedOwner":
            owners = [o for o in owners if o.lower() != ev["owner"].lower()]
        else:
            threshold = ev["threshold"]
        changes.append({**ev, "owners_after": list(owners), "threshold_after": threshold})
    return owners, threshold, changes


def identity(fetcher: SafeHTTPSFetcher, address: str) -> dict[str, Any] | None:
    reply = fetch_json(fetcher, GATEWAY + address)
    data = (reply or {}).get("data") or {}
    return {k: data.get(k) for k in IDENTITY_FIELDS} if data else None


def acquire(fetcher: SafeHTTPSFetcher, at_block: int | None) -> dict[str, Any]:
    times: dict[int, int] = {}
    start = int(rpc(fetcher, "eth_getTransactionReceipt", [CREATION_TX])["blockNumber"], 16)
    observed = at_block if at_block is not None else int(rpc(fetcher, "eth_blockNumber", []), 16)
    if observed < start:
        raise AcquireError(f"block {observed} is before the Safe's creation at block {start}")
    events = read_events(fetcher, start, observed, times)
    owners, threshold, changes = replay(events)
    tag = hex(observed)
    got = rpc(fetcher, "eth_call", [{"to": SAFE, "data": "0xa0e67e2b"}, tag])  # getOwners()
    chain_owners = [addr(word(got, 2 + k)) for k in range(int(word(got, 1), 16))]
    chain_threshold = int(rpc(fetcher, "eth_call", [{"to": SAFE, "data": "0xe75235b8"}, tag]), 16)  # getThreshold()
    nonce = int(rpc(fetcher, "eth_call", [{"to": SAFE, "data": "0xaffed0e0"}, tag]), 16)  # nonce()
    replay_ok = (sorted(o.lower() for o in owners) == sorted(o.lower() for o in chain_owners)
                 and threshold == chain_threshold)
    ever = sorted({o.lower() for c in changes for o in c["owners_after"]} | {o.lower() for o in chain_owners}
                  | {c["owner"].lower() for c in changes if "owner" in c})
    identities = {a: identity(fetcher, a) for a in ever}
    last = changes[-1] if changes else None
    return {
        "record_type": "MUSEUM_SAFE_SIGNERS_OBSERVATION",
        "safe": {
            "address": SAFE,
            "caip10": f"eip155:1:{SAFE}",
            "version": SAFE_VERSION,
            "creation": {"transaction": CREATION_TX, "block": start, "time": utc(block_time(fetcher, times, start))},
        },
        "observed_at": utc(block_time(fetcher, times, observed)),
        "observed_block": observed,
        "nonce": nonce,
        "threshold": chain_threshold,
        "owners": chain_owners,
        "last_change": ({"block": last["block"], "time": last["time"], "transaction": last["transaction"]}
                        if last else None),
        "changes": changes,
        "replay_matches_chain": replay_ok,
        "identities": identities,
        "identities_read_at": utc(int(time.time())),
        "method": {
            "script": "scripts/acquire_museum_safe_signers.py",
            "events": list(TOPICS.values()),
            "chain_source": "Ethereum mainnet logs of the Safe since its creation transaction, read through rpc1.6529.io",
            "identity_source": ("gateway.6529.io /v1/identities/by-wallet/<address>, read at identities_read_at; "
                                "null where the 6529 chain has no identity for the address"),
        },
    }


def write(folder: Path, result: dict[str, Any]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(result, indent=1) + "\n").encode("utf-8")
    (folder / "safe-signers.json").write_bytes(data)
    manifest = {
        "byte_mode": "raw",
        "generated_at": utc(int(time.time())),       # when the manifest is built; the block's time is observed_at
        "hash_algorithm": "sha256",
        "entries": [{"byte_mode": "raw", "media_type": "application/json", "path": "safe-signers.json",
                     "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}],
    }
    (folder / "manifest.json").write_bytes((json.dumps(manifest, indent=1) + "\n").encode("utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="evidence folder to write, e.g. evidence/museum-safe-signers-2026-12-06")
    parser.add_argument("--block", type=int, help="read at this block instead of the latest one")
    args = parser.parse_args(argv)
    result = acquire(SafeHTTPSFetcher(), args.block)
    write(args.folder, result)
    named = sum(1 for v in result["identities"].values() if v and v.get("handle"))
    print(f"{len(result['changes'])} changes from block {result['safe']['creation']['block']} to "
          f"{result['observed_block']}; {result['threshold']} of {len(result['owners'])} owners; "
          f"replay matches chain: {result['replay_matches_chain']}; identities {named} of {len(result['identities'])}")
    return 0 if result["replay_matches_chain"] else 1


if __name__ == "__main__":
    sys.exit(main())
