from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
sys.path.append(str(ROOT / "scripts"))

from validate import validate_field_correction_amendment  # noqa: E402
from validate_casey_dossier import raw_sha256_cid, validate_field_corrections  # noqa: E402

LOT = "6529NM.2026.001"
AMENDMENT = f"records/accessions/{LOT}/field-correction-amendment-2026-12-03.json"
FILE_SHA = "sha256:b7ec8378e6d43c3838011a1e3092f566584750ca719912ccc8b2ec70bbc4987e"
BODY_SHA = "sha256:d05f75c65c0af0172a0a2f2207693e4211d5c0f4f69fad8d4907ebd90e12470e"


def load_payload(root: Path) -> dict:
    return json.loads((root / AMENDMENT).read_text(encoding="utf-8"))["payload"]


class FieldCorrectionAmendmentTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="museum-field-correction-")
        self.root = Path(self.temporary.name)
        shutil.copytree(ROOT / "records/accessions" / LOT, self.root / "records/accessions" / LOT)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def edit_record(self, relative: str, change) -> None:
        path = self.root / relative
        record = json.loads(path.read_text(encoding="utf-8"))
        change(record["payload"])
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def test_repository_amendment_is_valid(self) -> None:
        payload = load_payload(ROOT)
        self.assertEqual([], validate_field_correction_amendment(payload, ROOT))
        self.assertEqual([], validate_field_corrections(ROOT, ROOT))

    def test_amendment_corrects_all_ten_fields_to_the_file_hash(self) -> None:
        payload = load_payload(ROOT)
        self.assertEqual(10, len(payload["corrected_fields"]))
        self.assertEqual(8, len({row["record_id"] for row in payload["corrected_fields"]}))
        for row in payload["corrected_fields"]:
            self.assertEqual({"sha256": BODY_SHA}, row["recorded"])
            self.assertEqual({"sha256": FILE_SHA, "manifest_sha256": BODY_SHA}, row["current"])
        self.assertEqual(33119, payload["corrected_file"]["byte_size"])
        self.assertEqual("ipfs://bafkreifx5sbxrzwuhq4dqai2dyyjf5lglbdvbstrtejmzsfs5rylxreypy", payload["corrected_file"]["ipfs_uri"])

    def test_cid_of_raw_block(self) -> None:
        self.assertEqual("bafkreihdwdcefgh4dqkjv67uzcmw7ojee6xedzdetojuzjevtenxquvyku", raw_sha256_cid(b""))

    def test_amended_record_must_keep_its_recorded_value(self) -> None:
        def change(payload: dict) -> None:
            payload["trait_analysis"]["source_package"]["publication_release"]["sha256"] = FILE_SHA

        self.edit_record(f"records/accessions/{LOT}/objects/{LOT}.03.json", change)
        issues = validate_field_correction_amendment(load_payload(ROOT), self.root)
        self.assertTrue(any("no longer holds its recorded value" in issue for issue in issues), issues)

    def test_every_field_beside_the_file_must_be_listed(self) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        payload["corrected_fields"] = payload["corrected_fields"][:-1]
        issues = validate_field_correction_amendment(payload, self.root)
        self.assertTrue(any("must correct the sha256 beside the file" in issue for issue in issues), issues)

    def test_current_value_must_be_the_file_hash(self) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        payload["corrected_fields"][0]["current"]["sha256"] = BODY_SHA
        issues = validate_field_correction_amendment(payload, self.root)
        self.assertTrue(any("current values must be the corrected file's" in issue for issue in issues), issues)

    def test_amendment_outside_a_verified_lot_is_rejected(self) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        payload["accession_lot_id"] = payload["subject_id"] = "6529NM.2026.003"
        payload["record_id"] = "6529NM.2026.003.FIELD-AMD-01"
        issues = validate_field_correction_amendment(payload, self.root)
        self.assertTrue(any("has no check of the corrected file's bytes" in issue for issue in issues), issues)

    def test_malformed_references_do_not_stop_validation(self) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        payload["references"] = [{}]
        issues = validate_field_correction_amendment(payload, self.root)
        self.assertTrue(any("references must name the amended record" in issue for issue in issues), issues)

    def test_nested_amendment_is_found_and_checked(self) -> None:
        nested = self.root / f"records/accessions/{LOT}/objects/field-correction-amendment-copy.json"
        record = json.loads((self.root / AMENDMENT).read_text(encoding="utf-8"))
        record["payload"]["corrected_file"]["byte_size"] = 1
        nested.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        issues = validate_field_corrections(self.root, ROOT)
        self.assertTrue(any("objects/field-correction-amendment-copy.json: a field correction amendment must sit at the top" in issue for issue in issues), issues)
        self.assertTrue(any("objects/field-correction-amendment-copy.json: corrected_file.byte_size must be 33119" in issue for issue in issues), issues)

    def test_malformed_record_id_does_not_stop_validation(self) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        payload["corrected_fields"][1]["record_id"] = {"id": "6529NM.2026.001"}
        issues = validate_field_correction_amendment(payload, self.root)
        self.assertTrue(any("holds 6529NM.2026.001, not" in issue for issue in issues), issues)

    def test_file_facts_are_recomputed_from_the_commit(self) -> None:
        path = self.root / AMENDMENT
        record = json.loads(path.read_text(encoding="utf-8"))
        record["payload"]["corrected_file"]["byte_size"] = 33120
        record["payload"]["corrected_file"]["sha256"] = BODY_SHA
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        issues = validate_field_corrections(self.root, ROOT)
        self.assertTrue(any("corrected_file.byte_size must be 33119" in issue for issue in issues), issues)
        self.assertTrue(any(f"corrected_file.sha256 must be {FILE_SHA}" in issue for issue in issues), issues)


if __name__ == "__main__":
    unittest.main()
