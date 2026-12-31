"""A record that names a missing object or lot does not validate."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate_records  # noqa: E402


class RecordReferenceTests(unittest.TestCase):
    def test_missing_object_and_lot_are_rejected(self) -> None:
        cases = (
            # The first case is the control: the same missing object under another field.
            ("condition-report.json", "references", ["6529NM.2026.001.999"]),
            ("condition-report.json", "object_id", "6529NM.2026.001.999"),
            ("rights-statement.json", "object_id", "6529NM.2026.001.999"),
            ("object-record.json", "accession_lot_id", "6529NM.2026.999"),
        )
        for filename, field, value in cases:
            with self.subTest(filename=filename, field=field), tempfile.TemporaryDirectory() as folder:
                records = Path(folder) / "records"
                shutil.copytree(ROOT / "tests" / "fixtures" / "valid", records)
                record = json.loads((records / filename).read_text(encoding="utf-8"))
                record["payload"][field] = value
                (records / filename).write_text(json.dumps(record), encoding="utf-8")
                issues = validate_records(Path(folder))
                self.assertTrue(any("unresolved record reference" in issue for issue in issues), "accepted")


if __name__ == "__main__":
    unittest.main()
