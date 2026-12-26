import tempfile
import unittest
from pathlib import Path

from scripts.check_public_links import check_links


class PublicLinkEncodingTest(unittest.TestCase):
    def test_encoded_filename_resolves_with_or_without_fragment(self) -> None:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as raw_root:
            root = Path(raw_root)
            (root / "Catalogue #1.md").write_text("# Notes\n", encoding="utf-8")
            (root / "source.md").write_text(
                "[file](Catalogue%20%231.md)\n"
                "[heading](Catalogue%20%231.md#notes)\n"
                "[query](Catalogue%20%231.md?view=1#notes)\n",
                encoding="utf-8",
            )
            self.assertEqual(check_links(root), [])

    def test_filename_and_fragment_decode_once(self) -> None:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as raw_root:
            root = Path(raw_root)
            (root / "Literal %23.md").write_text("# Café\n", encoding="utf-8")
            (root / "source.md").write_text(
                "[heading](Literal%20%2523.md#caf%C3%A9)\n",
                encoding="utf-8",
            )
            self.assertEqual(check_links(root), [])

    def test_missing_file_and_fragment_are_distinguished(self) -> None:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as raw_root:
            root = Path(raw_root)
            (root / "Catalogue #1.md").write_text("# Notes\n", encoding="utf-8")
            (root / "source.md").write_text(
                "[missing heading](Catalogue%20%231.md#absent)\n"
                "[missing file](Catalogue%20%232.md#notes)\n",
                encoding="utf-8",
            )
            errors = check_links(root)
            self.assertEqual(len(errors), 2)
            self.assertIn("points to missing anchor", errors[0])
            self.assertIn("points to missing file", errors[1])


if __name__ == "__main__":
    unittest.main()
