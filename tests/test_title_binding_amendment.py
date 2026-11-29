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

from eip191 import N, SignatureError, personal_sign_digest, recover_address  # noqa: E402
from validate import validate_title_binding_amendment  # noqa: E402

EVIDENCE = ROOT / "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29"
MESSAGE = EVIDENCE / "signed-message.txt"
SIGNATURE = "0x3fea64391edf248167dfcef070ba9cec302b096b5954e678d1db2371013f919e5a760d540de1153a937b7be50f1c4f151d12a4c781e65a7ff09e64de8802695a1c"
SIGNER = "0x6daa633c23615a29471deafae351727867e7dad1"
LOTS = ("6529NM.2026.001", "6529NM.2026.002", "6529NM.2026.003")


def amendment_path(root: Path, lot_id: str) -> Path:
    return root / "records/accessions" / lot_id / "title-binding-amendment-2026-11-29.json"


def load_payload(root: Path, lot_id: str) -> dict:
    return json.loads(amendment_path(root, lot_id).read_text(encoding="utf-8"))["payload"]


class Eip191RecoveryTest(unittest.TestCase):
    def test_deed_signature_recovers_the_donor_address(self) -> None:
        message = MESSAGE.read_bytes()
        self.assertEqual(
            "c8dcc37aea4e790acc9a179165cf096f779cb6a8866932d5d843bd6e68a26cc3",
            personal_sign_digest(message).hex(),
        )
        self.assertEqual(SIGNER, recover_address(message, SIGNATURE))

    def test_changed_message_recovers_another_address(self) -> None:
        message = MESSAGE.read_bytes()
        self.assertNotEqual(SIGNER, recover_address(message + b"\n", SIGNATURE))
        self.assertNotEqual(SIGNER, recover_address(message.replace(b"outright", b"in part"), SIGNATURE))

    def test_malformed_and_high_s_signatures_are_rejected(self) -> None:
        message = MESSAGE.read_bytes()
        raw = bytearray.fromhex(SIGNATURE[2:])
        high_s = (N - int.from_bytes(raw[32:64], "big")).to_bytes(32, "big")
        high_s_signature = "0x" + (bytes(raw[:32]) + high_s + bytes([raw[64] ^ 1])).hex()
        for signature in (SIGNATURE[:-2], SIGNATURE.upper(), SIGNATURE[:-2] + "1d", high_s_signature):
            with self.subTest(signature=signature[-6:]), self.assertRaises(SignatureError):
                recover_address(message, signature)


