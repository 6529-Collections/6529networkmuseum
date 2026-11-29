"""Assembly artist batch B07: AGENT and ARTIST records and artist-practice studies."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b07 as batch  # noqa: E402
import migrate_public_entities as migration  # noqa: E402

STUDY_FIXED_HEADINGS = [
    "## In the Assembly Collection",
    "## Sources",
    "### Artist and primary sources",
    "### Critical, press and institutional sources",
    "### Ethereum records",
    "### Publication details",
]


def payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB07Tests(unittest.TestCase):
    def test_reserved_ids_and_one_agent_per_artist(self) -> None:
        self.assertEqual(len(batch.ARTISTS), 7)
        self.assertEqual(
            batch.record_ids(),
            {f"6529NM-ART-{n:04d}" for n in range(160, 167)} | {f"6529NM-AGT-{n:04d}" for n in range(160, 167)},
        )
        kinds = {artist["key"]: artist["agent_kind"] for artist in batch.ARTISTS}
        self.assertEqual(kinds.pop("yatreda"), "COLLECTIVE")
        self.assertEqual(set(kinds.values()), {"PERSON"})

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

    def test_earlier_review_scope_is_unchanged(self) -> None:
        records = migration.build_records(False, None)
        arguments = migration.infer_scoped_review_arguments(records)
        # The base graph replays whatever state main committed; this scope stays pending.
        self.assertIn("reviewed", arguments)
        self.assertEqual(arguments["scoped_review_arguments"][batch.ACTOR], {"reviewed": False, "reviewer_id": None})

    def test_scope_can_be_promoted_to_reviewed_alone(self) -> None:
        review = {
            "reviewed": True,
            "reviewer_id": "test-reviewer:b07-independent",
            "reviewed_at": "2026-12-01T00:00:00Z",
            "reviewed_commit": "a" * 40,
            "reviewed_manifest_sha256": "sha256:" + "b" * 64,
            "reviewed_manifest_keccak": "0x" + "c" * 64,
        }
        records = migration.build_records(False, None, scoped_review_arguments={batch.ACTOR: review})
        promoted = [r["payload"] for r in records.values() if r["payload"]["constructor"]["id"] == batch.ACTOR]
        self.assertEqual(len(promoted), 14)
        for item in promoted:
            self.assertEqual(item["record_status"], "reviewed")
            self.assertEqual(item["entity_status"], "published")
            self.assertEqual(item["reviewer"]["id"], review["reviewer_id"])
        others = [r["payload"] for r in records.values() if r["payload"]["constructor"]["id"] != batch.ACTOR]
        self.assertTrue(all(item["record_status"] == "review_pending" for item in others))
        with self.assertRaises(SystemExit):
            migration.main(["--check", "--review-scope", batch.ACTOR])
        with self.assertRaises(SystemExit):
            migration.main(["--reviewed", "--review-scope", "not-a-scope"])

    def test_every_study_has_the_same_structure_and_closed_notes(self) -> None:
        for artist in batch.ARTISTS:
            path = ROOT / batch.study_path(artist)
            text = path.read_text(encoding="utf-8")
            headings = [line for line in text.splitlines() if line.startswith("## ") or line.startswith("### ")]
            self.assertEqual(len(headings), 8, path.name)
            self.assertTrue(all(h.startswith("## ") for h in headings[:2]), path.name)
            self.assertEqual(len(set(headings[:2]) & set(STUDY_FIXED_HEADINGS)), 0, path.name)
            self.assertEqual(headings[2:], STUDY_FIXED_HEADINGS, path.name)
            title = text.splitlines()[0]
            self.assertTrue(title.startswith(f"# {artist['label']}: "), path.name)
            self.assertIn(f"“{title[2:]},” version 1, 29 November 2026.", text)
            cited = set(re.findall(r"\[\^(\d+)\](?!:)", text))
            defined = set(re.findall(r"^\[\^(\d+)\]:", text, flags=re.MULTILINE))
            self.assertEqual(cited, defined, path.name)
            self.assertEqual(sorted(map(int, defined)), list(range(1, len(defined) + 1)), path.name)


if __name__ == "__main__":
    unittest.main()
