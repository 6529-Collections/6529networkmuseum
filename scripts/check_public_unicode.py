"""Reject known double-decoding markers in the Keys and Gates public corpus.

This check is intentionally narrower than an ASCII-only policy. Legitimate
Unicode names, titles, punctuation, and Bangla text are expected in the
corpus; only known replacement/double-decoding sequences are rejected.
"""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = ROOT / "records" / "programs" / "6529NM-AP-01" / "public"
EXPECTED_TITLE = "মুক্তিযুদ্ধ - Fight for Freedom"
EXPECTED_TITLE_CODEPOINTS = (
    0x09AE,
    0x09C1,
    0x0995,
    0x09CD,
    0x09A4,
    0x09BF,
    0x09AF,
    0x09C1,
    0x09A6,
    0x09CD,
    0x09A7,
)

# These are observed UTF-8/Latin-1 or UTF-8/Windows-1252 double-decoding
# products from the previous artist-file pass. Do not reject Unicode merely
# because it is non-ASCII.
MOJIBAKE_MARKERS = (
    "\u00c3\u00a9",  # Ã©
    "\u00c3\u00bc",  # Ã¼
    "\u00c3\u00a3",  # Ã£
    "\u00c3\u00b6",  # Ã¶
    "\u00c3\u00b1",  # Ã±
    "\u00c3\u00b3",  # Ã³
    "\u00c3\u00a4",  # Ã¤
    "\u00c3\u00a7",  # Ã§
    "\u00c3\u00a1",  # Ã¡
    "\u00c3\u00ad",  # Ã­
    "\u00c3\u00ba",  # Ãº
    "\u00c2\u00a0",  # Â 
    "\u00c2\u00b7",  # Â·
    "\u00e2\u20ac",  # â€...
    "\u00e2\u0080",  # â...
    "\u00e2\u0081",  # â...
    "\u00e2\u0082",  # â...
    "\u00e2\u0083",  # â...
    "\u00e2\u0084",  # â...
    "\u00ce\u017e",  # Îž
    "\u00ef\u00bb\u00bf",  # ï»¿
    "\ufffd",  # replacement character
)


def scan_public(root: Path = PUBLIC_ROOT) -> list[str]:
    """Return validation errors for UTF-8 and known mojibake markers.

    Paths in diagnostics are relative to the repository for its own corpus
    and relative to the supplied root for a separate corpus.
    """

    root = root.resolve()
    label_base = ROOT if root.is_relative_to(ROOT) else root
    errors: list[str] = []
    markdown_files = sorted(root.rglob("*.md"))
    if not markdown_files:
        return [f"public corpus is empty: {root}"]

    decoded: dict[Path, str] = {}
    for path in markdown_files:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"{path.relative_to(label_base).as_posix()} is not strict UTF-8: {exc}")
            continue
        decoded[path] = text
        for marker in MOJIBAKE_MARKERS:
            if marker in text:
                offset = text.index(marker)
                errors.append(
                    f"{path.relative_to(label_base).as_posix()} contains {marker!r} at codepoint offset {offset}"
                )

    acquisition = root / "curated-acquisition.md"
    work = root / "works" / "fight-for-freedom.md"
    for path in (acquisition, work):
        text = decoded.get(path)
        if text is None:
            errors.append(f"missing Unicode test target: {path.relative_to(label_base).as_posix()}")
            continue
        if EXPECTED_TITLE not in text:
            errors.append(f"{path.relative_to(label_base).as_posix()} does not contain the exact UTF-8 title")

    if acquisition in decoded:
        # The page states the Collection boundary in prose; internal status
        # values stay off it (language review of 29 November 2026).
        text = decoded[acquisition]
        if "None of the photographs is minted yet." not in text:
            errors.append("acquisition page is missing the mint state")
        if "Each joins the Collection when it is minted and accessioned." not in text:
            errors.append("acquisition page is missing the Collection boundary")
        for internal in ("selected_unminted", "Visitor state:", "OUT-0"):
            if internal in text:
                errors.append(f"acquisition page prints an internal value: {internal}")

    hugo = root / "artists" / "hugofaz.md"
    if hugo in decoded and "São Paulo" not in decoded[hugo]:
        errors.append("Hugo Faz profile does not contain the expected São Paulo codepoints")

    # Assert that the exact Bangla spelling is real Unicode, not a visually
    # similar ASCII or mojibake substitute.
    if work in decoded:
        title_index = decoded[work].find(EXPECTED_TITLE)
        if title_index >= 0:
            found = decoded[work][
                title_index : title_index + len(EXPECTED_TITLE_CODEPOINTS)
            ]
            actual = tuple(
                ord(char) for char in found
            )
            if actual != EXPECTED_TITLE_CODEPOINTS:
                errors.append("Bangla title codepoint assertion failed")

    return errors


def main() -> int:
    errors = scan_public()
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        return 1
    print(f"UTF-8/no-mojibake check passed for {len(list(PUBLIC_ROOT.rglob('*.md')))} public Markdown files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
