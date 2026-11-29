#!/usr/bin/env python3
"""Acquire the custody, funding, technical and procurement evidence for accession 6529NM.2026.006.

Chromie Squiggle #6529 (Snowfro, Art Blocks project 0) was bought for the Museum with the artist
proceeds of Meme Card #550 and a supplementary 0.5 ETH contribution, and was sent by its holder
directly to the Museum Safe.  This script retains the class A reads that establish those facts:

* custody: the mint, the Museum receipt, a Transfer-log census of the token from mint to the
  evidence block, and the owner at the finalized block;
* funding: the card payout into the Museum Safe, the Safe's transfer to the coordinator's purchase
  wallet, the payment to the seller's designated wallet, and balance checkpoints that bound the
  wallet's inflows.  The supplementary contribution is derived from balance arithmetic; its payer
  address is never requested, derived or recorded;
* technical: the project and token state on the original Art Blocks contract, the on-chain project
  script, and the Art Blocks token metadata and preview still;
* sources: a transcript of the Chromie Squiggles NFT License page;
* procurement: public-safe projections of the Main Stage decision, its replies, and the purchase and
  card-art Waves.  Profile objects are not retained.

Network access goes only through ``scripts/safe_fetch.py``.  Every endpoint is keyless.  The
script makes no accession, title, rights or valuation determination.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
import hashlib
import html
import json
from pathlib import Path
import re
import ssl
import time
from typing import Any

from Crypto.Hash import keccak

from safe_fetch import FetchPolicyError, SafeHTTPSFetcher, _PinnedHTTPSConnection


ROOT = Path(__file__).resolve().parents[1]
ACCESSION_ID = "6529NM.2026.006"
OBJECT_ID = "6529NM.2026.006.01"
USER_AGENT = "6529-Network-Museum/chromie-squiggle-6529-evidence-v1"

PRIMARY_RPC_URL = "https://rpc1.6529.io"
ARCHIVE_RPC_URL = "https://eth.drpc.org"
API = "https://api.6529.io/api"

CONTRACT = "0x059edd72cd353df5106d2b9cc5ab83a52287ac3a"
TOKEN_ID = 6529
PROJECT_ID = 0
CAIP19 = f"eip155:1/erc721:{CONTRACT}/{TOKEN_ID}"
MUSEUM_ADDRESS = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
MUSEUM_CHECKSUM_ADDRESS = "0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c"
HOLDER_ADDRESS = "0x11a15784a229ec5a5001c67b8bf76cb2c88f03b6"
SELLER_PAYMENT_ADDRESS = "0xb37b10229f92741aa21e122fdb0c33d2a46b9247"
PURCHASE_WALLET = "0x4616575b0fb13c2ea80b24d9236b9031fd8af8c2"
PAYOUT_SENDER = "0x4b76837f8d8ad0a28590d06e53dcd44b6b7d4554"
ZERO_ADDRESS = "0x" + "0" * 40
TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
SAFE_EXECUTION_SUCCESS_TOPIC = "0x442e715f626346e8c54381002da614f62bee8d27386535b2521ec8540898556e"

MINT_TX = "0x321dd57f1ac6f1ba32c997fe153bbc05523cc41b6f019f41fefe7ef33c850853"
MINT_BLOCK = 11_658_972
RECEIPT_TX = "0xcafeb32bd326e9e466e88eaafba67f20e968ffd53eb667ee957c503415d4abe6"
RECEIPT_BLOCK = 26_227_049
PAYOUT_TX = "0x96ea2e6b04e26b6a86f87039405ca6f75434b3364cec01451e7b919ca6e42e3a"
PAYOUT_BLOCK = 26_024_837
SAFE_TRANSFER_TX = "0x618d011c16eb54937dbfe568aa6185b95f904f976f0ebfd9904623e94cdfcea1"
SAFE_TRANSFER_BLOCK = 26_191_622
CONTRIBUTION_BLOCK = 26_207_180
PAYMENT_TX = "0x8895c9e85bd2e38f1527d95ddd384a5734ac925631a0a66750909c0159ebb59e"
PAYMENT_BLOCK = 26_227_396
CARD_PAYOUT_WEI = 2_513_665_000_000_000_000
CONTRIBUTION_WEI = 500_000_000_000_000_000
PRICE_WEI = 3_010_000_000_000_000_000
CENSUS_FIRST_BLOCK = 11_658_000
CENSUS_WINDOW = 2_000

MAIN_STAGE_WAVE = "b6128077-ea78-4dd9-b381-52c4eadb2077"
MAIN_STAGE_DROP = "21864547-9df2-46f0-9ef9-c6bf13814b5c"
PURCHASE_WAVE = "49f96d04-e6a2-49b3-9694-432d563d7b34"
ART_WAVE = "ca404bda-b278-4aa2-b84d-067b85a3ab43"
MUSEUM_WAVE = "5f207393-5418-4a75-8738-e40edb44a94d"
# Drops cited by the lot's chronology: serial number -> (Wave, drop ID).  Replies are absent from the
# Wave listing, so every cited drop is fetched by its ID and its serial and Wave are checked.
CITED_DROPS = {
    1424463: (MAIN_STAGE_WAVE, "6098cefb-ac44-42da-91d3-8a804ac53957"),
    1424560: (MAIN_STAGE_WAVE, "f06f5184-caee-4add-bd5f-d12480c4981e"),
    1437286: (MAIN_STAGE_WAVE, "d600d9aa-09fc-419b-bbcc-16774281c960"),
    1438152: (MAIN_STAGE_WAVE, "c974e857-7ca2-49a2-a7bb-26a8eb915ff9"),
    1444842: (PURCHASE_WAVE, "0e059a74-8e8a-46b8-9fd6-6161ee42826d"),
    1444934: (PURCHASE_WAVE, "1c160d01-885e-4480-bc3d-2144ac135c15"),
    1453631: (PURCHASE_WAVE, "30e325cc-456d-45c6-8661-09d3bf476f20"),
    1455346: (PURCHASE_WAVE, "9c4bcbc2-598c-4e9b-a575-735fb55e366e"),
    1455392: (PURCHASE_WAVE, "5e9b2933-743e-4ecb-bb2b-40f29628cd23"),
    1460679: (PURCHASE_WAVE, "784255d8-b05c-44d0-a505-bb23c09e7f3d"),
    1475227: (PURCHASE_WAVE, "9744ecf8-382c-4b64-824e-8f1529afb1ec"),
    1476684: (PURCHASE_WAVE, "2eb5b0cf-d517-422c-9613-9fc0f700efb2"),
    1501052: (PURCHASE_WAVE, "dfc4d586-48ae-4b5f-9427-f80b8c566a07"),
    1519697: (PURCHASE_WAVE, "ed4087c4-7baf-4d11-a5e5-ebb9564a525e"),
    1459160: (PURCHASE_WAVE, "484c2749-4353-4a1a-92e7-f4c2a33cbf6d"),
    1464352: (PURCHASE_WAVE, "7c41ab08-ff36-4f57-8317-094ad866800e"),
    1464688: (PURCHASE_WAVE, "49093ee1-23a0-41e6-b108-d1b52db22559"),
    1475383: (PURCHASE_WAVE, "ded7abad-4ec0-4b83-a75e-6c71d5bb37ca"),
    1501004: (PURCHASE_WAVE, "0ae3f2ad-23b9-4d71-a3e6-8f359f840703"),
    1528979: (PURCHASE_WAVE, "db0f9633-dda7-4955-9365-8e8f143555e4"),
    1528982: (PURCHASE_WAVE, "477f2b52-9f25-4541-b426-0f9db1771e7c"),
    1528989: (PURCHASE_WAVE, "06f8f0d6-2f0a-4ae8-937f-6a001c9e3fc0"),
    1528994: (PURCHASE_WAVE, "9192bae2-01bb-42d4-af20-491440cd2ba6"),
    1528997: (PURCHASE_WAVE, "9c7c2bfb-13aa-44e8-9d2e-25a81d32c572"),
    1528999: (PURCHASE_WAVE, "d3c32fc8-7bd0-4fc0-bd3e-77094fe7ffc9"),
    1529001: (PURCHASE_WAVE, "1b60c507-85d5-4e9d-a800-0681401c5ca2"),
    1529002: (PURCHASE_WAVE, "8b9fc036-1543-437f-829e-1f328595f162"),
    1529003: (PURCHASE_WAVE, "4cb35016-e9ff-493e-8e9b-547b6ca8df61"),
    1531957: (PURCHASE_WAVE, "e797b1af-504e-4aca-9fa1-80df42f81640"),
    1531966: (PURCHASE_WAVE, "9fb788a5-7556-4df7-8df7-96364a48f800"),
    1533814: (PURCHASE_WAVE, "a7e21044-9653-4cdc-be3e-841669f069bf"),
    1533846: (PURCHASE_WAVE, "d36b9d87-afb9-4ac9-ba54-43f9cb428f7b"),
    1533870: (PURCHASE_WAVE, "73f3920f-271e-4dcb-9801-a7c0b611f3c9"),
    1533907: (PURCHASE_WAVE, "7fc472af-4cd1-4d0b-9a21-6902c802920b"),
    1539729: (PURCHASE_WAVE, "522ef810-5a2b-4ffb-8db5-5cff107fcd09"),
    1539756: (PURCHASE_WAVE, "42949ebd-74ca-42a2-8f2d-0bc5fad3a80b"),
    1543355: (PURCHASE_WAVE, "ee1c49e0-9a48-477a-a353-fe97e4132de0"),
    1547991: (PURCHASE_WAVE, "056565a7-b9c5-4bfe-870a-f7045e2477b6"),
    1548463: (PURCHASE_WAVE, "14594776-6106-432c-be5f-31ac91aa03fc"),
    1548464: (PURCHASE_WAVE, "9300e1f9-8501-49fb-8a0b-bc7421a3a3c9"),
    1548625: (PURCHASE_WAVE, "8501b2ee-3831-426f-b457-4a8cb9ea58e0"),
    1548804: (PURCHASE_WAVE, "1f899b7a-4452-4115-9f35-0e8565abc30b"),
    1555905: (PURCHASE_WAVE, "41d1cde7-598b-4cc5-9e5f-9a538f1c0562"),
    1561884: (PURCHASE_WAVE, "ddb83856-cccb-4e6b-8426-54aafc8e426e"),
    1561887: (PURCHASE_WAVE, "cd59eabb-272d-492a-87a3-6e9663350536"),
    1053383: (MUSEUM_WAVE, "68d2c118-8df0-4ded-9e09-e4db9d2051a6"),
    1053385: (MUSEUM_WAVE, "cf2882c4-f5cb-4bfd-ac1d-4471eb3ad83c"),
    1624456: (MUSEUM_WAVE, "79700c08-42dc-4f82-ad1b-88b53e17199c"),
    1626011: (MUSEUM_WAVE, "33087e92-e4b5-459f-85b6-efe50d20fa29"),
}
PROJECTED_DROP_FIELDS = (
    "id", "serial_no", "drop_type", "title", "created_at", "updated_at", "rating", "raters_count",
    "winning_context", "is_signed",
)
OMITTED_METADATA_KEYS = {"payment_info", "airdrop_config", "allowlist_batches"}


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


def iso_from_millis(millis: int) -> str:
    return datetime.fromtimestamp(millis / 1000, UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def selector(signature: str) -> str:
    digest = keccak.new(digest_bits=256)
    digest.update(signature.encode("ascii"))
    return digest.hexdigest()[:8]


def word(value: int) -> str:
    return f"{value:064x}"


def hex_int(value: Any, label: str) -> int:
    if not isinstance(value, str) or not value.startswith("0x"):
        raise EvidenceError(f"{label}: expected a hex quantity")
    return int(value, 16)


def topic_address(topic: str) -> str:
    return "0x" + topic[-40:].lower()


def abi_words(data: str) -> list[str]:
    body = data.removeprefix("0x")
    return [body[index : index + 64] for index in range(0, len(body), 64)]


def abi_string(data: str, offset: int) -> str:
    body = data.removeprefix("0x")
    start = offset * 2
    length = int(body[start : start + 64], 16)
    return bytes.fromhex(body[start + 64 : start + 64 + length * 2]).decode("utf-8")


def fetch(url: str, *, body: bytes | None = None, accept: str = "*/*") -> Any:
    headers = {"Accept": accept, "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    last_error: Exception | None = None
    for delay in (0.0, 2.0, 5.0, 10.0):
        if delay:
            time.sleep(delay)
        try:
            result = FETCHER.fetch(
                url,
                method="POST" if body is not None else "GET",
                body=body,
                headers=headers,
                expires_at=datetime.now(UTC) + timedelta(seconds=60),
            )
        except FetchPolicyError as exc:
            if not any(term in str(exc) for term in ("resolution failed", "read failed", "timed out", "timeout")):
                raise
            last_error = exc
            continue
        except OSError as exc:
            last_error = exc
            continue
        if result.observation.status in {429, 500, 502, 503, 504}:
            last_error = EvidenceError(f"HTTP {result.observation.status} from {url}")
            continue
        if result.observation.status != 200:
            raise EvidenceError(f"HTTP {result.observation.status} from {url}")
        return result
    raise EvidenceError(f"{url}: transient failure after retries: {last_error}")


class Package:
    """One evidence package: raw request/response pairs plus a manifest and a summary."""

    def __init__(self, output: Path) -> None:
        if output.exists() and any(output.iterdir()):
            raise EvidenceError(f"{output}: output directory must be empty")
        output.mkdir(parents=True, exist_ok=True)
        self.output = output
        self.sequence = 0
        self.entries: list[dict[str, Any]] = []
        self.calls: list[dict[str, Any]] = []

    def write(self, relative: str, payload: bytes, media_type: str) -> str:
        path = self.output / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        self.entries.append(
            {"path": relative, "sha256": sha256(payload), "size": len(payload), "media_type": media_type, "byte_mode": "raw"}
        )
        return relative

    def rpc(self, label: str, method: str, params: list[Any], endpoint: str = PRIMARY_RPC_URL) -> Any:
        request_bytes = canonical_json({"jsonrpc": "2.0", "id": label, "method": method, "params": params})
        result = fetch(endpoint, body=request_bytes, accept="application/json")
        response = json.loads(result.body.decode("utf-8"))
        if not isinstance(response, dict) or response.get("id") != label or "result" not in response:
            raise EvidenceError(f"{label}: malformed or failed JSON-RPC response: {response.get('error')}")
        self.sequence += 1
        prefix = f"raw/rpc/{self.sequence:04d}-{label}"
        self.write(f"{prefix}-request.json", request_bytes, "application/json")
        self.write(f"{prefix}-response.json", result.body, "application/json")
        self.calls.append(
            {
                "label": label,
                "method": method,
                "endpoint": endpoint,
                "request_path": f"{prefix}-request.json",
                "response_path": f"{prefix}-response.json",
                "observed_at": result.observation.observed_at,
            }
        )
        return response["result"]

    def http(self, relative: str, url: str, media_type: str) -> tuple[bytes, dict[str, Any]]:
        result = fetch(url)
        observed_type = (result.observation.media_type or "").split(";", 1)[0].strip().lower()
        if observed_type != media_type:
            raise EvidenceError(f"{url}: expected {media_type}, received {observed_type}")
        self.write(relative, result.body, media_type)
        observation = result.observation.to_dict()
        return result.body, {
            "path": relative,
            "url": url,
            "final_url": observation["redirect_chain"][-1],
            "observed_at": observation["observed_at"],
            "status": observation["status"],
            "media_type": observation["media_type"],
            "byte_length": observation["byte_length"],
            "sha256": "sha256:" + observation["byte_sha256"],
            "response_headers": observation["response_headers"],
        }

    def finish(self, summary: dict[str, Any]) -> None:
        summary_bytes = pretty_json(summary)
        (self.output / "summary.json").write_bytes(summary_bytes)
        manifest = {
            "accession_id": ACCESSION_ID,
            "byte_mode": "raw",
            "entries": sorted(self.entries, key=lambda entry: entry["path"]),
            "hash_algorithm": "sha256",
            "summary_sha256": "sha256:" + sha256(summary_bytes),
        }
        (self.output / "manifest.json").write_bytes(pretty_json(manifest))


def block_facts(package: Package, label: str, number: int) -> dict[str, Any]:
    block = package.rpc(f"{label}-block", "eth_getBlockByNumber", [hex(number), False])
    return {
        "block_number": number,
        "block_hash": str(block["hash"]).lower(),
        "block_time": iso_from_unix(hex_int(block["timestamp"], label)),
    }


def transaction_facts(package: Package, label: str, tx_hash: str, block: int) -> tuple[dict[str, Any], dict[str, Any]]:
    tx = package.rpc(f"{label}-transaction", "eth_getTransactionByHash", [tx_hash])
    receipt = package.rpc(f"{label}-receipt", "eth_getTransactionReceipt", [tx_hash])
    if receipt.get("status") != "0x1" or hex_int(receipt.get("blockNumber"), label) != block:
        raise EvidenceError(f"{label}: receipt is not a success in block {block}")
    facts = {
        "transaction_hash": tx_hash,
        "from": str(tx["from"]).lower(),
        "to": str(tx["to"]).lower(),
        "value_wei": str(hex_int(tx["value"], label)),
        "input_selector": str(tx["input"])[:10],
        "receipt_status": receipt["status"],
        **block_facts(package, label, block),
    }
    return facts, receipt


def token_transfer_logs(receipt: dict[str, Any]) -> list[dict[str, Any]]:
    logs = []
    for log in receipt.get("logs", []):
        topics = log.get("topics", [])
        if (
            str(log.get("address", "")).lower() == CONTRACT
            and len(topics) == 4
            and topics[0] == TRANSFER_TOPIC
            and int(topics[3], 16) == TOKEN_ID
        ):
            logs.append(
                {"log_index": hex_int(log["logIndex"], "logIndex"), "from": topic_address(topics[1]), "to": topic_address(topics[2])}
            )
    return logs


def call_data(signature: str, *args: int) -> str:
    return "0x" + selector(signature) + "".join(word(arg) for arg in args)


def acquire_custody(output: Path) -> dict[str, Any]:
    package = Package(output)
    observed_at = utc_now()
    if package.rpc("chain-id", "eth_chainId", []) != "0x1":
        raise EvidenceError("RPC endpoint did not report Ethereum mainnet")
    finalized = package.rpc("finalized-block", "eth_getBlockByNumber", ["finalized", False])
    finalized_number = hex_int(finalized["number"], "finalized")
    owner = package.rpc(
        "owner-at-finalized",
        "eth_call",
        [{"to": CONTRACT, "data": call_data("ownerOf(uint256)", TOKEN_ID)}, hex(finalized_number)],
    )
    owner_address = "0x" + str(owner)[-40:].lower()
    if owner_address != MUSEUM_ADDRESS:
        raise EvidenceError(f"owner at finalized block is {owner_address}, not the Museum Safe")
    mint, mint_receipt = transaction_facts(package, "mint", MINT_TX, MINT_BLOCK)
    receipt, receipt_receipt = transaction_facts(package, "museum-receipt", RECEIPT_TX, RECEIPT_BLOCK)
    mint_logs = token_transfer_logs(mint_receipt)
    receipt_logs = token_transfer_logs(receipt_receipt)
    if [(log["from"], log["to"]) for log in mint_logs] != [(ZERO_ADDRESS, HOLDER_ADDRESS)]:
        raise EvidenceError("mint receipt does not carry the expected single Transfer")
    if [(log["from"], log["to"]) for log in receipt_logs] != [(HOLDER_ADDRESS, MUSEUM_ADDRESS)]:
        raise EvidenceError("Museum receipt does not carry the expected single Transfer")
    if receipt["from"] != HOLDER_ADDRESS:
        raise EvidenceError("the Museum receipt was not sent by the holding address")

    # Transfer-log census for the token over every block from before the mint to the finalized
    # block, in windows of the provider's 2,000-block limit.  Windows that return a log are kept as
    # raw pairs; the rest are bound by a digest over their exact response bytes.
    windows = [
        (start, min(start + CENSUS_WINDOW - 1, finalized_number))
        for start in range(CENSUS_FIRST_BLOCK, finalized_number + 1, CENSUS_WINDOW)
    ]
    topic_token = "0x" + word(TOKEN_ID)

    def query(window: tuple[int, int]) -> tuple[tuple[int, int], bytes, bytes]:
        request = canonical_json(
            {
                "jsonrpc": "2.0",
                "id": f"census-{window[0]}",
                "method": "eth_getLogs",
                "params": [{"address": CONTRACT, "fromBlock": hex(window[0]), "toBlock": hex(window[1]), "topics": [TRANSFER_TOPIC, None, None, topic_token]}],
            }
        )
        result = fetch(PRIMARY_RPC_URL, body=request, accept="application/json")
        response = json.loads(result.body.decode("utf-8"))
        if "result" not in response:
            raise EvidenceError(f"census window {window}: {response.get('error')}")
        return window, request, result.body

    census_digest = hashlib.sha256()
    census_logs: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for window, request, body in pool.map(query, windows):
            census_digest.update(f"{window[0]}-{window[1]}:".encode() + hashlib.sha256(body).digest())
            logs = json.loads(body.decode("utf-8"))["result"]
            if logs:
                package.sequence += 1
                prefix = f"raw/rpc/{package.sequence:04d}-census-{window[0]}"
                package.write(f"{prefix}-request.json", request, "application/json")
                package.write(f"{prefix}-response.json", body, "application/json")
                for log in logs:
                    census_logs.append(
                        {
                            "block_number": hex_int(log["blockNumber"], "census"),
                            "transaction_hash": str(log["transactionHash"]).lower(),
                            "log_index": hex_int(log["logIndex"], "census"),
                            "from": topic_address(log["topics"][1]),
                            "to": topic_address(log["topics"][2]),
                            "response_path": f"{prefix}-response.json",
                        }
                    )
    census_logs.sort(key=lambda log: (log["block_number"], log["log_index"]))
    expected = [(MINT_TX, ZERO_ADDRESS, HOLDER_ADDRESS), (RECEIPT_TX, HOLDER_ADDRESS, MUSEUM_ADDRESS)]
    if [(log["transaction_hash"], log["from"], log["to"]) for log in census_logs] != expected:
        raise EvidenceError(f"Transfer census differs from mint and Museum receipt: {census_logs}")

    summary = {
        "accession_id": ACCESSION_ID,
        "object_id": OBJECT_ID,
        "caip19": CAIP19,
        "museum_custody_address": MUSEUM_ADDRESS,
        "museum_custody_ens": "networkmuseum.6529.eth",
        "observed_at": observed_at,
        "finalized_block": {
            "block_number": finalized_number,
            "block_hash": str(finalized["hash"]).lower(),
            "block_time": iso_from_unix(hex_int(finalized["timestamp"], "finalized")),
            "owner_of": owner_address,
        },
        "mint": {**mint, "transfer_logs": mint_logs},
        "museum_receipt": {**receipt, "transfer_logs": receipt_logs},
        "transfer_census": {
            "contract": CONTRACT,
            "token_id": TOKEN_ID,
            "from_block": CENSUS_FIRST_BLOCK,
            "to_block": finalized_number,
            "window_blocks": CENSUS_WINDOW,
            "window_count": len(windows),
            "endpoint": PRIMARY_RPC_URL,
            "responses_digest": "sha256:" + census_digest.hexdigest(),
            "responses_digest_method": "sha256 over, for each window in block order, the ASCII text '<from>-<to>:' followed by the 32-byte sha256 of the window's exact response bytes",
            "transfer_count": len(census_logs),
            "transfers": census_logs,
            "finding": "Two Transfer events exist for the token: its mint to the holding address and that address's transfer to the Museum Safe. The token had one holder from mint to the Museum.",
        },
        "calls": package.calls,
        "non_claims": [
            "Event lineage and custody are not a legal title chain.",
            "No person or organization is inferred from the holding address.",
        ],
    }
    package.finish(summary)
    return summary


def acquire_funding(output: Path) -> dict[str, Any]:
    package = Package(output)
    observed_at = utc_now()
    if package.rpc("chain-id", "eth_chainId", []) != "0x1":
        raise EvidenceError("RPC endpoint did not report Ethereum mainnet")
    payout, _ = transaction_facts(package, "card-payout", PAYOUT_TX, PAYOUT_BLOCK)
    if (payout["from"], payout["to"], int(payout["value_wei"])) != (PAYOUT_SENDER, MUSEUM_ADDRESS, CARD_PAYOUT_WEI):
        raise EvidenceError("card payout does not match the fixed facts")
    safe_transfer, safe_receipt = transaction_facts(package, "safe-transfer", SAFE_TRANSFER_TX, SAFE_TRANSFER_BLOCK)
    safe_input = package.rpc("safe-transfer-input", "eth_getTransactionByHash", [SAFE_TRANSFER_TX])["input"]
    words = abi_words(str(safe_input)[10:])
    inner = {
        "to": "0x" + words[0][-40:],
        "value_wei": str(int(words[1], 16)),
        "data_length": int(words[int(words[2], 16) // 32], 16),
        "operation": int(words[3], 16),
    }
    if safe_transfer["to"] != MUSEUM_ADDRESS or safe_transfer["input_selector"] != "0x6a761202":
        raise EvidenceError("Safe transfer is not an execTransaction on the Museum Safe")
    if (inner["to"], int(inner["value_wei"]), inner["data_length"], inner["operation"]) != (PURCHASE_WALLET, CARD_PAYOUT_WEI, 0, 0):
        raise EvidenceError("Safe transfer does not send the card payout to the purchase wallet")
    if not any(
        str(log.get("address", "")).lower() == MUSEUM_ADDRESS and log.get("topics", [None])[0] == SAFE_EXECUTION_SUCCESS_TOPIC
        for log in safe_receipt.get("logs", [])
    ):
        raise EvidenceError("Safe transfer has no ExecutionSuccess event")
    payment, _ = transaction_facts(package, "seller-payment", PAYMENT_TX, PAYMENT_BLOCK)
    if (payment["from"], payment["to"], int(payment["value_wei"]), payment["input_selector"]) != (
        PURCHASE_WALLET, SELLER_PAYMENT_ADDRESS, PRICE_WEI, "0x"
    ):
        raise EvidenceError("seller payment does not match the fixed facts")

    def balance(label: str, address: str, block: int) -> int:
        return hex_int(package.rpc(label, "eth_getBalance", [address, hex(block)], ARCHIVE_RPC_URL), label)

    def nonce(label: str, address: str, block: int) -> int:
        return hex_int(package.rpc(label, "eth_getTransactionCount", [address, hex(block)], ARCHIVE_RPC_URL), label)

    checkpoints: list[dict[str, Any]] = []
    for holder_role, address, points in (
        ("museum_safe", MUSEUM_ADDRESS, (("before_card_payout", PAYOUT_BLOCK - 1), ("after_card_payout", PAYOUT_BLOCK), ("before_safe_transfer", SAFE_TRANSFER_BLOCK - 1), ("after_safe_transfer", SAFE_TRANSFER_BLOCK))),
        ("purchase_wallet", PURCHASE_WALLET, (("before_safe_transfer", SAFE_TRANSFER_BLOCK - 1), ("after_safe_transfer", SAFE_TRANSFER_BLOCK), ("before_contribution", CONTRIBUTION_BLOCK - 1), ("after_contribution", CONTRIBUTION_BLOCK), ("before_payment", PAYMENT_BLOCK - 1), ("after_payment", PAYMENT_BLOCK))),
        ("seller_payment_address", SELLER_PAYMENT_ADDRESS, (("before_payment", PAYMENT_BLOCK - 1), ("after_payment", PAYMENT_BLOCK))),
    ):
        for checkpoint, block in points:
            label = f"{holder_role.replace('_', '-')}-{checkpoint.replace('_', '-')}"
            row = {
                "holder_role": holder_role,
                "address": address,
                "checkpoint": checkpoint,
                "block_number": block,
                "balance_wei": str(balance(f"{label}-balance", address, block)),
            }
            if holder_role == "purchase_wallet":
                row["nonce"] = nonce(f"{label}-nonce", address, block)
            checkpoints.append(row)

    def at(role: str, checkpoint: str) -> dict[str, Any]:
        return next(row for row in checkpoints if row["holder_role"] == role and row["checkpoint"] == checkpoint)

    contribution_delta = int(at("purchase_wallet", "after_contribution")["balance_wei"]) - int(
        at("purchase_wallet", "before_contribution")["balance_wei"]
    )
    if contribution_delta != CONTRIBUTION_WEI or at("purchase_wallet", "after_contribution")["nonce"] != at("purchase_wallet", "before_contribution")["nonce"]:
        raise EvidenceError("purchase wallet inflow at the contribution block is not exactly 0.5 ETH")
    if int(at("purchase_wallet", "before_safe_transfer")["balance_wei"]) != 0 or at("purchase_wallet", "before_payment")["nonce"] != 0:
        raise EvidenceError("purchase wallet was not empty and unused before the Safe transfer")
    if int(at("purchase_wallet", "before_payment")["balance_wei"]) != CARD_PAYOUT_WEI + CONTRIBUTION_WEI:
        raise EvidenceError("purchase wallet balance before payment is not the payout plus the contribution")
    if int(at("seller_payment_address", "after_payment")["balance_wei"]) - int(at("seller_payment_address", "before_payment")["balance_wei"]) != PRICE_WEI:
        raise EvidenceError("seller payment address did not receive exactly the price")

    card_result = fetch(f"{API}/nfts?contract=0x33FD426905F149f8376e227d0C9D3340AaD17aF1&id=550", accept="application/json")
    card = json.loads(card_result.body.decode("utf-8"))
    card_row = (card.get("data") or [card])[0]
    card_projection = {
        key: card_row.get(key)
        for key in ("id", "contract", "name", "mint_price", "supply", "mint_date", "artist", "artist_seize_handle", "collection", "token_type")
    }
    package.write("raw/api/meme-card-550-projection.json", pretty_json({
        "source_url": card_result.observation.redirect_chain[-1],
        "observed_at": card_result.observation.observed_at,
        "response_sha256": "sha256:" + card_result.observation.byte_sha256,
        "response_byte_length": card_result.observation.byte_length,
        "projection": card_projection,
        "projection_note": "Selected fields of the 6529 API record for Meme Card #550; market and holder fields are not retained.",
    }), "application/json")
    profile_result = fetch(f"{API}/profiles/{PAYOUT_SENDER}", accept="application/json")
    profile = json.loads(profile_result.body.decode("utf-8"))
    handle = ((profile.get("profile") or {}).get("handle"))
    package.write("raw/api/payout-sender-profile-projection.json", pretty_json({
        "source_url": profile_result.observation.redirect_chain[-1],
        "observed_at": profile_result.observation.observed_at,
        "response_sha256": "sha256:" + profile_result.observation.byte_sha256,
        "response_byte_length": profile_result.observation.byte_length,
        "projection": {"wallet": PAYOUT_SENDER, "handle": handle},
        "projection_note": "Only the profile handle of the payout sender's wallet is retained.",
    }), "application/json")

    mint_price_wei = int(round(float(card_projection["mint_price"]) * 10**18))
    summary = {
        "accession_id": ACCESSION_ID,
        "object_id": OBJECT_ID,
        "observed_at": observed_at,
        "card_payout": {**payout, "sender_profile_handle": handle, "meme_card": 550},
        "safe_transfer": {**safe_transfer, "inner_call": inner},
        "seller_payment": payment,
        "balance_checkpoints": checkpoints,
        "derived_inflows": [
            {
                "holder_role": "purchase_wallet",
                "block_number": CONTRIBUTION_BLOCK,
                "derived_inflow_wei": str(contribution_delta),
                "method": "balance after the block minus balance before it, with the wallet's nonce unchanged",
                "attribution": "The Museum does not request, derive or record the paying address.",
            }
        ],
        "arithmetic": {
            "card_mint_price_wei": str(mint_price_wei),
            "card_payout_wei": str(CARD_PAYOUT_WEI),
            "card_payout_over_half_mint_price": CARD_PAYOUT_WEI / (mint_price_wei / 2),
            "payout_plus_contribution_wei": str(CARD_PAYOUT_WEI + CONTRIBUTION_WEI),
            "price_wei": str(PRICE_WEI),
            "purchase_wallet_after_payment_wei": at("purchase_wallet", "after_payment")["balance_wei"],
            "note": "The payout equals half the mint price of 77 editions. The count of paid editions is stated by the organizer and the owner, not read from the chain here.",
        },
        "calls": package.calls,
        "non_claims": [
            "No contributor or payer address is recorded.",
            "No person or organization is inferred from the seller's payment address or the holding address.",
            "No valuation, tax or accounting characterization is made.",
        ],
    }
    package.finish(summary)
    return summary


def acquire_technical(output: Path) -> dict[str, Any]:
    package = Package(output)
    observed_at = utc_now()
    if package.rpc("chain-id", "eth_chainId", []) != "0x1":
        raise EvidenceError("RPC endpoint did not report Ethereum mainnet")
    finalized = package.rpc("finalized-block", "eth_getBlockByNumber", ["finalized", False])
    block = hex(hex_int(finalized["number"], "finalized"))
    code = package.rpc("contract-runtime-code", "eth_getCode", [CONTRACT, block])

    def view(label: str, signature: str, *args: int) -> str:
        return str(package.rpc(label, "eth_call", [{"to": CONTRACT, "data": call_data(signature, *args)}, block]))

    name = abi_string(view("name", "name()"), 32)
    symbol = abi_string(view("symbol", "symbol()"), 32)
    project_of_token = int(view("token-project-id", "tokenIdToProjectId(uint256)", TOKEN_ID), 16)
    hashes = abi_words(view("token-hashes", "showTokenHashes(uint256)", TOKEN_ID))
    token_hash = "0x" + hashes[2]
    details = view("project-details", "projectDetails(uint256)", PROJECT_ID)
    details_words = abi_words(details)
    project = {
        "project_name": abi_string(details, int(details_words[0], 16)),
        "artist": abi_string(details, int(details_words[1], 16)),
        "description": abi_string(details, int(details_words[2], 16)),
        "website": abi_string(details, int(details_words[3], 16)),
        "license": abi_string(details, int(details_words[4], 16)),
        "dynamic": bool(int(details_words[5], 16)),
    }
    script_info = view("project-script-info", "projectScriptInfo(uint256)", PROJECT_ID)
    script_words = abi_words(script_info)
    script_count = int(script_words[1], 16)
    script_state = {
        "script_json": json.loads(abi_string(script_info, int(script_words[0], 16))),
        "script_count": script_count,
        "hashes_per_token": int(script_words[2], 16),
        "ipfs_hash": abi_string(script_info, int(script_words[3], 16)),
        "locked": bool(int(script_words[4], 16)),
        "paused": bool(int(script_words[5], 16)),
    }
    token_info = abi_words(view("project-token-info", "projectTokenInfo(uint256)", PROJECT_ID))
    project_tokens = {
        "artist_address": "0x" + token_info[0][-40:],
        "price_per_token_wei": str(int(token_info[1], 16)),
        "invocations": int(token_info[2], 16),
        "max_invocations": int(token_info[3], 16),
        "active": bool(int(token_info[4], 16)),
    }
    uri_info = view("project-uri-info", "projectURIInfo(uint256)", PROJECT_ID)
    project_base_uri = abi_string(uri_info, int(abi_words(uri_info)[0], 16))
    token_uri_raw = view("token-uri", "tokenURI(uint256)", TOKEN_ID)
    token_uri = abi_string(token_uri_raw, 32)
    owner = "0x" + view("owner-of", "ownerOf(uint256)", TOKEN_ID)[-40:]
    if owner.lower() != MUSEUM_ADDRESS:
        raise EvidenceError("owner at the technical evidence block is not the Museum Safe")
    scripts = []
    for index in range(script_count):
        script = abi_string(view(f"project-script-{index:02d}", "projectScriptByIndex(uint256,uint256)", PROJECT_ID, index), 32)
        relative = package.write(f"derived/scripts/project-0-script-{index:02d}.js.txt", script.encode("utf-8"), "text/plain; charset=utf-8")
        scripts.append({"index": index, "path": relative, "sha256": "sha256:" + sha256(script.encode("utf-8")), "characters": len(script)})

    metadata_bytes, metadata_observation = package.http(
        "raw/http/token-metadata.json", f"https://token.artblocks.io/1/{CONTRACT}/{TOKEN_ID}", "application/json"
    )
    metadata = json.loads(metadata_bytes.decode("utf-8"))
    if str(metadata.get("token_hash", "")).lower() != token_hash:
        raise EvidenceError("Art Blocks metadata token hash differs from the on-chain hash")
    preview_bytes, preview_observation = package.http("raw/http/preview.png", str(metadata["preview_asset_url"]), "image/png")
    del preview_bytes

    summary = {
        "accession_id": ACCESSION_ID,
        "object_id": OBJECT_ID,
        "caip19": CAIP19,
        "observed_at": observed_at,
        "evidence_block": {
            "block_number": hex_int(finalized["number"], "finalized"),
            "block_hash": str(finalized["hash"]).lower(),
            "block_time": iso_from_unix(hex_int(finalized["timestamp"], "finalized")),
        },
        "contract": {
            "address": CONTRACT,
            "name": name,
            "symbol": symbol,
            "runtime_code_sha256": "sha256:" + sha256(bytes.fromhex(str(code).removeprefix("0x"))),
            "runtime_code_bytes": len(str(code).removeprefix("0x")) // 2,
        },
        "token": {
            "token_id": TOKEN_ID,
            "project_id": project_of_token,
            "token_hash": token_hash,
            "token_uri": token_uri,
            "owner_of": owner.lower(),
        },
        "project": {**project, **script_state, **project_tokens, "base_uri": project_base_uri, "scripts": scripts},
        "platform_metadata": {
            "observation": metadata_observation,
            "name": metadata.get("name"),
            "artist": metadata.get("artist"),
            "script_type": metadata.get("script_type"),
            "license": metadata.get("license"),
            "is_static": metadata.get("is_static"),
            "aspect_ratio": metadata.get("aspect_ratio"),
            "features": metadata.get("features"),
            "generator_url": metadata.get("generator_url"),
            "preview_asset_url": metadata.get("preview_asset_url"),
        },
        "preview_still": preview_observation,
        "calls": package.calls,
        "non_claims": [
            "The platform metadata and the preview still are mutable service responses; the on-chain script and token hash are the binding sources.",
            "Feature names are platform classifications, not curatorial judgments.",
        ],
    }
    package.finish(summary)
    return summary


def project_drop(drop: dict[str, Any]) -> dict[str, Any]:
    projected = {key: drop.get(key) for key in PROJECTED_DROP_FIELDS if key in drop}
    projected["created_at_iso"] = iso_from_millis(int(drop["created_at"]))
    projected["author_handle"] = (drop.get("author") or {}).get("handle")
    projected["wave_id"] = (drop.get("wave") or {}).get("id")
    reply = drop.get("reply_to") or {}
    projected["reply_to_drop_id"] = reply.get("drop_id")
    projected["parts"] = [
        {"part_id": part.get("part_id"), "content": part.get("content"), "media": [{"url": media.get("url"), "mime_type": media.get("mime_type")} for media in part.get("media") or []]}
        for part in drop.get("parts") or []
    ]
    metadata = [row for row in drop.get("metadata") or [] if row.get("data_key") not in OMITTED_METADATA_KEYS]
    if metadata:
        projected["metadata"] = [{"data_key": row.get("data_key"), "data_value": row.get("data_value")} for row in metadata]
    return projected


def acquire_procurement(output: Path) -> dict[str, Any]:
    package = Package(output)
    observed_at = utc_now()
    records: list[dict[str, Any]] = []

    def api(relative: str, url: str, transform: Any) -> Any:
        result = fetch(url, accept="application/json")
        value = json.loads(result.body.decode("utf-8"))
        projection = transform(value)
        package.write(relative, pretty_json({
            "source_url": result.observation.redirect_chain[-1],
            "observed_at": result.observation.observed_at,
            "response_sha256": "sha256:" + result.observation.byte_sha256,
            "response_byte_length": result.observation.byte_length,
            "projection": projection,
            "projection_note": "Public-safe projection: profile objects, payment and airdrop addresses are not retained.",
        }), "application/json")
        records.append({"path": relative, "source_url": url, "observed_at": result.observation.observed_at})
        return value

    decision = api(f"raw/api/main-stage-drop-{MAIN_STAGE_DROP}.json", f"{API}/drops/{MAIN_STAGE_DROP}", project_drop)
    if decision.get("serial_no") != 1400081 or decision.get("drop_type") != "WINNER":
        raise EvidenceError("Main Stage drop is not the WINNER with serial 1400081")
    part = (decision.get("parts") or [{}])[0].get("content") or ""
    package.write("raw/api/main-stage-1400081-part-1.txt", part.encode("utf-8"), "text/plain; charset=utf-8")

    def thread_projection(value: Any) -> Any:
        return [project_drop(drop) for drop in sorted(value.get("drops", []), key=lambda drop: drop["serial_no"])]

    api(
        "raw/api/main-stage-1400081-thread.json",
        f"{API}/waves/{MAIN_STAGE_WAVE}/drops?drop_id={MAIN_STAGE_DROP}&limit=50",
        thread_projection,
    )

    def wave_projection(value: Any) -> Any:
        voting = value.get("voting") or {}
        return {
            "id": value.get("id"),
            "name": value.get("name"),
            "serial_no": value.get("serial_no"),
            "author_handle": (value.get("author") or {}).get("handle"),
            "created_at": value.get("created_at"),
            "created_at_iso": iso_from_millis(int(value["created_at"])),
            "wave_type": (value.get("wave") or {}).get("type"),
            "voting_credit_type": voting.get("credit_type"),
            "voting_period": voting.get("period"),
        }

    def decisions_projection(value: Any) -> Any:
        rows = value.get("data", value) if isinstance(value, dict) else value
        return [
            {
                "decision_time": row.get("decision_time"),
                "decision_time_iso": iso_from_millis(int(row["decision_time"])),
                "winners": [{"place": winner.get("place"), "drop": project_drop(winner.get("drop") or {})} for winner in row.get("winners") or []],
            }
            for row in rows
        ]

    for slug, wave in (("purchase-wave", PURCHASE_WAVE), ("card-art-wave", ART_WAVE)):
        api(f"raw/api/{slug}.json", f"{API}/waves/{wave}", wave_projection)
        api(f"raw/api/{slug}-decisions.json", f"{API}/waves/{wave}/decisions", decisions_projection)

    cited: list[dict[str, Any]] = []
    for serial, (wave, drop_id) in sorted(CITED_DROPS.items()):
        value = api(f"raw/api/drops/{serial}.json", f"{API}/drops/{drop_id}", project_drop)
        if value.get("serial_no") != serial or (value.get("wave") or {}).get("id") != wave:
            raise EvidenceError(f"drop {drop_id} is not serial {serial} in Wave {wave}")
        cited.append(
            {
                "serial_no": serial,
                "drop_id": drop_id,
                "wave_id": wave,
                "author_handle": (value.get("author") or {}).get("handle"),
                "created_at_iso": iso_from_millis(int(value["created_at"])),
                "reply_to_drop_id": (value.get("reply_to") or {}).get("drop_id"),
            }
        )

    summary = {
        "accession_id": ACCESSION_ID,
        "observed_at": observed_at,
        "main_stage_decision": {
            "wave_id": MAIN_STAGE_WAVE,
            "drop_id": MAIN_STAGE_DROP,
            "serial_no": decision.get("serial_no"),
            "title": decision.get("title"),
            "author_handle": (decision.get("author") or {}).get("handle"),
            "created_at_iso": iso_from_millis(int(decision["created_at"])),
            "live_api_status": decision.get("drop_type"),
            "rating": decision.get("rating"),
            "raters_count": decision.get("raters_count"),
            "decision_time_iso": iso_from_millis(int((decision.get("winning_context") or {})["decision_time"])),
            "place": (decision.get("winning_context") or {}).get("place"),
            "api_reported_is_signed": decision.get("is_signed"),
            "part_1_sha256": "sha256:" + sha256(part.encode("utf-8")),
        },
        "cited_drops": cited,
        "records": records,
        "non_claims": [
            "The API reports the Main Stage drop as signed; the Museum did not verify the signature.",
            "Wave messages record what participants said; they are not executed title or rights instruments.",
        ],
    }
    package.finish(summary)
    return summary


LICENCE_URL = "https://www.squigglefoundation.org/squigglelicense"


def html_transcript(body: bytes) -> str:
    """Return the visible text of an HTML page, one block per line, without scripts or styles."""

    text = body.decode("utf-8")
    text = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", "", text)
    text = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h[1-6]|section|article)>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    lines = [re.sub(r"[ \t ]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


def acquire_sources(output: Path) -> dict[str, Any]:
    package = Package(output)
    observed_at = utc_now()
    result = fetch(LICENCE_URL, accept="text/html")
    transcript = html_transcript(result.body)
    if "Chromie Squiggles NFT License" not in transcript or "Author owns all intellectual property rights" not in transcript:
        raise EvidenceError("licence page does not carry the expected licence text")
    relative = package.write("derived/chromie-squiggles-nft-license-transcript.txt", transcript.encode("utf-8"), "text/plain; charset=utf-8")
    summary = {
        "accession_id": ACCESSION_ID,
        "observed_at": observed_at,
        "licence": {
            "url": LICENCE_URL,
            "final_url": result.observation.redirect_chain[-1],
            "observed_at": result.observation.observed_at,
            "status": result.observation.status,
            "media_type": result.observation.media_type,
            "response_byte_length": result.observation.byte_length,
            "response_sha256": "sha256:" + result.observation.byte_sha256,
            "transcript_path": relative,
            "transcript_sha256": "sha256:" + sha256(transcript.encode("utf-8")),
            "transcript_method": "visible text of the HTML response with scripts, styles and markup removed; the HTML bytes are not retained because the page carries scripts",
        },
        "non_claims": ["The transcript is a Museum derivation of the page; the page itself is the source."],
    }
    package.finish(summary)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--package", choices=("custody", "funding", "technical", "procurement", "sources", "all"), default="all")
    args = parser.parse_args()
    base = ROOT / "evidence"
    selected = ("custody", "funding", "technical", "procurement", "sources") if args.package == "all" else (args.package,)
    functions = {
        "custody": (acquire_custody, base / "chromie-squiggle-6529-custody"),
        "funding": (acquire_funding, base / "chromie-squiggle-6529-funding"),
        "technical": (acquire_technical, base / "chromie-squiggle-6529-technical"),
        "procurement": (acquire_procurement, base / "waves" / "chromie-squiggle-6529-procurement"),
        "sources": (acquire_sources, base / "chromie-squiggle-6529-sources"),
    }
    for name in selected:
        function, output = functions[name]
        summary = function(output)
        print(f"{name}: {output.relative_to(ROOT).as_posix()} ({summary.get('observed_at')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
