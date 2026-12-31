"""Record validation applies the formats and references that the schemas declare."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from jsonschema import FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate_records  # noqa: E402


def issues_with(filename: str, path: tuple[str, ...], value: object) -> list[str]:
    """Validate the fixture records after changing one payload value."""
    with tempfile.TemporaryDirectory() as folder:
        records = Path(folder) / "records"
        shutil.copytree(ROOT / "tests" / "fixtures" / "valid", records)
        record = json.loads((records / filename).read_text(encoding="utf-8"))
        target = record["payload"]
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        (records / filename).write_text(json.dumps(record), encoding="utf-8")
        return validate_records(Path(folder))


def declared_formats(value: object) -> set[str]:
    if isinstance(value, dict):
        own = {value["format"]} if isinstance(value.get("format"), str) else set()
        return own.union(*(declared_formats(child) for child in value.values()))
    if isinstance(value, list):
        return set().union(*(declared_formats(child) for child in value))
    return set()


class RecordFormatTests(unittest.TestCase):
    def test_every_format_in_the_schemas_is_checked(self) -> None:
        declared: set[str] = set()
        for path in sorted((ROOT / "schemas").glob("*.schema.json")):
            declared |= declared_formats(json.loads(path.read_text(encoding="utf-8")))
        self.assertEqual([], sorted(declared - set(FormatChecker().checkers)))

    def test_malformed_condition_date_is_rejected(self) -> None:
        # The number is the control: the schema's type already refuses it.
        for value in (5, "not a date", "2026-02-31T00:00:00Z"):
            with self.subTest(value=value):
                issues = issues_with("object-record.json", ("condition", "observed_at"), value)
                self.assertTrue(any("condition.observed_at" in issue for issue in issues), "accepted")

    def test_malformed_uri_is_rejected(self) -> None:
        # The number is the control: the schema's type already refuses it.
        for value in (5, "not a uri", "http://example.com/bad space"):
            with self.subTest(value=value):
                issues = issues_with("governance-decision.json", ("source", "uri"), value)
                self.assertTrue(any("source.uri" in issue for issue in issues), "accepted")


if __name__ == "__main__":
    unittest.main()
