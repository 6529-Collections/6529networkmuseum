"""Public Work entities and relations for Assembly batch O1 (6529NM.2026.007.108-.159).

Called from ``migrate_public_entities.build_records``.  For each of the 52 works on the OpenSea Shared
Storefront it adds the WORK entity and its relations: ARTIST_CREATES_WORK from the artist, and
PROJECT_CONTEXTUALIZES_WORK from the series where the work belongs to one.  ACCESSION_ADMITS_WORK waits for the accession certificate: the validator admits it only from a complete
accession to an accessioned Work.  Relation IDs 1500-1551 are held for it.

Work identities are fixed by the lot shell's naming: schedule item NNN is ``6529NM-W-(0099+NNN)``, and its
lifecycle observation is ``6529NM-W-OBS-(0099+NNN)``.  Relation IDs come from the batch's block: ARTIST_CREATES_WORK 1552-1603, PROJECT_CONTEXTUALIZES_WORK from 1604.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable

import assembly_objects_o1_catalogue as catalogue

LOT = "6529NM.2026.007"
LOT_DIR = f"records/accessions/{LOT}"
GAA = f"{LOT}.GAA-01"
WAVE_OBSERVATION = "6529NM-WAVE-OBS-2026-11-29-004"
PROPOSAL = "6529NM-PG-2026-004"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
INSTITUTION = "6529NM-I-0001"
CONSTRUCTOR = "claude-task:assembly-objects-o1-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T15:30:00Z"
NUMBERS = range(108, 160)
SERIES = {
    "PRJ-0205": "6529NM-PRJ-0205",
    "PRJ-0207": "6529NM-PRJ-0207",
    "PRJ-0211": "6529NM-PRJ-0211",
    "PRJ-0212": "6529NM-PRJ-0212",
}
STOREFRONT_SUMMARY = "evidence/assembly-collection-opensea-storefront/summary.json"


def work_id(number: int) -> str:
    return f"6529NM-W-{99 + number:04d}"


def observation_id(number: int) -> str:
    return f"6529NM-W-OBS-{99 + number:04d}"


def add_records(m: Any, records: dict[str, dict[str, Any]], relation_indexes: dict[str, str], used_relation_keys: set[str], finish: Callable[[dict[str, Any], str], dict[str, Any]]) -> None:
    """Append the O1 Works and their relations."""

    import build_assembly_objects_o1 as builder

    gaa = m.load_json(m.ROOT / LOT_DIR / "gift-acceptance-authorization.json")["payload"]
    accepted_at = gaa["formal_acceptance_date"]
    storefront = m.load_json(m.ROOT / STOREFRONT_SUMMARY)
    storefront_at = storefront["observed_at"]
    works = {work["n"]: work for work in catalogue.WORKS}

    def ev(label: str, path: str, observed_at: str, evidence_class: str) -> dict[str, Any]:
        item = m.evidence(label, path, observed_at, evidence_class)
        item["sha256"] = m.sha256_file(m.ROOT / path)
        return item

    gaa_ref = ev("Gift acceptance authorization", f"{LOT_DIR}/gift-acceptance-authorization.json", accepted_at, "B")
    storefront_ref = ev("OpenSea Shared Storefront contract, token URI, metadata and media check", STOREFRONT_SUMMARY, storefront_at, "A")

    def stamp(payload: dict[str, Any]) -> None:
        payload.update(created_at=CONSTRUCTED_AT, constructor={"id": CONSTRUCTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT})

    def add_entity(record_id: str, entity_type: str, label: str, slug: str | None, route: str | None, effective_at: str, profile: dict[str, Any], refs: list[str], evidence_refs: list[dict[str, Any]]) -> None:
        relative, payload = m.entity(record_id, entity_type, label, slug, route, effective_at, profile, refs, evidence_refs)
        if relative in records:
            raise ValueError(f"duplicate Assembly O1 entity {relative}")
        stamp(payload)
        records[relative] = finish(payload, relative)

    def add_relation(relation_type: str, source: str, target: str, qualifier: dict[str, Any], refs: list[str], evidence_refs: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(relation_type, source, target, qualifier)
        relation_id = relation_indexes.get(key)
        if relation_id is None:
            raise ValueError(f"missing governed relation identity binding for {key!r}")
        if key in used_relation_keys:
            raise ValueError(f"duplicate generated semantic relation {key!r}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_id, relation_type, source, target, qualifier, accepted_at, refs, evidence_refs)
        if relative in records:
            raise ValueError(f"duplicate Assembly O1 relation {relative}")
        stamp(payload)
        records[relative] = finish(payload, relative)

    work_ids = []
    for number in NUMBERS:
        work = works[number]
        wid = work_id(number)
        work_ids.append(wid)
        oid = f"{LOT}.{number:03d}"
        artist = builder.ARTISTS[work["artist"]]
        series = SERIES.get(work.get("series", ""))
        object_ref = ev("Object record", f"{LOT_DIR}/objects/{oid}.json", storefront_at, "B")
        entry_ref = ev("Object entry", f"{LOT_DIR}/public/{oid}.md", CONSTRUCTED_AT, "E")
        date = work["date"]
        date_evidence = [entry_ref, ev("Token metadata and technical observation", STOREFRONT_SUMMARY, storefront_at, "B")]
        refs = [LOT, GAA, WAVE_OBSERVATION, PROPOSAL, oid, f"{LOT}.RIGHTS.{number:03d}", f"{LOT}.COND.{number:03d}", artist]
        if series:
            refs.append(series)
        profile = {
            "profile_type": "WORK",
            "title": work["title"],
            "creator_entity_ids": [artist],
            "creation_date": {"display": date["display"], "status": date["status"], "earliest": date["earliest"], "latest": date["latest"], "evidence_refs": date_evidence},
            "medium": work["medium"],
            "work_lifecycle_status": "accession_review_in_progress",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "selected_by_museum_wave", "as_of": accepted_at, "evidence_refs": [gaa_ref]},
            "mint_fact": m.fact("verified", storefront_at, [], "The token existed before the gift: total supply 1 at the lot's finalized custody block.", evidence_refs=[storefront_ref]),
            "collection_membership": {"status": "not_established", "collection_entity_id": None, "accession_entity_ids": [], "source_record_ids": [LOT, GAA], "evidence_refs": [gaa_ref]},
            "project_or_series_entity_ids": [series] if series else [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [],
            "lifecycle_observations": [m.lifecycle_observation(
                observation_id(number), "accession_review_in_progress", "accession_review_in_progress", accepted_at, [LOT, GAA, oid],
                "Delivered to the Museum on chain and formally accepted as a gift; the title instrument and the accession certificate are outstanding.",
                [gaa_ref],
            )],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [object_ref])],
            "manifestation_references": [],
            "identity_boundary": "The photograph, the ERC-1155 token, its OpenSea metadata, copyright and the accession are separate facts with separate records.",
            "evidence_refs": [entry_ref, object_ref, storefront_ref],
        }
        add_entity(wid, "WORK", f"{work['creator']}, {work['title']}", wid, f"/museum/network/works/{wid}", accepted_at, profile, refs, [entry_ref, object_ref, storefront_ref, gaa_ref])
        add_relation("ARTIST_CREATES_WORK", artist, wid, {}, [oid], [object_ref, entry_ref])
        if series:
            add_relation("PROJECT_CONTEXTUALIZES_WORK", series, wid, {}, [oid], [object_ref, entry_ref])
