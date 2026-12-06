"""The Essays page's sections and summaries name real public texts, one section each, with one-line summaries."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ROOT / "records/publication/essay-sections.json"


class EssaySectionsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.essays = json.loads(SECTIONS.read_text(encoding="utf-8"))["essays"]

    def test_every_path_is_a_markdown_text_in_the_tree(self) -> None:
        for path in self.essays:
            self.assertTrue(path.endswith(".md"), path)
            self.assertTrue((ROOT / path).is_file(), path)

    def test_sections_and_summaries(self) -> None:
        for path, entry in self.essays.items():
            self.assertIn(entry["section"], {"collection", "guide", "research"}, path)
            summary = entry["summary"]
            self.assertNotIn("\n", summary, path)
            self.assertTrue(summary.endswith("."), path)
            self.assertLessEqual(len(summary.split()), 30, path)

    def test_the_research_profiles_are_all_listed(self) -> None:
        profiles = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "records/institutional-practice/profiles").glob("*.md"))
        for path in profiles:
            self.assertEqual(self.essays.get(path, {}).get("section"), "research", path)


if __name__ == "__main__":
    unittest.main()
