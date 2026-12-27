#!/usr/bin/env python3
"""Generate or verify deterministic presentation media for accession 6529NM.2026.006.

The source is the official Art Blocks still of Chromie Squiggle #6529, retained in the technical
evidence package.  The derivatives are proportion-preserving WebP surrogates of the whole image at
640, 1,280 and 2,400 pixels wide, made with the Museum's fixed transform; nothing is cropped,
recoloured or retouched.

The derivatives are approved for display under the lot's active display record, as every held work
is (RIGHTS.md, "Display of the collection"); they wait on no other check. This manifest lists only
the still, and the live view the page runs above it: the Art Blocks generator, its media reference
``6529NM-MED-0071``, and the text that tells a visitor how to use it (``items[].live_view``). The object
record and the accession statement record the generator as ``generator_uri``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys
from typing import Any

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ACCESSION_ID = "6529NM.2026.006"
ACCESSION_ROOT = ROOT / "records" / "accessions" / ACCESSION_ID
MANIFEST_PATH = ACCESSION_ROOT / "public" / "presentation-manifest.json"
MEDIA_ROOT = ROOT / "media" / "accessions" / ACCESSION_ID
TECHNICAL_ROOT = ROOT / "evidence" / "chromie-squiggle-6529-technical"
SOURCE_RELATIVE = "raw/http/preview.png"
SOURCE_PATH = TECHNICAL_ROOT / SOURCE_RELATIVE
WORK_ENTITY_ID = "6529NM-W-0060"
MEDIA_ENTITY_ID = "6529NM-MED-0070"
SOURCE_WIDTH = 2400
SOURCE_HEIGHT = 1600
CDN_BASE = "https://d3lqz0a4bldqgf.cloudfront.net"
CDN_PREFIX = f"museum/accessions/{ACCESSION_ID}"
WIDTHS = (640, 1280, 2400)
TRANSFORM_PATH = "webp-v2-q82-m6-fixed-icc"
TRANSFORM_PROFILE = "6529NM_WEB_PRESENTATION_WEBP_V2_Q82_M6_FIXED_ICC"
CACHE_CONTROL = "public, max-age=31536000, immutable"
RFC3339_UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
GENERATED_AT = "2026-11-29T15:00:00Z"
# This fixed November receipt cannot describe new bytes. Fail if any derivative changes.
ORIGINAL_DERIVATIVES = {
    640: "sha256:245c02e4ba34e2ecc71d8524efb09798238943f27d6d9be671ce58244bc28de4",
    1280: "sha256:5747f0e5d49ff377a25e0bd458440c35d626b788feaa247e7da122714b32f9b1",
    2400: "sha256:48d5cca16f21250b5c8b61dfaf77c92867fe0b0215cf60db0b4d242eae2a8cb6",
}
ACTOR_ID = "claude-code-task:chromie-squiggle-6529-accession-2026-11-29"
DISPLAY_AUTHORITY_ID = "6529NM.2026.006.DISPLAY-01"
DISPLAY_AUTHORITY_PATH = "records/accessions/6529NM.2026.006/public/web-presentation-authority.md"
# The official still's derivatives are shown under the lot's active display record, as the Salgado
# lot's images are since 4 December 2026; display waits on no review (6 December 2026).
# The records stay review-bound in accession_publication_units.py.
DISPLAY_STATUS = "approved_for_contextual_museum_display"
SCHEMA = "../../../../schemas/accession-media-presentation-v2.schema.json"
# The live work the object page runs, and how a visitor uses it, as the display record asks.
LIVE_VIEW = {
    "generator_uri": "https://generator.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529",
    "media_reference_entity_id": "6529NM-MED-0071",
    "instructions": (
        "Click the work to set its colours moving, and click again to stop them. The space bar steps the "
        "background through greys, and the arrow keys change the speed."
    ),
}


class SquiggleMediaError(ValueError):
    """Raised when the presentation package is incomplete or stale."""


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SquiggleMediaError(f"unable to read {path.relative_to(ROOT)}: {exc}") from exc
    if not isinstance(value, dict):
        raise SquiggleMediaError(f"JSON root is not an object: {path.relative_to(ROOT)}")
    return value


def encoded(value: dict[str, Any]) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def load_transform_module():
    path = ROOT / "scripts" / "generate_program_media.py"
    spec = importlib.util.spec_from_file_location("museum_program_media", path)
    if spec is None or spec.loader is None:
        raise SquiggleMediaError("unable to load the canonical transform implementation")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_entry() -> dict[str, Any]:
    manifest = load_json(TECHNICAL_ROOT / "manifest.json")
    matches = [entry for entry in manifest.get("entries", []) if isinstance(entry, dict) and entry.get("path") == SOURCE_RELATIVE]
    if len(matches) != 1:
        raise SquiggleMediaError("the official still is not uniquely declared in the technical manifest")
    summary = load_json(TECHNICAL_ROOT / "summary.json")
    still = summary.get("preview_still", {})
    if still.get("path") != SOURCE_RELATIVE or still.get("sha256") != "sha256:" + matches[0]["sha256"]:
        raise SquiggleMediaError("the technical summary does not bind the official still")
    return {**matches[0], "url": still["final_url"]}


def alt_text() -> str:
    """The reviewed alt text for the still shown beside a caption, from the accession's alt-text page."""
    path = ACCESSION_ROOT / "public" / "alt-text.md"
    prefix = "**Still, on the object page beside a caption that identifies it as a still:** "
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith(prefix)]
    if len(lines) != 1 or len(lines[0]) - len(prefix) < 20:
        raise SquiggleMediaError("reviewed still alt text missing from alt-text.md")
    return lines[0][len(prefix):].strip()


