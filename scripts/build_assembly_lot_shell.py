#!/usr/bin/env python3
"""Build the lot-shell records for The Assembly Collection, 6529NM.2026.007.

The builder reads the retained Wave readback and custody evidence and writes:

* the Wave status observation for proposal ``6529NM-PG-2026-004``;
* Gift Acceptance Authorization ``6529NM.2026.007.GAA-01``;
* the accession lot statement ``6529NM.2026.007``;
* the lot's row in the accession register;
* accession certificate ``6529NM-ACC-2026-007``, with one executed title
  binding per object from the donor's signed Deed of Gift
  (``6529NM.2026.007.TITLE-01``) to the transfer that delivered it;
* the public gift schedule bound to the delivery transactions.

The lot is accessioned.  Its completion gate stays open for the object,
rights, technical, preservation and display records and for independent
review.

``--check`` verifies that every output is current without writing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from canonical import canonicalize
from validate import keccak256


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/6529-Collections/6529networkmuseum"
LOT_ID = "6529NM.2026.007"
LOT_DIR = ROOT / "records" / "accessions" / LOT_ID
PROPOSAL_ID = "6529NM-PG-2026-004"
PROPOSAL_DIR = ROOT / "records" / "proposed-gifts" / PROPOSAL_ID
OBSERVATION_ID = "6529NM-WAVE-OBS-2026-11-29-004"
GAA_ID = f"{LOT_ID}.GAA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
TITLE_INSTRUMENT_ID = f"{LOT_ID}.TITLE-01"
WAVE_SUMMARY = ROOT / "evidence" / "assembly-collection-wave" / "summary.json"
DEED_SUMMARY = ROOT / "evidence" / "title-instruments" / "punk6529-deed-of-gift-2026-11-29" / "signature.json"
DEED_ID = "6529NM-DEED-2026-11-29-01"
LIST_OF_WORKS = ROOT / "evidence" / "assembly-collection-catalogue" / "list-of-works.json"
# Assembly's catalogue supplied with the gift: described, not reproduced (third-party text).
DONOR_CATALOGUE = ROOT / "evidence" / "assembly-collection-catalogue" / "donor-catalogue.json"
DEED_PUBLICATION = "https://etherscan.io/verifySig/343925"
CUSTODY_SUMMARY = ROOT / "evidence" / "assembly-collection-custody" / "summary.json"
REGISTER = ROOT / "records" / "accessions" / "register.json"
# The Wave decision record for serial 1623969, when it is on the branch.
GOVERNANCE_DECISION_ID = "6529NM-GOV-1623969"
GOVERNANCE_DECISION = ROOT / "records" / "governance" / f"{GOVERNANCE_DECISION_ID}.json"
WAVE_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
MUSEUM_ADDRESS_CHECKSUM = "0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c"
DONOR_ADDRESS_CHECKSUM = "0x6DAA633C23615a29471dEaFae351727867E7dAD1"
CANONICALIZATION_ID = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
ZERO_HASH = "0x" + "0" * 64
SCHEMA_IDS = {
    "WAVE_STATUS_OBSERVATION": "0xfe0b5244859ffb994766ff3aeace88f12961e07bb97941c647044327737c9be1",
    "GIFT_ACCEPTANCE_AUTHORIZATION": "0x7510665c925fc6035d6639597770cd6604376c7ab589e876ae5a40dc88d2778c",
    "ACCESSION_LOT": "0xefb854ed3d30d5f3c03815c8b8abc70ae24738b2712e2cfd3a228a8c811939d4",
    "ACCESSION": "0xc04bb48f95c8db4fe7f26a20106533f987003843f2fed36fd6d89f207ddfbd86",
}
# The time this lot shell was constructed from the evidence observed earlier
# the same day.  Formal acceptance takes effect at this time.
CONSTRUCTED_AT = "2026-11-29T13:30:00.000Z"
CONSTRUCTOR_ID = "claude-task:assembly-lot-shell-2026-11-29"
# The time the accession certificate was constructed, after the Museum verified
# the donor's signature on the Deed of Gift.
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
CUSTODIAN = "networkmuseum.6529.eth"
# The commit that merged the register revision superseded when this lot's row
# was first appended.  Pass --prior-register-commit when rebuilding the row on
# top of a later register revision.
PRIOR_REGISTER_REVIEW_COMMIT = "2545700a6eebecae51af6877e1dfcc82ead6ee7b"
NON_EFFECTS = [
    "acceptance_not_established",
    "transfer_not_established",
    "title_not_established",
    "custody_not_established",
    "rights_not_established",
    "technical_not_established",
    "preservation_not_established",
    "accession_not_established",
    "collection_membership_not_established",
]
COMPLETION_BLOCKERS = [
    "object_records_6529NM.2026.007.001_to_160",
    "rights_records",
    "technical_and_condition_review",
    "preservation_records",
    "display_media_derivatives",
    "independent_review",
]


def decision_ids() -> list[str]:
    return [GOVERNANCE_DECISION_ID] if GOVERNANCE_DECISION.is_file() else []


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return value


def file_sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def blob(path: Path) -> str:
    return f"{REPO}/blob/main/{path.relative_to(ROOT).as_posix()}"


def payload_sha(payload: dict[str, Any]) -> str:
    material = {key: value for key, value in payload.items() if key != "payload_sha256"}
    return "sha256:" + hashlib.sha256(canonicalize(material)).hexdigest()


def subject_hash(record_type: str, subject_id: str) -> str:
    material = f"6529networkmuseum.subject.{record_type.lower()}.v1:{subject_id}".encode()
    return "0x" + keccak256(material).hex()


def unix_seconds(value: str) -> int:
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def seal(path: Path, payload: dict[str, Any]) -> bytes:
    payload["payload_sha256"] = payload_sha(payload)
    record_type = str(payload["record_type"])
    envelope = {
        "recordType": record_type,
        "subjectId": subject_hash(record_type, str(payload["subject_id"])),
        "contentHash": {
            "algorithm": 1,
            "digest": "0x" + keccak256(canonicalize(payload)).hex(),
            "canonicalizationId": CANONICALIZATION_ID,
        },
        "uri": blob(path),
        "schemaId": SCHEMA_IDS[record_type],
        "signatureScheme": ZERO_HASH,
        "signatureHash": {"algorithm": 2, "digest": ZERO_HASH, "canonicalizationId": CANONICALIZATION_ID},
        "effectiveAt": unix_seconds(str(payload["effective_at"])),
    }
    record = {"$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json", "envelope": envelope, "payload": payload}
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def pending_review(payload: dict[str, Any]) -> dict[str, Any]:
    payload["reviewer"] = None
    payload["record_status"] = "review_pending"
    payload["review_status"] = "pending_independent_review"
    return payload


def constructor(observed_at: str) -> dict[str, str]:
    return {"id": CONSTRUCTOR_ID, "observed_at": observed_at, "role": "constructor"}


def wave_observation(wave: dict[str, Any]) -> dict[str, Any]:
    drop = wave["drop"]
    observed_at = str(wave["observed_at"])
    return pending_review(
        {
            "api_reported_is_signed": drop["is_signed"],
            "constructor": constructor(observed_at),
            "created_at": observed_at,
            "drop_id": drop["drop_id"],
            "drop_type": drop["drop_type"],
            "effective_at": observed_at,
            "evidence_refs": [
                {
                    "evidence_class": "B",
                    "label": "Result of the vote and the five parts of the proposal, read from the public Wave record on 29 November 2026",
                    "observed_at": observed_at,
                    "sha256": file_sha256(WAVE_SUMMARY),
                    "uri": blob(WAVE_SUMMARY),
                }
            ],
            "non_effects": NON_EFFECTS,
            "observation_id": OBSERVATION_ID,
            "observation_method": "wave_api_status_readback",
            "observed_at": observed_at,
            "prior_observation": {
                # The Museum did not read the drop while it was open.  This is
                # the drop's state at publication, at the creation time the
                # API reports; see the PG-2026-004 status amendment.
                "observed_at": drop["created_at"],
                "source_record_id": PROPOSAL_ID,
                "source_record_path": None,
                "source_repository_visibility": "complete_manifest_only",
                "source_status": "PARTICIPATORY",
                "source_url": WAVE_URL,
            },
            "proposal_id": PROPOSAL_ID,
            "rater_count": drop["raters_count"],
            "rating": drop["rating"],
            "realtime_rating": drop["realtime_rating"],
            "record_id": OBSERVATION_ID,
            "record_type": "WAVE_STATUS_OBSERVATION",
            "record_version": "1.0.0",
            "references": [PROPOSAL_ID],
            "schema_id": SCHEMA_IDS["WAVE_STATUS_OBSERVATION"],
            "selection_effect": "selected_by_museum_wave_acquisition_review_in_progress",
            "serial_no": drop["serial_no"],
            "source": {"source_record_ids": [PROPOSAL_ID]},
            "source_record_ids": [PROPOSAL_ID],
            "source_status": drop["drop_type"],
            "source_url": WAVE_URL,
            "subject_id": OBSERVATION_ID,
            "visibility": "public",
            "wave_id": "5f207393-5418-4a75-8738-e40edb44a94d",
        }
    )


def deed_ref() -> dict[str, Any]:
    deed = load(DEED_SUMMARY)
    return {
        "evidence_class": "B",
        "label": "Deed of Gift signed by punk6529, with the check of its signature",
        "observed_at": str(deed["verification"]["verified_at"]),
        "sha256": file_sha256(DEED_SUMMARY),
        "uri": blob(DEED_SUMMARY),
    }


def evidence_refs(wave: dict[str, Any], custody: dict[str, Any], *, deed: bool = False) -> list[dict[str, Any]]:
    refs = [
        {
            "evidence_class": "B",
            "label": "Result of the vote and the five parts of the proposal, read from the public Wave record on 29 November 2026",
            "observed_at": str(wave["observed_at"]),
            "sha256": file_sha256(WAVE_SUMMARY),
            "uri": blob(WAVE_SUMMARY),
        },
        {
            "evidence_class": "A",
            "label": "Delivery receipts for all 160 tokens, and the Museum's holdings at block 26,521,091",
            "observed_at": str(custody["observed_at"]),
            "sha256": file_sha256(CUSTODY_SUMMARY),
            "uri": blob(CUSTODY_SUMMARY),
        },
    ]
    if deed:
        refs.append(deed_ref())
    return refs


def donor_catalogue_ref() -> dict[str, Any]:
    catalogue = load(DONOR_CATALOGUE)
    return {
        "evidence_class": "D",
        "label": "Assembly, The Assembly Collection: the catalogue Assembly supplied with the gift, described and compared with the records",
        "observed_at": str(catalogue["observed_at"]),
        "sha256": file_sha256(DONOR_CATALOGUE),
        "uri": blob(DONOR_CATALOGUE),
    }


def governing_basis(wave: dict[str, Any]) -> list[dict[str, Any]]:
    drop = wave["drop"]
    return [
        {
            "basis_type": "wave_governance_decision",
            "decision_id": OBSERVATION_ID,
            "drop_id": drop["drop_id"],
            "effect_basis": "direct_wave_observation",
            "governance_effect": "adopted",
            "governance_effect_basis": f"The Wave API records the exact proposal as WINNER, decided at {drop['decision_time']}.",
            "governance_record_ref": OBSERVATION_ID,
            "live_api_field": "drop_type",
            "live_api_observed_at": str(wave["observed_at"]),
            "live_api_status": drop["drop_type"],
            "observed_at": str(wave["observed_at"]),
            "observed_wave_status": drop["drop_type"],
            "source_uri": WAVE_URL,
            "title": drop["title"],
            "wave_serial": drop["serial_no"],
        }
    ]


def gift_acceptance(wave: dict[str, Any], custody: dict[str, Any]) -> dict[str, Any]:
    objects = custody["objects"]
    return pending_review(
        {
            "acquisition_method": "donation",
            "assets": [
                {
                    "caip19": item["caip19"],
                    "contract": item["contract"],
                    "custody_receipt_log": item["log_index"],
                    "object_id": item["object_id"],
                    "title": item["schedule_title"],
                    "token_id": item["token_id"],
                }
                for item in objects
            ],
            "authorization_id": GAA_ID,
            "authorization_kind": "gift_acceptance_and_accession_authorization",
            "authorization_status": "formally_accepted",
            "completion_blockers": COMPLETION_BLOCKERS,
            "completion_boundary": {
                "accession_status": "not_complete",
                "condition": "pending",
                "current_state": "accessioned",
                "external_work_accession_certificate": "executed",
                "independent_review": "pending",
                "preservation": "pending",
                "rights": "pending",
                "title_binding": "executed",
            },
            "consideration": {
                "statement": "The Museum paid nothing for the gift.",
                "status": "none",
            },
            "constructor": constructor(CONSTRUCTED_AT),
            "created_at": CONSTRUCTED_AT,
            "custody_receipts": [
                {
                    "block_number": receipt["block_number"],
                    "block_time": receipt["block_time"],
                    "custody_ens": "networkmuseum.6529.eth",
                    "from": receipt["transaction_from"],
                    "logs": receipt["logs"],
                    "receipt_status": receipt["receipt_status"],
                    "to": custody["museum_address"],
                    "transaction_hash": receipt["transaction_hash"],
                    "transfer_count": receipt["transfer_count"],
                }
                for receipt in custody["transactions"]
            ],
            "donor_authority_declaration": {
                "authentication": "The adopted proposal, the donor's statement in the Museum Wave (serial 1623999) and the delivery of every scheduled token from the donor address corroborate one another.",
                "limitations": [
                    "Token custody is separate from copyright, which stays with each work's rights holder.",
                    "Title passes by the donor's signed Deed of Gift, 6529NM.2026.007.TITLE-01, bound to each delivery transfer in accession certificate 6529NM-ACC-2026-007.",
                    "Earlier owners of each token, before the donor, are not traced.",
                ],
                "source_type": "user_supplied_donor_and_authority_fact",
                "statement": "punk6529 offered the 160 tokens listed in proposal 1623969 as one unrestricted gift, credited \"Gift of punk6529, 2026\", and delivered them from the donor's address to the Museum's in forty-eight transactions on 29 November 2026.",
            },
            "donor_public_credit": "Gift of punk6529, 2026",
            "effective_at": CONSTRUCTED_AT,
            "evidence_refs": evidence_refs(wave, custody, deed=True),
            "formal_acceptance_date": CONSTRUCTED_AT,
            "governing_basis": governing_basis(wave),
            "institutional_decision_authority": {
                "authority_basis": "user_authorized_institutional_decision",
                "decision_status": "formally_accepted",
                "documentation_qa_status": "pending_independent_review",
                "effective_at": CONSTRUCTED_AT,
                "publication_semantics": "The Museum formally accepts the gift through this record. Accession certificate 6529NM-ACC-2026-007 binds the donor's signed Deed of Gift, 6529NM.2026.007.TITLE-01, to each delivery transfer.",
            },
            "non_claims": [
                "Copyright stays with each work's holder.",
                "Open: object, rights, technical, preservation and display records.",
                "The Museum gives no valuation of the gift.",
            ],
            "observed_at": ACCESSIONED_AT,
            "outcome": "formally_accepted_gift_and_accession_authorization",
            "permanent_collection_intent": "The Museum accepts the 160 scheduled tokens for the permanent Collection as one gift, to be catalogued, displayed, studied and preserved as individual works within the Assembly Collection.",
            "record_id": GAA_ID,
            "record_type": "GIFT_ACCEPTANCE_AUTHORIZATION",
            "record_version": "1.0.0",
            "references": [PROPOSAL_ID, OBSERVATION_ID, *decision_ids(), CERTIFICATE_ID],
            "schema_id": SCHEMA_IDS["GIFT_ACCEPTANCE_AUTHORIZATION"],
            "source": {"source_record_ids": [PROPOSAL_ID, OBSERVATION_ID, *decision_ids()]},
            "subject_id": LOT_ID,
            "visibility": "public",
        }
    )


def lot_statement(wave: dict[str, Any], custody: dict[str, Any]) -> dict[str, Any]:
    return pending_review(
        {
            "acceptance_date": CONSTRUCTED_AT,
            "accession_number": LOT_ID,
            "accession_status": "not_complete",
            "acquisition_method": "donation",
            "constructor": constructor(CONSTRUCTED_AT),
            "created_at": CONSTRUCTED_AT,
            "effective_at": CONSTRUCTED_AT,
            "evidence_grade": "A/B",
            "evidence_refs": [*evidence_refs(wave, custody, deed=True), donor_catalogue_ref()],
            "formal_acceptance_date": CONSTRUCTED_AT,
            "formal_acceptance_status": "formally_accepted",
            "gift_acceptance_authorization_record": GAA_ID,
            "governing_references": [*decision_ids(), OBSERVATION_ID, GAA_ID],
            "intake_status": "accessioned",
            "non_claims": [
                "Open: object, rights, technical, preservation and display records.",
                "Copyright stays with each work's holder.",
                "The gift acceptance record keeps the titles printed in proposal 1623969; the list of works gives catalogue titles.",
            ],
            "object_ids": [item["object_id"] for item in custody["objects"]],
            "observed_at": ACCESSIONED_AT,
            "record_id": LOT_ID,
            "record_type": "ACCESSION_LOT",
            "record_version": "1.0.0",
            "references": [PROPOSAL_ID, *decision_ids(), OBSERVATION_ID, GAA_ID, CERTIFICATE_ID],
            "remaining_gates": COMPLETION_BLOCKERS,
            "schema_id": SCHEMA_IDS["ACCESSION_LOT"],
            "source": {"source_record_ids": [PROPOSAL_ID, *decision_ids(), OBSERVATION_ID, GAA_ID]},
            "subject_id": LOT_ID,
            "visibility": "public",
        }
    )


def accession_certificate(wave: dict[str, Any], custody: dict[str, Any]) -> dict[str, Any]:
    deed = load(DEED_SUMMARY)
    instrument_sha256 = str(deed["message_sha256"])
    title_bound_at = str(deed["verification"]["verified_at"])
    objects = custody["objects"]
    museum = str(custody["museum_address"])
    donor = str(custody["donor_address"])
    window = custody["delivery_window"]
    custody_ref = evidence_refs(wave, custody)[1]
    return pending_review(
        {
            "acceptance_date": CONSTRUCTED_AT,
            "accession_number": LOT_ID,
            "acquiring_institution": "6529 Network Museum",
            "acquisition_method": "donation",
            "constructor": constructor(ACCESSIONED_AT),
            "created_at": ACCESSIONED_AT,
            "effective_at": ACCESSIONED_AT,
            "events": [
                {
                    "authority_reference": GAA_ID,
                    "event_name": "delivery_of_160_tokens_in_48_transactions",
                    "event_semantics": f"The 160 tokens were delivered between {window['first_block_time']} and {window['last_block_time']}; the event time is the last delivery.",
                    "event_type": "receipt",
                    "evidence_refs": [custody_ref],
                    "occurred_at": str(window["last_block_time"]),
                    "source_occurred_at": str(window["first_block_time"]),
                },
                {
                    "authority_reference": GAA_ID,
                    "event_name": "formal_gift_acceptance",
                    "event_type": "acceptance",
                    "evidence_refs": [evidence_refs(wave, custody)[0]],
                    "occurred_at": CONSTRUCTED_AT,
                },
                {
                    "authority_reference": GAA_ID,
                    "event_name": "donation_acquisition",
                    "event_type": "acquisition",
                    "evidence_refs": [
                        {
                            "evidence_class": "B",
                            "label": "Gift acceptance authorization",
                            "observed_at": CONSTRUCTED_AT,
                            "uri": blob(LOT_DIR / "gift-acceptance-authorization.json"),
                        }
                    ],
                    "occurred_at": CONSTRUCTED_AT,
                },
                {
                    "authority_reference": CERTIFICATE_ID,
                    "event_name": "deed_of_gift_title_binding",
                    "event_semantics": "The Deed of Gift (6529NM-DEED-2026-11-29-01) is dated 29 November 2026. The event time is when its signature was verified against the donor address that made the 48 delivery transfers.",
                    "event_type": "title_passage",
                    "evidence_refs": [deed_ref()],
                    "instrument": {
                        "custodian_reference": CUSTODIAN,
                        "kind": "off_chain_instrument",
                        "reference": TITLE_INSTRUMENT_ID,
                        "sha256": instrument_sha256,
                        "uri": DEED_PUBLICATION,
                    },
                    "occurred_at": title_bound_at,
                },
                {
                    "authority_reference": GAA_ID,
                    "custody_paths": [
                        {
                            "custodian_reference": CUSTODIAN,
                            "from": donor,
                            "kind": "onchain_token",
                            "object_id": item["object_id"],
                            "to": museum,
                        }
                        for item in objects
                    ],
                    "event_name": "institutional_custody_registration",
                    "event_type": "custody_receipt",
                    "evidence_refs": [custody_ref],
                    "occurred_at": ACCESSIONED_AT,
                },
                {
                    "authority_reference": CERTIFICATE_ID,
                    "event_name": "permanent_collection_accession",
                    "event_type": "accession",
                    "evidence_refs": [
                        {
                            "evidence_class": "B",
                            "label": "Accession certificate",
                            "observed_at": ACCESSIONED_AT,
                            "uri": blob(LOT_DIR / "accession-certificate.json"),
                        }
                    ],
                    "occurred_at": ACCESSIONED_AT,
                },
            ],
            "evidence_refs": evidence_refs(wave, custody, deed=True),
            "object_ids": [item["object_id"] for item in objects],
            "observed_at": ACCESSIONED_AT,
            "ongoing_stewardship_actions": [
                "write an object, technical and rights record for each of the 160 works",
                "retain each work's metadata and media with fixity",
                "publish display derivatives for every work",
                "complete independent review of the lot",
            ],
            "record_id": CERTIFICATE_ID,
            "record_type": "ACCESSION",
            "record_version": "1.0.0",
            "references": [LOT_ID, GAA_ID, *decision_ids()],
            "review_outcomes": {
                "condition_and_technical": "Not examined.",
                "curatorial": "Collection statement published 29 November 2026. No entries for single works.",
                "display": "No display images.",
                "identity_and_custody": f"All 160 tokens held by the Museum at finalized block {custody['finalized_block']['number']:,}.",
                "independent_review": "Not reviewed.",
                "institutional_authority": "Formally accepted on 29 November 2026.",
                "preservation": "No preservation record.",
                "provenance": "Delivery from the donor confirmed for all 160 tokens. Earlier owners not traced.",
                "rights": "No rights records.",
                "title": "Passed by the donor's signed Deed of Gift, tied to each delivery.",
            },
            "schema_id": SCHEMA_IDS["ACCESSION"],
            "source": {
                "custody_evidence": "evidence/assembly-collection-custody/summary.json",
                "gift_acceptance_authorization": GAA_ID,
                "proposal": PROPOSAL_ID,
                "title_basis": "Deed of Gift signed by the donor address 0x6daa633c23615a29471deafae351727867e7dad1, by punk6529, personally and as authorized signatory of 6529 Holdings LLC and its subsidiaries.",
                "title_evidence": "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signature.json",
                "title_instrument_deed": DEED_ID,
            },
            "subject_id": LOT_ID,
            "title_bindings": [
                {
                    "basis": f"Deed of Gift {DEED_ID}, recorded for this lot as {TITLE_INSTRUMENT_ID}, gives the right, title and interest that punk6529, 6529 Holdings LLC and its subsidiaries held in the work; this transfer delivered it to the Museum.",
                    "block_number": item["block_number"],
                    "bound_at": title_bound_at,
                    "custodian_reference": CUSTODIAN,
                    "from": donor,
                    "instrument_sha256": instrument_sha256,
                    "object_id": item["object_id"],
                    "status": "executed",
                    "to": museum,
                    "transfer_transaction": item["transaction_hash"],
                }
                for item in objects
            ],
            "visibility": "public",
        }
    )


def register_row(custody: dict[str, Any]) -> dict[str, Any]:
    finalized = custody["finalized_block"]
    return {
        "accession_lot_id": LOT_ID,
        "preferred_title": "The Assembly Collection",
        "object_count": len(custody["objects"]),
        "donation_status": "formally_accepted",
        "accession_status": "accessioned",
        "formal_acceptance_status": "formally_accepted",
        "gift_acceptance_authorization_record": GAA_ID,
        "donor_public_credit": "Gift of punk6529, 2026",
        "custody": {
            "ens": "networkmuseum.6529.eth",
            "chain_id": "eip155:1",
            "address": MUSEUM_ADDRESS_CHECKSUM,
            "observed_at": custody["observed_at"],
            "finalized_block": finalized["number"],
            "finalized_block_hash": finalized["hash"],
            "token_count": len(custody["objects"]),
            "evidence_class": "A",
        },
        "receipt_events": [
            {
                "transaction_hash": item["transaction_hash"],
                "block_number": item["block_number"],
                "block_time": item["block_time"],
                "from": DONOR_ADDRESS_CHECKSUM,
                "to": MUSEUM_ADDRESS_CHECKSUM,
                "transfer_count": 1,
                "receipt_status": "0x1",
                "evidence_class": "A",
                "token_id": item["token_id"],
                "log_index": item["log_index"],
            }
            for item in custody["objects"]
        ],
        "evidence_refs": [
            f"records/accessions/{LOT_ID}/accession-certificate.json",
            f"records/accessions/{LOT_ID}/gift-acceptance-authorization.json",
            f"records/accessions/{LOT_ID}/accession-statement.json",
            "evidence/assembly-collection-wave/summary.json",
            "evidence/assembly-collection-custody/summary.json",
            "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signature.json",
        ],
        "completion_limits": COMPLETION_BLOCKERS,
        "accession_certificate_record": CERTIFICATE_ID,
        "ongoing_stewardship_actions": [
            "Write an object, technical and rights record for each of the 160 works.",
            "Retain each work's metadata and media with fixity and publish display derivatives for every work.",
            "Complete independent review of the lot and object records.",
        ],
    }


def canonical_payload_hash(record: dict[str, Any]) -> str:
    material = {key: value for key, value in record.items() if key != "record_control"}
    encoded = json.dumps(material, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def updated_register(custody: dict[str, Any], prior_register_commit: str) -> bytes:
    register = load(REGISTER)
    row = register_row(custody)
    lots = register["lots"]
    existing = [index for index, lot in enumerate(lots) if lot.get("accession_lot_id") == LOT_ID]
    if existing:
        lots[existing[0]] = row
    else:
        prior_hash = canonical_payload_hash(register)
        revision = int(register["record_control"]["revision"])
        register["amendment_history"].append(
            {
                "revision": revision,
                "superseded_at": ACCESSIONED_AT,
                "supersedes": prior_hash,
                "prior_payload_sha256": prior_hash,
                "prior_review_commit": prior_register_commit,
                "reason": "Appended The Assembly Collection, 160 tokens received, formally accepted and accessioned on 29 November 2026 under certificate 6529NM-ACC-2026-007; object, rights, technical, preservation and display records and independent review remain open.",
            }
        )
        register["record_control"] = {
            "revision": revision + 1,
            "record_status": "constructed",
            "constructor": {"actor_id": CONSTRUCTOR_ID, "role": "constructor", "constructed_at": ACCESSIONED_AT},
            "review": None,
        }
        register["snapshot_at"] = ACCESSIONED_AT
        lots.append(row)
    return (json.dumps(register, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def escape_cell(value: str) -> str:
    return value.replace("\\", "\\\\").replace("|", "\\|").replace("*", "\\*").replace("_", "\\_")


def cell(value: str) -> str:
    """Escape a value for a Markdown table cell, keeping its italics."""
    return value.replace("|", "\\|")


def gift_schedule(custody: dict[str, Any]) -> bytes:
    works = {item["object_id"]: item for item in load(LIST_OF_WORKS)["works"]}
    lines = [
        "# The Assembly Collection: list of works",
        "",
        "The 160 works are listed in the order of the proposal that the Museum Wave chose on 6 November 2026, and that order sets their numbers, 6529NM.2026.007.001 to 6529NM.2026.007.160. All 160 reached the Museum on 29 November 2026.",
        "",
        "All works: Gift of punk6529, 2026.",
        "",
        "| Object number | Artist | Title | Date | Medium |",
        "|---|---|---|---|---|",
    ]
    for item in custody["objects"]:
        work = works[item["object_id"]]
        lines.append(
            f"| {item['object_id']} | {cell(work['artist'])} | {cell(work['title'])} | {cell(work['date'])} | {cell(work['medium'])} |"
        )
    lines += [
        "",
        "## Record",
        "",
        f"Every token came from the donor's address `{DONOR_ADDRESS_CHECKSUM}` to the Museum's address, networkmuseum.6529.eth (`{MUSEUM_ADDRESS_CHECKSUM}`), on 29 November 2026, in forty-eight transactions in Ethereum blocks {custody['delivery_window']['first_block']:,} to {custody['delivery_window']['last_block']:,}. At block {custody['finalized_block']['number']:,} the Museum owned each of the {custody['counts']['erc721_tokens']} ERC-721 tokens and held one unit of each of the fifty-four ERC-1155 tokens. [Receipts, logs and ownership reads](../../../../evidence/assembly-collection-custody/summary.json), each with its SHA-256.",
        "",
        "An artist is named where a token field or the contract names the artist, or where two independent sources agree; otherwise the list reads Unidentified photographer. Titles and dates are those of the object entries, with the series written after the title where the token, the proposal or the collection statement names it. A dash means no date is recorded. [The list's sources](../../../../evidence/assembly-collection-catalogue/list-of-works.json), with the metadata and media checksums for each work.",
        "",
        "| Object number | Token | Delivery transaction | Block | Log |",
        "|---|---|---|---|---|",
    ]
    for item in custody["objects"]:
        lines.append(
            f"| `{item['object_id']}` | `{item['caip19']}` | `{item['transaction_hash']}` | {item['block_number']:,} | {item['log_index']} |"
        )
    lines.append("")
    return "\n".join(lines).encode("utf-8")


def outputs(prior_register_commit: str = PRIOR_REGISTER_REVIEW_COMMIT) -> dict[Path, bytes]:
    wave = load(WAVE_SUMMARY)
    custody = load(CUSTODY_SUMMARY)
    if custody["counts"]["scheduled_tokens"] != 160 or custody["counts"]["delivered_tokens"] != 160:
        raise SystemExit("custody evidence does not cover the 160 scheduled tokens")
    if not all(custody["assertions"].values()):
        raise SystemExit("custody evidence carries a failed assertion")
    observation_path = PROPOSAL_DIR / "wave-status-observation.json"
    gaa_path = LOT_DIR / "gift-acceptance-authorization.json"
    statement_path = LOT_DIR / "accession-statement.json"
    certificate_path = LOT_DIR / "accession-certificate.json"
    return {
        certificate_path: seal(certificate_path, accession_certificate(wave, custody)),
        observation_path: seal(observation_path, wave_observation(wave)),
        gaa_path: seal(gaa_path, gift_acceptance(wave, custody)),
        statement_path: seal(statement_path, lot_statement(wave, custody)),
        REGISTER: updated_register(custody, prior_register_commit),
        LOT_DIR / "public" / "gift-schedule.md": gift_schedule(custody),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--prior-register-commit",
        default=PRIOR_REGISTER_REVIEW_COMMIT,
        help="commit that merged the register revision this lot's row supersedes; used only when the row is appended",
    )
    args = parser.parse_args()
    stale = []
    for path, content in outputs(args.prior_register_commit).items():
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    if stale:
        raise SystemExit("stale Assembly lot-shell records: " + ", ".join(stale))
    print("Assembly lot-shell records are current." if args.check else "Assembly lot-shell records written.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
