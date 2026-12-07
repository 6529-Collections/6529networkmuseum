"""Acquisition titles and the day each acquisition entered the Collection.

An acquisition's title names what was acquired: a single work takes the work's
own title, and a group keeps its curatorial name. The method of acquisition
appears in the label and the credit line, not in the title. Three Curated
Acquisitions and the Salgado accession took their new titles in their
generators (``migrate_public_entities.py`` and ``salgado_public_entities.py``);
``RETITLED`` lists them with their earlier titles.

Each Curated Acquisition carries ``collection_entry``. For a lot the Museum
holds, ``entered_on`` is the UTC date of the block of the last custody receipt
recorded in the lot's authorization record, the day the Museum held every work
of the lot. For an acquisition whose works the Museum does not hold yet,
``entered_on`` is null and ``decided_on`` is the UTC date of the decision that
selected or authorized the works. ``as_of`` is the exact time behind the date.

The amended records form their own review scope: they carry this module's
constructor and a new record version, and stay review-pending until that scope
is reviewed.
"""

from __future__ import annotations

import copy
import datetime
from typing import Any

ACTOR = "claude-code-task:acquisition-titles-dates-2026-12-07"
CONSTRUCTED_AT = "2026-12-07T12:00:00Z"

# Records retitled in this change, with the title each carried before.
RETITLED: dict[str, str] = {
    "6529NM-CA-2026-004": "A Gift of Themes and Variations #210",
    "6529NM-CA-2026-006": "A Community-Funded Acquisition of MAX PAIN #4188/7394",
    "6529NM-CA-2026-008": "The purchase of Chromie Squiggle #6529",
    "6529NM-ACC-ENT-0004": "Gift of six photographs by Sebastião Salgado, 2026",
}

# Curated Acquisitions whose works the Museum holds: (entity, lot, authorization
# record, finalized custody evidence package or None).
HELD: tuple[tuple[str, str, str, str | None], ...] = (
    ("6529NM-CA-2026-001", "6529NM.2026.001", "gift-acceptance-authorization.json", None),
    ("6529NM-CA-2026-003", "6529NM.2026.002", "gift-acceptance-authorization.json", "evidence/magnum-75-custody/summary.json"),
    ("6529NM-CA-2026-004", "6529NM.2026.003", "gift-acceptance-authorization.json", "evidence/vera-molnar-210-custody/summary.json"),
    ("6529NM-CA-2026-005", "6529NM.2026.005", "gift-acceptance-authorization.json", "evidence/salgado-amazonia-custody/summary.json"),
    ("6529NM-CA-2026-006", "6529NM.2026.004", "acquisition-authorization.json", "evidence/xcopy-max-pain-4188-custody/summary.json"),
    ("6529NM-CA-2026-007", "6529NM.2026.007", "gift-acceptance-authorization.json", "evidence/assembly-collection-custody/summary.json"),
    ("6529NM-CA-2026-008", "6529NM.2026.006", "acquisition-authorization.json", "evidence/chromie-squiggle-6529-custody/summary.json"),
)

# Keys and Gates: the Wave's vote closed on 9 July 2026 and placed sixteen
# photographs; none is minted, so the Museum holds none of them.
KEYS_AND_GATES = "6529NM-CA-2026-002"
KEYS_AND_GATES_DECIDED_AT = "2026-07-09T12:00:00Z"
KEYS_AND_GATES_SELECTION = "records/programs/6529NM-AP-01/selected-works.json"
# The payment record of 4 December 2026: all sixteen places are paid for, and none is minted.
KEYS_AND_GATES_PAYMENTS = "records/programs/6529NM-AP-01/public/place-10-payment-amendment-2026-12-04.md"
KEYS_AND_GATES_PAYMENTS_AT = "2026-12-04T23:30:00Z"


def amended_record_ids() -> tuple[str, ...]:
    return tuple(sorted({entity_id for entity_id, *_ in HELD} | {KEYS_AND_GATES} | set(RETITLED)))


def utc_date(timestamp: str) -> str:
    return datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(datetime.timezone.utc).date().isoformat()


def clock(timestamp: str) -> str:
    return datetime.datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(datetime.timezone.utc).strftime("%H:%M:%S")


def count(number: int) -> str:
    words = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")
    return words[number - 1] if 1 <= number <= len(words) else str(number)


def bump_minor(version: str) -> str:
    major, minor, _patch = (int(part) for part in version.split("."))
    return f"{major}.{minor + 1}.0"


