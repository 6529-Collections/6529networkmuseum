#!/usr/bin/env python3
"""Acquire the technical and provenance evidence for 37 Assembly objects (batch O3).

Objects .001-.003, .045-.059, .067-.070, .083-.092 and .098-.102 of lot
6529NM.2026.007 were issued on eight contracts: Obscura Curated and Obscura
Foundry (own code), four Manifold creator contracts (WHO WE ARE, Carousel
Curated, Magnum Photos 75, Gregory Crewdson: Dream House), a Foundation
collection clone (WHO WE ARE 200) and a CXIP proxy (The Afronauts).  At one
finalized block hash the script reads each contract's runtime code, EIP-1967
implementation and admin slots, name and symbol, the implementation that an
EIP-1167 clone or the CXIP registry points to, and each token's ``tokenURI``.

It fetches each token's metadata document from the URI the contract returns
(Arweave directly, IPFS through a public gateway) and keeps the bytes.  It
reads each token's transfer history from the Blockscout index, then re-reads
the mint transaction receipt and its block over JSON-RPC and matches the
Transfer log from the zero address.  Every response is kept byte for byte.

Media are not fetched here.  The harvest of 29 November 2026 retrieved each
token's media into the Museum's preservation store; this script hashes and
decodes those retained copies (``--media-root``), records the harvest's
retrieval facts (``--harvest``), and compares any digest the metadata itself
declares.

The output proves the observed chain state, metadata bytes, transfer history
and media bytes.  It does not establish title, copyright, accession or the
condition of any earlier copy.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import ssl
import stat
import struct
import sys
import time

from safe_fetch import SafeHTTPSFetcher, _PinnedHTTPSConnection


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evidence" / "assembly-collection-objects-o3"
LOT_ID = "6529NM.2026.007"
RPC_URL = "https://rpc1.6529.io"
BLOCKSCOUT = "https://eth.blockscout.com/api/v2"
ERC721_TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
IPFS_GATEWAY = "https://ipfs.filebase.io/ipfs/"
USER_AGENT = "6529-Network-Museum/assembly-objects-o3-evidence-v1"
MUSEUM = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
CONTRACTS = {
    "0x13871d86f4b1641caee7540439de13c5725e6d31": "Obscura Curated",
    "0x4f47eb80e0c6b47766fae58be5fbeafe9505e134": "Obscura Foundry",
    "0x4866f5e34ae43987b93a929152eb3b95902bb0ca": "Gregory Crewdson: Dream House",
    "0x4f8786ed85baa21d7b0072c939db18e32116862c": "The Afronauts",
    "0x8f793086437a5aa2204ea18c9afeb9d7023ad839": "WHO WE ARE 200",
    "0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7": "Carousel Curated",
    "0xc293085ef1a17440eea6fc8053a50134233c9118": "WHO WE ARE",
    "0xe628b59d34f42b16c53f4d697f1ffd4d8d987b91": "Magnum Photos 75",
}
# The Afronauts proxy forwards each call to the implementation this registry
# returns for selector 0x58bfd996; the address and selector are in its code.
CXIP_REGISTRY = "0xc267d41f81308d7773ecb3bdd863a902acc01ade"
CXIP_SOURCE_SELECTOR = "58bfd996"
EIP1167_PREFIX = "363d3d373d3d3d363d73"
UPGRADE_SELECTORS = {"3659cfe6": "upgradeTo(address)", "4f1ef286": "upgradeToAndCall(address,bytes)"}
EIP1967_IMPLEMENTATION = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
EIP1967_ADMIN = "0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103"
SELECTOR = {
    "ownerOf": "6352211e",
    "name": "06fdde03",
    "symbol": "95d89b41",
    "owner": "8da5cb5b",
    "tokenURI": "c87b56dd",
    "royaltyInfo": "2a55205a",
    "tokenCreator": "40c1a064",
}
SCHEDULE = [1, 2, 3, *range(45, 60), *range(67, 71), *range(83, 93), *range(98, 103)]
CAIP19 = re.compile(r"^eip155:1/erc721:(0x[0-9a-f]{40})/([0-9]+)$")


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
    """Raised when the evidence boundary cannot be established."""


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def canonical_json(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def write_bytes(path: Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(value)


def prepare_output(path: Path) -> None:
    if path.exists():
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise EvidenceError("evidence output cannot be a link or reparse point")
        if any(path.iterdir()):
            raise EvidenceError(f"evidence output must be empty: {path.relative_to(ROOT).as_posix()}")
    else:
        path.mkdir(parents=True)


def fetch(url: str, *, method: str = "GET", body: bytes | None = None, accept: str = "application/json", allow_status: tuple[int, ...] = (200,)) -> tuple[bytes, dict[str, object]]:
    headers = {"Accept": accept, "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    last_error: Exception | None = None
    for attempt in range(5):
        time.sleep(0.1 if attempt == 0 else 2 * attempt)
        try:
            result = FETCHER.fetch(url, method=method, body=body, headers=headers, expires_at=datetime.now(UTC) + timedelta(seconds=60))
        except Exception as exc:  # transport failures are retried, then refused
            last_error = exc
            continue
        if result.observation.status in allow_status:
            return result.body, result.observation.to_dict()
        last_error = EvidenceError(f"{url}: HTTP {result.observation.status}")
    raise EvidenceError(f"fetch failed after retries: {last_error}")


RPC_SEQUENCE = 0


def rpc(method: str, params: list[object], *, allow_revert: bool = False, endpoint: str = RPC_URL) -> tuple[bytes, bytes, object, dict[str, object]]:
    global RPC_SEQUENCE
    RPC_SEQUENCE += 1
    request = {"jsonrpc": "2.0", "id": RPC_SEQUENCE, "method": method, "params": params}
    body = canonical_json(request)
    response_bytes, transport = fetch(endpoint, method="POST", body=body)
    try:
        response = json.loads(response_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"{method}: response is not JSON") from exc
    if not isinstance(response, dict) or response.get("jsonrpc") != "2.0" or response.get("id") != RPC_SEQUENCE:
        raise EvidenceError(f"{method}: malformed JSON-RPC response")
    if "error" in response and not allow_revert:
        raise EvidenceError(f"{method}: {response['error']}")
    return body, response_bytes, response.get("result"), transport


class RawStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.entries: list[dict[str, object]] = []
        self.seen: set[str] = set()

    def keep(self, category: str, request: bytes | None, response: bytes, transport: dict[str, object], media_type: str = "application/json") -> str:
        digest = sha256(response)
        relative = (Path("raw") / category / f"sha256-{digest}.json").as_posix()
        if relative not in self.seen:
            write_bytes(self.root / relative, response)
            self.seen.add(relative)
        entry: dict[str, object] = {
            "path": relative,
            "sha256": f"sha256:{digest}",
            "size": len(response),
            "byte_mode": "raw",
            "media_type": media_type,
            "observed_at": transport.get("observed_at"),
            "endpoint": transport.get("canonical_url"),
        }
        if request is not None:
            entry["request"] = json.loads(request.decode("utf-8"))
            entry["request_sha256"] = f"sha256:{sha256(request)}"
        self.entries.append(entry)
        return relative


def word_address(value: object) -> str:
    if not isinstance(value, str) or not value.startswith("0x") or len(value) != 66:
        raise EvidenceError("result is not one 32-byte word")
    return "0x" + value[-40:].lower()


def abi_string(value: object) -> str:
    if not isinstance(value, str) or not value.startswith("0x"):
        raise EvidenceError("result is not ABI data")
    data = bytes.fromhex(value[2:])
    offset = int.from_bytes(data[0:32], "big")
    length = int.from_bytes(data[offset : offset + 32], "big")
    return data[offset + 32 : offset + 32 + length].decode("utf-8")


def royalty(value: object) -> tuple[str, int]:
    if not isinstance(value, str) or len(value) != 130:
        raise EvidenceError("royaltyInfo result is not two words")
    return "0x" + value[26:66].lower(), int(value[66:], 16)


def gateway_url(uri: str) -> str:
    if uri.startswith("ipfs://"):
        return IPFS_GATEWAY + uri[len("ipfs://") :]
    if uri.startswith("https://arweave.net/"):
        return uri
    raise EvidenceError(f"metadata is neither on IPFS nor on Arweave: {uri}")


# --- Local media readings ---------------------------------------------------

MP4_CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl"}


def _boxes(handle, start: int, end: int):
    position = start
    while position + 8 <= end:
        handle.seek(position)
        size, kind = struct.unpack(">I4s", handle.read(8))
        header = 8
        if size == 1:
            size = struct.unpack(">Q", handle.read(8))[0]
            header = 16
        elif size == 0:
            size = end - position
        if size < header:
            raise EvidenceError("malformed ISO base media box")
        yield kind, position + header, position + size
        position += size


def moving_image_facts(path: Path) -> dict[str, object]:
    """Read the container header of an MP4 or QuickTime file without decoding."""

    facts: dict[str, object] = {"tracks": []}
    with path.open("rb") as handle:
        handle.seek(0, 2)
        end = handle.tell()

        def walk(start: int, stop: int, track: dict[str, object] | None) -> None:
            for kind, data, box_end in _boxes(handle, start, stop):
                if kind == b"trak":
                    current: dict[str, object] = {}
                    facts["tracks"].append(current)  # type: ignore[union-attr]
                    walk(data, box_end, current)
                    continue
                if kind in MP4_CONTAINERS:
                    walk(data, box_end, track)
                    continue
                handle.seek(data)
                if kind == b"ftyp":
                    facts["major_brand"] = handle.read(4).decode("latin-1")
                elif kind == b"mvhd":
                    version = handle.read(1)[0]
                    handle.read(3)
                    if version == 1:
                        handle.read(16)
                        scale, duration = struct.unpack(">IQ", handle.read(12))
                    else:
                        handle.read(8)
                        scale, duration = struct.unpack(">II", handle.read(8))
                    facts["duration_seconds"] = round(duration / scale, 3)
                elif kind == b"mdhd" and track is not None:
                    version = handle.read(1)[0]
                    handle.read(3)
                    if version == 1:
                        handle.read(16)
                        scale, duration = struct.unpack(">IQ", handle.read(12))
                    else:
                        handle.read(8)
                        scale, duration = struct.unpack(">II", handle.read(8))
                    track["timescale"] = scale
                    track["duration_seconds"] = round(duration / scale, 3)
                elif kind == b"stsd" and track is not None:
                    handle.read(8)
                    handle.read(4)
                    codec = handle.read(4).decode("latin-1")
                    track["codec"] = codec
                    if codec in {"avc1", "hvc1", "hev1", "apcn", "apch", "mp4v"}:
                        handle.read(6 + 2 + 16)
                        width, height = struct.unpack(">HH", handle.read(4))
                        track["width"] = width
                        track["height"] = height
                elif kind == b"stts" and track is not None:
                    handle.read(4)
                    count = struct.unpack(">I", handle.read(4))[0]
                    samples = 0
                    ticks = 0
                    for _ in range(count):
                        sample_count, delta = struct.unpack(">II", handle.read(8))
                        samples += sample_count
                        ticks += sample_count * delta
                    track["samples"] = samples
                    if ticks and track.get("timescale"):
                        track["sample_rate"] = round(samples * int(track["timescale"]) / ticks, 3)

        walk(0, end, None)
    video = [track for track in facts["tracks"] if "width" in track]  # type: ignore[union-attr]
    audio = [track for track in facts["tracks"] if track.get("codec") == "mp4a"]  # type: ignore[union-attr]
    if len(video) != 1:
        raise EvidenceError(f"{path.name}: expected one video track")
    return {
        "container": "QuickTime" if facts.get("major_brand") == "qt  " else "MPEG-4",
        "major_brand": facts.get("major_brand"),
        "duration_seconds": facts.get("duration_seconds"),
        "video_codec": video[0]["codec"],
        "width": video[0]["width"],
        "height": video[0]["height"],
        "frame_rate": video[0].get("sample_rate"),
        "frames": video[0].get("samples"),
        "audio_codec": audio[0]["codec"] if audio else None,
        "audio_sample_rate": audio[0].get("timescale") if audio else None,
        "track_codecs": [track.get("codec") for track in facts["tracks"]],  # type: ignore[union-attr]
    }


def still_image_facts(path: Path) -> dict[str, object]:
    from PIL import Image  # local preservation-copy reading only

    Image.MAX_IMAGE_PIXELS = None
    with Image.open(path) as image:
        exif = image.getexif()
        exif_ifd = exif.get_ifd(0x8769)
        facts: dict[str, object] = {
            "format": image.format,
            "mode": image.mode,
            "width": image.size[0],
            "height": image.size[1],
            "icc_profile_embedded": bool(image.info.get("icc_profile")),
            "progressive": bool(image.info.get("progressive") or image.info.get("progression")),
            "exif_camera": " ".join(str(value).strip() for value in (exif.get(271), exif.get(272)) if value) or None,
            "exif_software": (str(exif.get(305)).strip() or None) if exif.get(305) else None,
            "exif_date_time_original": exif_ifd.get(36867) if exif_ifd else None,
            "exif_date_time_modified": exif.get(306),
        }
        image.load()
        facts["decoded"] = True
    return facts


def media_reading(harvest_media: list[dict[str, object]], media_root: Path, number: int) -> list[dict[str, object]]:
    readings = []
    for item in harvest_media:
        digest = str(item["sha256"])
        extension = str(item["ext"])
        path = media_root / str(number) / f"{digest}.{extension}"
        data = path.read_bytes()
        observed = sha256(data)
        if observed != digest:
            raise EvidenceError(f".{number:03d}: retained media does not match the harvest digest")
        content_type = str(item["content_type"])
        reading: dict[str, object] = {
            "source_uri": item["source_uri"],
            "metadata_fields": item["fields"],
            "harvest_retrieval": {
                "gateway_url": item["fetched_from"],
                "final_url": item["final_url"],
                "retrieved_at": item["fetched_at"],
                "content_type": content_type,
            },
            "sha256": f"sha256:{observed}",
            "byte_length": len(data),
            "content_type": content_type,
            "hashed_at": now(),
        }
        if content_type.startswith("image/"):
            reading["image"] = still_image_facts(path)
        elif content_type.startswith("video/"):
            reading["moving_image"] = moving_image_facts(path)
        else:
            raise EvidenceError(f".{number:03d}: unsupported media type {content_type}")
        readings.append(reading)
    return readings


# --- Transfer history and mint ------------------------------------------------


def transfer_history(store: "RawStore", contract: str, token_id: str) -> tuple[list[dict[str, object]], list[str]]:
    """Read every indexed transfer of one token from Blockscout and keep each page."""

    items: list[dict[str, object]] = []
    pages: list[str] = []
    query = ""
    for _page in range(20):
        url = f"{BLOCKSCOUT}/tokens/{contract}/instances/{token_id}/transfers{query}"
        body, transport = fetch(url)
        pages.append(store.keep("transfer-index", None, body, transport))
        page = json.loads(body.decode("utf-8"))
        for row in page.get("items", []):
            items.append({
                "block_number": int(row["block_number"]),
                "timestamp": row["timestamp"],
                "transaction_hash": str(row["transaction_hash"]).lower(),
                "from": str(row["from"]["hash"]).lower(),
                "to": str(row["to"]["hash"]).lower(),
                "type": row.get("type"),
                "method": row.get("method"),
            })
        following = page.get("next_page_params")
        if not following:
            break
        query = "?" + "&".join(f"{key}={value}" for key, value in sorted(following.items()))
    else:
        raise EvidenceError(f"{contract}/{token_id}: transfer index did not end")
    items.sort(key=lambda row: (int(row["block_number"]), str(row["transaction_hash"])))
    return items, pages


def verify_mint(store: "RawStore", contract: str, token_id: str, transaction: str) -> dict[str, object]:
    """Re-read the indexed mint over JSON-RPC and match its Transfer log."""

    request, response, receipt, transport = rpc("eth_getTransactionReceipt", [transaction])
    receipt_raw = store.keep("mint-receipt", request, response, transport)
    if not isinstance(receipt, dict) or receipt.get("status") != "0x1":
        raise EvidenceError(f"{contract}/{token_id}: mint receipt missing or failed")
    matches = [
        log for log in receipt.get("logs", [])
        if str(log.get("address", "")).lower() == contract
        and len(log.get("topics", [])) == 4
        and log["topics"][0] == ERC721_TRANSFER
        and int(log["topics"][1], 16) == 0
        and int(log["topics"][3], 16) == int(token_id)
    ]
    if len(matches) != 1:
        raise EvidenceError(f"{contract}/{token_id}: mint receipt has no single Transfer from the zero address")
    log = matches[0]
    request, response, block, transport = rpc("eth_getBlockByNumber", [receipt["blockNumber"], False])
    block_raw = store.keep("mint-block", request, response, transport)
    if not isinstance(block, dict) or block.get("hash") != receipt.get("blockHash"):
        raise EvidenceError(f"{contract}/{token_id}: mint block hash does not match the receipt")
    return {
        "transaction_hash": transaction,
        "block_number": int(str(receipt["blockNumber"]), 16),
        "block_hash": block["hash"],
        "block_time": datetime.fromtimestamp(int(str(block["timestamp"]), 16), UTC).isoformat().replace("+00:00", "Z"),
        "log_index": int(str(log["logIndex"]), 16),
        "minted_to": "0x" + str(log["topics"][2])[-40:].lower(),
        "method": "Blockscout transfer index, then the transaction receipt and block re-read over JSON-RPC",
        "receipt_raw": receipt_raw,
        "block_raw": block_raw,
    }


def declared_digests(metadata: dict[str, object]) -> list[dict[str, object]]:
    """Collect the media digests a metadata document declares about itself."""

    declared: list[dict[str, object]] = []
    details = metadata.get("image_details")
    if isinstance(details, dict) and isinstance(details.get("sha256"), str):
        declared.append({"field": "image_details.sha256", "uri_field": "image", "sha256": details["sha256"].lower()})
    properties = metadata.get("properties")
    if isinstance(properties, dict) and isinstance(properties.get("raw_media_signature"), str):
        if str(properties.get("raw_media_signature_type", "")).upper() == "SHA-256":
            declared.append({
                "field": "properties.raw_media_signature",
                "uri_field": "properties.raw_media_file",
                "sha256": properties["raw_media_signature"].lower().removeprefix("0x"),
            })
    return declared


# --- Acquisition -------------------------------------------------------------


def acquire(harvest_path: Path, media_root: Path) -> dict[str, object]:
    harvest = json.loads(harvest_path.read_text(encoding="utf-8"))
    by_number = {int(item["n"]): item for item in harvest["tokens"]}
    prepare_output(OUTPUT)
    store = RawStore(OUTPUT)
    started_at = now()

    request, response, chain_id, transport = rpc("eth_chainId", [])
    store.keep("chain", request, response, transport)
    if chain_id != "0x1":
        raise EvidenceError("RPC endpoint is not Ethereum mainnet")
    request, response, finalized, transport = rpc("eth_getBlockByNumber", ["finalized", False])
    store.keep("chain", request, response, transport)
    if not isinstance(finalized, dict):
        raise EvidenceError("finalized block unavailable")
    block_hash = str(finalized["hash"])
    block_number = int(str(finalized["number"]), 16)
    block_time = datetime.fromtimestamp(int(str(finalized["timestamp"]), 16), UTC).isoformat().replace("+00:00", "Z")
    selector = {"blockHash": block_hash, "requireCanonical": True}

    def call(category: str, to: str, data: str, *, allow_revert: bool = False) -> tuple[object, str]:
        request, response, result, transport = rpc("eth_call", [{"to": to, "data": "0x" + data}, selector], allow_revert=allow_revert)
        return result, store.keep(category, request, response, transport)

    def code_at(address: str) -> tuple[bytes, str]:
        request, response, code, transport = rpc("eth_getCode", [address, selector])
        return bytes.fromhex(str(code)[2:]), store.keep("code", request, response, transport)

    def upgrade_selectors(code: bytes) -> list[str]:
        code_hex = code.hex()
        return sorted(name for selector_hex, name in UPGRADE_SELECTORS.items() if "63" + selector_hex in code_hex)

    contracts: dict[str, dict[str, object]] = {}
    for address, label in CONTRACTS.items():
        code_bytes, code_raw = code_at(address)
        request, response, implementation_word, transport = rpc("eth_getStorageAt", [address, EIP1967_IMPLEMENTATION, selector])
        implementation_raw = store.keep("storage", request, response, transport)
        request, response, admin_word, transport = rpc("eth_getStorageAt", [address, EIP1967_ADMIN, selector])
        admin_raw = store.keep("storage", request, response, transport)
        implementation = word_address(implementation_word)
        admin = word_address(admin_word)
        name, name_raw = call("contract", address, SELECTOR["name"])
        symbol, symbol_raw = call("contract", address, SELECTOR["symbol"])
        owner, owner_raw = call("contract", address, SELECTOR["owner"], allow_revert=True)
        code_hex = code_bytes.hex()
        facts: dict[str, object] = {
            "label": label,
            "name": abi_string(name),
            "symbol": abi_string(symbol),
            "runtime_code_bytes": len(code_bytes),
            "runtime_code_sha256": f"sha256:{sha256(code_bytes)}",
            "runtime_code_raw": code_raw,
            "runtime_code_upgrade_selectors": upgrade_selectors(code_bytes),
            "eip1967_implementation": None if int(implementation, 16) == 0 else implementation,
            "eip1967_implementation_raw": implementation_raw,
            "eip1967_admin": None if int(admin, 16) == 0 else admin,
            "eip1967_admin_raw": admin_raw,
            "owner": word_address(owner) if isinstance(owner, str) and len(owner) == 66 else None,
            "owner_raw": owner_raw,
            "name_raw": name_raw,
            "symbol_raw": symbol_raw,
        }
        delegate = None
        if facts["eip1967_implementation"]:
            facts["code_kind"] = "eip1967_proxy"
            delegate = str(facts["eip1967_implementation"])
        elif code_hex.startswith(EIP1167_PREFIX):
            facts["code_kind"] = "eip1167_clone"
            delegate = "0x" + code_hex[len(EIP1167_PREFIX):len(EIP1167_PREFIX) + 40]
        elif CXIP_REGISTRY.removeprefix("0x") in code_hex and CXIP_SOURCE_SELECTOR in code_hex:
            facts["code_kind"] = "cxip_registry_proxy"
            source, source_raw = call("contract", CXIP_REGISTRY, CXIP_SOURCE_SELECTOR)
            delegate = word_address(source)
            facts["cxip_registry"] = CXIP_REGISTRY
            facts["cxip_registry_selector"] = "0x" + CXIP_SOURCE_SELECTOR
            facts["cxip_registry_answer_raw"] = source_raw
        else:
            facts["code_kind"] = "own_runtime_code"
        if delegate:
            delegate_bytes, delegate_raw = code_at(delegate)
            facts["delegate_implementation"] = delegate
            facts["delegate_code_bytes"] = len(delegate_bytes)
            facts["delegate_code_sha256"] = f"sha256:{sha256(delegate_bytes)}"
            facts["delegate_code_raw"] = delegate_raw
            facts["delegate_code_upgrade_selectors"] = upgrade_selectors(delegate_bytes)
        contracts[address] = facts

    objects = []
    for number in SCHEDULE:
        item = by_number[number]
        match = CAIP19.fullmatch(str(item["caip19"]))
        if not match:
            raise EvidenceError(f".{number:03d}: unexpected CAIP-19 {item['caip19']}")
        contract, token_id = match.group(1), match.group(2)
        if contract not in CONTRACTS:
            raise EvidenceError(f".{number:03d}: contract outside this group")
        token_word = f"{int(token_id):064x}"
        owner_result, owner_raw = call("owner-of", contract, SELECTOR["ownerOf"] + token_word)
        if word_address(owner_result) != MUSEUM:
            raise EvidenceError(f".{number:03d}: ownerOf is not the Museum")
        uri_result, uri_raw = call("token-uri", contract, SELECTOR["tokenURI"] + token_word)
        token_uri = abi_string(uri_result)
        reading: dict[str, object] = {
            "object_id": f"{LOT_ID}.{number:03d}",
            "schedule_number": number,
            "caip19": item["caip19"],
            "contract": contract,
            "contract_label": CONTRACTS[contract],
            "token_id": token_id,
            "owner_of": MUSEUM,
            "owner_of_raw": owner_raw,
            "token_uri": token_uri,
            "token_uri_raw": uri_raw,
        }
        metadata_url = gateway_url(token_uri)
        metadata_bytes, metadata_transport = fetch(metadata_url, accept="*/*")
        metadata_raw = store.keep("metadata", None, metadata_bytes, metadata_transport)
        metadata = json.loads(metadata_bytes.decode("utf-8"))
        reading["metadata"] = {
            "fetch_url": metadata_url,
            "raw": metadata_raw,
            "sha256": f"sha256:{sha256(metadata_bytes)}",
            "byte_length": len(metadata_bytes),
            "observed_at": metadata_transport.get("observed_at"),
            "matches_harvest_bytes": sha256(metadata_bytes) == item["metadata_sha256"],
            "name": metadata.get("name"),
            "fields": sorted(metadata),
        }
        media = media_reading(item["media"], media_root, number)
        reading["media"] = media
        checks = []
        for declared in declared_digests(metadata):
            observed = [entry["sha256"] for entry in media if declared["uri_field"] in entry["metadata_fields"]]
            checks.append({**declared, "observed_sha256": observed[0] if observed else None,
                           "matches": bool(observed) and observed[0] == "sha256:" + str(declared["sha256"])})
        reading["declared_media_digests"] = checks
        transfers, pages = transfer_history(store, contract, token_id)
        mints = [row for row in transfers if row["from"] == "0x" + "0" * 40]
        if len(mints) != 1:
            raise EvidenceError(f".{number:03d}: expected one indexed mint, found {len(mints)}")
        reading["transfers"] = transfers
        reading["transfer_index_raw"] = pages
        reading["mint"] = verify_mint(store, contract, token_id, str(mints[0]["transaction_hash"]))
        delivery = item["custody"][0]
        last = transfers[-1]
        if last["transaction_hash"] != str(delivery["tx"]).lower() or last["to"] != MUSEUM:
            raise EvidenceError(f".{number:03d}: the last indexed transfer is not the delivery to the Museum")
        objects.append(reading)

    summary = {
        "record_id": "6529NM.2026.007.O3-TECHNICAL-EVIDENCE",
        "record_type": "assembly_objects_technical_evidence",
        "accession_id": LOT_ID,
        "network": "Ethereum mainnet",
        "chain_id": "eip155:1",
        "rpc_endpoint": RPC_URL,
        "transfer_index": BLOCKSCOUT,
        "ipfs_gateway": IPFS_GATEWAY,
        "museum_address": MUSEUM,
        "started_at": started_at,
        "observed_at": now(),
        "finalized_block": {"number": block_number, "hash": block_hash, "timestamp": block_time},
        "state_selector": selector,
        "contracts": contracts,
        "objects": objects,
        "counts": {
            "objects": len(objects),
            "contracts": len(contracts),
            "metadata_documents": len(objects),
            "metadata_matching_harvest": sum(1 for item in objects if item["metadata"]["matches_harvest_bytes"]),  # type: ignore[index]
            "media_files": sum(len(item["media"]) for item in objects),  # type: ignore[arg-type]
            "declared_media_digests": sum(len(item["declared_media_digests"]) for item in objects),  # type: ignore[arg-type]
            "declared_media_digests_matching": sum(1 for item in objects for check in item["declared_media_digests"] if check["matches"]),  # type: ignore[union-attr]
            "mints_verified": len(objects),
        },
        "raw_evidence": store.entries,
        "limitations": [
            "Chain reads are at one finalized block; token URIs, metadata hosts and gateways can change later.",
            "Media bytes were retrieved by the harvest of 29 November 2026 and are hashed here from the Museum's retained copies; the media files are not in this package.",
            "Transfers between mint and delivery come from the Blockscout index; the mint is re-read over JSON-RPC and the delivery is proved by the lot custody package.",
        ],
    }
    write_bytes(OUTPUT / "summary.json", pretty_json(summary))
    write_manifest(OUTPUT)
    return summary


def write_manifest(root: Path) -> None:
    entries = []
    for path in sorted(item for item in root.rglob("*") if item.is_file() and item.name != "manifest.json"):
        payload = path.read_bytes()
        entries.append(
            {
                "path": path.relative_to(root).as_posix(),
                "sha256": sha256(payload),
                "size": len(payload),
                "media_type": "application/json",
                "byte_mode": "raw",
            }
        )
    write_bytes(root / "manifest.json", pretty_json({"hash_algorithm": "sha256", "byte_mode": "raw", "generated_at": now(), "entries": entries}))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--harvest", type=Path, required=True, help="harvest snapshot tokens.json (29 Nov 2026)")
    parser.add_argument("--media-root", type=Path, required=True, help="the Museum's retained originals for lot 2026.007")
    args = parser.parse_args()
    try:
        summary = acquire(args.harvest, args.media_root)
    except (EvidenceError, OSError, ValueError, KeyError) as exc:
        print(f"Assembly objects O3 evidence acquisition refused: {exc}")
        return 1
    print(json.dumps({"finalized_block": summary["finalized_block"], "counts": summary["counts"]}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
