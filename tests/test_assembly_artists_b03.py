"""Batch B03 artists of The Assembly Collection: records, studies and replay."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b03 as b03  # noqa: E402
import migrate_public_entities as migration  # noqa: E402

STUDY_HEADINGS = [
    "## Formation",
    "## The practice",
    "## Bodies of work",
    "## The works in the gift",
    "## Notes",
    "## Sources",
    "### Authority files",
    "### Publication details",
]


class AssemblyArtistsB03Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.records = migration.build_records()
        cls.payloads = {
            record["payload"]["entity_id"]: record["payload"]
            for record in cls.records.values()
            if record["payload"].get("record_type") == "PUBLIC_ENTITY"
        }

    def test_fourteen_records_with_reserved_ids(self) -> None:
        expected = {f"6529NM-AGT-{n:04d}" for n in range(120, 127)} | {f"6529NM-ART-{n:04d}" for n in range(120, 127)}
        self.assertEqual(set(b03.CONSTRUCTED_RECORD_IDS), expected)
        for record_id in expected:
            self.assertIn(record_id, self.payloads)
            self.assertTrue((ROOT / "records/entities" / f"{record_id}.json").is_file())

    def test_agent_and_artist_profiles(self) -> None:
        for row in b03.ARTISTS:
            with self.subTest(artist=row["name"]):
                agent = self.payloads[row["agent"]]
                artist = self.payloads[row["artist"]]
                self.assertEqual(agent["entity_type"], "AGENT")
                self.assertEqual(agent["profile"]["agent_kind"], "PERSON")
                self.assertIsNone(agent["public_slug"])
                self.assertEqual(artist["entity_type"], "ARTIST")
                self.assertEqual(artist["preferred_label"], row["name"])
                self.assertEqual(artist["public_slug"], row["key"])
                self.assertEqual(artist["canonical_route"], f"/museum/network/artists/{row['key']}")
                self.assertEqual(artist["profile"]["authority"]["authority_record_ids"], [row["agent"]])
                self.assertEqual(artist["profile"]["authority"]["authority_status"], row["authority_status"])
                preferred = [v for v in artist["profile"]["name_variants"] if v["variant_role"] == "preferred"]
                self.assertEqual([v["value"] for v in preferred], [row["name"]])
                study_uri = migration.GITHUB + f"{b03.STUDY_ROOT}/{row['study']}"
                self.assertIn(study_uri, [ref["uri"] for ref in artist["profile"]["practice"]["evidence_refs"]])

    def test_records_stay_review_pending(self) -> None:
        for record_id in b03.CONSTRUCTED_RECORD_IDS:
            payload = self.payloads[record_id]
            self.assertEqual(payload["record_status"], "review_pending")
            self.assertEqual(payload["entity_status"], "review_pending")
            self.assertIsNone(payload["reviewer"])
            self.assertEqual(payload["constructor"]["id"], b03.CONSTRUCTOR_ID)

    def test_replay_keeps_the_addition_pending(self) -> None:
        arguments = migration.infer_existing_review_arguments(self.records)
        self.assertNotIn("assembly_artists_b03", arguments.get("reviewed_additions", frozenset()))

    def test_studies_share_one_structure(self) -> None:
        for row in b03.ARTISTS:
            with self.subTest(study=row["study"]):
                text = (ROOT / b03.STUDY_ROOT / row["study"]).read_text(encoding="utf-8")
                self.assertTrue(text.startswith(f"# {row['name']}: "))
                headings = [
                    "## The works in the gift" if line == "## The work in the gift" else line
                    for line in text.splitlines()
                    if re.match(r"^#{2,3} ", line)
                ]
                positions = [headings.index(heading) for heading in STUDY_HEADINGS]
                self.assertEqual(positions, sorted(positions))
                self.assertIn("Research cutoff: 29 November 2026.", text)
                self.assertIn("gift of punk6529", text)
                cited = set(re.findall(r"\[\^(\d+)\](?!:)", text))
                defined = set(re.findall(r"^\[\^(\d+)\]:", text, flags=re.MULTILINE))
                self.assertEqual(cited, defined)


if __name__ == "__main__":
    unittest.main()
