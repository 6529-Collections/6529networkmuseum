#!/usr/bin/env python3
"""Build, generate or verify the display media for The Assembly Collection, lot 6529NM.2026.007.

The Museum displays every work it holds (RIGHTS.md, "Display of the collection",
6529NM-COLLECTION-DISPLAY-01). Each of the 160 works gets responsive WebP
derivatives made with the transform of lots .002 and .003, and one item in the
lot's presentation manifest. The token originals stay in the Museum's media
store; the repository records their SHA-256, size and source URI.

Modes:

``--build-evidence``
    Write ``evidence/assembly-collection-media/`` from the harvest of 29 November
    2026 and the media store, after checking every file's SHA-256 and size.
``--write``
    Make the derivatives (immutable, never overwritten) and the presentation
    manifest, reading alt text from each work's object entry.
``--check``
    Verify the manifest, the evidence and every committed derivative. Needs no
    media store; this is the CI mode.
``--promote-reviewed``
    Apply an independent accuracy review to the constructed manifest.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import io
import json
import re
import struct
import sys
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image, ImageCms, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canonical import canonicalize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ACCESSION_ID = "6529NM.2026.007"
ACCESSION_ROOT = ROOT / "records" / "accessions" / ACCESSION_ID
PUBLIC_ROOT = ACCESSION_ROOT / "public"
MANIFEST_PATH = PUBLIC_ROOT / "presentation-manifest.json"
MEDIA_ROOT = ROOT / "media" / "accessions" / ACCESSION_ID
EVIDENCE_ROOT = ROOT / "evidence" / "assembly-collection-media"
SOURCES_PATH = EVIDENCE_ROOT / "sources.json"
DEPENDENCIES_PATH = EVIDENCE_ROOT / "the-endings-431-dependencies.json"
EVIDENCE_MANIFEST_PATH = EVIDENCE_ROOT / "manifest.json"
SCHEMA_PATH = ROOT / "schemas" / "accession-media-presentation-v4.schema.json"
SCHEMA_REF = "../../../../schemas/accession-media-presentation-v4.schema.json"
SCHEMA_PROFILE = "6529NM_ACCESSION_MEDIA_PRESENTATION_V4"
CDN_BASE = "https://d3lqz0a4bldqgf.cloudfront.net"
CDN_PREFIX = f"museum/accessions/{ACCESSION_ID}"
WIDTHS = (640, 1280, 2400)
QUALITY = 82
METHOD = 6
TRANSFORM_PATH = "webp-v2-q82-m6-fixed-icc"
TRANSFORM_PROFILE = "6529NM_WEB_PRESENTATION_WEBP_V2_Q82_M6_FIXED_ICC"
CACHE_CONTROL = "public, max-age=31536000, immutable"
DISPLAY_RULE_ID = "6529NM-COLLECTION-DISPLAY-01"
DISPLAY_RULE_PATH = "RIGHTS.md"
DISPLAY_STATUS = "approved_for_contextual_museum_display"
RFC3339_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
SHA256 = re.compile(r"^sha256:[0-9a-f]{64}$")
WORK_COUNT = 160

# Object batches of the lot (one object PR each). A work's media identifiers
# come from its batch's blocks in docs/implementation-roadmap.md: the display
# still is block start + 100 + the work's index in the batch, and the playable
# video or HTML book is block start + 160 + its index among those works.
OBJECT_BATCHES: dict[str, tuple[int, ...]] = {
    "O1": tuple(range(108, 160)),
    "O2": (11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 28, 29, 30, 31, 32, 33, 34, 35, 36,
           37, 38, 39, 40, 41, 42, 43, 44),
    "O3": (1, 2, 3, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 67, 68, 69, 70, 83, 84,
           85, 86, 87, 88, 89, 90, 91, 92, 98, 99, 100, 101, 102),
    "O4": (4, 5, 6, 7, 8, 9, 10, 25, 26, 27, 60, 61, 62, 63, 64, 65, 66, 71, 72, 73, 74, 75, 76, 77, 78,
           79, 80, 81, 82, 93, 94, 95, 96, 97, 103, 104, 105, 106, 107, 160),
}
MED_BLOCK_START = {"O1": 400, "O2": 600, "O3": 800, "O4": 1000}
REL_BLOCK_START = {"O1": 1500, "O2": 1750, "O3": 2000, "O4": 2250}
TOKEN_MEDIA_WORKS = {
    19: "playable_video",
    23: "playable_video",
    24: "playable_video",
    80: "playable_video",
    104: "html_book",
    106: "playable_video",
}
# Works whose token names only a video: the display still is the first frame.
FIRST_FRAME_WORKS = (19, 23, 24, 106)
FIRST_FRAME_DECODER = (
    "Chromium 156.0.8078.100: HTMLVideoElement at time 0, drawn to a 2D canvas at the video's own size "
    "and saved with canvas.toBlob('image/png')"
)
FIRST_FRAME_CAPTURED_AT = {
    19: "2026-11-29T14:01:11Z",
    23: "2026-11-29T14:01:13Z",
    24: "2026-11-29T14:01:44Z",
    106: "2026-11-29T14:01:44Z",
}

# The harvest copy of #96 stopped at 15,253,504 bytes (no JPEG end marker). The
# token's Arweave transaction holds 18,120,825 bytes; the complete file was read
# again and the cut copy is its exact prefix.
REFETCHED_MEDIA = {
    (96, "0e04398a0d1a278beddbf56187da17c226fbe80a757844209b7be77548371be1"): {
        "sha256": "9eb08cd8cd039cca1169edb274c72824f2588563353d837818a5cecbcdbf3e98",
        "bytes": 18_120_825,
        "fetched_from": "https://arweave.net/VBhzhpxrUIhMg1ipeVGS9usK_ZUQrsUbjMAWUYWHupk",
        "fetched_at": "2026-11-29T14:14:11Z",
        "note": (
            "The harvest read of 13:30 UTC stopped at 15,253,504 bytes and lacks the JPEG end marker. The token's "
            "Arweave transaction holds 18,120,825 bytes; this complete file was read again, and the cut copy is "
            "its exact prefix."
        ),
    },
}

Image.MAX_IMAGE_PIXELS = 100_000_000
warnings.simplefilter("error", Image.DecompressionBombWarning)


class AssemblyMediaError(ValueError):
    """Raised when the lot's media package is incomplete, stale or inconsistent."""


# ---------------------------------------------------------------- identifiers