def derivative_relative(digest: str, width: int) -> str:
    return "/".join(("media", "accessions", ACCESSION_ID, WORK_ENTITY_ID, digest, TRANSFORM_PATH, f"{width}.webp"))


def generate() -> tuple[dict[str, Any], dict[str, bytes]]:
    transform = load_transform_module()
    source = source_entry()
    digest = source["sha256"]
    if transform.sha256_file(SOURCE_PATH) != "sha256:" + digest or SOURCE_PATH.stat().st_size != source["size"]:
        raise SquiggleMediaError("official still fixity mismatch")
    files: dict[str, bytes] = {}
    derivatives: list[dict[str, Any]] = []
    with Image.open(SOURCE_PATH) as raw:
        raw.load()
        if Image.MIME.get(raw.format or "") != "image/png":
            raise SquiggleMediaError("official still is not PNG")
        orientation = raw.getexif().get(274, 1)
        source_icc = raw.info.get("icc_profile")
        normalized, colour_status, output_icc = transform.normalize_colour(ImageOps.exif_transpose(raw), source_icc)
        if normalized.size != (SOURCE_WIDTH, SOURCE_HEIGHT):
            raise SquiggleMediaError("official still geometry mismatch")
        for width in WIDTHS:
            payload, height = transform.webp_bytes(normalized, width, output_icc)
            checksum = transform.sha256_bytes(payload)
            if checksum != ORIGINAL_DERIVATIVES[width]:
                raise SquiggleMediaError(f"the {width}px derivative differs from the November receipt")
            relative = derivative_relative(digest, width)
            files[relative] = payload
            derivatives.append(
                {
                    "width": width,
                    "height": height,
                    "mime_type": "image/webp",
                    "sha256": checksum,
                    "byte_size": len(payload),
                    "repository_path": relative,
                    "url": f"{CDN_BASE}/{CDN_PREFIX}/{WORK_ENTITY_ID}/{digest}/{TRANSFORM_PATH}/{width}.webp",
                    "cache_control": CACHE_CONTROL,
                }
            )
    manifest = {
        "$schema": SCHEMA,
        "record_control": {
            "revision": 1,
            "record_status": "constructed",
            "constructor": {"actor_id": ACTOR_ID, "role": "constructor", "constructed_at": GENERATED_AT},
            "review": None,
        },
        "record_type": "ACCESSION_MEDIA_PRESENTATION",
        "schema_profile": "6529NM_ACCESSION_MEDIA_PRESENTATION_V2",
        "accession_lot_id": ACCESSION_ID,
        "generated_at": GENERATED_AT,
        "transform": {
            "profile": TRANSFORM_PROFILE,
            "implementation": "Pillow 12.3.0",
            "format": "image/webp",
            "quality": 82,
            "method": 6,
            "widths": list(WIDTHS),
            "resize_filter": "Lanczos",
            "upscale": False,
            "orientation": "EXIF transpose before resize",
            "colour_management": "embedded profiles converted to sRGB; untagged sources treated as sRGB; alpha retained",
            "icc_profile_sha256": transform.SRGB_ICC_SHA256,
            "metadata": "source metadata stripped; output sRGB ICC profile retained",
        },
        "delivery": {
            "status": DISPLAY_STATUS,
            "authority_record_id": DISPLAY_AUTHORITY_ID,
            "authority_path": DISPLAY_AUTHORITY_PATH,
            "cdn_base_url": CDN_BASE,
            "cache_control": CACHE_CONTROL,
            "key_profile": "museum/accessions/{accession_lot_id}/{work_entity_id}/{source_sha256}/{transform_profile}/{width}.webp",
            "overwrite_policy": "fail if an existing key does not contain the declared bytes",
        },
        "rights_boundary": {
            "status": "Chromie Squiggles NFT License: the artist holds the intellectual property; the Museum, as owner of the token, displays and reproduces the work non-commercially, uncropped and unaltered, with credit",
            "source_originals": "The official Art Blocks still remains the recorded source image, and the on-chain script with the token hash remains the work; these surrogates replace neither.",
            "technical_transformation": "Proportion-preserving resize of the whole image, sRGB normalization and WebP compression for browser delivery; no crop, recolouring, watermark or retouching.",
            "no_general_reuse": "No permission is granted to others; the licence's terms govern any use beyond the Museum's own display and publication.",
        },
        "items": [
            {
                "work_entity_id": WORK_ENTITY_ID,
                "media_reference_entity_id": MEDIA_ENTITY_ID,
                "source": {
                    "role": "fixity_verified_token_source",
                    "url": source["url"],
                    "mime_type": "image/png",
                    "sha256": "sha256:" + digest,
                    "byte_size": source["size"],
                    "pixel_width": SOURCE_WIDTH,
                    "pixel_height": SOURCE_HEIGHT,
                    "exif_orientation_applied": orientation not in {None, 1},
                    "colour_profile_status": colour_status,
                },
                "presentation": {
                    "role": "web_presentation_surrogate",
                    "alt_text": alt_text(),
                    "alt_text_status": "reviewed_accessibility_description",
                    "public_widths": list(WIDTHS),
                    "derivatives": derivatives,
                },
                "live_view": dict(LIVE_VIEW),
            }
        ],
    }
    if f"record_id: {DISPLAY_AUTHORITY_ID}" not in (ROOT / DISPLAY_AUTHORITY_PATH).read_text(encoding="utf-8"):
        raise SquiggleMediaError("active display authority is missing")
    return manifest, files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        manifest, files = generate()
        stale: list[str] = []
        actual = {path.relative_to(ROOT).as_posix() for path in MEDIA_ROOT.rglob("*") if path.is_file()} if MEDIA_ROOT.exists() else set()
        if args.check:
            if not MANIFEST_PATH.is_file() or MANIFEST_PATH.read_text(encoding="utf-8") != encoded(manifest):
                stale.append(MANIFEST_PATH.relative_to(ROOT).as_posix())
            for relative, payload in files.items():
                path = ROOT / relative
                if not path.is_file() or path.read_bytes() != payload:
                    stale.append(relative)
            if actual != set(files):
                stale.append("media inventory is not closed: " + ", ".join(sorted(actual ^ set(files))))
            if stale:
                raise SquiggleMediaError("stale presentation media: " + "; ".join(stale))
            print(f"Chromie Squiggle #6529 presentation media are current: {len(files)} derivatives")
            return 0
        for relative, payload in files.items():
            path = ROOT / relative
            if path.exists() and path.read_bytes() != payload:
                raise SquiggleMediaError(f"refusing to overwrite different immutable bytes: {relative}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        MANIFEST_PATH.write_text(encoded(manifest), encoding="utf-8", newline="\n")
        print(f"wrote {MANIFEST_PATH.relative_to(ROOT).as_posix()} and {len(files)} derivatives")
        return 0
    except (OSError, SquiggleMediaError, ValueError) as exc:
        print(f"Chromie Squiggle #6529 presentation media error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
