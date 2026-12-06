"""Each plain summary names a record that exists, in one line."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARIES = ROOT / "records/publication/record-summaries.json"


def record_ids() -> set[str]:
    ids = set()
    for path in (ROOT / "records").rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        payload = data.get("payload", data) if isinstance(data, dict) else None
        if isinstance(payload, dict) and isinstance(payload.get("record_id"), str):
            ids.add(payload["record_id"])
    return ids


class RecordSummariesTest(unittest.TestCase):
    def test_each_summary_names_a_record_in_one_line(self) -> None:
        summaries = json.loads(SUMMARIES.read_text(encoding="utf-8"))["summaries"]
        known = record_ids()
        for record_id, summary in summaries.items():
            self.assertIn(record_id, known, record_id)
            self.assertNotIn("\n", summary, record_id)
            self.assertTrue(summary.endswith("."), record_id)


if __name__ == "__main__":
    unittest.main()