def custody_receipts(m: Any, lot: str, authorization: str) -> tuple[str, list[dict[str, Any]], dict[str, Any]]:
    path = f"records/accessions/{lot}/{authorization}"
    payload = m.load_json(m.ROOT / path)["payload"]
    receipts = payload.get("custody_receipts") or [payload["custody_receipt"]]
    return path, sorted(receipts, key=lambda row: (row["block_number"], row["transaction_hash"])), payload


def held_entry(m: Any, lot: str, authorization: str, custody_evidence: str | None) -> dict[str, Any]:
    path, receipts, payload = custody_receipts(m, lot, authorization)
    first, last = receipts[0], receipts[-1]
    as_of = last["block_time"]
    works = len(payload["assets"])
    subject = "The work" if works == 1 else f"The {count(works)} works"
    if len(receipts) == 1:
        notes = (f"{subject} reached the Museum's address in transaction {last['transaction_hash']}, "
                 f"block {last['block_number']}, at {clock(as_of)} UTC.")
    else:
        notes = (f"{subject} reached the Museum's address in {count(len(receipts))} transactions between "
                 f"{clock(first['block_time'])} and {clock(as_of)} UTC. The last was transaction "
                 f"{last['transaction_hash']}, block {last['block_number']}.")
    refs = [m.evidence("Custody receipt in the authorization record", path, payload["observed_at"], "B")]
    if custody_evidence:
        observed = m.load_json(m.ROOT / custody_evidence)["observed_at"]
        refs.append(m.evidence("Transfers to the Museum read from Ethereum", custody_evidence, observed, "A"))
    else:
        certificate = f"records/accessions/{lot}/accession-certificate.json"
        observed = m.load_json(m.ROOT / certificate)["payload"]["observed_at"]
        refs.append(m.evidence("Receipt event in the accession certificate", certificate, observed, "B"))
    return {
        "status": "entered",
        "entered_on": utc_date(as_of),
        "decided_on": None,
        "as_of": as_of,
        "evidence_refs": refs,
        "notes": notes,
    }


def keys_and_gates_entry(m: Any) -> dict[str, Any]:
    selection = m.load_json(m.ROOT / KEYS_AND_GATES_SELECTION)
    if {row["decision_at"] for row in selection["works"]} != {KEYS_AND_GATES_DECIDED_AT}:
        raise ValueError("Keys and Gates selected works no longer share one decision time")
    return {
        "status": "not_entered",
        "entered_on": None,
        "decided_on": utc_date(KEYS_AND_GATES_DECIDED_AT),
        "as_of": KEYS_AND_GATES_DECIDED_AT,
        "evidence_refs": [
            m.evidence("Keys and Gates selected works", KEYS_AND_GATES_SELECTION, selection["as_of"], "B"),
            m.evidence("Keys and Gates payments, none minted", KEYS_AND_GATES_PAYMENTS, KEYS_AND_GATES_PAYMENTS_AT, "B"),
        ],
        "notes": ("Voting in the Keys and Gates Wave closed on 9 July 2026 and placed sixteen photographs. "
                  "None is minted yet, so the Museum holds none of them."),
    }


def add_records(m: Any, records: dict[str, dict[str, Any]], review_arguments: dict[str, Any] | None = None) -> None:
    """Add collection_entry to each Curated Acquisition and restamp the amended records."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    reviewed = bool(args.get("reviewed"))
    entries = {entity_id: held_entry(m, lot, authorization, custody) for entity_id, lot, authorization, custody in HELD}
    entries[KEYS_AND_GATES] = keys_and_gates_entry(m)
    for entity_id in amended_record_ids():
        relative = f"records/entities/{entity_id}.json"
        if relative not in records:
            raise ValueError(f"acquisition title or entry target {entity_id} is not generated")
        payload = copy.deepcopy(records[relative]["payload"])
        if entity_id in RETITLED and payload["preferred_label"] == RETITLED[entity_id]:
            raise ValueError(f"{entity_id} still carries its earlier title")
        if entity_id in entries:
            if payload.get("entity_type") != "CURATED_ACQUISITION":
                raise ValueError(f"{entity_id} is not a CURATED_ACQUISITION")
            payload["profile"]["collection_entry"] = entries[entity_id]
        payload["record_version"] = bump_minor(payload["record_version"])
        payload["constructor"] = {"id": ACTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT}
        for field in ("created_at", "observed_at", "effective_at"):
            payload[field] = CONSTRUCTED_AT
        status = "published" if reviewed else "review_pending"
        payload["entity_status"] = status
        payload["status_observation"]["status_label"] = status
        payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
        payload["reviewer"] = None
        payload["record_status"] = "review_pending"
        payload["review_status"] = "pending_independent_review"
        records[relative] = m.finalize(payload, relative, **args)
