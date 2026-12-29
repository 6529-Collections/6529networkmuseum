"""Fail-closed UTF-8 and classic-mojibake check for every public manuscript."""

from __future__ import annotations

from pathlib import Path
import sys


REPOSITORY = Path(__file__).resolve().parents[2]
ROOT = REPOSITORY / "records" / "proposed-gifts" / "6529NM-PG-2026-001" / "public" / "scholarship"
# Each marker represents a UTF-8 leading byte read as Windows-1252.
# Its byte sequence covers exactly one original character.
MARKER_WIDTHS = {"Â": 2, "Ã": 2, "â": 3, "ð": 4}
CLASSIC_MARKER_BYTES = tuple(marker.encode("utf-8") for marker in MARKER_WIDTHS)
REPLACEMENT = "\ufffd"


def classic_mojibake_repair(text: str, raw: bytes) -> str | None:
    """Return a candidate only where strict decoding removes a classic marker."""

    if not any(signature in raw for signature in CLASSIC_MARKER_BYTES):
        return None
    parts: list[str] = []
    start = 0
    for index, char in enumerate(text):
        width = MARKER_WIDTHS.get(char)
        if width is None:
            continue
        # Valid Unicode elsewhere in the manuscript can prevent a whole-file repair.
        try:
            repaired = text[index : index + width].encode("cp1252").decode("utf-8")
        except UnicodeError:
            continue
        if repaired in MARKER_WIDTHS or repaired == REPLACEMENT:
            continue
        parts.extend((text[start:index], repaired))
        start = index + width
    if not parts:
        return None
    parts.append(text[start:])
    return "".join(parts)


def main() -> int:
    files = sorted(ROOT.rglob("*.md"))
    if ROOT / "README.md" not in files:
        print("Public corpus UTF-8 check failed: scholarship README.md is missing", file=sys.stderr)
        return 1
    errors: list[str] = []
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{relative}: invalid UTF-8 at byte {exc.start}")
            continue
        if REPLACEMENT in text:
            errors.append(f"{relative}: Unicode replacement character U+FFFD")
        repaired = classic_mojibake_repair(text, raw)
        if repaired is not None:
            errors.append(f"{relative}: classic cp1252/UTF-8 mojibake signature detected")

    if errors:
        print("Public corpus UTF-8 check failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Public corpus UTF-8 check passed: {len(files)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
