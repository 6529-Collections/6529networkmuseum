import tempfile
import unittest
from pathlib import Path

from scripts.check_public_links import anchors_for, check_links


class PublicLinksTest(unittest.TestCase):
    def test_public_links_and_anchors_resolve(self) -> None:
        self.assertEqual(check_links(), [])

    def test_duplicate_headings_get_unique_generated_anchors(self) -> None:
        with tempfile.TemporaryDirectory(
            dir=Path(__file__).resolve().parents[1] / "tests"
        ) as raw_root:
            root = Path(raw_root)
            source = root / "example.md"
            source.write_text(
                "# Gallery\n"
                "<a id=\"notes-1\"></a>\n"
                "```markdown\n## Notes\n```\n"
                "## Notes\n## Notes\n## Notes-1\n## Notes\n"
                "[Second](#notes-1) [Third](#notes-1-1) [Fourth](#notes-2)\n",
                encoding="utf-8",
            )
            self.assertEqual(
                anchors_for(source),
                {"gallery", "notes", "notes-1", "notes-1-1", "notes-2"},
            )
            self.assertEqual(check_links(root), [])
            with source.open("a", encoding="utf-8") as handle:
                handle.write("[Missing](#notes-3)\n")
            errors = check_links(root)
            self.assertEqual(len(errors), 1)
            self.assertIn("missing anchor: #notes-3", errors[0])

    def test_fenced_code_links_are_not_treated_as_document_links(self) -> None:
        with tempfile.TemporaryDirectory(
            dir=Path(__file__).resolve().parents[1] / "tests"
        ) as raw_root:
            root = Path(raw_root)
            (root / "example.md").write_text(
                "```markdown\n[example](missing-from-the-document.md)\n```\n",
                encoding="utf-8",
            )
            self.assertEqual(check_links(root), [])


if __name__ == "__main__":
    unittest.main()
