"""Assembly lot 6529NM.2026.007, artist batch B06: records and studies."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b06 as batch  # noqa: E402

STUDY_SECTIONS = [
    "## Practice and development",
    "## Bodies of work",
    "## In the Assembly gift",
    "## Sources",
    "### Publication details",
]


def payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB06Tests(unittest.TestCase):
    def test_batch_uses_its_reserved_identifiers(self) -> None:
        self.assertEqual([row["artist_id"] for row in batch.ARTISTS], [f"6529NM-ART-{n:04d}" for n in range(150, 157)])
        self.assertEqual([row["agent_id"] for row in batch.ARTISTS], [f"6529NM-AGT-{n:04d}" for n in range(150, 157)])

    def test_each_artist_has_agent_artist_and_study(self) -> None:
        for row in batch.ARTISTS:
            with self.subTest(artist=row["label"]):
                agent = payload(row["agent_id"])
                artist = payload(row["artist_id"])
                self.assertEqual(agent["entity_type"], "AGENT")
                self.assertEqual(agent["profile"]["agent_kind"], "PERSON")
                self.assertEqual(artist["entity_type"], "ARTIST")
                self.assertEqual(artist["preferred_label"], row["label"])
                self.assertEqual(artist["public_slug"], row["key"])
                self.assertEqual(artist["canonical_route"], f"/museum/network/artists/{row['key']}")
                self.assertEqual(artist["profile"]["authority"]["authority_record_ids"], [row["agent_id"]])
                self.assertEqual(artist["profile"]["authority"]["authority_status"], agent["profile"]["authority"]["authority_status"])
                study = ROOT / batch.study_path(row["key"])
                self.assertTrue(study.is_file())
                text = study.read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"# {row['label']}: "))
                positions = [text.find(section) for section in STUDY_SECTIONS]
                self.assertNotIn(-1, positions)
                self.assertEqual(positions, sorted(positions))
                study_uri = f"{batch.STUDY_ROOT}/{row['key']}-artist-practice.md"
                self.assertIn(study_uri, json.dumps(artist["profile"]["practice"]["evidence_refs"]))

    def test_identity_inventory_carries_the_batch_rows(self) -> None:
        inventory = json.loads((ROOT / "schemas" / "public-entity-identity-inventory.json").read_text(encoding="utf-8"))
        rows = batch.identity_rows()
        for entity_type in ("AGENT", "ARTIST"):
            for row in rows[entity_type]:
                self.assertIn(row, inventory["identity_bindings"][entity_type])
        for row in rows["public_slug_inventory"]:
            self.assertIn(row, inventory["public_slug_inventory"])

    def test_hugofaz_amendment_records_the_carousel_submission(self) -> None:
        agent = payload(batch.HUGOFAZ_AGENT)
        self.assertEqual(agent["record_version"], "1.1.0")
        self.assertIn("Carousel Curated slide submitter", agent["profile"]["role_contexts"])
        self.assertIn("submitting artist label", agent["profile"]["role_contexts"])
        self.assertIn("Hugo Faz", [variant["value"] for variant in agent["profile"]["name_variants"]])
        uris = [ref["uri"] for ref in agent["evidence_refs"]]
        self.assertIn(f"https://github.com/6529-Collections/6529networkmuseum/blob/{batch.HUGOFAZ_SUPERSEDED_COMMIT}/records/entities/6529NM-AGT-0003.json", uris)


if __name__ == "__main__":
    unittest.main()