def object_id(number: int) -> str:
    return f"{ACCESSION_ID}.{number:03d}"


def work_id(number: int) -> str:
    return f"6529NM-W-{99 + number:04d}"


def allocation() -> dict[int, dict[str, Any]]:
    """Return the media and relation identifiers of every work, by schedule number."""

    rows: dict[int, dict[str, Any]] = {}
    for batch, numbers in OBJECT_BATCHES.items():
        if list(numbers) != sorted(set(numbers)):
            raise AssemblyMediaError(f"object batch {batch} is not sorted and unique")
        extra = [number for number in numbers if number in TOKEN_MEDIA_WORKS]
        for index, number in enumerate(numbers):
            if number in rows:
                raise AssemblyMediaError(f"work {number} is in two object batches")
            row: dict[str, Any] = {
                "batch": batch,
                "object_id": object_id(number),
                "work_entity_id": work_id(number),
                "display_media_entity_id": f"6529NM-MED-{MED_BLOCK_START[batch] + 100 + index:04d}",
                "display_relation_id": f"6529NM-REL-{REL_BLOCK_START[batch] + 190 + index:04d}",
                "token_media_kind": None,
                "token_media_entity_id": None,
                "token_media_relation_id": None,
            }
            if number in TOKEN_MEDIA_WORKS:
                position = extra.index(number)
                row["token_media_kind"] = TOKEN_MEDIA_WORKS[number]
                row["token_media_entity_id"] = f"6529NM-MED-{MED_BLOCK_START[batch] + 160 + position:04d}"
                row["token_media_relation_id"] = f"6529NM-REL-{REL_BLOCK_START[batch] + 240 + position:04d}"
            rows[number] = row
    if sorted(rows) != list(range(1, WORK_COUNT + 1)):
        raise AssemblyMediaError("object batches must cover schedule numbers 1-160 exactly once")
    return rows


# ---------------------------------------------------------------- utilities


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssemblyMediaError(f"unable to read {display(path)}: {exc}") from exc


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def display(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def sha256_bytes(payload: bytes) -> str:
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def payload_sha256(value: dict[str, Any]) -> str:
    """Commitment over everything but record_control (bootstrap_validate.py's rule)."""

    material = {key: item for key, item in value.items() if key != "record_control"}
    compact = json.dumps(material, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))
    digest = sha256_bytes(compact.encode("utf-8"))
    if digest != sha256_bytes(canonicalize(material)):
        raise AssemblyMediaError("manifest material does not canonicalize identically under JCS and sorted JSON")
    return digest


def load_transform_module():
    path = ROOT / "scripts" / "generate_program_media.py"
    spec = importlib.util.spec_from_file_location("museum_program_media", path)
    if spec is None or spec.loader is None:
        raise AssemblyMediaError("unable to load the canonical transform implementation")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def public_widths(source_width: int) -> list[int]:
    """Standard widths the source covers, plus its own width when narrower than 2400 px."""

    widths = [width for width in WIDTHS if width <= source_width]
    if source_width < WIDTHS[-1] and source_width not in widths:
        widths.append(source_width)
    return widths


def derivative_relative(work: str, source_sha256: str, width: int) -> str:
    digest = source_sha256.removeprefix("sha256:")
    return f"media/accessions/{ACCESSION_ID}/{work}/{digest}/{TRANSFORM_PATH}/{width}.webp"


def derivative_url(work: str, source_sha256: str, width: int) -> str:
    digest = source_sha256.removeprefix("sha256:")
    return f"{CDN_BASE}/{CDN_PREFIX}/{work}/{digest}/{TRANSFORM_PATH}/{width}.webp"


def media_type_base(value: str) -> str:
    return value.split(";", 1)[0].strip().lower()


# ---------------------------------------------------------------- video facts


_VIDEO_CONTAINERS = {b"moov", b"trak", b"mdia", b"minf", b"stbl"}


def video_facts(path: Path) -> dict[str, Any]:
    """Read duration, codec and frame size from an MP4 or QuickTime file's boxes."""

    facts: dict[str, Any] = {"codecs": []}
    with path.open("rb") as handle:
        handle.seek(0, 2)
        end = handle.tell()

        def boxes(start: int, stop: int):
            position = start
            while position + 8 <= stop:
                handle.seek(position)
                size, kind = struct.unpack(">I4s", handle.read(8))
                header = 8
                if size == 1:
                    size = struct.unpack(">Q", handle.read(8))[0]
                    header = 16
                elif size == 0:
                    size = stop - position
                if size < header:
                    raise AssemblyMediaError(f"malformed video box in {path.name}")
                yield kind, position + header, position + size
                position += size

        def walk(start: int, stop: int) -> None:
            for kind, body, box_end in boxes(start, stop):
                if kind in _VIDEO_CONTAINERS:
                    walk(body, box_end)
                elif kind == b"mvhd":
                    handle.seek(body)
                    version = handle.read(1)[0]
                    handle.read(3)
                    if version == 1:
                        handle.read(16)
                        timescale, duration = struct.unpack(">IQ", handle.read(12))
                    else:
                        handle.read(8)
                        timescale, duration = struct.unpack(">II", handle.read(8))
                    seconds = round(duration / timescale, 3)
                    # A whole number is written as an integer so that sorted JSON and JCS agree.
                    facts["duration_seconds"] = int(seconds) if seconds == int(seconds) else seconds
                elif kind == b"stsd":
                    handle.seek(body + 8)
                    _size, fourcc = struct.unpack(">I4s", handle.read(8))
                    codec = fourcc.decode("latin-1")
                    if fourcc == b"avc1":
                        handle.seek(body + 8 + 8 + 24)
                        width, height = struct.unpack(">HH", handle.read(4))
                        facts["pixel_width"] = width
                        facts["pixel_height"] = height
                    facts["codecs"].append(codec)

        walk(0, end)
    if "duration_seconds" not in facts or "pixel_width" not in facts:
        raise AssemblyMediaError(f"video facts are incomplete for {path.name}")
    facts["codecs"] = sorted(set(facts["codecs"]))
    return facts


# ---------------------------------------------------------------- evidence


def store_name(number: int, sha256: str, ext: str) -> str:
    return f"{number}/{sha256.removeprefix('sha256:')}.{ext}"


