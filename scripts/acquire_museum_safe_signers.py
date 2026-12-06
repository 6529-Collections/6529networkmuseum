"""Backfills the Museum Safe's signer history on Ethereum mainnet and reads each signer's 6529-chain identity.

Reads only. Writes one JSON file (argv[1]). Logs: SafeSetup, AddedOwner, RemovedOwner and ChangedThreshold of
the Safe since its creation transaction, in block windows, from rpc1.6529.io; then the owners and threshold at the
latest block; then gateway.6529.io's identity for each address that was ever an owner.
"""
import json
import sys
import time
import urllib.request

RPC = "https://rpc1.6529.io"
GATEWAY = "https://gateway.6529.io/v1/identities/by-wallet/"
SAFE = "0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c"
CREATION_TX = "0x786dcdc63c88ce3ebd96701f24a6ed46a65e177492593ecf0b07c79dba729da2"
TOPICS = {
    "0x141df868a6331af528e38c83b7aa03edc19be66e37ae67f9285bf4f8e3c6a1a8": "SafeSetup",
    "0x9465fa0c962cc76958e6373a993326400c1c94f8be2fe3a952adfa7f60b2ea26": "AddedOwner",
    "0xf8d49fc529812e9a7c5c50e69c20f0dccc0db8fa95c98bc58cc9a4f1c1299eaf": "RemovedOwner",
    "0x610f7ff2b304ae8903c3de74c60c6ab1f7d6226b3f52c5161905bb5ad4039c93": "ChangedThreshold",
}
UA = {"Content-Type": "application/json", "User-Agent": "museum-records/1.0"}


def rpc(method, params, tries=5):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for i in range(tries):
        try:
            req = urllib.request.Request(RPC, data=body, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read())
            if "error" in d:
                raise RuntimeError(d["error"])
            return d["result"]
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)


def word(hexdata, i):
    return hexdata[2 + 64 * i: 2 + 64 * (i + 1)]


def addr(w):
    return "0x" + w[-40:]


def checksum(a):
    import hashlib  # noqa: F401  (no keccak in hashlib: use the node's own casing from getOwners where possible)
    return a


def main(out):
    tx = rpc("eth_getTransactionReceipt", [CREATION_TX])
    start = int(tx["blockNumber"], 16)
    latest = int(rpc("eth_blockNumber", []), 16)
    logs, window, b = [], 50_000, start
    while b <= latest:
        e = min(b + window - 1, latest)
        try:
            got = rpc("eth_getLogs", [{"address": SAFE, "fromBlock": hex(b), "toBlock": hex(e),
                                       "topics": [list(TOPICS)]}])
        except Exception:  # noqa: BLE001
            if window > 2_000:
                window //= 2
                continue
            raise
        logs += got
        b = e + 1
    blocks = {}
    events = []
    for lg in sorted(logs, key=lambda x: (int(x["blockNumber"], 16), int(x["logIndex"], 16))):
        bn = int(lg["blockNumber"], 16)
        if bn not in blocks:
            blocks[bn] = int(rpc("eth_getBlockByNumber", [hex(bn), False])["timestamp"], 16)
        name = TOPICS[lg["topics"][0]]
        ev = {"event": name, "block": bn, "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(blocks[bn])),
              "transaction": lg["transactionHash"], "log_index": int(lg["logIndex"], 16)}
        data = lg["data"]
        if name == "SafeSetup":
            # data: owners offset, threshold, initializer, fallbackHandler; owners array at offset
            off = int(word(data, 0), 16) // 32
            n = int(word(data, off), 16)
            ev["owners"] = [addr(word(data, off + 1 + k)) for k in range(n)]
            ev["threshold"] = int(word(data, 1), 16)
        elif name in ("AddedOwner", "RemovedOwner"):
            ev["owner"] = addr(lg["topics"][1]) if len(lg["topics"]) > 1 else addr(word(data, 0))
        else:
            ev["threshold"] = int(word(data, 0), 16)
        events.append(ev)
    # replay the history into owner sets, change by change
    owners, threshold, changes = [], None, []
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
    # the chain's own answer at the latest block
    got_owners = rpc("eth_call", [{"to": SAFE, "data": "0xa0e67e2b"}, hex(latest)])   # getOwners()
    n = int(word(got_owners, 1), 16)
    chain_owners = [addr(word(got_owners, 2 + k)) for k in range(n)]
    chain_threshold = int(rpc("eth_call", [{"to": SAFE, "data": "0xe75235b8"}, hex(latest)]), 16)  # getThreshold()
    nonce = int(rpc("eth_call", [{"to": SAFE, "data": "0xaffed0e0"}, hex(latest)]), 16)  # nonce()
    replay_ok = sorted(o.lower() for o in owners) == sorted(o.lower() for o in chain_owners) and threshold == chain_threshold
    # identities
    ever = sorted({o.lower() for c in changes for o in c["owners_after"]} | {o.lower() for o in chain_owners}
                  | {c["owner"].lower() for c in changes if "owner" in c})
    ids = {}
    for a in ever:
        try:
            with urllib.request.urlopen(urllib.request.Request(GATEWAY + a, headers=UA), timeout=30) as r:
                d = json.loads(r.read()).get("data") or {}
            ids[a] = {k: d.get(k) for k in ("handle", "kind", "primary", "anchor", "founder", "createdHeight")} if d else None
        except Exception as e:  # noqa: BLE001
            ids[a] = {"error": str(e)[:120]}
    res = {"safe": SAFE, "chain_id": 1, "read_at_block": latest,
           "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(int(rpc("eth_getBlockByNumber", [hex(latest), False])["timestamp"], 16))),
           "creation": {"transaction": CREATION_TX, "block": start}, "version": "1.4.1", "nonce": nonce,
           "threshold": chain_threshold, "owners": chain_owners, "replay_matches_chain": replay_ok,
           "changes": changes, "identities": ids, "identities_read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    json.dump(res, open(out, "w", encoding="utf8"), indent=1)
    print(f"{len(changes)} events from block {start} to {latest}; owners {len(chain_owners)}, threshold {chain_threshold}; "
          f"replay matches chain: {replay_ok}; identities {sum(1 for v in ids.values() if v and 'handle' in v and v['handle'])} of {len(ids)}")


if __name__ == "__main__":
    main(sys.argv[1])
