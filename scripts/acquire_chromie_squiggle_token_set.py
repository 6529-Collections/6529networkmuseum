#!/usr/bin/env python3
"""Acquire every Chromie Squiggle's token hash and mint from Ethereum mainnet.

Chromie Squiggle is project 0 on the original Art Blocks contract
0x059edd72cd353df5106d2b9cc5ab83a52287ac3a: tokens 0 to 9,999, where the token ID is the
invocation number.  Run from the repository root with Python 3.12 and the pinned development
requirements:

    python -I scripts/acquire_chromie_squiggle_token_set.py [--replace]

The script writes evidence/chromie-squiggle-token-set/: raw/rpc/ request and response pairs,
derived/token-set.json, derived/mint-blocks.json, derived/project-0-script.js.txt, summary.json
and manifest.json.  It holds every file in memory and writes the package only after every check
passes, so a failed run leaves no partial package.  --replace removes an earlier package of the
same name first.  The mint block headers are a cross-check of the Mint logs' blockTimestamp and
blockHash; when the logs carry both, the full block objects are not retained and
derived/mint-blocks.json keeps each block's number, hash and timestamp with the sha256 of its
response.

Every read goes to https://rpc1.6529.io through scripts/safe_fetch.py and is a plain JSON-RPC read:
eth_chainId, eth_getBlockByNumber, eth_call at the finalized block, eth_getLogs,
eth_getTransactionByHash and eth_getTransactionReceipt.  The endpoint is keyless.  No historical
state is read: the token hashes and project state are read at the finalized block, and the mints
come from event logs, transactions and block headers.

The script records chain facts only.  It computes no visual traits; another step derives those
from the on-chain script.
"""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import hashlib
import json
import os
from pathlib import Path
import shutil
import ssl
import sys
import threading
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from Crypto.Hash import keccak  # noqa: E402

from safe_fetch import FetchPolicyError, SafeHTTPSFetcher, _PinnedHTTPSConnection  # noqa: E402


PACKAGE_NAME = "chromie-squiggle-token-set"
PACKAGE = ROOT / "evidence" / PACKAGE_NAME
PACKAGE_OUTPUTS = ("raw", "derived", "summary.json", "manifest.json")
SCRIPT_RELATIVE = "scripts/acquire_chromie_squiggle_token_set.py"
SCHEMA_ID = "6529NM_CHROMIE_SQUIGGLE_TOKEN_SET_V1"
USER_AGENT = "6529-Network-Museum/chromie-squiggle-token-set-v1"
PRIMARY_RPC_URL = "https://rpc1.6529.io"

CONTRACT = "0x059edd72cd353df5106d2b9cc5ab83a52287ac3a"
CAIP19_CONTRACT = f"eip155:1/erc721:{CONTRACT}"
PROJECT_ID = 0
TOKEN_COUNT = 10_000
# On this contract a token ID is the project ID times 1,000,000 plus the invocation number.
PROJECT_TOKEN_SPAN = 1_000_000
ZERO_ADDRESS = "0x" + "0" * 40

# The contract's creation transaction, found by bisection on historical state for the Museum's
# Art Blocks project facts.  The script checks it with the receipt; the log census starts a little
# before it.
CREATION_TX = "0xc2cb7e17e6d75d8606815f0e78048ba7b4597b22342a095b9da4a7ba526b9cd5"
CREATION_BLOCK = 11_338_811
CENSUS_FIRST_BLOCK = 11_338_000
# The transaction that paused project 0, checked by its transaction and receipt.
PAUSE_TX = "0x5f3d2c1ac204805048f21ad621c2151ed9bbbd9c566299ae54afb678e8e5ec7d"
PAUSE_BLOCK = 11_668_635
PAUSE_TX_INDEX = 0x5F
PAUSE_SENDER = "0xf3860788d1597cecf938424baabe976fac87dc26"

# Chromie Squiggle #6529 as the Museum's custody and technical packages record it.
CHECK_6529 = {
    "token_id": 6529,
    "hash": "0xa26445775f4debf15cab60ab2ef32ddb926e21464e72e8360555e801a24bcaf3",
    "block": 11_658_972,
    "transaction_prefix": "0x321dd57f",
    "value_wei": "35000000000000000",
    "time": "2021-01-15T09:50:07Z",
}

CENSUS_WINDOW = 2_000
WORKERS = 4
# The endpoint is shared, answers HTTP 429 when it is read too fast, and appears to count each call
# in a JSON-RPC batch.  The shared limiter paces calls (a batch of n calls counts n) at CALL_RATE
# calls per second and never starts more than MAX_REQUEST_RATE requests per second.  Each 429 halves
# the call rate (down to MIN_CALL_RATE) and pauses every worker for a cooldown that doubles up to
# COOLDOWN_CAP seconds; every RECOVER_CALLS successful calls raise the rate by a quarter, up to
# MAX_CALL_RATE.
START_CALL_RATE = 40.0
MIN_CALL_RATE = 4.0
MAX_CALL_RATE = 80.0
MAX_REQUEST_RATE = 3.0
RECOVER_CALLS = 1_000
COOLDOWN_FIRST = 15.0
COOLDOWN_CAP = 120.0
THROTTLE_ATTEMPTS = 14
# The endpoint answers at most 100 calls in one JSON-RPC batch.
CALL_BATCH = 100
# Twenty 2,000-block windows per census batch keep each answer well inside safe_fetch's 20-second
# read timeout; a batch that still times out is split in halves.
CENSUS_BATCH = 20
TX_BATCH = 100
# Full block objects run to tens of kilobytes; a block batch is split again when its response would
# pass safe_fetch's 1 MiB cap.
BLOCK_BATCH = 40
TRANSIENT_TERMS = ("rate limit", "too many requests", "timeout", "timed out", "temporar", "busy", "try again", "overload")
SPLIT_TERMS = ("more than", "too many results", "response size", "max results", "exceeds", "limit")


def keccak_hex(text: str) -> str:
    digest = keccak.new(digest_bits=256)
    digest.update(text.encode("ascii"))
    return digest.hexdigest()


def selector(signature: str) -> str:
    return keccak_hex(signature)[:8]


MINT_SIGNATURE = "Mint(address,uint256,uint256,uint256,uint256)"
MINT_TOPIC = "0x" + keccak_hex(MINT_SIGNATURE)
TRANSFER_TOPIC = "0x" + keccak_hex("Transfer(address,address,uint256)")
METHODS = {"0x" + selector("purchase(uint256)"): "purchase", "0x" + selector("purchaseTo(address,uint256)"): "purchaseTo"}
TOGGLE_PAUSE_SELECTOR = "0x" + selector("toggleProjectIsPaused(uint256)")


class EvidenceError(RuntimeError):
    """Raised when an exact, internally consistent package cannot be emitted."""


def http10_connection_factory(endpoint: Any, resolved: Any, policy: Any) -> Any:
    connection = _PinnedHTTPSConnection(
        endpoint,
        resolved.selected_ip,
        float(policy["connect_timeout_seconds"]),
        float(policy["read_timeout_seconds"]),
        ssl.create_default_context(),
    )
    connection._http_vsn = 10
    connection._http_vsn_str = "HTTP/1.0"
    return connection


