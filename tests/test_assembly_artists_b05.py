"""Assembly artist batch B05: record shape, review scope and study structure."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b05 as b05  # noqa: E402

# Every study has the same sections in the same order; the first two
# section headings are written for each artist.
STUDY_FIXED_TAIL = [
    "## In the Collection",
    "## Sources",
    "### Primary sources",
    "### Institutions",
    "### Interviews and criticism",
    "### Ethereum records",
    "### Publication details",
]
HOLDING_LABEL = re.compile(r"^[^:;]+(?:: .+)?$")


def load_payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


class AssemblyArtistsB05Tests(unittest.TestCase):
    def test_seven_artists_use_their_reserved_identifiers(self) -> None:
        self.assertEqual(len(b05.ARTISTS), 7)
        self.assertEqual(
            sorted(item["agent"] for item in b05.ARTISTS),
            [f"6529NM-AGT-{index:04d}" for index in range(140, 147)],
        )
        self.assertEqual(
            sorted(item["artist"] for item in b05.ARTISTS),
            [f"6529NM-ART-{index:04d}" for index in range(140, 147)],
        )
        self.assertEqual(len(b05.CONSTRUCTED_RECORD_IDS), 14)

    def test_records_are_a_review_pending_addition(self) -> None:
        for entity_id in sorted(b05.CONSTRUCTED_RECORD_IDS):
            payload = load_payload(entity_id)
            self.assertEqual(payload["record_status"], "review_pending", entity_id)
            self.assertEqual(payload["review_status"], "pending_independent_review", entity_id)
            self.assertIsNone(payload["reviewer"], entity_id)
            self.assertEqual(payload["constructor"]["id"], b05.ACTOR, entity_id)
            self.assertEqual(payload["created_at"], b05.CONSTRUCTED_AT, entity_id)

    def test_agent_and_artist_profiles_are_paired(self) -> None:
        for item in b05.ARTISTS:
            agent = load_payload(item["agent"])
            artist = load_payload(item["artist"])
            self.assertEqual(agent["entity_type"], "AGENT")
            self.assertEqual(agent["profile"]["agent_kind"], "PERSON")
            self.assertEqual(agent["page_exposure"], "relational_only")
            self.assertEqual(artist["entity_type"], "ARTIST")
            self.assertEqual(artist["public_slug"], item["key"])
            self.assertEqual(artist["canonical_route"], f"/museum/network/artists/{item['key']}")
            self.assertEqual(artist["profile"]["authority"]["authority_record_ids"], [item["agent"]])
            self.assertEqual(agent["preferred_label"], artist["preferred_label"])
            preferred = [variant for variant in agent["profile"]["name_variants"] if variant["variant_role"] == "preferred"]
            self.assertEqual([variant["value"] for variant in preferred], [item["label"]])
            agent_variants = agent["profile"]["name_variants"]
            for variant in artist["profile"]["name_variants"]:
                self.assertIn(variant, agent_variants)

    def test_study_evidence_is_bound_to_the_study_bytes(self) -> None:
        for item in b05.ARTISTS:
            artist = load_payload(item["artist"])
            path = b05.study_path(item)
            digest = "sha256:" + hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
            study_refs = [ref for ref in artist["profile"]["practice"]["evidence_refs"] if ref["evidence_class"] == "E"]
            self.assertEqual(len(study_refs), 1, item["key"])
            self.assertTrue(study_refs[0]["uri"].endswith(path))
            self.assertEqual(study_refs[0]["sha256"], digest, item["key"])

    def test_public_collections_follow_the_holding_rule(self) -> None:
        for item in b05.ARTISTS:
            artist = load_payload(item["artist"])
            holdings = [ref for ref in artist["profile"]["practice"]["evidence_refs"] if ref["evidence_class"] == "D"]
            self.assertEqual(len(holdings), len(item["holdings"]), item["key"])
            institutions = [ref["label"].split(":")[0] for ref in holdings]
            self.assertEqual(institutions, sorted(institutions, key=lambda name: name.removeprefix("The ")), item["key"])
            for ref in holdings:
                # The label is the visitor's line; the holder's number and the
                # kind of page stay in the note for the Record layer.
                self.assertRegex(ref["label"], HOLDING_LABEL)
                self.assertNotIn("Public collection", ref["label"])
                self.assertNotIn("page", ref["label"])
                self.assertTrue(ref["notes"].startswith("Public collection holding; "))
                self.assertTrue(ref["uri"].startswith("https://"))

    def test_wikidata_links_state_the_confirming_fact(self) -> None:
        for item in b05.ARTISTS:
            for ref in item["authority_links"]:
                self.assertIn("notes", ref)
                self.assertIn("ULAN", ref["notes"])
                if "wikidata.org" in ref["uri"]:
                    self.assertRegex(ref["uri"], r"^https://www\.wikidata\.org/wiki/Q\d+$")
                    self.assertTrue(ref["notes"].startswith(("Matched by", "Label ")), item["key"])

    def test_every_study_has_the_same_structure(self) -> None:
        for item in b05.ARTISTS:
            text = (ROOT / b05.study_path(item)).read_text(encoding="utf-8")
            headings = [line for line in text.splitlines() if line.startswith("## ") or line.startswith("### ")]
            self.assertEqual(len(headings), 2 + len(STUDY_FIXED_TAIL), item["key"])
            self.assertTrue(all(heading.startswith("## ") for heading in headings[:2]), item["key"])
            self.assertEqual(headings[2:], STUDY_FIXED_TAIL, item["key"])
            self.assertTrue(text.startswith(f"# {item['label']}: "), item["key"])
            self.assertIn("Suggested citation: 6529 Network Museum,", text)
            notes = set(re.findall(r"\[\^(\d+)\]:", text))
            calls = set(re.findall(r"\[\^(\d+)\](?!:)", text))
            self.assertTrue(notes, item["key"])
            self.assertEqual(calls, notes, item["key"])


if __name__ == "__main__":
    unittest.main()
