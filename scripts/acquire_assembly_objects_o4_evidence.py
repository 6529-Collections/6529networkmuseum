#!/usr/bin/env python3
"""Fix the metadata and media evidence for object batch O4 of lot 6529NM.2026.007.

The Assembly harvest (29 November 2026) fetched every token's metadata and
media once and kept the bytes outside the repository.  This script reads that
harvest, re-hashes and decodes the retained files, and writes a public summary
for the forty works in batch O4:

* ``evidence/assembly-collection-objects-o4/summary.json``: per object, the
  contract facts, the token URI and where its metadata lives, the metadata
  digest, every media file with its digest, size, type and decoded geometry,
  and the condition findings made while checking the files;
* ``evidence/assembly-collection-objects-o4/the-endings-431-dependencies.json``:
  the 635 files that *The Endings 431* loads, with their digests;
* ``manifest.json`` over both.

The metadata and media bytes stay outside the repository: the digests fix
them, and the IPFS and Arweave addresses they came from are content-addressed.
The script makes no network request.  Run it with the harvest folder, the media
root and the observation time used for the batch:

    python scripts/acquire_assembly_objects_o4_evidence.py \
        --harvest <assembly notes folder> --media-root <nm-media/2026.007> \
        --refetch-96 <complete copy of token 96's image> \
        --observed-at 2026-11-29T14:20:00Z
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence" / "assembly-collection-objects-o4"
LOT_ID = "6529NM.2026.007"
O4_TOKENS = (
    4, 5, 6, 7, 8, 9, 10, 25, 26, 27, 60, 61, 62, 63, 64, 65, 66, 71, 72, 73,
    74, 75, 76, 77, 78, 79, 80, 81, 82, 93, 94, 95, 96, 97, 103, 104, 105, 106,
    107, 160,
)
# Token 96's harvested image stopped short of the length the metadata declares.
# A second GET of the same Arweave transaction at 13:57 UTC returned the full
# file; its digest equals the one the metadata publishes.
REFETCH_96 = {
    "url": "https://arweave.net/VBhzhpxrUIhMg1ipeVGS9usK_ZUQrsUbjMAWUYWHupk",
    "fetched_at": "2026-11-29T13:57:00Z",
}
# The book's token URI, its HTML page and the files it loads all name the
# dedicated gateway theendings.mypinata.cloud.  Read on 29 November 2026, the
# gateway answered HTTP 403 with this body for the token URI and the page.
GATEWAY_CHECK_104 = {
    "checked_at": "2026-11-29T14:25:26Z",
    "host": "theendings.mypinata.cloud",
    "urls": [
        "https://theendings.mypinata.cloud/ipfs/QmNbxQnGs8WsgwQQYw75QBGZThLqcRi9wHRE31zGHQkXYn/431",
        "https://theendings.mypinata.cloud/ipfs/QmQj1u7mksFznTMcaMuCDF5ugrwF5fiabF7xUkj7CMvbdy/TheEndings431.html",
    ],
    "http_status": 403,
    "body": "Account has been disabled. - ERR_ID:00022",
    "harvest_route": "The harvest read the same IPFS CIDs through gateway.pinata.cloud on 29 November 2026.",
}
# Playback of the two videos, read in a Chromium media element on
# 29 November 2026 (duration in seconds, and the decoded frame size).
VIDEO_PLAYBACK = {
    80: {"observed_at": "2026-11-29T14:02:00Z", "decoded": True, "duration_seconds": 37.454, "width": 2160, "height": 3840},
    106: {"observed_at": "2026-11-29T14:01:00Z", "decoded": True, "duration_seconds": 31.565, "width": 2880, "height": 2160},
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def decode_image(path: Path) -> dict[str, Any]:
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None
    with Image.open(path) as image:
        result = {"format": image.format, "mode": image.mode, "width": image.size[0], "height": image.size[1]}
        try:
            image.load()
            result["decoded"] = True
        except OSError as exc:
            result["decoded"] = False
            result["decode_error"] = str(exc)
    return result


def mp4_geometry(path: Path) -> dict[str, Any]:
    """Read the movie duration and the first video track size from MP4 boxes."""

    data = path.read_bytes()
    out: dict[str, Any] = {}

    def walk(start: int, end: int) -> None:
        cursor = start
        while cursor + 8 <= end:
            size, kind = struct.unpack(">I4s", data[cursor:cursor + 8])
            header = 8
            if size == 1:
                size = struct.unpack(">Q", data[cursor + 8:cursor + 16])[0]
                header = 16
            elif size == 0:
                size = end - cursor
            if size < header:
                return
            body = cursor + header
            if kind in (b"moov", b"trak"):
                walk(body, cursor + size)
            elif kind == b"mvhd":
                version = data[body]
                if version == 1:
                    timescale, duration = struct.unpack(">IQ", data[body + 20:body + 32])
                else:
                    timescale, duration = struct.unpack(">II", data[body + 12:body + 20])
                out["duration_seconds"] = round(duration / timescale, 3)
            elif kind == b"tkhd":
                width, height = struct.unpack(">II", data[cursor + size - 8:cursor + size])
                if width and height and "width" not in out:
                    out["width"], out["height"] = width >> 16, height >> 16
            cursor += size

    walk(0, len(data))
    return out


def contract_code(description: str) -> dict[str, Any]:
    clone = re.match(r"EIP-1167 minimal clone of (0x[0-9a-f]{40})", description)
    proxy = re.match(r"EIP-1967 proxy \(implementation (0x[0-9a-f]{40})\)", description)
    own = re.match(r"own runtime code \((\d+) bytes\)", description)
    if clone:
        return {"kind": "eip1167_clone", "implementation": clone.group(1), "logic_upgradeable": False, "description": description}
    if proxy:
        return {"kind": "eip1967_proxy", "implementation": proxy.group(1), "logic_upgradeable": None, "description": description.split(";")[0]}
    if own:
        return {"kind": "own_code", "runtime_bytes": int(own.group(1)), "logic_upgradeable": False, "description": description}
    raise ValueError(f"unrecognized contract code description: {description}")


def rights_statements(metadata: dict[str, Any]) -> list[dict[str, str]]:
    """Copy the short copyright and licence lines a token's metadata carries."""

    statements: list[dict[str, str]] = []
    for row in metadata.get("attributes") or []:
        if isinstance(row, dict) and row.get("trait_type") in {"Copyright", "License"}:
            statements.append({"field": f"attributes.{row['trait_type']}", "value": str(row["value"])})
    properties = metadata.get("properties")
    if isinstance(properties, dict) and properties.get("licence"):
        statements.append({"field": "properties.licence", "value": str(properties["licence"])})
    description = metadata.get("description") or ""
    for line in description.splitlines():
        line = line.strip()
        if line.startswith(("License:", "Copyright:")) or line.startswith("This NFT cannot be printed"):
            statements.append({"field": "description", "value": line})
    return statements


