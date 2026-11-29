#!/usr/bin/env python3
"""Public Work entities for Assembly objects .011-.024 and .028-.044 (lot 6529NM.2026.007).

``add_records`` adds to the public entity migration, for each of the 31 works:

* the ``WORK`` entity ``6529NM-W-(0099+n)``, accessioned into the permanent
  Collection under certificate ``6529NM-ACC-2026-007``;
* ``ARTIST_CREATES_WORK`` from the artist's ``ARTIST`` entity;
* ``ACCESSION_ADMITS_WORK`` from ``6529NM-ACC-ENT-0006``;
* ``COLLECTION_CONTAINS_WORK`` from ``6529NM-C-0001``.

``6529NM-ACC-ENT-0006`` is shared by the four Assembly object batches. The
module creates it when no other batch has, and otherwise adds its Works to the
existing record, so the batches can run in any order. It extends the
Collection's ``admitted_work_entity_ids`` the same way.

Series, the Curated Acquisition ``6529NM-CA-2026-007``, platform
organizations and display media come from the curatorial and media modules,
which run after this one.

``python scripts/assembly_objects_o2_public_entities.py --inventories`` adds
this batch's identity, alias, typed-reference and relation rows to the two
inventories, once each, without reformatting them.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

import assembly_objects_o2_catalogue as catalogue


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
CONSTRUCTOR_ID = "claude-task:assembly-objects-o2-2026-11-29"
# The scope this module's records are reviewed in (see SCOPED_EXTENSIONS in
# migrate_public_entities.py).
ACTOR = CONSTRUCTOR_ID
CONSTRUCTED_AT = "2026-11-29T14:30:00.000Z"
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
SCHEDULE = [*range(11, 25), *range(28, 45)]
EVIDENCE = "evidence/assembly-collection-objects-o2/summary.json"
CUSTODY = "evidence/assembly-collection-custody/summary.json"
# REL 1750-1999 is batch O2's block; the media stream keeps 1940-1999.
RELATION_BASE = {"ARTIST_CREATES_WORK": 1750, "ACCESSION_ADMITS_WORK": 1790, "COLLECTION_CONTAINS_WORK": 1830}
ID_MAP_ARTISTS = {
    "amy-woodward": "6529NM-ART-0180",
    "summer-wagner": "6529NM-ART-0105",
    "chadwick-tyler": "6529NM-ART-0192",
    "diana-sinclair": "6529NM-ART-0161",
    "robin-friend": "6529NM-ART-0190",
    "claudia-pawlak": "6529NM-ART-0181",
    "misha-de-ridder": "6529NM-ART-0162",
    "devendra-banhart": "6529NM-ART-0163",
    "amanda-lopez": "6529NM-ART-0125",
    "laurent-chevalier": "6529NM-ART-0115",
    "delphine-diallo": "6529NM-ART-0124",
    "kiliii-yuyan": "6529NM-ART-0144",
    "mona-kuhn": "6529NM-ART-0121",
    "richard-renaldi": "6529NM-ART-0113",
    "julie-blackmon": "6529NM-ART-0101",
    "joey-l": "6529NM-ART-0145",
    "sally-davies": "6529NM-ART-0114",
    "kris-graves": "6529NM-ART-0142",
    "alberto-rizzo": "6529NM-ART-0122",
    "amy-elkins": "6529NM-ART-0123",
}


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def long_date(value: str) -> str:
    year, month, day = (int(part) for part in value[:10].split("-"))
    return f"{day} {MONTHS[month - 1]} {year}"


def object_id(n: int) -> str:
    return f"{LOT_ID}.{n:03d}"


def work_id(n: int) -> str:
    return f"6529NM-W-{n + 99:04d}"


def observation_id(n: int) -> str:
    return f"6529NM-W-OBS-{n + 99:04d}"


def artist_id(n: int) -> str:
    return ID_MAP_ARTISTS[str(catalogue.WORKS[n]["artist_key"])]


def record_ids() -> list[str]:
    """Entities this scope adds to the graph; the shared accession entity is counted once across scopes."""

    return [*(work_id(n) for n in SCHEDULE), ACCESSION_ENTITY]


def relation_ids() -> list[str]:
    return [relation_id for relation_id, _key in relation_rows()]


def relation_rows() -> list[tuple[str, str]]:
    rows = []
    for index, n in enumerate(SCHEDULE):
        sources = {
            "ARTIST_CREATES_WORK": artist_id(n),
            "ACCESSION_ADMITS_WORK": ACCESSION_ENTITY,
            "COLLECTION_CONTAINS_WORK": COLLECTION,
        }
        for relation_type, base in RELATION_BASE.items():
            rows.append((f"6529NM-REL-{base + index:04d}", f"{relation_type}|{sources[relation_type]}|{work_id(n)}"))
    return rows


def _load(relative: str) -> dict[str, Any]:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def add_records(m: Any, records: dict[str, Any], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any], review_arguments: dict[str, Any] | None = None) -> None:
    """Add the 31 Work entities and their relations, and amend the shared accession and Collection."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    evidence_summary = _load(EVIDENCE)
    readings = {int(item["schedule_number"]): item for item in evidence_summary["objects"]}
    custody = _load(CUSTODY)

    def ev(label: str, relative: str, observed_at: str, kind: str) -> dict[str, Any]:
        return {"label": label, "uri": GITHUB + relative, "sha256": m.sha256_file(ROOT / relative), "observed_at": observed_at, "evidence_class": kind}

    certificate_ref = ev("Accession certificate 6529NM-ACC-2026-007", f"{LOT_DIR}/accession-certificate.json", ACCESSIONED_AT, "B")
    statement_ref = ev("Accession statement 6529NM.2026.007", f"{LOT_DIR}/accession-statement.json", ACCESSIONED_AT, "B")
    custody_ref = ev("Delivery to the Museum, 29 November 2026", CUSTODY, custody["observed_at"], "A")
    technical_ref = ev("Ethereum and IPFS readings, 29 November 2026", EVIDENCE, evidence_summary["observed_at"], "A")

    def finish(relative: str, payload: dict[str, Any], *, new: bool = True) -> None:
        # Every record this scope writes or amends carries the scope's
        # constructor, so its review state is replayed with this scope.
        if new and relative in records:
            raise ValueError(f"duplicate Assembly O2 projection: {relative}")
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
            raise ValueError(f"missing or repeated Assembly O2 relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], relation_type, source, target, qualifier, CONSTRUCTED_AT, refs, evidence_refs)
        finish(relative, payload)

    works = [work_id(n) for n in SCHEDULE]
    for n in SCHEDULE:
        entry = catalogue.WORKS[n]
        oid = object_id(n)
        wid = work_id(n)
        aid = artist_id(n)
        reading = readings[n]
        if m.resolve_identity_ids(identity_inventory, "WORK", [oid]) != [wid]:
            raise ValueError(f"{oid}: identity inventory does not bind {wid}")
        object_record = _load(f"{LOT_DIR}/objects/{oid}.json")["payload"]
        object_ref = ev("Object record", f"{LOT_DIR}/objects/{oid}.json", CONSTRUCTED_AT, "B")
        entry_ref = ev("Object entry", f"{LOT_DIR}/public/{oid}.md", CONSTRUCTED_AT, "E")
        date = entry["date"]
        metadata_ref = {
            "label": "Token metadata",
            "uri": reading["token_uri"],
            "sha256": reading["metadata"]["sha256"],
            "observed_at": reading["metadata"]["observed_at"],
            "evidence_class": "B",
        }
        mint = reading["mint"]
        profile = {
            "profile_type": "WORK",
            "title": object_record["title"],
            "creator_entity_ids": [aid],
            "creation_date": {
                "display": date["display"],
                "status": date["status"],
                "earliest": date["earliest"],
                "latest": date["latest"],
                "evidence_refs": [metadata_ref],
            },
            "medium": object_record["medium"],
            "work_lifecycle_status": "accessioned",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "permanent_collection", "as_of": ACCESSIONED_AT, "evidence_refs": [certificate_ref]},
            "mint_fact": {
                "status": "verified",
                "as_of": evidence_summary["observed_at"],
                "evidence_refs": [technical_ref],
                "notes": f"Minted on {reading['platform']} on {long_date(mint['block_time'])}.",
            },
            "collection_membership": {"status": "permanent_collection", "collection_entity_id": COLLECTION, "accession_entity_ids": [ACCESSION_ENTITY], "source_record_ids": [LOT_ID, CERTIFICATE_ID], "evidence_refs": [certificate_ref]},
            "project_or_series_entity_ids": [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [ACCESSION_ENTITY],
            "lifecycle_observations": [
                m.lifecycle_observation(
                    observation_id(n), "accessioned_into_permanent_collection", "accessioned", ACCESSIONED_AT,
                    [CERTIFICATE_ID, oid], "Accessioned on 29 November 2026 with the Assembly Collection, a gift of punk6529.", [certificate_ref],
                )
            ],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [object_ref])],
            "manifestation_references": [m.governed_typed_reference(identity_inventory, "manifestation", f"{oid}.TOKEN", oid, [custody_ref], source_status="verified")],
            "identity_boundary": "The Museum owns the token; the artist keeps the copyright.",
            "evidence_refs": [entry_ref, object_ref, technical_ref],
        }
        references = [LOT_ID, oid, GAA_ID, CERTIFICATE_ID, aid, ACCESSION_ENTITY, COLLECTION, GIFT_PROGRAM]
        relative, payload = m.entity(wid, "WORK", object_record["title"], wid, f"/museum/network/works/{wid}", CONSTRUCTED_AT, profile, references, [entry_ref, object_ref, certificate_ref, technical_ref], reviewed=bool(args.get("reviewed")))
        finish(relative, payload)
        relation("ARTIST_CREATES_WORK", aid, wid, {"role": "creator"}, [oid, GAA_ID], [object_ref, technical_ref])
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


