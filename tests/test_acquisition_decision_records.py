import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from acquire_wave_governance_evidence import (  # noqa: E402
    MAIN_STAGE_WAVE_ID,
    MUSEUM_WAVE_ID,
    GovernanceEvidenceError,
    canonical_sha256,
    decision_summary,
)


BLOB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
PACKAGES = {
    "evidence/waves/museum-wave-governance-2026-11-29-acquisitions": (
        MUSEUM_WAVE_ID,
        {"1336667": 1, "1344468": 6, "1623969": 5, "1661405": 1},
    ),
    "evidence/waves/main-stage-governance-2026-11-29": (
        MAIN_STAGE_WAVE_ID,
        {"943899": 1, "1400081": 1, "1430698": 1},
    ),
    "evidence/waves/museum-wave-governance-2026-11-29-august-decisions": (
        MUSEUM_WAVE_ID,
        {"1069256": 1, "1276093": 7, "1296797": 4},
    ),
    "evidence/waves/museum-wave-governance-2026-11-29-june-decisions": (
        MUSEUM_WAVE_ID,
        {"1052148": 1, "1052156": 1, "1052401": 1, "1052437": 1, "1052604": 1, "1052714": 1, "1052812": 1},
    ),
}
# The governance register embeds these decision IDs at its 1 August snapshot, so
# each live readback is recorded under its own record ID.
RECORD_IDS = {
    "1069256": "6529NM-GOV-1069256-ADOPTION",
    "1052148": "6529NM-GOV-1052148-ADOPTION",
    "1052156": "6529NM-GOV-1052156-ADOPTION",
    "1052401": "6529NM-GOV-1052401-ADOPTION",
    "1052437": "6529NM-GOV-1052437-ADOPTION",
    "1052604": "6529NM-GOV-1052604-ADOPTION",
    "1052714": "6529NM-GOV-1052714-STATUS",
    "1052812": "6529NM-GOV-1052812-ADOPTION",
}
# A record whose status rests on a later read than its package's: serial -> (package, projection).
LATER_READS = {
    "1052714": (
        "evidence/waves/museum-wave-governance-2026-12-07-complaint-cards",
        "projections/drop-d91dc46f-68f3-4879-bb78-bf369ae52046.json",
    ),
}
REGISTER = ROOT / "records/governance/decisions.json"
DROP_ID = "00000000-0000-4000-8000-000000000001"


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


class AcquisitionDecisionRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        register = json.loads(REGISTER.read_text(encoding="utf-8"))
        cls.register = {row["decision_id"]: row for row in register["records"]}

    def test_each_record_matches_its_readback(self) -> None:
        for package, (wave_id, expected_parts) in PACKAGES.items():
            summary = json.loads((ROOT / package / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["wave_id"], wave_id)
            rows = {str(row["serial_no"]): row for row in summary["decisions"]}
            self.assertEqual(set(rows), set(expected_parts))
            for serial, part_count in expected_parts.items():
                with self.subTest(serial=serial):
                    row = rows[serial]
                    record_id = RECORD_IDS.get(serial, f"6529NM-GOV-{serial}")
                    record = json.loads((ROOT / f"records/governance/{record_id}.json").read_text(encoding="utf-8"))
                    payload = record["payload"]
                    self.assertEqual(payload["record_id"], record_id)
                    self.assertEqual(payload["decision_id"], f"6529NM-GOV-{serial}")
                    if serial in LATER_READS:
                        self.assertEqual(payload["source"]["drop_id"], row["drop_id"])
                        self.assertEqual(payload["proposal_text_sha256"], row["part_content"]["sha256"])
                        continue
                    self.assertEqual(payload["source"]["status"], row["drop_type"])
                    if row["drop_type"] == "WINNER":
                        self.assertEqual(payload["decision_status"], "adopted")
                        self.assertEqual(payload["effective_at"], row["decision_time"])
                    else:
                        self.assertEqual(row["drop_type"], "PARTICIPATORY")
                        self.assertEqual(payload["decision_status"], "not_adopted")
                        self.assertEqual(payload["effective_at"], row["observed_at"])
                    self.assertEqual(payload["source"]["drop_id"], row["drop_id"])
                    self.assertEqual(payload["source"]["wave_serial"], serial)
                    self.assertEqual(payload["source"]["status_observed_at"], row["observed_at"])
                    self.assertEqual(payload["source"]["uri"], f"https://6529.io/waves/{wave_id}?drop={row['drop_id']}")
                    projection_path = ROOT / package / row["evidence_path"]
                    projection = json.loads(projection_path.read_text(encoding="utf-8"))
                    self.assertEqual(projection["payload_sha256"], canonical_sha256(projection["payload"]))
                    self.assertEqual(projection["payload"]["parts_count"], part_count)
                    parts = [row["part_content"], *row.get("additional_part_contents", [])]
                    self.assertEqual(len(parts), part_count)
                    refs = {ref["uri"]: ref["sha256"] for ref in payload["evidence_refs"]}
                    self.assertEqual(refs[BLOB + f"{package}/{row['evidence_path']}"], sha256_file(projection_path))
                    for part in parts:
                        part_path = ROOT / package / part["path"]
                        self.assertEqual(sha256_file(part_path), part["sha256"])
                        self.assertEqual(refs[BLOB + f"{package}/{part['path']}"], part["sha256"])
                    register_row = self.register.get(payload["decision_id"])
                    if register_row is not None:
                        self.assertEqual(register_row["proposal_content_hash"], row["part_content"]["sha256"])
                    if part_count == 1:
                        self.assertEqual(payload["proposal_text_sha256"], row["part_content"]["sha256"])
                    else:
                        self.assertNotIn("proposal_text_sha256", payload)


class WaveScopeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.drop = {
            "id": DROP_ID,
            "serial_no": 1,
            "wave": {"id": MAIN_STAGE_WAVE_ID, "name": "The Memes - Main Stage"},
            "drop_type": "WINNER",
            "parts": [{"part_id": 1, "content": "Card text", "media": [], "attachments": [], "quoted_drop": None}],
            "parts_count": 1,
            "winning_context": {"place": 1, "decision_time": 1778083200000},
            "created_at": 1777718769376,
        }

    def test_open_vote_rests_on_its_later_read(self) -> None:
        for serial, (package, projection_rel) in LATER_READS.items():
            with self.subTest(serial=serial):
                record_id = RECORD_IDS.get(serial, f"6529NM-GOV-{serial}")
                payload = json.loads((ROOT / f"records/governance/{record_id}.json").read_text(encoding="utf-8"))["payload"]
                projection_path = ROOT / package / projection_rel
                projection = json.loads(projection_path.read_text(encoding="utf-8"))
                self.assertEqual(projection["payload_sha256"], canonical_sha256(projection["payload"]))
                voting = projection["payload"]["submission_context"]
                self.assertEqual(voting["status"], "ACTIVE")
                self.assertTrue(voting["voting"]["is_open"])
                self.assertIsNone(projection["payload"]["winning_context"])
                self.assertEqual(payload["decision_status"], "open")
                self.assertEqual(payload["source"]["status"], "OPEN")
                self.assertEqual(payload["effective_at"], projection["observed_at"])
                self.assertEqual(payload["source"]["status_observed_at"], projection["observed_at"])
                self.assertEqual(payload["source"]["status_evidence_uri"], projection["source_url"])
                self.assertEqual(projection["payload"]["content_sha256"], payload["proposal_text_sha256"])
                refs = {ref["uri"]: ref["sha256"] for ref in payload["evidence_refs"]}
                self.assertEqual(refs[BLOB + f"{package}/{projection_rel}"], sha256_file(projection_path))

    def test_main_stage_drop_needs_the_main_stage_wave(self) -> None:
        row = decision_summary(DROP_ID, None, self.drop, wave_id=MAIN_STAGE_WAVE_ID)
        self.assertEqual(row["wave_id"], MAIN_STAGE_WAVE_ID)
        self.assertEqual(row["decision_time"], "2026-05-06T16:00:00.000Z")
        with self.assertRaises(GovernanceEvidenceError):
            decision_summary(DROP_ID, None, self.drop)
        with self.assertRaises(GovernanceEvidenceError):
            decision_summary(DROP_ID, None, self.drop, wave_id="00000000-0000-0000-0000-000000000000")

    def test_multipart_is_opt_in(self) -> None:
        drop = copy.deepcopy(self.drop)
        drop["parts"].append({"part_id": 2, "content": "Schedule", "media": [], "attachments": []})
        drop["parts_count"] = 2
        with self.assertRaises(GovernanceEvidenceError):
            decision_summary(DROP_ID, None, drop, wave_id=MAIN_STAGE_WAVE_ID)
        row = decision_summary(DROP_ID, None, drop, wave_id=MAIN_STAGE_WAVE_ID, allow_multipart=True)
        self.assertEqual(row["part_content"]["sha256"], "sha256:" + hashlib.sha256(b"Card text").hexdigest())
        self.assertEqual(
            [part["sha256"] for part in row["additional_part_contents"]],
            ["sha256:" + hashlib.sha256(b"Schedule").hexdigest()],
        )
        drop["parts"][1]["content"] = ""
        with self.assertRaises(GovernanceEvidenceError):
            decision_summary(DROP_ID, None, drop, wave_id=MAIN_STAGE_WAVE_ID, allow_multipart=True)


if __name__ == "__main__":
    unittest.main()
