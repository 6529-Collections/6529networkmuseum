"""Work records agree with the shared statuses in their condition reports."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate import validate_condition_consistency  # noqa: E402


class ConditionConsistencyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.work_path = ROOT / "records/accessions/6529NM.2026.007/objects/6529NM.2026.007.044.json"
        self.report_path = ROOT / "records/accessions/6529NM.2026.007/technical/6529NM.2026.007.044.json"
        self.work = json.loads(self.work_path.read_text(encoding="utf-8"))
        self.report = json.loads(self.report_path.read_text(encoding="utf-8"))

    def check(self) -> list[str]:
        return validate_condition_consistency(
            ROOT,
            [
                (self.report_path, self.report, self.report["payload"]),
                (self.work_path, self.work, self.work["payload"]),
            ],
        )

    def test_matching_statuses_ignore_report_only_fields(self) -> None:
        self.assertNotIn("contract", self.work["payload"]["condition"])
        self.assertIn("contract", self.report["payload"]["assessments"])
        self.assertEqual(self.check(), [])

    def test_each_shared_status_mismatch_is_rejected(self) -> None:
        for field in ("token", "metadata", "dependencies", "rendering", "documentation"):
            with self.subTest(field=field):
                condition = self.work["payload"]["condition"]
                original = condition[field]
                condition[field] = "red"
                try:
                    issues = self.check()
                    self.assertEqual(len(issues), 1)
                    self.assertIn(f"condition.{field}", issues[0])
                    self.assertIn(self.report_path.name, issues[0])
                finally:
                    condition[field] = original

    def test_report_only_field_names_are_not_compared(self) -> None:
        assessments = self.report["payload"]["assessments"]
        assessments["metadata_retrieval"] = "amber"
        del assessments["metadata"]
        self.assertEqual(self.check(), [])

    def test_report_for_another_work_is_not_compared(self) -> None:
        self.report["payload"]["object_id"] = "6529NM.2026.007.043"
        self.work["payload"]["condition"]["metadata"] = "red"
        self.assertEqual(self.check(), [])

    def test_collection_is_consistent(self) -> None:
        records = []
        for pattern in ("records/accessions/*/objects/*.json", "records/accessions/*/technical/*.json"):
            for path in sorted(ROOT.glob(pattern)):
                record = json.loads(path.read_text(encoding="utf-8"))
                records.append((path, record, record.get("payload")))
        self.assertTrue(records)
        self.assertEqual(validate_condition_consistency(ROOT, records), [])

    def test_assembly_work_copies_its_condition_report(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts"))
        from build_assembly_objects_o2 import SCHEDULE, outputs

        generated = outputs()
        for number in SCHEDULE:
            name = f"6529NM.2026.007.{number:03d}.json"
            lot = ROOT / "records/accessions/6529NM.2026.007"
            work = json.loads(generated[lot / "objects" / name])["payload"]
            report = json.loads(generated[lot / "technical" / name])["payload"]
            with self.subTest(number=number):
                self.assertEqual(work["condition"]["metadata"], "green")
                self.assertEqual(work["condition"]["metadata"], report["assessments"]["metadata"])
                self.assertEqual(report["assessments"]["contract"], "amber")


if __name__ == "__main__":
    unittest.main()