def checked_store_file(source_dir: Path, relative: str, sha256: str, size: int) -> Path:
    path = source_dir / Path(*relative.split("/"))
    if not path.is_file():
        raise AssemblyMediaError(f"missing media-store file: {relative}")
    if path.stat().st_size != size or sha256_file(path) != sha256:
        raise AssemblyMediaError(f"media-store fixity mismatch: {relative}")
    return path


def image_geometry(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        orientation = image.getexif().get(274, 1)
        width, height = image.size
    if orientation in (5, 6, 7, 8):
        width, height = height, width
    return width, height


def choose_display_source(row: dict[str, Any]) -> dict[str, Any] | None:
    """The largest still the token names; the stored original for #107."""

    stills = [item for item in row["token_media"] if item["media_type"].startswith("image/")]
    if not stills:
        return None
    return max(stills, key=lambda item: (item["pixel_width"] * item["pixel_height"], item["byte_size"]))


def build_evidence(harvest_path: Path, dependencies_path: Path, source_dir: Path) -> None:
    harvest = json.loads(harvest_path.read_text(encoding="utf-8"))
    tokens = {int(token["n"]): token for token in harvest["tokens"]}
    if sorted(tokens) != list(range(1, WORK_COUNT + 1)):
        raise AssemblyMediaError("harvest must hold schedule numbers 1-160")
    ids = allocation()
    works: list[dict[str, Any]] = []
    for number in range(1, WORK_COUNT + 1):
        token = tokens[number]
        token_media: list[dict[str, Any]] = []
        for media in token["media"]:
            media = dict(media)
            refetch = REFETCHED_MEDIA.get((number, media["sha256"]))
            note = None
            if refetch is not None:
                media.update(
                    sha256=refetch["sha256"],
                    bytes=refetch["bytes"],
                    fetched_from=refetch["fetched_from"],
                    fetched_at=refetch["fetched_at"],
                )
                note = refetch["note"]
            sha = "sha256:" + media["sha256"]
            relative = store_name(number, sha, media["ext"])
            path = checked_store_file(source_dir, relative, sha, media["bytes"])
            secondary = media["fields"] == ["(OpenSea stored original of the cached image; secondary source)"]
            entry: dict[str, Any] = {
                "token_metadata_fields": [] if secondary else list(media["fields"]),
                "uri": media["source_uri"] if "://" in media["source_uri"] else "ipfs://" + media["source_uri"],
                "fetched_from": media["fetched_from"],
                "fetched_at": media["fetched_at"].replace("+00:00", "Z"),
                "media_type": media_type_base(media["content_type"]),
                "byte_size": media["bytes"],
                "sha256": sha,
                "store_path": relative,
                "secondary_source": secondary,
                "note": note,
            }
            if entry["media_type"].startswith("image/"):
                # A full decode catches a cut-off file that still has the right hash for its bytes.
                with Image.open(path) as probe:
                    probe.load()
                entry["pixel_width"], entry["pixel_height"] = image_geometry(path)
            elif entry["media_type"] in {"video/mp4", "video/quicktime"}:
                facts = video_facts(path)
                entry.update(
                    pixel_width=facts["pixel_width"],
                    pixel_height=facts["pixel_height"],
                    duration_seconds=facts["duration_seconds"],
                    codecs=facts["codecs"],
                )
            token_media.append(entry)
        row: dict[str, Any] = {
            "schedule_number": number,
            "object_id": ids[number]["object_id"],
            "work_entity_id": ids[number]["work_entity_id"],
            "caip19": token["caip19"],
            "token_uri": token["token_uri"],
            "metadata_note": token.get("metadata_note"),
            "token_media": token_media,
        }
        still = choose_display_source(row)
        if number in FIRST_FRAME_WORKS:
            if still is not None:
                raise AssemblyMediaError(f"work {number} names a still; no frame is needed")
            videos = [item for item in token_media if item["media_type"].startswith("video/")]
            if len(videos) != 1:
                raise AssemblyMediaError(f"work {number} must name exactly one video")
            video = videos[0]
            frame_relative = f"{number}/derived/first-frame.png"
            frame_path = source_dir / Path(*frame_relative.split("/"))
            if not frame_path.is_file():
                raise AssemblyMediaError(f"missing first frame for work {number}")
            frame_width, frame_height = image_geometry(frame_path)
            if (frame_width, frame_height) != (video["pixel_width"], video["pixel_height"]):
                raise AssemblyMediaError(f"first frame of work {number} is not at the video's own size")
            display_source = {
                "role": "video_first_frame",
                "uri": video["uri"],
                "token_metadata_fields": video["token_metadata_fields"],
                "media_type": "image/png",
                "byte_size": frame_path.stat().st_size,
                "sha256": sha256_file(frame_path),
                "pixel_width": frame_width,
                "pixel_height": frame_height,
                "store_path": frame_relative,
                "frame": {
                    "video_sha256": video["sha256"],
                    "time_seconds": 0,
                    "decoder": FIRST_FRAME_DECODER,
                    "captured_at": FIRST_FRAME_CAPTURED_AT[number],
                },
                "note": None,
            }
        else:
            if still is None:
                raise AssemblyMediaError(f"work {number} names no still image")
            if still["secondary_source"]:
                role = "secondary_source_copy"
                note = (
                    "OpenSea's stored original of the image its cache serves. The token's Arweave metadata "
                    "could not be read on 29 November 2026 (arweave.net and six peers returned 404), so this "
                    "copy is a secondary source."
                )
            elif "properties.raw_media_file" in still["token_metadata_fields"]:
                role = "token_raw_media_file"
                note = still["note"]
            else:
                role = "token_image"
                note = still["note"]
            display_source = {
                "role": role,
                "uri": still["uri"],
                "token_metadata_fields": still["token_metadata_fields"],
                "media_type": still["media_type"],
                "byte_size": still["byte_size"],
                "sha256": still["sha256"],
                "pixel_width": still["pixel_width"],
                "pixel_height": still["pixel_height"],
                "store_path": still["store_path"],
                "frame": None,
                "note": note,
            }
        row["display_source"] = display_source
        kind = TOKEN_MEDIA_WORKS.get(number)
        row["token_media_role"] = kind
        if kind == "playable_video":
            videos = [item for item in token_media if item["media_type"].startswith("video/")]
            preferred = [item for item in videos if "animation_url" in item["token_metadata_fields"]] or videos
            row["token_media_index"] = token_media.index(preferred[0])
        elif kind == "html_book":
            books = [item for item in token_media if item["media_type"] == "text/html"]
            if len(books) != 1:
                raise AssemblyMediaError("The Endings must name exactly one HTML book")
            row["token_media_index"] = token_media.index(books[0])
        else:
            row["token_media_index"] = None
        works.append(row)

    dependencies_raw = json.loads(dependencies_path.read_text(encoding="utf-8"))
    dependencies: list[dict[str, Any]] = []
    for item in sorted(dependencies_raw, key=lambda value: value["source_uri"]):
        sha = "sha256:" + item["sha256"]
        relative = f"104/dependencies/{item['sha256']}.{item['ext']}"
        checked_store_file(source_dir, relative, sha, item["bytes"])
        dependencies.append(
            {
                "uri": item["source_uri"],
                "fetched_from": item["fetched_from"],
                "fetched_at": item["fetched_at"].replace("+00:00", "Z"),
                "media_type": media_type_base(item["content_type"]),
                "byte_size": item["bytes"],
                "sha256": sha,
                "store_path": relative,
            }
        )
    generated_at = harvest["generated_at"].replace("+00:00", "Z")
    write_json(
        DEPENDENCIES_PATH,
        {
            "accession_lot_id": ACCESSION_ID,
            "object_id": object_id(104),
            "work_entity_id": work_id(104),
            "description": (
                "Every file the HTML book of The Endings 431 loads from the artist's Pinata gateway, read on "
                "29 November 2026. The Museum keeps the bytes in its media store; this inventory records each "
                "file's source URI, size and SHA-256."
            ),
            "dependency_count": len(dependencies),
            "total_bytes": sum(item["byte_size"] for item in dependencies),
            "dependencies": dependencies,
        },
    )
    write_json(
        SOURCES_PATH,
        {
            "accession_lot_id": ACCESSION_ID,
            "harvested_at": generated_at,
            "museum_address": harvest["museum_address"],
            "description": (
                "Token media of the 160 works in The Assembly Collection, read on 29 November 2026 and kept in "
                "the Museum's media store, which is outside this repository. store_path is the file's path in "
                "that store. display_source is the still the Museum's display derivatives are made from."
            ),
            "works": works,
        },
    )
    entries = []
    for path in (SOURCES_PATH, DEPENDENCIES_PATH):
        payload = path.read_bytes()
        entries.append(
            {
                "path": path.name,
                "media_type": "application/json",
                "byte_mode": "raw",
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size": len(payload),
            }
        )
    write_json(
        EVIDENCE_MANIFEST_PATH,
        {
            "manifest_type": "6529NM_ASSEMBLY_COLLECTION_MEDIA_SOURCES",
            "manifest_version": "1.0.0",
            "subject_id": ACCESSION_ID,
            "generated_at": generated_at,
            "hash_algorithm": "sha256",
            "byte_mode": "raw",
            "entries": entries,
        },
    )


def load_sources() -> list[dict[str, Any]]:
    value = load_json(SOURCES_PATH)
    works = value.get("works") if isinstance(value, dict) else None
    if (
        not isinstance(works, list)
        or value.get("accession_lot_id") != ACCESSION_ID
        or [row.get("schedule_number") for row in works] != list(range(1, WORK_COUNT + 1))
    ):
        raise AssemblyMediaError("media source inventory must list works 1-160 in order")
    return works


# ---------------------------------------------------------------- alt text


# Object entries label the alt text "Image description" (the label the language
# review asked for) or, in earlier entries, "Alt text".
ALT_LINE = re.compile(r"^\*\*(?:Alt text|Image description):?\*\*:?\s*(?P<text>\S.*?)\s*$", re.MULTILINE)
ALT_HEADING = re.compile(r"^#{2,3}\s+(?:Alt text|Image description)\s*$", re.MULTILINE | re.IGNORECASE)


MARKDOWN_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
MARKDOWN_EMPHASIS = re.compile(r"(?<![\w*`])(\*\*|\*|__|_|`)(?=\S)(.+?)(?<=\S)\1(?![\w*`])")


def plain_text(value: str) -> str:
    """Alt text is read aloud: drop Markdown links, emphasis and code marks."""

    text = MARKDOWN_LINK.sub(r"\1", value.strip())
    previous = None
    while previous != text:
        previous = text
        text = MARKDOWN_EMPHASIS.sub(r"\2", text)
    return " ".join(text.split())


def object_entry_path(number: int) -> Path:
    return PUBLIC_ROOT / f"{object_id(number)}.md"


def alt_text(number: int) -> str:
    """Return the alt text the work's object entry gives (its single owner)."""

    path = object_entry_path(number)
    if not path.is_file():
        raise AssemblyMediaError(f"object entry with alt text is missing: {display(path)}")
    text = path.read_text(encoding="utf-8")
    found = [match.group("text") for match in ALT_LINE.finditer(text)]
    heading = ALT_HEADING.search(text)
    if heading is not None:
        rest = text[heading.end():].strip()
        paragraph = rest.split("\n\n", 1)[0].strip() if rest else ""
        if paragraph and not paragraph.startswith("#"):
            found.append(" ".join(line.strip() for line in paragraph.splitlines()))
    found = list(dict.fromkeys(found))
    if len(found) != 1:
        raise AssemblyMediaError(f"{display(path)} must give exactly one alt text, found {len(found)}")
    value = plain_text(found[0])
    if len(value) < 20:
        raise AssemblyMediaError(f"alt text is too short in {display(path)}")
    return value


# ---------------------------------------------------------------- transform


def normalized_image(path: Path, transform) -> tuple[Image.Image, bytes, dict[str, Any]]:
    """Open, orient and convert a source to sRGB, keeping alpha only where it shows."""

    output_profile, output_icc = transform.fixed_srgb_profile()
    with Image.open(path) as raw:
        raw.load()
        source_mode = raw.mode
        orientation = raw.getexif().get(274, 1)
        source_icc = raw.info.get("icc_profile")
        image = ImageOps.exif_transpose(raw)
    alpha = None
    if image.mode in {"RGBA", "LA", "PA"} or (image.mode == "P" and "transparency" in image.info):
        rgba_alpha = image.convert("RGBA").getchannel("A")
        if rgba_alpha.getextrema() != (255, 255):
            alpha = rgba_alpha
    if image.mode == "CMYK":
        base = image
    elif image.mode in {"L", "LA", "I;16", "I"}:
        base = image.convert("L")
    else:
        base = image.convert("RGB")
    if source_icc:
        try:
            input_profile = ImageCms.ImageCmsProfile(io.BytesIO(source_icc))
            rgb = ImageCms.profileToProfile(
                base,
                input_profile,
                output_profile,
                outputMode="RGB",
                renderingIntent=ImageCms.Intent.PERCEPTUAL,
            )
        except (OSError, ValueError, ImageCms.PyCMSError) as exc:
            raise AssemblyMediaError(f"embedded ICC profile could not be converted: {path.name}: {exc}") from exc
        colour_status = "embedded_profile_converted_to_srgb"
    else:
        if base.mode == "CMYK":
            raise AssemblyMediaError(f"untagged CMYK source: {path.name}")
        rgb = base.convert("RGB")
        colour_status = "untagged_assumed_srgb"
    if alpha is not None:
        rgb.putalpha(alpha)
    facts = {
        "exif_orientation_applied": orientation not in {None, 1},
        "colour_profile_status": colour_status,
        "alpha_retained": alpha is not None,
        "source_mode": source_mode,
    }
    return rgb, output_icc, facts


def write_immutable(path: Path, payload: bytes) -> None:
    if path.exists():
        if path.read_bytes() != payload:
            raise AssemblyMediaError(f"refusing to overwrite different immutable bytes: {display(path)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)


def render_work(task: tuple[dict[str, Any], str]) -> dict[str, Any]:
    """Make one work's derivatives; runs in a worker process."""

    row, source_dir = task
    transform = load_transform_module()
    source = row["display_source"]
    path = checked_store_file(Path(source_dir), source["store_path"], source["sha256"], source["byte_size"])
    image, output_icc, facts = normalized_image(path, transform)
    if image.size != (source["pixel_width"], source["pixel_height"]):
        raise AssemblyMediaError(f"source geometry mismatch: work {row['schedule_number']}")
    derivatives = []
    for width in public_widths(image.width):
        payload, height = transform.webp_bytes(image, width, output_icc)
        relative = derivative_relative(row["work_entity_id"], source["sha256"], width)
        write_immutable(ROOT / relative, payload)
        derivatives.append(
            {
                "width": width,
                "height": height,
                "mime_type": "image/webp",
                "sha256": sha256_bytes(payload),
                "byte_size": len(payload),
                "repository_path": relative,
                "url": derivative_url(row["work_entity_id"], source["sha256"], width),
                "cache_control": CACHE_CONTROL,
            }
        )
    return {"schedule_number": row["schedule_number"], "facts": facts, "derivatives": derivatives}


def render_all(source_dir: Path, workers: int) -> dict[int, dict[str, Any]]:
    rows = load_sources()
    tasks = [(row, str(source_dir)) for row in rows]
    results: dict[int, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for result in pool.map(render_work, tasks):
            results[result["schedule_number"]] = result
    return results


# ---------------------------------------------------------------- manifest


def cited_token_media(row: dict[str, Any]) -> dict[str, Any]:
    """The token media entry the manifest cites for a work's video or book.

    The evidence keeps the entry the token's animation_url names. Where that
    address is a host that can change what it serves and the token metadata also
    names the same bytes at an IPFS address, the manifest cites the IPFS address.
    Only W-0179 (.080) has such a pair: its image_hash, QmS51RB8…, holds the
    bytes of its Nifty Gateway animation_url.
    """

    media = row["token_media"][row["token_media_index"]]
    if media["uri"].startswith("ipfs://"):
        return media
    addressed = [
        other
        for other in row["token_media"]
        if other is not media
        and other["uri"].startswith("ipfs://")
        and other["sha256"] == media["sha256"]
        and other["byte_size"] == media["byte_size"]
    ]
    return addressed[0] if addressed else media


def token_media_item(row: dict[str, Any], ids: dict[str, Any]) -> list[dict[str, Any]]:
    index = row.get("token_media_index")
    if ids["token_media_kind"] is None:
        if index is not None:
            raise AssemblyMediaError(f"work {row['schedule_number']} has unexpected token media")
        return []
    media = cited_token_media(row)
    item: dict[str, Any] = {
        "role": ids["token_media_kind"],
        "media_reference_entity_id": ids["token_media_entity_id"],
        "url": media["uri"],
        "token_metadata_fields": media["token_metadata_fields"],
        "mime_type": media["media_type"],
        "sha256": media["sha256"],
        "byte_size": media["byte_size"],
        "retained_in_repository": False,
    }
    if ids["token_media_kind"] == "playable_video":
        same_bytes = sorted(
            other["uri"]
            for other in row["token_media"]
            if other is not media and other["sha256"] == media["sha256"]
        )
        item.update(
            pixel_width=media["pixel_width"],
            pixel_height=media["pixel_height"],
            duration_seconds=media["duration_seconds"],
            codecs=media["codecs"],
            same_bytes_at=same_bytes,
        )
    else:
        inventory = load_json(DEPENDENCIES_PATH)
        item["dependencies"] = {
            "inventory_path": DEPENDENCIES_PATH.relative_to(ROOT).as_posix(),
            "inventory_sha256": sha256_file(DEPENDENCIES_PATH),
            "count": inventory["dependency_count"],
            "total_bytes": inventory["total_bytes"],
            "retained_in_repository": False,
        }
    return [item]


def manifest_item(row: dict[str, Any], ids: dict[str, Any], rendered: dict[str, Any]) -> dict[str, Any]:
    source = row["display_source"]
    role = {
        "token_image": "fixity_verified_token_source",
        "token_raw_media_file": "fixity_verified_token_source",
        "secondary_source_copy": "fixity_verified_secondary_source",
        "video_first_frame": "fixity_verified_video_first_frame",
    }[source["role"]]
    source_item: dict[str, Any] = {
        "role": role,
        "url": source["uri"],
        "token_metadata_fields": source["token_metadata_fields"],
        "mime_type": source["media_type"],
        "sha256": source["sha256"],
        "byte_size": source["byte_size"],
        "pixel_width": source["pixel_width"],
        "pixel_height": source["pixel_height"],
        "exif_orientation_applied": rendered["facts"]["exif_orientation_applied"],
        "colour_profile_status": rendered["facts"]["colour_profile_status"],
        "alpha_retained": rendered["facts"]["alpha_retained"],
        "retained_in_repository": False,
        "frame": source["frame"],
        "note": source["note"],
    }
    item: dict[str, Any] = {
        "object_id": ids["object_id"],
        "work_entity_id": ids["work_entity_id"],
        "media_reference_entity_id": ids["display_media_entity_id"],
        "source": source_item,
        "presentation": {
            "role": "web_presentation_surrogate",
            "alt_text": alt_text(row["schedule_number"]),
            "alt_text_source": display(object_entry_path(row["schedule_number"])),
            "public_widths": [derivative["width"] for derivative in rendered["derivatives"]],
            "derivatives": rendered["derivatives"],
        },
        "token_media": token_media_item(row, ids),
    }
    return item


def build_manifest(results: dict[int, dict[str, Any]], generated_at: str, actor_id: str) -> dict[str, Any]:
    if not RFC3339_UTC.fullmatch(generated_at):
        raise AssemblyMediaError("generated-at must be a canonical RFC 3339 UTC timestamp")
    transform = load_transform_module()
    ids = allocation()
    rows = load_sources()
    return {
        "$schema": SCHEMA_REF,
        "record_control": {
            "revision": 1,
            "record_status": "constructed",
            "constructor": {"actor_id": actor_id, "role": "constructor", "constructed_at": generated_at},
            "review": None,
        },
        "record_type": "ACCESSION_MEDIA_PRESENTATION",
        "schema_profile": SCHEMA_PROFILE,
        "accession_lot_id": ACCESSION_ID,
        "generated_at": generated_at,
        "source_inventory": {
            "path": SOURCES_PATH.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(SOURCES_PATH),
        },
        "transform": {
            "profile": TRANSFORM_PROFILE,
            "implementation": f"Pillow {Image.__version__}",
            "format": "image/webp",
            "quality": QUALITY,
            "method": METHOD,
            "widths": list(WIDTHS),
            "narrow_source_rule": (
                "A source narrower than 2,400 px gets the standard widths it covers and one derivative at its "
                "own width; nothing is enlarged."
            ),
            "resize_filter": "Lanczos",
            "upscale": False,
            "orientation": "EXIF transpose before resize",
            "colour_management": (
                "RGB, grayscale and CMYK sources with an embedded profile are converted through it to sRGB; "
                "untagged sources are treated as sRGB; the sRGB profile is embedded in every derivative"
            ),
            "alpha": "kept where the source has transparent pixels; a fully opaque alpha channel is dropped",
            "icc_profile_sha256": transform.SRGB_ICC_SHA256,
            "metadata": "source EXIF and XMP stripped; output sRGB ICC profile retained",
        },
        "delivery": {
            "status": DISPLAY_STATUS,
            "authority_record_id": DISPLAY_RULE_ID,
            "authority_path": DISPLAY_RULE_PATH,
            "cdn_base_url": CDN_BASE,
            "cache_control": CACHE_CONTROL,
            "key_profile": (
                "museum/accessions/{accession_lot_id}/{work_entity_id}/{source_sha256}/{transform_profile}/"
                "{width}.webp"
            ),
            "overwrite_policy": "fail if an existing key does not contain the declared bytes",
        },
        "rights_boundary": {
            "status": "Copyright as stated in each work's record",
            "source_originals": "Each image is made from the media the work's token names; a video work is shown by its first frame.",
            "technical_transformation": (
                "Resized in proportion, converted to sRGB and saved as WebP; the picture is otherwise unchanged."
            ),
            "no_general_reuse": "Reuse of an image follows the copyright and terms in the work's record.",
        },
        "items": [manifest_item(row, ids[row["schedule_number"]], results[row["schedule_number"]]) for row in rows],
    }


def promote_reviewed(value: dict[str, Any], *, reviewer_id: str, reviewed_at: str, reviewed_commit: str) -> dict[str, Any]:
    if not RFC3339_UTC.fullmatch(reviewed_at):
        raise AssemblyMediaError("reviewed-at must be a canonical RFC 3339 UTC timestamp")
    if not re.fullmatch(r"[0-9a-f]{40}", reviewed_commit):
        raise AssemblyMediaError("reviewed-commit must be 40 lowercase hexadecimal characters")
    control = value.get("record_control")
    if not isinstance(control, dict) or control.get("record_status") != "constructed" or control.get("review") is not None:
        raise AssemblyMediaError("presentation manifest is not a constructed candidate")
    if control.get("constructor", {}).get("actor_id") == reviewer_id:
        raise AssemblyMediaError("the constructor cannot review its own manifest")
    constructed_at = str(control.get("constructor", {}).get("constructed_at", ""))
    if datetime.fromisoformat(reviewed_at.replace("Z", "+00:00")) <= datetime.fromisoformat(
        constructed_at.replace("Z", "+00:00")
    ):
        raise AssemblyMediaError("reviewed-at must follow construction")
    promoted = json.loads(json.dumps(value))
    promoted["record_control"]["record_status"] = "reviewed"
    promoted["record_control"]["review"] = {
        "actor_id": reviewer_id,
        "role": "reviewer",
        "reviewed_at": reviewed_at,
        "reviewed_commit": reviewed_commit,
        "outcome": "approved",
        "payload_sha256": payload_sha256(promoted),
    }
    return promoted


# ---------------------------------------------------------------- verification


def verify_evidence() -> None:
    manifest = load_json(EVIDENCE_MANIFEST_PATH)
    entries = {entry.get("path"): entry for entry in manifest.get("entries", []) if isinstance(entry, dict)}
    for path in (SOURCES_PATH, DEPENDENCIES_PATH):
        entry = entries.get(path.name)
        payload = path.read_bytes() if path.is_file() else b""
        if (
            entry is None
            or entry.get("sha256") != hashlib.sha256(payload).hexdigest()
            or entry.get("size") != len(payload)
        ):
            raise AssemblyMediaError(f"evidence manifest does not bind {display(path)}")
    inventory = load_json(DEPENDENCIES_PATH)
    dependencies = inventory.get("dependencies")
    if (
        not isinstance(dependencies, list)
        or inventory.get("dependency_count") != len(dependencies)
        or inventory.get("total_bytes") != sum(item.get("byte_size", 0) for item in dependencies)
        or len({item.get("sha256") for item in dependencies}) != len(dependencies)
    ):
        raise AssemblyMediaError("The Endings dependency inventory totals are inconsistent")


def verify_derivative(path: Path, derivative: dict[str, Any]) -> None:
    if sha256_file(path) != derivative.get("sha256") or path.stat().st_size != derivative.get("byte_size"):
        raise AssemblyMediaError(f"derivative fixity mismatch: {display(path)}")
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        if (
            image.format != "WEBP"
            or image.size != (derivative.get("width"), derivative.get("height"))
            or not image.info.get("icc_profile")
        ):
            raise AssemblyMediaError(f"derivative format mismatch: {display(path)}")


def verify(*, check_alt_text: bool = True) -> tuple[int, int, int]:
    value = load_json(MANIFEST_PATH)
    if not isinstance(value, dict):
        raise AssemblyMediaError("presentation manifest must be an object")
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError as exc:  # pragma: no cover - requirements-dev pins jsonschema
        raise AssemblyMediaError("jsonschema is required") from exc
    schema = load_json(SCHEMA_PATH)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(value),
        key=lambda error: list(error.absolute_path),
    )
    if errors:
        first = errors[0]
        raise AssemblyMediaError(f"schema: {list(first.absolute_path)}: {first.message}")
    if value.get("generated_at") != value["record_control"]["constructor"]["constructed_at"]:
        raise AssemblyMediaError("generated-at must equal the construction time")
    review = value["record_control"].get("review")
    if review is not None and review.get("payload_sha256") != payload_sha256(value):
        raise AssemblyMediaError("review payload commitment does not match the manifest")
    rule_text = (ROOT / DISPLAY_RULE_PATH).read_text(encoding="utf-8")
    if DISPLAY_RULE_ID not in rule_text:
        raise AssemblyMediaError("RIGHTS.md does not carry the collection display rule")
    verify_evidence()
    if value["source_inventory"] != {
        "path": SOURCES_PATH.relative_to(ROOT).as_posix(),
        "sha256": sha256_file(SOURCES_PATH),
    }:
        raise AssemblyMediaError("manifest does not bind the current media source inventory")
    rows = {row["schedule_number"]: row for row in load_sources()}
    ids = allocation()
    items = value["items"]
    if [item.get("object_id") for item in items] != [object_id(number) for number in range(1, WORK_COUNT + 1)]:
        raise AssemblyMediaError("manifest must hold works .001-.160 in schedule order")
    expected_paths: set[str] = set()
    total = 0
    dependency_inventory_sha = sha256_file(DEPENDENCIES_PATH)
    for number, item in enumerate(items, start=1):
        row = rows[number]
        expected_ids = ids[number]
        source = row["display_source"]
        if (
            item["work_entity_id"] != expected_ids["work_entity_id"]
            or item["media_reference_entity_id"] != expected_ids["display_media_entity_id"]
            or item["source"]["url"] != source["uri"]
            or item["source"]["sha256"] != source["sha256"]
            or item["source"]["byte_size"] != source["byte_size"]
            or item["source"]["pixel_width"] != source["pixel_width"]
            or item["source"]["pixel_height"] != source["pixel_height"]
            or item["source"]["mime_type"] != source["media_type"]
            or item["source"]["frame"] != source["frame"]
        ):
            raise AssemblyMediaError(f"manifest source binding mismatch: {object_id(number)}")
        presentation = item["presentation"]
        if check_alt_text and presentation["alt_text"] != alt_text(number):
            raise AssemblyMediaError(f"alt text differs from the object entry: {object_id(number)}")
        widths = public_widths(source["pixel_width"])
        derivatives = presentation["derivatives"]
        if presentation["public_widths"] != widths or [d["width"] for d in derivatives] != widths:
            raise AssemblyMediaError(f"derivative widths do not follow the transform: {object_id(number)}")
        for derivative in derivatives:
            width = derivative["width"]
            relative = derivative_relative(item["work_entity_id"], source["sha256"], width)
            expected_height = max(1, round(source["pixel_height"] * width / source["pixel_width"]))
            if (
                derivative["repository_path"] != relative
                or derivative["url"] != derivative_url(item["work_entity_id"], source["sha256"], width)
                or derivative["height"] != expected_height
            ):
                raise AssemblyMediaError(f"derivative binding mismatch: {object_id(number)}/{width}")
            path = ROOT / relative
            if not path.is_file():
                raise AssemblyMediaError(f"missing derivative: {relative}")
            verify_derivative(path, derivative)
            expected_paths.add(relative)
            total += derivative["byte_size"]
        token_media = item["token_media"]
        if expected_ids["token_media_kind"] is None:
            if token_media:
                raise AssemblyMediaError(f"unexpected token media item: {object_id(number)}")
        else:
            media = cited_token_media(row)
            if (
                len(token_media) != 1
                or token_media[0]["role"] != expected_ids["token_media_kind"]
                or token_media[0]["media_reference_entity_id"] != expected_ids["token_media_entity_id"]
                or token_media[0]["url"] != media["uri"]
                or token_media[0]["token_metadata_fields"] != media["token_metadata_fields"]
                or token_media[0]["sha256"] != media["sha256"]
                or token_media[0]["byte_size"] != media["byte_size"]
            ):
                raise AssemblyMediaError(f"token media binding mismatch: {object_id(number)}")
            if expected_ids["token_media_kind"] == "playable_video" and token_media[0]["same_bytes_at"] != sorted(
                other["uri"] for other in row["token_media"] if other is not media and other["sha256"] == media["sha256"]
            ):
                raise AssemblyMediaError(f"token media same_bytes_at mismatch: {object_id(number)}")
            if expected_ids["token_media_kind"] == "html_book" and (
                token_media[0]["dependencies"]["inventory_sha256"] != dependency_inventory_sha
            ):
                raise AssemblyMediaError("The Endings manifest item does not bind the dependency inventory")
    actual_paths = {display(path) for path in MEDIA_ROOT.rglob("*") if path.is_file()} if MEDIA_ROOT.is_dir() else set()
    if actual_paths != expected_paths:
        missing = sorted(expected_paths - actual_paths)[:5]
        extra = sorted(actual_paths - expected_paths)[:5]
        raise AssemblyMediaError(f"lot derivative inventory is not closed; missing={missing}, extra={extra}")
    return len(items), len(expected_paths), total


# ---------------------------------------------------------------- identity bindings

ENTITY_INVENTORY_MARKER = '"}\n    ],\n    "WORK_LIFECYCLE_OBSERVATION": ['
RELATION_INVENTORY_MARKER = '\n                          ],\n    "retired_relation_ids":'


def bind_identities() -> tuple[int, int]:
    """Add the media and relation identity bindings to the two inventories.

    Rows are inserted as text in each inventory's existing layout, so the diff
    holds only the new rows. Running it again adds nothing.
    """

    sys.path.insert(0, str(ROOT / "scripts"))
    import assembly_media_public_entities as entities  # noqa: PLC0415

    media_rows: list[tuple[str, str]] = []
    relation_rows: list[tuple[str, str]] = []
    for number, row in sorted(allocation().items()):
        work = row["work_entity_id"]
        media_rows.append((entities.media_source_key(number, "display"), row["display_media_entity_id"]))
        relation_rows.append((row["display_relation_id"], f"ENTITY_HAS_MEDIA|{work}|{row['display_media_entity_id']}"))
        if row["token_media_entity_id"]:
            media_rows.append((entities.media_source_key(number, row["token_media_kind"]), row["token_media_entity_id"]))
            relation_rows.append(
                (row["token_media_relation_id"], f"ENTITY_HAS_MEDIA|{work}|{row['token_media_entity_id']}")
            )

    path = ROOT / "schemas" / "public-entity-identity-inventory.json"
    text = path.read_text(encoding="utf-8")
    inventory = json.loads(text)
    existing = {row["source_key"]: row["entity_id"] for row in inventory["identity_bindings"]["MEDIA_REFERENCE"]}
    taken = set(existing.values())
    new_media = []
    for key, media_id in sorted(media_rows, key=lambda pair: pair[1]):
        if existing.get(key) == media_id:
            continue
        if key in existing or media_id in taken:
            raise AssemblyMediaError(f"media identity binding conflict: {key} / {media_id}")
        new_media.append((key, media_id))
    if new_media:
        if text.count(ENTITY_INVENTORY_MARKER) != 1:
            raise AssemblyMediaError("unexpected layout in public-entity-identity-inventory.json")
        rows = "".join(
            ',\n      {"source_key":"' + key + '","entity_id":"' + media_id + '"}' for key, media_id in new_media
        )
        text = text.replace(ENTITY_INVENTORY_MARKER, '"}' + rows + ENTITY_INVENTORY_MARKER[2:], 1)
        json.loads(text)
        path.write_text(text, encoding="utf-8", newline="")

    path = ROOT / "schemas" / "public-relation-identity-inventory.json"
    text = path.read_text(encoding="utf-8")
    inventory = json.loads(text)
    by_key = {row["source_key"]: row["relation_id"] for row in inventory["relation_bindings"]}
    used_ids = {row["relation_id"] for row in inventory["relation_bindings"]} | {
        row["relation_id"] for row in inventory.get("retired_relation_ids", [])
    }
    new_relations = []
    for relation_id, key in sorted(relation_rows):
        if by_key.get(key) == relation_id:
            continue
        if key in by_key or relation_id in used_ids:
            raise AssemblyMediaError(f"relation identity binding conflict: {key} / {relation_id}")
        new_relations.append((relation_id, key))
    if new_relations:
        if text.count(RELATION_INVENTORY_MARKER) != 1:
            raise AssemblyMediaError("unexpected layout in public-relation-identity-inventory.json")
        indent = " " * 30
        rows = "".join(
            ",\n" + indent + "{\n"
            + indent + '    "relation_id":  "' + relation_id + '",\n'
            + indent + '    "source_key":  "' + key + '"\n'
            + indent + "}"
            for relation_id, key in new_relations
        )
        text = text.replace(RELATION_INVENTORY_MARKER, rows + RELATION_INVENTORY_MARKER, 1)
        json.loads(text)
        path.write_text(text, encoding="utf-8", newline="")
    return len(new_media), len(new_relations)


# ---------------------------------------------------------------- command line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--build-evidence", action="store_true")
    mode.add_argument("--derivatives-only", action="store_true", help="write derivatives, no manifest")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--promote-reviewed", action="store_true")
    mode.add_argument("--bind-identities", action="store_true", help="add the MED and relation identity bindings")
    parser.add_argument("--harvest", type=Path, help="tokens.json from the 29 November harvest")
    parser.add_argument("--dependencies", type=Path, help="The Endings dependency list from the harvest")
    parser.add_argument("--source-dir", type=Path, help="the media store folder for the lot")
    parser.add_argument("--generated-at")
    parser.add_argument("--actor-id")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--reviewer-id")
    parser.add_argument("--reviewed-at")
    parser.add_argument("--reviewed-commit")
    args = parser.parse_args(argv)
    try:
        if args.check:
            works, files, total = verify()
            print(f"Assembly presentation manifest is current: {works} works, {files} derivatives, {total} bytes")
            return 0
        if args.bind_identities:
            media_count, relation_count = bind_identities()
            print(f"added {media_count} media and {relation_count} relation identity bindings")
            return 0
        if args.build_evidence:
            if not (args.harvest and args.dependencies and args.source_dir):
                raise AssemblyMediaError("--build-evidence needs --harvest, --dependencies and --source-dir")
            build_evidence(args.harvest, args.dependencies, args.source_dir)
            print(f"wrote {display(EVIDENCE_ROOT)}")
            return 0
        if args.promote_reviewed:
            if not (args.reviewer_id and args.reviewed_at and args.reviewed_commit):
                raise AssemblyMediaError("review promotion needs --reviewer-id, --reviewed-at and --reviewed-commit")
            write_json(
                MANIFEST_PATH,
                promote_reviewed(
                    load_json(MANIFEST_PATH),
                    reviewer_id=args.reviewer_id,
                    reviewed_at=args.reviewed_at,
                    reviewed_commit=args.reviewed_commit,
                ),
            )
            works, files, total = verify()
            print(f"promoted {display(MANIFEST_PATH)}: {works} works, {files} derivatives, {total} bytes")
            return 0
        if args.source_dir is None:
            raise AssemblyMediaError("generation needs --source-dir")
        results = render_all(args.source_dir, args.workers)
        files = sum(len(result["derivatives"]) for result in results.values())
        total = sum(d["byte_size"] for result in results.values() for d in result["derivatives"])
        if args.derivatives_only:
            print(f"wrote derivatives: {len(results)} works, {files} files, {total} bytes")
            return 0
        if not (args.generated_at and args.actor_id):
            raise AssemblyMediaError("--write needs --generated-at and --actor-id")
        write_json(MANIFEST_PATH, build_manifest(results, args.generated_at, args.actor_id))
        works, files, total = verify()
        print(f"wrote {display(MANIFEST_PATH)}: {works} works, {files} derivatives, {total} bytes")
        return 0
    except (OSError, AssemblyMediaError) as exc:
        print(f"Assembly media error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
