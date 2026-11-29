#!/usr/bin/env python3
"""Acquire the technical evidence for the Assembly works on the OpenSea Shared Storefront.

Fifty-two works in lot 6529NM.2026.007 are ERC-1155 tokens on the OpenSea
Shared Storefront contract (0x495f947276749ce646f68ac8c248420045cb7b5e).  Their
metadata is served by OpenSea's API and can be changed by OpenSea; their images
sit on OpenSea's image CDN.  This tool records, for each of those tokens:

* the contract facts that govern the metadata, read at the finalized block of
  the lot's custody evidence: runtime code size and Keccak-256, the EIP-1967
  implementation slot, ``name()``, ``owner()``, ``templateURI()``, and for each
  token ``uri(id)`` and ``totalSupply(id)``;
* the metadata JSON served at the URI the contract names, fetched now;
* the metadata JSON retained by the Museum's harvest earlier on 29 November
  2026, verified against its recorded SHA-256 and kept byte for byte;
* the harvest's observation of the original image file (URL, bytes, SHA-256),
  and, with ``--media-root``, a decode check of the Museum's retained copy.

Every JSON-RPC and HTTPS response is retained byte for byte.  The output records
what was served and what the Museum holds.  It does not establish title,
copyright, display terms or accession.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import time

from Crypto.Hash import keccak

from safe_fetch import SafeHTTPSFetcher


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evidence" / "assembly-collection-opensea-storefront"
CUSTODY_SUMMARY = ROOT / "evidence" / "assembly-collection-custody" / "summary.json"
ACCESSION_ID = "6529NM.2026.007"
CONTRACT = "0x495f947276749ce646f68ac8c248420045cb7b5e"
CONTRACT_CHECKSUM = "0x495f947276749Ce646f68AC8c248420045cb7b5e"
RPC_URL = "https://rpc1.6529.io"
USER_AGENT = "6529-Network-Museum/assembly-opensea-storefront-evidence-v1"
EIP1967_IMPLEMENTATION_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
SELECTORS = {
    "name()": "06fdde03",
    "owner()": "8da5cb5b",
    "templateURI()": "f923e8c3",
    "uri(uint256)": "0e89341c",
    "totalSupply(uint256)": "bd85b039",
}
HARVEST_OBSERVED_NOTE = (
    "Retained from the Museum's read-only harvest of the 160 scheduled tokens on 29 November 2026. "
    "The harvest fetched OpenSea's v2 metadata endpoint; the bytes are kept unchanged and verified against the harvest's SHA-256."
)

FETCHER = SafeHTTPSFetcher()


class EvidenceError(RuntimeError):
    """Raised when the exact evidence boundary cannot be established."""


def canonical_json(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def keccak256(value: bytes) -> str:
    digest = keccak.new(digest_bits=256)
    digest.update(value)
    return "0x" + digest.hexdigest()


def prepare_output(path: Path) -> None:
    if path.exists():
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise EvidenceError("evidence output cannot be a link or reparse point")
        if any(path.iterdir()):
            raise EvidenceError(f"evidence output must be empty: {path.relative_to(ROOT).as_posix()}")
    else:
        path.mkdir(parents=True)


def fetch(url: str, *, method: str = "GET", body: bytes | None = None) -> tuple[bytes, dict[str, object]]:
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    if body is not None:
        headers["Content-Type"] = "application/json"
    last_error: Exception | None = None
    for attempt in range(4):
        time.sleep(0.25 + attempt)
        try:
            result = FETCHER.fetch(url, method=method, body=body, headers=headers, expires_at=datetime.now(UTC) + timedelta(seconds=45))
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
    response = json.loads(response_bytes.decode("utf-8"))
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

    def keep(self, category: str, response: bytes, *, observed_at: object, endpoint: object, request: bytes | None = None, note: str | None = None) -> dict[str, object]:
        digest = sha256(response)
        relative = Path("raw") / category / f"sha256-{digest}.json"
        if relative.as_posix() not in self.seen:
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(response)
            self.seen.add(relative.as_posix())
        entry: dict[str, object] = {
            "path": relative.as_posix(),
            "sha256": f"sha256:{digest}",
            "size": len(response),
            "byte_mode": "raw",
            "media_type": "application/json",
            "observed_at": observed_at,
            "endpoint": endpoint,
        }
        if request is not None:
            entry["request_sha256"] = f"sha256:{sha256(request)}"
            entry["request"] = json.loads(request.decode("utf-8"))
        if note:
            entry["note"] = note
        self.entries.append(entry)
        return entry


def decode_string(result: object) -> str:
    if not isinstance(result, str) or not result.startswith("0x"):
        raise EvidenceError("ABI string result is malformed")
    data = bytes.fromhex(result[2:])
    offset = int.from_bytes(data[0:32], "big")
    length = int.from_bytes(data[offset:offset + 32], "big")
    return data[offset + 32:offset + 32 + length].decode("utf-8")


def decode_word(result: object) -> int:
    if not isinstance(result, str) or not result.startswith("0x") or len(result) != 66:
        raise EvidenceError("ABI word result is malformed")
    return int(result, 16)


def call(store: RawStore, block: dict[str, object], category: str, signature: str, argument: int | None = None) -> tuple[object, dict[str, object]]:
    data = "0x" + SELECTORS[signature] + (format(argument, "064x") if argument is not None else "")
    request, response, result, transport = rpc("eth_call", [{"to": CONTRACT, "data": data}, block])
    entry = store.keep(category, response, observed_at=transport.get("observed_at"), endpoint=transport.get("canonical_url"), request=request)
    return result, entry


def media_check(path: Path) -> dict[str, object]:
    from PIL import Image, ImageCms

    Image.MAX_IMAGE_PIXELS = None
    data = path.read_bytes()
    with Image.open(path) as image:
        image.load()
        check: dict[str, object] = {
            "decoded": True,
            "format": image.format,
            "width": image.size[0],
            "height": image.size[1],
            "mode": image.mode,
        }
        icc = image.info.get("icc_profile")
        if icc:
            check["icc_profile_sha256"] = f"sha256:{sha256(icc)}"
            try:
                profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))
                check["icc_profile_description"] = ImageCms.getProfileDescription(profile).strip()
            except Exception:  # an unreadable profile is reported, not repaired
                check["icc_profile_description"] = None
        else:
            check["icc_profile_sha256"] = None
        if "A" in image.getbands():
            histogram = image.getchannel("A").histogram()
            total = sum(histogram)
            check["alpha_fully_transparent_fraction"] = round(histogram[0] / total, 4)
            check["alpha_partially_transparent_fraction"] = round(1 - (histogram[0] + histogram[255]) / total, 4)
    check["bytes"] = len(data)
    check["sha256"] = f"sha256:{sha256(data)}"
    return check


def acquire(harvest: Path, media_root: Path | None) -> None:
    custody = json.loads(CUSTODY_SUMMARY.read_text(encoding="utf-8"))
    finalized = custody["finalized_block"]
    block = {"blockHash": finalized["hash"], "requireCanonical": True}
    objects = [item for item in custody["objects"] if item["contract"] == CONTRACT]
    if len(objects) != 52:
        raise EvidenceError(f"expected 52 OpenSea Shared Storefront objects, found {len(objects)}")
    tokens = {item["n"]: item for item in json.loads((harvest / "tokens.json").read_text(encoding="utf-8"))["tokens"]}

    prepare_output(OUTPUT)
    store = RawStore(OUTPUT)

    request, response, code, transport = rpc("eth_getCode", [CONTRACT, block])
    store.keep("contract", response, observed_at=transport.get("observed_at"), endpoint=transport.get("canonical_url"), request=request)
    code_bytes = bytes.fromhex(str(code)[2:])
    request, response, implementation, transport = rpc("eth_getStorageAt", [CONTRACT, EIP1967_IMPLEMENTATION_SLOT, block])
    store.keep("contract", response, observed_at=transport.get("observed_at"), endpoint=transport.get("canonical_url"), request=request)
    name_result, _ = call(store, block, "contract", "name()")
    owner_result, _ = call(store, block, "contract", "owner()")
    template_result, _ = call(store, block, "contract", "templateURI()")
    template = decode_string(template_result)
    contract = {
        "address": CONTRACT,
        "name": decode_string(name_result),
        "owner": "0x" + str(owner_result)[-40:].lower(),
        "runtime_code_bytes": len(code_bytes),
        "runtime_code_keccak256": keccak256(code_bytes),
        "eip1967_implementation_slot": implementation,
        "proxy": int(str(implementation), 16) != 0,
        "template_uri": template,
        "token_id_layout": "The token ID packs the minting account (high 160 bits), an index (next 56 bits) and a maximum supply (low 40 bits).",
    }
    if contract["proxy"]:
        raise EvidenceError("the contract unexpectedly reports an EIP-1967 implementation")

    results = []
    for item in sorted(objects, key=lambda row: row["schedule_number"]):
        number = item["schedule_number"]
        token = tokens[number]
        token_id = int(item["token_id"])
        if token["token_id"] != item["token_id"] or token["caip19"] != item["caip19"]:
            raise EvidenceError(f"harvest identity differs from custody evidence for item {number}")
        uri_result, uri_entry = call(store, block, "token-uri", "uri(uint256)", token_id)
        supply_result, supply_entry = call(store, block, "total-supply", "totalSupply(uint256)", token_id)
        uri = decode_string(uri_result)
        resolved = uri.replace("{id}", format(token_id, "064x"))
        metadata_bytes, metadata_transport = fetch(resolved)
        metadata_entry = store.keep("metadata-contract-uri", metadata_bytes, observed_at=metadata_transport.get("observed_at"), endpoint=metadata_transport.get("canonical_url"))
        harvest_bytes = (harvest / token["metadata_file"]).read_bytes()
        if sha256(harvest_bytes) != token["metadata_sha256"]:
            raise EvidenceError(f"harvest metadata for item {number} differs from its recorded SHA-256")
        harvest_entry = store.keep("metadata-harvest", harvest_bytes, observed_at=token["metadata_fetched_at"], endpoint=token["metadata_fetched_from"], note=HARVEST_OBSERVED_NOTE)
        metadata = json.loads(metadata_bytes.decode("utf-8"))
        media = token["media"]
        if len(media) != 1:
            raise EvidenceError(f"item {number} has {len(media)} harvested media files")
        original = media[0]
        row: dict[str, object] = {
            "object_id": item["object_id"],
            "schedule_number": number,
            "caip19": item["caip19"],
            "token_id": item["token_id"],
            "token_id_hex": "0x" + format(token_id, "064x"),
            "minting_account_from_token_id": "0x" + format(token_id >> 96, "040x"),
            "index_from_token_id": (token_id >> 40) & ((1 << 56) - 1),
            "max_supply_from_token_id": token_id & ((1 << 40) - 1),
            "total_supply": decode_word(supply_result),
            "uri": uri,
            "uri_is_template": uri == template,
            "metadata_url": resolved,
            "metadata": {
                "contract_uri_capture": metadata_entry["path"],
                "contract_uri_sha256": metadata_entry["sha256"],
                "contract_uri_observed_at": metadata_entry["observed_at"],
                "harvest_capture": harvest_entry["path"],
                "harvest_sha256": harvest_entry["sha256"],
                "harvest_observed_at": harvest_entry["observed_at"],
                "harvest_endpoint": harvest_entry["endpoint"],
                "identical_bytes": metadata_entry["sha256"] == harvest_entry["sha256"],
                "name": metadata.get("name"),
                "image": metadata.get("image"),
                "animation_url": metadata.get("animation_url"),
                "external_link": metadata.get("external_link"),
            },
            "original_image": {
                "url": original["source_uri"],
                "content_type": original["content_type"],
                "bytes": original["bytes"],
                "sha256": f"sha256:{original['sha256']}",
                "width": original["pixels"]["width"],
                "height": original["pixels"]["height"],
                "observed_at": original["fetched_at"],
                "observation": "Fetched by the Museum's harvest from OpenSea's image CDN; the Museum keeps a copy of these bytes in its media store.",
            },
            "raw": {"uri": uri_entry["path"], "total_supply": supply_entry["path"]},
        }
        if metadata.get("image") != original["source_uri"]:
            raise EvidenceError(f"item {number}: metadata image URL differs from the harvested media URL")
        if media_root is not None:
            local = media_root / str(number) / f"{original['sha256']}.{original['ext']}"
            check = media_check(local)
            if check["sha256"] != f"sha256:{original['sha256']}" or check["bytes"] != original["bytes"]:
                raise EvidenceError(f"item {number}: retained media copy differs from the harvest observation")
            check["checked_at"] = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
            row["museum_media_check"] = check
        results.append(row)
        print(f"{item['object_id']}: uri ok, metadata {'unchanged' if row['metadata']['identical_bytes'] else 'CHANGED'}")

    summary = {
        "record_type": "ASSEMBLY_OPENSEA_STOREFRONT_TECHNICAL_OBSERVATION",
        "record_id": f"{ACCESSION_ID}.TECH-EVIDENCE-OS-01",
        "accession_id": ACCESSION_ID,
        "network": "Ethereum mainnet",
        "chain_id": "eip155:1",
        "rpc_endpoint": RPC_URL,
        "state_selector": block,
        "finalized_block": finalized,
        "contract": contract,
        "counts": {
            "objects": len(results),
            "uri_is_template": sum(1 for row in results if row["uri_is_template"]),
            "total_supply_one": sum(1 for row in results if row["total_supply"] == 1),
            "max_supply_one": sum(1 for row in results if row["max_supply_from_token_id"] == 1),
            "metadata_identical_to_harvest": sum(1 for row in results if row["metadata"]["identical_bytes"]),
            "media_checked": sum(1 for row in results if "museum_media_check" in row),
        },
        "objects": results,
        "limitations": [
            "The contract returns OpenSea's metadata template for every token; no token-specific URI is set. The metadata is whatever OpenSea's API serves at the time of the request.",
            "The image URLs point to OpenSea's image CDN. The metadata names no content-addressed copy of any image.",
            "The two metadata captures fix the bytes served at the two observation times only. OpenSea can change them.",
            "Original image bytes are identified here by SHA-256 and kept in the Museum's media store; they are not stored in this repository.",
        ],
        "observed_at": datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "raw_evidence": store.entries,
    }
    summary_bytes = pretty_json(summary)
    (OUTPUT / "summary.json").write_bytes(summary_bytes)
    files = {str(entry["path"]): entry for entry in store.entries}
    entries = [
        {"path": path, "sha256": str(entry["sha256"]).removeprefix("sha256:"), "size": entry["size"], "byte_mode": "raw", "media_type": "application/json"}
        for path, entry in sorted(files.items())
    ]
    entries.append({"path": "summary.json", "sha256": sha256(summary_bytes), "size": len(summary_bytes), "byte_mode": "raw", "media_type": "application/json"})
    manifest = {"hash_algorithm": "sha256", "byte_mode": "raw", "entries": entries}
    (OUTPUT / "manifest.json").write_bytes(pretty_json(manifest))
    print(json.dumps(summary["counts"]))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harvest", type=Path, required=True, help="folder holding the harvest's tokens.json and metadata/<n>.json")
    parser.add_argument("--media-root", type=Path, help="folder holding the retained originals as <n>/<sha256>.<ext>")
    args = parser.parse_args(argv)
    acquire(args.harvest.resolve(), args.media_root.resolve() if args.media_root else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
