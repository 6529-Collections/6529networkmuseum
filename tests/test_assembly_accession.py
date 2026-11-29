from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
sys.path.append(str(REPO_ROOT / "scripts"))

from validate import load_schemas, validate_event_history, validate_gift_acceptance_authorization, validator_for  # noqa: E402

LOT = REPO_ROOT / "records/accessions/6529NM.2026.007"


def payload(name: str) -> dict:
    return json.loads((LOT / name).read_text(encoding="utf-8"))["payload"]


class AssemblyAccessionTests(unittest.TestCase):
    def test_gift_authorization_identifies_receipt_logs_by_transaction(self) -> None:
        _vocabularies, _envelope, store = load_schemas(REPO_ROOT)
        schema = json.loads((REPO_ROOT / "schemas/gift-acceptance-authorization.schema.json").read_text(encoding="utf-8"))
        validator = validator_for(schema, store)
        assembly = payload("gift-acceptance-authorization.json")
        self.assertEqual([], list(validator.iter_errors(assembly)))
        self.assertEqual(160, len(assembly["assets"]))
        self.assertEqual(48, len(assembly["custody_receipts"]))
        log_indices = [asset["custody_receipt_log"] for asset in assembly["assets"]]
        self.assertLess(len(set(log_indices)), len(log_indices), "the gift repeats a log index across transactions")
        self.assertEqual([], validate_gift_acceptance_authorization(assembly))

        receipt = next(item for item in assembly["custody_receipts"] if len(item["logs"]) >= 2)
        first, second = receipt["logs"][0], receipt["logs"][1]
        duplicated = json.loads(json.dumps(assembly))
        for asset in duplicated["assets"]:
            if asset["object_id"] == second["object_id"]:
                asset["custody_receipt_log"] = first["log_index"]
        for item in duplicated["custody_receipts"]:
            if item["transaction_hash"] == receipt["transaction_hash"]:
                item["logs"][1]["log_index"] = first["log_index"]
        self.assertTrue(any("duplicate custody_receipt_log" in issue for issue in validate_gift_acceptance_authorization(duplicated)))

    def test_certificate_binds_the_deed_to_every_delivery(self) -> None:
        certificate = payload("accession-certificate.json")
        authorization = payload("gift-acceptance-authorization.json")
        self.assertEqual([], validate_event_history(certificate))
        deliveries = {
            log["object_id"]: receipt["transaction_hash"]
            for receipt in authorization["custody_receipts"]
            for log in receipt["logs"]
        }
        bindings = {binding["object_id"]: binding for binding in certificate["title_bindings"]}
        self.assertEqual(set(deliveries), set(bindings))
        self.assertEqual(set(deliveries), set(certificate["object_ids"]))
        deed = json.loads((REPO_ROOT / "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signature.json").read_text(encoding="utf-8"))
        for object_id, binding in bindings.items():
            self.assertEqual("executed", binding["status"])
            self.assertEqual(deliveries[object_id], binding["transfer_transaction"])
            self.assertEqual(deed["message_sha256"], binding["instrument_sha256"])
            self.assertEqual(deed["signer_address"], binding["from"])


if __name__ == "__main__":
    unittest.main()
