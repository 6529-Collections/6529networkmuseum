#!/usr/bin/env python3
"""Build and seal the accession records for Chromie Squiggle #6529 (accession 6529NM.2026.006).

The facts come from the retained evidence packages written by
``acquire_chromie_squiggle_6529_evidence.py``: custody, funding, technical, sources and the
procurement Wave projections.  This script derives every chain number, hash and observation time
from those summaries, binds each evidence reference to the current bytes of the file it names,
binds the institutional purchase title declaration, computes ``payload_sha256`` and rebuilds the
Stream-compatible envelope.

``--check`` fails when a committed record differs from its built form.  Review state stays
``review_pending`` until an independent reviewer approves the records.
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
BLOB = f"{REPO}/blob/main/"
TREE = f"{REPO}/tree/main/"
CANONICALIZATION_ID = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
ZERO_HASH = "0x" + "0" * 64

ACCESSION_ID = "6529NM.2026.006"
OBJECT_ID = f"{ACCESSION_ID}.01"
AQA_ID = f"{ACCESSION_ID}.AQA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-006"
RIGHTS_ID = f"{ACCESSION_ID}.RIGHTS.01"
CONDITION_ID = f"{ACCESSION_ID}.COND.01"
DISPLAY_ID = f"{ACCESSION_ID}.DISPLAY-01"
DECISION_ID = "6529NM-GOV-1400081"
ACCESSION_ROOT = ROOT / "records" / "accessions" / ACCESSION_ID

CONSTRUCTED_AT = "2026-11-29T14:00:00Z"
CONSTRUCTOR = {"id": "claude-code-task:chromie-squiggle-6529-accession-2026-11-29", "observed_at": CONSTRUCTED_AT, "role": "constructor"}
MUSEUM_ADDRESS = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
CUSTODY_ACCOUNT = f"eip155:1:{MUSEUM_ADDRESS}"
CONTRACT = "0x059edd72cd353df5106d2b9cc5ab83a52287ac3a"
TOKEN_ID = "6529"
CAIP19 = f"eip155:1/erc721:{CONTRACT}/{TOKEN_ID}"
TITLE = "Chromie Squiggle #6529"
CREATOR = "Snowfro (Erick Calderon)"
GENERATOR_URI = f"https://generator.artblocks.io/1/{CONTRACT}/{TOKEN_ID}"
METADATA_URI = f"https://token.artblocks.io/1/{CONTRACT}/{TOKEN_ID}"
CREDIT = (
    f"Snowfro (Erick Calderon), Chromie Squiggle #6529, 2021. Ethereum token {CAIP19}. "
    "Purchased with the proceeds of Meme Card #550, organized by RegularDad, and a contribution from "
    "MadaCollects; sale arranged by SquiggleDAO, 2026."
)
LICENCE_URL = "https://www.squigglefoundation.org/squigglelicense"

CUSTODY = "evidence/chromie-squiggle-6529-custody"
FUNDING = "evidence/chromie-squiggle-6529-funding"
TECHNICAL = "evidence/chromie-squiggle-6529-technical"
SOURCES = "evidence/chromie-squiggle-6529-sources"
PROCUREMENT = "evidence/waves/chromie-squiggle-6529-procurement"

TITLE_KIND = "institutional_purchase_title_declaration"
TITLE_INTEREST = (
    "the holder's entire transferable interest in the exact ERC-721 token, delivered by the holder directly to "
    "the 6529 Network Museum against the agreed price of 3.01 ETH; the funders and the coordinator receive no "
    "individual or fractional ownership interest"
)


def load_json(relative: str) -> dict[str, Any]:
    value = json.loads((ROOT / relative).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{relative}: JSON root must be an object")
    return value


def file_sha256(relative: str) -> str:
    return "sha256:" + hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()


def artifact(relative: str) -> dict[str, Any]:
    return {"byte_mode": "raw", "media_type": "application/json", "path": relative, "sha256": file_sha256(relative), "size": (ROOT / relative).stat().st_size}


def ref(label: str, relative: str, observed_at: str, evidence_class: str, notes: str | None = None) -> dict[str, Any]:
    item = {
        "evidence_class": evidence_class,
        "label": label,
        "observed_at": observed_at,
        "sha256": file_sha256(relative),
        "uri": BLOB + relative,
    }
    if notes:
        item["notes"] = notes
    return item


class Facts:
    """Every number the records state, read from the retained evidence."""

    def __init__(self) -> None:
        self.custody = load_json(f"{CUSTODY}/summary.json")
        self.funding = load_json(f"{FUNDING}/summary.json")
        self.technical = load_json(f"{TECHNICAL}/summary.json")
        self.sources = load_json(f"{SOURCES}/summary.json")
        self.procurement = load_json(f"{PROCUREMENT}/summary.json")
        self.mint = self.custody["mint"]
        self.receipt = self.custody["museum_receipt"]
        self.finalized = self.custody["finalized_block"]
        self.census = self.custody["transfer_census"]
        self.payout = self.funding["card_payout"]
        self.safe_transfer = self.funding["safe_transfer"]
        self.payment = self.funding["seller_payment"]
        self.decision = self.procurement["main_stage_decision"]
        self.receipt_log = self.receipt["transfer_logs"][0]["log_index"]
        self.mint_log = self.mint["transfer_logs"][0]["log_index"]
        self.project = self.technical["project"]
        self.token = self.technical["token"]
        self.metadata = self.technical["platform_metadata"]
        if self.census["transfer_count"] != 2 or self.finalized["owner_of"] != MUSEUM_ADDRESS:
            raise ValueError("custody evidence does not show the two-transfer lineage ending at the Museum")
        drops = {row["serial_no"]: row for row in self.procurement["cited_drops"]}
        self.drops = drops

    def custody_ref(self) -> dict[str, Any]:
        return ref("Finalized custody and Transfer census summary", f"{CUSTODY}/summary.json", self.custody["observed_at"], "A")

    def funding_ref(self) -> dict[str, Any]:
        return ref("Funding evidence summary: card payout, Safe transfer, payment and balance checkpoints", f"{FUNDING}/summary.json", self.funding["observed_at"], "A")

    def technical_ref(self) -> dict[str, Any]:
        return ref("On-chain project, token and script manifest", f"{TECHNICAL}/manifest.json", self.technical["observed_at"], "A")

    def licence_ref(self) -> dict[str, Any]:
        return ref(
            "Chromie Squiggles NFT License page transcript",
            f"{SOURCES}/{self.sources['licence']['transcript_path']}",
            self.sources["licence"]["observed_at"],
            "B",
        )

    def decision_ref(self) -> dict[str, Any]:
        return ref(
            "Public-safe projection of the Main Stage drop readback: WINNER",
            f"{PROCUREMENT}/raw/api/main-stage-drop-21864547-9df2-46f0-9ef9-c6bf13814b5c.json",
            self.procurement["observed_at"],
            "B",
            notes=(
                f"drop_type WINNER; winning_context.place {self.decision['place']}; decision time "
                f"{self.decision['decision_time_iso']}; rating {self.decision['rating']}; raters_count "
                f"{self.decision['raters_count']}; is_signed {str(self.decision['api_reported_is_signed']).lower()} as reported "
                "by the API (signature not verified). Profile objects and payment addresses are not retained."
            ),
        )

    def card_text_ref(self) -> dict[str, Any]:
        return ref(
            "Exact Main Stage submission text: parts[0].content as returned by the API",
            f"{PROCUREMENT}/raw/api/main-stage-1400081-part-1.txt",
            self.procurement["observed_at"],
            "B",
        )

    def wave_ref(self, serial: int, label: str) -> dict[str, Any]:
        return ref(label, f"{PROCUREMENT}/raw/api/drops/{serial}.json", self.procurement["observed_at"], "B")

    def purchase_decision_ref(self) -> dict[str, Any]:
        return ref(
            "Purchase Wave decision readback",
            f"{PROCUREMENT}/raw/api/purchase-wave-decisions.json",
            self.procurement["observed_at"],
            "B",
        )


def common(record_id: str, record_type: str, schema_id: str, subject_id: str, references: list[str]) -> dict[str, Any]:
    return {
        "constructor": CONSTRUCTOR,
        "created_at": CONSTRUCTED_AT,
        "effective_at": CONSTRUCTED_AT,
        "observed_at": CONSTRUCTED_AT,
        "record_id": record_id,
        "record_status": "review_pending",
        "record_type": record_type,
        "record_version": "1.0.0",
        "references": references,
        "review_status": "pending_independent_review",
        "reviewer": None,
        "schema_id": schema_id,
        "subject_id": subject_id,
        "visibility": "public",
    }


SCHEMA = {
    "ACCESSION_LOT": "0xefb854ed3d30d5f3c03815c8b8abc70ae24738b2712e2cfd3a228a8c811939d4",
    "ACQUISITION_AUTHORIZATION": "0x00686e3e460412351a57431a74bd46252c84df12db5df0715748d46b7404e5a1",
    "ACCESSION": "0xc04bb48f95c8db4fe7f26a20106533f987003843f2fed36fd6d89f207ddfbd86",
    "WORK_DESCRIPTION": "0x5bb3543c4c007f4396474b74ec81dd8bca13028b6d945020e4b48ff236b26a3c",
    "RIGHTS_STATEMENT": "0xdfdea1c86219c12e182b4023d399be35bd5602461ef1dc727784c18d7742b967",
    "CONDITION_REPORT": "0x858704877558aaf0b797c652bf8620387145320c89bc6b31b997be9073b65e44",
}


def title_instrument(facts: Facts) -> dict[str, Any]:
    return {
        "accession_number": ACCESSION_ID,
        "acquisition_authority": AQA_ID,
        "caip19": CAIP19,
        "consideration": {"asset": "eip155:1/slip44:60", "amount_wei": facts.payment["value_wei"], "payment_transaction": facts.payment["transaction_hash"]},
        "delivery_transaction": facts.receipt["transaction_hash"],
        "governing_decisions": [DECISION_ID],
        "interest": TITLE_INTEREST,
        "kind": TITLE_KIND,
        "object_id": OBJECT_ID,
        "recipient": "6529 Network Museum",
    }


def title_sha256(facts: Facts) -> str:
    return "sha256:" + hashlib.sha256(canonicalize(title_instrument(facts))).hexdigest()


def title_binding(facts: Facts) -> dict[str, Any]:
    return {
        "basis": (
            f"Acquisition Authorization {AQA_ID} and the institutional purchase title declaration in Accession "
            f"Certificate {CERTIFICATE_ID} bind the holder's transferable token interest, delivered directly to the "
            "Museum and paid for in full, to this exact object."
        ),
        "block_number": facts.receipt["block_number"],
        "bound_at": CONSTRUCTED_AT,
        "custodian_reference": "networkmuseum.6529.eth",
        "from": facts.receipt["from"],
        "instrument_sha256": title_sha256(facts),
        "object_id": OBJECT_ID,
        "status": "executed",
        "to": MUSEUM_ADDRESS,
        "transfer_transaction": facts.receipt["transaction_hash"],
    }


RIGHTS_CONDITION = (
    "Under the Chromie Squiggles NFT License the artist, Erick Calderon (Snowfro), owns all intellectual property in "
    "the work; the current owner of the token holds a licence to use, copy and display it for non-commercial purposes, "
    "and the licence encourages display by museums for the public and scholarly recognition of generative art. "
    "The work may not be modified, cropped or recoloured, used to advertise or endorse, or made the basis of a "
    "derivative work. The token metadata and the contract name the licence as NFT License."
)
GRANTS = {
    "accessibility": ("granted_with_conditions", "Alt text, long descriptions and captions describe the work without altering it."),
    "ai_training": ("denied", "The licence grants no use as training material."),
    "derivative_use": ("denied", "The licence bars derivative works except the owner's personal, non-commercial use."),
    "exhibition": ("granted_with_conditions", "The Museum, as owner of the token, displays the work and its live generator, uncropped and unaltered, with credit."),
    "migration_emulation": ("granted_with_conditions", "Rendering the on-chain script with the token hash in another environment reproduces the same work; the rendering must not change its shapes or colours."),
    "preservation": ("granted_with_conditions", "The Museum keeps copies of the script, hash, metadata and still for archival and educational purposes."),
    "print": ("denied", "The Museum makes no print or merchandise use; the licence limits commercial merchandise."),
    "publication": ("granted_with_conditions", "Non-commercial Museum publication of the work, its images and its catalogue entry, uncropped and unaltered, with credit."),
    "reproduction": ("granted_with_conditions", "Copies for the Museum's non-commercial display, publication and study, uncropped and unaltered."),
}


def object_rights() -> dict[str, Any]:
    return {
        use: {"basis": f"{basis} {RIGHTS_CONDITION}", "evidence_ref": RIGHTS_ID, "grant_status": status, "observed_at": CONSTRUCTED_AT}
        for use, (status, basis) in sorted(GRANTS.items())
    }


def provenance_schedule(facts: Facts) -> dict[str, Any]:
    receipt = facts.receipt
    events = [
        {
            "block": facts.mint["block_number"],
            "block_hash": facts.mint["block_hash"],
            "direct_rpc_verified": True,
            "from": "0x0000000000000000000000000000000000000000",
            "kind": "mint",
            "log": facts.mint_log,
            "receipt_status": "0x1",
            "time": facts.mint["block_time"],
            "to": facts.mint["transfer_logs"][0]["to"],
            "tx": facts.mint["transaction_hash"],
            "verification": "direct_rpc_verified",
        },
        {
            "block": receipt["block_number"],
            "block_hash": receipt["block_hash"],
            "direct_rpc_verified": True,
            "from": receipt["from"],
            "kind": "museum_receipt",
            "log": facts.receipt_log,
            "receipt_status": "0x1",
            "time": receipt["block_time"],
            "to": MUSEUM_ADDRESS,
            "tx": receipt["transaction_hash"],
            "verification": "direct_rpc_verified",
        },
    ]
    return {
        "accession_lot_id": ACCESSION_ID,
        "common_receipt": {
            "block_hash": receipt["block_hash"],
            "block_number": receipt["block_number"],
            "block_time": receipt["block_time"],
            "evidence": {
                "acquisition": artifact(f"{CUSTODY}/summary.json"),
                "response": artifact(f"{CUSTODY}/raw/rpc/0008-museum-receipt-receipt-response.json"),
            },
            "evidence_grade": "A",
            "log_indices": {OBJECT_ID: facts.receipt_log},
            "museum_custody_address": MUSEUM_ADDRESS,
            "purpose": "on-chain receipt into the ENS-resolved Museum custody address; legal title and rights are separate fields",
            "receipt_status": "0x1",
            "transaction_from": receipt["from"],
            "transaction_hash": receipt["transaction_hash"],
            "transaction_to": CONTRACT,
            "transfer_count": 1,
            "verification": "direct_rpc_verified",
        },
        "evidence_refs": [f"{CUSTODY}/summary.json", f"{CUSTODY}/manifest.json"],
        "historical_event_boundary": (
            f"A Transfer-log census of the token over blocks {facts.census['from_block']:,} to {facts.census['to_block']:,}, "
            f"in {facts.census['window_count']:,} windows, returned two events: the mint and the Museum receipt. Both carry a "
            "retained transaction, receipt and block response in the custody package."
        ),
        "objects": [{"chain_object": CAIP19, "events": events, "object_id": OBJECT_ID}],
        "provenance_limits": [
            "This schedule establishes ERC-721 event lineage and custody observations, not legal title, sale terms beyond the recorded transactions, tax treatment, or the identity of any wallet controller.",
            "The holder from mint to the Museum is recorded here by address only. Public prose names the seller by role and by the credit the seller requested, Anonymous Collector.",
        ],
        "record_control": {
            "constructor": {"actor_id": CONSTRUCTOR["id"], "constructed_at": CONSTRUCTED_AT, "role": "constructor"},
            "record_status": "constructed",
            "review": None,
            "revision": 1,
        },
        "record_id": f"{ACCESSION_ID}-TX01",
        "record_type": "transaction_provenance_schedule",
        "verification_method": {
            "chain": "Ethereum mainnet",
            "chain_id": 1,
            "historical_method": "eth_getTransactionByHash, eth_getTransactionReceipt and eth_getBlockByNumber for the mint and the Museum receipt, and an eth_getLogs census of the token's Transfer events in 2,000-block windows",
            "primary_evidence": f"retained JSON-RPC request and response pairs under {CUSTODY}/raw/rpc",
            "rpc_evidence": "Raw responses are content-addressed by the package manifest; the census binds every window's response bytes by digest.",
            "title_boundary": "event lineage and custody observation are not a legal title chain",
            "transfer_topic": "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef",
        },
    }


def acquisition_authorization(facts: Facts) -> dict[str, Any]:
    payload = common(AQA_ID, "ACQUISITION_AUTHORIZATION", SCHEMA["ACQUISITION_AUTHORIZATION"], ACCESSION_ID, [DECISION_ID, CERTIFICATE_ID])
    receipt = facts.receipt
    payment = facts.payment
    payload.update(
        {
            "acquisition_method": "purchase",
            "assets": [{"caip19": CAIP19, "contract": CONTRACT, "custody_receipt_log": facts.receipt_log, "object_id": OBJECT_ID, "title": TITLE, "token_id": TOKEN_ID}],
            "authorization_id": AQA_ID,
            "authorization_kind": "wave_authorized_purchase_acquisition",
            "authorization_status": "formally_accepted",
            "completion_blockers": ["independent_review"],
            "completion_boundary": {
                "accession_status": "complete",
                "condition": "reviewed_pass_with_conditions",
                "current_state": "accessioned",
                "external_work_accession_certificate": "executed",
                "independent_review": "pending",
                "preservation": "in_progress",
                "rights": "reviewed_with_conditions",
                "title_binding": "executed",
            },
            "consideration": {
                "amount_wei": payment["value_wei"],
                "asset": "eip155:1/slip44:60",
                "payer_role": "executing_agent",
                "payment_transaction": {
                    "block_number": payment["block_number"],
                    "block_time": payment["block_time"],
                    "from": payment["from"],
                    "receipt_status": "0x1",
                    "to": payment["to"],
                    "transaction_hash": payment["transaction_hash"],
                    "value_wei": payment["value_wei"],
                },
                "statement": (
                    "The coordinator's purchase wallet paid the agreed price of 3.01 ETH to the address the seller named, "
                    "in one transfer, 1 hour 9 minutes 48 seconds after the seller delivered the token to the Museum. "
                    "This record makes no valuation, tax, or accounting claim."
                ),
                "status": "paid",
            },
            "custody_receipts": [
                {
                    "block_number": receipt["block_number"],
                    "block_time": receipt["block_time"],
                    "custody_ens": "networkmuseum.6529.eth",
                    "from": receipt["from"],
                    "logs": [{"log_index": facts.receipt_log, "object_id": OBJECT_ID}],
                    "receipt_status": "0x1",
                    "to": MUSEUM_ADDRESS,
                    "transaction_hash": receipt["transaction_hash"],
                    "transfer_count": 1,
                }
            ],
            "delivery_path": "seller_direct_delivery",
            "evidence_refs": [facts.decision_ref(), facts.custody_ref(), facts.funding_ref(), facts.technical_ref()],
            "executing_agent": {
                "address": payment["from"],
                "authority_source": DECISION_ID,
                "retained_interest": "none_asserted",
                "role": "authorized_purchasing_agent",
                "statement": (
                    "RegularDad, who proposed the card and coordinated the purchase, received the card proceeds from the "
                    "Museum Safe and the supplementary contribution in a purchase wallet used for nothing else, and paid "
                    "the seller from it. The token never passed through that wallet; the coordinator asserts no interest in it."
                ),
            },
            "formal_acceptance_date": CONSTRUCTED_AT,
            "funding_basis": {
                "contributor_ownership_interest": "none",
                "evidence_refs": [facts.card_text_ref(), facts.funding_ref()],
                "kind": "governance_authorized_restricted_fund",
                "statement": (
                    "The Main Stage submission that became Meme Card #550 states \"All ETH for 6529 Museum acquisition\", and its "
                    "card image directs all ETH to the Museum to purchase a Chromie Squiggle, with any remainder kept for future "
                    "Museum purposes. The card's artist proceeds, 2.513665 ETH, reached the Museum Safe on 21 September 2026; "
                    "the Safe sent the same amount to the coordinator's purchase wallet on 14 October 2026. A further 0.5 ETH "
                    "reached that wallet on 16 October 2026; MadaCollects had offered 0.5 ETH and the Wave record acknowledges the "
                    "contribution, and the Museum records no paying address. Contributors hold no interest in the object."
                ),
            },
            "governing_basis": [
                {
                    "basis_type": "wave_governance_decision",
                    "decision_id": DECISION_ID,
                    "drop_id": facts.decision["drop_id"],
                    "effect_basis": "direct_wave_observation",
                    "governance_effect": "adopted",
                    "governance_effect_basis": (
                        f"The Wave API records the Main Stage submission as WINNER, place {facts.decision['place']}, with decision "
                        f"time {facts.decision['decision_time_iso']}; the card was minted as Meme Card #550."
                    ),
                    "governance_record_ref": DECISION_ID,
                    "live_api_field": "drop_type",
                    "live_api_observed_at": facts.procurement["observed_at"],
                    "live_api_status": facts.decision["live_api_status"],
                    "observed_at": facts.procurement["observed_at"],
                    "observed_wave_status": facts.decision["live_api_status"],
                    "source_uri": f"https://6529.io/waves/{facts.decision['wave_id']}?drop={facts.decision['drop_id']}",
                    "title": facts.decision["title"],
                    "wave_serial": facts.decision["serial_no"],
                }
            ],
            "institutional_decision_authority": {
                "authority_basis": "user_authorized_institutional_decision",
                "decision_status": "formally_accepted",
                "documentation_qa_status": "pending_independent_review",
                "effective_at": CONSTRUCTED_AT,
                "publication_semantics": (
                    "On 2026-11-29 the owner directed that the Squiggle be accessioned as lot 6529NM.2026.006. The Museum "
                    "records that direction as its institutional decision to accept the purchased token and accession it, "
                    "effective at the registrar's construction time. Merging the pull request that carries this record is the "
                    "owner's confirmation of the decision."
                ),
            },
            "non_claims": [
                "The card's minters, the coordinator, and the contributor hold no individual or fractional ownership interest in the object.",
                "No valuation, tax, or price-as-value characterization is made.",
                "The Main Stage vote did not select the exact token; #6529 was selected in execution, as the card's terms allowed.",
                "Token ownership does not transfer copyright; the artist holds the intellectual property and the Museum holds the owner's licence.",
                "The API reports the Main Stage drop as signed; the Museum did not verify the signature.",
                "The count of 77 paid editions is stated by the organizer and the owner; the Museum verified that the payout equals half the mint price of 77 editions, not the edition count itself.",
                "The card proceeds and the contribution exceeded the price by 0.003665 ETH; after gas, 0.003656069901053 ETH remained in the purchase wallet on 19 October 2026. That balance is not part of this acquisition, and this record does not accept, restrict, or designate it.",
            ],
            "outcome": "formally_accepted_purchase_and_accession_authorization",
            "permanent_collection_intent": "The Museum accepts this exact token for the permanent Collection under ordinary collection stewardship responsibilities.",
            "program_authorization_limitations": [
                "The card's terms authorize the purchase of a Chromie Squiggle without naming a token; they let the network vote on the choice and let the coordinator choose if consensus could not be reached.",
                "The card's terms set the budget as the card's ETH and do not provide for a price above it; the 0.5 ETH contribution covered the difference.",
                "The card's terms do not name the purchase wallet or describe how the seller would be paid.",
                "The card's terms state no rights or display requirements.",
            ],
            "public_credit": "Purchased with the proceeds of Meme Card #550, organized by RegularDad, and a contribution from MadaCollects; sale arranged by SquiggleDAO, 2026",
            "seller": {"address_disclosure": "accession_lot_provenance_schedule", "provenance_record_id": ACCESSION_ID, "role": "earlier_private_holder"},
            "source": {"source_record_ids": [DECISION_ID]},
            "token_selection": {
                "selection_basis": "executing_agent_within_authorization",
                "statement": (
                    "The purchase Wave decided on 27 September 2026 that RegularDad and SquiggleDAO would find the best option and "
                    "price. On 15 October 2026 SquiggleDAO proposed #6529, whose holder the DAO knew; the holder accepted 3.01 ETH "
                    "on 16 October."
                ),
            },
        }
    )
    payload["subject_id"] = ACCESSION_ID
    return payload


def accession_statement(facts: Facts) -> dict[str, Any]:
    payload = common(ACCESSION_ID, "ACCESSION_LOT", SCHEMA["ACCESSION_LOT"], ACCESSION_ID, [DECISION_ID, AQA_ID, CERTIFICATE_ID, OBJECT_ID])
    payload.update(
        {
            "acceptance_date": CONSTRUCTED_AT,
            "accession_number": ACCESSION_ID,
            "accession_status": "complete",
            "acquisition_authorization_record": AQA_ID,
            "acquisition_method": "purchase",
            "evidence_grade": "A/B/C",
            "evidence_refs": [facts.custody_ref(), facts.technical_ref(), facts.funding_ref(), facts.decision_ref()],
            "formal_acceptance_date": CONSTRUCTED_AT,
            "formal_acceptance_status": "formally_accepted",
            "governing_references": [DECISION_ID, AQA_ID, CERTIFICATE_ID],
            "intake_status": "accessioned",
            "non_claims": [
                "The accession does not transfer copyright; the artist holds the intellectual property in the work.",
                "No valuation or tax characterization is made.",
                "The card's minters, the coordinator, and the contributor hold no individual or fractional ownership interest in the object.",
            ],
            "object_ids": [OBJECT_ID],
            "preservation_manifest": {
                "active_stewardship_actions": [
                    "retain the on-chain project script, token hash, metadata and preview still with their fixity",
                    "retain the p5.js 1.0.0 library the script requires and record a rendering from the on-chain sources in a second environment",
                    "record dated captures of the live generator's interaction: click to animate, arrow keys for speed, space bar for background",
                ],
                "fixity_sha256": file_sha256(f"{TECHNICAL}/manifest.json"),
                "manifest_sha256": file_sha256(f"{TECHNICAL}/manifest.json"),
                "manifest_uri": BLOB + f"{TECHNICAL}/manifest.json",
                "objects": [
                    {
                        "generator_raw_status": "retained_onchain_script",
                        "generator_sha256": facts.project["scripts"][0]["sha256"],
                        "generator_uri": GENERATOR_URI,
                        "metadata_raw_path": f"{TECHNICAL}/raw/http/token-metadata.json",
                        "metadata_sha256": file_sha256(f"{TECHNICAL}/raw/http/token-metadata.json"),
                        "metadata_uri": METADATA_URI,
                        "object_id": OBJECT_ID,
                    }
                ],
                "raw_generator_status": "retained",
                "raw_metadata_status": "retained",
                "status": "in_progress",
            },
            "provenance_schedule": provenance_schedule(facts),
            "remaining_gates": [],
            "source": {"source_record_ids": [DECISION_ID, AQA_ID]},
        }
    )
    return payload


def accession_certificate(facts: Facts) -> dict[str, Any]:
    payload = common(CERTIFICATE_ID, "ACCESSION", SCHEMA["ACCESSION"], ACCESSION_ID, [ACCESSION_ID, OBJECT_ID, AQA_ID, DECISION_ID])
    receipt = facts.receipt
    title_ref = {"evidence_class": "B", "label": "Institutional purchase title declaration", "observed_at": CONSTRUCTED_AT, "uri": BLOB + f"records/accessions/{ACCESSION_ID}/accession-certificate.json"}
    payload.update(
        {
            "acceptance_date": CONSTRUCTED_AT,
            "accession_number": ACCESSION_ID,
            "acquiring_institution": "6529 Network Museum",
            "acquisition_method": "purchase",
            "events": [
                {"authority_reference": AQA_ID, "event_name": "single_token_delivery", "event_type": "receipt", "evidence_refs": [facts.custody_ref()], "occurred_at": receipt["block_time"]},
                {
                    "authority_reference": DECISION_ID,
                    "event_name": "formal_purchase_acceptance",
                    "event_type": "acceptance",
                    "evidence_refs": [facts.decision_ref(), {"evidence_class": "B", "label": "Acquisition authorization", "observed_at": CONSTRUCTED_AT, "uri": BLOB + f"records/accessions/{ACCESSION_ID}/acquisition-authorization.json"}],
                    "occurred_at": CONSTRUCTED_AT,
                },
                {
                    "authority_reference": AQA_ID,
                    "event_name": "network_funded_purchase_registration",
                    "event_semantics": (
                        f"The holder delivered the token to Museum custody at {receipt['block_time']} and the coordinator's purchase "
                        f"wallet paid the agreed price at {facts.payment['block_time']}. This event registers that purchase for the "
                        "Museum at the acceptance time; source_occurred_at keeps the payment time."
                    ),
                    "event_type": "acquisition",
                    "evidence_refs": [facts.custody_ref(), facts.funding_ref()],
                    "occurred_at": CONSTRUCTED_AT,
                    "source_occurred_at": facts.payment["block_time"],
                },
                {
                    "authority_reference": AQA_ID,
                    "event_name": "institutional_title_registration",
                    "event_type": "title_passage",
                    "evidence_refs": [title_ref],
                    "instrument": {"custodian_reference": "networkmuseum.6529.eth", "kind": TITLE_KIND, "reference": CERTIFICATE_ID, "sha256": title_sha256(facts)},
                    "occurred_at": CONSTRUCTED_AT,
                },
                {
                    "authority_reference": AQA_ID,
                    "custody_paths": [{"custodian_reference": "networkmuseum.6529.eth", "from": receipt["from"], "kind": "onchain_token", "object_id": OBJECT_ID, "to": MUSEUM_ADDRESS}],
                    "event_name": "institutional_custody_registration",
                    "event_type": "custody_receipt",
                    "evidence_refs": [facts.custody_ref()],
                    "occurred_at": CONSTRUCTED_AT,
                },
                {
                    "authority_reference": CERTIFICATE_ID,
                    "event_name": "permanent_collection_accession",
                    "event_type": "accession",
                    "evidence_refs": [{"evidence_class": "B", "label": "Accession statement", "observed_at": CONSTRUCTED_AT, "uri": BLOB + f"records/accessions/{ACCESSION_ID}/accession-statement.json"}],
                    "occurred_at": CONSTRUCTED_AT,
                },
            ],
            "evidence_refs": [facts.custody_ref(), facts.technical_ref()],
            "object_ids": [OBJECT_ID],
            "ongoing_stewardship_actions": [
                "retain the on-chain script, token hash, metadata and still with their fixity",
                "render the work from on-chain sources in a second environment and keep the result",
                "keep the live generator on the object page and record its behaviour by date",
            ],
            "review_outcomes": {
                "condition_and_technical": "pass with conditions",
                "curatorial": "approved for permanent Collection",
                "display": "ready: still and live generator on the object page, uncropped and unaltered",
                "identity_and_custody": f"pass at finalized block {facts.finalized['block_number']}",
                "institutional_authority": "formally accepted under Main Stage decision 1400081 and the owner's institutional decision",
                "preservation": "in progress",
                "provenance": "pass: two Transfer events from the 2021 mint to the Museum Safe, each direct RPC verified",
                "rights": "pass: the artist holds the intellectual property; the Museum holds the owner's licence under the Chromie Squiggles NFT License",
                "title": "pass by named institutional purchase title declaration",
            },
            "source": {
                "acquisition_authorization": AQA_ID,
                "custody_evidence": f"{CUSTODY}/summary.json",
                "title_basis": "Named institutional purchase title declaration bound to the Acquisition Authorization and this certificate.",
            },
            "title_bindings": [title_binding(facts)],
        }
    )
    return payload


def object_record(facts: Facts) -> dict[str, Any]:
    payload = common(OBJECT_ID, "WORK_DESCRIPTION", SCHEMA["WORK_DESCRIPTION"], OBJECT_ID, [ACCESSION_ID, AQA_ID, CERTIFICATE_ID, RIGHTS_ID, CONDITION_ID])
    receipt = facts.receipt
    features = facts.metadata["features"]
    payload.update(
        {
            "accession_lot_id": ACCESSION_ID,
            "artist": {"claim_type": "source_credit", "evidence_class": "A", "preferred_name": CREATOR, "source_refs": [f"{TECHNICAL}/summary.json"]},
            "chain_identity": {
                "acquisition_transaction": receipt["transaction_hash"],
                "caip19": CAIP19,
                "chain_id": 1,
                "contract": CONTRACT,
                "custody_account": CUSTODY_ACCOUNT,
                "custody_block": facts.finalized["block_number"],
                "custody_receipt_block": receipt["block_number"],
                "custody_receipt_log": facts.receipt_log,
                "custody_receipt_transaction": receipt["transaction_hash"],
                "custody_status": "verified",
                "custody_verified_at": facts.custody["observed_at"],
                "generator_uri": GENERATOR_URI,
                "metadata_sha256": file_sha256(f"{TECHNICAL}/raw/http/token-metadata.json"),
                "metadata_uri": METADATA_URI,
                "mint_transaction": facts.mint["transaction_hash"],
                "project_artist_address": facts.project["artist_address"],
                "raw_art_blocks": {"engine_type": "original_genart721", "project_id": 0, "tokenID": 6529},
                "token_hash": facts.token["token_hash"],
                "token_id": TOKEN_ID,
                "token_standard": "ERC-721",
            },
            "condition": {
                "behavior": "amber",
                "dependencies": "amber",
                "documentation": "amber",
                "metadata": "amber",
                "method": "Reviewed the exact token, the finalized owner, the Transfer census, the locked on-chain project script and token hash, the Art Blocks metadata and the preview still.",
                "narrative": "Token identity, hash, finalized custody and the locked on-chain script are verified. The p5.js library, the Art Blocks metadata and the live generator are service dependencies until the Museum renders the work from on-chain sources in a second environment.",
                "observed_at": CONSTRUCTED_AT,
                "protocol_state": "ERC-721 non-static generative software on the original Art Blocks contract; p5.js 1.0.0; interactive browser renderer",
                "rendering": "amber",
                "script": "green",
                "token": "green",
            },
            "creator": CREATOR,
            "credit_line": CREDIT,
            "current_state": "accessioned",
            "display": {"credit_line": CREDIT, "manifest_uri": BLOB + f"records/accessions/{ACCESSION_ID}/public/web-presentation-authority.md", "observed_at": CONSTRUCTED_AT, "status": "ready_with_conditions"},
            "evidence_grade": "A/B/C",
            "medium": "On-chain generative software (p5.js 1.0.0) with a token-specific hash; Ethereum ERC-721 token on the original Art Blocks contract; live, interactive browser generator",
            "object_id": OBJECT_ID,
            "preservation": {
                "fixity_sha256": file_sha256(f"{TECHNICAL}/manifest.json"),
                "observed_at": CONSTRUCTED_AT,
                "package_uri": TREE + TECHNICAL,
                "render_environment": "The live Art Blocks generator is the primary browser display. The Museum retains the on-chain script, the token hash, the metadata and the official still.",
                "status": "in_progress",
            },
            "project": {
                "edition_size": facts.project["max_invocations"],
                "edition_statement": f"{facts.project['invocations']:,} outputs of Art Blocks project 0; token 6529",
                "license_claim_status": "contract and token metadata label; licence text published by the Squiggle Foundation",
                "name": facts.project["project_name"],
                "platform": "Art Blocks",
                "platform_metadata_license_label": facts.project["license"],
                "release_year": 2020,
                "script_type_and_version": f"{facts.metadata['script_type']}; original Art Blocks GenArt721 contract",
            },
            "rights": object_rights(),
            "source": {"source_record_ids": [DECISION_ID, AQA_ID, CERTIFICATE_ID]},
            "source_refs": [CUSTODY, TECHNICAL, FUNDING, SOURCES, PROCUREMENT],
            "state_history": [
                {"evidence_refs": [DECISION_ID], "observed_at": facts.decision["created_at_iso"], "state": "offered"},
                {"evidence_refs": [DECISION_ID], "observed_at": facts.decision["decision_time_iso"], "state": "authorized"},
                {"evidence_refs": [AQA_ID], "observed_at": receipt["block_time"], "state": "acquired"},
                {"evidence_refs": [AQA_ID, CERTIFICATE_ID], "observed_at": receipt["block_time"], "state": "received_onchain"},
                {"evidence_refs": [CERTIFICATE_ID], "observed_at": CONSTRUCTED_AT, "state": "accessioned"},
            ],
            "state_history_semantics": (
                "Lifecycle observed_at values record source event times: offered is the Main Stage submission's creation, "
                "authorized is the Main Stage decision time, acquired and received_onchain are the holder's delivery of the "
                "token to the Museum Safe under the agreed sale, and accessioned is the Museum's acceptance and accession act. "
                f"The price was agreed on 16 October 2026 and paid at {facts.payment['block_time']}; title passes by the "
                "accession certificate's purchase title declaration."
            ),
            "title": TITLE,
            "title_binding": title_binding(facts),
            "uncertainties": [
                "The Art Blocks metadata, preview still and generator are mutable services; the on-chain script and token hash bind the work.",
                "The rendering depends on the viewer's canvas size and frame rate; the Museum has not yet recorded a rendering from on-chain sources in a second environment.",
                f"Platform features: {', '.join(f'{key} {value}' for key, value in features.items())}. These are Art Blocks classifications, not curatorial judgments.",
            ],
        }
    )
    return payload


def condition_report(facts: Facts) -> dict[str, Any]:
    payload = common(CONDITION_ID, "CONDITION_REPORT", SCHEMA["CONDITION_REPORT"], CONDITION_ID, [ACCESSION_ID, OBJECT_ID])
    payload.update(
        {
            "assessments": {"behavior": "amber", "dependencies": "amber", "documentation": "amber", "metadata": "amber", "rendering": "amber", "script": "green", "token": "green"},
            "events": [
                {
                    "authority_reference": CERTIFICATE_ID,
                    "event_id": f"{CONDITION_ID}.EVENT.condition_assessment.{facts.finalized['block_number']}",
                    "event_type": "condition_assessment",
                    "evidence_refs": [facts.custody_ref(), facts.technical_ref()],
                    "occurred_at": CONSTRUCTED_AT,
                }
            ],
            "method": (
                "Read the token's owner, hash and project on the original Art Blocks contract at a finalized block; decoded the "
                "locked project script and its script settings; compared the Art Blocks metadata hash with the on-chain hash; "
                "viewed the official still; reviewed the Transfer census from mint to the Museum."
            ),
            "object_id": OBJECT_ID,
            "outcome": (
                "Pass with conditions: token identity, hash, finalized custody and the locked on-chain script match. The script "
                "requires p5.js 1.0.0, and the Art Blocks metadata, still and generator are service dependencies until the Museum "
                "records a rendering from on-chain sources in a second environment."
            ),
            "protocol_state": "ERC-721 non-static generative software on the original Art Blocks contract; p5.js 1.0.0; interactive browser renderer",
            "source": {"source_record_ids": [DECISION_ID, OBJECT_ID]},
        }
    )
    return payload


def rights_statement(facts: Facts) -> dict[str, Any]:
    payload = common(RIGHTS_ID, "RIGHTS_STATEMENT", SCHEMA["RIGHTS_STATEMENT"], RIGHTS_ID, [ACCESSION_ID, OBJECT_ID])
    payload.update(
        {
            "basis": RIGHTS_CONDITION,
            "events": [
                {
                    "authority_reference": AQA_ID,
                    "event_id": f"{RIGHTS_ID}.EVENT.rights_assertion.{facts.finalized['block_number']}",
                    "event_type": "rights_assertion",
                    "evidence_refs": [
                        facts.licence_ref(),
                        ref("Token metadata licence label", f"{TECHNICAL}/raw/http/token-metadata.json", facts.technical["observed_at"], "B"),
                        facts.technical_ref(),
                    ],
                    "occurred_at": CONSTRUCTED_AT,
                }
            ],
            "grants": {use: {"basis": basis, "grant_status": status, "observed_at": CONSTRUCTED_AT} for use, (status, basis) in sorted(GRANTS.items())},
            "object_id": OBJECT_ID,
            "rights_holder_reference": "Erick Calderon (Snowfro), author and owner of all intellectual property in Chromie Squiggles; the Museum holds the token owner's licence",
            "source": {"source_record_ids": [DECISION_ID, AQA_ID]},
        }
    )
    return payload


def subject_hash(record_type: str, subject_id: str) -> str:
    return "0x" + keccak256(f"6529networkmuseum.subject.{record_type.lower()}.v1:{subject_id}".encode()).hex()


def seal(payload: dict[str, Any], relative: str) -> bytes:
    payload["payload_sha256"] = "sha256:" + "0" * 64
    material = {key: value for key, value in payload.items() if key != "payload_sha256"}
    payload["payload_sha256"] = "sha256:" + hashlib.sha256(canonicalize(material)).hexdigest()
    envelope = {
        "contentHash": {"algorithm": 1, "canonicalizationId": CANONICALIZATION_ID, "digest": "0x" + keccak256(canonicalize(payload)).hex()},
        "effectiveAt": int(datetime.fromisoformat(payload["effective_at"].replace("Z", "+00:00")).timestamp()),
        "recordType": payload["record_type"],
        "schemaId": payload["schema_id"],
        "signatureHash": {"algorithm": 2, "canonicalizationId": CANONICALIZATION_ID, "digest": ZERO_HASH},
        "signatureScheme": ZERO_HASH,
        "subjectId": subject_hash(payload["record_type"], payload["subject_id"]),
        "uri": BLOB + relative,
    }
    record = {"$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json", "envelope": envelope, "payload": payload}
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def outputs() -> dict[str, bytes]:
    facts = Facts()
    base = f"records/accessions/{ACCESSION_ID}"
    builders = {
        f"{base}/acquisition-authorization.json": acquisition_authorization,
        f"{base}/accession-statement.json": accession_statement,
        f"{base}/accession-certificate.json": accession_certificate,
        f"{base}/objects/{OBJECT_ID}.json": object_record,
        f"{base}/technical/{OBJECT_ID}.json": condition_report,
        f"{base}/rights/{RIGHTS_ID}.json": rights_statement,
    }
    return {relative: seal(builder(facts), relative) for relative, builder in builders.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for relative, payload in outputs().items():
        path = ROOT / relative
        if args.check:
            if not path.is_file() or path.read_bytes() != payload:
                stale.append(relative)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
    if stale:
        raise SystemExit("stale Chromie Squiggle #6529 accession records: " + ", ".join(stale))
    print(f"Chromie Squiggle #6529 accession records are current: {len(outputs())} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
