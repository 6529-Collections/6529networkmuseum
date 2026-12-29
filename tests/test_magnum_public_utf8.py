"""Checks for mixed Windows-1252 and UTF-8 text in scholarship manuscripts."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

from scripts.magnum import check_public_utf8 as checker


class PublicUtf8Tests(unittest.TestCase):
    def test_mixed_text_preserves_adjacent_unicode_and_detects_each_width(self) -> None:
        for original in ("©", "Café", "—", "😀"):
            with self.subTest(original=original):
                damaged = original.encode("utf-8").decode("cp1252")
                text = f"Café—{damaged}日本語{damaged}é"
                self.assertEqual(
                    checker.classic_mojibake_repair(text, text.encode()),
                    f"Café—{original}日本語{original}é",
                )

    def test_valid_unicode_and_incomplete_or_ambiguous_markers_are_ignored(self) -> None:
        for text in ("© × — Å São João Âge Ã â ð", "â€", "Ã", "Ã‚", "Café日本語"):
            with self.subTest(text=text):
                self.assertIsNone(checker.classic_mojibake_repair(text, text.encode()))

    def test_manuscript_check_reports_errors_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.object(checker, "ROOT", Path(directory)):
            page = checker.ROOT / "README.md"
            for raw, message in (
                ("Café — Caf\u00c3\u00a9".encode(), "classic cp1252/UTF-8"),
                (b"\xff", "invalid UTF-8"),
                ("\ufffd".encode(), "U+FFFD"),
            ):
                with self.subTest(raw=raw), redirect_stderr(io.StringIO()) as errors:
                    page.write_bytes(raw)
                    self.assertEqual(checker.main(), 1)
                    self.assertIn(message, errors.getvalue())
                    self.assertEqual(page.read_bytes(), raw)
