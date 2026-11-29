"""The Museum displays every work it holds.

These checks keep the rule in the files agents and contributors read first and
keep display-permission language out of the governing documents and templates.
Dated notes, research files and append-only records keep their historical text.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
RULE_ID = "6529NM-COLLECTION-DISPLAY-01"
RULE_SENTENCE = "The Museum displays every work"

# Governing documents and templates. The implementation roadmap is a dated log
# and keeps its history.
GOVERNING_PATHS = (
    "AGENTS.md",
    "RIGHTS.md",
    "CONTRIBUTING.md",
    "README.md",
)
GOVERNING_GLOBS = ("docs/**/*.md", "templates/**/*.md")
HISTORICAL_DOCS = {"docs/implementation-roadmap.md"}

FORBIDDEN_PHRASES = (
    "display permission",
    "display rights",
    "display right ",
    "display authority",
    "display-authority",
    "authorize display",
    "unrestricted right to display",
    "approved imagery",
)
FORBIDDEN_SCHEMA_VALUES = (
    "withheld_pending_reviewed_display_authority",
)


def governing_files() -> list[Path]:
    files = [REPO_ROOT / path for path in GOVERNING_PATHS]
    for pattern in GOVERNING_GLOBS:
        files.extend(
            path
            for path in REPO_ROOT.glob(pattern)
            if path.relative_to(REPO_ROOT).as_posix() not in HISTORICAL_DOCS
        )
    return sorted(set(files))


class CollectionDisplayRuleTest(unittest.TestCase):
    def test_rule_is_where_agents_and_contributors_read_first(self) -> None:
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        rights = (REPO_ROOT / "RIGHTS.md").read_text(encoding="utf-8")
        contributing = (REPO_ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertIn("The Museum displays every work it holds.", agents)
        self.assertIn("RIGHTS.md#display-of-the-collection", agents)
        self.assertIn("## Display of the collection", rights)
        self.assertIn("The Museum displays every work in its collection.", rights)
        self.assertIn(RULE_ID, rights)
        self.assertIn(RULE_SENTENCE, " ".join(contributing.split()))

    def test_governing_documents_do_not_treat_display_as_a_permission(self) -> None:
        hits: list[str] = []
        for path in governing_files():
            text = path.read_text(encoding="utf-8").casefold()
            for phrase in FORBIDDEN_PHRASES:
                if phrase in text:
                    hits.append(f"{path.relative_to(REPO_ROOT).as_posix()}: {phrase!r}")
        self.assertEqual([], hits)

    def test_schemas_have_no_withheld_display_state(self) -> None:
        hits = [
            f"{path.relative_to(REPO_ROOT).as_posix()}: {value}"
            for path in sorted((REPO_ROOT / "schemas").glob("*.schema.json"))
            for value in FORBIDDEN_SCHEMA_VALUES
            if value in path.read_text(encoding="utf-8")
        ]
        self.assertEqual([], hits)

    def test_lot_manifests_may_cite_the_collection_rule(self) -> None:
        schema = json.loads(
            (REPO_ROOT / "schemas/accession-media-presentation-v2.schema.json").read_text(
                encoding="utf-8"
            )
        )
        delivery = schema["properties"]["delivery"]["properties"]
        self.assertRegex(RULE_ID, delivery["authority_record_id"]["pattern"])
        self.assertRegex("RIGHTS.md", delivery["authority_path"]["pattern"])

    def test_museum_reading_of_display_is_never_case_by_case(self) -> None:
        registry = json.loads(
            (REPO_ROOT / "docs/rights/registry.json").read_text(encoding="utf-8")
        )
        for expression in registry["expressions"]:
            matrix = expression["museum_practice_matrix"]
            for action in ("display_the_work", "publish_online"):
                with self.subTest(expression=expression["id"], action=action):
                    self.assertIn(
                        matrix[action]["status"],
                        {"ordinary", "ordinary_with_terms", "purpose_limited"},
                    )

    def test_rights_status_never_removes_a_display_affordance(self) -> None:
        validator = (REPO_ROOT / "scripts/validate.py").read_text(encoding="utf-8")
        self.assertIsNone(
            re.search(r"zoom/fullscreen requires visual media with cleared rights", validator)
        )
        self.assertIsNone(
            re.search(r"media must be metadata-only with visual false", validator)
        )


if __name__ == "__main__":
    unittest.main()
