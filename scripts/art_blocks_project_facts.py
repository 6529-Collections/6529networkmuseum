"""Art Blocks project facts for the Works Art Blocks issued and their series.

Each Work minted through an Art Blocks contract, and the series it belongs to,
carries a ``platform_project`` fact. The fact names the contract as a CAIP-10
account ID, the contract's ``name()`` and the project ID, read from Ethereum at
finalized block 26574371 (evidence class A). It copies Art Blocks' own fields
for the project, as Art Blocks' GraphQL API returned them on 6 December 2026
(evidence class B): the vertical's name, display name and category, the
curation status, the heritage curation status, and whether the project carries
Art Blocks' ``ab500`` tag. The values and their raw responses are in
``evidence/artblocks-project-facts/``.

The amended records form their own review scope: they carry this module's
constructor and a new record version, and stay review-pending until that scope
is reviewed. Snowfro's ARTIST record joins the scope because its practice
summary, rewritten in the same change, cites the same evidence for the launch
of Art Blocks.
"""

from __future__ import annotations

import copy
from typing import Any

ACTOR = "claude-code-task:artblocks-project-facts-2026-12-06"
CONSTRUCTED_AT = "2026-12-06T23:59:00Z"
RECORD_VERSION = "1.1.0"
PLATFORM = "Art Blocks"
CHAIN_ID = 1
EVIDENCE_PATH = "evidence/artblocks-project-facts/summary.json"
# Finalized Ethereum block 26574371: every chain value was read at this block.
AS_OF = "2026-12-06T23:12:23Z"
# Art Blocks' GraphQL API answered the project query at this time.
ART_BLOCKS_API_AT = "2026-12-06T23:50:04.434Z"
NOTES = (
    "The contract's name() and the project ID (tokenIdToProjectId of each Work's token) were read from "
    "Ethereum at finalized block 26574371. The art_blocks values are Art Blocks' own project fields, copied "
    "as its GraphQL API returned them on 6 December 2026; ab500 is true when the project carries Art Blocks' "
    "ab500 tag."
)


def project(
    series_id: str,
    work_ids: tuple[str, ...],
    contract: str,
    contract_name: str,
    project_id: int,
    vertical: tuple[str, str, str],
    curation_status: str,
    heritage_curation_status: str | None,
    ab500: bool,
) -> dict[str, Any]:
    """One Art Blocks project: vertical is (name, display_name, category_name)."""

    vertical_name, vertical_display_name, vertical_category_name = vertical
    return {
        "series_id": series_id,
        "work_ids": work_ids,
        "contract": contract,
        "contract_name": contract_name,
        "project_id": project_id,
        "art_blocks": {
            "vertical_name": vertical_name,
            "vertical_display_name": vertical_display_name,
            "vertical_category_name": vertical_category_name,
            "curation_status": curation_status,
            "heritage_curation_status": heritage_curation_status,
            "ab500": ab500,
        },
    }


CURATED = ("curated", "curated", "collections")
PROJECTS: tuple[dict[str, Any], ...] = (
    # Chromie Squiggle, project 0 of the original Art Blocks contract
    project("6529NM-PRJ-0060", ("6529NM-W-0060",), "0x059edd72cd353df5106d2b9cc5ab83a52287ac3a", "Art Blocks", 0,
            CURATED, "curated", "curated series 1", True),
    # CENTURY
    project("6529NM-PRJ-0001", ("6529NM-W-0001", "6529NM-W-0002", "6529NM-W-0003"), "0xa7d8d9ef8d8ce8992df33d8b8cf4aebabd5bd270", "Art Blocks", 100,
            CURATED, "curated", "curated series 3", True),
    # Pre-Process
    project("6529NM-PRJ-0002", ("6529NM-W-0004",), "0x99a9b7c1116f9ceeb1652de04d5969cce509b069", "Art Blocks", 383,
            CURATED, "factory", "ab500", True),
    # Phototaxis
    project("6529NM-PRJ-0003", ("6529NM-W-0005",), "0xa7d8d9ef8d8ce8992df33d8b8cf4aebabd5bd270", "Art Blocks", 164,
            ("playground", "playground", "collections"), "playground", "ab500", True),
    # 923 EMPTY ROOMS
    project("6529NM-PRJ-0004", ("6529NM-W-0006",), "0x145789247973c5d612bf121e9e4eef84b63eb707", "Art Blocks x Bright Moments", 1,
            ("artblocksxbrightmoments", "Art Blocks × Bright Moments", "collaborations"), "factory", "ab500", True),
    # Ex Nihilo (Cosmos)
    project("6529NM-PRJ-0005", ("6529NM-W-0007",), "0x0000000c687daed0fba60d1dba4e5f6149e8b894", "Art Blocks Studio | 92", 0,
            ("studio", "studio", "engine"), "factory", None, False),
    # Themes and Variations
    project("6529NM-PRJ-0007", ("6529NM-W-0029",), "0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d", "Sothebys Gen Art", 0,
            ("flex", "flex", "engine"), "factory", None, False),
)

