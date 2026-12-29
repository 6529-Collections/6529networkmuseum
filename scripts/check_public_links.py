"""Check local Markdown links and anchors in the Keys and Gates corpus."""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_ROOT = ROOT / "records" / "programs" / "6529NM-AP-01" / "public"
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$")
ANCHOR_RE = re.compile(r"""<a\s+[^>]*id=['"]([^'"]+)['"]""", re.IGNORECASE)


def github_slug(heading: str) -> str:
    heading = re.sub(r"<[^>]+>", "", heading)
    heading = re.sub(r"[*_~]", "", heading)
    heading = unicodedata.normalize("NFC", heading).lower()
    heading = re.sub(r"[^\w\s-]", "", heading, flags=re.UNICODE)
    # GitHub keeps one hyphen per space after removing punctuation.
    return re.sub(r"\s", "-", heading).strip("-")


def anchors_for(path: Path) -> set[str]:
    text = without_fenced_code_blocks(path.read_text(encoding="utf-8"))
    anchors = set(ANCHOR_RE.findall(text))
    # Explicit HTML anchors are independent of GitHub's generated heading IDs.
    generated: set[str] = set()
    next_suffix: dict[str, int] = {}
    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            slug = github_slug(match.group(1))
            candidate = slug
            suffix = next_suffix.get(slug, 1)
            while candidate in generated:
                candidate = f"{slug}-{suffix}"
                suffix += 1
            next_suffix[slug] = suffix
            generated.add(candidate)
    return anchors | generated


def without_fenced_code_blocks(text: str) -> str:
    """Blank fenced-code lines before scanning Markdown links.

    Links in fenced examples are not document navigation links. Preserve line
    breaks so a fence cannot join adjacent Markdown into a new link token.
    Both backtick and tilde fences are accepted, including indented fences and
    fences with an info string.
    """

    output: list[str] = []
    fence_char: str | None = None
    fence_length = 0
    for line in text.splitlines(keepends=True):
        match = FENCE_RE.match(line)
        if fence_char is None:
            if match:
                fence = match.group(1)
                fence_char = fence[0]
                fence_length = len(fence)
                output.append("\n" if line.endswith(("\n", "\r")) else "")
            else:
                output.append(line)
            continue

        if match:
            fence = match.group(1)
            if fence[0] == fence_char and len(fence) >= fence_length:
                fence_char = None
                fence_length = 0
        output.append("\n" if line.endswith(("\n", "\r")) else "")
    return "".join(output)


def check_links(root: Path = PUBLIC_ROOT) -> list[str]:
    errors: list[str] = []
    checked = 0
    for source in sorted(root.rglob("*.md")):
        text = without_fenced_code_blocks(source.read_text(encoding="utf-8"))
        for raw_target in LINK_RE.findall(text):
            target = raw_target.strip("<>")
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            checked += 1
            # Decode each component after separating URL delimiters.
            fragment = unquote(parsed.fragment)
            relative = unquote(parsed.path)
            destination = source.parent / relative if relative else source
            try:
                destination = destination.resolve().relative_to(ROOT).as_posix()
            except ValueError:
                errors.append(f"{source.relative_to(ROOT)} escapes repository: {target}")
                continue
            destination_path = ROOT / destination
            if not destination_path.exists():
                errors.append(
                    f"{source.relative_to(ROOT)} points to missing file: {target}"
                )
                continue
            if fragment and not destination_path.is_file():
                errors.append(
                    f"{source.relative_to(ROOT)} points to an anchor on a directory: {target}"
                )
                continue
            if fragment and fragment not in anchors_for(destination_path):
                errors.append(
                    f"{source.relative_to(ROOT)} points to missing anchor: {target}"
                )
    if not errors:
        print(f"local public link/anchor check passed ({checked} local targets)")
    return errors


def main() -> int:
    errors = check_links()
    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
