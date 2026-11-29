"""Assembly artist batch B10: identity, attribution evidence and study structure."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b10 as b10  # noqa: E402
import migrate_public_entities as migration  # noqa: E402

STUDY_SECTIONS = [
    "## The practice and its development",
    "## Bodies of work",
    "## In the Collection",
    "## Sources",
    "### Publication details",
]
# Artists whose attribution rests on platform and website evidence rather than a
# name in the token or contract. Each needs two agreeing attribution facts.
ATTRIBUTED = {"6529NM-AGT-0193", "6529NM-AGT-0195", "6529NM-AGT-0196"}


def load(entity_id: str) -> dict:
    return json.loads((ROOT / "records/entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB10Tests(unittest.TestCase):
    def test_ids_stay_in_the_b10_block_and_0194_is_unused(self) -> None:
        numbers = {int(record_id[-4:]) for record_id in b10.CONSTRUCTED_RECORD_IDS}
        self.assertEqual(numbers, {190, 191, 192, 193, 195, 196})
        self.assertFalse((ROOT / "records/entities/6529NM-ART-0194.json").exists())
        self.assertFalse((ROOT / "records/entities/6529NM-AGT-0194.json").exists())
        self.assertIn(b10, migration.ASSEMBLY_ARTIST_MODULES)

    def test_records_are_pending_and_linked(self) -> None:
        for artist in b10.ARTISTS:
            agent, record = load(artist["agt"]), load(artist["art"])
            for payload in (agent, record):
                self.assertEqual(payload["record_status"], "review_pending")
                self.assertIsNone(payload["reviewer"])
                self.assertEqual(payload["constructor"]["id"], b10.ACTOR)
            self.assertEqual(agent["profile"]["agent_kind"], "PERSON")
            self.assertEqual(record["profile"]["authority"]["authority_record_ids"], [artist["agt"]])
            self.assertEqual(record["public_slug"], artist["slug"])
            self.assertEqual(record["profile"]["name_variants"][0]["variant_role"], "preferred")

    def test_attributed_works_carry_two_agreeing_facts(self) -> None:
        for agent_id in ATTRIBUTED:
            notes = [ref.get("notes", "") for ref in load(agent_id)["profile"]["authority"]["evidence_refs"]]
            self.assertTrue(any(note.startswith("Attribution fact 1:") for note in notes), agent_id)
            self.assertTrue(any(note.startswith("Attribution fact 2:") for note in notes), agent_id)

    def test_every_study_has_the_same_sections(self) -> None:
        for path in b10.PUBLIC_DOCUMENTS:
            text = (ROOT / path).read_text(encoding="utf-8")
            headings = [line for line in text.splitlines() if re.match(r"^#{2,3} (The practice|Bodies|In the Collection|Sources$|Publication details)", line)]
            self.assertEqual(headings, STUDY_SECTIONS, path)
            self.assertTrue(text.startswith("# "), path)
            self.assertIn("Research cutoff: 29 November 2026.", text)


if __name__ == "__main__":
    unittest.main()
