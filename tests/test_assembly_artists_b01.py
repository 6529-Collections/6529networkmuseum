"""Assembly artist batch B01: AGENT and ARTIST records and artist-practice studies."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b01 as batch  # noqa: E402
import migrate_public_entities as migration  # noqa: E402

SHARED_H2 = ["## In the Assembly Collection", "## Sources"]
SOURCE_H3 = [
    "### Artist and gallery sources",
    "### Collections and reference files",
    "### The works",
    "### Publication details",
]
REQUIRED_H3 = {"### Artist and gallery sources", "### The works", "### Publication details"}
HOLDING_NOTE = "Public collection holding"


def payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB01Tests(unittest.TestCase):
    def test_reserved_ids_and_one_agent_per_artist(self) -> None:
        self.assertEqual(len(batch.ARTISTS), 7)
        self.assertEqual(
            batch.record_ids(),
            {f"6529NM-ART-{n:04d}" for n in range(100, 107)} | {f"6529NM-AGT-{n:04d}" for n in range(100, 107)},
        )
        self.assertEqual({artist["agent_kind"] for artist in batch.ARTISTS}, {"PERSON"})

    def test_records_are_a_separate_pending_scope(self) -> None:
        for artist in batch.ARTISTS:
            agent = payload(artist["agt"])
            record = payload(artist["art"])
            for item in (agent, record):
                self.assertEqual(item["constructor"]["id"], batch.ACTOR)
                self.assertEqual(item["record_status"], "review_pending")
                self.assertEqual(item["entity_status"], "review_pending")
                self.assertIsNone(item["reviewer"])
                self.assertIn(batch.DECISION_ID, item["source_record_ids"])
            self.assertEqual(agent["entity_type"], "AGENT")
            self.assertEqual(agent["profile"]["agent_kind"], artist["agent_kind"])
            self.assertEqual(record["entity_type"], "ARTIST")
            self.assertEqual(record["profile"]["authority"]["authority_record_ids"], [artist["agt"]])
            self.assertEqual(record["public_slug"], artist["slug"])
            self.assertEqual(record["profile"]["authority"]["authority_status"], agent["profile"]["authority"]["authority_status"])
            roles = [variant["variant_role"] for variant in record["profile"]["name_variants"]]
            self.assertEqual(roles.count("preferred"), 1)
            self.assertEqual(record["preferred_label"], next(v["value"] for v in record["profile"]["name_variants"] if v["variant_role"] == "preferred"))

    def test_authority_status_follows_the_batch_rule(self) -> None:
        for artist in batch.ARTISTS:
            authority_files = [
                source for source in artist["authority_sources"]
                if source[1].startswith(("https://vocab.getty.edu/page/ulan/", "https://www.wikidata.org/wiki/"))
            ]
            expected = "established" if authority_files else "provisional"
            self.assertEqual(artist["authority_status"], expected, artist["key"])

    def test_public_collections_are_class_d_practice_evidence(self) -> None:
        for artist in batch.ARTISTS:
            practice = payload(artist["art"])["profile"]["practice"]["evidence_refs"]
            holdings = [ref for ref in practice if ref.get("notes", "").startswith(HOLDING_NOTE)]
            self.assertEqual(len(holdings), len(artist["holdings"]), artist["key"])
            for ref in holdings:
                self.assertEqual(ref["evidence_class"], "D")
                self.assertNotIn("Public collection", ref["label"])
                self.assertTrue(ref["uri"].startswith("https://"))
            names = [ref["label"].removeprefix("The ").casefold() for ref in holdings]
            self.assertEqual(names, sorted(names), artist["key"])

    def test_earlier_review_scope_is_unchanged(self) -> None:
        records = migration.build_records(False, None)
        collections_actor = migration.artist_public_collections.ACTOR
        records = {relative: record for relative, record in records.items() if record["payload"]["constructor"]["id"] != collections_actor}
        arguments = migration.infer_scoped_review_arguments(records)
        # The earlier scope replays its own committed state: reviewed, or pending
        # while a later accession (such as MAX PAIN, 6529NM.2026.004) holds it.
        earlier = [
            json.loads((ROOT / relative).read_text(encoding="utf-8"))["payload"]
            for relative, record in records.items()
            if not migration.is_assembly_record(record["payload"]) and (ROOT / relative).is_file()
        ]
        self.assertEqual(arguments["reviewed"], all(item["record_status"] == "reviewed" for item in earlier))
        self.assertEqual(arguments["scoped_review_arguments"][batch.ACTOR], {"reviewed": False, "reviewer_id": None})

    def test_every_study_has_the_same_structure_and_closed_notes(self) -> None:
        for artist in batch.ARTISTS:
            path = ROOT / batch.study_path(artist)
            text = path.read_text(encoding="utf-8")
            h2 = [line for line in text.splitlines() if line.startswith("## ")]
            h3 = [line for line in text.splitlines() if line.startswith("### ")]
            # Two sections named for the artist's own practice, then the shared ones.
            self.assertEqual(len(h2), 4, path.name)
            self.assertEqual(h2[2:], SHARED_H2, path.name)
            self.assertEqual(h3, [heading for heading in SOURCE_H3 if heading in h3], path.name)
            self.assertTrue(REQUIRED_H3 <= set(h3), path.name)
            title = text.splitlines()[0]
            self.assertTrue(title.startswith(f"# {artist['label']}: "), path.name)
            self.assertIn(f"“{title[2:]},” version 1, 29 November 2026.", text)
            cited = set(re.findall(r"\[\^(\d+)\](?!:)", text))
            defined = set(re.findall(r"^\[\^(\d+)\]:", text, flags=re.MULTILINE))
            self.assertEqual(cited, defined, path.name)
            self.assertEqual(sorted(map(int, defined)), list(range(1, len(defined) + 1)), path.name)


if __name__ == "__main__":
    unittest.main()
