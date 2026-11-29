"""Public-collection holdings on existing ARTIST records and their review scope."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import artist_public_collections as collections  # noqa: E402
import assembly_artists_b02  # noqa: E402
from migrate_public_entities import build_records, is_assembly_record  # noqa: E402


def committed_payloads() -> dict[str, dict]:
    payloads = {}
    for directory in ("entities", "relations"):
        for path in sorted((ROOT / "records" / directory).glob("*.json")):
            payloads[f"records/{directory}/{path.name}"] = json.loads(path.read_text(encoding="utf-8"))["payload"]
    return payloads


class ArtistPublicCollectionsTests(unittest.TestCase):
    def test_each_holding_is_class_d_practice_evidence_on_its_artist(self) -> None:
        records = build_records()
        for entity_id, holdings in collections.HOLDINGS.items():
            payload = records[f"records/entities/{entity_id}.json"]["payload"]
            self.assertEqual(payload["entity_type"], "ARTIST")
            self.assertEqual(payload["profile"]["practice"]["summary"], collections.SUMMARIES[entity_id])
            refs = [ref for ref in payload["profile"]["practice"]["evidence_refs"] if ref.get("notes", "").startswith(collections.NOTE_PREFIX)]
            self.assertEqual([ref["uri"] for ref in refs], [item["url"] for item in holdings])
            self.assertEqual(holdings, sorted(holdings, key=collections.sort_key))
            for ref, item in zip(refs, holdings):
                self.assertEqual(ref["evidence_class"], "D")
                self.assertTrue(ref["label"].startswith(item["institution"]))
                self.assertNotIn("Public collection", ref["label"])
                if item["title"]:
                    self.assertTrue(ref["label"].endswith(f": {item['title']}"))
                self.assertTrue(item["url"].startswith("https://"))
                self.assertLess(item["observed_at"], collections.CONSTRUCTED_AT)
            self.assertEqual(len({item["institution"] for item in holdings}), len(holdings))
            elsewhere = [
                *payload["evidence_refs"],
                *payload["status_observation"]["evidence_refs"],
                *payload["profile"]["authority"]["evidence_refs"],
                *(ref for variant in payload["profile"]["name_variants"] for ref in variant["evidence_refs"]),
            ]
            self.assertFalse([ref for ref in elsewhere if ref.get("notes", "").startswith(collections.NOTE_PREFIX)])

    def test_only_amended_artists_leave_the_earlier_review_binding(self) -> None:
        payloads = committed_payloads()
        amended = {relative for relative, payload in payloads.items() if payload["constructor"]["id"] == collections.ACTOR}
        self.assertEqual(amended, {f"records/entities/{entity_id}.json" for entity_id in collections.HOLDINGS})
        for relative in amended:
            self.assertEqual(payloads[relative]["record_status"], "review_pending")
            self.assertEqual(payloads[relative]["record_version"], collections.RECORD_VERSION)
            self.assertIsNone(payloads[relative]["reviewer"])
        # The Assembly Collection modules (migrate_public_entities.ASSEMBLY_MODULES)
        # form review-pending scopes of their own, and the Salgado projection is a
        # separate construction pending its own review; every earlier record keeps
        # one binding.
        import salgado_public_entities

        assembly = {relative for relative, payload in payloads.items() if is_assembly_record(payload)}
        for relative in assembly:
            self.assertEqual(payloads[relative]["record_status"], "review_pending")
            self.assertIsNone(payloads[relative]["reviewer"])
        bindings = {
            json.dumps(payload["reviewer"], sort_keys=True)
            for relative, payload in payloads.items()
            if relative not in amended and relative not in assembly
            and Path(relative).stem not in salgado_public_entities.CONSTRUCTED_RECORD_IDS
        }
        # The earlier scope shares one binding: the reviewed one, or none while
        # a later accession (such as 6529NM.2026.004) holds the graph pending.
        self.assertEqual(len(bindings), 1)
        if bindings == {"null"}:
            self.assertTrue(
                all(payload["record_status"] == "review_pending" for relative, payload in payloads.items() if relative not in amended)
            )

    def test_assembly_b02_holdings_use_the_same_format(self) -> None:
        payloads = committed_payloads()
        artists = {
            payload["public_slug"]: payload
            for payload in payloads.values()
            if payload.get("entity_type") == "ARTIST" and payload["constructor"]["id"] == assembly_artists_b02.ACTOR
        }
        self.assertEqual(len(artists), len(assembly_artists_b02.ARTISTS))
        for slug, payload in artists.items():
            holdings = assembly_artists_b02.HOLDINGS.get(slug, [])
            self.assertEqual(holdings, sorted(holdings, key=collections.sort_key))
            refs = [ref for ref in payload["profile"]["practice"]["evidence_refs"] if ref.get("notes", "").startswith(collections.NOTE_PREFIX)]
            self.assertEqual(refs, [collections.holding_evidence(item) for item in holdings])
            for ref in refs:
                self.assertEqual(ref["evidence_class"], "D")
                self.assertNotIn("Public collection", ref["label"])


if __name__ == "__main__":
    unittest.main()
