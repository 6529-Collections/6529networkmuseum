"""Public Work entities for Assembly objects .108-.159 (lot 6529NM.2026.007), the OpenSea Shared Storefront works.

``add_records`` adds to the public entity migration, for each of the 52 works:

* the ``WORK`` entity ``6529NM-W-(0099+n)``, accessioned into the permanent Collection under certificate
  ``6529NM-ACC-2026-007``;
* ``ARTIST_CREATES_WORK`` from the artist's ``ARTIST`` entity;
* ``ACCESSION_ADMITS_WORK`` from ``6529NM-ACC-ENT-0006``;
* ``COLLECTION_CONTAINS_WORK`` from ``6529NM-C-0001``.

``6529NM-ACC-ENT-0006`` is shared by the four Assembly object batches. The module creates it when no other batch
has, and otherwise adds its Works to the existing record, so the batches can run in any order. It extends the
Collection's ``admitted_work_entity_ids`` the same way.

Series, the Curated Acquisition ``6529NM-CA-2026-007``, platform organizations and display media come from the
curatorial and media modules, which run after this one. The ERC-1155 Works carry no manifestation reference: the
typed registry admits ERC-721 token manifestations only, and the component reference to the object record carries
the CAIP-19.

Relation IDs come from batch O1's block: ACCESSION_ADMITS_WORK 1500-1551, ARTIST_CREATES_WORK 1552-1603,
COLLECTION_CONTAINS_WORK 1604-1655.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import assembly_objects_o1_catalogue as catalogue


ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
LOT_ID = "6529NM.2026.007"
LOT_DIR = f"records/accessions/{LOT_ID}"
GAA_ID = f"{LOT_ID}.GAA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
ACCESSION_ENTITY = "6529NM-ACC-ENT-0006"
COLLECTION = "6529NM-C-0001"
INSTITUTION = "6529NM-I-0001"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
CONSTRUCTOR_ID = "claude-task:assembly-objects-o1-2026-11-29"
# The scope this module's records are reviewed in (see SCOPED_EXTENSIONS in migrate_public_entities.py).
ACTOR = CONSTRUCTOR_ID
CONSTRUCTED_AT = "2026-11-29T15:30:00Z"
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
SCHEDULE = list(range(108, 160))
STOREFRONT = "evidence/assembly-collection-opensea-storefront/summary.json"
CUSTODY = "evidence/assembly-collection-custody/summary.json"
RELATION_BASE = {"ACCESSION_ADMITS_WORK": 1500, "ARTIST_CREATES_WORK": 1552, "COLLECTION_CONTAINS_WORK": 1604}
ID_MAP_ARTISTS = {
    "matthew-porter": "6529NM-ART-0104",
    "samedixs": "6529NM-ART-0196",
    "ben-zank": "6529NM-ART-0103",
    "alejandro-cartagena": "6529NM-ART-0150",
    "poulomi-basu": "6529NM-ART-0141",
    "grayson-lauffenburger": "6529NM-ART-0171",
    "michelle-viljoen": "6529NM-ART-0184",
    "claudia-pawlak": "6529NM-ART-0181",
    "mickey-smith": "6529NM-ART-0151",
    "michael-christopher-brown": "6529NM-ART-0143",
    "hans-kemp": "6529NM-ART-0153",
    "luiz-braga": "6529NM-ART-0154",
    "kris-graves": "6529NM-ART-0142",
    "daniel-gordon": "6529NM-ART-0102",
}
WORKS = {work["n"]: work for work in catalogue.WORKS}


def object_id(n: int) -> str:
    return f"{LOT_ID}.{n:03d}"


def work_id(n: int) -> str:
    return f"6529NM-W-{n + 99:04d}"


def observation_id(n: int) -> str:
    return f"6529NM-W-OBS-{n + 99:04d}"


def artist_id(n: int) -> str:
    return ID_MAP_ARTISTS[str(WORKS[n]["artist"])]


def record_ids() -> list[str]:
    """Entities this scope adds to the graph; the shared accession entity is counted once across scopes."""

    return [*(work_id(n) for n in SCHEDULE), ACCESSION_ENTITY]


def relation_ids() -> list[str]:
    return [relation_id for relation_id, _key in relation_rows()]


def relation_rows() -> list[tuple[str, str]]:
    rows = []
    for relation_type, base in RELATION_BASE.items():
        for index, n in enumerate(SCHEDULE):
            source = {"ACCESSION_ADMITS_WORK": ACCESSION_ENTITY, "ARTIST_CREATES_WORK": artist_id(n), "COLLECTION_CONTAINS_WORK": COLLECTION}[relation_type]
            rows.append((f"6529NM-REL-{base + index:04d}", f"{relation_type}|{source}|{work_id(n)}"))
    return rows


def _load(relative: str) -> dict[str, Any]:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def add_records(m: Any, records: dict[str, Any], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any], review_arguments: dict[str, Any] | None = None) -> None:
    """Add the 52 Work entities and their relations, and amend the shared accession and Collection."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    storefront = _load(STOREFRONT)
    custody = _load(CUSTODY)

    def ev(label: str, relative: str, observed_at: str, kind: str) -> dict[str, Any]:
        return {"label": label, "uri": GITHUB + relative, "sha256": m.sha256_file(ROOT / relative), "observed_at": observed_at, "evidence_class": kind}

    certificate_ref = ev("Accession certificate 6529NM-ACC-2026-007", f"{LOT_DIR}/accession-certificate.json", ACCESSIONED_AT, "B")
    statement_ref = ev("Accession statement 6529NM.2026.007", f"{LOT_DIR}/accession-statement.json", ACCESSIONED_AT, "B")
    custody_ref = ev("Delivery receipts and custody at one finalized block", CUSTODY, custody["observed_at"], "A")
    storefront_ref = ev("OpenSea Shared Storefront contract, token URI, metadata and media readings", STOREFRONT, storefront["observed_at"], "A")

    def finish(relative: str, payload: dict[str, Any], *, new: bool = True) -> None:
        # Every record this scope writes or amends carries the scope's constructor, so its review state is
        # replayed with this scope.
        if new and relative in records:
            raise ValueError(f"duplicate Assembly O1 projection: {relative}")
        payload.update(created_at=CONSTRUCTED_AT, constructor={"id": CONSTRUCTOR_ID, "role": "constructor", "observed_at": CONSTRUCTED_AT})
        if not args.get("reviewed"):
            payload["reviewer"] = None
            payload["record_status"] = "review_pending"
            payload["review_status"] = "pending_independent_review"
            if payload.get("record_type") == "PUBLIC_ENTITY":
                payload["entity_status"] = "review_pending"
                payload["status_observation"]["status_label"] = "review_pending"
        records[relative] = m.finalize(payload, relative, **args)

    def relation(relation_type: str, source: str, target: str, qualifier: dict[str, Any], refs: list[str], evidence_refs: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(relation_type, source, target, qualifier)
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f"missing or repeated Assembly O1 relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], relation_type, source, target, qualifier, CONSTRUCTED_AT, refs, evidence_refs)
        finish(relative, payload)

    works = [work_id(n) for n in SCHEDULE]
    for n in SCHEDULE:
        entry = WORKS[n]
        oid = object_id(n)
        wid = work_id(n)
        aid = artist_id(n)
        if m.resolve_identity_ids(identity_inventory, "WORK", [oid]) != [wid]:
            raise ValueError(f"{oid}: identity inventory does not bind {wid}")
        object_record = _load(f"{LOT_DIR}/objects/{oid}.json")["payload"]
        object_ref = ev("Object record", f"{LOT_DIR}/objects/{oid}.json", CONSTRUCTED_AT, "B")
        entry_ref = ev("Object entry", f"{LOT_DIR}/public/{oid}.md", CONSTRUCTED_AT, "E")
        date = entry["date"]
        metadata_ref = {
            "label": "Token metadata",
            "uri": object_record["chain_identity"]["metadata_uri"],
            "sha256": object_record["chain_identity"]["metadata_sha256"],
            "observed_at": object_record["metadata_snapshot"]["observed_at"],
            "evidence_class": "B",
        }
        profile = {
            "profile_type": "WORK",
            "title": object_record["title"],
            "creator_entity_ids": [aid],
            "creation_date": {
                "display": date["display"],
                "status": date["status"],
                "earliest": date["earliest"],
                "latest": date["latest"],
                "evidence_refs": [entry_ref, metadata_ref],
            },
            "medium": object_record["medium"],
            "work_lifecycle_status": "accessioned",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "permanent_collection", "as_of": ACCESSIONED_AT, "evidence_refs": [certificate_ref]},
            "mint_fact": {
                "status": "verified",
                "as_of": storefront["observed_at"],
                "evidence_refs": [storefront_ref],
                "notes": "Minted on OpenSea's shared contract before the gift; one token exists.",
            },
            "collection_membership": {"status": "permanent_collection", "collection_entity_id": COLLECTION, "accession_entity_ids": [ACCESSION_ENTITY], "source_record_ids": [LOT_ID, CERTIFICATE_ID], "evidence_refs": [certificate_ref]},
            "project_or_series_entity_ids": [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [ACCESSION_ENTITY],
            "lifecycle_observations": [
                m.lifecycle_observation(
                    observation_id(n), "accessioned_into_permanent_collection", "accessioned", ACCESSIONED_AT,
                    [CERTIFICATE_ID, oid], "Accessioned with The Assembly Collection, gift of punk6529.", [certificate_ref],
                )
            ],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [object_ref])],
            "manifestation_references": [],
            # Cartagena did not take these photographs, so no copyright is ascribed to him here.
            "identity_boundary": "The Museum owns the token; the gift does not transfer copyright." if entry["artist"] == "alejandro-cartagena" else "The Museum owns the token; the artist keeps the copyright.",
            "evidence_refs": [entry_ref, object_ref, storefront_ref],
        }
        references = [LOT_ID, oid, GAA_ID, CERTIFICATE_ID, aid, ACCESSION_ENTITY, COLLECTION, GIFT_PROGRAM, f"{LOT_ID}.RIGHTS.{n:03d}", f"{LOT_ID}.COND.{n:03d}"]
        label = f"{entry['creator']}, {object_record['title']}"
        relative, payload = m.entity(wid, "WORK", label, wid, f"/museum/network/works/{wid}", CONSTRUCTED_AT, profile, references, [entry_ref, object_ref, certificate_ref, storefront_ref], reviewed=bool(args.get("reviewed")))
        finish(relative, payload)
        relation("ARTIST_CREATES_WORK", aid, wid, {"role": "creator"}, [oid, GAA_ID], [object_ref, storefront_ref])
        relation("ACCESSION_ADMITS_WORK", ACCESSION_ENTITY, wid, {"accession_object_id": oid}, [CERTIFICATE_ID, LOT_ID, oid], [certificate_ref, custody_ref])
        relation("COLLECTION_CONTAINS_WORK", COLLECTION, wid, {"collection_membership_status": "permanent_collection"}, [CERTIFICATE_ID, oid], [certificate_ref])

    # The shared accession entity: create it, or add this batch's Works.
    accession_path = f"records/entities/{ACCESSION_ENTITY}.json"
    if accession_path in records:
        payload = records.pop(accession_path)["payload"]
        profile = payload["profile"]
        profile["admitted_work_entity_ids"] = sorted(set(profile["admitted_work_entity_ids"]) | set(works))
        payload["references"] = sorted(set(payload["references"]) | set(works))
        payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | set(works))
        finish(accession_path, payload, new=False)
    else:
        if m.resolve_identity_ids(identity_inventory, "ACCESSION", [LOT_ID]) != [ACCESSION_ENTITY]:
            raise ValueError(f"identity inventory does not bind {LOT_ID} to {ACCESSION_ENTITY}")
        profile = {
            "profile_type": "ACCESSION",
            "accession_number": LOT_ID,
            "accession_status": "complete",
            "admitted_work_entity_ids": sorted(works),
            "source_accession_record_id": LOT_ID,
            "evidence_refs": [statement_ref, certificate_ref, custody_ref],
        }
        relative, payload = m.entity(ACCESSION_ENTITY, "ACCESSION", "The Assembly Collection, accessioned 29 November 2026", None, None, ACCESSIONED_AT, profile, [CERTIFICATE_ID, LOT_ID, GAA_ID, *works], [statement_ref, certificate_ref, custody_ref], reviewed=bool(args.get("reviewed")))
        finish(relative, payload)

    # The Collection lists every Work it contains.
    collection_path = f"records/entities/{COLLECTION}.json"
    payload = records.pop(collection_path)["payload"]
    payload["profile"]["admitted_work_entity_ids"] = list(dict.fromkeys([*payload["profile"]["admitted_work_entity_ids"], *works]))
    if payload["record_version"] == "1.0.0":
        payload["record_version"] = "1.1.0"
    if certificate_ref not in payload["evidence_refs"]:
        payload["evidence_refs"].append(certificate_ref)
    if certificate_ref not in payload["profile"]["evidence_refs"]:
        payload["profile"]["evidence_refs"].append(certificate_ref)
    payload["references"] = sorted(set(payload["references"]) | {LOT_ID, CERTIFICATE_ID})
    payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | {LOT_ID, CERTIFICATE_ID})
    payload["observed_at"] = CONSTRUCTED_AT
    payload["effective_at"] = CONSTRUCTED_AT
    payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
    finish(collection_path, payload, new=False)
