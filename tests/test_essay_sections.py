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

    def test_acquisition_stories_are_not_essays(self) -> None:
        # The accounts of how each acquisition came about sit on the acquisition's
        # page; the collection section holds the essays about the works.
        for path in (
            "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/essays/acquisition-narrative.md",
            "records/accessions/6529NM.2026.003/public/gift-and-acquisition.md",
            "records/accessions/6529NM.2026.004/public/community-funded-acquisition.md",
            "records/accessions/6529NM.2026.005/public/acquisition-narrative.md",
            "records/accessions/6529NM.2026.006/public/community-funded-acquisition.md",
            "records/accessions/6529NM.2026.007/public/gift-and-acquisition.md",
        ):
            self.assertTrue((ROOT / path).is_file(), path)
            self.assertNotIn(path, self.essays)
        collection = sorted(path for path, entry in self.essays.items() if entry["section"] == "collection")
        self.assertEqual(
            collection,
            [
                "records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md",
                "records/accessions/6529NM.2026.005/public/forest-water-and-community.md",
                "records/programs/6529NM-AP-01/public/curatorial-essay.md",
                "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/essays/conflict-at-its-edges.md",
            ],
        )

    def test_the_research_profiles_are_all_listed(self) -> None:
        profiles = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "records/institutional-practice/profiles").glob("*.md"))
        for path in profiles:
            self.assertEqual(self.essays.get(path, {}).get("section"), "research", path)


if __name__ == "__main__":
    unittest.main()