class TitleBindingAmendmentTest(unittest.TestCase):
    def test_repository_amendments_are_valid(self) -> None:
        for lot_id in LOTS:
            with self.subTest(lot_id=lot_id):
                self.assertEqual([], validate_title_binding_amendment(load_payload(ROOT, lot_id), ROOT))

    def test_amendments_restate_every_binding_without_changing_it(self) -> None:
        for lot_id in LOTS:
            with self.subTest(lot_id=lot_id):
                payload = load_payload(ROOT, lot_id)
                certificate = json.loads(
                    (ROOT / "records/accessions" / lot_id / "accession-certificate.json").read_text(encoding="utf-8")
                )["payload"]
                self.assertEqual(certificate["record_id"], payload["supersedes"])
                # prior_payload_sha256 records the certificate as amended. A later
                # review reseal changes the certificate's hash, not its statements.
                self.assertRegex(payload["prior_payload_sha256"], r"^sha256:[0-9a-f]{64}$")
                self.assertEqual(
                    {binding["object_id"]: binding["bound_at"] for binding in certificate["title_bindings"]},
                    {row["object_id"]: row["bound_at"] for row in payload["title_bindings"]},
                )
                self.assertTrue(all(binding["status"] == "executed" for binding in certificate["title_bindings"]))

    def assert_rejected(self, lot_id: str, mutate, expected: str) -> None:
        payload = copy.deepcopy(load_payload(ROOT, lot_id))
        mutate(payload)
        issues = validate_title_binding_amendment(payload, ROOT)
        self.assertTrue(any(expected in issue for issue in issues), issues)

    def test_wrong_signer_is_rejected(self) -> None:
        def mutate(payload: dict) -> None:
            payload["title_instrument"]["signer_address"] = "0x" + "1" * 40

        self.assert_rejected("6529NM.2026.003", mutate, "signature recovers")

    def test_changed_message_digest_is_rejected(self) -> None:
        def mutate(payload: dict) -> None:
            payload["title_instrument"]["message_sha256"] = "sha256:" + "0" * 64

        self.assert_rejected("6529NM.2026.002", mutate, "does not match the retained message bytes")

    def test_lot_statement_must_be_a_signed_line(self) -> None:
        def mutate(payload: dict) -> None:
            payload["title_instrument"]["lot_statement"] = "6529NM.2026.001 - 8 works by Casey Reas."

        self.assert_rejected("6529NM.2026.001", mutate, "must be the signed line")

    def test_binding_cannot_be_redated(self) -> None:
        def mutate(payload: dict) -> None:
            payload["title_bindings"][0]["bound_at"] = "2026-11-29T00:00:00Z"

        self.assert_rejected("6529NM.2026.001", mutate, "bound_at must equal the executed binding")

    def test_every_binding_must_be_restated(self) -> None:
        def mutate(payload: dict) -> None:
            payload["title_bindings"].pop()

        self.assert_rejected("6529NM.2026.002", mutate, "must restate exactly one binding")

    def test_every_title_basis_statement_must_be_superseded(self) -> None:
        def mutate(payload: dict) -> None:
            payload["superseded_statements"] = [
                entry for entry in payload["superseded_statements"] if entry["pointer"] != "/source/title_basis"
            ]

        self.assert_rejected("6529NM.2026.003", mutate, "/source/title_basis")

    def test_historical_statement_rewrite_is_rejected(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="museum-title-amendment-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for relative in ("records/accessions/6529NM.2026.001", "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29"):
            shutil.copytree(ROOT / relative, root / relative)
        self.assertEqual([], validate_title_binding_amendment(load_payload(root, "6529NM.2026.001"), root))

        certificate_path = root / "records/accessions/6529NM.2026.001/accession-certificate.json"
        certificate = json.loads(certificate_path.read_text(encoding="utf-8"))
        certificate["payload"]["title_bindings"][0]["basis"] = "Donor-signed deed."
        certificate_path.write_text(json.dumps(certificate), encoding="utf-8")
        diligence_path = root / "records/accessions/6529NM.2026.001/post-accession-diligence.json"
        diligence = json.loads(diligence_path.read_text(encoding="utf-8"))
        diligence["title_and_authority"]["signed_deed_boundary"] = "A donor-signed deed exists."
        diligence_path.write_text(json.dumps(diligence), encoding="utf-8")
        issues = validate_title_binding_amendment(load_payload(root, "6529NM.2026.001"), root)
        self.assertTrue(any("superseded statement no longer matches" in issue for issue in issues), issues)
        self.assertTrue(any("preserved statement no longer matches" in issue for issue in issues), issues)

    def test_visitor_pages_must_read_true_today(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="museum-title-amendment-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for relative in ("records/accessions/6529NM.2026.001", "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29"):
            shutil.copytree(ROOT / relative, root / relative)
        payload = load_payload(root, "6529NM.2026.001")
        revised = next(
            entry
            for entry in payload["revised_public_statements"]
            if entry["path"].endswith("custody-title-and-compliance-diligence.md") and entry["statement"]
            and entry["statement"].startswith("No donor-signed deed")
        )
        page = root / revised["path"]
        page.write_text(
            page.read_text(encoding="utf-8").replace(revised["current_statement"], revised["statement"]),
            encoding="utf-8",
        )
        entry_page = root / "records/accessions/6529NM.2026.001/public/6529NM.2026.001.01.md"
        entry_page.write_text(
            entry_page.read_text(encoding="utf-8").replace("- **Provenance:** Gift of punk6529, 2026; deed of gift signed 29 November 2026\n", ""),
            encoding="utf-8",
        )
        issues = validate_title_binding_amendment(payload, root)
        self.assertTrue(any("still carries the earlier statement" in issue for issue in issues), issues)
        self.assertTrue(
            any("6529NM.2026.001.01.md must carry the current statement" in issue for issue in issues), issues
        )


if __name__ == "__main__":
    unittest.main()
