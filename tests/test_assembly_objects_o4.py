"""Checks for the Assembly object batch O4 records (lot 6529NM.2026.007)."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_objects_o4 as o4  # noqa: E402
from assembly_objects_o4_catalogue import WORKS  # noqa: E402

LOT = ROOT / "records" / "accessions" / "6529NM.2026.007"


def payload(relative: Path) -> dict:
    return json.loads(relative.read_text(encoding="utf-8"))["payload"]


class AssemblyObjectsO4Test(unittest.TestCase):
    def test_outputs_are_current(self) -> None:
        for relative, data in o4.outputs().items():
            with self.subTest(relative=relative):
                self.assertEqual((ROOT / relative).read_bytes(), data)

    def test_batch_is_the_forty_scheduled_tokens(self) -> None:
        sources = json.loads((ROOT / o4.PATHS["sources"]).read_text(encoding="utf-8"))
        self.assertEqual(len(WORKS), 40)
        self.assertEqual([row["schedule_number"] for row in sources["objects"]], sorted(WORKS))

    def test_chain_identity_matches_gift_acceptance_and_custody(self) -> None:
        gaa = {row["object_id"]: row for row in payload(LOT / "gift-acceptance-authorization.json")["assets"]}
        custody = {row["object_id"]: row for row in json.loads((ROOT / o4.PATHS["custody"]).read_text(encoding="utf-8"))["objects"]}
        for n in WORKS:
            oid = o4.object_id(n)
            record = payload(LOT / "objects" / f"{oid}.json")
            chain = record["chain_identity"]
            with self.subTest(object_id=oid):
                self.assertEqual(chain["caip19"], gaa[oid]["caip19"])
                self.assertEqual(chain["custody_receipt_log"], gaa[oid]["custody_receipt_log"])
                self.assertEqual(chain["custody_receipt_transaction"], custody[oid]["transaction_hash"])
                self.assertEqual(record["title_binding"]["transfer_transaction"], chain["acquisition_transaction"])

    def test_title_binding_matches_certificate(self) -> None:
        certificate = LOT / "accession-certificate.json"
        if not certificate.is_file():
            self.skipTest("accession certificate not issued")
        bindings = {row["object_id"]: row for row in payload(certificate)["title_bindings"]}
        for n in WORKS:
            oid = o4.object_id(n)
            record = payload(LOT / "objects" / f"{oid}.json")
            with self.subTest(object_id=oid):
                self.assertEqual(record["title_binding"], bindings[oid])
                self.assertEqual(record["current_state"], "accessioned")

    def test_labels_and_alt_text(self) -> None:
        for n, entry in WORKS.items():
            words = len(re.findall(r"[\w'’-]+", entry["label"].replace("*", "")))
            with self.subTest(n=n):
                self.assertGreaterEqual(words, 60)
                self.assertLessEqual(words, 200)
                self.assertTrue(entry["alt"].strip())
                text = (LOT / "public" / f"{o4.object_id(n)}.md").read_text(encoding="utf-8")
                self.assertIn(entry["label"], text)
                self.assertIn(f"**Image description:** {entry['alt']}", text)

    def test_condition_findings(self) -> None:
        sources = {row["schedule_number"]: row for row in json.loads((ROOT / o4.PATHS["sources"]).read_text(encoding="utf-8"))["objects"]}
        bourdin = sources[96]
        self.assertFalse(bourdin["declared_image"]["harvested_copy_matches"])
        self.assertTrue(bourdin["refetch"]["matches_declared_image"])
        record = payload(LOT / "objects" / "6529NM.2026.007.096.json")
        self.assertEqual(record["preservation"]["fixity_sha256"], bourdin["declared_image"]["sha256"])
        endings = sources[104]
        self.assertEqual(endings["dependencies"]["count"], 635)
        self.assertEqual(endings["gateway_check"]["http_status"], 403)
        self.assertTrue(sources[107]["metadata"]["secondary_source"])

    def test_works_and_creator_relations(self) -> None:
        for index, n in enumerate(sorted(WORKS)):
            work = payload(ROOT / "records" / "entities" / f"{o4.work_id(n)}.json")
            relation = payload(ROOT / "records" / "relations" / f"6529NM-REL-{o4.REL_FIRST + index:04d}.json")
            with self.subTest(n=n):
                self.assertEqual(work["profile"]["creator_entity_ids"], [WORKS[n]["artist_id"]])
                self.assertEqual(work["profile"]["component_references"][0]["record_id"], o4.object_id(n))
                self.assertEqual(work["record_status"], "review_pending")
                self.assertEqual(relation["relation_type"], "ARTIST_CREATES_WORK")
                self.assertEqual((relation["source_entity_id"], relation["target_entity_id"]), (WORKS[n]["artist_id"], o4.work_id(n)))


if __name__ == "__main__":
    unittest.main()
