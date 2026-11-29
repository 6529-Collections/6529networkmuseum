#!/usr/bin/env python3
"""Acquire the decision and custody evidence for The Assembly Collection.

This is an evidence acquisition tool, not an accession decision.  It reads:

* the Museum Wave drop that carried proposal 1623969 and its public decision
  state, retained as a public-safe projection with the exact text of every
  part;
* the Ethereum mainnet transfers that delivered the 160 scheduled tokens from
  the donor address to the Museum custody address, discovered by bounded
  ``eth_getLogs`` reads and confirmed against each transaction receipt;
* ``ownerOf`` (ERC-721) and ``balanceOf`` (ERC-1155) for every scheduled token
  at one finalized block hash.

Every JSON-RPC response is retained byte for byte.  The output proves the
observed governance and chain state only.  It does not establish title,
copyright, display terms, condition, preservation or accession.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import ssl
import stat
import sys
import time

from safe_fetch import SafeHTTPSFetcher, _PinnedHTTPSConnection


ROOT = Path(__file__).resolve().parents[1]
WAVE_OUTPUT = ROOT / "evidence" / "assembly-collection-wave"
CUSTODY_OUTPUT = ROOT / "evidence" / "assembly-collection-custody"
ACCESSION_ID = "6529NM.2026.007"
PROPOSAL_ID = "6529NM-PG-2026-004"
WAVE_ID = "5f207393-5418-4a75-8738-e40edb44a94d"
DROP_ID = "0092c0c3-8e89-467d-b890-5995423b5aac"
DROP_SERIAL = 1623969
API_ROOT = "https://api.6529.io/api"
RPC_URL = "https://rpc1.6529.io"
USER_AGENT = "6529-Network-Museum/assembly-collection-evidence-v1"
MUSEUM = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
DONOR = "0x6daa633c23615a29471deafae351727867e7dad1"
# The delivery window observed for the gift: the first and last block that
# carried a scheduled transfer.  The log reads are bounded to it, which keeps
# every read inside the provider's 2,000-block log limit.
FIRST_BLOCK = 26_519_876
LAST_BLOCK = 26_520_524
ERC721_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
ERC1155_SINGLE = "0xc3d58168c5ae7397731d063d5bbf3d657854427343f4c083240f7aacaa2d0f62"
ERC1155_BATCH = "0x4a39dc06d4c0dbc64b70af90fd698a233a518aa5d07e595d983b8c0526c8f7fb"
OWNER_OF = "6352211e"
GET_APPROVED = "081812fc"
BALANCE_OF_1155 = "00fdd58e"
ZERO_ADDRESS = "0x" + "0" * 40
CAIP19 = re.compile(r"`(eip155:1/(erc721|erc1155):(0x[0-9a-f]{40})/([0-9]+))`")
SCHEDULE_ITEM = re.compile(r"^([0-9]+)\. \*\*(.+?)\*\*$")
# Fields kept from the public drop response.  Rater, reaction and viewer
# projections are left out: the record needs the decision, not the profiles of
# the people who voted or reacted.
DROP_FIELDS = (
    "id",
    "serial_no",
    "drop_type",
    "title",
    "parts_count",
    "created_at",
    "updated_at",
    "rating",
    "realtime_rating",
    "raters_count",
    "winning_context",
    "is_signed",
    "is_author_signed",
)
AUTHOR_FIELDS = ("id", "handle", "classification", "primary_address")
WAVE_FIELDS = ("id", "name", "voting_credit_type", "voting_credit_scope", "voting_period_start", "voting_period_end")
# Wave configuration fields kept from the public wave response; group member
# and admin projections are left out.
WAVE_VOTING_FIELDS = ("credit_type", "credit_scope", "credit_category", "forbid_negative_votes", "period", "signature_required")
WAVE_RULE_FIELDS = (
    "type",
    "winning_threshold",
    "winning_threshold_min_duration_ms",
    "time_lock_ms",
    "decisions_strategy",
    "max_winners",
    "no_of_decisions_done",
)


def http10_connection_factory(endpoint, resolved, policy):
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


class EvidenceError(RuntimeError):
    """Raised when the exact evidence boundary cannot be established."""


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def iso_from_ms(value: int) -> str:
    return datetime.fromtimestamp(value / 1000, UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def iso_from_hex_seconds(value: str) -> str:
    return datetime.fromtimestamp(int(value, 16), UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical_json(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def prepare_output(path: Path) -> None:
    if path.exists():
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise EvidenceError("evidence output cannot be a link or reparse point")
        if any(path.iterdir()):
            raise EvidenceError(f"evidence output must be empty: {path.relative_to(ROOT).as_posix()}")
    else:
        path.mkdir(parents=True)


def write_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def fetch(url: str, *, method: str = "GET", body: bytes | None = None) -> tuple[bytes, dict[str, object]]:
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    last_error: Exception | None = None
    for attempt in range(4):
        time.sleep(0.25 + attempt)
        try:
            result = FETCHER.fetch(
                url,
                method=method,
                body=body,
                headers=headers,
                expires_at=datetime.now(UTC) + timedelta(seconds=45),
            )
        except Exception as exc:  # transport failures are retried, then refused
            last_error = exc
            continue
        if result.observation.status == 200:
            return result.body, result.observation.to_dict()
        last_error = EvidenceError(f"{url}: HTTP {result.observation.status}")
    raise EvidenceError(f"fetch failed after retries: {last_error}")


RPC_SEQUENCE = 0


def rpc(method: str, params: list[object]) -> tuple[bytes, bytes, object, dict[str, object]]:
    global RPC_SEQUENCE
    RPC_SEQUENCE += 1
    request = {"jsonrpc": "2.0", "id": RPC_SEQUENCE, "method": method, "params": params}
    body = canonical_json(request)
    response_bytes, transport = fetch(RPC_URL, method="POST", body=body)
    try:
        response = json.loads(response_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"{method}: response is not JSON") from exc
    if not isinstance(response, dict) or response.get("jsonrpc") != "2.0" or response.get("id") != RPC_SEQUENCE:
        raise EvidenceError(f"{method}: malformed JSON-RPC response")
    if "error" in response:
        raise EvidenceError(f"{method}: {response['error']}")
    return body, response_bytes, response.get("result"), transport


class RawStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.entries: list[dict[str, object]] = []
        self.seen: set[str] = set()

    def keep(self, category: str, request: bytes | None, response: bytes, transport: dict[str, object], media_type: str = "application/json") -> dict[str, object]:
        digest = sha256(response)
        suffix = ".json" if media_type == "application/json" else ".txt"
        relative = Path("raw") / category / f"sha256-{digest}{suffix}"
        if relative.as_posix() not in self.seen:
            write_bytes(self.root / relative, response)
            self.seen.add(relative.as_posix())
        entry: dict[str, object] = {
            "path": relative.as_posix(),
            "sha256": f"sha256:{digest}",
            "size": len(response),
            "byte_mode": "raw",
            "media_type": media_type,
            "observed_at": transport.get("observed_at"),
            "endpoint": transport.get("canonical_url"),
        }
        if request is not None:
            entry["request_sha256"] = f"sha256:{sha256(request)}"
            entry["request"] = json.loads(request.decode("utf-8"))
        self.entries.append(entry)
        return entry


def word(value: object) -> int:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) != 66:
        raise EvidenceError("ABI result is not one 32-byte word")
    return int(value, 16)


def address_word(value: object) -> str:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) != 66:
        raise EvidenceError("ABI result is not one 32-byte word")
    return "0x" + value[-40:].lower()


def topic_address(value: str) -> str:
    return "0x" + value[-40:].lower()


def padded(address: str) -> str:
    return "0x" + address[2:].rjust(64, "0")


def acquire_wave() -> dict[str, object]:
    prepare_output(WAVE_OUTPUT)
    drop_bytes, drop_transport = fetch(f"{API_ROOT}/drops/{DROP_ID}")
    drop = json.loads(drop_bytes.decode("utf-8"))
    if drop.get("id") != DROP_ID or drop.get("serial_no") != DROP_SERIAL:
        raise EvidenceError("drop identity differs from proposal 1623969")
    if (drop.get("wave") or {}).get("id") != WAVE_ID:
        raise EvidenceError("drop is not in the 6529 Network Museum Wave")
    wave_bytes, wave_transport = fetch(f"{API_ROOT}/waves/{WAVE_ID}")
    wave = json.loads(wave_bytes.decode("utf-8"))

    parts = drop.get("parts")
    if not isinstance(parts, list) or len(parts) != drop.get("parts_count"):
        raise EvidenceError("drop parts are incomplete")
    part_refs = []
    for part in parts:
        content = part.get("content")
        if not isinstance(content, str):
            raise EvidenceError("drop part content is missing")
        raw = content.encode("utf-8")
        relative = Path("parts") / f"part-{part['part_id']}.txt"
        write_bytes(WAVE_OUTPUT / relative, raw)
        part_refs.append(
            {
                "part_id": part["part_id"],
                "path": relative.as_posix(),
                "content_sha256": f"sha256:{sha256(raw)}",
                "utf8_bytes": len(raw),
                "utf16_code_units": len(content.encode("utf-16-le")) // 2,
                "media_count": len(part.get("media") or []),
                "attachment_count": len(part.get("attachments") or []),
            }
        )
    bundle = canonical_json([{"part_id": item["part_id"], "content_sha256": item["content_sha256"]} for item in part_refs])

    projection = {key: drop.get(key) for key in DROP_FIELDS}
    projection["author"] = {key: (drop.get("author") or {}).get(key) for key in AUTHOR_FIELDS}
    projection["wave"] = {key: (drop.get("wave") or {}).get(key) for key in WAVE_FIELDS}
    projection["parts"] = [
        {"part_id": part["part_id"], "content": part["content"], "media": part.get("media") or [], "attachments": part.get("attachments") or []}
        for part in parts
    ]
    projection_bytes = pretty_json(projection)
    write_bytes(WAVE_OUTPUT / "drop-projection.json", projection_bytes)

    voting = wave.get("voting") or {}
    rules = wave.get("wave") or {}
    wave_projection = {
        "id": wave.get("id"),
        "name": wave.get("name"),
        "voting": {key: voting.get(key) for key in WAVE_VOTING_FIELDS},
        "wave": {key: rules.get(key) for key in WAVE_RULE_FIELDS},
    }
    wave_projection_bytes = pretty_json(wave_projection)
    write_bytes(WAVE_OUTPUT / "wave-configuration-projection.json", wave_projection_bytes)

    winning = drop.get("winning_context") or {}
    summary = {
        "record_type": "ASSEMBLY_COLLECTION_WAVE_READBACK",
        "proposal_id": PROPOSAL_ID,
        "accession_id": ACCESSION_ID,
        "observed_at": drop_transport.get("observed_at"),
        "method": "Unauthenticated public API GET through the repository's guarded HTTPS fetcher.",
        "drop": {
            "endpoint": f"{API_ROOT}/drops/{DROP_ID}",
            "drop_id": drop.get("id"),
            "serial_no": drop.get("serial_no"),
            "drop_type": drop.get("drop_type"),
            "title": drop.get("title"),
            "author_handle": (drop.get("author") or {}).get("handle"),
            "author_primary_address": (drop.get("author") or {}).get("primary_address"),
            "created_at": iso_from_ms(drop["created_at"]),
            "decision_time": iso_from_ms(winning["decision_time"]) if isinstance(winning.get("decision_time"), int) else None,
            "decision_place": winning.get("place"),
            "rating": drop.get("rating"),
            "realtime_rating": drop.get("realtime_rating"),
            "raters_count": drop.get("raters_count"),
            "is_signed": drop.get("is_signed"),
            "parts_count": drop.get("parts_count"),
            "parts": part_refs,
            "content_bundle_sha256": f"sha256:{sha256(bundle)}",
            "content_bundle_definition": "SHA-256 of the compact sorted-key JSON array of {part_id, content_sha256} in part order; each content_sha256 is SHA-256 over the exact UTF-8 bytes of that part's content.",
            "full_response_sha256": f"sha256:{sha256(drop_bytes)}",
            "full_response_size": len(drop_bytes),
            "full_response_retention": "not_retained: the full response also carries rater, reaction and viewer profile projections that this record does not need; drop-projection.json keeps every decision field and the exact text of every part.",
            "transport": drop_transport,
        },
        "wave": {
            "endpoint": f"{API_ROOT}/waves/{WAVE_ID}",
            "full_response_sha256": f"sha256:{sha256(wave_bytes)}",
            "full_response_size": len(wave_bytes),
            "full_response_retention": "not_retained: wave-configuration-projection.json keeps the voting and decision configuration.",
            "transport": wave_transport,
        },
        "retained": {
            "drop_projection": {"path": "drop-projection.json", "sha256": f"sha256:{sha256(projection_bytes)}", "size": len(projection_bytes)},
            "wave_configuration_projection": {
                "path": "wave-configuration-projection.json",
                "sha256": f"sha256:{sha256(wave_projection_bytes)}",
                "size": len(wave_projection_bytes),
            },
        },
        "limitations": [
            "The readback records the public decision state at the observation time; the Museum did not observe the drop while it was open.",
            "Selection by the Wave is not formal acceptance, title, custody, rights, condition, preservation or accession.",
        ],
    }
    write_bytes(WAVE_OUTPUT / "summary.json", pretty_json(summary))
    write_manifest(WAVE_OUTPUT)
    return {"summary": summary, "projection": projection}


def schedule_from_projection(projection: dict[str, object]) -> list[dict[str, object]]:
    parts = projection["parts"]
    text = parts[-1]["content"]  # type: ignore[index]
    lines = [line.strip() for line in str(text).splitlines() if line.strip()]
    schedule: list[dict[str, object]] = []
    pending: tuple[int, str] | None = None
    for line in lines:
        item = SCHEDULE_ITEM.match(line)
        if item:
            pending = (int(item.group(1)), item.group(2))
            continue
        caip = CAIP19.fullmatch(line)
        if caip and pending is not None:
            number, title = pending
            schedule.append(
                {
                    "schedule_number": number,
                    "schedule_title": title,
                    "caip19": caip.group(1),
                    "token_standard": "ERC-721" if caip.group(2) == "erc721" else "ERC-1155",
                    "contract": caip.group(3),
                    "token_id": caip.group(4),
                }
            )
            pending = None
    if [item["schedule_number"] for item in schedule] != list(range(1, 161)):
        raise EvidenceError("the gift schedule does not parse as items 1 through 160")
    if len({item["caip19"] for item in schedule}) != 160:
        raise EvidenceError("the gift schedule repeats a token")
    for item in schedule:
        item["object_id"] = f"{ACCESSION_ID}.{item['schedule_number']:03d}"
    return schedule


def decode_uint_array(data: str, offset_word: int) -> list[int]:
    raw = data[2:]
    start = int(raw[offset_word * 64:(offset_word + 1) * 64], 16) * 2
    length = int(raw[start:start + 64], 16)
    return [int(raw[start + 64 + index * 64:start + 128 + index * 64], 16) for index in range(length)]


def acquire_custody(schedule: list[dict[str, object]]) -> dict[str, object]:
    prepare_output(CUSTODY_OUTPUT)
    store = RawStore(CUSTODY_OUTPUT)

    request, response, result, transport = rpc("eth_chainId", [])
    if result != "0x1":
        raise EvidenceError(f"RPC is not Ethereum mainnet: {result!r}")
    store.keep("chain", request, response, transport)

    request, response, finalized, transport = rpc("eth_getBlockByNumber", ["finalized", False])
    if not isinstance(finalized, dict):
        raise EvidenceError("finalized tag did not return a block")
    finalized_number = int(finalized["number"], 16)
    if finalized_number < LAST_BLOCK:
        raise EvidenceError("the finalized block precedes the delivery window")
    store.keep("finalized-block", request, response, transport)
    finalized_hash = finalized["hash"]
    selector = {"blockHash": finalized_hash, "requireCanonical": True}

    logs: list[dict[str, object]] = []
    log_filters = (
        ("logs-erc721-transfer", [ERC721_TRANSFER, padded(DONOR), padded(MUSEUM)]),
        ("logs-erc1155-single", [ERC1155_SINGLE, None, padded(DONOR), padded(MUSEUM)]),
        ("logs-erc1155-batch", [ERC1155_BATCH, None, padded(DONOR), padded(MUSEUM)]),
    )
    for category, topics in log_filters:
        params = [{"fromBlock": hex(FIRST_BLOCK), "toBlock": hex(LAST_BLOCK), "topics": topics}]
        request, response, result, transport = rpc("eth_getLogs", params)
        if not isinstance(result, list):
            raise EvidenceError(f"{category}: no log list")
        store.keep(category, request, response, transport)
        logs.extend(result)

    by_key = {(str(item["contract"]), str(item["token_id"])): item for item in schedule}
    deliveries: dict[tuple[str, str], dict[str, object]] = {}
    for log in logs:
        topics = [str(topic).lower() for topic in log["topics"]]
        contract = str(log["address"]).lower()
        if topics[0] == ERC721_TRANSFER:
            if len(topics) != 4:
                continue  # an ERC-20 Transfer shares the topic; it is not a token delivery
            pairs = [(str(int(topics[3], 16)), 1)]
            standard = "ERC-721"
        elif topics[0] == ERC1155_SINGLE:
            data = str(log["data"])[2:]
            pairs = [(str(int(data[0:64], 16)), int(data[64:128], 16))]
            standard = "ERC-1155"
        else:
            ids = decode_uint_array(str(log["data"]), 0)
            values = decode_uint_array(str(log["data"]), 1)
            pairs = [(str(token), value) for token, value in zip(ids, values)]
            standard = "ERC-1155"
        for token_id, value in pairs:
            key = (contract, token_id)
            if key not in by_key:
                raise EvidenceError(f"delivered token is not in the gift schedule: {contract}/{token_id}")
            if key in deliveries:
                raise EvidenceError(f"token delivered more than once: {contract}/{token_id}")
            if value != 1:
                raise EvidenceError(f"token delivered with quantity {value}: {contract}/{token_id}")
            if by_key[key]["token_standard"] != standard:
                raise EvidenceError(f"token standard differs from the schedule: {contract}/{token_id}")
            deliveries[key] = {
                "transaction_hash": str(log["transactionHash"]).lower(),
                "block_number": int(str(log["blockNumber"]), 16),
                "log_index": int(str(log["logIndex"]), 16),
                "event": "Transfer" if standard == "ERC-721" else ("TransferSingle" if topics[0] == ERC1155_SINGLE else "TransferBatch"),
                "quantity": value,
            }
    missing = sorted(set(by_key) - set(deliveries))
    if missing:
        raise EvidenceError(f"scheduled tokens without a delivery log: {missing[:5]}")

    receipts: dict[str, dict[str, object]] = {}
    blocks: dict[int, dict[str, object]] = {}
    for tx_hash in sorted({str(item["transaction_hash"]) for item in deliveries.values()}):
        request, response, receipt, transport = rpc("eth_getTransactionReceipt", [tx_hash])
        if not isinstance(receipt, dict) or str(receipt.get("transactionHash")).lower() != tx_hash:
            raise EvidenceError(f"receipt missing for {tx_hash}")
        if receipt.get("status") != "0x1":
            raise EvidenceError(f"receipt did not succeed: {tx_hash}")
        ref = store.keep("receipts", request, response, transport)
        block_number = int(str(receipt["blockNumber"]), 16)
        receipts[tx_hash] = {
            "receipt": receipt,
            "raw": ref["path"],
            "block_number": block_number,
            "block_hash": str(receipt["blockHash"]).lower(),
            "from": str(receipt.get("from", "")).lower(),
            "to": str(receipt.get("to", "")).lower(),
            "status": receipt["status"],
        }
        if block_number not in blocks:
            request, response, block, transport = rpc("eth_getBlockByNumber", [hex(block_number), False])
            if not isinstance(block, dict):
                raise EvidenceError(f"block missing: {block_number}")
            ref = store.keep("transfer-blocks", request, response, transport)
            blocks[block_number] = {"hash": str(block["hash"]).lower(), "timestamp": iso_from_hex_seconds(block["timestamp"]), "raw": ref["path"]}
        if blocks[block_number]["hash"] != receipts[tx_hash]["block_hash"]:
            raise EvidenceError(f"receipt block hash differs from the canonical block: {tx_hash}")

    for key, delivery in deliveries.items():
        receipt = receipts[str(delivery["transaction_hash"])]["receipt"]
        matching = [
            log for log in receipt.get("logs", [])  # type: ignore[union-attr]
            if int(str(log.get("logIndex")), 16) == delivery["log_index"] and str(log.get("address", "")).lower() == key[0]
        ]
        if len(matching) != 1:
            raise EvidenceError(f"receipt does not carry the delivery log for {key}")

    objects: list[dict[str, object]] = []
    for item in schedule:
        key = (str(item["contract"]), str(item["token_id"]))
        delivery = deliveries[key]
        receipt = receipts[str(delivery["transaction_hash"])]
        token = int(str(item["token_id"]))
        state: dict[str, object] = {}
        if item["token_standard"] == "ERC-721":
            request, response, result, transport = rpc("eth_call", [{"to": key[0], "data": "0x" + OWNER_OF + f"{token:064x}"}, selector])
            owner = address_word(result)
            state["owner_of"] = owner
            state["owner_of_raw"] = store.keep("owner-of", request, response, transport)["path"]
            request, response, result, transport = rpc("eth_call", [{"to": key[0], "data": "0x" + GET_APPROVED + f"{token:064x}"}, selector])
            approved = address_word(result)
            state["token_level_approved_operator"] = approved
            state["get_approved_raw"] = store.keep("get-approved", request, response, transport)["path"]
            verified = owner == MUSEUM
        else:
            balances = {}
            for label, holder in (("museum", MUSEUM), ("donor", DONOR)):
                data = "0x" + BALANCE_OF_1155 + holder[2:].rjust(64, "0") + f"{token:064x}"
                request, response, result, transport = rpc("eth_call", [{"to": key[0], "data": data}, selector])
                balances[label] = word(result)
                state[f"balance_of_{label}_raw"] = store.keep(f"balance-of-{label}", request, response, transport)["path"]
            state["balance_of_museum"] = balances["museum"]
            state["balance_of_donor"] = balances["donor"]
            verified = balances["museum"] >= 1
        if not verified:
            raise EvidenceError(f"Museum custody not verified for {item['object_id']}")
        objects.append(
            {
                "object_id": item["object_id"],
                "schedule_number": item["schedule_number"],
                "schedule_title": item["schedule_title"],
                "caip19": item["caip19"],
                "token_standard": item["token_standard"],
                "contract": key[0],
                "token_id": item["token_id"],
                "transaction_hash": delivery["transaction_hash"],
                "block_number": delivery["block_number"],
                "block_hash": blocks[int(delivery["block_number"])]["hash"],
                "block_time": blocks[int(delivery["block_number"])]["timestamp"],
                "log_index": delivery["log_index"],
                "event": delivery["event"],
                "quantity": delivery["quantity"],
                "transaction_from": receipt["from"],
                "receipt_status": receipt["status"],
                "custody_verified_at_finalized_block": True,
                **state,
            }
        )

    request, response, after, transport = rpc("eth_getBlockByNumber", ["finalized", False])
    if not isinstance(after, dict):
        raise EvidenceError("finalized tag did not return a block after the reads")
    store.keep("finalized-block-after", request, response, transport)
    canonical_request, canonical_response, canonical, transport = rpc("eth_getBlockByNumber", [hex(finalized_number), False])
    if not isinstance(canonical, dict) or str(canonical.get("hash")).lower() != str(finalized_hash).lower():
        raise EvidenceError("the state block is no longer canonical")
    store.keep("state-block-recheck", canonical_request, canonical_response, transport)

    transactions = []
    for tx_hash, receipt in sorted(receipts.items(), key=lambda pair: (pair[1]["block_number"], pair[0])):
        carried = sorted((item for item in objects if item["transaction_hash"] == tx_hash), key=lambda item: item["log_index"])
        transactions.append(
            {
                "transaction_hash": tx_hash,
                "block_number": receipt["block_number"],
                "block_hash": receipt["block_hash"],
                "block_time": blocks[int(receipt["block_number"])]["timestamp"],
                "transaction_from": receipt["from"],
                "transaction_to": receipt["to"],
                "receipt_status": receipt["status"],
                "transfer_count": len(carried),
                "logs": [{"object_id": item["object_id"], "log_index": item["log_index"]} for item in carried],
                "receipt_raw": receipt["raw"],
            }
        )

    erc721 = [item for item in objects if item["token_standard"] == "ERC-721"]
    erc1155 = [item for item in objects if item["token_standard"] == "ERC-1155"]
    summary = {
        "record_type": "ASSEMBLY_COLLECTION_CUSTODY_OBSERVATION",
        "record_id": f"{ACCESSION_ID}.CUSTODY-EVIDENCE-01",
        "accession_id": ACCESSION_ID,
        "proposal_id": PROPOSAL_ID,
        "observed_at": now(),
        "network": "Ethereum mainnet",
        "chain_id": "eip155:1",
        "rpc_endpoint": RPC_URL,
        "museum_address": MUSEUM,
        "museum_ens": "networkmuseum.6529.eth",
        "donor_address": DONOR,
        "delivery_window": {
            "first_block": FIRST_BLOCK,
            "last_block": LAST_BLOCK,
            "first_block_time": transactions[0]["block_time"],
            "last_block_time": transactions[-1]["block_time"],
        },
        "finalized_block": {"number": finalized_number, "hash": finalized_hash, "timestamp": iso_from_hex_seconds(finalized["timestamp"])},
        "state_selector": selector,
        "counts": {
            "scheduled_tokens": len(schedule),
            "delivered_tokens": len(deliveries),
            "missing_from_delivery": 0,
            "delivered_outside_schedule": 0,
            "transactions": len(transactions),
            "erc721_tokens": len(erc721),
            "erc1155_tokens": len(erc1155),
            "contracts": len({item["contract"] for item in objects}),
        },
        "assertions": {
            "every_scheduled_token_has_exactly_one_delivery_log": True,
            "no_delivery_log_outside_the_schedule": True,
            "every_delivery_moved_one_unit_from_donor_to_museum": True,
            "every_receipt_succeeded": True,
            "every_receipt_block_is_canonical": True,
            "every_erc721_owner_is_the_museum": all(item.get("owner_of") == MUSEUM for item in erc721),
            "every_erc1155_museum_balance_is_at_least_one": all(int(item.get("balance_of_museum", 0)) >= 1 for item in erc1155),
            "every_erc1155_donor_balance_is_zero": all(int(item.get("balance_of_donor", 1)) == 0 for item in erc1155),
            "erc721_token_level_approvals_are_zero": all(item.get("token_level_approved_operator") == ZERO_ADDRESS for item in erc721),
            "all_state_reads_share_one_finalized_block_hash": True,
        },
        "transactions": transactions,
        "objects": objects,
        "raw_evidence": store.entries,
        "limitations": [
            "This package proves the retained transfer receipts, the delivery logs and the custody state at one finalized block.",
            "Custody is separate from legal title, copyright, display terms, condition, preservation and accession.",
            "The gift schedule, the Wave decision and the Museum's acceptance record supply the authority evidence.",
        ],
    }
    write_bytes(CUSTODY_OUTPUT / "summary.json", pretty_json(summary))
    write_manifest(CUSTODY_OUTPUT)
    return summary


def write_manifest(root: Path) -> None:
    entries = []
    for path in sorted(item for item in root.rglob("*") if item.is_file() and item.name != "manifest.json"):
        payload = path.read_bytes()
        relative = path.relative_to(root).as_posix()
        entries.append(
            {
                "path": relative,
                "sha256": sha256(payload),
                "size": len(payload),
                "media_type": "application/json" if relative.endswith(".json") else "text/plain; charset=utf-8",
                "byte_mode": "raw",
            }
        )
    manifest = {"hash_algorithm": "sha256", "byte_mode": "raw", "generated_at": now(), "entries": entries}
    write_bytes(root / "manifest.json", pretty_json(manifest))


def main() -> int:
    if "--wave-only" in sys.argv[1:]:
        try:
            wave = acquire_wave()
        except (EvidenceError, OSError, ValueError, KeyError) as exc:
            print(f"Assembly Collection Wave readback refused: {exc}")
            return 1
        print(json.dumps({"wave": wave["summary"]["drop"]["drop_type"]}, indent=2))
        return 0
    try:
        wave = acquire_wave()
        schedule = schedule_from_projection(wave["projection"])  # type: ignore[arg-type]
        custody = acquire_custody(schedule)
    except (EvidenceError, OSError, ValueError, KeyError) as exc:
        print(f"Assembly Collection evidence acquisition refused: {exc}")
        return 1
    print(json.dumps({"wave": wave["summary"]["drop"]["drop_type"], "counts": custody["counts"], "finalized_block": custody["finalized_block"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