FETCHER = SafeHTTPSFetcher(connection_factory=http10_connection_factory)


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def iso_from_unix(seconds: int) -> str:
    return datetime.fromtimestamp(seconds, UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def word(value: int) -> str:
    return f"{value:064x}"


def hex_int(value: Any, label: str) -> int:
    if not isinstance(value, str) or not value.startswith("0x"):
        raise EvidenceError(f"{label}: expected a hex quantity, got {value!r}")
    return int(value, 16)


def topic_address(topic: str) -> str:
    return "0x" + topic[-40:].lower()


def call_data(signature: str, *args: int) -> str:
    return "0x" + selector(signature) + "".join(word(arg) for arg in args)


def decode(data: str, types: list[str]) -> list[Any]:
    body = bytes.fromhex(data.removeprefix("0x"))
    values: list[Any] = []
    for index, kind in enumerate(types):
        head = body[32 * index : 32 * index + 32]
        if len(head) != 32:
            raise EvidenceError(f"ABI data too short for {types}")
        if kind == "string":
            offset = int.from_bytes(head, "big")
            length = int.from_bytes(body[offset : offset + 32], "big")
            values.append(body[offset + 32 : offset + 32 + length].decode("utf-8"))
        elif kind == "address":
            values.append("0x" + head[-20:].hex())
        elif kind == "bool":
            values.append(bool(int.from_bytes(head, "big")))
        else:
            values.append(int.from_bytes(head, "big"))
    return values


class RateLimiter:
    """One call schedule shared by every worker thread."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.call_rate = START_CALL_RATE
        self.next_start = 0.0
        self.paused_until = 0.0
        self.cooldown = COOLDOWN_FIRST
        self.good_calls = 0
        self.throttle_count = 0

    def wait(self, weight: int) -> None:
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next_start, self.paused_until)
            self.next_start = start + max(weight / self.call_rate, 1.0 / MAX_REQUEST_RATE)
        if start > now:
            time.sleep(start - now)

    def throttled(self) -> None:
        with self.lock:
            now = time.monotonic()
            self.throttle_count += 1
            self.good_calls = 0
            if self.paused_until <= now:
                self.call_rate = max(self.call_rate / 2, MIN_CALL_RATE)
                self.paused_until = now + self.cooldown
                self.next_start = max(self.next_start, self.paused_until)
                print(f"endpoint throttled: pausing {self.cooldown:.0f} s, then {self.call_rate:.0f} calls/s", file=sys.stderr, flush=True)
                self.cooldown = min(self.cooldown * 2, COOLDOWN_CAP)

    def succeeded(self, weight: int) -> None:
        with self.lock:
            self.good_calls += weight
            if self.good_calls >= RECOVER_CALLS:
                self.good_calls = 0
                self.cooldown = COOLDOWN_FIRST
                self.call_rate = min(self.call_rate * 1.25, MAX_CALL_RATE)


LIMITER = RateLimiter()


class SlowResponse(EvidenceError):
    """Raised when the endpoint keeps failing to answer within safe_fetch's read timeout."""


def fetch(url: str, *, body: bytes | None = None, accept: str = "*/*", weight: int = 1, max_failures: int = 6) -> Any:
    """One HTTPS exchange through safe_fetch, paced by the shared limiter.

    HTTP 429 pauses every worker and is retried up to THROTTLE_ATTEMPTS times; network failures and
    other 5xx answers are retried with growing delays, up to max_failures times."""
    headers = {"Accept": accept, "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    failures = 0
    throttles = 0
    last_error: Exception | None = None
    timed_out = False
    while throttles < THROTTLE_ATTEMPTS:
        LIMITER.wait(weight)
        try:
            result = FETCHER.fetch(
                url,
                method="POST" if body is not None else "GET",
                body=body,
                headers=headers,
                expires_at=datetime.now(UTC) + timedelta(seconds=90),
            )
        except FetchPolicyError as exc:
            if "exceeds policy" in str(exc):
                raise
            if not any(term in str(exc) for term in ("resolution failed", "read failed", "timed out", "timeout")):
                raise
            last_error = exc
            timed_out = "timed out" in str(exc) or "timeout" in str(exc)
        except OSError as exc:
            last_error = exc
            timed_out = isinstance(exc, TimeoutError) or "timed out" in str(exc)
        else:
            status = result.observation.status
            if status == 200:
                LIMITER.succeeded(weight)
                return result
            if status == 429:
                throttles += 1
                last_error = EvidenceError(f"HTTP 429 from {url}")
                LIMITER.throttled()
                continue
            if status not in {408, 500, 502, 503, 504}:
                raise EvidenceError(f"HTTP {status} from {url}: {result.body[:200]!r}")
            last_error = EvidenceError(f"HTTP {status} from {url}")
            timed_out = status in {408, 504}
        failures += 1
        if failures >= max_failures:
            if timed_out:
                raise SlowResponse(f"{url}: no answer within the read timeout after {failures} attempts: {last_error}")
            break
        time.sleep((2.0, 5.0, 10.0, 20.0, 40.0, 60.0)[min(failures, 6) - 1])
    raise EvidenceError(f"{url}: transient failure after retries: {last_error}")


def is_transient(error: Any) -> bool:
    return bool(error) and any(term in str(error).lower() for term in TRANSIENT_TERMS)


def post_rpc(request_bytes: bytes, max_failures: int = 6) -> tuple[Any, Any]:
    """POST one JSON-RPC request or batch; retry while the endpoint answers with a transient error."""
    weight = len(json.loads(request_bytes.decode("utf-8"))) if request_bytes[:1] == b"[" else 1
    errors: list[Any] = []
    for _ in range(THROTTLE_ATTEMPTS):
        result = fetch(PRIMARY_RPC_URL, body=request_bytes, accept="application/json", weight=weight, max_failures=max_failures)
        response = json.loads(result.body.decode("utf-8"))
        if isinstance(response, dict):
            errors = [response.get("error")]
        elif isinstance(response, list):
            errors = [item.get("error") for item in response if isinstance(item, dict)]
        else:
            raise EvidenceError("JSON-RPC response is neither an object nor a list")
        if not any(is_transient(error) for error in errors):
            return response, result
        LIMITER.throttled()
    raise EvidenceError(f"endpoint kept refusing: {[error for error in errors if error][:3]}")


class Package:
    """One evidence package held in memory: raw request/response pairs, derived files and a manifest."""

    def __init__(self) -> None:
        self.sequence = 0
        self.files: dict[str, tuple[bytes, str]] = {}
        self.calls: list[dict[str, Any]] = []

    def write(self, relative: str, payload: bytes, media_type: str) -> str:
        if relative in self.files:
            raise EvidenceError(f"{relative}: written twice")
        self.files[relative] = (payload, media_type)
        return relative

    def record(self, label: str, method: str, request_bytes: bytes, result: Any, *, listed: bool = True) -> str:
        self.sequence += 1
        prefix = f"raw/rpc/{self.sequence:04d}-{label}"
        self.write(f"{prefix}-request.json", request_bytes, "application/json")
        self.write(f"{prefix}-response.json", result.body, "application/json")
        if listed:
            self.calls.append(
                {
                    "label": label,
                    "method": method,
                    "endpoint": PRIMARY_RPC_URL,
                    "request_path": f"{prefix}-request.json",
                    "response_path": f"{prefix}-response.json",
                    "observed_at": result.observation.observed_at,
                }
            )
        return f"{prefix}-response.json"

    def rpc(self, label: str, method: str, params: list[Any], allow_error: bool = False) -> tuple[Any, str]:
        request_bytes = canonical_json({"jsonrpc": "2.0", "id": label, "method": method, "params": params})
        response, result = post_rpc(request_bytes)
        if not isinstance(response, dict) or response.get("id") != label:
            raise EvidenceError(f"{label}: malformed JSON-RPC response")
        if "result" not in response and not allow_error:
            raise EvidenceError(f"{label}: JSON-RPC error {response.get('error')}")
        path = self.record(label, method, request_bytes, result)
        if "result" in response:
            return response["result"], path
        return {"error": response["error"]}, path

    def batches(self, jobs: list[tuple[str, list[tuple[str, str, list[Any]]]]], retain: bool = True) -> list[tuple[dict[str, Any], Any]]:
        """Run JSON-RPC batches on the worker pool and record them in job order.

        Each job is (label, [(id, method, params), ...]).  A batch whose response would pass the 1 MiB
        fetch cap is split in halves; the parts are recorded as label-p1, label-p2, ...  Every item
        must carry a non-null result.  With retain, each part is kept as a raw pair and its response
        path is returned; without it, the part is described by the sha256 and size of its exact
        request and response bytes and the time of the read."""

        def post(requests: list[tuple[str, str, list[Any]]]) -> list[tuple[list[tuple[str, str, list[Any]]], bytes, Any, Any]]:
            request_bytes = canonical_json(
                [{"jsonrpc": "2.0", "id": request_id, "method": method, "params": params} for request_id, method, params in requests]
            )
            try:
                response, result = post_rpc(request_bytes)
            except FetchPolicyError as exc:
                if "response body exceeds policy" not in str(exc) or len(requests) == 1:
                    raise
                middle = len(requests) // 2
                return post(requests[:middle]) + post(requests[middle:])
            return [(requests, request_bytes, result, response)]

        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            answered = list(pool.map(lambda job: post(job[1]), jobs))
        out: list[tuple[dict[str, Any], Any]] = []
        for (label, _), parts in zip(jobs, answered):
            for index, (requests, request_bytes, result, response) in enumerate(parts, start=1):
                part_label = label if len(parts) == 1 else f"{label}-p{index}"
                if not isinstance(response, list):
                    raise EvidenceError(f"{part_label}: batch response is not a list: {str(response)[:200]}")
                by_id: dict[str, Any] = {}
                for item in response:
                    if not isinstance(item, dict) or "result" not in item or item["result"] is None:
                        raise EvidenceError(f"{part_label}: batch item failed: {str(item)[:300]}")
                    if item.get("id") in by_id:
                        raise EvidenceError(f"{part_label}: duplicate batch id {item.get('id')}")
                    by_id[item["id"]] = item["result"]
                if set(by_id) != {request_id for request_id, _, _ in requests}:
                    raise EvidenceError(f"{part_label}: batch response ids differ from request ids")
                methods = "batch:" + ",".join(sorted({method for _, method, _ in requests}))
                if retain:
                    out.append((by_id, self.record(part_label, methods, request_bytes, result)))
                else:
                    out.append((by_id, unretained_batch(part_label, methods, request_bytes, result.body, result.observation.observed_at)))
        return out

    def finish(self, summary: dict[str, Any]) -> list[dict[str, Any]]:
        """Write the package to a staging folder beside its final place, then move it into place."""
        summary_bytes = pretty_json(summary)
        entries = [
            {"path": relative, "sha256": sha256(payload), "size": len(payload), "media_type": media_type, "byte_mode": "raw"}
            for relative, (payload, media_type) in sorted(self.files.items())
        ]
        manifest = {
            "byte_mode": "raw",
            "entries": entries,
            "hash_algorithm": "sha256",
            "package": PACKAGE_NAME,
            "summary_sha256": "sha256:" + sha256(summary_bytes),
        }
        staging = PACKAGE.with_name(f".{PACKAGE_NAME}.partial")
        if staging.exists():
            shutil.rmtree(staging)
        try:
            for relative, (payload, _) in self.files.items():
                target = staging / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(payload)
            (staging / "summary.json").write_bytes(summary_bytes)
            (staging / "manifest.json").write_bytes(pretty_json(manifest))
            for entry in entries:
                if sha256((staging / entry["path"]).read_bytes()) != entry["sha256"]:
                    raise EvidenceError(f"{entry['path']}: bytes on disk differ from the bytes received")
            if PACKAGE.exists():
                remove_earlier_package()
            os.replace(staging, PACKAGE)
        finally:
            if staging.exists():
                shutil.rmtree(staging)
        return entries


def remove_earlier_package() -> None:
    unexpected = sorted(path.name for path in PACKAGE.iterdir() if path.name not in PACKAGE_OUTPUTS)
    if unexpected:
        raise EvidenceError(f"{PACKAGE}: holds files this script did not write: {unexpected}")
    shutil.rmtree(PACKAGE)


# ---------------------------------------------------------------------------------------------
# Reads


def eth_call(package: Package, label: str, data: str, block_tag: str, allow_error: bool = False) -> tuple[Any, str]:
    return package.rpc(label, "eth_call", [{"to": CONTRACT, "data": data}, block_tag], allow_error=allow_error)


def block_facts(package: Package, label: str, number: int) -> dict[str, Any]:
    block, path = package.rpc(label, "eth_getBlockByNumber", [hex(number), False])
    if hex_int(block["number"], label) != number:
        raise EvidenceError(f"{label}: block number mismatch")
    return {
        "block": number,
        "block_hash": str(block["hash"]).lower(),
        "time": iso_from_unix(hex_int(block["timestamp"], label)),
        "unix": hex_int(block["timestamp"], label),
        "source": path,
    }


def census(package: Package, label: str, topics: list[Any], first: int, last: int) -> dict[str, Any]:
    """eth_getLogs over [first, last], one call per 2,000-block window (the endpoint's limit), sent in
    JSON-RPC batches of up to CENSUS_BATCH windows.  A batch whose response would pass the 1 MiB fetch
    cap is split in halves, and a single window in halves of its blocks.  Batches that returned a log
    are retained as raw pairs; every batch's exact response bytes enter a digest."""
    windows = [(start, min(start + CENSUS_WINDOW - 1, last)) for start in range(first, last + 1, CENSUS_WINDOW)]
    groups = [windows[index : index + CENSUS_BATCH] for index in range(0, len(windows), CENSUS_BATCH)]

    def window_id(window: tuple[int, int]) -> str:
        return f"w{window[0]}-{window[1]}"

    def query(group: list[tuple[int, int]]) -> list[tuple[list[tuple[int, int]], bytes, Any, dict[str, Any]]]:
        request = canonical_json(
            [
                {
                    "jsonrpc": "2.0",
                    "id": window_id(window),
                    "method": "eth_getLogs",
                    "params": [{"address": CONTRACT, "fromBlock": hex(window[0]), "toBlock": hex(window[1]), "topics": topics}],
                }
                for window in group
            ]
        )

        def split() -> list[tuple[list[tuple[int, int]], bytes, Any, dict[str, Any]]]:
            if len(group) > 1:
                middle = len(group) // 2
                return query(group[:middle]) + query(group[middle:])
            low, high = group[0]
            if low == high:
                raise EvidenceError(f"{label}: block {low} alone cannot be read within the fetch cap")
            middle = (low + high) // 2
            return query([(low, middle)]) + query([(middle + 1, high)])

        try:
            response, result = post_rpc(request, max_failures=2 if len(group) > 1 else 6)
        except FetchPolicyError as exc:
            if "exceeds policy" not in str(exc):
                raise
            return split()
        except SlowResponse:
            if len(group) == 1:
                raise
            return split()
        if not isinstance(response, list):
            raise EvidenceError(f"{label} batch from {group[0][0]}: batch response is not a list: {str(response)[:200]}")
        by_id = {item.get("id"): item for item in response if isinstance(item, dict)}
        if len(by_id) != len(response) or set(by_id) != {window_id(window) for window in group}:
            raise EvidenceError(f"{label} batch from {group[0][0]}: response ids differ from request ids")
        failed = [(window, by_id[window_id(window)].get("error")) for window in group if not isinstance(by_id[window_id(window)].get("result"), list)]
        if failed:
            if all(any(term in str(error).lower() for term in SPLIT_TERMS) for _, error in failed):
                return split()
            raise EvidenceError(f"{label}: window {failed[0][0]}: {failed[0][1]}")
        return [(group, request, result, by_id)]

    digest = hashlib.sha256()
    retained: list[dict[str, Any]] = []
    logs: list[dict[str, Any]] = []
    queried_windows = 0
    batches = 0
    answered: list[tuple[int, int]] = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for parts in pool.map(query, groups):
            for group, request, result, by_id in parts:
                batches += 1
                queried_windows += len(group)
                answered.extend(group)
                digest.update(f"{group[0][0]}-{group[-1][1]}:".encode() + hashlib.sha256(result.body).digest())
                batch_logs = [(window, log) for window in group for log in by_id[window_id(window)]["result"]]
                if not batch_logs:
                    continue
                path = package.record(f"{label}-{group[0][0]}", "batch:eth_getLogs", request, result, listed=False)
                retained.append(
                    {"from_block": group[0][0], "to_block": group[-1][1], "windows": len(group), "log_count": len(batch_logs), "response_path": path}
                )
                for window, log in batch_logs:
                    number = hex_int(log["blockNumber"], label)
                    if not window[0] <= number <= window[1] or str(log["address"]).lower() != CONTRACT or log.get("removed"):
                        raise EvidenceError(f"{label}: log outside its window, from another address, or removed: {log}")
                    logs.append({**log, "_response_path": path})
    answered.sort()
    if answered[0][0] != first or answered[-1][1] != last or any(a[1] + 1 != b[0] for a, b in zip(answered, answered[1:])):
        raise EvidenceError(f"{label}: the answered windows do not cover blocks {first} to {last} exactly once")
    logs.sort(key=lambda log: (hex_int(log["blockNumber"], label), hex_int(log["logIndex"], label)))
    return {
        "meta": {
            "label": label,
            "endpoint": PRIMARY_RPC_URL,
            "method": "eth_getLogs",
            "contract": CONTRACT,
            "topics": topics,
            "from_block": first,
            "to_block": last,
            "window_blocks": CENSUS_WINDOW,
            "planned_window_count": len(windows),
            "queried_window_count": queried_windows,
            "windows_per_batch": CENSUS_BATCH,
            "batch_count": batches,
            "responses_digest": "sha256:" + digest.hexdigest(),
            "responses_digest_method": "sha256 over, for each answered batch in block order, the ASCII text '<first block>-<last block>:' followed by the 32-byte sha256 of the batch's exact response bytes; batches that returned a log are retained as raw request/response pairs",
            "retained_batches": retained,
            "log_count": len(logs),
            "logs_carry_block_timestamp": all("blockTimestamp" in log for log in logs),
        },
        "logs": logs,
    }


def decode_log_common(log: dict[str, Any], label: str) -> dict[str, Any]:
    entry = {
        "block": hex_int(log["blockNumber"], label),
        "block_hash": str(log["blockHash"]).lower(),
        "transaction": str(log["transactionHash"]).lower(),
        "transaction_index": hex_int(log["transactionIndex"], label),
        "log_index": hex_int(log["logIndex"], label),
        "response_path": log["_response_path"],
    }
    if "blockTimestamp" in log:
        entry["unix"] = hex_int(log["blockTimestamp"], label)
    return entry


def decode_mint_log(log: dict[str, Any]) -> dict[str, Any]:
    topics = log["topics"]
    data = str(log["data"]).removeprefix("0x")
    if len(topics) != 4 or topics[0] != MINT_TOPIC or len(data) != 128:
        raise EvidenceError(f"Mint log has an unexpected shape: {log}")
    return {
        **decode_log_common(log, "mint"),
        "recipient": topic_address(topics[1]),
        "token_id": int(topics[2], 16),
        "project_id": int(topics[3], 16),
        "invocations_after_mint": int(data[0:64], 16),
        "value_wei": str(int(data[64:128], 16)),
    }


def decode_transfer_log(log: dict[str, Any]) -> dict[str, Any]:
    topics = log["topics"]
    if len(topics) != 4 or topics[0] != TRANSFER_TOPIC:
        raise EvidenceError(f"Transfer log has an unexpected shape: {log}")
    return {
        **decode_log_common(log, "transfer"),
        "from": topic_address(topics[1]),
        "to": topic_address(topics[2]),
        "token_id": int(topics[3], 16),
    }


def decode_project_details(data: str) -> dict[str, Any]:
    heads = int(data[2:66], 16) // 32
    if heads == 6:
        name, artist, description, website, license_name, dynamic = decode(data, ["string"] * 5 + ["bool"])
        extra = {"dynamic": dynamic}
    elif heads == 5:
        name, artist, description, website, license_name = decode(data, ["string"] * 5)
        extra = {}
    else:
        raise EvidenceError(f"projectDetails returned {heads} head words")
    return {"name": name, "artist": artist, "description": description, "website": website, "license": license_name, **extra}


def acquire_project(package: Package, block_tag: str) -> dict[str, Any]:
    out: dict[str, Any] = {"block": int(block_tag, 16)}
    raw, path = eth_call(package, "project-0-script-0", call_data("projectScriptByIndex(uint256,uint256)", PROJECT_ID, 0), block_tag)
    script = decode(raw, ["string"])[0]
    script_bytes = script.encode("utf-8")
    script_path = package.write("derived/project-0-script.js.txt", script_bytes, "text/plain; charset=utf-8")
    out["script"] = {
        "read": "projectScriptByIndex(0, 0)",
        "path": script_path,
        "sha256": "sha256:" + sha256(script_bytes),
        "characters": len(script),
        "utf8_bytes": len(script_bytes),
        "carries_cr_bytes": b"\r" in script_bytes,
        "source": path,
        "file_note": "The script's exact UTF-8 bytes. The file name ends in .txt because the Museum's evidence validator admits only text suffixes.",
    }

    raw, path = eth_call(package, "project-0-script-info", call_data("projectScriptInfo(uint256)", PROJECT_ID), block_tag)
    script_json, script_count, hashes_per_token, ipfs_hash, locked, paused = decode(raw, ["string", "uint256", "uint256", "string", "bool", "bool"])
    out["script_info"] = {
        "read": "projectScriptInfo(0)",
        "script_json": json.loads(script_json),
        "script_count": script_count,
        "hashes_per_token": hashes_per_token,
        "ipfs_hash": ipfs_hash,
        "locked": locked,
        "paused": paused,
        "source": path,
    }
    if script_count != 1 or hashes_per_token != 1:
        raise EvidenceError(f"project 0 has {script_count} scripts and {hashes_per_token} hashes per token; the script expects 1 and 1")

    raw, path = eth_call(package, "project-0-token-info", call_data("projectTokenInfo(uint256)", PROJECT_ID), block_tag)
    artist_address, price, invocations, max_invocations, active, payee, payee_pct = decode(
        raw, ["address", "uint256", "uint256", "uint256", "bool", "address", "uint256"]
    )
    out["token_info"] = {
        "read": "projectTokenInfo(0)",
        "artist_address": artist_address,
        "price_per_token_in_wei": str(price),
        "invocations": invocations,
        "max_invocations": max_invocations,
        "active": active,
        "additional_payee": payee,
        "additional_payee_percentage": payee_pct,
        "source": path,
    }

    raw, path = eth_call(package, "project-0-details", call_data("projectDetails(uint256)", PROJECT_ID), block_tag)
    out["details"] = {"read": "projectDetails(0)", **decode_project_details(raw), "source": path}

    raw, path = eth_call(package, "project-0-uri-info", call_data("projectURIInfo(uint256)", PROJECT_ID), block_tag, allow_error=True)
    if isinstance(raw, dict):
        out["uri_info"] = {"read": "projectURIInfo(0)", "reverted": True, "error": raw["error"], "source": path}
    else:
        base_uri, base_ipfs_uri, use_ipfs = decode(raw, ["string", "string", "bool"])
        out["uri_info"] = {
            "read": "projectURIInfo(0)",
            "reverted": False,
            "project_base_uri": base_uri,
            "project_base_ipfs_uri": base_ipfs_uri,
            "use_ipfs": use_ipfs,
            "source": path,
        }
    return out


def acquire_hashes(package: Package, block_tag: str) -> dict[int, tuple[str, str]]:
    jobs = []
    for start in range(0, TOKEN_COUNT, CALL_BATCH):
        ids = range(start, min(start + CALL_BATCH, TOKEN_COUNT))
        requests = [(f"h{i:04d}", "eth_call", [{"to": CONTRACT, "data": call_data("showTokenHashes(uint256)", i)}, block_tag]) for i in ids]
        jobs.append((f"token-hashes-{ids[0]:04d}-{ids[-1]:04d}", requests))
    hashes: dict[int, tuple[str, str]] = {}
    for by_id, path in package.batches(jobs):
        for request_id, value in by_id.items():
            token_id = int(request_id[1:])
            body = str(value).removeprefix("0x")
            # A bytes32[] of one member: offset 0x20, length 1, the hash.
            if len(body) != 192 or int(body[0:64], 16) != 32 or int(body[64:128], 16) != 1:
                raise EvidenceError(f"showTokenHashes({token_id}) is not a one-member bytes32 array: {value}")
            hashes[token_id] = ("0x" + body[128:192].lower(), path)
    return hashes


def acquire_transactions(package: Package, hashes: list[str]) -> dict[str, tuple[dict[str, Any], str]]:
    jobs = []
    for index in range(0, len(hashes), TX_BATCH):
        chunk = hashes[index : index + TX_BATCH]
        requests = [(f"t{index + offset:05d}", "eth_getTransactionByHash", [tx_hash]) for offset, tx_hash in enumerate(chunk)]
        jobs.append((f"mint-transactions-{index // TX_BATCH + 1:03d}", requests))
    out: dict[str, tuple[dict[str, Any], str]] = {}
    for by_id, path in package.batches(jobs):
        for request_id, tx in by_id.items():
            tx_hash = hashes[int(request_id[1:])]
            if str(tx.get("hash", "")).lower() != tx_hash:
                raise EvidenceError(f"batch answer for {tx_hash} carries another hash")
            out[tx_hash] = (tx, path)
    return out


def unretained_batch(label: str, method: str, request_bytes: bytes, response_bytes: bytes, observed_at: str) -> dict[str, Any]:
    """The description kept for a batch whose raw request and response are not retained."""
    return {
        "label": label,
        "method": method,
        "endpoint": PRIMARY_RPC_URL,
        "observed_at": observed_at,
        "request_sha256": "sha256:" + sha256(request_bytes),
        "request_bytes": len(request_bytes),
        "response_sha256": "sha256:" + sha256(response_bytes),
        "response_bytes": len(response_bytes),
    }


def block_header_rows(by_id: dict[str, Any], ref: Any) -> dict[int, tuple[dict[str, Any], Any]]:
    """Number, hash and timestamp of each block in one eth_getBlockByNumber batch answer, as given."""
    out: dict[int, tuple[dict[str, Any], Any]] = {}
    for request_id, block in by_id.items():
        number = int(request_id[1:])
        if hex_int(block["number"], request_id) != number:
            raise EvidenceError(f"block batch answer for {number} carries another number")
        out[number] = ({"hash": str(block["hash"]), "timestamp": str(block["timestamp"]), "unix": hex_int(block["timestamp"], request_id)}, ref)
    return out


def acquire_blocks(package: Package, numbers: list[int], retain: bool) -> tuple[dict[int, tuple[dict[str, Any], Any]], list[Any]]:
    jobs = []
    for index in range(0, len(numbers), BLOCK_BATCH):
        chunk = numbers[index : index + BLOCK_BATCH]
        requests = [(f"b{number}", "eth_getBlockByNumber", [hex(number), False]) for number in chunk]
        jobs.append((f"mint-blocks-{index // BLOCK_BATCH + 1:03d}", requests))
    out: dict[int, tuple[dict[str, Any], Any]] = {}
    refs: list[Any] = []
    for by_id, ref in package.batches(jobs, retain=retain):
        refs.append(ref)
        out.update(block_header_rows(by_id, ref))
    return out, refs


MINT_BLOCKS_PATH = "derived/mint-blocks.json"
MINT_BLOCKS_SCHEMA_ID = "6529NM_CHROMIE_SQUIGGLE_MINT_BLOCKS_V1"
MINT_BLOCKS_WHY = (
    "The full block objects are not retained. Each carries the block's whole transaction-hash list, so together they "
    "would be most of the package's bytes, while the Mint logs already carry each block's hash and timestamp "
    "(blockHash, blockTimestamp) and are the primary source. The headers are a cross-check: every one agreed with the "
    "Mint logs on hash and timestamp. This file keeps, for each block, the number, hash and timestamp exactly as the "
    "block object gave them, and, for each batch, the sha256 and size of the exact request and response bytes and the "
    "time of the read."
)


TOKEN_SET_ROW_FIELDS = {
    "hash": "showTokenHashes(token_id)[0] at the evidence block",
    "mint.block, mint.transaction, mint.transaction_index, mint.log_index, mint.recipient, mint.value_wei": "the token's Mint event (recipient is _to, value_wei is _value)",
    "mint.time, mint.unix": "the Mint log's blockTimestamp where the log carries one, otherwise the block header's timestamp; the check block-headers confirms that the two agree for every mint block",
    "mint.sender, mint.method, mint.selector": "the mint transaction's from address and the first four bytes of its input; method is purchase or purchaseTo for those calls on the contract and other for anything else",
}
TOKEN_SET_SOURCE_COLUMNS = ["hash", "mint_log", "transfer_log", "transaction", "block_header"]
TOKEN_SET_SOURCES_NOTE = (
    "Each row's sources lists, in source_columns order, indexes into sources: the raw response file each value came "
    "from. Block headers whose raw responses are not retained point to derived/mint-blocks.json, which gives each "
    "block's hash and timestamp and the sha256 of the response that gave them."
)


def mint_blocks_summary(blocks: dict[int, tuple[dict[str, Any], Any]], refs: list[Any]) -> dict[str, Any]:
    return {
        "count": len(blocks),
        "path": MINT_BLOCKS_PATH,
        "raw_retained": False,
        "batch_count": len(refs),
        "request_bytes": sum(ref["request_bytes"] for ref in refs),
        "response_bytes": sum(ref["response_bytes"] for ref in refs),
        "agreement": f"All {len(blocks):,} mint block headers agreed with the Mint logs: each header's hash equals the logs' blockHash and its timestamp equals their blockTimestamp (check block-headers).",
        "why_not_retained": MINT_BLOCKS_WHY,
    }


def derived_summary(token_set_bytes: bytes, script_path: str, mint_blocks_bytes: bytes | None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "token_set": "derived/token-set.json",
        "token_set_bytes": len(token_set_bytes),
        "token_set_sha256": "sha256:" + sha256(token_set_bytes),
        "script": script_path,
    }
    if mint_blocks_bytes is not None:
        out.update({"mint_blocks": MINT_BLOCKS_PATH, "mint_blocks_bytes": len(mint_blocks_bytes), "mint_blocks_sha256": "sha256:" + sha256(mint_blocks_bytes)})
    return out


def mint_blocks_document(blocks: dict[int, tuple[dict[str, Any], Any]], refs: list[Any]) -> dict[str, Any]:
    batch_index = {ref["label"]: index for index, ref in enumerate(refs)}
    rows = []
    for number in sorted(blocks):
        header, ref = blocks[number]
        rows.append({"number": number, "hash": header["hash"], "timestamp": header["timestamp"], "unix": header["unix"], "batch": batch_index[ref["label"]]})
    batches = []
    for ref in refs:
        numbers = [row["number"] for row in rows if row["batch"] == batch_index[ref["label"]]]
        batches.append({**ref, "block_count": len(numbers), "first_block": numbers[0], "last_block": numbers[-1]})
    return {
        "schema": MINT_BLOCKS_SCHEMA_ID,
        "contract": CAIP19_CONTRACT,
        "read": "eth_getBlockByNumber(number, false) for every block that holds a Mint event of project 0, in JSON-RPC batches",
        "endpoint": PRIMARY_RPC_URL,
        "block_count": len(rows),
        "agreement": "Every block's hash and timestamp equal the blockHash and blockTimestamp of the Mint logs in that block.",
        "raw_retained": False,
        "why_not_retained": MINT_BLOCKS_WHY,
        "row_fields": {
            "number": "the block number requested",
            "hash, timestamp": "the block object's hash and timestamp fields, exactly as given",
            "unix": "timestamp as an integer",
            "batch": "index into batches: the batch whose response gave the row",
        },
        "batches": batches,
        "blocks": rows,
    }


def lines_json(document: dict[str, Any], line_keys: tuple[str, ...]) -> bytes:
    """Pretty-print a document's head and write each member of the named lists on one line."""
    items = []
    for key, value in document.items():
        if key in line_keys:
            items.append(
                f"  {json.dumps(key)}: [\n"
                + ",\n".join("    " + json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":")) for row in value)
                + "\n  ]"
            )
        else:
            items.append(f"  {json.dumps(key)}: " + json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2).replace("\n", "\n  "))
    payload = ("{\n" + ",\n".join(items) + "\n}\n").encode("utf-8")
    if json.loads(payload.decode("utf-8")) != document:
        raise EvidenceError("a derived document does not read back as written")
    return payload


