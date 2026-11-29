"""Assembly lot 6529NM.2026.007, artist batch B06: records and studies."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from assembly_artists.b06 import BATCH  # noqa: E402

STUDY_SECTIONS = [
    "## In the Assembly gift",
    "## Sources",
    "### Publication details",
]
HUGOFAZ = "6529NM-AGT-0003"


def payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB06Tests(unittest.TestCase):
    def test_batch_uses_its_reserved_identifiers(self) -> None:
        artists = BATCH["artists"]
        self.assertEqual([row["artist_id"] for row in artists], [f"6529NM-ART-{n:04d}" for n in range(150, 158)])
        self.assertEqual([row["agent_id"] for row in artists], [f"6529NM-AGT-{n:04d}" for n in range(150, 158)])
        self.assertEqual(set(BATCH["amendments"]), {HUGOFAZ})

    def test_each_artist_has_agent_artist_and_study(self) -> None:
        for row in BATCH["artists"]:
            with self.subTest(artist=row["name"]):
                agent = payload(row["agent_id"])
                artist = payload(row["artist_id"])
                self.assertEqual(agent["entity_type"], "AGENT")
                self.assertEqual(agent["profile"]["agent_kind"], "PERSON")
                self.assertEqual(artist["entity_type"], "ARTIST")
                self.assertEqual(artist["preferred_label"], row["name"])
                self.assertEqual(artist["public_slug"], row["key"])
                self.assertEqual(artist["canonical_route"], f"/museum/network/artists/{row['key']}")
                self.assertEqual(artist["profile"]["authority"]["authority_record_ids"], [row["agent_id"]])
                self.assertEqual(artist["profile"]["authority"]["authority_status"], agent["profile"]["authority"]["authority_status"])
                study = ROOT / row["study"]
                self.assertTrue(study.is_file())
                text = study.read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"# {row['name']}: "))
                self.assertEqual(sum(line.startswith("## ") for line in text.splitlines()), 4)
                positions = [text.find(section) for section in STUDY_SECTIONS]
                self.assertNotIn(-1, positions)
                self.assertEqual(positions, sorted(positions))
                self.assertIn(row["study"], json.dumps(artist["profile"]["practice"]["evidence_refs"]))

    def test_identity_inventory_carries_the_batch_rows(self) -> None:
        inventory = json.loads((ROOT / "schemas" / "public-entity-identity-inventory.json").read_text(encoding="utf-8"))
        for row in BATCH["artists"]:
            source_key = f"{BATCH['lot']}:artist:{row['key']}"
            self.assertIn({"source_key": source_key, "entity_id": row["agent_id"]}, inventory["identity_bindings"]["AGENT"])
            self.assertIn({"source_key": source_key, "entity_id": row["artist_id"]}, inventory["identity_bindings"]["ARTIST"])
            self.assertIn(
                {
                    "entity_id": row["artist_id"],
                    "entity_type": "ARTIST",
                    "preferred_label": row["name"],
                    "public_slug": row["key"],
                    "canonical_route": f"/museum/network/artists/{row['key']}",
                },
                inventory["public_slug_inventory"],
            )

    def test_public_collection_holdings_follow_the_shared_form(self) -> None:
        expected = {"6529NM-ART-0150": 4, "6529NM-ART-0154": 2}
        for row in BATCH["artists"]:
            refs = payload(row["artist_id"])["profile"]["practice"]["evidence_refs"]
            holdings = [ref for ref in refs if str(ref.get("notes", "")).startswith("Public collection holding")]
            self.assertEqual(len(holdings), expected.get(row["artist_id"], 0), row["name"])
            self.assertTrue(all(ref["evidence_class"] == "D" for ref in holdings))
            names = [ref["label"].split(":", 1)[0].removeprefix("The ").casefold() for ref in holdings]
            self.assertEqual(names, sorted(names))

    def test_hugofaz_amendment_records_the_carousel_submission(self) -> None:
        agent = payload(HUGOFAZ)
        self.assertEqual(agent["record_version"], "1.1.0")
        self.assertIn("Carousel Curated slide submitter", agent["profile"]["role_contexts"])
        self.assertIn("submitting artist label", agent["profile"]["role_contexts"])
        self.assertIn("Hugo Faz", [variant["value"] for variant in agent["profile"]["name_variants"]])
        self.assertIn(BATCH["lot"], agent["source_record_ids"])
        uris = [ref["uri"] for ref in agent["evidence_refs"]]
        self.assertIn("https://github.com/6529-Collections/6529networkmuseum/blob/3926d78faacf67a62b8d9b48e15d26c43b52eae9/records/entities/6529NM-AGT-0003.json", uris)


if __name__ == "__main__":
    unittest.main()
