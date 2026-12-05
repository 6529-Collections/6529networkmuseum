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


def copy_tree(test: unittest.TestCase, relatives: tuple[str, ...]) -> Path:
    temporary = tempfile.TemporaryDirectory(prefix="museum-signed-statement-")
    test.addCleanup(temporary.cleanup)
    root = Path(temporary.name)
    for relative in relatives:
        shutil.copytree(ROOT / relative, root / relative)
    return root


def copy_lot(test: unittest.TestCase) -> Path:
    return copy_tree(test, (f"records/accessions/{LOT}", EVIDENCE))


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


SHELBY_LOT = "6529NM.2026.004"
SHELBY_EVIDENCE = "evidence/signed-statements/shelby-purchasing-agent-statement-2026-11-29"
SHELBY_AMENDMENT = f"records/accessions/{SHELBY_LOT}/signed-statement-amendment-2026-11-29.json"
SHELBY_SIGNATURE = "0x443270c1a156b217ee9e2b0b6a0c45e7be4a29f66e09ba2aa60dd27cb81439647ce9ebfe4ef4ef5266d3759f4211fda88b2fc198091b18e8178904dedc2769841b"
SHELBY_SIGNER = "0xe84576bd68882e037d8e4df484ad9a15e2b855bc"


def load_shelby(root: Path) -> dict:
    return json.loads((root / SHELBY_AMENDMENT).read_text(encoding="utf-8"))["payload"]


