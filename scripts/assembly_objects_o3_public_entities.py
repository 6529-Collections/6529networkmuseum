"""Assembly Collection Works of object batch O3 (lot 6529NM.2026.007) in the public graph.

Thirty-seven Works, one per object record: Obscura Curated (.001-.003),
Gregory Crewdson: Dream House (.045-.049), Obscura Foundry (.050-.054), The
Afronauts (.055-.059), WHO WE ARE 200 (.067-.070), Carousel Curated
(.083-.086), WHO WE ARE (.087-.092) and Magnum Photos 75 (.098-.102).

Each Work gets its ARTIST_CREATES_WORK, ACCESSION_ADMITS_WORK and
COLLECTION_CONTAINS_WORK relations.  The accession entity 6529NM-ACC-ENT-0006
and the permanent Collection 6529NM-C-0001 are shared with the other Assembly
object batches: this module extends them when another module has already built
them and creates the accession entity otherwise, so the batches compose in any
order.  Series, Curated Acquisition and media relations are added by the
curatorial and media modules.
"""
from __future__ import annotations

import json
from typing import Any

ACTOR = "claude-task:assembly-objects-o3-2026-11-29"
LOT = "6529NM.2026.007"
BASE = f"records/accessions/{LOT}"
CERT = "6529NM-ACC-2026-007"
GAA = f"{LOT}.GAA-01"
ACCESSION = "6529NM-ACC-ENT-0006"
COLLECTION = "6529NM-C-0001"
INSTITUTION = "6529NM-I-0001"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
# The maker of a slide recorded as "Original Artist: Unknown".  The pair uses
# the first spare IDs of the B06 block (announced on #88); any Assembly batch
# with an unidentified photographer can name it as creator.
UNIDENTIFIED_ARTIST = "6529NM-ART-0157"
UNIDENTIFIED_AGENT = "6529NM-AGT-0157"
UNIDENTIFIED_KEY = "6529NM.2026.007:artist:unidentified-photographer"
UNIDENTIFIED_SLUG = "unidentified-photographer"
EVIDENCE = "evidence/assembly-collection-objects-o3/summary.json"
# Construction time of this projection; the accession itself is dated by its certificate.
CONSTRUCTED_AT = "2026-11-29T14:30:00.000Z"
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
RECORD_VERSION = "1.0.0"

