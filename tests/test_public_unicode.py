import contextlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.check_public_unicode import EXPECTED_TITLE, scan_public


class PublicUnicodeTest(unittest.TestCase):
    def test_public_corpus_is_strict_utf8_without_known_mojibake(self) -> None:
        self.assertEqual(scan_public(), [])


class StagedPublicUnicodeTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.acquisition = self.root / "curated-acquisition.md"
        self.acquisition.write_text(
            EXPECTED_TITLE + "\nNone of the photographs is minted yet.\n"
            "Each joins the Collection when it is minted and accessioned.\n",
            encoding="utf-8",
        )
        self.work = self.root / "works" / "fight-for-freedom.md"
        self.work.parent.mkdir()
        self.work.write_text(EXPECTED_TITLE, encoding="utf-8")
        artist = self.root / "artists" / "hugofaz.md"
        artist.parent.mkdir()
        artist.write_text("São Paulo; café; naïve – বাংলা.", encoding="utf-8")

    def test_valid_unicode_in_an_external_corpus(self) -> None:
        self.assertEqual(scan_public(self.root), [])

    def test_invalid_utf8_and_mojibake_have_separate_paths(self) -> None:
        (self.root / "invalid.md").write_bytes(b"\xff")
        (self.root / "corrupt.md").write_text("x\u00c3\u00a9", encoding="utf-8")
        errors = scan_public(self.root)
        self.assertEqual(len(errors), 2)
        self.assertTrue(any(error.startswith("invalid.md is not strict UTF-8:") for error in errors))
        self.assertIn("corrupt.md contains 'Ã©' at codepoint offset 1", errors)

    def test_relative_root_reports_missing_target_and_boundary(self) -> None:
        self.work.unlink()
        self.acquisition.write_text("OUT-0", encoding="utf-8")
        with contextlib.chdir(self.root.parent):
            errors = scan_public(Path(self.root.name))
        self.assertEqual(errors, [
            "curated-acquisition.md does not contain the exact UTF-8 title",
            "missing Unicode test target: works/fight-for-freedom.md",
            "acquisition page is missing the mint state",
            "acquisition page is missing the Collection boundary",
            "acquisition page prints an internal value: OUT-0",
        ])


if __name__ == "__main__":
    unittest.main()