class ShelbyStatementTest(unittest.TestCase):
    def test_statement_signature_recovers_the_acquisition_wallet(self) -> None:
        message = (ROOT / SHELBY_EVIDENCE / "signed-message.txt").read_bytes()
        self.assertEqual(842, len(message))
        self.assertEqual(SHELBY_SIGNER, recover_address(message, SHELBY_SIGNATURE))
        self.assertNotEqual(SHELBY_SIGNER, recover_address(message.replace(b"0.0685", b"0.0690"), SHELBY_SIGNATURE))

    def test_repository_amendment_is_valid(self) -> None:
        self.assertEqual([], validate_signed_statement_amendment(load_shelby(ROOT), ROOT))

    def test_events_are_the_events_already_recorded(self) -> None:
        payload = load_shelby(ROOT)
        authorization = json.loads((ROOT / f"records/accessions/{SHELBY_LOT}/acquisition-authorization.json").read_text(encoding="utf-8"))["payload"]
        self.assertEqual(authorization["executing_agent"]["address"], payload["signed_statement"]["signer_address"])
        events = {event["role"]: event for event in payload["agent_events"]}
        self.assertEqual(authorization["consideration"]["payment_transaction"]["transaction_hash"], events["purchase"]["transaction_hash"])
        self.assertEqual(authorization["custody_receipts"][0]["transaction_hash"], events["museum_receipt"]["transaction_hash"])
        self.assertEqual(("0.0685 ETH", "68496911687069084"), (events["remainder"]["stated_amount"], events["remainder"]["value_wei"]))
        for event in payload["agent_events"]:
            self.assertTrue(event["transaction_response_path"].startswith("evidence/xcopy-max-pain-4188-funding/"))

    def assert_rejected(self, mutate, expected: str) -> None:
        payload = copy.deepcopy(load_shelby(ROOT))
        mutate(payload)
        issues = validate_signed_statement_amendment(payload, ROOT)
        self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_signer_must_be_the_executing_agent(self) -> None:
        def mutate(payload: dict) -> None:
            payload["signed_statement"]["signer_address"] = SIGNER

        self.assert_rejected(mutate, "must be the executing agent")

    def test_recorded_purchase_must_be_bound(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"] = [event for event in payload["agent_events"] if event["role"] != "purchase"]

        self.assert_rejected(mutate, "must include the purchase recorded")

    def test_event_must_match_the_recorded_event(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"][2]["recorded_in"]["pointer"] = "/agent_purchase"

        self.assert_rejected(mutate, "differs from the event recorded")

    def test_stated_amount_must_round_from_the_exact_value(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"][2]["value_wei"] = "68600000000000000"

        self.assert_rejected(mutate, "does not round from value_wei")

    def test_receipt_must_move_the_token_to_the_museum(self) -> None:
        root = copy_tree(self, (f"records/accessions/{SHELBY_LOT}", SHELBY_EVIDENCE, "evidence/xcopy-max-pain-4188-funding", "evidence/xcopy-max-pain-4188-custody", "evidence/signed-statements/madacollects-statement-of-gift-2026-11-29"))
        self.assertEqual([], validate_signed_statement_amendment(load_shelby(root), root))
        path = root / "evidence/xcopy-max-pain-4188-funding/raw/rpc/0006-museum_receipt_transfer-receipt-response.json"
        museum = "becfa2ba5a782d11e1a0e821e8f2e30b6684178c"
        path.write_bytes(path.read_bytes().replace(museum.encode(), b"1" * 40))
        issues = validate_signed_statement_amendment(load_shelby(root), root)
        self.assertTrue(any("does not move the recorded token" in issue for issue in issues), issues)
        self.assertTrue(any("must list the agent_events[1] receipt response" in issue for issue in issues), issues)

    def test_visitor_pages_must_read_true_today(self) -> None:
        root = copy_tree(self, (f"records/accessions/{SHELBY_LOT}", SHELBY_EVIDENCE, "evidence/xcopy-max-pain-4188-funding", "evidence/xcopy-max-pain-4188-custody", "evidence/signed-statements/madacollects-statement-of-gift-2026-11-29"))
        payload = load_shelby(root)
        added = next(entry for entry in payload["revised_public_statements"] if entry["path"].endswith("community-funded-acquisition.md") and entry["statement"] is None)
        page = root / added["path"]
        page.write_text(page.read_text(encoding="utf-8").replace(added["current_statement"], ""), encoding="utf-8")
        issues = validate_signed_statement_amendment(payload, root)
        self.assertTrue(any("must carry the current statement" in issue for issue in issues), issues)


REGULARDAD_EVIDENCE = "evidence/signed-statements/regulardad-purchasing-agent-statement-2026-12-05"
REGULARDAD_AMENDMENT = f"records/accessions/{LOT}/signed-statement-amendment-2026-12-05.json"
REGULARDAD_SIGNATURE = "0x7492f56f5b1f0fdefc20782c15065875eddeb6b0a57bcdf48ba40c540e42562c10b4b40bb5b64038ae6cc757dea8495b9af070875971ba2555165bf77a4167e01c"
REGULARDAD_SIGNER = "0x7b5af6790381f932abae790e8b0d0ff50e287f8e"
PURCHASE_WALLET = "0x4616575b0fb13c2ea80b24d9236b9031fd8af8c2"


def load_regulardad(root: Path) -> dict:
    return json.loads((root / REGULARDAD_AMENDMENT).read_text(encoding="utf-8"))["payload"]


class RegularDadStatementTest(unittest.TestCase):
    """A purchasing agent's statement signed from a profile wallet, for a seller who delivered directly."""

    def test_statement_signature_recovers_the_profile_wallet(self) -> None:
        message = (ROOT / REGULARDAD_EVIDENCE / "signed-message.txt").read_bytes()
        self.assertEqual(899, len(message))
        self.assertEqual(REGULARDAD_SIGNER, recover_address(message, REGULARDAD_SIGNATURE))
        self.assertNotEqual(PURCHASE_WALLET, recover_address(message, REGULARDAD_SIGNATURE))
        self.assertIn(PURCHASE_WALLET.encode(), message)

    def test_repository_amendment_is_valid(self) -> None:
        self.assertEqual([], validate_signed_statement_amendment(load_regulardad(ROOT), ROOT))

    def test_events_are_the_payment_and_the_sellers_transfer(self) -> None:
        payload = load_regulardad(ROOT)
        authorization = json.loads((ROOT / f"records/accessions/{LOT}/acquisition-authorization.json").read_text(encoding="utf-8"))["payload"]
        self.assertEqual("seller_direct_delivery", authorization["delivery_path"])
        self.assertEqual(PURCHASE_WALLET, authorization["executing_agent"]["address"])
        self.assertEqual(PURCHASE_WALLET, payload["signed_statement"]["signer_link"]["acting_address"])
        events = {event["role"]: event for event in payload["agent_events"]}
        self.assertEqual(PURCHASE_WALLET, events["purchase"]["from"])
        self.assertEqual(authorization["custody_receipts"][0]["from"], events["museum_receipt"]["from"])
        self.assertEqual(("3.01 ETH", "3010000000000000000"), (events["purchase"]["stated_amount"], events["purchase"]["value_wei"]))

    def assert_rejected(self, mutate, expected: str) -> None:
        payload = copy.deepcopy(load_regulardad(ROOT))
        mutate(payload)
        issues = validate_signed_statement_amendment(payload, ROOT)
        self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_profile_wallet_signer_needs_a_signer_link(self) -> None:
        def mutate(payload: dict) -> None:
            del payload["signed_statement"]["signer_link"]

        self.assert_rejected(mutate, "signer_link must tie it to the agent")

    def test_signer_link_must_name_the_executing_agent(self) -> None:
        def mutate(payload: dict) -> None:
            payload["signed_statement"]["signer_link"]["acting_address"] = REGULARDAD_SIGNER

        self.assert_rejected(mutate, "acting_address must be the executing agent")

    def test_signer_link_must_be_the_signatorys_profile(self) -> None:
        def mutate(payload: dict) -> None:
            payload["signed_statement"]["signer_link"]["profile_handle"] = "Shelby"

        self.assert_rejected(mutate, "profile_handle must be the signatory")

    def test_profile_reading_must_list_the_signer(self) -> None:
        root = copy_tree(self, (f"records/accessions/{LOT}", REGULARDAD_EVIDENCE, EVIDENCE, "evidence/chromie-squiggle-6529-funding", "evidence/chromie-squiggle-6529-custody"))
        self.assertEqual([], validate_signed_statement_amendment(load_regulardad(root), root))
        path = root / REGULARDAD_EVIDENCE / "raw/api/profile-regulardad-signer-wallet-projection.json"
        path.write_text(path.read_text(encoding="utf-8").replace('"signer_wallet_in_consolidation": true', '"signer_wallet_in_consolidation": false'), encoding="utf-8", newline="\n")
        issues = validate_signed_statement_amendment(load_regulardad(root), root)
        self.assertTrue(any("must list the signer under RegularDad" in issue for issue in issues), issues)
        self.assertTrue(any("must list the profile reading with its SHA-256" in issue for issue in issues), issues)

    def test_signer_link_is_refused_when_the_agent_signed(self) -> None:
        def mutate(payload: dict) -> None:
            payload["signed_statement"]["signer_link"] = {
                "acting_address": SHELBY_SIGNER,
                "kind": "profile_wallet",
                "profile_evidence_path": f"{SHELBY_EVIDENCE}/raw/api/profile-shelby-signer-wallet-projection.json",
                "profile_handle": "Shelby",
            }

        payload = copy.deepcopy(load_shelby(ROOT))
        mutate(payload)
        issues = validate_signed_statement_amendment(payload, ROOT)
        self.assertTrue(any("signer_link applies only when the signer is not the executing agent" in issue for issue in issues), issues)

    def test_payment_must_come_from_the_executing_agent(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"][0]["from"] = REGULARDAD_SIGNER

        self.assert_rejected(mutate, "from must equal the executing agent's address")

    def test_signed_text_must_name_each_transaction(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"][0]["transaction_hash"] = "0x" + "1" * 64

        self.assert_rejected(mutate, "the signed text must name agent_events[0].transaction_hash")

    def test_custody_receipt_must_be_bound(self) -> None:
        def mutate(payload: dict) -> None:
            payload["agent_events"] = [event for event in payload["agent_events"] if event["role"] != "museum_receipt"]

        self.assert_rejected(mutate, "must include the custody receipt")


if __name__ == "__main__":
    unittest.main()