# --- Inventory rows ----------------------------------------------------------


def _array_close(text: str, start: int) -> int:
    """Return the index of the ``]`` that closes the array opening at or after ``start``."""

    position = text.index("[", start)
    depth = 0
    in_string = False
    escaped = False
    for index in range(position, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("unterminated JSON array")


def _append_rows(text: str, key_pattern: str, rows: list[dict[str, Any]], indent: str) -> str:
    match = re.search(key_pattern, text)
    if not match:
        raise ValueError(f"inventory key not found: {key_pattern}")
    close = _array_close(text, match.end() - 1)
    body_end = close
    while text[body_end - 1] in " \t\r\n":
        body_end -= 1
    rendered = ",\n".join(indent + json.dumps(row, ensure_ascii=False) for row in rows)
    return text[:body_end] + ",\n" + rendered + text[body_end:]


def update_inventories() -> None:
    identity_path = ROOT / "schemas" / "public-entity-identity-inventory.json"
    relation_path = ROOT / "schemas" / "public-relation-identity-inventory.json"
    evidence_summary = _load(EVIDENCE)
    readings = {int(item["schedule_number"]): item for item in evidence_summary["objects"]}

    text = identity_path.read_text(encoding="utf-8")
    inventory = json.loads(text)
    bindings = inventory["identity_bindings"]
    have_work = {row["source_key"] for row in bindings["WORK"]}
    have_observation = {row["source_key"] for row in bindings["WORK_LIFECYCLE_OBSERVATION"]}
    have_accession = {row["source_key"] for row in bindings["ACCESSION"]}
    have_alias = {row["alias"] for row in inventory["work_aliases"]}
    have_registry = {row["target_id"] for row in inventory["typed_reference_registry"]}

    work_rows = [{"source_key": object_id(n), "entity_id": work_id(n)} for n in SCHEDULE if object_id(n) not in have_work]
    observation_rows = [{"source_key": f"{work_id(n)}:accessioned", "entity_id": observation_id(n)} for n in SCHEDULE if f"{work_id(n)}:accessioned" not in have_observation]
    alias_rows = [{"alias": object_id(n), "canonical_entity_id": work_id(n), "alias_kind": "accession_object"} for n in SCHEDULE if object_id(n) not in have_alias]
    registry_rows = [
        {
            "registry_id": "PUBLIC_TYPED_REFERENCE_REGISTRY_V1",
            "target_id": f"{object_id(n)}.TOKEN",
            "reference_type": "manifestation",
            "target_type": "ERC721_TOKEN_MANIFESTATION",
            "authoritative_record_id": object_id(n),
            "authoritative_record_type": "WORK_DESCRIPTION",
            "caip19": readings[n]["caip19"],
        }
        for n in SCHEDULE
        if f"{object_id(n)}.TOKEN" not in have_registry
    ]
    if work_rows:
        text = _append_rows(text, r'"WORK"\s*:\s*\[', work_rows, "      ")
    if observation_rows:
        text = _append_rows(text, r'"WORK_LIFECYCLE_OBSERVATION"\s*:\s*\[', observation_rows, "      ")
    if LOT_ID not in have_accession:
        text = _append_rows(text, r'"ACCESSION"\s*:\s*\[', [{"source_key": LOT_ID, "entity_id": ACCESSION_ENTITY}], "      ")
    if alias_rows:
        text = _append_rows(text, r'"work_aliases"\s*:\s*\[', alias_rows, "    ")
    if registry_rows:
        text = _append_rows(text, r'"typed_reference_registry"\s*:\s*\[', registry_rows, "    ")
    json.loads(text)
    identity_path.write_text(text, encoding="utf-8", newline="\n")

    text = relation_path.read_text(encoding="utf-8")
    inventory = json.loads(text)
    have_keys = {row["source_key"] for row in inventory["relation_bindings"]}
    have_ids = {row["relation_id"] for row in inventory["relation_bindings"]} | {row["relation_id"] for row in inventory.get("retired_relation_ids", [])}
    rows = []
    for relation_id, key in relation_rows():
        if key in have_keys:
            continue
        if relation_id in have_ids:
            raise ValueError(f"{relation_id} is already bound to another relation")
        rows.append({"relation_id": relation_id, "source_key": key})
    if rows:
        text = _append_rows(text, r'"relation_bindings"\s*:\s*\[', rows, "    ")
    json.loads(text)
    relation_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Inventories: {len(work_rows)} Works, {len(observation_rows)} observations, {len(alias_rows)} aliases, {len(registry_rows)} manifestations, {len(rows)} relations added")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--inventories", action="store_true", help="add this batch's rows to the identity and relation inventories")
    args = parser.parse_args()
    if args.inventories:
        update_inventories()
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
