"""Public-collection holdings on existing ARTIST records and their review scope."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import artist_public_collections as collections  # noqa: E402
from migrate_public_entities import ASSEMBLY_ARTIST_BATCHES, build_records  # noqa: E402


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
        # Assembly artist batch records form their own review scope.
        assembly_constructors = {batch["constructor_id"] for batch in ASSEMBLY_ARTIST_BATCHES}
        assembly = {relative for relative, payload in payloads.items() if payload["constructor"]["id"] in assembly_constructors}
        bindings = {
            json.dumps(payload["reviewer"], sort_keys=True)
            for relative, payload in payloads.items()
            if relative not in amended and relative not in assembly
        }
        # The earlier scope shares one binding: the reviewed one, or none while
        # a later accession (such as 6529NM.2026.004) holds the graph pending.
        self.assertEqual(len(bindings), 1)
        if bindings == {"null"}:
            self.assertTrue(
                all(payload["record_status"] == "review_pending" for relative, payload in payloads.items() if relative not in amended)
            )


if __name__ == "__main__":
    unittest.main()
