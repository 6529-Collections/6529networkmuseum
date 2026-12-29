import tempfile
import unittest
from pathlib import Path

from scripts.check_public_links import anchors_for, check_links


class PublicLinksTest(unittest.TestCase):
    def test_public_links_and_anchors_resolve(self) -> None:
        self.assertEqual(check_links(), [])

    def test_github_preserves_spaces_around_removed_punctuation(self) -> None:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as folder:
            root = Path(folder)
            page = root / "contexts.md"
            page.write_text(
                "## Fort Frederick, Grenada \u2014 OUT-004\n"
                "## Berlin Wall / *Residual Barrier* \u2014 OUT-005\n"
                "## Berlin Wall / *Residual Barrier* \u2014 OUT-005\n",
                encoding="utf-8",
            )
            self.assertEqual(
                anchors_for(page),
                {
                    "fort-frederick-grenada--out-004",
                    "berlin-wall--residual-barrier--out-005",
                    "berlin-wall--residual-barrier--out-005-1",
                },
            )
            (root / "essay.md").write_text(
                "[Fort](contexts.md#fort-frederick-grenada--out-004)\n"
                "[Berlin](contexts.md#berlin-wall--residual-barrier--out-005)\n"
                "[Broken](contexts.md#fort-frederick-grenada-out-004)\n",
                encoding="utf-8",
            )
            errors = check_links(root)
            self.assertEqual(len(errors), 1)
            self.assertIn("missing anchor: contexts.md#fort-frederick-grenada-out-004", errors[0])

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
