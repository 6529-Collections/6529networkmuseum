"""Assembly artist batch B09: AGENT and ARTIST records and artist-practice studies."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_artists_b09 as batch  # noqa: E402
import migrate_public_entities as migration  # noqa: E402

# One structure for every study: two sections named for their content, then the
# same closing sections in the same order. The collections list appears only
# for an artist with a verified public holding.
def closing_headings(has_holdings: bool) -> list[str]:
    return [
        "## In the Assembly Collection",
        "## Sources",
        "### Artist and gallery sources",
        *(["### Collections and reference files"] if has_holdings else []),
        "### The works",
        "### Publication details",
    ]


HOLDING_LABEL = re.compile(r"^[^:;]+(, [^:;]+)?: .+$")


def payload(entity_id: str) -> dict:
    return json.loads((ROOT / "records" / "entities" / f"{entity_id}.json").read_text(encoding="utf-8"))["payload"]


def headings_for(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.startswith("## ") or line.startswith("### ")]


class AssemblyArtistsB09Tests(unittest.TestCase):
    def test_reserved_ids_and_one_agent_per_artist(self) -> None:
        self.assertEqual(len(batch.ARTISTS), 7)
        self.assertEqual(
            batch.record_ids(),
            {f"6529NM-ART-{n:04d}" for n in range(180, 187)} | {f"6529NM-AGT-{n:04d}" for n in range(180, 187)},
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

    def test_public_collections_follow_the_holdings_format(self) -> None:
        for artist in batch.ARTISTS:
            practice = payload(artist["art"])["profile"]["practice"]["evidence_refs"]
            holdings = [ref for ref in practice if ref.get("notes", "").startswith("Public collection holding")]
            self.assertEqual(len(holdings), len(artist["holdings"]), artist["key"])
            for ref in holdings:
                self.assertEqual(ref["evidence_class"], "D")
                self.assertRegex(ref["label"], HOLDING_LABEL)
                self.assertTrue(ref["uri"].startswith("https://"))

    def test_records_form_their_own_pending_scope(self) -> None:
        records = migration.build_records(False, None)
        ours = {relative for relative, record in records.items() if record["payload"]["constructor"]["id"] == batch.ACTOR}
        self.assertEqual(ours, {f"records/entities/{entity_id}.json" for entity_id in batch.record_ids()})
        # The public-collection amendments (#85) form their own scope as well.
        earlier = {
            relative: record
            for relative, record in records.items()
            if record["payload"]["constructor"]["id"] != migration.artist_public_collections.ACTOR
        }
        arguments = migration.infer_scoped_review_arguments(earlier)
        self.assertEqual(arguments["scoped_review_arguments"][batch.ACTOR], {"reviewed": False, "reviewer_id": None})

    def test_woodward_foundation_works_carry_their_attribution_evidence(self) -> None:
        # The three Foundation works (#11, #12, #17) name no artist; the records
        # carry the creator address read on chain and her own post of it.
        refs = payload("6529NM-AGT-0180")["profile"]["authority"]["evidence_refs"]
        uris = {ref["uri"] for ref in refs}
        self.assertIn("https://web.archive.org/web/20211015024112/https://twitter.com/amy___woodward/status/1448841338565238786", uris)
        chain = [ref for ref in refs if ref["evidence_class"] == "A"]
        self.assertTrue(any("0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7" in ref["label"] for ref in chain))

    def test_every_study_has_the_same_structure_and_closed_notes(self) -> None:
        for artist in batch.ARTISTS:
            path = ROOT / batch.study_path(artist)
            text = path.read_text(encoding="utf-8")
            headings = headings_for(text)
            self.assertTrue(all(h.startswith("## ") for h in headings[:2]), path.name)
            self.assertEqual(headings[2:], closing_headings(bool(artist["holdings"])), path.name)
            self.assertNotIn("No Getty ULAN", text, path.name)
            title = text.splitlines()[0]
            self.assertTrue(title.startswith(f"# {artist['label']}: "), path.name)
            self.assertIn(f"“{title[2:]},” version 1, 29 November 2026.", text)
            cited = set(re.findall(r"\[\^(\d+)\](?!:)", text))
            defined = set(re.findall(r"^\[\^(\d+)\]:", text, flags=re.MULTILINE))
            self.assertEqual(cited, defined, path.name)
            self.assertEqual(sorted(map(int, defined)), list(range(1, len(defined) + 1)), path.name)


if __name__ == "__main__":
    unittest.main()