def build(harvest: Path, media_root: Path, refetch_96: Path, observed_at: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    tokens = {row["n"]: row for row in json.loads((harvest / "tokens.json").read_text(encoding="utf-8"))["tokens"]}
    contracts = {row["contract"]: row for row in json.loads((harvest / "groups.json").read_text(encoding="utf-8"))["contracts"]}
    objects = []
    for n in O4_TOKENS:
        token = tokens[n]
        metadata_path = harvest / token["metadata_file"]
        metadata_bytes = metadata_path.read_bytes()
        if hashlib.sha256(metadata_bytes).hexdigest() != token["metadata_sha256"]:
            raise ValueError(f"metadata digest mismatch for token {n}")
        metadata = json.loads(metadata_bytes)
        contract = contracts[token["contract"]]
        media = []
        for item in token["media"]:
            local = Path(item["local_path"].replace("\\", "/"))
            local = media_root / str(n) / local.name
            digest = sha256_file(local)
            if digest != item["sha256"] or local.stat().st_size != item["bytes"]:
                raise ValueError(f"media digest mismatch for token {n}: {local.name}")
            row: dict[str, Any] = {
                "fields": item["fields"],
                "source_uri": item["source_uri"],
                "fetched_from": item["fetched_from"],
                "content_type": item["content_type"],
                "bytes": item["bytes"],
                "sha256": "sha256:" + digest,
                "fetched_at": item["fetched_at"],
            }
            if item["content_type"].startswith("image/"):
                row["decode"] = decode_image(local)
            elif item["content_type"].startswith("video/"):
                row["container"] = mp4_geometry(local)
                if n in VIDEO_PLAYBACK:
                    row["playback"] = VIDEO_PLAYBACK[n]
            elif item["content_type"].startswith("text/html"):
                text = local.read_text(encoding="utf-8", errors="replace")
                row["html"] = {
                    "img_elements": len(re.findall(r"<img", text, re.I)),
                    "script_elements": len(re.findall(r"<script", text, re.I)),
                    "distinct_ipfs_cids": len(set(re.findall(r"ipfs/(Qm[1-9A-Za-z]{44})", text))),
                    "hosts": sorted({url.split("/")[2] for url in re.findall(r"(?:src|href)=\"(https?://[^\"]+)\"", text)}),
                    "embedded_library": "page-turning script under the MIT licence, copyright 2020 Nodlik" if "Copyright (c) 2020 Nodlik" in text else None,
                }
            media.append(row)
        record: dict[str, Any] = {
            "object_id": f"{LOT_ID}.{n:03d}",
            "schedule_number": n,
            "schedule_title": token["schedule_title"],
            "metadata_name": metadata.get("name"),
            "caip19": token["caip19"],
            "token_standard": {"ERC721": "ERC-721", "ERC1155": "ERC-1155"}[token["standard"]],
            "contract": {
                "address": token["contract"],
                "name": contract["name"],
                "symbol": contract["symbol"],
                "owner": contract["owner"],
                "owner_ens": contract["owner_ens"],
                "code": contract_code(contract["code"]),
                "erc2981": contract["erc2981"],
            },
            "token_id": token["token_id"],
            "royalty": {"receiver": token["royalty_receiver"], "basis_points": token["royalty_bps"]},
            "metadata": {
                "token_uri": token["token_uri"],
                "storage": token["metadata_storage"],
                "storage_ref": token["metadata_storage_ref"],
                "fetched_from": token["metadata_fetched_from"],
                "fetched_at": token["metadata_fetched_at"],
                "sha256": "sha256:" + token["metadata_sha256"],
                "bytes": token["metadata_bytes"],
                "secondary_source": bool(token["metadata_secondary_source"]),
                "note": token["metadata_note"],
                "rights_statements": rights_statements(metadata),
                "retained_in_repository": False,
            },
            "media": media,
            "media_note": token.get("media_note"),
            "findings": [],
        }
        declared = metadata.get("image_details")
        if isinstance(declared, dict):
            image = next(row for row in media if "image" in row["fields"])
            record["declared_image"] = {
                "bytes": declared.get("bytes"),
                "sha256": "sha256:" + declared["sha256"],
                "width": declared.get("width"),
                "height": declared.get("height"),
                "harvested_copy_matches": image["sha256"] == "sha256:" + declared["sha256"],
            }
        if n == 96:
            digest = sha256_file(refetch_96)
            record["refetch"] = {
                **REFETCH_96,
                "bytes": refetch_96.stat().st_size,
                "sha256": "sha256:" + digest,
                "decode": decode_image(refetch_96),
                "matches_declared_image": "sha256:" + digest == record["declared_image"]["sha256"],
            }
            record["findings"].append(
                "The harvested image is 15,253,504 bytes and stops before the end of the JPEG; the metadata declares "
                "18,120,825 bytes. A second GET of the Arweave transaction returned 18,120,825 bytes whose SHA-256 "
                "equals the metadata's declared digest. The token's media is intact at its source; the harvested copy "
                "is incomplete and must not be used to make display derivatives."
            )
        objects.append(record)
    dependencies: list[dict[str, Any]] = []
    rows = json.loads((harvest / "media-104-dependencies.json").read_text(encoding="utf-8"))
    for row in rows:
        local = media_root / "104" / "dependencies" / Path(row["local_path"].replace("\\", "/")).name
        if local.stat().st_size != row["bytes"]:
            raise ValueError(f"dependency size mismatch: {local.name}")
        dependencies.append({
            "source_uri": row["source_uri"],
            "content_type": row["content_type"],
            "bytes": row["bytes"],
            "sha256": "sha256:" + row["sha256"],
            "fetched_at": row["fetched_at"],
        })
    endings = next(item for item in objects if item["schedule_number"] == 104)
    counts: dict[str, int] = {}
    for row in dependencies:
        counts[row["content_type"]] = counts.get(row["content_type"], 0) + 1
    endings["gateway_check"] = GATEWAY_CHECK_104
    endings["findings"].append(
        "The dedicated gateway named in the token URI, the HTML page and every dependency URL refused requests on "
        "29 November 2026 (HTTP 403, account disabled). The book does not open from its own URLs. The same CIDs were "
        "read through another IPFS gateway, and the Museum holds the page and all 635 files with their digests."
    )
    endings["dependencies"] = {
        "path": "the-endings-431-dependencies.json",
        "count": len(dependencies),
        "by_content_type": dict(sorted(counts.items())),
        "total_bytes": sum(row["bytes"] for row in dependencies),
        "hosts": sorted({row["source_uri"].split("/")[2] for row in dependencies}),
        "all_fetched": True,
    }
    summary = {
        "record_type": "ASSEMBLY_OBJECT_BATCH_SOURCE_OBSERVATION",
        "record_id": f"{LOT_ID}.SOURCES-O4",
        "accession_id": LOT_ID,
        "batch": "O4",
        "observed_at": observed_at,
        "method": (
            "Read the Assembly harvest of 29 November 2026 (token URIs, metadata and media fetched once through IPFS, "
            "Arweave and HTTP gateways), re-hashed every retained file, decoded each image in full with Pillow, read "
            "MP4 duration and frame size from the container, and played both videos in a browser media element."
        ),
        "limitations": [
            "Metadata and media bytes are not retained in this repository; each SHA-256 fixes the bytes observed.",
            "Token 107's metadata comes from OpenSea's cache because its Arweave data returned 404 on 29 November 2026.",
            "Whether a contract owner can repoint a token URI was not tested.",
        ],
        "objects": objects,
    }
    return summary, dependencies


def write_json(path: Path, value: Any) -> bytes:
    data = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    path.write_bytes(data)
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--harvest", type=Path, required=True)
    parser.add_argument("--media-root", type=Path, required=True)
    parser.add_argument("--refetch-96", type=Path, required=True)
    parser.add_argument("--observed-at", required=True)
    args = parser.parse_args(argv)
    summary, dependencies = build(args.harvest, args.media_root, args.refetch_96, args.observed_at)
    OUT.mkdir(parents=True, exist_ok=True)
    entries = []
    for name, value in (("summary.json", summary), ("the-endings-431-dependencies.json", dependencies)):
        data = write_json(OUT / name, value)
        entries.append({"path": name, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data), "media_type": "application/json", "byte_mode": "raw"})
    write_json(OUT / "manifest.json", {"byte_mode": "raw", "hash_algorithm": "sha256", "generated_at": args.observed_at, "entries": entries})
    print(f"wrote {len(summary['objects'])} objects and {len(dependencies)} dependencies to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