# Records amended in the same change without a platform_project field.
TEXT_AMENDED_RECORD_IDS: tuple[str, ...] = ("6529NM-ART-0060",)


def evidence_refs(m: Any) -> list[dict[str, Any]]:
    return [
        m.evidence("Contract name() and project ID at finalized Ethereum block 26574371", EVIDENCE_PATH, AS_OF, "A"),
        m.evidence("Art Blocks project fields from the Art Blocks GraphQL API", EVIDENCE_PATH, ART_BLOCKS_API_AT, "B"),
    ]


def platform_project(m: Any, entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "platform": PLATFORM,
        "contract": f"eip155:{CHAIN_ID}:{entry['contract']}",
        "contract_name": entry["contract_name"],
        "project_id": entry["project_id"],
        "art_blocks": dict(entry["art_blocks"]),
        "status": "verified",
        "as_of": AS_OF,
        "evidence_refs": evidence_refs(m),
        "notes": NOTES,
    }


def facts_by_entity() -> dict[str, dict[str, Any]]:
    """Map each Work and series ID to its project entry."""

    mapping: dict[str, dict[str, Any]] = {}
    for entry in PROJECTS:
        for entity_id in (entry["series_id"], *entry["work_ids"]):
            if entity_id in mapping:
                raise ValueError(f"Art Blocks project fact repeated for {entity_id}")
            mapping[entity_id] = entry
    return mapping


def amended_record_ids() -> tuple[str, ...]:
    return (*sorted(facts_by_entity()), *TEXT_AMENDED_RECORD_IDS)


def add_records(m: Any, records: dict[str, dict[str, Any]], review_arguments: dict[str, Any] | None = None) -> None:
    """Add platform_project to each Art Blocks Work and series, and restamp the amended records."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    reviewed = bool(args.get("reviewed"))
    facts = facts_by_entity()
    for entity_id in amended_record_ids():
        relative = f"records/entities/{entity_id}.json"
        if relative not in records:
            raise ValueError(f"Art Blocks project fact target {entity_id} is not generated")
        payload = copy.deepcopy(records[relative]["payload"])
        if entity_id in facts:
            entry = facts[entity_id]
            profile = payload["profile"]
            if entity_id == entry["series_id"]:
                if payload.get("entity_type") != "PROJECT_OR_SERIES":
                    raise ValueError(f"Art Blocks series {entity_id} is not a PROJECT_OR_SERIES")
                if sorted(profile["work_entity_ids"]) != sorted(entry["work_ids"]):
                    raise ValueError(f"Art Blocks series {entity_id} lists other Works than its project entry")
            else:
                if payload.get("entity_type") != "WORK":
                    raise ValueError(f"Art Blocks Work {entity_id} is not a WORK")
                if profile["project_or_series_entity_ids"] != [entry["series_id"]]:
                    raise ValueError(f"Art Blocks Work {entity_id} belongs to another series than its project entry")
                caip19_prefix = f"eip155:{CHAIN_ID}/erc721:{entry['contract']}/"
                tokens = [ref.get("caip19") for ref in profile["manifestation_references"] if ref.get("caip19")]
                if tokens and not all(token.startswith(caip19_prefix) for token in tokens):
                    raise ValueError(f"Art Blocks Work {entity_id} has a token on another contract")
            profile["platform_project"] = platform_project(m, entry)
        payload["record_version"] = RECORD_VERSION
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
