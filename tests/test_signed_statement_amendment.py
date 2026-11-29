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

from eip191 import personal_sign_digest, recover_address  # noqa: E402
from validate import validate_signed_statement_amendment  # noqa: E402

LOT = "6529NM.2026.006"
EVIDENCE = "evidence/signed-statements/madacollects-statement-of-gift-2026-11-29"
AMENDMENT = f"records/accessions/{LOT}/signed-statement-amendment-2026-11-29.json"
SIGNATURE = "0x09e11aa42f5f15acaa243ef8d0098707c496012268afaa8067eac9fd1d7550ae2005a7fc893a49f76f50fc5afca2cb0f37d4cf29fa20b5ca1270fc455a9655781b"
SIGNER = "0x89900edbf6b88e99ad849ea34d6e3df969631380"


def load_payload(root: Path) -> dict:
    return json.loads((root / AMENDMENT).read_text(encoding="utf-8"))["payload"]


def copy_lot(test: unittest.TestCase) -> Path:
    temporary = tempfile.TemporaryDirectory(prefix="museum-signed-statement-")
    test.addCleanup(temporary.cleanup)
    root = Path(temporary.name)
    for relative in (f"records/accessions/{LOT}", EVIDENCE):
        shutil.copytree(ROOT / relative, root / relative)
    return root


class MadaCollectsStatementTest(unittest.TestCase):
    def test_statement_signature_recovers_the_sending_address(self) -> None:
        message = (ROOT / EVIDENCE / "signed-message.txt").read_bytes()
        self.assertEqual(
            "d3a14b8196ac382b897b60b00673fcab07ca699505be6d02c58b0cb975d5728c",
            personal_sign_digest(message).hex(),
        )
        self.assertEqual(SIGNER, recover_address(message, SIGNATURE))
        self.assertNotEqual(SIGNER, recover_address(message.replace(b"0.5 ETH", b"0.6 ETH", 1), SIGNATURE))

    def test_repository_amendment_is_valid(self) -> None:
        self.assertEqual([], validate_signed_statement_amendment(load_payload(ROOT), ROOT))

    def test_amendment_supersedes_the_acquisition_authorization(self) -> None:
        payload = load_payload(ROOT)
        authorization = json.loads((ROOT / f"records/accessions/{LOT}/acquisition-authorization.json").read_text(encoding="utf-8"))["payload"]
        self.assertEqual(authorization["record_id"], payload["supersedes"])
        self.assertEqual(authorization["executing_agent"]["address"], payload["payment"]["to"])
        self.assertEqual(SIGNER, payload["payment"]["from"])

    def assert_rejected(self, mutate, expected: str) -> None:
        payload = copy.deepcopy(load_payload(ROOT))
        mutate(payload)
        issues = validate_signed_statement_amendment(payload, ROOT)
        self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_wrong_signer_is_rejected(self) -> None:
        def mutate(payload: dict) -> None:
            payload["signed_statement"]["signer_address"] = "0x" + "1" * 40

        self.assert_rejected(mutate, "signature recovers")

    def test_payment_must_match_the_retained_transaction(self) -> None:
        def mutate(payload: dict) -> None:
            payload["payment"]["value_wei"] = "600000000000000000"

        self.assert_rejected(mutate, "payment.value_wei does not match the retained transaction")

    def test_payment_must_reach_the_purchasing_wallet(self) -> None:
        def mutate(payload: dict) -> None:
            payload["payment"]["to"] = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"

        self.assert_rejected(mutate, "purchasing wallet")

    def test_payment_must_be_sent_by_the_signer(self) -> None:
        def mutate(payload: dict) -> None:
            payload["payment"]["from"] = "0x" + "2" * 40

        self.assert_rejected(mutate, "payment.from must equal signed_statement.signer_address")

    def test_funding_statement_must_be_superseded(self) -> None:
        def mutate(payload: dict) -> None:
            payload["superseded_statements"] = []

        self.assert_rejected(mutate, "/funding_basis/statement")

    def test_historical_statement_rewrite_is_rejected(self) -> None:
        root = copy_lot(self)
        self.assertEqual([], validate_signed_statement_amendment(load_payload(root), root))
        path = root / f"records/accessions/{LOT}/acquisition-authorization.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        record["payload"]["funding_basis"]["statement"] = "MadaCollects gave 0.5 ETH."
        path.write_text(json.dumps(record), encoding="utf-8")
        issues = validate_signed_statement_amendment(load_payload(root), root)
        self.assertTrue(any("superseded statement no longer matches" in issue for issue in issues), issues)

    def test_visitor_pages_must_read_true_today(self) -> None:
        root = copy_lot(self)
        payload = load_payload(root)
        revised = next(entry for entry in payload["revised_public_statements"] if entry["statement"] and "is unknown" in entry["statement"])
        page = root / revised["path"]
        page.write_text(page.read_text(encoding="utf-8").replace(revised["current_statement"], revised["statement"]), encoding="utf-8")
        issues = validate_signed_statement_amendment(payload, root)
        self.assertTrue(any("still carries the earlier statement" in issue for issue in issues), issues)
        self.assertTrue(any("must carry the current statement" in issue for issue in issues), issues)

    def test_changed_transaction_response_is_rejected(self) -> None:
        root = copy_lot(self)
        path = root / EVIDENCE / "raw/rpc/0002-gift-transaction-response.json"
        path.write_bytes(path.read_bytes().replace(b'"value":"0x6f05b59d3b20000"', b'"value":"0x6f05b59d3b20001"'))
        issues = validate_signed_statement_amendment(load_payload(root), root)
        self.assertTrue(any("must list the transaction response" in issue for issue in issues), issues)
        self.assertTrue(any("payment.value_wei does not match" in issue for issue in issues), issues)


if __name__ == "__main__":
    unittest.main()
