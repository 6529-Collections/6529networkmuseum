"""Each text filed under About has one class, and every class names a real public text."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASSES = ROOT / "records/publication/about-classes.json"
ALLOWED = {"institutional_statement", "founding_note", "museum_standard", "adopted_standard", "report"}


class AboutClassesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.classes = json.loads(CLASSES.read_text(encoding="utf-8"))["classes"]

    def test_every_path_is_a_markdown_text_in_the_tree(self) -> None:
        for path in self.classes:
            self.assertTrue(path.endswith(".md"), path)
            self.assertTrue((ROOT / path).is_file(), path)

    def test_classes_are_from_the_vocabulary(self) -> None:
        for path, cls in self.classes.items():
            self.assertIn(cls, ALLOWED, path)

    def test_every_data_architecture_text_has_a_class(self) -> None:
        texts = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "docs/data-architecture").glob("*.md"))
        for path in texts:
            self.assertIn(path, self.classes, path)


if __name__ == "__main__":
    unittest.main()
