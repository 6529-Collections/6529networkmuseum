"""Visitor text names records and rules in words, not by internal code.

The Museum site prints the title of every public text and the rights basis of
every work as written. Outcome codes (OUT-001), work-package codes (WP-1) and
Museum identifiers with a hyphen (6529NM-COLLECTION-DISPLAY-01) stay in
identifier fields, evidence references, and the registers and amendments that
cite each other (review of 5 December 2026). Accession numbers such as
6529NM.2026.003 are object numbers and may appear.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = re.compile(r"\bOUT-\d{3}\b|\bWP-\d+\b|6529NM-[A-Z]")
TITLE_ROOTS = (
    "records/**/public/**/*.md",
    "records/essays/**/*.md",
    "records/institutional-practice/**/*.md",
    "policies/*.md",
    "docs/programs/*.md",
)


def title_of(path: Path) -> str | None:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:]
    return None


def rights_bases(payload: dict) -> list[tuple[str, str]]:
    """The prose bases of a rights record or of an object record's rights block."""

    found = []
    if payload.get("record_type") == "RIGHTS_STATEMENT":
        if isinstance(payload.get("basis"), str):
            found.append(("/basis", payload["basis"]))
        for name, grant in (payload.get("grants") or {}).items():
            if isinstance(grant, dict) and isinstance(grant.get("basis"), str):
                found.append((f"/grants/{name}/basis", grant["basis"]))
    rights = payload.get("rights")
    if payload.get("record_type") == "WORK_DESCRIPTION" and isinstance(rights, dict):
        for name, grant in rights.items():
            if isinstance(grant, dict) and isinstance(grant.get("basis"), str):
                found.append((f"/rights/{name}/basis", grant["basis"]))
    return found


class VisitorTextCodeTests(unittest.TestCase):
    def test_public_text_titles_carry_no_internal_codes(self) -> None:
        paths = sorted({path for pattern in TITLE_ROOTS for path in ROOT.glob(pattern)})
        self.assertGreater(len(paths), 100)
        for path in paths:
            title = title_of(path)
            if title is not None:
                self.assertIsNone(CODE.search(title), (path.relative_to(ROOT).as_posix(), title))

    def test_rights_bases_name_the_display_policy_in_words(self) -> None:
        checked = 0
        for path in sorted((ROOT / "records/accessions").glob("*/*/*.json")):
            if path.parent.name not in {"rights", "objects"}:
                continue
            payload = json.loads(path.read_text(encoding="utf-8")).get("payload")
            if not isinstance(payload, dict):
                continue
            for pointer, basis in rights_bases(payload):
                checked += 1
                self.assertIsNone(CODE.search(basis), (path.relative_to(ROOT).as_posix(), pointer, basis))
        self.assertGreater(checked, 1000)

    def test_assembly_rights_say_the_display_policy(self) -> None:
        lot = ROOT / "records/accessions/6529NM.2026.007/rights"
        records = sorted(lot.glob("6529NM.2026.007.RIGHTS.*.json"))
        self.assertEqual(160, len(records))
        named = 0
        for path in records:
            payload = json.loads(path.read_text(encoding="utf-8"))["payload"]
            if "every work it holds" in payload["basis"]:
                self.assertIn("every work it holds, with credit, under its display policy" if "reproduces" in payload["basis"] else "every work it holds, under its display policy", payload["basis"], path.name)
                named += 1
        self.assertEqual(129, named)

    def test_work_date_and_title_notes_use_plain_words(self) -> None:
        # The site prints each work's date note ("About the date") and title
        # note ("About the title"); they name no metadata field (review of
        # 5 December 2026: "The token's metadata gives the year as 1975.").
        field_names = re.compile(r"\b(?:Year|Date) (?:attribute|trait)\b|\battribute\b|\btrait\b|`")
        notes = 0
        titled = {}
        for path in sorted((ROOT / "records/entities").glob("6529NM-W-*.json")):
            profile = json.loads(path.read_text(encoding="utf-8"))["payload"]["profile"]
            for field in ("creation_date", "title_basis"):
                for ref in (profile.get(field) or {}).get("evidence_refs", []):
                    note = ref.get("notes")
                    if note:
                        notes += 1
                        self.assertIsNone(field_names.search(note), (path.name, field, note))
                        self.assertIsNone(CODE.search(note), (path.name, field, note))
            if profile.get("title_basis"):
                titled[path.stem] = profile
        self.assertGreater(notes, 40)
        self.assertEqual({"6529NM-W-0194", "6529NM-W-0195"}, set(titled))
        for work_id, profile in titled.items():
            refs = profile["title_basis"]["evidence_refs"]
            self.assertEqual("Token metadata", refs[0]["label"], work_id)
            self.assertIn(f"the token's own name in its metadata, \"{profile['title']}\"", refs[0]["notes"], work_id)
            self.assertTrue(any("louise-alexander.com/exhibition/" in ref["uri"] for ref in refs[1:]), work_id)


if __name__ == "__main__":
    unittest.main()