# schedule number: (artist entity, date display, date status, earliest, latest)
WORKS = {
    1: ("6529NM-ART-0164", "2021", "established", "2021-12-12", "2021-12-13"),
    2: ("6529NM-ART-0164", "2021", "established", "2021-12-12", "2021-12-13"),
    3: ("6529NM-ART-0164", "2021", "established", "2021-12-12", "2021-12-13"),
    45: ("6529NM-ART-0100", "2002", "established", "2002-01-01", "2002-12-31"),
    46: ("6529NM-ART-0100", "2002", "established", "2002-01-01", "2002-12-31"),
    47: ("6529NM-ART-0100", "2002", "established", "2002-01-01", "2002-12-31"),
    48: ("6529NM-ART-0100", "2002", "established", "2002-01-01", "2002-12-31"),
    49: ("6529NM-ART-0100", "2002", "established", "2002-01-01", "2002-12-31"),
    50: ("6529NM-ART-0170", "2022", "established", "2022-01-01", "2022-04-11"),
    51: ("6529NM-ART-0183", "2022", "established", "2022-01-01", "2022-04-11"),
    52: ("6529NM-ART-0151", "2022", "established", "2022-01-01", "2022-04-11"),
    53: ("6529NM-ART-0182", "2022", "established", "2022-01-01", "2022-04-11"),
    54: ("6529NM-ART-0181", "2022", "established", "2022-01-01", "2022-04-11"),
    55: ("6529NM-ART-0140", "2011–12", "approximate", "2011-01-01", "2012-12-31"),
    56: ("6529NM-ART-0140", "2011–12", "approximate", "2011-01-01", "2012-12-31"),
    57: ("6529NM-ART-0140", "2011–12", "approximate", "2011-01-01", "2012-12-31"),
    58: ("6529NM-ART-0140", "2011–12", "approximate", "2011-01-01", "2012-12-31"),
    59: ("6529NM-ART-0140", "2011–12", "approximate", "2011-01-01", "2012-12-31"),
    67: ("6529NM-ART-0170", "n.d.", "not_established", None, "2022-01-01"),
    68: ("6529NM-ART-0171", "2021", "established", "2021-12-04", "2021-12-04"),
    69: ("6529NM-ART-0172", "n.d.", "not_established", None, "2021-12-24"),
    70: ("6529NM-ART-0173", "2021", "established", "2021-12-11", "2021-12-11"),
    83: (UNIDENTIFIED_ARTIST, "before 29 January 1989", "approximate", None, "1989-01-29"),
    84: (UNIDENTIFIED_ARTIST, "n.d.", "not_established", None, None),
    85: ("6529NM-ART-0152", "1975", "established", "1975-01-01", "1975-12-24"),
    86: (UNIDENTIFIED_ARTIST, "n.d.", "not_established", None, None),
    87: ("6529NM-ART-0174", "2022", "established", "2022-01-01", "2022-01-27"),
    88: ("6529NM-ART-0175", "2022", "established", "2022-01-01", "2022-01-27"),
    89: ("6529NM-ART-0171", "2021", "established", "2021-11-19", "2021-11-19"),
    90: ("6529NM-ART-0176", "2021", "established", "2021-12-06", "2021-12-06"),
    91: ("6529NM-ART-0170", "2022", "established", "2022-01-01", "2022-01-26"),
    92: ("6529NM-ART-0180", "2022", "established", "2022-01-01", "2022-01-26"),
    98: ("6529NM-ART-0021", "2016", "established", "2016-05-01", "2016-05-01"),
    99: ("6529NM-ART-0131", "2018", "established", "2018-01-01", "2018-12-31"),
    100: ("6529NM-ART-0132", "2017", "established", "2017-01-01", "2017-12-31"),
    101: ("6529NM-ART-0130", "1986", "established", "1986-01-01", "1986-12-31"),
    102: ("6529NM-ART-0133", "2004", "established", "2004-01-01", "2004-12-31"),
}
SCHEDULE = sorted(WORKS)
BUILT = list(SCHEDULE)


def human_date(iso: str) -> str:
    year, month, day = iso[:10].split("-")
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    return f"{int(day)} {months[int(month) - 1]} {year}"


def object_id(number: int) -> str:
    return f"{LOT}.{number:03d}"


def work_id(number: int) -> str:
    return f"6529NM-W-{99 + number:04d}"


WORK_IDS = [work_id(number) for number in BUILT]
RELATION_TYPES = ("ARTIST_CREATES_WORK", "ACCESSION_ADMITS_WORK", "COLLECTION_CONTAINS_WORK")


def relation_bindings() -> list[dict[str, str]]:
    """The governed relation identities of this batch.

    REL 2000-2110 hold three relations per schedule position, so a Work added
    later keeps the IDs of its position.  The media stream uses REL 2190-2226
    for ENTITY_HAS_MEDIA.
    """

    rows = []
    for index, number in enumerate(SCHEDULE):
        artist = WORKS[number][0]
        if artist is None:
            continue
        work = work_id(number)
        sources = {"ARTIST_CREATES_WORK": artist, "ACCESSION_ADMITS_WORK": ACCESSION, "COLLECTION_CONTAINS_WORK": COLLECTION}
        for offset, kind in enumerate(RELATION_TYPES):
            rows.append({
                "relation_id": f"6529NM-REL-{2000 + index * len(RELATION_TYPES) + offset:04d}",
                "source_key": f"{kind}|{sources[kind]}|{work}",
            })
    return rows