# ---------------------------------------------------------------------------------------------
# Checks


class Checks:
    def __init__(self) -> None:
        self.results: list[dict[str, Any]] = []

    def require(self, check_id: str, statement: str, ok: bool, detail: Any = None) -> None:
        self.results.append({"id": check_id, "statement": statement, "passed": bool(ok), **({"detail": detail} if detail is not None else {})})
        if not ok:
            raise EvidenceError(f"check {check_id} failed: {statement}: {detail}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--replace", action="store_true", help="replace an earlier package of the same name")
    args = parser.parse_args()
    if PACKAGE.exists() and not args.replace:
        raise EvidenceError(f"{PACKAGE.relative_to(ROOT).as_posix()} exists; pass --replace to replace it")

    package = Package()
    checks = Checks()
    observed_at = utc_now()

    chain_id, _ = package.rpc("chain-id", "eth_chainId", [])
    checks.require("chain", "the endpoint reports Ethereum mainnet (chain id 1)", chain_id == "0x1", chain_id)
    finalized_block, finalized_path = package.rpc("finalized-block", "eth_getBlockByNumber", ["finalized", False])
    finalized = hex_int(finalized_block["number"], "finalized")
    block_tag = hex(finalized)
    evidence_block = {
        "number": finalized,
        "hash": str(finalized_block["hash"]).lower(),
        "time": iso_from_unix(hex_int(finalized_block["timestamp"], "finalized")),
        "unix": hex_int(finalized_block["timestamp"], "finalized"),
        "tag": "finalized",
        "source": finalized_path,
    }

    # The contract's creation, which bounds the log census from below.
    creation_tx, creation_tx_path = package.rpc("creation-transaction", "eth_getTransactionByHash", [CREATION_TX])
    creation_receipt, creation_receipt_path = package.rpc("creation-receipt", "eth_getTransactionReceipt", [CREATION_TX])
    creation_block = block_facts(package, "creation-block", CREATION_BLOCK)
    checks.require(
        "creation",
        "the creation receipt names the contract, succeeded, and sits in the pinned block, which the census start precedes",
        str(creation_receipt.get("contractAddress", "")).lower() == CONTRACT
        and creation_receipt.get("status") == "0x1"
        and hex_int(creation_receipt["blockNumber"], "creation") == CREATION_BLOCK
        and creation_tx.get("to") is None
        and CENSUS_FIRST_BLOCK <= CREATION_BLOCK,
        {"contractAddress": creation_receipt.get("contractAddress"), "blockNumber": creation_receipt.get("blockNumber")},
    )

    # Project state at the evidence block.
    project = acquire_project(package, block_tag)
    checks.require(
        "invocations",
        "projectTokenInfo(0) reports 10,000 invocations at the evidence block",
        project["token_info"]["invocations"] == TOKEN_COUNT,
        {"invocations": project["token_info"]["invocations"], "max_invocations": project["token_info"]["max_invocations"]},
    )

    # Hash getters on one token: tokenIdToHash(uint256), showTokenHashes(uint256), hashToTokenId(bytes32).
    by_mapping, by_mapping_path = eth_call(package, "token-id-to-hash-6529", call_data("tokenIdToHash(uint256)", 6529), block_tag, allow_error=True)
    shown, shown_path = eth_call(package, "show-token-hashes-6529", call_data("showTokenHashes(uint256)", 6529), block_tag)
    shown_hash = "0x" + str(shown).removeprefix("0x")[128:192]
    back, back_path = eth_call(package, "hash-to-token-id-6529", "0x" + selector("hashToTokenId(bytes32)") + shown_hash[2:], block_tag, allow_error=True)
    getter_check: dict[str, Any] = {
        "token_id": 6529,
        "tokenIdToHash": {"reverted": isinstance(by_mapping, dict), "source": by_mapping_path},
        "showTokenHashes": {"hash": shown_hash, "source": shown_path},
        "hashToTokenId": {"reverted": isinstance(back, dict), "source": back_path},
    }
    if not isinstance(by_mapping, dict):
        getter_check["tokenIdToHash"]["hash"] = "0x" + str(by_mapping).removeprefix("0x")[:64]
    if not isinstance(back, dict):
        getter_check["hashToTokenId"]["token_id"] = int(str(back), 16)
    checks.require(
        "hash-getters",
        "on token 6529, tokenIdToHash(6529) and hashToTokenId(showTokenHashes(6529)[0]), where the contract has them, agree with showTokenHashes",
        (getter_check["hashToTokenId"]["reverted"] or getter_check["hashToTokenId"]["token_id"] == 6529)
        and (getter_check["tokenIdToHash"]["reverted"] or getter_check["tokenIdToHash"]["hash"] == shown_hash)
        and not (getter_check["hashToTokenId"]["reverted"] and getter_check["tokenIdToHash"]["reverted"]),
        getter_check,
    )

    # Every token hash at the evidence block.
    hashes = acquire_hashes(package, block_tag)
    hash_values = [hashes[token_id][0] for token_id in range(TOKEN_COUNT)] if len(hashes) == TOKEN_COUNT else []
    checks.require(
        "hashes",
        "showTokenHashes returns one hash for each token 0 to 9,999; every hash is non-zero and no two are equal",
        sorted(hashes) == list(range(TOKEN_COUNT))
        and all(int(value, 16) != 0 for value in hash_values)
        and len(set(hash_values)) == TOKEN_COUNT,
        {"tokens_read": len(hashes), "distinct_hashes": len(set(hash_values))},
    )
    checks.require("hash-6529-batch", "the batched hash of token 6529 equals the single read", hashes[6529][0] == shown_hash, hashes[6529][0])

    # Mint and Transfer-from-zero logs from before the contract's creation to the evidence block.
    print(f"evidence block {finalized}; Mint census", flush=True)
    mint_census = census(package, "mint-census", [MINT_TOPIC, None, None, "0x" + word(PROJECT_ID)], CENSUS_FIRST_BLOCK, finalized)
    print("Transfer census", flush=True)
    transfer_census = census(package, "transfer-census", [TRANSFER_TOPIC, "0x" + word(0)], CENSUS_FIRST_BLOCK, finalized)
    mints = [decode_mint_log(log) for log in mint_census["logs"]]
    transfers = [decode_transfer_log(log) for log in transfer_census["logs"]]

    mint_ids = Counter(mint["token_id"] for mint in mints)
    checks.require(
        "one-mint-per-token",
        "the Mint census for project 0 holds exactly one Mint event for each token 0 to 9,999 and none for any other token",
        len(mints) == TOKEN_COUNT and sorted(mint_ids) == list(range(TOKEN_COUNT)) and all(mint["project_id"] == PROJECT_ID for mint in mints),
        {"mint_logs": len(mints), "distinct_tokens": len(mint_ids), "outside_range": sorted(t for t in mint_ids if not 0 <= t < TOKEN_COUNT)[:10]},
    )
    checks.require(
        "invocations-consistent",
        "in chain order (block, log index) the Mint events run token 0 to 9,999 in turn, each reporting invocations = token ID + 1",
        [mint["token_id"] for mint in mints] == list(range(TOKEN_COUNT))
        and all(mint["invocations_after_mint"] == mint["token_id"] + 1 for mint in mints),
        None,
    )
    project_zero_transfers = [t for t in transfers if t["token_id"] < PROJECT_TOKEN_SPAN]
    transfer_by_token: dict[int, dict[str, Any]] = {}
    for transfer in project_zero_transfers:
        if transfer["token_id"] in transfer_by_token:
            raise EvidenceError(f"token {transfer['token_id']} has two Transfer events from the zero address")
        transfer_by_token[transfer["token_id"]] = transfer
    checks.require(
        "one-transfer-from-zero-per-token",
        "the Transfer census holds exactly one Transfer from the zero address for each token 0 to 9,999 and none for any other project 0 token",
        sorted(transfer_by_token) == list(range(TOKEN_COUNT)),
        {"project_0_transfers_from_zero": len(project_zero_transfers), "transfers_from_zero_all_projects": len(transfers)},
    )
    unmatched = []
    for mint in mints:
        transfer = transfer_by_token[mint["token_id"]]
        if (transfer["transaction"], transfer["block"], transfer["from"], transfer["to"]) != (mint["transaction"], mint["block"], ZERO_ADDRESS, mint["recipient"]):
            unmatched.append(mint["token_id"])
    checks.require(
        "mint-matches-transfer",
        "each Mint matches a Transfer from the zero address of the same token to the same recipient in the same transaction",
        not unmatched,
        unmatched[:20],
    )
    log_index_offsets = Counter(mint["log_index"] - transfer_by_token[mint["token_id"]]["log_index"] for mint in mints)
    logs_carry_time = mint_census["meta"]["logs_carry_block_timestamp"] and transfer_census["meta"]["logs_carry_block_timestamp"]
    if logs_carry_time:
        checks.require(
            "log-times-agree",
            "each Mint log and its Transfer log carry the same blockTimestamp",
            all(mint["unix"] == transfer_by_token[mint["token_id"]]["unix"] for mint in mints),
            None,
        )

    # The pause transaction.
    pause_tx, pause_tx_path = package.rpc("pause-transaction", "eth_getTransactionByHash", [PAUSE_TX])
    pause_receipt, pause_receipt_path = package.rpc("pause-receipt", "eth_getTransactionReceipt", [PAUSE_TX])
    pause_block = block_facts(package, "pause-block", PAUSE_BLOCK)
    pause_input = str(pause_tx["input"])
    pause = {
        "transaction": PAUSE_TX,
        "block": hex_int(pause_receipt["blockNumber"], "pause"),
        "block_hash": str(pause_receipt["blockHash"]).lower(),
        "transaction_index": hex_int(pause_receipt["transactionIndex"], "pause"),
        "time": pause_block["time"],
        "unix": pause_block["unix"],
        "from": str(pause_tx["from"]).lower(),
        "to": str(pause_tx.get("to") or "").lower(),
        "selector": pause_input[:10],
        "function": "toggleProjectIsPaused(uint256)" if pause_input[:10] == TOGGLE_PAUSE_SELECTOR else None,
        "argument_project_id": int(pause_input[10:74], 16) if len(pause_input) >= 74 else None,
        "receipt_status": pause_receipt.get("status"),
        "sources": {"transaction": pause_tx_path, "receipt": pause_receipt_path, "block": pause_block["source"]},
    }
    checks.require(
        "pause",
        "the pause transaction is a successful toggleProjectIsPaused(0) on the contract, sent by the pinned address, at block 11,668,635, index 0x5f",
        pause["block"] == PAUSE_BLOCK
        and hex_int(pause_tx["blockNumber"], "pause") == PAUSE_BLOCK
        and pause["transaction_index"] == PAUSE_TX_INDEX
        and hex_int(pause_tx["transactionIndex"], "pause") == PAUSE_TX_INDEX
        and pause["from"] == PAUSE_SENDER
        and pause["to"] == CONTRACT
        and pause["function"] is not None
        and pause["argument_project_id"] == PROJECT_ID
        and pause["receipt_status"] == "0x1"
        and pause["block_hash"] == pause_block["block_hash"],
        {k: pause[k] for k in ("block", "transaction_index", "from", "to", "selector", "argument_project_id", "receipt_status")},
    )
    pause["sender_is_artist_address_at_evidence_block"] = pause["from"] == project["token_info"]["artist_address"]

    # Every mint transaction and every mint block.
    tx_hashes = list(dict.fromkeys(mint["transaction"] for mint in mints))
    print(f"{len(tx_hashes)} mint transactions", flush=True)
    txs = acquire_transactions(package, tx_hashes)
    block_numbers = sorted({mint["block"] for mint in mints})
    print(f"{len(block_numbers)} mint blocks", flush=True)
    # When the logs carry blockTimestamp, the block headers are a cross-check and their full objects are
    # not retained (see MINT_BLOCKS_WHY); otherwise the headers are the source of each mint's time and
    # are kept as raw pairs.
    retain_blocks = not logs_carry_time
    blocks, block_refs = acquire_blocks(package, block_numbers, retain=retain_blocks)

    mints_per_tx = Counter(mint["transaction"] for mint in mints)
    tx_mismatch = []
    for mint in mints:
        tx, _ = txs[mint["transaction"]]
        if (
            hex_int(tx["blockNumber"], "tx") != mint["block"]
            or hex_int(tx["transactionIndex"], "tx") != mint["transaction_index"]
            or str(tx["blockHash"]).lower() != mint["block_hash"]
        ):
            tx_mismatch.append(mint["token_id"])
    checks.require(
        "transactions",
        "each mint transaction's block number, block hash and transaction index match its Mint log",
        not tx_mismatch,
        tx_mismatch[:20],
    )
    block_mismatch = []
    for mint in mints:
        header, _ = blocks[mint["block"]]
        if header["hash"].lower() != mint["block_hash"] or ("unix" in mint and header["unix"] != mint["unix"]):
            block_mismatch.append(mint["token_id"])
    checks.require(
        "block-headers",
        "each mint block header's hash matches the Mint log, and its timestamp matches the log's blockTimestamp where the log carries one",
        not block_mismatch,
        block_mismatch[:20],
    )
    if retain_blocks:
        block_source: dict[int, str] = {number: ref for number, (_, ref) in blocks.items()}
        block_headers_summary: dict[str, Any] = {"count": len(blocks), "raw_retained": True, "batches": block_refs}
    else:
        package.write(MINT_BLOCKS_PATH, lines_json(mint_blocks_document(blocks, block_refs), ("batches", "blocks")), "application/json")
        block_source = {number: MINT_BLOCKS_PATH for number in blocks}
        block_headers_summary = mint_blocks_summary(blocks, block_refs)

    # Rows.
    sources: list[str] = []
    source_index: dict[str, int] = {}

    def src(path: str) -> int:
        if path not in source_index:
            source_index[path] = len(sources)
            sources.append(path)
        return source_index[path]

    rows = []
    value_checks = {"single_mint_direct": 0, "single_mint_direct_equal": 0, "mismatches": []}
    for mint in mints:
        token_id = mint["token_id"]
        tx, tx_path = txs[mint["transaction"]]
        header, _ = blocks[mint["block"]]
        unix = mint.get("unix", header["unix"])
        transfer = transfer_by_token[token_id]
        tx_to = str(tx.get("to") or "").lower()
        tx_input = str(tx["input"])
        tx_selector = tx_input[:10] if len(tx_input) >= 10 else tx_input
        method = METHODS.get(tx_selector, "other") if tx_to == CONTRACT else "other"
        tx_value = str(hex_int(tx["value"], "tx"))
        if mints_per_tx[mint["transaction"]] == 1:
            if tx_to == CONTRACT:
                value_checks["single_mint_direct"] += 1
                value_checks["single_mint_direct_equal"] += int(tx_value == mint["value_wei"])
            if tx_value != mint["value_wei"]:
                value_checks["mismatches"].append(
                    {"token_id": token_id, "transaction": mint["transaction"], "transaction_to": tx_to, "mint_event_value_wei": mint["value_wei"], "transaction_value_wei": tx_value}
                )
        phase = "public" if (mint["block"], mint["transaction_index"]) < (PAUSE_BLOCK, PAUSE_TX_INDEX) else "reserved"
        rows.append(
            {
                "token_id": token_id,
                "hash": hashes[token_id][0],
                "phase": phase,
                "mint": {
                    "block": mint["block"],
                    "time": iso_from_unix(unix),
                    "unix": unix,
                    "transaction": mint["transaction"],
                    "transaction_index": mint["transaction_index"],
                    "log_index": mint["log_index"],
                    "recipient": mint["recipient"],
                    "sender": str(tx["from"]).lower(),
                    "method": method,
                    "selector": tx_selector,
                    "value_wei": mint["value_wei"],
                },
                "sources": [src(hashes[token_id][1]), src(mint["response_path"]), src(transfer["response_path"]), src(tx_path), src(block_source[mint["block"]])],
            }
        )

    row_6529 = rows[6529]
    checks.require(
        "token-6529",
        "token 6529: hash, block 11,658,972, transaction 0x321dd57f..., 0.035 ETH, minted 2021-01-15T09:50:07Z",
        row_6529["hash"] == CHECK_6529["hash"]
        and row_6529["mint"]["block"] == CHECK_6529["block"]
        and row_6529["mint"]["transaction"].startswith(CHECK_6529["transaction_prefix"])
        and row_6529["mint"]["value_wei"] == CHECK_6529["value_wei"]
        and row_6529["mint"]["time"] == CHECK_6529["time"],
        row_6529,
    )
    phases = Counter(row["phase"] for row in rows)
    public_rows = [row for row in rows if row["phase"] == "public"]
    reserved_rows = [row for row in rows if row["phase"] == "reserved"]
    checks.require(
        "phases-contiguous",
        "every public mint precedes every reserved mint, so the pause splits the token range in two",
        not public_rows or not reserved_rows or public_rows[-1]["token_id"] + 1 == reserved_rows[0]["token_id"],
        {"public": phases["public"], "reserved": phases["reserved"]},
    )

    token_set = {
        "schema": SCHEMA_ID,
        "contract": CAIP19_CONTRACT,
        "chain_id": 1,
        "project_id": PROJECT_ID,
        "token_count": len(rows),
        "token_id_rule": "On this contract a token ID is the project ID times 1,000,000 plus the invocation number; for project 0 the token ID is the invocation number.",
        "evidence_block": {k: evidence_block[k] for k in ("number", "hash", "time", "unix")},
        "evidence_block_source": evidence_block["source"],
        "script": {k: project["script"][k] for k in ("read", "path", "sha256", "characters", "utf8_bytes", "source")},
        "hash_read": {
            "read": "showTokenHashes(uint256), the contract's public hash getter; the contract has no tokenIdToHash getter",
            "block": finalized,
            "hashes_per_token": project["script_info"]["hashes_per_token"],
        },
        "pause_transaction": {k: pause[k] for k in ("transaction", "block", "transaction_index", "time", "unix", "from", "sources")},
        "phase_rule": "public: the mint transaction comes before the pause transaction in chain order (block number, then transaction index); reserved: it comes after",
        "phase_counts": {"public": phases["public"], "reserved": phases["reserved"]},
        "row_fields": TOKEN_SET_ROW_FIELDS,
        "source_columns": TOKEN_SET_SOURCE_COLUMNS,
        "sources_note": TOKEN_SET_SOURCES_NOTE,
        "sources": sources,
        "tokens": rows,
    }
    token_set_bytes = token_set_json(token_set)
    if json.loads(token_set_bytes.decode("utf-8")) != token_set:
        raise EvidenceError("token-set.json does not read back as written")
    for path in sources:
        if path not in package.files:
            raise EvidenceError(f"token-set source {path} is not in the package")
    package.write("derived/token-set.json", token_set_bytes, "application/json")

    script_bytes = (ROOT / SCRIPT_RELATIVE).read_bytes()
    carries_cr = sorted(path for path, (payload, _) in package.files.items() if b"\r" in payload)
    summary = {
        "package": PACKAGE_NAME,
        "observed_at": observed_at,
        "generator": {"path": SCRIPT_RELATIVE, "sha256": "sha256:" + sha256(script_bytes)},
        "endpoint": PRIMARY_RPC_URL,
        "endpoint_note": "Every read went to this endpoint. State reads are eth_call at the evidence block; no historical state was read.",
        "chain_id": 1,
        "contract": CAIP19_CONTRACT,
        "project_id": PROJECT_ID,
        "evidence_block": evidence_block,
        "contract_creation": {
            "transaction": CREATION_TX,
            "block": CREATION_BLOCK,
            "time": creation_block["time"],
            "sources": {"transaction": creation_tx_path, "receipt": creation_receipt_path, "block": creation_block["source"]},
        },
        "project": project,
        "hash_getters_on_token_6529": getter_check,
        "pause": pause,
        "census": {"mint": mint_census["meta"], "transfer_from_zero": transfer_census["meta"]},
        "logs_carry_block_timestamp": logs_carry_time,
        "mint_minus_transfer_log_index": dict(sorted(log_index_offsets.items())),
        "token_count": len(rows),
        "phase_counts": dict(phases),
        "mint_transactions": len(tx_hashes),
        "mint_blocks": len(block_numbers),
        "mint_block_headers": block_headers_summary,
        "mints_per_transaction": dict(sorted(Counter(mints_per_tx.values()).items())),
        "transaction_targets": dict(Counter(str(txs[h][0].get("to") or "").lower() for h in tx_hashes)),
        "methods_by_phase": {phase: dict(Counter(row["mint"]["method"] for row in rows if row["phase"] == phase)) for phase in ("public", "reserved")},
        "value_check": {
            "rule": "for a transaction that mints one token, the Mint event's _value is compared with the transaction value",
            **{k: v for k, v in value_checks.items() if k != "mismatches"},
            "mismatch_count": len(value_checks["mismatches"]),
            "mismatches": value_checks["mismatches"],
        },
        "files_with_cr_bytes": carries_cr,
        "token_6529": row_6529,
        "derived": derived_summary(token_set_bytes, project["script"]["path"], None if retain_blocks else package.files[MINT_BLOCKS_PATH][0]),
        "checks": checks.results,
        "calls": package.calls,
        "non_claims": [
            "Event lineage and custody are not a legal title chain.",
            "No person or organization is inferred from any address.",
            "A Mint event does not show whether the recipient paid, received a gift, or acted for someone else.",
            "The phase is the chain order of each mint relative to the pause transaction; it states nothing about who could mint or why.",
            "No visual trait is computed here.",
        ],
    }
    entries = package.finish(summary)
    total = sum(entry["size"] for entry in entries)
    print(f"wrote {len(entries) + 2} files ({total:,} bytes) to {PACKAGE.relative_to(ROOT).as_posix()}; evidence block {finalized}; public {phases['public']}, reserved {phases['reserved']}")
    return 0


def token_set_json(token_set: dict[str, Any]) -> bytes:
    """Pretty-print the head of the token set and write each source path and token row on one line."""
    if list(token_set)[-2:] != ["sources", "tokens"]:
        raise EvidenceError("token set must end with sources and tokens")
    return lines_json(token_set, ("sources", "tokens"))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except EvidenceError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