RELATION_IDS = [row["relation_id"] for row in relation_bindings()]
CONSTRUCTED_RECORD_IDS = {*WORK_IDS, *RELATION_IDS, UNIDENTIFIED_ARTIST, UNIDENTIFIED_AGENT}


def extend_unidentified_pair(m: Any, records: dict[str, dict[str, Any]], slides: list[int], slide_refs: list[dict[str, Any]], entry_refs: list[dict[str, Any]], source_label: dict[str, Any]) -> None:
    """Add O3's slide evidence to the unidentified-photographer pair another batch built."""

    def merged(existing: list[dict[str, Any]], added: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = list(existing)
        for item in added:
            if item not in result:
                result.append(item)
        return result

    slide_ids = [object_id(number) for number in slides]
    for record_id, practice in ((UNIDENTIFIED_AGENT, False), (UNIDENTIFIED_ARTIST, True)):
        relative = f"records/entities/{record_id}.json"
        record = records[relative]
        payload = json.loads(json.dumps(record["payload"]))
        profile = payload["profile"]
        profile["authority"]["evidence_refs"] = merged(profile["authority"]["evidence_refs"], slide_refs)
        if practice:
            profile["practice"]["evidence_refs"] = merged(profile["practice"]["evidence_refs"], [*slide_refs, *entry_refs])
        if all(variant["value"] != source_label["value"] for variant in profile["name_variants"]):
            profile["name_variants"] = [*profile["name_variants"], source_label]
        payload["evidence_refs"] = merged(payload["evidence_refs"], [*slide_refs, *(entry_refs if practice else [])])
        for field in ("references", "source_record_ids"):
            payload[field] = sorted({*payload[field], *slide_ids})
        if payload.get("record_status") != "review_pending":
            raise ValueError(f"{record_id} is reviewed; O3 extends only a review-pending pair")
        records[relative] = m.finalize(payload, relative, False, None)


def add_records(m: Any, records: dict[str, dict[str, Any]], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any]) -> None:
    """Append the O3 Works and their relations, and extend the shared accession and Collection.

    The O3 records are an independently constructed addition and stay review
    pending. Records of other scopes that this extends keep their review state.
    """

    args = {"reviewed": False, "reviewer_id": None}
    bindings = m.identity_binding_indexes(identity_inventory)
    evidence_summary = m.load_json(m.ROOT / EVIDENCE)
    readings = {item["object_id"]: item for item in evidence_summary["objects"]}
    certificate_path = BASE + "/accession-certificate.json"
    ce = m.evidence("Accession certificate", certificate_path, ACCESSIONED_AT, "B")
    se = m.evidence("Condition report and provenance, 29 November 2026", EVIDENCE, evidence_summary["observed_at"], "C")

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly O3 projection path: {relative}")
        payload.update(created_at=CONSTRUCTED_AT, observed_at=CONSTRUCTED_AT, record_version=RECORD_VERSION,
                       constructor={"id": ACTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT})
        if isinstance(payload.get("status_observation"), dict):
            payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
        records[relative] = m.finalize(payload, relative, **args)

    def relation(kind: str, source: str, target: str, qualifier: dict[str, Any], refs: list[str], evidence: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(kind, source, target, qualifier)
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f"Missing or repeated Assembly O3 relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], kind, source, target, qualifier, ACCESSIONED_AT, refs, evidence)
        finish(relative, payload)

    if bindings["ARTIST"].get(UNIDENTIFIED_KEY) != UNIDENTIFIED_ARTIST or bindings["AGENT"].get(UNIDENTIFIED_KEY) != UNIDENTIFIED_AGENT:
        raise ValueError("identity bindings for the unidentified photographer must be ART-0157 and AGT-0157")
    slides = [number for number in SCHEDULE if WORKS[number][0] == UNIDENTIFIED_ARTIST]
    slide_refs = [m.evidence(f"Carousel Curated slide notes, {object_id(number)}: Original Artist: Unknown", "evidence/assembly-collection-objects-o3/" + readings[object_id(number)]["metadata"]["raw"], readings[object_id(number)]["metadata"]["observed_at"], "B") for number in slides]
    entry_refs = [m.evidence("Object entry", f"{BASE}/public/{object_id(number)}.md", CONSTRUCTED_AT, "E") for number in slides]
    names = [
        {"value": "Unidentified photographer", "variant_role": "preferred", "source_kind": "museum_record", "evidence_refs": entry_refs},
        {"value": "Unknown", "variant_role": "source_label", "source_kind": "published_source", "evidence_refs": slide_refs},
    ]
    if f"records/entities/{UNIDENTIFIED_ARTIST}.json" in records:
        # Artist batch B06 (#88) builds the shared pair with its study. O3 adds
        # the slide notes and object entries as evidence and the "Unknown"
        # source label, and leaves B06's summary and constructor in place.
        extend_unidentified_pair(m, records, slides, slide_refs, entry_refs, names[1])
    else:
        relative, payload = m.entity(UNIDENTIFIED_AGENT, "AGENT", "Unidentified photographer", None, None, ACCESSIONED_AT, {
            "profile_type": "AGENT",
            "agent_kind": "PERSON",
            "authority": {"authority_status": "unavailable", "authority_record_ids": [], "evidence_refs": slide_refs},
            "name_variants": names,
            "role_contexts": ["photographer"],
        }, [LOT, *(object_id(number) for number in slides)], slide_refs, reviewed=args.get("reviewed", False))
        finish(relative, payload)
        relative, payload = m.entity(UNIDENTIFIED_ARTIST, "ARTIST", "Unidentified photographer", UNIDENTIFIED_SLUG, "/museum/network/artists/" + UNIDENTIFIED_SLUG, ACCESSIONED_AT, {
            "profile_type": "ARTIST",
            "authority": {"authority_status": "unavailable", "authority_record_ids": [UNIDENTIFIED_AGENT], "evidence_refs": slide_refs},
            "practice": {
                "summary": "Three colour slides in the Collection, Carousel Curated #1, #23 and #60, are by photographers who have not been identified. The notes issued with each slide give the original artist as \"Unknown\".",
                "areas": ["photography", "colour slides"],
                "evidence_refs": [*slide_refs, *entry_refs],
            },
            "name_variants": names,
        }, [UNIDENTIFIED_AGENT, LOT, *(object_id(number) for number in slides)], [*slide_refs, *entry_refs], reviewed=args.get("reviewed", False))
        finish(relative, payload)

    for number in BUILT:
        artist, display, status, earliest, latest = WORKS[number]
        oid = object_id(number)
        wid = work_id(number)
        if bindings["WORK"].get(oid) != wid:
            raise ValueError(f"Work identity binding for {oid} must be {wid}")
        observation_id = bindings["WORK_LIFECYCLE_OBSERVATION"].get(f"{wid}:accessioned")
        if observation_id is None:
            raise ValueError(f"missing lifecycle observation binding for {wid}")
        obj = m.load_json(m.ROOT / BASE / "objects" / f"{oid}.json")["payload"]
        reading = readings[oid]
        mint = reading["mint"]
        oe = m.evidence("Object entry", f"{BASE}/public/{oid}.md", CONSTRUCTED_AT, "E")
        oev = m.evidence("Object record", f"{BASE}/objects/{oid}.json", CONSTRUCTED_AT, "B")
        refs = [LOT, CERT, GAA, oid, artist, ACCESSION, COLLECTION, GIFT_PROGRAM]
        profile = {
            "profile_type": "WORK",
            "title": obj["title"],
            "creator_entity_ids": [artist],
            "creation_date": {"display": display, "status": status, "earliest": earliest, "latest": latest, "evidence_refs": [oev]},
            "medium": obj["medium"],
            "work_lifecycle_status": "accessioned",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "permanent_collection", "as_of": ACCESSIONED_AT, "evidence_refs": [ce]},
            "mint_fact": {
                "status": "verified",
                "as_of": evidence_summary["observed_at"],
                "evidence_refs": [se],
                "notes": f"Minted on {human_date(mint['block_time'])}.",
            },
            "collection_membership": {"status": "permanent_collection", "collection_entity_id": COLLECTION, "accession_entity_ids": [ACCESSION], "source_record_ids": [LOT, CERT, oid], "evidence_refs": [ce]},
            "project_or_series_entity_ids": [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [ACCESSION],
            "lifecycle_observations": [m.lifecycle_observation(observation_id, "accessioned", "accessioned", ACCESSIONED_AT, [CERT, oid], "Given by punk6529 and accessioned on 29 November 2026.", [ce])],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [oev], source_status="verified")],
            "manifestation_references": [m.governed_typed_reference(identity_inventory, "manifestation", oid + ".TOKEN", oid, [se], source_status="verified")],
            "identity_boundary": f"ERC-721 token {reading['token_id']} on Ethereum, {reading['contract_label']}, minted {human_date(mint['block_time'])}",
            "evidence_refs": [oe, oev, ce, se],
        }
        relative, payload = m.entity(wid, "WORK", obj["title"], wid, "/museum/network/works/" + wid, ACCESSIONED_AT, profile, refs, [oe, oev, ce, se], reviewed=args.get("reviewed", False))
        finish(relative, payload)
        relation("ARTIST_CREATES_WORK", artist, wid, {}, [LOT, CERT, oid], [oev, oe])
        relation("ACCESSION_ADMITS_WORK", ACCESSION, wid, {"accession_object_id": oid}, [LOT, CERT, oid], [ce, oev])
        relation("COLLECTION_CONTAINS_WORK", COLLECTION, wid, {"collection_membership_status": "permanent_collection"}, [LOT, CERT, oid], [ce, oev])

    # The shared accession entity: extend it when another Assembly batch built it, create it otherwise.
    accession_id = bindings["ACCESSION"].get(LOT)
    if accession_id != ACCESSION:
        raise ValueError(f"accession identity binding for {LOT} must be {ACCESSION}")
    accession_path = f"records/entities/{ACCESSION}.json"
    if accession_path in records:
        payload = records.pop(accession_path)["payload"]
        payload["profile"]["admitted_work_entity_ids"] = sorted(set(payload["profile"]["admitted_work_entity_ids"]) | set(WORK_IDS))
        payload["references"] = sorted(set(payload["references"]) | set(WORK_IDS))
        payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | set(WORK_IDS))
        records[accession_path] = m.finalize(payload, accession_path, False, None)
    else:
        relative, payload = m.entity(
            ACCESSION, "ACCESSION", "The Assembly Collection, Gift of punk6529, 2026", None, None, ACCESSIONED_AT,
            {"profile_type": "ACCESSION", "accession_number": LOT, "accession_status": "complete", "admitted_work_entity_ids": WORK_IDS, "source_accession_record_id": LOT, "evidence_refs": [ce]},
            [LOT, CERT, GAA, *WORK_IDS], [ce])
        finish(relative, payload)

    # The permanent Collection lists every admitted Work.
    collection_path = f"records/entities/{COLLECTION}.json"
    payload = records.pop(collection_path)["payload"]
    payload["profile"]["admitted_work_entity_ids"] = sorted(set(payload["profile"]["admitted_work_entity_ids"]) | set(WORK_IDS))
    if payload["record_version"] == "1.0.0":
        payload["record_version"] = "1.1.0"
    payload["references"] = sorted(set(payload["references"]) | {LOT, CERT})
    payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | {LOT, CERT})
    if ce not in payload["evidence_refs"]:
        payload["evidence_refs"].append(ce)
    if ce not in payload["profile"]["evidence_refs"]:
        payload["profile"]["evidence_refs"].append(ce)
    records[collection_path] = m.finalize(payload, collection_path, False, None)
