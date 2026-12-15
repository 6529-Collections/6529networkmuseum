#!/usr/bin/env python3
"""Build the deterministic PUBLIC_ENTITY/PUBLIC_RELATION publication projection."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from Crypto.Hash import keccak

import acquisition_titles_and_entry_dates
import art_blocks_project_facts
import artist_public_collections
from canonical import canonicalize
import salgado_public_entities
# The Assembly Collection (lot 6529NM.2026.007) is built by modules written in
# parallel, one per batch. ASSEMBLY_MODULES below lists every one in build order.
import assembly_artists
import assembly_artists_b01
import assembly_artists_b02
import assembly_artists_b03
import assembly_artists_b05
import assembly_artists_b07
import assembly_artists_b09
import assembly_artists_b10
import assembly_curatorial_007
import assembly_media_public_entities
import assembly_objects_o1_entities
import assembly_objects_o2_public_entities
import assembly_objects_o3_public_entities
import assembly_objects_o4
from assembly_artists import load_batches as load_assembly_artist_batches

# Independently constructed additions to the reviewed public graph. Each module
# exposes CONSTRUCTED_RECORD_IDS and add_records(m, records, identity_inventory,
# review_arguments). Their records stay review_pending until an exact-candidate
# review names the module with --review-addition; replay never promotes them.
INDEPENDENT_ADDITIONS = (assembly_artists_b03,)

ROOT = Path(__file__).resolve().parent.parent
ENTITIES_DIR = ROOT / "records" / "entities"
RELATIONS_DIR = ROOT / "records" / "relations"
VOCAB_PATH = ROOT / "schemas" / "controlled-vocabularies.json"
IDENTITY_INVENTORY_PATH = ROOT / "schemas" / "public-entity-identity-inventory.json"
RELATION_IDENTITY_INVENTORY_PATH = ROOT / "schemas" / "public-relation-identity-inventory.json"
CONSTRUCTOR_ID = "codex-task:magnum-completed-accession-correction-2026-08-12"
VERA_CONSTRUCTOR_ID = "codex-task:vera-molnar-accession-2026-08-23"
VERA_CONSTRUCTED_RECORD_IDS = {
    "6529NM-ACC-ENT-0003",
    "6529NM-ART-0022",
    "6529NM-ART-0023",
    "6529NM-CA-2026-004",
    "6529NM-MED-0052",
    "6529NM-MED-0053",
    "6529NM-PRJ-0007",
    "6529NM-W-0029",
    *(f"6529NM-REL-{index:04d}" for index in range(229, 240)),
}
GENERATED_AT = "2026-08-12T23:15:00Z"
CASEY_AT = "2026-08-02T06:30:00Z"
CASEY_MEDIA_AT = "2026-08-09T23:04:32Z"
KEYS_AT = "2026-08-01T15:03:35Z"
KEYS_PUBLICATION_AT = "2026-08-08T00:00:00Z"
MAGNUM_PUBLICATION_AT = "2026-08-09T00:00:00Z"
# Visitor medium strings (language review of 29 November 2026): the material
# first, then the token. The Reas script types are p5@1.0.0 and, for Ex Nihilo
# (Cosmos), p5@1.9.0 in the retained Art Blocks metadata
# (evidence/casey-reas/raw/metadata/); Themes and Variations is js@na.
CASEY_WORK_MEDIUM = "Generative program (p5.js), stored on Ethereum and drawn live in a browser; ERC-721 token"
VERA_WORK_MEDIUM = "Generative program (JavaScript), stored on Ethereum and drawn live in a browser; ERC-721 token"
MAGNUM_PRESENTATION_MANIFEST_PATH = "records/accessions/6529NM.2026.002/public/presentation-manifest.json"


def magnum_work_medium(work_id: str) -> str:
    """The photograph's medium with the pixel size of its fixity-verified token source."""

    manifest = json.loads((ROOT / MAGNUM_PRESENTATION_MANIFEST_PATH).read_text(encoding="utf-8"))
    items = manifest.get("payload", manifest)["items"]
    source = next(item["source"] for item in items if item["work_entity_id"] == work_id)
    if source["mime_type"] != "image/jpeg":
        raise ValueError(f"{work_id}: unexpected token source type {source['mime_type']}")
    return (
        f"Photograph; digital image (JPEG), {source['pixel_width']:,} × {source['pixel_height']:,} px; "
        "ERC-721 token on Ethereum"
    )
KEYS_MEDIA_WITHDRAWAL_AT = "2026-08-09T00:32:21Z"
KEYS_MEDIA_DISPLAY_AT = "2026-08-11T21:56:04Z"
KEYS_CC0_AT = "2026-12-04T14:00:00Z"
KEYS_CC0_AMENDMENT_PATH = "records/programs/6529NM-AP-01/public/cc0-effectiveness-amendment-2026-12-04.md"
KEYS_PLACE_10_PAYMENT_AT = "2026-12-04T23:30:00Z"
KEYS_PLACE_10_PAYMENT_AMENDMENT_PATH = "records/programs/6529NM-AP-01/public/place-10-payment-amendment-2026-12-04.md"
KEYS_PAYMENTS_EVIDENCE_PATH = "evidence/keys-and-gates-artist-payments/summary.json"
KEYS_MEDIA_DISPLAY_AUTHORITY_ID = "6529NM-AP-01-MEDIA-DISPLAY-2026-08-11-009"
KEYS_MEDIA_DISPLAY_AUTHORITY_PATH = "records/programs/6529NM-AP-01/public/media-display-authorization-amendment-2026-08-11.md"
KEYS_ACCESSIBILITY_REVIEW_AT = "2026-08-11T22:44:52.647Z"
KEYS_ACCESSIBILITY_REVIEW_PATH = "records/programs/6529NM-AP-01/public/accessibility-review-2026-08-11.md"
KEYS_TITLE_DISPLAY_AMENDMENT_AT = "2026-08-18T12:45:00Z"
KEYS_TITLE_DISPLAY_AMENDMENT_PATH = "records/programs/6529NM-AP-01/public/title-display-amendment-2026-08-18.md"
KEYS_WORK_DISPLAY_TITLES = {
    "6529NM-AP-01-OUT-002": "the Artist in the Open Sea",
}
PROPOSAL_AT = "2026-08-06T13:19:30.726Z"
MAGNUM_CHAIN_AT = "2026-08-12T22:24:36.387Z"
MAGNUM_CUSTODY_EVIDENCE_PATH = "evidence/magnum-75-custody/summary.json"
MAGNUM_ACCESSION_LOT = "6529NM.2026.002"
MAGNUM_ACCESSION_CERTIFICATE_ID = "6529NM-ACC-2026-002"
MAGNUM_ACCESSION_CERTIFICATE_PATH = "records/accessions/6529NM.2026.002/accession-certificate.json"
MAGNUM_GAA_ID = "6529NM.2026.002.GAA-01"
WINNER_AT = "2026-08-08T10:15:02.0167151Z"
DIRECT_VISUAL_AT = "2026-08-08T14:25:44Z"
WINNER_OBSERVATION_ID = "6529NM-WAVE-OBS-2026-08-08-001"
WINNER_SOURCE_PATH = "records/proposed-gifts/6529NM-PG-2026-001/wave-status-observation-2026-08-08.json"
WINNER_SOURCE_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=002bfa4f-8416-48bf-b35e-38f354e9a9f0"
WAVE_PUBLICATION_OBSERVATION_ID = "6529NM-WAVE-PUB-OBS-2026-08-08-001"
WAVE_PUBLICATION_OBSERVATION_PATH = "records/proposed-gifts/6529NM-PG-2026-001/wave-publication-observation-2026-08-08.json"
MEDIA_DESCRIPTION_AMENDMENT_ID = "6529NM-MEDIA-DESC-AMD-2026-08-08-001"
MEDIA_DESCRIPTION_AMENDMENT_PATH = "records/proposed-gifts/6529NM-PG-2026-001/media-description-amendment-2026-08-08.json"
CASEY_MEDIA_AMENDMENT_ID = "6529NM-MEDIA-PRES-AMD-2026-08-09-001"
CASEY_MEDIA_AMENDMENT_PATH = "records/accessions/6529NM.2026.001/media-presentation-amendment-2026-08-09.json"
MAGNUM_SCHOLARSHIP_ROOT = "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship"
MAGNUM_PUBLICATION_RECORD_PATH = f"{MAGNUM_SCHOLARSHIP_ROOT}/publication-record.md"
MAGNUM_CATALOGUE_ESSAY_PATH = f"{MAGNUM_SCHOLARSHIP_ROOT}/essays/conflict-at-its-edges.md"
MAGNUM_PRESENTATION_AUTHORITY_ID = "6529NM-PG-2026-001-MEDIA-DISPLAY-2026-08-11-001"
MAGNUM_PRESENTATION_AUTHORITY_PATH = f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/public-presentation.md"
MAGNUM_ACCESSION_STATUS_PATH = "records/proposed-gifts/6529NM-PG-2026-001/public/status-amendments/2026-08-12-accession-completed.md"
MAGNUM_MEDIA_CONTINUITY_AT = "2026-08-12T07:37:56.984246Z"
MAGNUM_MEDIA_CONTINUITY_PATH = "records/proposed-gifts/6529NM-PG-2026-001/public/status-amendments/2026-08-12-media-source-continuity.md"
MAGNUM_MEDIA_CONTINUITY_ID = "6529NM-MEDIA-CONT-AMD-2026-08-12-001"
MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH = f"{MAGNUM_SCHOLARSHIP_ROOT}/machine/media-source-continuity-amendment.json"
VERA_AT = "2026-08-23T09:46:57.326Z"
VERA_PROPOSAL_ID = "6529NM-PG-2026-002"
VERA_WAVE_OBSERVATION_ID = "6529NM-WAVE-OBS-2026-08-23-002"
VERA_ACCESSION_LOT = "6529NM.2026.003"
VERA_ACCESSION_CERTIFICATE_ID = "6529NM-ACC-2026-003"
VERA_GAA_ID = "6529NM.2026.003.GAA-01"
VERA_OBJECT_ID = "6529NM.2026.003.01"
VERA_RIGHTS_ID = "6529NM.2026.003.RIGHTS.01"
VERA_CONDITION_ID = "6529NM.2026.003.COND.01"
VERA_PROPOSAL_ROOT = "records/proposed-gifts/6529NM-PG-2026-002"
VERA_SCHOLARSHIP_ROOT = f"{VERA_PROPOSAL_ROOT}/public/scholarship"
VERA_ACCESSION_ROOT = "records/accessions/6529NM.2026.003"
VERA_ACCESSION_STATEMENT_PATH = f"{VERA_ACCESSION_ROOT}/accession-statement.json"
VERA_ACCESSION_CERTIFICATE_PATH = f"{VERA_ACCESSION_ROOT}/accession-certificate.json"
VERA_GAA_PATH = f"{VERA_ACCESSION_ROOT}/gift-acceptance-authorization.json"
VERA_OBJECT_PATH = f"{VERA_ACCESSION_ROOT}/objects/6529NM.2026.003.01.json"
VERA_RIGHTS_PATH = f"{VERA_ACCESSION_ROOT}/rights/6529NM.2026.003.RIGHTS.01.json"
VERA_TECHNICAL_PATH = f"{VERA_ACCESSION_ROOT}/technical/6529NM.2026.003.01.json"
VERA_PRESENTATION_MANIFEST_PATH = f"{VERA_ACCESSION_ROOT}/public/presentation-manifest.json"
VERA_PRESENTATION_AUTHORITY_PATH = f"{VERA_ACCESSION_ROOT}/public/web-presentation-authority.md"
VERA_CUSTODY_EVIDENCE_PATH = "evidence/vera-molnar-210-custody/summary.json"
VERA_SOURCE_MANIFEST_PATH = "evidence/vera-molnar-210-sources/manifest.json"
VERA_OFFICIAL_STILL_PATH = "evidence/vera-molnar-210-sources/raw/official-preview.png"
VERA_TECHNICAL_MANIFEST_PATH = "evidence/vera-molnar-210-technical/manifest.json"
VERA_TECHNICAL_SUMMARY_PATH = "evidence/vera-molnar-210-technical/summary.json"
VERA_GENERATOR_URL = "https://generator.artblocks.io/1/0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d/210"
VERA_PREVIEW_URL = "https://media-proxy.artblocks.io/1/0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d/210.png"
VERA_TOKEN_URI = "https://token.artblocks.io/1/0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d/210"
VERA_CAIP19 = "eip155:1/erc721:0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d/210"
MAX_PAIN_CONSTRUCTOR_ID = "claude-code-task:max-pain-4188-accession-2026-10-18"
MAX_PAIN_AT = "2026-10-18T12:15:00Z"
MAX_PAIN_CONSTRUCTED_RECORD_IDS = {
    "6529NM-ACC-ENT-0005",
    "6529NM-ART-0025",
    "6529NM-CA-2026-006",
    "6529NM-MED-0060",
    "6529NM-MED-0061",
    "6529NM-PRJ-0009",
    "6529NM-W-0036",
    *(f"6529NM-REL-{index:04d}" for index in range(280, 288)),
}
MAX_PAIN_PROPOSAL_ID = "6529NM-PA-2026-001"
MAX_PAIN_GOVERNANCE_ID = "6529NM-GOV-1336667"
MAX_PAIN_POLICY_GOVERNANCE_ID = "6529NM-GOV-1282091"
MAX_PAIN_ACCESSION_LOT = "6529NM.2026.004"
MAX_PAIN_ACCESSION_CERTIFICATE_ID = "6529NM-ACC-2026-004"
MAX_PAIN_AQA_ID = "6529NM.2026.004.AQA-01"
MAX_PAIN_OBJECT_ID = "6529NM.2026.004.01"
MAX_PAIN_RIGHTS_ID = "6529NM.2026.004.RIGHTS.01"
MAX_PAIN_CONDITION_ID = "6529NM.2026.004.COND.01"
MAX_PAIN_PROPOSAL_PATH = f"records/proposed-acquisitions/{MAX_PAIN_PROPOSAL_ID}/proposal.json"
MAX_PAIN_GOVERNANCE_PATH = f"records/governance/{MAX_PAIN_GOVERNANCE_ID}.json"
MAX_PAIN_POLICY_GOVERNANCE_PATH = f"records/governance/{MAX_PAIN_POLICY_GOVERNANCE_ID}.json"
MAX_PAIN_ACCESSION_ROOT = "records/accessions/6529NM.2026.004"
MAX_PAIN_ACCESSION_STATEMENT_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/accession-statement.json"
MAX_PAIN_ACCESSION_CERTIFICATE_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/accession-certificate.json"
MAX_PAIN_AQA_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/acquisition-authorization.json"
MAX_PAIN_OBJECT_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/objects/{MAX_PAIN_OBJECT_ID}.json"
MAX_PAIN_RIGHTS_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/rights/{MAX_PAIN_RIGHTS_ID}.json"
MAX_PAIN_TECHNICAL_PATH = f"{MAX_PAIN_ACCESSION_ROOT}/technical/{MAX_PAIN_OBJECT_ID}.json"
MAX_PAIN_PUBLIC_ROOT = f"{MAX_PAIN_ACCESSION_ROOT}/public"
MAX_PAIN_PRESENTATION_AUTHORITY_PATH = f"{MAX_PAIN_PUBLIC_ROOT}/web-presentation-authority.md"
MAX_PAIN_CUSTODY_EVIDENCE_PATH = "evidence/xcopy-max-pain-4188-custody/summary.json"
MAX_PAIN_SOURCE_MANIFEST_PATH = "evidence/xcopy-max-pain-4188-sources/manifest.json"
MAX_PAIN_SOURCE_GIF_PATH = "evidence/xcopy-max-pain-4188-sources/raw/token-image.gif"
MAX_PAIN_SOURCE_METADATA_PATH = "evidence/xcopy-max-pain-4188-sources/raw/token-metadata.json"
MAX_PAIN_TECHNICAL_SUMMARY_PATH = "evidence/xcopy-max-pain-4188-technical/summary.json"
MAX_PAIN_FUNDING_SUMMARY_PATH = "evidence/xcopy-max-pain-4188-funding/summary.json"
MAX_PAIN_DISPLAY_EVIDENCE_PATH = "evidence/xcopy-max-pain-4188-display/manifest.json"
MAX_PAIN_IMAGE_CID = "QmTcTzTPgCyvF933oeFvB4GkPgaXtF6dKuQgvg32qqLYGF"
MAX_PAIN_TOKEN_URI = "ipfs://QmT9cJUe8NFwniMTjWHunf6YWgYRdACTyN7uAiZRuXP9ij/171000104188"
MAX_PAIN_CAIP19 = "eip155:1/erc721:0xd1169e5349d1cb9941f3dcba135c8a4b9eacfdde/171000104188"
MAX_PAIN_POSTER_WIDTH = 2400
MAX_PAIN_MEDIA_ROOT = "media/accessions/6529NM.2026.004"
MAX_PAIN_CDN_BASE = "https://d3lqz0a4bldqgf.cloudfront.net/museum/accessions/6529NM.2026.004"
MAX_PAIN_TRANSFORM_PATH = "webp-v2-q82-m6-fixed-icc"
MAX_PAIN_CREDIT = (
    "XCOPY, MAX PAIN #4188/7394, 2022. Purchase organized by Shelby, with funds raised from members of the "
    "6529 Network, 2026. CC0 1.0."
)
MAX_PAIN_PUBLIC_CREDIT = (
    "Purchase organized by Shelby, with funds raised from members of the 6529 Network, 2026"
)

SQUIGGLE_CONSTRUCTOR_ID = "claude-code-task:chromie-squiggle-6529-accession-2026-11-29"
SQUIGGLE_AT = "2026-11-29T15:00:00Z"
SQUIGGLE_CONSTRUCTED_RECORD_IDS = {
    "6529NM-ACC-ENT-0007",
    "6529NM-ART-0060",
    "6529NM-CA-2026-008",
    "6529NM-MED-0070",
    "6529NM-MED-0071",
    "6529NM-PRJ-0060",
    "6529NM-W-0060",
    *(f"6529NM-REL-{index:04d}" for index in range(400, 408)),
}
SQUIGGLE_GOVERNANCE_ID = "6529NM-GOV-1400081"
SQUIGGLE_GOVERNANCE_PATH = f"records/governance/{SQUIGGLE_GOVERNANCE_ID}.json"
SQUIGGLE_ACCESSION_LOT = "6529NM.2026.006"
SQUIGGLE_ACCESSION_CERTIFICATE_ID = "6529NM-ACC-2026-006"
SQUIGGLE_AQA_ID = "6529NM.2026.006.AQA-01"
SQUIGGLE_OBJECT_ID = "6529NM.2026.006.01"
SQUIGGLE_RIGHTS_ID = "6529NM.2026.006.RIGHTS.01"
SQUIGGLE_CONDITION_ID = "6529NM.2026.006.COND.01"
SQUIGGLE_ACCESSION_ROOT = "records/accessions/6529NM.2026.006"
SQUIGGLE_ACCESSION_STATEMENT_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/accession-statement.json"
SQUIGGLE_ACCESSION_CERTIFICATE_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/accession-certificate.json"
SQUIGGLE_AQA_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/acquisition-authorization.json"
SQUIGGLE_OBJECT_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/objects/{SQUIGGLE_OBJECT_ID}.json"
SQUIGGLE_RIGHTS_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/rights/{SQUIGGLE_RIGHTS_ID}.json"
SQUIGGLE_TECHNICAL_PATH = f"{SQUIGGLE_ACCESSION_ROOT}/technical/{SQUIGGLE_OBJECT_ID}.json"
SQUIGGLE_PUBLIC_ROOT = f"{SQUIGGLE_ACCESSION_ROOT}/public"
SQUIGGLE_PRESENTATION_AUTHORITY_PATH = f"{SQUIGGLE_PUBLIC_ROOT}/web-presentation-authority.md"
SQUIGGLE_PRESENTATION_MANIFEST_PATH = f"{SQUIGGLE_PUBLIC_ROOT}/presentation-manifest.json"
SQUIGGLE_CUSTODY_EVIDENCE_PATH = "evidence/chromie-squiggle-6529-custody/summary.json"
SQUIGGLE_FUNDING_EVIDENCE_PATH = "evidence/chromie-squiggle-6529-funding/summary.json"
SQUIGGLE_TECHNICAL_MANIFEST_PATH = "evidence/chromie-squiggle-6529-technical/manifest.json"
SQUIGGLE_TECHNICAL_SUMMARY_PATH = "evidence/chromie-squiggle-6529-technical/summary.json"
SQUIGGLE_OFFICIAL_STILL_PATH = "evidence/chromie-squiggle-6529-technical/raw/http/preview.png"
SQUIGGLE_METADATA_PATH = "evidence/chromie-squiggle-6529-technical/raw/http/token-metadata.json"
SQUIGGLE_SCRIPT_PATH = "evidence/chromie-squiggle-6529-technical/derived/scripts/project-0-script-00.js.txt"
SQUIGGLE_LICENCE_PATH = "evidence/chromie-squiggle-6529-sources/derived/chromie-squiggles-nft-license-transcript.txt"
SQUIGGLE_GENERATOR_URL = "https://generator.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529"
SQUIGGLE_PREVIEW_URL = "https://media-proxy.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529.png"
SQUIGGLE_TOKEN_URI = "https://token.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529"
SQUIGGLE_CAIP19 = "eip155:1/erc721:0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529"
SQUIGGLE_CREDIT = (
    "Snowfro (Erick Calderon), Chromie Squiggle #6529, 2021. Purchased with the proceeds of Meme Card #550, "
    "proposed by RegularDad, and a contribution from MadaCollects, 2026"
)
SQUIGGLE_PUBLIC_CREDIT = "Purchased with the proceeds of Meme Card #550, proposed by RegularDad, and a contribution from MadaCollects, 2026"
SQUIGGLE_RIGHTS_LABEL = "Chromie Squiggles NFT License; artist holds the intellectual property"
SQUIGGLE_STILL_ALT = (
    "Generative drawing: a thick grey line loops across a white field to a violet dot at upper right, with thin green and "
    "blue arcs inside the grey."
)
SQUIGGLE_LIVE_ALT = (
    "Interactive generative drawing: a thick grey line loops across a white field to a violet dot at upper right, with "
    "thin coloured arcs inside it."
)

# The Collection in Museum Standards, an essay on the standards the Museum's
# record uses. It belongs to no single work or acquisition, so it is a
# RESEARCH_PUBLICATION of its own. RP-0004 stays reserved by the Salgado module.
STANDARDS_ESSAY_CONSTRUCTOR_ID = "claude-code-task:museum-standards-essay-2026-11-29"
STANDARDS_ESSAY_AT = "2026-11-29T19:18:45Z"
# Version 1.1.0 of the essay, committed at 1a187c03. The entity describes this
# version, so its observation and evidence carry this time; its construction
# and publication_date keep 29 November.
STANDARDS_ESSAY_REVISED_AT = "2026-12-12T11:06:18Z"
STANDARDS_ESSAY_SLUG = "the-collection-in-museum-standards"
STANDARDS_ESSAY_TITLE = "The Collection in Museum Standards"
STANDARDS_ESSAY_PATH = f"records/essays/public/{STANDARDS_ESSAY_SLUG}.md"
STANDARDS_ESSAY_CONSTRUCTED_RECORD_IDS = {"6529NM-RP-0005"}

# Per-accession data used by source resolution and record construction. A new
# accession adds rows here; it never adds lot literals to the resolver code.
#
# Accession lots whose object, rights, and condition record IDs resolve to
# repository paths. An unlisted lot fails closed in evidence classification.
PUBLIC_GRAPH_ACCESSION_LOT_IDS: tuple[str, ...] = (
    "6529NM.2026.001",
    "6529NM.2026.002",
    "6529NM.2026.003",
    MAX_PAIN_ACCESSION_LOT,
    SQUIGGLE_ACCESSION_LOT,
)
# Exact accession-level record IDs (lot statement, certificate, authorization,
# Wave status observation, and lot-specific evidence records) -> repository path.
ACCESSION_SOURCE_RECORD_PATHS: dict[str, str] = {
    "6529NM.2026.001": "records/accessions/6529NM.2026.001/accession-statement.json",
    "6529NM-ACC-2026-001": "records/accessions/6529NM.2026.001/accession-certificate.json",
    "6529NM.2026.001.VO-01": "records/accessions/6529NM.2026.001/visual-observation-record.json",
    "6529NM.2026.001.DILIGENCE-01": "records/accessions/6529NM.2026.001/post-accession-diligence.json",
    MAGNUM_ACCESSION_LOT: "records/accessions/6529NM.2026.002/accession-statement.json",
    MAGNUM_ACCESSION_CERTIFICATE_ID: MAGNUM_ACCESSION_CERTIFICATE_PATH,
    MAGNUM_GAA_ID: "records/accessions/6529NM.2026.002/gift-acceptance-authorization.json",
    VERA_ACCESSION_LOT: VERA_ACCESSION_STATEMENT_PATH,
    VERA_ACCESSION_CERTIFICATE_ID: VERA_ACCESSION_CERTIFICATE_PATH,
    VERA_GAA_ID: VERA_GAA_PATH,
    VERA_WAVE_OBSERVATION_ID: f"{VERA_PROPOSAL_ROOT}/wave-status-observation.json",
    MAX_PAIN_ACCESSION_LOT: MAX_PAIN_ACCESSION_STATEMENT_PATH,
    MAX_PAIN_ACCESSION_CERTIFICATE_ID: MAX_PAIN_ACCESSION_CERTIFICATE_PATH,
    MAX_PAIN_AQA_ID: MAX_PAIN_AQA_PATH,
    SQUIGGLE_ACCESSION_LOT: SQUIGGLE_ACCESSION_STATEMENT_PATH,
    SQUIGGLE_ACCESSION_CERTIFICATE_ID: SQUIGGLE_ACCESSION_CERTIFICATE_PATH,
    SQUIGGLE_AQA_ID: SQUIGGLE_AQA_PATH,
}
# Standalone GOVERNANCE_DECISION envelope records. Decisions without a row
# resolve to the governed snapshot register records/governance/decisions.json.
GOVERNANCE_RECORD_PATHS: dict[str, str] = {
    MAX_PAIN_POLICY_GOVERNANCE_ID: MAX_PAIN_POLICY_GOVERNANCE_PATH,
    MAX_PAIN_GOVERNANCE_ID: MAX_PAIN_GOVERNANCE_PATH,
    SQUIGGLE_GOVERNANCE_ID: SQUIGGLE_GOVERNANCE_PATH,
}
# Proposal ID prefixes -> proposal source record, checked in order.
PROPOSAL_SOURCE_PATHS: tuple[tuple[str, str], ...] = (
    ("6529NM-PG-2026-001", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json"),
    (VERA_PROPOSAL_ID, f"{VERA_PROPOSAL_ROOT}/proposal.json"),
    (MAX_PAIN_PROPOSAL_ID, MAX_PAIN_PROPOSAL_PATH),
)
# Records constructed by a later accession task keep that task's constructor
# identity and construction time; every other generated record uses the
# baseline graph constructor.
ACCESSION_CONSTRUCTION_SCOPES: tuple[tuple[str, str, frozenset[str]], ...] = (
    (VERA_CONSTRUCTOR_ID, VERA_AT, frozenset(VERA_CONSTRUCTED_RECORD_IDS)),
    (MAX_PAIN_CONSTRUCTOR_ID, MAX_PAIN_AT, frozenset(MAX_PAIN_CONSTRUCTED_RECORD_IDS)),
    (SQUIGGLE_CONSTRUCTOR_ID, SQUIGGLE_AT, frozenset(SQUIGGLE_CONSTRUCTED_RECORD_IDS)),
    (STANDARDS_ESSAY_CONSTRUCTOR_ID, STANDARDS_ESSAY_AT, frozenset(STANDARDS_ESSAY_CONSTRUCTED_RECORD_IDS)),
)
MAGNUM_WORK_PUBLICATION_PATHS = {
    "6529NM-PG-2026-001.OBJ-001": f"{MAGNUM_SCHOLARSHIP_ROOT}/works/01-david-seymour-127.md",
    "6529NM-PG-2026-001.OBJ-002": f"{MAGNUM_SCHOLARSHIP_ROOT}/works/02-larry-towell-145.md",
    "6529NM-PG-2026-001.OBJ-003": f"{MAGNUM_SCHOLARSHIP_ROOT}/works/03-micha-bar-am-97.md",
    "6529NM-PG-2026-001.OBJ-004": f"{MAGNUM_SCHOLARSHIP_ROOT}/works/04-moises-saman-44.md",
    "6529NM-PG-2026-001.OBJ-005": f"{MAGNUM_SCHOLARSHIP_ROOT}/works/05-lorenzo-meloni-104.md",
}
MAGNUM_PUBLICATION_COMPONENT_PATHS = (
    f"{MAGNUM_SCHOLARSHIP_ROOT}/artists/david-seymour.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/artists/larry-towell.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/artists/lorenzo-meloni.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/artists/micha-bar-am.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/artists/moises-saman.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/caption-evidence.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/chronologies.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/media-plan.md",
    MAGNUM_PRESENTATION_AUTHORITY_PATH,
    f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/rights-technical-provenance.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/dossiers/source-and-rights-record.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/entities/conflict-at-its-edges.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/entities/magnum-photos-75.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/entities/magnum-photos.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/essays/acquisition-narrative.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/essays/conflict-at-its-edges.md",
    f"{MAGNUM_SCHOLARSHIP_ROOT}/sources/source-register.md",
    *MAGNUM_WORK_PUBLICATION_PATHS.values(),
)
MAGNUM_PUBLIC_EVIDENCE_LOCATORS = {
    "6529NM-PG-2026-001": WINNER_SOURCE_URL,
    "records/proposed-gifts/6529NM-PG-2026-001/proposal.json": WINNER_SOURCE_URL,
    "records/proposed-gifts/6529NM-PG-2026-001/wave-storm.json": WINNER_SOURCE_URL,
    WINNER_OBSERVATION_ID: WINNER_SOURCE_URL,
    WINNER_SOURCE_PATH: WINNER_SOURCE_URL,
    WAVE_PUBLICATION_OBSERVATION_ID: WINNER_SOURCE_URL,
    WAVE_PUBLICATION_OBSERVATION_PATH: WINNER_SOURCE_URL,
    MEDIA_DESCRIPTION_AMENDMENT_ID: MAGNUM_WORK_PUBLICATION_PATHS["6529NM-PG-2026-001.OBJ-003"],
    MEDIA_DESCRIPTION_AMENDMENT_PATH: MAGNUM_WORK_PUBLICATION_PATHS["6529NM-PG-2026-001.OBJ-003"],
    MAGNUM_PRESENTATION_AUTHORITY_ID: MAGNUM_PRESENTATION_AUTHORITY_PATH,
    MAGNUM_PRESENTATION_AUTHORITY_PATH: MAGNUM_PRESENTATION_AUTHORITY_PATH,
    MAGNUM_ACCESSION_STATUS_PATH: MAGNUM_ACCESSION_STATUS_PATH,
    MAGNUM_MEDIA_CONTINUITY_PATH: MAGNUM_MEDIA_CONTINUITY_PATH,
    MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH: MAGNUM_MEDIA_CONTINUITY_PATH,
    **MAGNUM_WORK_PUBLICATION_PATHS,
}
JCS_ID = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
ZERO32 = "0x" + "0" * 64
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
LOGICAL_RECORD_BASE = "https://6529networkmuseum.org/"
PUBLIC_ENTITY_SCHEMA = "0xd8aef6592fe156c4c3c10e59de540f5cdf8b130eedca322e0e22b30764bee1a9"
PUBLIC_RELATION_SCHEMA = "0xaa76f1b93e01ae7a1cff2717b0c814df772fd26d3997a47847a1887cba6756de"
WAVE_STATUS_SCHEMA = "0xfe0b5244859ffb994766ff3aeace88f12961e07bb97941c647044327737c9be1"
TYPED_REFERENCE_REGISTRY_ID = "PUBLIC_TYPED_REFERENCE_REGISTRY_V1"
IDENTITY_BINDING_ENTITY_TYPES = (
    "INSTITUTION",
    "COLLECTION",
    "AGENT",
    "ARTIST",
    "ORGANIZATION",
    "WORK",
    "PROJECT_OR_SERIES",
    "CURATED_ACQUISITION",
    "ACQUISITION_PROGRAM",
    "ACCESSION",
    "RESEARCH_PUBLICATION",
    "MEDIA_REFERENCE",
)
IDENTITY_BINDING_AUXILIARY_TYPES = ("WORK_LIFECYCLE_OBSERVATION",)
IDENTITY_BINDING_TYPES = (*IDENTITY_BINDING_ENTITY_TYPES, *IDENTITY_BINDING_AUXILIARY_TYPES)
ASSEMBLY_ARTIST_BATCHES = load_assembly_artist_batches()
# Records constructed by an Assembly artist batch carry that batch's
# constructor and construction time; amended records take them on when the
# amendment is applied.
ASSEMBLY_CONSTRUCTION = {
    record_id: (batch["constructor_id"], batch["constructed_at"])
    for batch in ASSEMBLY_ARTIST_BATCHES
    for artist in batch["artists"]
    for record_id in (artist["agent_id"], artist["artist_id"])
}


class DuplicateJsonKeyError(ValueError):
    """Raised when a source JSON object repeats a key."""


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=reject_duplicate_keys)


def identity_binding_indexes(identity_inventory: dict[str, Any]) -> dict[str, dict[str, str]]:
    """Load governed source-key → canonical-ID bindings and fail closed.

    Source order is not an identity source. Every public identity is assigned in
    the versioned inventory, and missing categories plus duplicate keys or
    canonical IDs are rejected before generation begins.
    """

    raw_bindings = identity_inventory.get("identity_bindings")
    if not isinstance(raw_bindings, dict):
        raise ValueError("public identity inventory is missing identity_bindings")
    indexes: dict[str, dict[str, str]] = {}
    patterns = identity_inventory.get("entity_id_patterns", {})
    if not isinstance(patterns, dict) or set(patterns) != set(IDENTITY_BINDING_TYPES):
        raise ValueError("public identity patterns must exactly cover every governed identity binding type")
    if set(raw_bindings) != set(IDENTITY_BINDING_TYPES):
        raise ValueError("public identity bindings must exactly cover every governed identity binding type")
    retired_rows = identity_inventory.get("retired_identity_ids", [])
    if not isinstance(retired_rows, list):
        raise ValueError("public identity inventory retired_identity_ids must be a list")
    retired_ids: set[str] = set()
    for row in retired_rows:
        if not isinstance(row, dict) or not isinstance(row.get("entity_id"), str) or not isinstance(row.get("entity_type"), str):
            raise ValueError("invalid retired public identity tombstone")
        retired_id = row["entity_id"]
        if retired_id in retired_ids:
            raise ValueError(f"duplicate retired public identity {retired_id!r}")
        retired_ids.add(retired_id)
    for entity_type in IDENTITY_BINDING_TYPES:
        rows = raw_bindings.get(entity_type)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"public identity inventory has no {entity_type} identity bindings")
        by_source: dict[str, str] = {}
        seen_ids: set[str] = set()
        pattern = patterns.get(entity_type) if isinstance(patterns, dict) else None
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("source_key"), str) or not isinstance(row.get("entity_id"), str):
                raise ValueError(f"invalid {entity_type} identity binding")
            source_key = row["source_key"]
            entity_id = row["entity_id"]
            if source_key in by_source:
                raise ValueError(f"duplicate {entity_type} identity binding source_key {source_key!r}")
            if entity_id in seen_ids:
                raise ValueError(f"duplicate {entity_type} identity binding entity_id {entity_id!r}")
            if entity_id in retired_ids:
                raise ValueError(f"{entity_type} identity binding reuses retired entity_id {entity_id!r}")
            if isinstance(pattern, str) and not re.fullmatch(pattern, entity_id):
                raise ValueError(f"{entity_type} identity binding {entity_id!r} violates governed pattern")
            by_source[source_key] = entity_id
            seen_ids.add(entity_id)
        indexes[entity_type] = by_source
    return indexes


def resolve_identity_ids(identity_inventory: dict[str, Any], entity_type: str, source_keys: list[str]) -> list[str]:
    """Resolve source keys through the governed fixed identity inventory."""

    index = identity_binding_indexes(identity_inventory).get(entity_type)
    if index is None:
        raise ValueError(f"unsupported identity binding type {entity_type!r}")
    missing = [source_key for source_key in source_keys if source_key not in index]
    if missing:
        raise ValueError(f"missing {entity_type} identity bindings for {sorted(set(missing))}")
    return [index[source_key] for source_key in source_keys]


def semantic_relation_key(relation_type: str, source: str, target: str, qualifier: dict[str, Any]) -> str:
    """Return the governed relation identity independent of emission order.

    Qualifiers are assertion attributes, not identity for this closed graph;
    a later display-order, status, media-context, or role amendment therefore
    preserves the relation record ID.
    """

    return "|".join((relation_type, source, target))


def relation_binding_indexes(identity_inventory: dict[str, Any]) -> dict[str, str]:
    """Load active semantic relation keys and preserve retired identities."""

    rows = identity_inventory.get("relation_bindings")
    if not isinstance(rows, list) or not rows:
        raise ValueError("public relation identity inventory is missing relation_bindings")
    by_key: dict[str, str] = {}
    seen_ids: set[str] = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("source_key"), str) or not isinstance(row.get("relation_id"), str):
            raise ValueError("invalid public relation identity binding")
        key = row["source_key"]
        relation_id = row["relation_id"]
        if key in by_key:
            raise ValueError(f"duplicate relation identity source_key {key!r}")
        if relation_id in seen_ids:
            raise ValueError(f"duplicate relation identity relation_id {relation_id!r}")
        if not re.fullmatch(r"6529NM-REL-[0-9]{4}", relation_id):
            raise ValueError(f"relation identity {relation_id!r} violates the governed ID pattern")
        by_key[key] = relation_id
        seen_ids.add(relation_id)
    retired_rows = identity_inventory.get("retired_relation_ids", [])
    if not isinstance(retired_rows, list):
        raise ValueError("public relation identity inventory retired_relation_ids must be a list")
    seen_retired_keys: set[str] = set()
    for row in retired_rows:
        if not isinstance(row, dict) or not isinstance(row.get("source_key"), str) or not isinstance(row.get("relation_id"), str):
            raise ValueError("invalid retired public relation identity tombstone")
        key = row["source_key"]
        relation_id = row["relation_id"]
        if key in by_key or key in seen_retired_keys:
            raise ValueError(f"retired public relation source_key {key!r} is duplicated or active")
        if relation_id in seen_ids:
            raise ValueError(f"retired public relation ID {relation_id!r} is reused by an active binding")
        if not re.fullmatch(r"6529NM-REL-[0-9]{4}", relation_id):
            raise ValueError(f"retired relation identity {relation_id!r} violates the governed ID pattern")
        seen_retired_keys.add(key)
        seen_ids.add(relation_id)
    return by_key


def keccak256(value: bytes) -> str:
    digest = keccak.new(digest_bits=256)
    digest.update(value)
    return "0x" + digest.hexdigest()


def sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def github_uri(repository_path: str) -> str:
    return GITHUB + repository_path.replace("\\", "/")


def logical_record_uri(repository_path: str) -> str:
    """Return the stable logical URI used by an off-chain record envelope.

    GitHub blob/main links remain evidence/source locators. They are mutable
    presentation links and are never the authoritative envelope locator.
    """

    return LOGICAL_RECORD_BASE + repository_path.replace("\\", "/")


def _accession_lot_alternation() -> str:
    """Regex alternation over the governed public-graph accession lots."""

    return "|".join(re.escape(lot) for lot in PUBLIC_GRAPH_ACCESSION_LOT_IDS)


def source_repository_path(source: str) -> str:
    if source.startswith(("records/", "evidence/", "schemas/", "docs/")):
        return source
    lots = _accession_lot_alternation()
    match = re.fullmatch(rf"(?P<lot>{lots})\.\d{{2}}", source)
    if match:
        return f"records/accessions/{match.group('lot')}/objects/{source}.json"
    match = re.fullmatch(rf"(?P<lot>{lots})\.RIGHTS\.(?P<item>\d{{2}})", source)
    if match:
        return f"records/accessions/{match.group('lot')}/rights/{source}.json"
    match = re.fullmatch(rf"(?P<lot>{lots})\.COND\.(?P<item>\d{{2}})", source)
    if match:
        return f"records/accessions/{match.group('lot')}/technical/{match.group('lot')}.{match.group('item')}.json"
    if source in ACCESSION_SOURCE_RECORD_PATHS:
        return ACCESSION_SOURCE_RECORD_PATHS[source]
    if source == WINNER_OBSERVATION_ID:
        return WINNER_SOURCE_PATH
    if source == WAVE_PUBLICATION_OBSERVATION_ID:
        return WAVE_PUBLICATION_OBSERVATION_PATH
    if source == MEDIA_DESCRIPTION_AMENDMENT_ID:
        return MEDIA_DESCRIPTION_AMENDMENT_PATH
    if source == CASEY_MEDIA_AMENDMENT_ID:
        return CASEY_MEDIA_AMENDMENT_PATH
    if source in GOVERNANCE_RECORD_PATHS:
        return GOVERNANCE_RECORD_PATHS[source]
    if source.startswith("6529NM-GOV-"):
        return "records/governance/decisions.json"
    match = re.fullmatch(r"6529NM-AP-01-OUT-(\d{3})", source)
    if match:
        return f"records/programs/6529NM-AP-01/outcomes/OUT-{match.group(1)}.json"
    if source == "6529NM-AP-01":
        return "records/programs/6529NM-AP-01/program.json"
    for proposal_prefix, proposal_path in PROPOSAL_SOURCE_PATHS:
        if source.startswith(proposal_prefix):
            return proposal_path
    if re.fullmatch(r"6529NM-(?:I|C|AGT|ART|ORG|W|PRJ|CA|AP-ENT|ACC-ENT|RP|MED|REL)-[A-Za-z0-9.-]+", source):
        if source.startswith("6529NM-REL-"):
            return f"records/relations/{source}.json"
        return f"records/entities/{source}.json"
    return source


EVIDENCE_CLASSES = frozenset({"A", "B", "C", "D", "E"})


def source_record_evidence_class(source: str) -> str:
    """Resolve a stable source family to a record-model evidence class.

    This registry is keyed by normalized source identifiers and repository
    paths, never by human-readable labels. Context-sensitive projections
    (for example media rights versus source observation) pass an explicit
    class to :func:`evidence` instead.
    """

    source_text = source.casefold()
    repository_path = source_repository_path(source).casefold()
    if source == MEDIA_DESCRIPTION_AMENDMENT_ID:
        return "C"
    if source == WAVE_PUBLICATION_OBSERVATION_ID:
        return "B"
    if source_text.startswith(("eip155:", "ethereum:")) or "raw/rpc/" in source_text:
        return "A"
    if repository_path.startswith("third-party/") or repository_path.startswith("sources/third-party/"):
        return "D"
    if "/public/casey-reas-collection-essay.md" in repository_path or "/public/curatorial-" in repository_path:
        return "E"
    if repository_path.startswith("docs/") and any(token in repository_path for token in ("interpret", "essay", "curat")):
        return "E"
    if repository_path.startswith("evidence/"):
        return "C"
    if repository_path.startswith("media/") or "/public/media/" in repository_path or "/media/" in repository_path:
        return "C"
    if "/technical/" in repository_path or "condition" in repository_path or "visual-observation" in repository_path or "fixity" in repository_path or "diligence" in repository_path:
        return "C"
    if (
        repository_path.startswith(("records/governance/", "records/programs/", "records/proposed-gifts/", "records/proposed-acquisitions/", "records/accessions/"))
        or source_text.startswith("https://6529.io/")
        or re.fullmatch(r"6529NM-(?:GOV|AP|AP-01-OUT|PG|ACC|CA|WAVE|REL|MED|ORG|ART|AGT|PRJ|W)-[A-Za-z0-9.-]+", source)
        or re.fullmatch(rf"(?:{_accession_lot_alternation()})(?:\.(?:RIGHTS|DILIGENCE)\.\d{{2}}|\.\d{{2}})?", source)
    ):
        return "B"
    raise ValueError(f"unclassified evidence source family: source={source!r}")


def evidence(label: str, source: str, observed_at: str, evidence_class: str) -> dict[str, Any]:
    """Construct evidence with a mandatory, non-label-derived class."""

    if evidence_class not in EVIDENCE_CLASSES:
        raise ValueError(f"invalid evidence class {evidence_class!r} for {label!r}: {source!r}")
    uri = source if source.startswith(("https://", "ipfs://", "ar://")) else github_uri(source_repository_path(source))
    return {"label": label, "uri": uri, "observed_at": observed_at, "evidence_class": evidence_class}


def source_evidence(label: str, source: str, observed_at: str) -> dict[str, Any]:
    """Construct evidence through the governed stable source-family registry."""

    public_locator = MAGNUM_PUBLIC_EVIDENCE_LOCATORS.get(source, source)
    return evidence(label, public_locator, observed_at, source_record_evidence_class(source))


def names(value: str, source_kind: str, refs: list[str], observed_at: str | None = None) -> list[dict[str, Any]]:
    observed_at = observed_at or (CASEY_AT if any("6529NM.2026.001" in ref for ref in refs) else KEYS_AT)
    evidence_refs: list[dict[str, Any]] = []
    seen: set[str] = set()
    for ref in refs:
        item = source_evidence("Name source", ref, observed_at)
        key = json.dumps(item, sort_keys=True)
        if key not in seen:
            seen.add(key)
            evidence_refs.append(item)
    return [{"value": value, "variant_role": "preferred", "source_kind": source_kind, "evidence_refs": evidence_refs}]


def names_with_source_label(value: str, source_kind: str, refs: list[str], observed_at: str | None = None) -> list[dict[str, Any]]:
    observed_at = observed_at or PROPOSAL_AT
    variants = names(value, source_kind, refs, observed_at)
    variants.append({"value": value, "variant_role": "source_label", "source_kind": source_kind, "evidence_refs": [source_evidence("Raw issuer label", ref, observed_at) for ref in refs]})
    return variants


def fact(
    status: str,
    observed_at: str,
    refs: list[str],
    notes: str,
    *,
    evidence_class: str | None = None,
    evidence_label: str = "Source record",
    evidence_refs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Construct an independent fact without deriving class from prose.

    Ordinary source-record facts use the stable source-family registry. A
    context-sensitive fact can provide an explicit class or fully constructed
    evidence refs; the evidence() boundary itself remains class-mandatory.
    """

    if evidence_refs is None:
        evidence_refs = [
            evidence(evidence_label, ref, observed_at, evidence_class)
            if evidence_class is not None
            else source_evidence(evidence_label, ref, observed_at)
            for ref in refs
        ]
    return {"status": status, "as_of": observed_at, "evidence_refs": evidence_refs, "notes": notes}


def lifecycle_observation(observation_id: str, status: str, source_status: str, observed_at: str, refs: list[str], notes: str, evidence_refs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    profile = {
        "observation_id": observation_id,
        "status": status,
        "source_status": source_status,
        "observed_at": observed_at,
        "source_record_ids": sorted(set(refs)),
        "evidence_refs": evidence_refs or [source_evidence("Lifecycle source", ref, observed_at) for ref in refs],
        "notes": notes,
    }
    return profile


def authoritative_typed_reference(
    reference_type: str,
    record_id: str,
    target_type: str,
    evidence_refs: list[dict[str, Any]],
    *,
    source_status: str | None = None,
) -> dict[str, Any]:
    """Build a typed reference to one exact source record.

    The target kind and target record type are intentionally carried in the
    projection. The validator resolves the ID against the repository source
    register and rejects a missing or type-mismatched record.
    """

    reference: dict[str, Any] = {
        "reference_type": reference_type,
        "record_id": record_id,
        "source_record_id": record_id,
        "target_kind": "authoritative_record",
        "target_type": target_type,
        "registry_id": None,
        "evidence_refs": evidence_refs,
    }
    if source_status is not None:
        reference["source_status"] = source_status
    return reference


def governed_typed_reference(
    identity_inventory: dict[str, Any],
    reference_type: str,
    target_id: str,
    source_record_id: str,
    evidence_refs: list[dict[str, Any]],
    *,
    source_status: str | None = None,
) -> dict[str, Any]:
    """Build a typed reference from an exact governed registry row."""

    rows = identity_inventory.get("typed_reference_registry")
    if not isinstance(rows, list):
        raise ValueError("public identity inventory is missing typed_reference_registry")
    matches = [
        row for row in rows
        if isinstance(row, dict)
        and row.get("registry_id") == TYPED_REFERENCE_REGISTRY_ID
        and row.get("reference_type") == reference_type
        and row.get("target_id") == target_id
    ]
    if len(matches) != 1:
        raise ValueError(f"typed reference registry must contain exactly one {reference_type} target {target_id!r}")
    target = matches[0]
    if target.get("authoritative_record_id") != source_record_id:
        raise ValueError(
            f"typed reference registry target {target_id!r} is bound to "
            f"{target.get('authoritative_record_id')!r}, not {source_record_id!r}"
        )
    reference: dict[str, Any] = {
        "reference_type": reference_type,
        "record_id": target_id,
        "source_record_id": source_record_id,
        "target_kind": "governed_typed_registry",
        "target_type": target["target_type"],
        "registry_id": TYPED_REFERENCE_REGISTRY_ID,
        "caip19": target.get("caip19"),
        "evidence_refs": evidence_refs,
    }
    if source_status is not None:
        reference["source_status"] = source_status
    return reference


def construction_scope(record_id: str) -> tuple[str, str]:
    """Return the constructor ID and construction time that own a generated record."""

    for constructor_id, constructed_at, record_ids in ACCESSION_CONSTRUCTION_SCOPES:
        if record_id in record_ids:
            return constructor_id, constructed_at
    return CONSTRUCTOR_ID, GENERATED_AT


def common(record_type: str, record_id: str, effective_at: str, refs: list[str], evidence_refs: list[dict[str, Any]]) -> dict[str, Any]:
    constructor_id, constructed_at = construction_scope(record_id)
    if record_id in ASSEMBLY_CONSTRUCTION:
        constructor_id, constructed_at = ASSEMBLY_CONSTRUCTION[record_id]
    profile = {
        "record_id": record_id,
        "record_type": record_type,
        "schema_id": PUBLIC_ENTITY_SCHEMA if record_type == "PUBLIC_ENTITY" else PUBLIC_RELATION_SCHEMA if record_type == "PUBLIC_RELATION" else WAVE_STATUS_SCHEMA,
        "subject_id": record_id,
        "visibility": "public",
        "record_version": "1.0.0",
        "created_at": constructed_at,
        "observed_at": effective_at,
        "effective_at": effective_at,
        "constructor": {"id": constructor_id, "role": "constructor", "observed_at": constructed_at},
        "reviewer": None,
        "record_status": "review_pending",
        "review_status": "pending_independent_review",
        "payload_sha256": "sha256:" + "0" * 64,
        "references": sorted(set(refs)),
        "evidence_refs": evidence_refs,
    }
    return profile


def finalize(
    payload: dict[str, Any],
    relative_path: str,
    reviewed: bool,
    reviewer_id: str | None,
    *,
    reviewed_at: str | None = None,
    reviewed_commit: str | None = None,
    reviewed_manifest_sha256: str | None = None,
    reviewed_manifest_keccak: str | None = None,
) -> dict[str, Any]:
    if reviewed:
        if not isinstance(reviewer_id, str) or not reviewer_id:
            raise ValueError("--reviewed requires --reviewer-id from an independent reviewer")
        if not isinstance(reviewed_at, str) or not reviewed_at:
            raise ValueError("--reviewed requires an explicit --reviewed-at")
        if not isinstance(reviewed_commit, str) or not re.fullmatch(r"[0-9a-f]{40}", reviewed_commit):
            raise ValueError("--reviewed requires a 40-character lowercase --reviewed-commit")
        if not isinstance(reviewed_manifest_sha256, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", reviewed_manifest_sha256):
            raise ValueError("--reviewed requires --reviewed-manifest-sha256 as sha256:<64 lowercase hex>")
        if not isinstance(reviewed_manifest_keccak, str) or not re.fullmatch(r"0x[0-9a-f]{64}", reviewed_manifest_keccak):
            raise ValueError("--reviewed requires --reviewed-manifest-keccak as 0x<64 lowercase hex>")
        created_at = datetime.datetime.fromisoformat(payload["created_at"].replace("Z", "+00:00"))
        review_time = datetime.datetime.fromisoformat(reviewed_at.replace("Z", "+00:00"))
        if review_time <= created_at:
            raise ValueError("--reviewed-at must be after construction time")
        payload["reviewer"] = {
            "id": reviewer_id,
            "role": "reviewer",
            "reviewed_at": reviewed_at,
            "reviewed_manifest_sha256": reviewed_manifest_sha256,
            "reviewed_manifest_keccak": reviewed_manifest_keccak,
            "reviewed_commit": reviewed_commit,
            "reviewer_ids": [reviewer_id],
            "outcome": "approved",
        }
        payload["record_status"] = "reviewed"
        payload["review_status"] = "reviewed"
    # Re-finalization is used for append-only construction amendments. Always
    # zero the prior commitment first so a second pass cannot hash the stale
    # digest into its own replacement.
    payload["payload_sha256"] = "sha256:" + "0" * 64
    payload["payload_sha256"] = sha256_bytes(canonicalize(payload))
    effective_seconds = int(datetime.datetime.fromisoformat(payload["effective_at"].replace("Z", "+00:00")).timestamp())
    record_type = payload["record_type"]
    return {
        "$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json",
        "envelope": {
            "recordType": record_type,
            "subjectId": keccak256(f"6529networkmuseum.subject.{record_type.lower()}.v1:{payload['record_id']}".encode("utf-8")),
            "contentHash": {"algorithm": 1, "digest": keccak256(canonicalize(payload)), "canonicalizationId": JCS_ID},
            "uri": logical_record_uri(relative_path),
            "schemaId": payload["schema_id"],
            "signatureScheme": ZERO32,
            "signatureHash": {"algorithm": 2, "digest": ZERO32, "canonicalizationId": JCS_ID},
            "effectiveAt": effective_seconds,
        },
        "payload": payload,
    }


def entity(record_id: str, entity_type: str, label: str, slug: str | None, route: str | None, effective_at: str, profile: dict[str, Any], refs: list[str], evidence_refs: list[dict[str, Any]], *, media_entity_ids: list[str] | None = None, reviewed: bool = False) -> tuple[str, dict[str, Any]]:
    page_exposure = {
        "INSTITUTION": "canonical_page",
        "COLLECTION": "canonical_page",
        "ARTIST": "canonical_page",
        "ORGANIZATION": "canonical_page",
        "WORK": "canonical_page",
        "PROJECT_OR_SERIES": "canonical_page",
        "CURATED_ACQUISITION": "canonical_page",
        "ACQUISITION_PROGRAM": "canonical_page",
        "RESEARCH_PUBLICATION": "canonical_page",
        "EXHIBITION": "reserved_no_instance",
    }.get(entity_type, "relational_only")
    if page_exposure != "canonical_page":
        slug = None
        route = None
    payload = common("PUBLIC_ENTITY", record_id, effective_at, refs, evidence_refs)
    payload.update({
        "entity_id": record_id,
        "entity_type": entity_type,
        "preferred_label": label,
        "public_slug": slug,
        "canonical_route": route,
        "page_exposure": page_exposure,
        "entity_status": "published" if reviewed else "review_pending",
        "status_observation": {"status_label": "published" if reviewed else "review_pending", "observed_at": effective_at, "evidence_refs": evidence_refs},
        "source_record_ids": sorted(set(refs)),
        "profile": profile,
    })
    if media_entity_ids is not None:
        payload["media_entity_ids"] = list(dict.fromkeys(media_entity_ids))
    return f"records/entities/{record_id}.json", payload


def relation(record_id: str, relation_type: str, source: str, target: str, qualifier: dict[str, Any], effective_at: str, refs: list[str], evidence_refs: list[dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    payload = common("PUBLIC_RELATION", record_id, effective_at, [source, target, *refs], evidence_refs)
    payload.update({
        "relation_id": record_id,
        "source_entity_id": source,
        "target_entity_id": target,
        "relation_type": relation_type,
        "assertion_status": "asserted",
        "qualifier": qualifier,
        "source_record_ids": sorted(set(refs)),
        "evidence_refs": evidence_refs,
    })
    return f"records/relations/{record_id}.json", payload


def media_profile(role: str, locator_uri: str | None, repository_path: str | None, media_type: str, visual: bool, width: int | None, height: int | None, accessibility_text: str | None, accessibility_status: str, subject: str, credit: str, rights_status: str, source_status: str, source_refs: list[str], observed_at: str, fixity: dict[str, Any], affordances: list[str], *, source_byte_size: int | None = None, publication_part_number: int | None = None, derived_from: str | None = None, transform: str | None = None, wave_proposal_context: dict[str, Any] | None = None, accessibility_subject_policy: str = "not_applicable", identity_inference_prohibition: dict[str, Any] | None = None, publication_context_entity_ids: list[str] | None = None, token_source_locator: dict[str, Any] | None = None, token_source_fixity: dict[str, Any] | None = None, active_display_source_amendment: dict[str, Any] | None = None, rights_label: str | None = None, rights_evidence_refs: list[dict[str, Any]] | None = None, source_observation_evidence_refs: list[dict[str, Any]] | None = None, accessibility_evidence_refs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    publication_boundary = {
        "museum_retained_preservation_object": "preservation_record",
        "museum_generated_public_derivative": "public_derivative",
        "museum_authored_public_graphic": "public_graphic",
        "token_linked_source_media": "token_source",
        "historical_wave_proposal_presentation": "historical_wave_proposal_context",
    }[role]
    rights_evidence: list[dict[str, Any]] = list(rights_evidence_refs or [])
    source_evidence_refs: list[dict[str, Any]] = list(source_observation_evidence_refs or [])
    accessibility_evidence: list[dict[str, Any]] = list(accessibility_evidence_refs or [])
    if rights_evidence_refs is None or source_observation_evidence_refs is None:
        seen_evidence: set[str] = set()
        for ref in source_refs:
            key = source_repository_path(ref)
            if key in seen_evidence:
                continue
            seen_evidence.add(key)
            if rights_evidence_refs is None:
                rights_evidence.append(evidence("Rights boundary", ref, observed_at, "B"))
            if source_observation_evidence_refs is None:
                source_evidence_refs.append(evidence("Source observation", ref, observed_at, "C"))
    if accessibility_evidence_refs is None:
        accessibility_evidence = [source_evidence("Accessibility source", ref, observed_at) for ref in source_refs]
    profile = {
        "profile_type": "MEDIA_REFERENCE",
        "media": {
            "media_role": role,
            "publication_boundary": publication_boundary,
            "source_locator": {"uri": locator_uri, "repository_path": repository_path},
            "media_type": media_type,
            "visual": visual,
            "width": width,
            "height": height,
            "source_byte_size": source_byte_size,
            "publication_part_number": publication_part_number,
            "accessibility_text": accessibility_text,
            "accessibility_status": accessibility_status,
            "accessibility_subject_policy": accessibility_subject_policy,
            "accessibility_publication_entity_id": None,
            "identity_inference_prohibition": identity_inference_prohibition,
            "subject_entity_id": subject,
            "credit": credit,
            "rights": {"status": rights_status, "statement_entity_id": None, "observed_at": observed_at, "evidence_refs": rights_evidence, "notes": (f"Source rights label: {rights_label}. " if rights_label else "") + "Rights state is projected from the cited source and is not inferred from media availability."},
            "source_observation": {"status": source_status, "observed_at": observed_at, "evidence_refs": source_evidence_refs, "notes": "Source observation and mutable-host boundary remain separate from preservation status."},
            "accessibility_evidence_refs": accessibility_evidence,
            "fixity": fixity,
            "token_source_locator": token_source_locator,
            "token_source_fixity": token_source_fixity,
            "source_record_ids": sorted(set(source_refs)),
            "derived_from_media_entity_id": derived_from,
            "transform_profile": transform,
            "wave_proposal_context": wave_proposal_context,
            "publication_context_entity_ids": sorted(set(publication_context_entity_ids or [])),
            "allowed_ui_affordances": affordances,
        },
    }
    if active_display_source_amendment is not None:
        profile["media"]["active_display_source_amendment"] = active_display_source_amendment
    return profile


# Separately reviewed projection scopes, applied in this order. Each module
# appends its own records through ``add_records`` and names its constructor in
# ``ACTOR``. Its review state is replayed separately, so an added scope never
# changes an earlier review binding. A new scope adds one import and one entry.
# The Assembly modules among them run in ASSEMBLY_MODULES order;
# art_blocks_project_facts amends Works and series that earlier steps build and
# extend, and acquisition_titles_and_entry_dates, which runs last, amends every
# Curated Acquisition, including the Salgado and Assembly ones.
SCOPED_EXTENSIONS = (assembly_artists_b01, assembly_artists_b07, assembly_artists_b09, assembly_objects_o1_entities, assembly_objects_o2_public_entities, art_blocks_project_facts, acquisition_titles_and_entry_dates)


def scoped_extension_modules() -> list[Any]:
    return list(SCOPED_EXTENSIONS)


# Every Assembly Collection module, in build order: artist authorities, then
# Works, then display media, then the curatorial module, which joins the Works
# to series, platforms and the Curated Acquisition. ``assembly_artists`` is the
# package of batch data (B04, B06, B08) that build_records turns into records.
# The modules were written in parallel and keep their own calling conventions;
# build_records calls each one in this order (add_assembly_module).
ASSEMBLY_MODULES = (
    assembly_artists_b01,
    assembly_artists_b02,
    assembly_artists_b03,
    assembly_artists,
    assembly_artists_b05,
    assembly_artists_b07,
    assembly_artists_b09,
    assembly_artists_b10,
    assembly_objects_o1_entities,
    assembly_objects_o2_public_entities,
    assembly_objects_o3_public_entities,
    assembly_objects_o4,
    assembly_media_public_entities,
    assembly_curatorial_007,
)


# The object batches each extend two shared records: the lot's accession entity
# and the permanent Collection. Once every object module has run, those records
# take one shared Assembly constructor and stay review pending, so no earlier
# review covers the Works they now list.
ASSEMBLY_SHARED_CONSTRUCTOR_ID = "claude-task:assembly-collection-007-2026-11-29"
ASSEMBLY_SHARED_RECORD_IDS = ("6529NM-ACC-ENT-0006", "6529NM-C-0001")


def assembly_constructor_ids() -> frozenset[str]:
    """Return the constructor IDs of every Assembly module.

    Every record an Assembly module creates or amends carries one of these IDs.
    This is the one list that the review-state replay and the tests set aside
    from the earlier graph.
    """

    constructors: set[str] = {ASSEMBLY_SHARED_CONSTRUCTOR_ID}
    for module in ASSEMBLY_MODULES:
        if module is assembly_artists:
            constructors.update(batch["constructor_id"] for batch in load_assembly_artist_batches())
        else:
            constructors.add(getattr(module, "ACTOR", None) or module.CONSTRUCTOR_ID)
    return frozenset(constructors)


def is_authority_file(ref: dict[str, Any]) -> bool:
    uri = str(ref.get("uri", "")).lower()
    return "vocab.getty.edu" in uri or "/ulan" in uri or "wikidata.org" in uri


def apply_assembly_authority_rule(records: dict[str, dict[str, Any]]) -> list[str]:
    """One authority-status rule for every Assembly artist.

    An artist is ``established`` only when an agency or artist source names
    them and a Getty ULAN or Wikidata entry matches on a second fact; otherwise
    ``provisional``. The batches applied this differently, so an Assembly
    ARTIST (and its AGENT) marked established without a ULAN or Wikidata
    authority among its evidence becomes provisional. Other statuses stay.
    Returns the ARTIST IDs that changed.
    """

    changed: list[str] = []
    for relative in sorted(records):
        payload = records[relative]["payload"]
        if payload.get("entity_type") != "ARTIST" or not is_assembly_record(payload):
            continue
        authority = payload["profile"]["authority"]
        agents = [f"records/entities/{agent_id}.json" for agent_id in authority.get("authority_record_ids", []) if f"records/entities/{agent_id}.json" in records]
        refs = list(authority.get("evidence_refs", []))
        for agent in agents:
            refs.extend(records[agent]["payload"]["profile"]["authority"].get("evidence_refs", []))
        files = [ref for ref in refs if is_authority_file(ref)]
        others = [ref for ref in refs if not is_authority_file(ref)]
        if authority.get("authority_status") != "established" or (files and others):
            continue
        for target in [relative, *agents]:
            updated = json.loads(json.dumps(records[target]["payload"]))
            if updated["profile"]["authority"].get("authority_status") != "established":
                continue
            updated["profile"]["authority"]["authority_status"] = "provisional"
            reviewer = updated.get("reviewer") if updated.get("record_status") == "reviewed" else None
            if reviewer:
                records[target] = finalize(
                    updated, target, True, reviewer["id"],
                    reviewed_at=reviewer["reviewed_at"],
                    reviewed_commit=reviewer["reviewed_commit"],
                    reviewed_manifest_sha256=reviewer["reviewed_manifest_sha256"],
                    reviewed_manifest_keccak=reviewer["reviewed_manifest_keccak"],
                )
            else:
                records[target] = finalize(updated, target, False, None)
        changed.append(payload["entity_id"])
    return changed


def is_assembly_record(payload: dict[str, Any]) -> bool:
    """Return whether an Assembly module constructed (or last amended) this record."""

    constructor = payload.get("constructor") if isinstance(payload.get("constructor"), dict) else {}
    return constructor.get("id") in assembly_constructor_ids()


def verify_evidence_paths(records: dict[str, dict[str, Any]]) -> None:
    missing: set[str] = set()

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            uri = value.get("uri")
            if isinstance(uri, str) and uri.startswith(GITHUB):
                relative = uri[len(GITHUB):]
                if not (ROOT / relative).is_file() and relative not in records:
                    missing.add(relative)
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for record in records.values():
        visit(record.get("payload", {}))
    if missing:
        raise ValueError("public migration contains nonexistent evidence paths: " + ", ".join(sorted(missing)))


def assembly_evidence(spec: dict[str, str]) -> dict[str, Any]:
    item = evidence(spec["label"], spec["uri"], spec["observed_at"], spec["class"])
    # A public-collection holding carries its note, as in artist_public_collections.
    if spec.get("notes"):
        item["notes"] = spec["notes"]
    return item


def assembly_study_label(path: str, constructed_at: str) -> str:
    """Cite an Assembly artist study by its own title, as its suggested citation does."""
    first_line = (ROOT / path).read_text(encoding="utf-8").splitlines()[0]
    if not first_line.startswith("# "):
        raise ValueError(f"assembly artist study has no title line: {path}")
    return f"6529 Network Museum, “{first_line[2:].strip()},” {constructed_at[:4]}"


# Batches whose study citation is the study's title alone, without the year.
ASSEMBLY_TITLE_ONLY_STUDY_CITATIONS = frozenset({"B08"})


def assembly_study_evidence_label(spec: dict[str, Any], constructed_at: str, batch: str = "") -> str:
    """Cite an Assembly artist study the way its batch does.

    B04 names the study title in its data. B08 cites the study's title line
    alone; the other batches cite the title line and the year.
    """
    if "study_title" in spec:
        return f"{spec['study_title']}, 6529 Network Museum, 2026"
    if batch in ASSEMBLY_TITLE_ONLY_STUDY_CITATIONS:
        lines = (ROOT / spec["study"]).read_text(encoding="utf-8").splitlines()
        if not lines or not lines[0].startswith("# "):
            raise ValueError(f"assembly study {spec['study']} has no title line")
        return f"6529 Network Museum, “{lines[0][2:].strip()}”"
    return assembly_study_label(spec["study"], constructed_at)


def unique_evidence(*groups: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for group in groups:
        for item in group:
            key = json.dumps(item, sort_keys=True, ensure_ascii=False)
            if key not in seen:
                seen.add(key)
                result.append(item)
    return result


def assembly_name_variants(variants: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "value": variant["value"],
            "variant_role": variant["variant_role"],
            "source_kind": variant["source_kind"],
            "evidence_refs": unique_evidence([assembly_evidence(item) for item in variant["sources"]]),
        }
        for variant in variants
    ]


def build_records(
    reviewed: bool = False,
    reviewer_id: str | None = None,
    *,
    reviewed_at: str | None = None,
    reviewed_commit: str | None = None,
    reviewed_manifest_sha256: str | None = None,
    reviewed_manifest_keccak: str | None = None,
    reviewed_additions: frozenset[str] | set[str] = frozenset(),
    review_salgado: bool = False,
    public_collections_review_arguments: dict[str, Any] | None = None,
    scoped_review_arguments: dict[str, dict[str, Any]] | None = None,
    review_assembly_b05: bool = False,
    assembly_b02_review_arguments: dict[str, Any] | None = None,
    assembly_review_arguments: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    vocab = load_json(VOCAB_PATH)
    identity_inventory = load_json(IDENTITY_INVENTORY_PATH)
    identity_indexes = identity_binding_indexes(identity_inventory)
    relation_identity_inventory = load_json(RELATION_IDENTITY_INVENTORY_PATH)
    relation_indexes = relation_binding_indexes(relation_identity_inventory)
    used_relation_keys: set[str] = set()
    slug_inventory = {
        row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])
    }
    records: dict[str, dict[str, Any]] = {}
    def finish(payload: dict[str, Any], relative: str) -> dict[str, Any]:
        return finalize(
            payload,
            relative,
            reviewed,
            reviewer_id,
            reviewed_at=reviewed_at,
            reviewed_commit=reviewed_commit,
            reviewed_manifest_sha256=reviewed_manifest_sha256,
            reviewed_manifest_keccak=reviewed_manifest_keccak,
        )

    def add_entity(*args: Any, **kwargs: Any) -> str:
        relative, payload = entity(*args, reviewed=reviewed, **kwargs)
        if relative in records:
            raise ValueError(f"duplicate generated entity record {relative}")
        records[relative] = finish(payload, relative)
        return payload["entity_id"]
    def add_relation(_legacy_record_id: str, relation_type: str, source: str, target: str, qualifier: dict[str, Any], effective_at: str, refs: list[str], evidence_refs: list[dict[str, Any]]) -> str:
        relation_key = semantic_relation_key(relation_type, source, target, qualifier)
        record_id = relation_indexes.get(relation_key)
        if record_id is None:
            raise ValueError(f"missing governed relation identity binding for {relation_key!r}")
        if relation_key in used_relation_keys:
            raise ValueError(f"duplicate generated semantic relation {relation_key!r}")
        used_relation_keys.add(relation_key)
        relative, payload = relation(record_id, relation_type, source, target, qualifier, effective_at, refs, evidence_refs)
        if relative in records:
            raise ValueError(f"duplicate generated relation record {relative}")
        records[relative] = finish(payload, relative)
        return payload["relation_id"]

    winner_payload = common("WAVE_STATUS_OBSERVATION", WINNER_OBSERVATION_ID, WINNER_AT, ["6529NM-PG-2026-001"], [
        source_evidence("Original PARTICIPATORY proposal observation", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT),
        source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_URL, WINNER_AT),
    ])
    winner_payload.update({
        "observation_id": WINNER_OBSERVATION_ID,
        "proposal_id": "6529NM-PG-2026-001",
        "wave_id": "5f207393-5418-4a75-8738-e40edb44a94d",
        "drop_id": "002bfa4f-8416-48bf-b35e-38f354e9a9f0",
        "serial_no": 1276093,
        "signed": True,
        "drop_type": "WINNER",
        "source_status": "WINNER",
        "rating": 121603214,
        "realtime_rating": 121603214,
        "rater_count": 29,
        "source_url": WINNER_SOURCE_URL,
        "observation_method": "signed_drop_api_readback",
        "selection_effect": "selected_by_museum_wave_acquisition_review_in_progress",
        "non_effects": ["acceptance_not_established", "transfer_not_established", "title_not_established", "custody_not_established", "rights_not_established", "technical_not_established", "preservation_not_established", "accession_not_established", "collection_membership_not_established"],
        "prior_observation": {
            "source_status": "PARTICIPATORY",
            "observed_at": PROPOSAL_AT,
            "source_record_id": "6529NM-PG-2026-001",
            "source_record_path": None,
            "source_repository_visibility": "complete_manifest_only",
            "source_url": "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=002bfa4f-8416-48bf-b35e-38f354e9a9f0",
        },
        "source_record_ids": ["6529NM-PG-2026-001"],
    })
    records[WINNER_SOURCE_PATH] = finish(winner_payload, WINNER_SOURCE_PATH)

    def fixed_id(entity_type: str, source_key: str) -> str:
        try:
            return identity_indexes[entity_type][source_key]
        except KeyError as exc:
            raise ValueError(f"missing {entity_type} identity binding for {source_key!r}") from exc

    def fixed_observation_id(work_id: str, phase: str) -> str:
        return fixed_id("WORK_LIFECYCLE_OBSERVATION", f"{work_id}:{phase}")

    institution = fixed_id("INSTITUTION", "6529-network-museum")
    collection = fixed_id("COLLECTION", "permanent-collection")
    casey_agent = fixed_id("AGENT", "casey-reas")
    casey_artist = fixed_id("ARTIST", "casey-reas")
    art_blocks = fixed_id("ORGANIZATION", "art-blocks")
    magnum_org = fixed_id("ORGANIZATION", "magnum-photos")
    magnum_project = fixed_id("PROJECT_OR_SERIES", "magnum-photos-75")
    gift_program = fixed_id("ACQUISITION_PROGRAM", "gift-acquisitions")
    keys_program = fixed_id("ACQUISITION_PROGRAM", "keys-and-gates")
    project_names = ["CENTURY", "Pre-Process", "Phototaxis", "923 EMPTY ROOMS", "Ex Nihilo (Cosmos)"]
    projects = {name: fixed_id("PROJECT_OR_SERIES", f"casey-project:{name}") for name in project_names}
    accession = fixed_id("ACCESSION", "6529NM.2026.001")
    magnum_accession = fixed_id("ACCESSION", MAGNUM_ACCESSION_LOT)
    publication = fixed_id("RESEARCH_PUBLICATION", "the-system-in-seven-states")
    keys_publication = fixed_id("RESEARCH_PUBLICATION", "access-control-and-exit")
    magnum_publication = fixed_id("RESEARCH_PUBLICATION", "conflict-at-its-edges")
    media_retained = fixed_id("MEDIA_REFERENCE", "casey:retained-manifest")
    media_token = fixed_id("MEDIA_REFERENCE", "casey:token-metadata")
    media_derivative = fixed_id("MEDIA_REFERENCE", "museum:conflict-at-its-edges:cover")
    vera_artist = fixed_id("ARTIST", "6529NM-PG-2026-002.OBJ-001.Vera-Molnár")
    martin_grasser_artist = fixed_id("ARTIST", "6529NM-PG-2026-002.OBJ-001.Martin-Grasser")
    vera_work = fixed_id("WORK", VERA_PROPOSAL_ID + ".OBJ-001")
    vera_project = fixed_id("PROJECT_OR_SERIES", "vera-molnar:themes-and-variations")
    vera_acquisition = fixed_id("CURATED_ACQUISITION", "a-gift-of-themes-and-variations-210")
    vera_accession = fixed_id("ACCESSION", VERA_ACCESSION_LOT)
    vera_still_media = fixed_id("MEDIA_REFERENCE", "vera-molnar:6529NM.2026.003.01:official-preview")
    vera_live_media = fixed_id("MEDIA_REFERENCE", "vera-molnar:6529NM.2026.003.01:live-generator")
    max_pain_artist = fixed_id("ARTIST", "xcopy")
    max_pain_work = fixed_id("WORK", MAX_PAIN_OBJECT_ID)
    max_pain_project = fixed_id("PROJECT_OR_SERIES", "xcopy:max-pain-and-frens")
    max_pain_acquisition = fixed_id("CURATED_ACQUISITION", "a-community-funded-acquisition-of-max-pain-4188")
    max_pain_accession = fixed_id("ACCESSION", MAX_PAIN_ACCESSION_LOT)
    max_pain_animation_media = fixed_id("MEDIA_REFERENCE", "xcopy:6529NM.2026.004.01:token-image-gif")
    max_pain_poster_media = fixed_id("MEDIA_REFERENCE", "xcopy:6529NM.2026.004.01:first-frame-poster")
    squiggle_artist = fixed_id("ARTIST", "snowfro")
    squiggle_work = fixed_id("WORK", SQUIGGLE_OBJECT_ID)
    squiggle_project = fixed_id("PROJECT_OR_SERIES", "snowfro:chromie-squiggle")
    squiggle_acquisition = fixed_id("CURATED_ACQUISITION", "the-purchase-of-chromie-squiggle-6529")
    squiggle_accession = fixed_id("ACCESSION", SQUIGGLE_ACCESSION_LOT)
    squiggle_still_media = fixed_id("MEDIA_REFERENCE", "snowfro:6529NM.2026.006.01:official-still")
    squiggle_live_media = fixed_id("MEDIA_REFERENCE", "snowfro:6529NM.2026.006.01:live-generator")

    object_paths = sorted((ROOT / "records/accessions/6529NM.2026.001/objects").glob("*.json"))
    casey_objects = [load_json(path)["payload"] for path in object_paths]
    casey_objects_by_id = {obj["record_id"]: obj for obj in casey_objects}
    casey_object_ids = [obj["record_id"] for obj in casey_objects]
    casey_work_ids_by_object = {
        object_id: fixed_id("WORK", object_id)
        for object_id in casey_object_ids
    }
    casey_work_ids = [casey_work_ids_by_object[object_id] for object_id in casey_object_ids]
    casey_media_ids_by_object = {
        obj["record_id"]: fixed_id("MEDIA_REFERENCE", f"casey-live:{obj['record_id']}")
        for obj in casey_objects
    }
    casey_media_ids = [casey_media_ids_by_object[obj["record_id"]] for obj in casey_objects]
    casey_still_media_ids_by_object = {
        obj["record_id"]: fixed_id("MEDIA_REFERENCE", f"casey-still:{obj['record_id']}")
        for obj in casey_objects
    }
    casey_still_media_ids = [casey_still_media_ids_by_object[obj["record_id"]] for obj in casey_objects]
    accession_refs = [
        "6529NM.2026.001",
        "6529NM-ACC-2026-001",
        MAGNUM_ACCESSION_LOT,
        MAGNUM_ACCESSION_CERTIFICATE_ID,
    ]
    institution_refs = ["6529NM-GOV-1052156", "6529NM-GOV-1052812"]
    add_entity(institution, "INSTITUTION", "6529 Network Museum", None, "/museum/network", CASEY_AT, {
        "profile_type": "INSTITUTION", "institution_kind": "network_museum", "mission": "A public, evidence-led museum for network-native art and its long-term care.",
        "authority": {"authority_status": "established", "authority_record_ids": institution_refs, "evidence_refs": [source_evidence("Adopted Museum policy", "6529NM-GOV-1052156", CASEY_AT)]},
        "name_variants": names("6529 Network Museum", "museum_record", institution_refs), "collection_entity_id": collection,
    }, institution_refs, [source_evidence("Museum governance source", "6529NM-GOV-1052156", CASEY_AT)])
    add_entity(collection, "COLLECTION", "6529 Network Museum permanent Collection", None, "/museum/network/collection", CASEY_AT, {
        "profile_type": "COLLECTION", "collection_kind": "permanent_collection", "institution_entity_id": institution, "membership_rule": "accession_only", "admitted_work_entity_ids": [*casey_work_ids, "6529NM-W-0024", "6529NM-W-0025", "6529NM-W-0026", "6529NM-W-0027", "6529NM-W-0028", vera_work, max_pain_work, squiggle_work],
        "evidence_refs": [source_evidence("Casey accession register", "6529NM.2026.001", CASEY_AT), source_evidence("Magnum accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)],
    }, [institution, *accession_refs], [source_evidence("Accession-only membership rule", "6529NM.2026.001", CASEY_AT), source_evidence("Magnum accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)])
    add_entity(casey_agent, "AGENT", "Casey REAS", "casey-reas-agent", "/museum/network/agents/casey-reas-agent", CASEY_AT, {
        "profile_type": "AGENT", "agent_kind": "PERSON", "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": [source_evidence("Casey object records", object_paths[0].relative_to(ROOT).as_posix(), CASEY_AT)]},
        "name_variants": names("Casey REAS", "artist_statement", ["6529NM.2026.001.01"]), "role_contexts": ["artist", "creator", "donated-work subject"],
    }, ["6529NM.2026.001.01", "6529NM.2026.001.07"], [source_evidence("Casey artist practice record", "records/accessions/6529NM.2026.001/public/casey-reas-artist-practice.md", CASEY_AT)])
    add_entity(casey_artist, "ARTIST", "Casey Reas", "casey-reas", "/museum/network/artists/casey-reas", CASEY_AT, {
        "profile_type": "ARTIST", "authority": {"authority_status": "established", "authority_record_ids": [casey_agent], "evidence_refs": [source_evidence("Casey artist practice record", "records/accessions/6529NM.2026.001/public/casey-reas-artist-practice.md", CASEY_AT)]},
        "practice": {"summary": "A practice spanning software, generative systems, image, publication, and the cultural conditions of computation.", "areas": ["generative software", "digital image", "systems research"], "evidence_refs": [source_evidence("Casey artist practice record", "records/accessions/6529NM.2026.001/public/casey-reas-artist-practice.md", CASEY_AT)]},
        "name_variants": names("Casey Reas", "artist_statement", ["6529NM.2026.001.01"]),
    }, [casey_agent, "6529NM.2026.001.01", "6529NM.2026.001.07"], [source_evidence("Casey artist practice record", "records/accessions/6529NM.2026.001/public/casey-reas-artist-practice.md", CASEY_AT)])
    add_entity(art_blocks, "ORGANIZATION", "Art Blocks", "art-blocks", "/museum/network/organizations/art-blocks", CASEY_AT, {
        "profile_type": "ORGANIZATION", "organization_kind": "platform", "history_summary": "Art Blocks is the publishing platform identified by the Casey object records for the relevant generative projects.", "roles": ["publishing platform", "project context"],
        "authority": {"authority_status": "provisional", "authority_record_ids": [], "evidence_refs": [source_evidence("Casey object record", "6529NM.2026.001.01", CASEY_AT)]}, "name_variants": names("Art Blocks", "published_source", ["6529NM.2026.001.01"]),
    }, ["6529NM.2026.001.01"], [source_evidence("Casey object record", "6529NM.2026.001.01", CASEY_AT)])
    magnum_org_profile_path = "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/entities/magnum-photos.md"
    magnum_org_original_evidence = source_evidence("Original Museum Wave publication context", WINNER_SOURCE_URL, PROPOSAL_AT)
    magnum_org_proposal_evidence = source_evidence("Original proposed-gift context", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)
    magnum_org_research_evidence = source_evidence("Magnum Photos research profile", magnum_org_profile_path, MAGNUM_PUBLICATION_AT)
    add_entity(magnum_org, "ORGANIZATION", "Magnum Photos", slug_inventory[magnum_org]["public_slug"], slug_inventory[magnum_org]["canonical_route"], MAGNUM_PUBLICATION_AT, {
        "profile_type": "ORGANIZATION", "organization_kind": "collective", "history_summary": "Founded in 1947 as a photographer-owned cooperative, Magnum Photos joined individual authorship to a shared editorial, archival, and distribution structure. This profile follows that institutional history into Magnum Photos 75, the 2022 anniversary project from which the five Works under review were selected.", "roles": ["photographic cooperative", "archive and publisher", "Magnum Photos 75 project originator/publisher"],
        "authority": {"authority_status": "provisional", "authority_record_ids": [], "evidence_refs": [magnum_org_original_evidence, magnum_org_proposal_evidence, magnum_org_research_evidence]}, "name_variants": names("Magnum Photos", "published_source", [WINNER_SOURCE_URL, "6529NM-PG-2026-001", magnum_org_profile_path], MAGNUM_PUBLICATION_AT),
    }, ["6529NM-PG-2026-001"], [magnum_org_original_evidence, magnum_org_proposal_evidence, magnum_org_research_evidence])
    add_entity(gift_program, "ACQUISITION_PROGRAM", "Gift Acquisitions", slug_inventory[gift_program]["public_slug"], slug_inventory[gift_program]["canonical_route"], CASEY_AT, {
        "profile_type": "ACQUISITION_PROGRAM", "program_kind": "donation_pathway", "program_id": gift_program, "authority_record_ids": institution_refs, "rules_summary": "A standing donation pathway governed by adopted Museum donation and collection-scope decisions; each gift retains its own review and accession gates.", "program_status": "active", "produced_acquisition_entity_ids": ["6529NM-CA-2026-001", "6529NM-CA-2026-003", vera_acquisition], "selected_outcome_record_ids": [], "evidence_refs": [source_evidence("Adopted donation decision", "6529NM-GOV-1052812", CASEY_AT)],
    }, institution_refs, [source_evidence("Adopted donation decision", "6529NM-GOV-1052812", CASEY_AT)])
    keys_program_source = "6529NM-AP-01"
    program = load_json(ROOT / "records/programs/6529NM-AP-01/program.json")
    selected_index = load_json(ROOT / "records/programs/6529NM-AP-01/selected-works.json")
    outcomes = selected_index["works"]
    outcomes_by_id = {row["record_id"]: row for row in outcomes}
    keys_media_ids_by_outcome = {
        row["record_id"]: fixed_id("MEDIA_REFERENCE", f"keys-presentation:{row['record_id']}")
        for row in outcomes
    }
    keys_media_ids = [keys_media_ids_by_outcome[row["record_id"]] for row in outcomes]
    add_entity(keys_program, "ACQUISITION_PROGRAM", "Keys and Gates", slug_inventory[keys_program]["public_slug"], slug_inventory[keys_program]["canonical_route"], KEYS_AT, {
        "profile_type": "ACQUISITION_PROGRAM", "program_kind": "themed_program", "program_id": keys_program_source, "authority_record_ids": [keys_program_source], "rules_summary": "A 60-day photography program with TDH/WAVE selection, CC0 and consent terms, a planned 0.5 ETH purchase price per acquired work, quantity determined by Meme Card mints, and rank-order fallback.", "program_status": program["status"], "produced_acquisition_entity_ids": ["6529NM-CA-2026-002"], "selected_outcome_record_ids": [row["record_id"] for row in outcomes], "evidence_refs": [source_evidence("Keys and Gates program record", "records/programs/6529NM-AP-01/program.json", KEYS_AT)],
    }, [keys_program_source, *[row["record_id"] for row in outcomes]], [source_evidence("Keys and Gates program record", "records/programs/6529NM-AP-01/program.json", KEYS_AT)])

    for index, (project_name, project_id) in enumerate(projects.items()):
        project_objects = [obj for obj in casey_objects if obj.get("project", {}).get("name") == project_name]
        project_object_ids = [obj["record_id"] for obj in project_objects]
        project_work_ids = [casey_work_ids_by_object[obj["record_id"]] for obj in project_objects]
        project_inventory = slug_inventory[project_id]
        add_entity(project_id, "PROJECT_OR_SERIES", project_name, project_inventory["public_slug"], project_inventory["canonical_route"], CASEY_AT, {
            "profile_type": "PROJECT_OR_SERIES", "project_type": "project", "project_relation_basis": "source_project_record", "scope_statement": f"The Casey object records identify {project_name} as a distinct project context; this projection does not assert ownership of all project outputs.", "agent_entity_ids": [casey_artist], "work_entity_ids": project_work_ids, "ownership_boundary": "Project context is distinct from Museum ownership; only separately accessioned Work entities enter the Collection.", "source_record_ids": project_object_ids or ["6529NM.2026.001"], "evidence_refs": [source_evidence("Casey project source records", project_object_ids[0] if project_object_ids else "6529NM.2026.001", CASEY_AT)],
        }, [casey_artist, art_blocks, *project_work_ids], [source_evidence("Casey project source record", project_object_ids[0] if project_object_ids else "6529NM.2026.001", CASEY_AT)])

    for index, obj in enumerate(casey_objects):
        object_id = obj["record_id"]
        work_id = casey_work_ids_by_object[object_id]
        project_id = projects[obj["project"]["name"]]
        rights_id = next((ref for ref in obj.get("references", []) if ".RIGHTS." in ref), "6529NM.2026.001.RIGHTS.01")
        condition_id = next((ref for ref in obj.get("references", []) if ".COND." in ref), "6529NM.2026.001.COND.01")
        add_entity(work_id, "WORK", obj["title"], work_id, f"/museum/network/works/{work_id}", CASEY_AT, {
            "profile_type": "WORK", "creator_entity_ids": [casey_artist], "title": obj["title"], "creation_date": {"display": "not established in the accession projection", "status": "not_established", "earliest": None, "latest": None, "evidence_refs": [source_evidence("Casey object record", object_id, CASEY_AT)]}, "medium": CASEY_WORK_MEDIUM, "work_lifecycle_status": "accessioned",
            "current_museum_relation": {"museum_entity_id": institution, "relation_status": "permanent_collection", "as_of": CASEY_AT, "evidence_refs": [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)]},
            "mint_fact": fact("verified", CASEY_AT, [object_id], "The existing Work Description carries the token identity; minting remains a separate fact from accession."),
            "collection_membership": {"status": "permanent_collection", "collection_entity_id": collection, "accession_entity_ids": [accession], "source_record_ids": ["6529NM.2026.001", "6529NM-ACC-2026-001"], "evidence_refs": [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)]},
            "project_or_series_entity_ids": [project_id], "acquisition_entity_ids": ["6529NM-CA-2026-001"], "program_entity_ids": [gift_program], "accession_entity_ids": [accession], "lifecycle_observations": [lifecycle_observation(fixed_observation_id(work_id, "accessioned"), "accessioned", "accessioned", CASEY_AT, ["6529NM-ACC-2026-001", object_id], "The Work is admitted through the completed Casey accession; mint, rights, custody, and preservation remain independently recorded facts.")],
            "component_references": [authoritative_typed_reference("component", object_id, "WORK_DESCRIPTION", [source_evidence("Existing WORK_DESCRIPTION", object_id, CASEY_AT)])], "manifestation_references": [authoritative_typed_reference("manifestation", "6529NM.2026.001.VO-01", "VISUAL_OBSERVATION", [source_evidence("Visual observation", "6529NM.2026.001.VO-01", CASEY_AT)])], "identity_boundary": "The public Work identity is separate from the accession lot, token, component record, manifestation, title, custody, and future acquisition relations.", "evidence_refs": [source_evidence("Existing WORK_DESCRIPTION", object_id, CASEY_AT), evidence("Chain transfer receipt", "evidence/casey-reas/raw/rpc/eth-get-transaction-receipt-0xbdde33b32d4b70335b10cbd37c0b00a027844f14c900d82aa4f75b7a7b390498.json", CASEY_AT, "A"), source_evidence("Rights statement", rights_id, CASEY_AT), source_evidence("Condition report", condition_id, CASEY_AT)],
        }, [object_id, "6529NM.2026.001", "6529NM-ACC-2026-001", rights_id, condition_id, "6529NM.2026.001.VO-01", CASEY_MEDIA_AMENDMENT_ID, project_id, accession, "6529NM-CA-2026-001", gift_program], [source_evidence("Existing WORK_DESCRIPTION", object_id, CASEY_AT), source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT)], media_entity_ids=([casey_still_media_ids_by_object[object_id], casey_media_ids_by_object[object_id], media_retained, media_token] if index == 0 else [casey_still_media_ids_by_object[object_id], casey_media_ids_by_object[object_id]]))

    add_entity(accession, "ACCESSION", "Casey Reas accession 6529NM.2026.001", None, None, CASEY_AT, {
        "profile_type": "ACCESSION", "accession_number": "6529NM.2026.001", "accession_status": "complete", "admitted_work_entity_ids": casey_work_ids, "source_accession_record_id": "6529NM-ACC-2026-001", "evidence_refs": [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)],
    }, ["6529NM.2026.001", "6529NM-ACC-2026-001", *casey_work_ids], [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)])
    add_entity(publication, "RESEARCH_PUBLICATION", "The System in Seven States", "the-system-in-seven-states", "/museum/network/research/the-system-in-seven-states", CASEY_AT, {
        "profile_type": "RESEARCH_PUBLICATION", "publication_kind": "collection_essay", "title": "The System in Seven States", "publication_date": "2026-08-02", "version": "1.5.1", "author_entity_ids": [institution], "subject_entity_ids": ["6529NM-CA-2026-001", *projects.values(), *casey_work_ids], "publication_document_uri": github_uri("records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md"), "evidence_refs": [source_evidence("Published collection essay", "records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md", CASEY_AT)],
    }, ["6529NM.2026.001", "6529NM-CA-2026-001", *projects.values(), *casey_work_ids], [source_evidence("Published collection essay", "records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md", CASEY_AT)])

    keys_agent_ids_by_outcome: dict[str, str] = {}
    keys_artist_ids_by_outcome: dict[str, str] = {}
    grouped_keys_rows: dict[str, list[dict[str, Any]]] = {}
    for row in outcomes:
        artist_key = f"keys-and-gates:artist:{row['artist']}"
        agent_id = fixed_id("AGENT", artist_key)
        artist_id = fixed_id("ARTIST", artist_key)
        keys_agent_ids_by_outcome[row["record_id"]] = agent_id
        keys_artist_ids_by_outcome[row["record_id"]] = artist_id
        grouped_keys_rows.setdefault(artist_key, []).append(row)
    for artist_key, rows in sorted(grouped_keys_rows.items()):
        ordered_rows = sorted(rows, key=lambda row: row["record_id"])
        artist_name = ordered_rows[0]["artist"]
        if any(row["artist"] != artist_name for row in ordered_rows):
            raise ValueError(f"identity binding {artist_key!r} merges distinct artist labels")
        agent_id = fixed_id("AGENT", artist_key)
        artist_id = fixed_id("ARTIST", artist_key)
        artist_outcomes = [row["record_id"] for row in ordered_rows]
        add_entity(agent_id, "AGENT", artist_name, None, None, KEYS_AT, {
            "profile_type": "AGENT", "agent_kind": "PERSON", "authority": {"authority_status": "source_label_only", "authority_record_ids": [], "evidence_refs": [source_evidence("Keys and Gates outcome", artist_outcomes[0], KEYS_AT)]}, "name_variants": names(artist_name, "wave", artist_outcomes), "role_contexts": ["submitting artist label"],
        }, [*artist_outcomes, keys_program_source], [source_evidence("Keys and Gates outcome", outcome_id, KEYS_AT) for outcome_id in artist_outcomes])
        artist_slug = slug_inventory[artist_id]["public_slug"]
        add_entity(artist_id, "ARTIST", artist_name, artist_slug, slug_inventory[artist_id]["canonical_route"], KEYS_AT, {
            "profile_type": "ARTIST", "authority": {"authority_status": "source_label_only", "authority_record_ids": [agent_id], "evidence_refs": [source_evidence("Keys and Gates artist label", artist_outcomes[0], KEYS_AT)]}, "practice": {"summary": "A limited public artist profile derived from the artist label attached to a Keys and Gates program outcome; it does not assert a complete scholarly biography.", "areas": ["photography", "program submission"], "evidence_refs": [source_evidence("Keys and Gates artist label", ref, KEYS_AT) for ref in artist_outcomes]}, "name_variants": names(artist_name, "wave", artist_outcomes, KEYS_AT),
        }, [*artist_outcomes, keys_program_source, agent_id], [source_evidence("Keys and Gates artist label", artist_outcomes[0], KEYS_AT)])
    keys_work_ids: list[str] = []
    keys_work_ids_by_outcome: dict[str, str] = {}
    for index, row in enumerate(outcomes):
        work_id = fixed_id("WORK", row["record_id"])
        keys_work_ids.append(work_id)
        outcome_id = row["record_id"]
        keys_work_ids_by_outcome[outcome_id] = work_id
        display_title = KEYS_WORK_DISPLAY_TITLES.get(outcome_id, row["title"])
        display_title_evidence = (
            [source_evidence("Keys and Gates title-display amendment", KEYS_TITLE_DISPLAY_AMENDMENT_PATH, KEYS_TITLE_DISPLAY_AMENDMENT_AT)]
            if outcome_id in KEYS_WORK_DISPLAY_TITLES
            else []
        )
        add_entity(work_id, "WORK", display_title, work_id, f"/museum/network/works/{work_id}", KEYS_AT, {
            "profile_type": "WORK", "creator_entity_ids": [keys_artist_ids_by_outcome[outcome_id]], "title": display_title, "creation_date": {"display": "not established", "status": "not_established", "earliest": None, "latest": None, "evidence_refs": [source_evidence("Keys and Gates outcome", outcome_id, KEYS_AT)]}, "medium": "photographic submission; final technical and identity state unverified", "work_lifecycle_status": "selected_through_acquisition_program", "current_museum_relation": {"museum_entity_id": institution, "relation_status": "selected_through_acquisition_program", "as_of": KEYS_AT, "evidence_refs": [source_evidence("Keys and Gates selected-works index", outcome_id, KEYS_AT)]}, "mint_fact": fact("pending", KEYS_AT, [outcome_id], "The source outcome is selected_unminted; minting is an independent pending fact and does not establish acquisition or Collection membership."), "collection_membership": {"status": "not_in_collection", "collection_entity_id": None, "accession_entity_ids": [], "source_record_ids": [outcome_id], "evidence_refs": [source_evidence("Selected outcome is not an accession", outcome_id, KEYS_AT)]}, "project_or_series_entity_ids": [], "acquisition_entity_ids": ["6529NM-CA-2026-002"], "program_entity_ids": [keys_program], "accession_entity_ids": [], "lifecycle_observations": [lifecycle_observation(fixed_observation_id(work_id, "selected_unminted"), "selected_through_acquisition_program", "selected_unminted", KEYS_AT, [outcome_id, keys_program_source], "The program selection remains a historical source outcome; minting, acquisition, accession, and Collection membership are independent facts.")], "component_references": [authoritative_typed_reference("component", outcome_id, "PROGRAM_OUTCOME", [source_evidence("Selected outcome source", outcome_id, KEYS_AT)], source_status="selected_unminted")], "manifestation_references": [], "identity_boundary": "This Work identity is independent of the acquisition, program outcome, mint, payment, title, custody, rights, technical review, preservation, display, and any later accession.", "evidence_refs": [source_evidence("Keys and Gates outcome", outcome_id, KEYS_AT), *display_title_evidence],
        }, [outcome_id, keys_program_source, keys_program, "6529NM-CA-2026-002", keys_agent_ids_by_outcome[outcome_id]], [source_evidence("Keys and Gates outcome", outcome_id, KEYS_AT), *display_title_evidence], media_entity_ids=[keys_media_ids_by_outcome[outcome_id]])

    keys_artist_ids = sorted((fixed_id("ARTIST", artist_key) for artist_key in grouped_keys_rows), key=lambda entity_id: int(entity_id.rsplit("-", 1)[-1]))
    keys_essay_path = "records/programs/6529NM-AP-01/public/curatorial-essay.md"
    add_entity(keys_publication, "RESEARCH_PUBLICATION", "Access, Control, and Exit", slug_inventory[keys_publication]["public_slug"], slug_inventory[keys_publication]["canonical_route"], KEYS_PUBLICATION_AT, {
        "profile_type": "RESEARCH_PUBLICATION", "publication_kind": "catalogue_essay", "title": "Access, Control, and Exit", "publication_date": "2026-08-08", "version": "1.2", "author_entity_ids": [institution], "subject_entity_ids": ["6529NM-CA-2026-002", *keys_work_ids, *keys_artist_ids], "publication_document_uri": github_uri(keys_essay_path), "evidence_refs": [source_evidence("Keys and Gates Research Publication", keys_essay_path, KEYS_PUBLICATION_AT)],
    }, [keys_program_source, "6529NM-CA-2026-002", *keys_work_ids, *keys_artist_ids], [source_evidence("Keys and Gates Research Publication", keys_essay_path, KEYS_PUBLICATION_AT)])

    proposal = load_json(ROOT / "records/proposed-gifts/6529NM-PG-2026-001/proposal.json")
    magnum_work_source_ids = [obj["candidate_object_id"] for obj in proposal["objects"]]
    magnum_work_ids_by_candidate = {
        candidate_id: fixed_id("WORK", candidate_id)
        for candidate_id in magnum_work_source_ids
    }
    magnum_agent_ids_by_candidate = {
        candidate_id: fixed_id("AGENT", candidate_id)
        for candidate_id in magnum_work_source_ids
    }
    magnum_artist_ids_by_candidate = {
        candidate_id: fixed_id("ARTIST", candidate_id)
        for candidate_id in magnum_work_source_ids
    }
    magnum_artist_ids = [magnum_artist_ids_by_candidate[candidate_id] for candidate_id in magnum_work_source_ids]
    magnum_works = [magnum_work_ids_by_candidate[candidate_id] for candidate_id in magnum_work_source_ids]
    magnum_media_ids_by_candidate = {
        candidate_id: fixed_id("MEDIA_REFERENCE", f"magnum:{candidate_id}")
        for candidate_id in magnum_work_source_ids
    }
    magnum_media_ids = [magnum_media_ids_by_candidate[candidate_id] for candidate_id in magnum_work_source_ids]
    first_magnum_candidate = magnum_work_source_ids[0]
    add_entity(magnum_accession, "ACCESSION", "Conflict at Its Edges accession 6529NM.2026.002", None, None, MAGNUM_CHAIN_AT, {
        "profile_type": "ACCESSION", "accession_number": MAGNUM_ACCESSION_LOT, "accession_status": "complete", "admitted_work_entity_ids": magnum_works, "source_accession_record_id": MAGNUM_ACCESSION_CERTIFICATE_ID, "evidence_refs": [evidence("Finalized Magnum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"), source_evidence("Magnum accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)],
    }, [MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_GAA_ID, *magnum_works], [evidence("Finalized Magnum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"), source_evidence("Magnum accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)])
    media_wave = magnum_media_ids_by_candidate[first_magnum_candidate]
    magnum_artist_publications = {
        "6529NM-PG-2026-001.OBJ-001": {
            "path": "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/artists/david-seymour.md",
            "summary": "David Seymour's photographs often turn from the spectacle of war to its human aftermath, particularly children, displacement, and reconstruction. The selected 1952 Negev photograph belongs to this sustained attention to lives organized by borders and political upheaval.",
            "areas": ["documentary photography", "conflict and aftermath", "children and displacement"],
        },
        "6529NM-PG-2026-001.OBJ-002": {
            "path": "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/artists/larry-towell.md",
            "summary": "Larry Towell's long-form black-and-white practice is grounded in land, family, conflict, and the pressures political systems exert on private life. The selected 1986 El Salvador photograph places armed presence beside domestic and religious space.",
            "areas": ["documentary photography", "land and family", "conflict and private life"],
        },
        "6529NM-PG-2026-001.OBJ-003": {
            "path": "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/artists/micha-bar-am.md",
            "summary": "Micha Bar-Am's photography is rooted in the contested civic and military history of Israel, combining close access with a wary attention to ambiguity. The selected 1989 Jerusalem photograph records motion, smoke, ritual space, and public confrontation without resolving them into a single account.",
            "areas": ["documentary photography", "Israel and civic history", "conflict and ambiguity"],
        },
        "6529NM-PG-2026-001.OBJ-004": {
            "path": "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/artists/moises-saman.md",
            "summary": "Moisés Saman's work follows war and political upheaval through their unstable aftermaths, often attending to the distance between official narrative and lived experience. The selected 2011 Tripoli photograph centers an apparently young person before a wall marked by dark spots whose cause the image does not establish.",
            "areas": ["documentary photography", "war and political upheaval", "aftermath and uncertainty"],
        },
        "6529NM-PG-2026-001.OBJ-005": {
            "path": "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/artists/lorenzo-meloni.md",
            "summary": "Lorenzo Meloni examines the architecture, symbols, and historical afterlives of conflict, frequently allowing built space to carry the weight of absent bodies. The selected 2016 Palmyra photograph studies destruction as both material fact and contested image.",
            "areas": ["documentary photography", "architecture and conflict", "ruins and historical memory"],
        },
    }
    for obj in proposal["objects"]:
        candidate_id = obj["candidate_object_id"]
        agent_id = magnum_agent_ids_by_candidate[candidate_id]
        work_id = magnum_work_ids_by_candidate[candidate_id]
        artist_id = magnum_artist_ids_by_candidate[candidate_id]
        artist_publication = magnum_artist_publications[candidate_id]
        proposal_artist_evidence = source_evidence("Proposed gift artist label", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)
        research_artist_evidence = source_evidence("Museum artist research profile", artist_publication["path"], MAGNUM_PUBLICATION_AT)
        add_entity(agent_id, "AGENT", obj["artist"], None, None, PROPOSAL_AT, {
            "profile_type": "AGENT", "agent_kind": "PERSON", "authority": {"authority_status": "source_label_only", "authority_record_ids": [], "evidence_refs": [source_evidence("Proposed gift object label", "6529NM-PG-2026-001", PROPOSAL_AT)]}, "name_variants": names(obj["artist"], "proposal", ["6529NM-PG-2026-001"]), "role_contexts": ["proposed work creator label"],
        }, ["6529NM-PG-2026-001"], [source_evidence("Proposed gift object label", "6529NM-PG-2026-001", PROPOSAL_AT)])
        add_entity(artist_id, "ARTIST", obj["artist"], slug_inventory[artist_id]["public_slug"], slug_inventory[artist_id]["canonical_route"], MAGNUM_PUBLICATION_AT, {
            "profile_type": "ARTIST", "authority": {"authority_status": "provisional", "authority_record_ids": [agent_id], "evidence_refs": [proposal_artist_evidence, research_artist_evidence]}, "practice": {"summary": artist_publication["summary"], "areas": artist_publication["areas"], "evidence_refs": [research_artist_evidence]}, "name_variants": names_with_source_label(obj["artist"], "proposal", ["6529NM-PG-2026-001"], PROPOSAL_AT),
        }, [agent_id, "6529NM-PG-2026-001", candidate_id], [proposal_artist_evidence, research_artist_evidence])
        add_entity(work_id, "WORK", obj["title"], work_id, f"/museum/network/works/{work_id}", WINNER_AT, {
            "profile_type": "WORK", "creator_entity_ids": [artist_id], "title": obj["title"], "creation_date": {"display": str(obj["date"]), "status": "established", "earliest": f"{obj['date']}-01-01", "latest": f"{obj['date']}-12-31", "evidence_refs": [source_evidence("Proposed gift object", "6529NM-PG-2026-001", PROPOSAL_AT)]}, "medium": magnum_work_medium(work_id), "work_lifecycle_status": "selected_by_museum_wave_acquisition_review_in_progress", "current_museum_relation": {"museum_entity_id": institution, "relation_status": "selected_by_museum_wave", "as_of": WINNER_AT, "evidence_refs": [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Museum Wave drop page readback", WINNER_SOURCE_URL, WINNER_AT)]}, "mint_fact": fact("not_started", WINNER_AT, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID], "The WINNER source status establishes Museum Wave selection and acquisition review only; it does not establish mint, payment, title, custody, rights, technical review, preservation, accession, or Collection membership."), "collection_membership": {"status": "not_in_collection", "collection_entity_id": None, "accession_entity_ids": [], "source_record_ids": ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID], "evidence_refs": [source_evidence("WINNER has no accession effect", WINNER_SOURCE_PATH, WINNER_AT)]}, "project_or_series_entity_ids": [magnum_project], "acquisition_entity_ids": ["6529NM-CA-2026-003"], "program_entity_ids": [gift_program], "accession_entity_ids": [], "lifecycle_observations": [lifecycle_observation(fixed_observation_id(work_id, "proposed_in_museum_wave"), "proposed_in_museum_wave", "PARTICIPATORY", PROPOSAL_AT, ["6529NM-PG-2026-001"], "The original published proposal observation is retained as history and is not rewritten.", [source_evidence("Original PARTICIPATORY proposal observation", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)]), lifecycle_observation(fixed_observation_id(work_id, "selected_by_museum_wave_acquisition_review_in_progress"), "selected_by_museum_wave_acquisition_review_in_progress", "WINNER", WINNER_AT, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID], "Signed-drop API WINNER status readback changes the Museum relationship to selection under acquisition review only; the five Works remain outside the permanent Collection.", [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Museum Wave drop page readback", WINNER_SOURCE_URL, WINNER_AT)])], "component_references": [], "manifestation_references": [governed_typed_reference(identity_inventory, "manifestation", f"{candidate_id}.TOKEN", candidate_id, [source_evidence("Proposed ERC-721 manifestation reference", "6529NM-PG-2026-001", PROPOSAL_AT)], source_status="proposed")], "identity_boundary": "Work identity is independent of the proposed acquisition, candidate object alias, chain identity, token manifestation, and any later accession.", "evidence_refs": [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Original proposal object", "6529NM-PG-2026-001", PROPOSAL_AT)],
        }, ["6529NM-PG-2026-001", candidate_id, "6529NM-CA-2026-003", magnum_project, agent_id], [source_evidence("Proposed gift object", "6529NM-PG-2026-001", PROPOSAL_AT)], media_entity_ids=[magnum_media_ids_by_candidate[candidate_id]])

    add_entity(magnum_project, "PROJECT_OR_SERIES", "Magnum Photos 75", slug_inventory[magnum_project]["public_slug"], slug_inventory[magnum_project]["canonical_route"], PROPOSAL_AT, {
        "profile_type": "PROJECT_OR_SERIES", "project_type": "series", "project_relation_basis": "proposal_work_set", "scope_statement": "Magnum Photos 75 was a 2022 anniversary project that brought photographs from the Magnum archive into a tokenized publication context. This record concerns the five Works selected for Museum acquisition review and preserves the distinction among the Project, each Work, its token manifestation, and the Museum's Curated Acquisition.", "agent_entity_ids": [magnum_org], "work_entity_ids": magnum_works, "ownership_boundary": "Magnum Photos 75 is a broader source project and tokenized release context, distinct from the Museum's Conflict at Its Edges Curated Acquisition and from each independent Work identity. Token manifestations and source media do not establish Museum title, custody, rights, or Collection membership.", "source_record_ids": ["6529NM-PG-2026-001", *magnum_work_source_ids], "evidence_refs": [source_evidence("Magnum Photos 75 research profile", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/entities/magnum-photos-75.md", MAGNUM_PUBLICATION_AT), source_evidence("Five-work proposal set", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)],
    }, [magnum_org, *magnum_works, "6529NM-PG-2026-001"], [source_evidence("Magnum Photos 75 research profile", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/entities/magnum-photos-75.md", MAGNUM_PUBLICATION_AT), source_evidence("Five-work proposal set", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)])

    vera_profile_paths = {
        "vera": f"{VERA_SCHOLARSHIP_ROOT}/artists/vera-molnar.md",
        "martin": f"{VERA_SCHOLARSHIP_ROOT}/artists/martin-grasser.md",
        "work": f"{VERA_SCHOLARSHIP_ROOT}/works/01-vera-molnar-210.md",
        "curatorial": f"{VERA_SCHOLARSHIP_ROOT}/dossiers/curatorial-accession-review.md",
        "technical": f"{VERA_SCHOLARSHIP_ROOT}/dossiers/technical-and-condition-review.md",
        "rights": f"{VERA_SCHOLARSHIP_ROOT}/dossiers/title-rights-and-accession-review.md",
        "preservation": f"{VERA_SCHOLARSHIP_ROOT}/dossiers/preservation-and-display.md",
        "chronology": f"{VERA_SCHOLARSHIP_ROOT}/dossiers/source-and-chronology.md",
    }

    def vera_evidence(label: str, source: str, evidence_class: str = "B") -> dict[str, Any]:
        return evidence(label, source, VERA_AT, evidence_class)

    vera_artist_evidence = [
        vera_evidence("Vera Molnár artist profile", vera_profile_paths["vera"], "E"),
        vera_evidence("Vera Molnár source and chronology", vera_profile_paths["chronology"], "E"),
    ]
    martin_artist_evidence = [
        vera_evidence("Martin Grasser artist profile", vera_profile_paths["martin"], "E"),
        vera_evidence("Themes and Variations work record", vera_profile_paths["work"], "E"),
    ]
    vera_source_records = [
        VERA_PROPOSAL_ID,
        VERA_WAVE_OBSERVATION_ID,
        VERA_ACCESSION_LOT,
        VERA_GAA_ID,
        VERA_ACCESSION_CERTIFICATE_ID,
        VERA_OBJECT_ID,
        VERA_RIGHTS_ID,
        VERA_CONDITION_ID,
    ]
    vera_work_evidence = [
        vera_evidence("Themes and Variations work study", vera_profile_paths["work"], "E"),
        vera_evidence("Accession object record", VERA_OBJECT_PATH, "B"),
        vera_evidence("Finalized custody summary", VERA_CUSTODY_EVIDENCE_PATH, "A"),
        vera_evidence("On-chain technical evidence", VERA_TECHNICAL_SUMMARY_PATH, "A"),
    ]

    add_entity(vera_artist, "ARTIST", "Vera Molnár", "vera-molnar", "/museum/network/artists/vera-molnar", VERA_AT, {
        "profile_type": "ARTIST",
        "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": vera_artist_evidence},
        "practice": {
            "summary": "Vera Molnár made geometric abstraction through drawing, plotting, and code. She used rules to set a field in motion, then allowed repetition, error, and variation to alter what the system could produce.",
            "areas": ["geometric abstraction", "computer art", "plotter drawing", "generative systems"],
            "evidence_refs": vera_artist_evidence,
        },
        "name_variants": names("Vera Molnár", "proposal", [VERA_PROPOSAL_ID], VERA_AT),
    }, [VERA_PROPOSAL_ID, VERA_OBJECT_ID], vera_artist_evidence)
    add_entity(martin_grasser_artist, "ARTIST", "Martin Grasser", "martin-grasser", "/museum/network/artists/martin-grasser", VERA_AT, {
        "profile_type": "ARTIST",
        "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": martin_artist_evidence},
        "practice": {
            "summary": "Martin Grasser works with letterforms, code, and systems that turn language into visual form. In Themes and Variations, his collaboration with Vera Molnár gives the project a rule-based structure in which letters become shapes, fields, and measured changes.",
            "areas": ["typography", "letterform abstraction", "generative systems", "creative coding"],
            "evidence_refs": martin_artist_evidence,
        },
        "name_variants": names("Martin Grasser", "proposal", [VERA_PROPOSAL_ID], VERA_AT),
    }, [VERA_PROPOSAL_ID, VERA_OBJECT_ID], martin_artist_evidence)
    add_entity(vera_project, "PROJECT_OR_SERIES", "Themes and Variations", "themes-and-variations", "/museum/network/projects/themes-and-variations", VERA_AT, {
        "profile_type": "PROJECT_OR_SERIES",
        "project_type": "project",
        "project_relation_basis": "source_project_record",
        "scope_statement": "Themes and Variations is a generative project by Vera Molnár and Martin Grasser. A fixed edition of 500 Ethereum tokens combines a letter, a grid, and a limited palette through a shared set of rules; each token records one distinct output.",
        "agent_entity_ids": [vera_artist, martin_grasser_artist],
        "work_entity_ids": [vera_work],
        "ownership_boundary": "The project is the artists' work and its publishing context. The Museum holds one tokenized output through a separate gift accession.",
        "source_record_ids": [VERA_PROPOSAL_ID, VERA_OBJECT_ID, VERA_CONDITION_ID],
        "evidence_refs": [vera_evidence("Themes and Variations project record", vera_profile_paths["work"], "E"), vera_evidence("Token metadata", "evidence/vera-molnar-210-sources/raw/token-metadata.json", "A"), vera_evidence("On-chain project evidence", VERA_TECHNICAL_SUMMARY_PATH, "A")],
    }, [vera_artist, martin_grasser_artist, vera_work, VERA_PROPOSAL_ID, VERA_OBJECT_ID, VERA_CONDITION_ID], [vera_evidence("Themes and Variations project record", vera_profile_paths["work"], "E"), vera_evidence("On-chain project evidence", VERA_TECHNICAL_SUMMARY_PATH, "A")])
    vera_acquisition_facts = {
        "mint": fact("verified", VERA_AT, [VERA_CONDITION_ID], "The token was minted before the Museum received it; minting and donation are separate facts.", evidence_refs=[vera_evidence("On-chain technical evidence", VERA_TECHNICAL_SUMMARY_PATH, "A")]),
        "payment": fact("not_applicable", VERA_AT, [VERA_GAA_ID], "The work entered the Museum as an intentional gift.", evidence_refs=[vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B")]),
        "title": fact("verified", VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID], "The accession certificate records the Museum's title to the donated token interest; copyright remains a separate matter.", evidence_refs=[vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")]),
        "custody": fact("verified", VERA_AT, [VERA_CUSTODY_EVIDENCE_PATH], "Finalized Ethereum evidence records receipt by the Museum custody address.", evidence_refs=[vera_evidence("Finalized custody summary", VERA_CUSTODY_EVIDENCE_PATH, "A")]),
        "rights": fact("verified_with_conditions", VERA_AT, [VERA_RIGHTS_ID], "The source records CC BY-NC 4.0. Museum publication and display follow that licence and its attribution and noncommercial conditions.", evidence_refs=[vera_evidence("Rights statement", VERA_RIGHTS_PATH, "B")]),
        "technical": fact("verified_with_conditions", VERA_AT, [VERA_CONDITION_ID], "The contract, token hash, project state, scripts, and runtime were recorded at the finalized block; service endpoints and browser behavior remain dated observations.", evidence_refs=[vera_evidence("Technical and condition record", VERA_TECHNICAL_PATH, "B"), vera_evidence("On-chain technical evidence", VERA_TECHNICAL_SUMMARY_PATH, "A")]),
        "preservation": fact("in_progress", VERA_AT, [VERA_OBJECT_ID, VERA_CONDITION_ID], "The Museum retains source responses and presentation derivatives; ongoing care includes repeated runtime capture and format review.", evidence_refs=[vera_evidence("Source-evidence manifest", VERA_SOURCE_MANIFEST_PATH, "A"), vera_evidence("Presentation manifest", VERA_PRESENTATION_MANIFEST_PATH, "B")]),
        "display": fact("verified_with_conditions", VERA_AT, [VERA_OBJECT_ID, VERA_RIGHTS_ID], "The Museum may show the credited work in a noncommercial institutional context under the recorded licence boundary.", evidence_refs=[vera_evidence("Web presentation authority", VERA_PRESENTATION_AUTHORITY_PATH, "B"), vera_evidence("Rights statement", VERA_RIGHTS_PATH, "B")]),
    }
    add_entity(vera_work, "WORK", "Vera Molnár and Martin Grasser, Themes and Variations #210", "6529NM-W-0029", "/museum/network/works/6529NM-W-0029", VERA_AT, {
        "profile_type": "WORK",
        "creator_entity_ids": [vera_artist, martin_grasser_artist],
        "title": "Themes and Variations #210",
        "creation_date": {"display": "2023", "status": "established", "earliest": "2023-01-01", "latest": "2023-12-31", "evidence_refs": [vera_evidence("Themes and Variations work record", vera_profile_paths["work"], "E")]},
        "medium": VERA_WORK_MEDIUM,
        "work_lifecycle_status": "accessioned",
        "current_museum_relation": {"museum_entity_id": institution, "relation_status": "permanent_collection", "as_of": VERA_AT, "evidence_refs": [vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")]},
        "mint_fact": vera_acquisition_facts["mint"],
        "collection_membership": {"status": "permanent_collection", "collection_entity_id": collection, "accession_entity_ids": [vera_accession], "source_record_ids": [VERA_ACCESSION_LOT, VERA_ACCESSION_CERTIFICATE_ID], "evidence_refs": [vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")]},
        "project_or_series_entity_ids": [vera_project],
        "acquisition_entity_ids": [vera_acquisition],
        "program_entity_ids": [gift_program],
        "accession_entity_ids": [vera_accession],
        "lifecycle_observations": [lifecycle_observation(fixed_observation_id(vera_work, "accessioned"), "accessioned_into_permanent_collection", "accessioned", VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID, VERA_OBJECT_ID], "The exact tokenized output was accepted as a gift and accessioned into the permanent Collection.", [vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")])],
        "component_references": [authoritative_typed_reference("component", VERA_OBJECT_ID, "WORK_DESCRIPTION", [vera_evidence("Accession object record", VERA_OBJECT_PATH, "B")])],
        "manifestation_references": [governed_typed_reference(identity_inventory, "manifestation", "6529NM.2026.003.01.TOKEN", "6529NM.2026.003.01", [vera_evidence("Token manifestation", VERA_OBJECT_PATH, "A")], source_status="verified")],
        "identity_boundary": "This Work is one exact output from the Themes and Variations edition. Its token, custody, title, rights, source image, live generator, and Museum accession are recorded as separate facts.",
        "evidence_refs": vera_work_evidence,
    }, vera_source_records + [vera_project, vera_acquisition, gift_program, vera_accession], vera_work_evidence, media_entity_ids=[vera_still_media, vera_live_media])
    add_entity(vera_accession, "ACCESSION", "Vera Molnár accession 6529NM.2026.003", None, None, VERA_AT, {
        "profile_type": "ACCESSION", "accession_number": VERA_ACCESSION_LOT, "accession_status": "complete", "admitted_work_entity_ids": [vera_work], "source_accession_record_id": VERA_ACCESSION_LOT, "evidence_refs": [vera_evidence("Accession statement", VERA_ACCESSION_STATEMENT_PATH, "B"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B"), vera_evidence("Finalized custody summary", VERA_CUSTODY_EVIDENCE_PATH, "A")],
    }, [VERA_ACCESSION_LOT, VERA_ACCESSION_CERTIFICATE_ID, VERA_GAA_ID, vera_work], [vera_evidence("Accession statement", VERA_ACCESSION_STATEMENT_PATH, "B"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B"), vera_evidence("Finalized custody summary", VERA_CUSTODY_EVIDENCE_PATH, "A")])
    add_entity(vera_acquisition, "CURATED_ACQUISITION", "Themes and Variations #210", "a-gift-of-themes-and-variations-210", "/museum/network/acquisitions/a-gift-of-themes-and-variations-210", VERA_AT, {
        "profile_type": "CURATED_ACQUISITION", "title": "Themes and Variations #210", "thesis": "The Museum accepted Themes and Variations #210, one unique output from the project's fixed edition of 500. The accession records the work as a visual composition and a live, browser-rendered generative program.", "acquisition_method": "donation", "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [gift_program], "source_record_ids": [VERA_GAA_ID, "6529NM-GOV-1052812"]}, "work_entity_ids": [vera_work], "source_work_record_ids": [VERA_OBJECT_ID], "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": VERA_AT, "evidence_refs": [vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B"), vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B")]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0005", "accessioned_into_permanent_collection", "accessioned", VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID, VERA_GAA_ID], "The gift was accepted, received, and accessioned into the permanent Collection.", [vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")])], "collection_effect": "permanent_collection", "independent_acquisition_facts": vera_acquisition_facts, "public_credit": "Gift of punk6529", "evidence_refs": [vera_evidence("Curatorial accession review", vera_profile_paths["curatorial"], "E"), vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")],
    }, [gift_program, vera_accession, vera_work, VERA_PROPOSAL_ID, VERA_GAA_ID, VERA_ACCESSION_CERTIFICATE_ID], [vera_evidence("Curatorial accession review", vera_profile_paths["curatorial"], "E"), vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")])

    source_manifest = load_json(ROOT / VERA_SOURCE_MANIFEST_PATH)
    official_preview = next(entry for entry in source_manifest["entries"] if entry.get("path") == "raw/official-preview.png")
    add_entity(vera_still_media, "MEDIA_REFERENCE", "Official preview: Themes and Variations #210", None, None, VERA_AT, media_profile(
        "token_linked_source_media", VERA_PREVIEW_URL, VERA_OFFICIAL_STILL_PATH, "image/png", True, 2400, 2400,
        "A square generative composition in dark cobalt blue and warm white. Large blue fields occupy the upper right and lower left. White T forms descend through the lower-left field, with a small white F at the left edge. The lower-right area combines a thin horizontal rule, vertical lines, an offset blue block, and a dense rectangular pattern.", "provided", vera_work,
        "Vera Molnár, in collaboration with Martin Grasser, Themes and Variations #210, 2023. Licensed under CC BY-NC 4.0.", "cleared_with_conditions", "retrieved", [VERA_OBJECT_ID, VERA_RIGHTS_ID], VERA_AT,
        {"status": "verified", "algorithm": "sha256", "digest": sha256_file(ROOT / VERA_OFFICIAL_STILL_PATH), "verified_at": VERA_AT, "basis": "Official Art Blocks preview retained in the Museum source-evidence package."},
        ["view", "thumbnail", "hero", "alt_text", "open_token_source", "copy_citation"], source_byte_size=official_preview["size"], rights_label="CC BY-NC 4.0", rights_evidence_refs=[vera_evidence("Rights statement", VERA_RIGHTS_PATH, "B")], source_observation_evidence_refs=[vera_evidence("Official preview fixity", VERA_OFFICIAL_STILL_PATH, "A"), vera_evidence("Source-evidence manifest", VERA_SOURCE_MANIFEST_PATH, "A")], accessibility_evidence_refs=[vera_evidence("Accession alt text", f"{VERA_ACCESSION_ROOT}/public/alt-text.md", "B")]
    ), [VERA_OBJECT_ID, VERA_RIGHTS_ID, vera_work], [vera_evidence("Official preview", VERA_OFFICIAL_STILL_PATH, "A"), vera_evidence("Source-evidence manifest", VERA_SOURCE_MANIFEST_PATH, "A")])
    add_entity(vera_live_media, "MEDIA_REFERENCE", "Live generator: Themes and Variations #210", None, None, VERA_AT, media_profile(
        "token_linked_source_media", VERA_GENERATOR_URL, None, "text/html", True, 2400, 2400,
        "Live Art Blocks generator for Themes and Variations #210. The browser-rendered work is the current display of the token; the retained PNG is the dated still used for fixed presentation.", "provided", vera_work,
        "Vera Molnár and Martin Grasser, Themes and Variations #210. Live generator source.", "cleared_with_conditions", "mutable_external", [VERA_OBJECT_ID, VERA_CONDITION_ID, VERA_RIGHTS_ID], VERA_AT,
        {"status": "unverified_not_retrieved", "algorithm": None, "digest": None, "verified_at": None, "basis": "The official Art Blocks generator is mutable external HTML. The Museum records the exact locator and technical observation but does not assert a digest for future generator responses."},
        ["interact_sandboxed", "open_token_source", "copy_citation"], token_source_locator={"uri": VERA_TOKEN_URI, "repository_path": None}, token_source_fixity={"status": "unverified_not_retrieved", "algorithm": None, "digest": None, "verified_at": None, "basis": "The live token source is mutable external HTML; no generator response bytes are retained in the public source package."}, rights_label="CC BY-NC 4.0", rights_evidence_refs=[vera_evidence("Rights statement", VERA_RIGHTS_PATH, "B")], source_observation_evidence_refs=[vera_evidence("Token metadata observation", VERA_OBJECT_PATH, "A"), vera_evidence("Technical evidence manifest", VERA_TECHNICAL_MANIFEST_PATH, "A")], accessibility_evidence_refs=[vera_evidence("Accession alt text", f"{VERA_ACCESSION_ROOT}/public/alt-text.md", "B")]
    ), [VERA_OBJECT_ID, VERA_CONDITION_ID, VERA_RIGHTS_ID, vera_work], [vera_evidence("Token metadata observation", VERA_OBJECT_PATH, "A"), vera_evidence("Technical evidence manifest", VERA_TECHNICAL_MANIFEST_PATH, "A")])

    def max_pain_evidence(label: str, source: str, evidence_class: str = "B") -> dict[str, Any]:
        return evidence(label, source, MAX_PAIN_AT, evidence_class)

    max_pain_paths = {
        "object_entry": f"{MAX_PAIN_PUBLIC_ROOT}/6529NM.2026.004.01.md",
        "artist": f"{MAX_PAIN_PUBLIC_ROOT}/xcopy-artist-practice.md",
        "project": f"{MAX_PAIN_PUBLIC_ROOT}/max-pain-and-frens-project.md",
        "acquisition": f"{MAX_PAIN_PUBLIC_ROOT}/community-funded-acquisition.md",
        "chronology": f"{MAX_PAIN_PUBLIC_ROOT}/source-and-chronology.md",
        "alt_text": f"{MAX_PAIN_PUBLIC_ROOT}/alt-text.md",
    }
    max_pain_source_manifest = load_json(ROOT / MAX_PAIN_SOURCE_MANIFEST_PATH)
    max_pain_gif_entry = next(entry for entry in max_pain_source_manifest["entries"] if entry.get("path") == "raw/token-image.gif")
    max_pain_metadata_entry = next(entry for entry in max_pain_source_manifest["entries"] if entry.get("path") == "raw/token-metadata.json")
    max_pain_poster_relative = (
        f"{MAX_PAIN_MEDIA_ROOT}/{max_pain_work}/{max_pain_gif_entry['sha256']}/{MAX_PAIN_TRANSFORM_PATH}/{MAX_PAIN_POSTER_WIDTH}.webp"
    )
    max_pain_poster_path = ROOT / max_pain_poster_relative
    max_pain_source_records = [
        MAX_PAIN_PROPOSAL_ID,
        MAX_PAIN_GOVERNANCE_ID,
        MAX_PAIN_ACCESSION_LOT,
        MAX_PAIN_AQA_ID,
        MAX_PAIN_ACCESSION_CERTIFICATE_ID,
        MAX_PAIN_OBJECT_ID,
        MAX_PAIN_RIGHTS_ID,
        MAX_PAIN_CONDITION_ID,
    ]
    max_pain_artist_evidence = [
        max_pain_evidence("XCOPY artist study", max_pain_paths["artist"], "E"),
        max_pain_evidence("Artist work page transcript", "evidence/xcopy-max-pain-4188-sources/raw/xcopy-art/xcopy-art-works-max-pain.txt", "B"),
    ]
    max_pain_project_evidence = [
        max_pain_evidence("MAX PAIN AND FRENS project study", max_pain_paths["project"], "E"),
        max_pain_evidence("Artist series page transcript", "evidence/xcopy-max-pain-4188-sources/raw/xcopy-art/xcopy-art-series-max-pain-and-frens.txt", "B"),
        max_pain_evidence("On-chain supply, burn, and provenance evidence", MAX_PAIN_TECHNICAL_SUMMARY_PATH, "A"),
    ]
    max_pain_work_evidence = [
        max_pain_evidence("MAX PAIN #4188/7394 object entry", max_pain_paths["object_entry"], "E"),
        max_pain_evidence("Accession object record", MAX_PAIN_OBJECT_PATH, "B"),
        max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A"),
        max_pain_evidence("On-chain technical evidence", MAX_PAIN_TECHNICAL_SUMMARY_PATH, "A"),
    ]
    max_pain_acquisition_evidence = [
        max_pain_evidence("Community-funded acquisition essay", max_pain_paths["acquisition"], "E"),
        max_pain_evidence("Acquisition authorization", MAX_PAIN_AQA_PATH, "B"),
        max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B"),
    ]

    add_entity(max_pain_artist, "ARTIST", "XCOPY", "xcopy", "/museum/network/artists/xcopy", MAX_PAIN_AT, {
        "profile_type": "ARTIST",
        "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": max_pain_artist_evidence},
        "practice": {
            "summary": "XCOPY makes short looping animations and releases them as tokens, chiefly on Ethereum, under a pseudonym. In MAX PAIN (2022), EXIT STRATEGY (2022) and the ten DAMAGE CONTROL works (2023–24) the work is still released as a GIF; edition size, burning and the CC0 dedication have become terms the artist works with.",
            "areas": ["looping animation", "GIF", "glitch", "tokenized editions", "CC0"],
            "evidence_refs": max_pain_artist_evidence,
        },
        "name_variants": names("XCOPY", "museum_record", [MAX_PAIN_OBJECT_ID, MAX_PAIN_PROPOSAL_ID], MAX_PAIN_AT),
    }, [MAX_PAIN_PROPOSAL_ID, MAX_PAIN_OBJECT_ID], max_pain_artist_evidence)
    add_entity(max_pain_project, "PROJECT_OR_SERIES", "MAX PAIN AND FRENS", "max-pain-and-frens", "/museum/network/projects/max-pain-and-frens", MAX_PAIN_AT, {
        "profile_type": "PROJECT_OR_SERIES",
        "project_type": "project",
        "project_relation_basis": "source_project_record",
        "scope_statement": "MAX PAIN AND FRENS is a 2022 release by XCOPY on Nifty Gateway: the open edition MAX PAIN, sold for ten minutes on 24 March 2022 and minted as 7,394 tokens, beside three variant editions of unique works. Burns for the artist's DAMAGE CONTROL redemptions and later burns by a third-party contract left 4,847 MAX PAIN tokens on 18 October 2026.",
        "agent_entity_ids": [max_pain_artist],
        "work_entity_ids": [max_pain_work],
        "ownership_boundary": "The project is the artist's release and its platform context. The Museum holds one token of the open edition through a separate purchase accession.",
        "source_record_ids": [MAX_PAIN_OBJECT_ID, MAX_PAIN_CONDITION_ID],
        "evidence_refs": max_pain_project_evidence,
    }, [max_pain_artist, max_pain_work, MAX_PAIN_OBJECT_ID, MAX_PAIN_CONDITION_ID], max_pain_project_evidence)
    max_pain_acquisition_facts = {
        "mint": fact("verified", MAX_PAIN_AT, [MAX_PAIN_CONDITION_ID], "Nifty Gateway minted the token on 24 March 2022.", evidence_refs=[max_pain_evidence("On-chain technical evidence", MAX_PAIN_TECHNICAL_SUMMARY_PATH, "A")]),
        "payment": fact("verified", MAX_PAIN_AT, [MAX_PAIN_AQA_ID], "The organizer's acquisition wallet paid 0.4589999999 ETH through Seaport 1.6 from pooled contributions; the authorization makes no valuation or tax claim.", evidence_refs=[max_pain_evidence("Acquisition authorization", MAX_PAIN_AQA_PATH, "B"), max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A")]),
        "title": fact("verified", MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID], "The accession certificate's purchase title declaration passes the executing agent's transferable token interest to the Museum; copyright is a separate matter.", evidence_refs=[max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")]),
        "custody": fact("verified", MAX_PAIN_AT, [MAX_PAIN_CUSTODY_EVIDENCE_PATH], "Finalized Ethereum evidence records the token in the Museum custody address.", evidence_refs=[max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A")]),
        "rights": fact("verified_with_conditions", MAX_PAIN_AT, [MAX_PAIN_RIGHTS_ID], "XCOPY's CC0 1.0 dedication covers the work; Museum use implies no affiliation with or endorsement by XCOPY, and the Museum asserts no copyright.", evidence_refs=[max_pain_evidence("Rights statement", MAX_PAIN_RIGHTS_PATH, "B")]),
        "technical": fact("verified_with_conditions", MAX_PAIN_AT, [MAX_PAIN_CONDITION_ID], "The token, its IPFS-bound GIF, supply, and provenance were recorded at finalized blocks; the metadata's CDN image URL is mutable and the animation flashes.", evidence_refs=[max_pain_evidence("Technical and condition record", MAX_PAIN_TECHNICAL_PATH, "B"), max_pain_evidence("On-chain technical evidence", MAX_PAIN_TECHNICAL_SUMMARY_PATH, "A")]),
        "preservation": fact("in_progress", MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID, MAX_PAIN_CONDITION_ID], "The Museum retains the GIF, its metadata, and their fixity.", evidence_refs=[max_pain_evidence("Source-evidence manifest", MAX_PAIN_SOURCE_MANIFEST_PATH, "A")]),
        "display": fact("verified_with_conditions", MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID], "The Museum shows a first-frame poster and plays the animation only on request, after a flashing warning, no larger than 512 CSS pixels and never enlarged; under reduced motion it shows only the poster.", evidence_refs=[max_pain_evidence("Web presentation authority", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B"), max_pain_evidence("Flash-analysis evidence", MAX_PAIN_DISPLAY_EVIDENCE_PATH, "C")]),
    }
    add_entity(max_pain_work, "WORK", "XCOPY, MAX PAIN #4188/7394", "6529NM-W-0036", "/museum/network/works/6529NM-W-0036", MAX_PAIN_AT, {
        "profile_type": "WORK",
        "creator_entity_ids": [max_pain_artist],
        "title": "MAX PAIN #4188/7394",
        "creation_date": {"display": "2022", "status": "established", "earliest": "2022-01-01", "latest": "2022-12-31", "evidence_refs": [max_pain_evidence("Artist work page transcript", "evidence/xcopy-max-pain-4188-sources/raw/xcopy-art/xcopy-art-works-max-pain.txt", "B")]},
        "medium": "Animated GIF, 4,000 × 4,000 px, eight frames looping without end; ERC-721 token on Ethereum",
        "work_lifecycle_status": "accessioned",
        "current_museum_relation": {"museum_entity_id": institution, "relation_status": "permanent_collection", "as_of": MAX_PAIN_AT, "evidence_refs": [max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")]},
        "mint_fact": max_pain_acquisition_facts["mint"],
        "collection_membership": {"status": "permanent_collection", "collection_entity_id": collection, "accession_entity_ids": [max_pain_accession], "source_record_ids": [MAX_PAIN_ACCESSION_LOT, MAX_PAIN_ACCESSION_CERTIFICATE_ID], "evidence_refs": [max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")]},
        "project_or_series_entity_ids": [max_pain_project],
        "acquisition_entity_ids": [max_pain_acquisition],
        "program_entity_ids": [],
        "accession_entity_ids": [max_pain_accession],
        "lifecycle_observations": [lifecycle_observation(fixed_observation_id(max_pain_work, "accessioned"), "accessioned_into_permanent_collection", "accessioned", MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_OBJECT_ID], "Bought on 2 September 2026; accessioned on 18 October 2026.", [max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")])],
        "component_references": [authoritative_typed_reference("component", MAX_PAIN_OBJECT_ID, "WORK_DESCRIPTION", [max_pain_evidence("Accession object record", MAX_PAIN_OBJECT_PATH, "B")])],
        "manifestation_references": [governed_typed_reference(identity_inventory, "manifestation", "6529NM.2026.004.01.TOKEN", MAX_PAIN_OBJECT_ID, [max_pain_evidence("Token manifestation", MAX_PAIN_OBJECT_PATH, "A")], source_status="verified")],
        "identity_boundary": "Edition 4188 of the MAX PAIN open edition of 7,394, issued by Nifty Gateway.",
        "evidence_refs": max_pain_work_evidence,
    }, max_pain_source_records + [max_pain_project, max_pain_acquisition, max_pain_accession], max_pain_work_evidence, media_entity_ids=[max_pain_poster_media, max_pain_animation_media])
    add_entity(max_pain_accession, "ACCESSION", "Accession of XCOPY, MAX PAIN #4188/7394", None, None, MAX_PAIN_AT, {
        "profile_type": "ACCESSION", "accession_number": MAX_PAIN_ACCESSION_LOT, "accession_status": "complete", "admitted_work_entity_ids": [max_pain_work], "source_accession_record_id": MAX_PAIN_ACCESSION_LOT, "evidence_refs": [max_pain_evidence("Accession statement", MAX_PAIN_ACCESSION_STATEMENT_PATH, "B"), max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B"), max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A")],
    }, [MAX_PAIN_ACCESSION_LOT, MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_AQA_ID, max_pain_work], [max_pain_evidence("Accession statement", MAX_PAIN_ACCESSION_STATEMENT_PATH, "B"), max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B"), max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A")])
    add_entity(max_pain_acquisition, "CURATED_ACQUISITION", "MAX PAIN #4188/7394", "a-community-funded-acquisition-of-max-pain-4188", "/museum/network/acquisitions/a-community-funded-acquisition-of-max-pain-4188", MAX_PAIN_AT, {
        "profile_type": "CURATED_ACQUISITION", "title": "MAX PAIN #4188/7394", "thesis": "Twenty-five members of the 6529 Network voted to buy one edition of XCOPY's MAX PAIN for the Museum, each agreeing to pay an equal share. The organizer, Shelby, bought edition 4188/7394 on 2 September 2026 and transferred it to the Museum the same day; the Museum accessioned the token on 18 October 2026 and keeps the GIF it names.", "acquisition_method": "purchase", "program_or_pathway": {"kind": "museum_wave_proposal", "entity_ids": [], "source_record_ids": [MAX_PAIN_PROPOSAL_ID, MAX_PAIN_GOVERNANCE_ID]}, "work_entity_ids": [max_pain_work], "source_work_record_ids": [MAX_PAIN_OBJECT_ID], "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": MAX_PAIN_AT, "evidence_refs": [max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B"), max_pain_evidence("Acquisition authorization", MAX_PAIN_AQA_PATH, "B")]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0007", "accessioned_into_permanent_collection", "accessioned", MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_AQA_ID], "Bought on 2 September 2026; accessioned on 18 October 2026.", [max_pain_evidence("Acquisition authorization", MAX_PAIN_AQA_PATH, "B"), max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")])], "collection_effect": "permanent_collection", "independent_acquisition_facts": max_pain_acquisition_facts, "public_credit": MAX_PAIN_PUBLIC_CREDIT, "evidence_refs": max_pain_acquisition_evidence,
    }, [max_pain_accession, max_pain_work, MAX_PAIN_PROPOSAL_ID, MAX_PAIN_GOVERNANCE_ID, MAX_PAIN_AQA_ID, MAX_PAIN_ACCESSION_CERTIFICATE_ID], max_pain_acquisition_evidence)
    add_entity(max_pain_animation_media, "MEDIA_REFERENCE", "Token image: MAX PAIN #4188/7394 animated GIF", None, None, MAX_PAIN_AT, media_profile(
        "token_linked_source_media", f"ipfs://{MAX_PAIN_IMAGE_CID}", MAX_PAIN_SOURCE_GIF_PATH, "image/gif", True, 4000, 4000,
        "Flashing animated loop of a teal head on black: its pink band flickers to magenta, mint flames boil above two black eyes, checkered streaks flash.", "provided", max_pain_work,
        MAX_PAIN_CREDIT, "cleared", "retrieved", [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID, MAX_PAIN_CONDITION_ID], MAX_PAIN_AT,
        {"status": "verified", "algorithm": "sha256", "digest": sha256_file(ROOT / MAX_PAIN_SOURCE_GIF_PATH), "verified_at": MAX_PAIN_AT, "basis": "The token's GIF, downloaded byte-identical from the Nifty Gateway CDN and an IPFS gateway, is retained in the Museum source-evidence package; the IPFS CIDv0 recomputed from these bytes equals the token's image_hash."},
        ["play", "alt_text", "open_token_source", "copy_citation"], source_byte_size=max_pain_gif_entry["size"],
        token_source_locator={"uri": MAX_PAIN_TOKEN_URI, "repository_path": MAX_PAIN_SOURCE_METADATA_PATH},
        token_source_fixity={"status": "verified", "algorithm": "sha256", "digest": "sha256:" + max_pain_metadata_entry["sha256"], "verified_at": MAX_PAIN_AT, "basis": "The token metadata at the on-chain tokenURI is retained in the Museum source-evidence package; its image_hash names this GIF."},
        rights_label="CC0 1.0", rights_evidence_refs=[max_pain_evidence("Rights statement", MAX_PAIN_RIGHTS_PATH, "B")],
        source_observation_evidence_refs=[max_pain_evidence("Retained token GIF", MAX_PAIN_SOURCE_GIF_PATH, "A"), max_pain_evidence("Source-evidence manifest", MAX_PAIN_SOURCE_MANIFEST_PATH, "A"), max_pain_evidence("Web presentation authority", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B"), max_pain_evidence("Flash-analysis evidence", MAX_PAIN_DISPLAY_EVIDENCE_PATH, "C")],
        accessibility_evidence_refs=[max_pain_evidence("Accession alt text", max_pain_paths["alt_text"], "B")],
    ), [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID, MAX_PAIN_CONDITION_ID, max_pain_work], [max_pain_evidence("Retained token GIF", MAX_PAIN_SOURCE_GIF_PATH, "A"), max_pain_evidence("Source-evidence manifest", MAX_PAIN_SOURCE_MANIFEST_PATH, "A")])
    add_entity(max_pain_poster_media, "MEDIA_REFERENCE", "First-frame poster: MAX PAIN #4188/7394", None, None, MAX_PAIN_AT, media_profile(
        "museum_generated_public_derivative", f"{MAX_PAIN_CDN_BASE}/{max_pain_work}/{max_pain_gif_entry['sha256']}/{MAX_PAIN_TRANSFORM_PATH}/{MAX_PAIN_POSTER_WIDTH}.webp", max_pain_poster_relative, "image/webp", True, MAX_PAIN_POSTER_WIDTH, MAX_PAIN_POSTER_WIDTH,
        "Still from a looping animation: a teal head on black, a hot-pink band across two black eyes under mint flames, checkered streaks falling through it.", "provided", max_pain_work,
        MAX_PAIN_CREDIT, "cleared", "retrieved", [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID], MAX_PAIN_AT,
        {"status": "verified", "algorithm": "sha256", "digest": sha256_file(max_pain_poster_path), "verified_at": MAX_PAIN_AT, "basis": "Deterministic Museum WebP poster of the first of the GIF's eight frames, retained under media/accessions and bound by the accession presentation manifest."},
        ["view", "thumbnail", "hero", "alt_text", "zoom", "fullscreen", "copy_citation"], source_byte_size=max_pain_poster_path.stat().st_size,
        derived_from=max_pain_animation_media, transform="6529NM_WEB_PRESENTATION_WEBP_V2_Q82_M6_FIXED_ICC; first displayed frame of eight; resized proportionally without crop, retouching, or watermark",
        rights_label="CC0 1.0", rights_evidence_refs=[max_pain_evidence("Rights statement", MAX_PAIN_RIGHTS_PATH, "B")],
        source_observation_evidence_refs=[max_pain_evidence("Web presentation authority", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B"), max_pain_evidence("Retained token GIF", MAX_PAIN_SOURCE_GIF_PATH, "A")],
        accessibility_evidence_refs=[max_pain_evidence("Accession alt text", max_pain_paths["alt_text"], "B")],
    ), [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID, max_pain_work], [max_pain_evidence("Poster derivative", max_pain_poster_relative, "C"), max_pain_evidence("Web presentation authority", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B")])


    def squiggle_evidence(label: str, source: str, evidence_class: str = "B") -> dict[str, Any]:
        return evidence(label, source, SQUIGGLE_AT, evidence_class)

    squiggle_paths = {
        "object_entry": f"{SQUIGGLE_PUBLIC_ROOT}/6529NM.2026.006.01.md",
        "artist": f"{SQUIGGLE_PUBLIC_ROOT}/snowfro-artist-practice.md",
        "project": f"{SQUIGGLE_PUBLIC_ROOT}/chromie-squiggle-project.md",
        "acquisition": f"{SQUIGGLE_PUBLIC_ROOT}/community-funded-acquisition.md",
        "chronology": f"{SQUIGGLE_PUBLIC_ROOT}/source-and-chronology.md",
        "alt_text": f"{SQUIGGLE_PUBLIC_ROOT}/alt-text.md",
    }
    squiggle_technical_manifest = load_json(ROOT / SQUIGGLE_TECHNICAL_MANIFEST_PATH)
    squiggle_still_entry = next(entry for entry in squiggle_technical_manifest["entries"] if entry.get("path") == "raw/http/preview.png")
    squiggle_source_records = [
        SQUIGGLE_GOVERNANCE_ID,
        SQUIGGLE_ACCESSION_LOT,
        SQUIGGLE_AQA_ID,
        SQUIGGLE_ACCESSION_CERTIFICATE_ID,
        SQUIGGLE_OBJECT_ID,
        SQUIGGLE_RIGHTS_ID,
        SQUIGGLE_CONDITION_ID,
    ]
    squiggle_artist_evidence = [
        squiggle_evidence("Snowfro artist profile", squiggle_paths["artist"], "E"),
        squiggle_evidence("On-chain project details", SQUIGGLE_TECHNICAL_SUMMARY_PATH, "A"),
    ]
    # Public collections holding Snowfro's work, read from each museum's own page, in the form of
    # artist_public_collections: class D, the label a visitor reads, the
    # holder's number and page type in a note opening "Public collection holding".
    squiggle_artist_holdings = [
        artist_public_collections.holding_evidence(item)
        for item in (
            # The museum's page answered 404 on 6 December 2026; the record is
            # read in an Internet Archive capture
            # (evidence/chromie-squiggle-series-community/summary.json).
            artist_public_collections.holding("Institute of Contemporary Art, Miami", None, "Chromie Squiggle #3650",
                                              "accessioned 2024; Internet Archive capture of 10 April 2026 of the collection object page, which answered 404 on 6 December 2026",
                                              "https://web.archive.org/web/20260410124938/https://icamiami.org/artwork/erick-calderon-snowfro-chromie-squiggle-3650/", "2026-12-06T23:01:41.843Z"),
            artist_public_collections.holding("Los Angeles County Museum of Art", None, "Chromie Squiggle 9,999", "M.2024.109",
                                              "https://collections.lacma.org/object/278760", "2026-11-29T13:55:25Z"),
            # moma.org answered 403 to the Museum's requests; MoMA's published
            # collection dataset holds the eight rows
            # (evidence/chromie-squiggle-series-sources/summary.json).
            artist_public_collections.holding("The Museum of Modern Art", "New York", "Chromie Squiggle #9681",
                                              "412–419.2025; read from MoMA's published collection data",
                                              "https://www.moma.org/collection/works/503617", "2026-12-06T23:00:31.902Z"),
            artist_public_collections.holding("Toledo Museum of Art", None, "Chromie Squiggle #1458", "2025.18; page of the exhibition Infinite Images: The Art of Algorithms",
                                              "https://infiniteimages.toledomuseum.org/?p=297", "2026-11-29T13:55:25Z"),
        )
    ]
    # The launch of Art Blocks on 27 November 2020, the pause of Chromie Squiggle's
    # public mint and the mints through the project's artist address are read from
    # Ethereum; the names and artists of projects 1 and 2 from Art Blocks' API.
    squiggle_launch_evidence = [
        evidence("Art Blocks launch, Chromie Squiggle pause and reserved mints, read from Ethereum",
                 art_blocks_project_facts.EVIDENCE_PATH, art_blocks_project_facts.AS_OF, "A"),
        evidence("Names and artists of Art Blocks projects 0, 1 and 2 from the Art Blocks GraphQL API",
                 art_blocks_project_facts.EVIDENCE_PATH, art_blocks_project_facts.ART_BLOCKS_API_AT, "B"),
    ]
    squiggle_project_evidence = [
        squiggle_evidence("Chromie Squiggle project study", squiggle_paths["project"], "E"),
        squiggle_evidence("On-chain project script", SQUIGGLE_SCRIPT_PATH, "A"),
        squiggle_evidence("On-chain project and token state", SQUIGGLE_TECHNICAL_SUMMARY_PATH, "A"),
        *squiggle_launch_evidence,
    ]
    squiggle_work_evidence = [
        squiggle_evidence("Chromie Squiggle #6529 object entry", squiggle_paths["object_entry"], "E"),
        squiggle_evidence("Accession object record", SQUIGGLE_OBJECT_PATH, "B"),
        squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A"),
        squiggle_evidence("On-chain technical evidence", SQUIGGLE_TECHNICAL_SUMMARY_PATH, "A"),
    ]
    squiggle_acquisition_evidence = [
        squiggle_evidence("Acquisition narrative", squiggle_paths["acquisition"], "E"),
        squiggle_evidence("Acquisition authorization", SQUIGGLE_AQA_PATH, "B"),
        squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B"),
    ]

    add_entity(squiggle_artist, "ARTIST", "Snowfro", "snowfro", "/museum/network/artists/snowfro", SQUIGGLE_AT, {
        "profile_type": "ARTIST",
        "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": squiggle_artist_evidence},
        "practice": {
            "summary": "Snowfro, the artist Erick Calderon, born in Mexico City in 1981 and working in Houston, wrote Chromie Squiggle, a short p5.js program that draws a coloured line from a token's hash, and built Art Blocks, the platform on which a collector's mint supplies the hash. Art Blocks opened on 27 November 2020 with three projects on its first contract: Chromie Squiggle as project 0, Genesis by DCA as project 1 and Construction Token by Jeff Davis as project 2. Squiggles are in the collections of the Los Angeles County Museum of Art, the Institute of Contemporary Art, Miami, the Toledo Museum of Art and the Museum of Modern Art.",
            "areas": ["generative art", "creative coding", "on-chain software", "platform building"],
            "evidence_refs": [*squiggle_artist_evidence, *squiggle_launch_evidence, *squiggle_artist_holdings],
        },
        "name_variants": names("Snowfro", "museum_record", [SQUIGGLE_OBJECT_ID], SQUIGGLE_AT) + names("Erick Calderon", "museum_record", [SQUIGGLE_OBJECT_ID], SQUIGGLE_AT),
    }, [SQUIGGLE_OBJECT_ID], squiggle_artist_evidence)
    add_entity(squiggle_project, "PROJECT_OR_SERIES", "Chromie Squiggle", "chromie-squiggle", "/museum/network/projects/chromie-squiggle", SQUIGGLE_AT, {
        "profile_type": "PROJECT_OR_SERIES",
        "project_type": "project",
        "project_relation_basis": "source_project_record",
        "scope_statement": "Chromie Squiggle is one p5.js script, stored and locked on the original Art Blocks contract, that draws each of its 10,000 outputs from a token hash. Art Blocks entered it as project 0 on 27 November 2020, with Genesis (project 1) and Construction Token (project 2). Public minting ran until 16 January 2021, when the project's artist address paused it with 9,037 outputs minted; the other 963 were minted through the project's artist address up to August 2024, for distribution by hand.",
        "agent_entity_ids": [squiggle_artist],
        "work_entity_ids": [squiggle_work],
        "ownership_boundary": "The project is the artist's release on the Art Blocks platform. The Museum holds one of its tokens through a separate purchase accession.",
        "source_record_ids": [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID],
        "evidence_refs": squiggle_project_evidence,
    }, [squiggle_artist, squiggle_work, SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID], squiggle_project_evidence)
    squiggle_acquisition_facts = {
        "mint": fact("verified", SQUIGGLE_AT, [SQUIGGLE_CONDITION_ID], "The token was minted on 15 January 2021 to the address that sent it to the Museum in 2026; mint and purchase are separate facts.", evidence_refs=[squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")]),
        "payment": fact("verified", SQUIGGLE_AT, [SQUIGGLE_AQA_ID], "The coordinator's purchase wallet paid the agreed 3.01 ETH to the seller's named address after the token's receipt, from the Meme Card #550 proceeds and a 0.5 ETH contribution; the authorization makes no valuation or tax claim.", evidence_refs=[squiggle_evidence("Acquisition authorization", SQUIGGLE_AQA_PATH, "B"), squiggle_evidence("Funding evidence summary", SQUIGGLE_FUNDING_EVIDENCE_PATH, "A")]),
        "title": fact("verified", SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID], "The accession certificate's purchase title declaration passes the holder's transferable token interest to the Museum; copyright is a separate matter.", evidence_refs=[squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")]),
        "custody": fact("verified", SQUIGGLE_AT, [SQUIGGLE_CUSTODY_EVIDENCE_PATH], "Finalized Ethereum evidence records the token in the Museum custody address.", evidence_refs=[squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")]),
        "rights": fact("verified_with_conditions", SQUIGGLE_AT, [SQUIGGLE_RIGHTS_ID], "The artist owns the intellectual property; the Museum holds the token owner's licence under the Chromie Squiggles NFT License and shows the work non-commercially, uncropped and unaltered.", evidence_refs=[squiggle_evidence("Rights statement", SQUIGGLE_RIGHTS_PATH, "B")]),
        "technical": fact("verified_with_conditions", SQUIGGLE_AT, [SQUIGGLE_CONDITION_ID], "The contract, token hash, locked project script and project state were recorded at the finalized block; the p5.js library, metadata and live generator are service dependencies.", evidence_refs=[squiggle_evidence("Technical and condition record", SQUIGGLE_TECHNICAL_PATH, "B"), squiggle_evidence("On-chain technical evidence", SQUIGGLE_TECHNICAL_SUMMARY_PATH, "A")]),
        "preservation": fact("in_progress", SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID], "The Museum retains the script, hash, metadata and still; a rendering from on-chain sources in a second environment remains to be recorded.", evidence_refs=[squiggle_evidence("Technical evidence manifest", SQUIGGLE_TECHNICAL_MANIFEST_PATH, "A")]),
        "display": fact("verified", SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID, SQUIGGLE_RIGHTS_ID], "The Museum shows the official still and the live generator, uncropped and unaltered, with credit.", evidence_refs=[squiggle_evidence("Display rules", SQUIGGLE_PRESENTATION_AUTHORITY_PATH, "B"), squiggle_evidence("Rights statement", SQUIGGLE_RIGHTS_PATH, "B")]),
    }
    add_entity(squiggle_work, "WORK", "Snowfro, Chromie Squiggle #6529", "6529NM-W-0060", "/museum/network/works/6529NM-W-0060", SQUIGGLE_AT, {
        "profile_type": "WORK",
        "creator_entity_ids": [squiggle_artist],
        "title": "Chromie Squiggle #6529",
        "creation_date": {"display": "2021", "status": "established", "earliest": "2021-01-15", "latest": "2021-01-15", "evidence_refs": [squiggle_evidence("Mint transaction", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")]},
        "medium": "Interactive generative script (JavaScript with p5.js 1.0.0) and token hash, stored on Ethereum and drawn live in a browser; ERC-721 token",
        "work_lifecycle_status": "accessioned",
        "current_museum_relation": {"museum_entity_id": institution, "relation_status": "permanent_collection", "as_of": SQUIGGLE_AT, "evidence_refs": [squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")]},
        "mint_fact": squiggle_acquisition_facts["mint"],
        "collection_membership": {"status": "permanent_collection", "collection_entity_id": collection, "accession_entity_ids": [squiggle_accession], "source_record_ids": [SQUIGGLE_ACCESSION_LOT, SQUIGGLE_ACCESSION_CERTIFICATE_ID], "evidence_refs": [squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")]},
        "project_or_series_entity_ids": [squiggle_project],
        "acquisition_entity_ids": [squiggle_acquisition],
        "program_entity_ids": [],
        "accession_entity_ids": [squiggle_accession],
        "lifecycle_observations": [lifecycle_observation(fixed_observation_id(squiggle_work, "accessioned"), "accessioned_into_permanent_collection", "accessioned", SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_OBJECT_ID], "The exact token was bought with the proceeds of Meme Card #550 and a contribution, sent by its holder to the Museum, formally accepted, and accessioned into the permanent Collection.", [squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")])],
        "component_references": [authoritative_typed_reference("component", SQUIGGLE_OBJECT_ID, "WORK_DESCRIPTION", [squiggle_evidence("Accession object record", SQUIGGLE_OBJECT_PATH, "B")])],
        "manifestation_references": [governed_typed_reference(identity_inventory, "manifestation", "6529NM.2026.006.01.TOKEN", SQUIGGLE_OBJECT_ID, [squiggle_evidence("Token manifestation", SQUIGGLE_OBJECT_PATH, "A")], source_status="verified")],
        "identity_boundary": "This Work is token 6529 of Art Blocks project 0. Its token, hash, custody, title, rights, retained still, live generator, and Museum accession are recorded as separate facts.",
        "evidence_refs": squiggle_work_evidence,
    }, squiggle_source_records + [squiggle_project, squiggle_acquisition, squiggle_accession], squiggle_work_evidence, media_entity_ids=[squiggle_still_media, squiggle_live_media])
    add_entity(squiggle_accession, "ACCESSION", "Accession of Snowfro, Chromie Squiggle #6529", None, None, SQUIGGLE_AT, {
        "profile_type": "ACCESSION", "accession_number": SQUIGGLE_ACCESSION_LOT, "accession_status": "complete", "admitted_work_entity_ids": [squiggle_work], "source_accession_record_id": SQUIGGLE_ACCESSION_LOT, "evidence_refs": [squiggle_evidence("Accession statement", SQUIGGLE_ACCESSION_STATEMENT_PATH, "B"), squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B"), squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")],
    }, [SQUIGGLE_ACCESSION_LOT, SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_AQA_ID, squiggle_work], [squiggle_evidence("Accession statement", SQUIGGLE_ACCESSION_STATEMENT_PATH, "B"), squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B"), squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")])
    add_entity(squiggle_acquisition, "CURATED_ACQUISITION", "Chromie Squiggle #6529", "the-purchase-of-chromie-squiggle-6529", "/museum/network/acquisitions/the-purchase-of-chromie-squiggle-6529", SQUIGGLE_AT, {
        "profile_type": "CURATED_ACQUISITION", "title": "Chromie Squiggle #6529", "thesis": "In October 2026 the Museum bought Snowfro's Chromie Squiggle #6529, a Ribbed Squiggle held by its minter since January 2021, with the proceeds of Meme Card #550, proposed for the purpose by RegularDad, and a contribution from MadaCollects. After a public search on 6529.io for a Squiggle within budget, SquiggleDAO found the holder, who sent the work straight to the Museum before payment, so its provenance has two transfers: the mint and the transfer to the Museum.", "acquisition_method": "purchase", "program_or_pathway": {"kind": "museum_wave_proposal", "entity_ids": [], "source_record_ids": [SQUIGGLE_GOVERNANCE_ID]}, "work_entity_ids": [squiggle_work], "source_work_record_ids": [SQUIGGLE_OBJECT_ID], "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": SQUIGGLE_AT, "evidence_refs": [squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B"), squiggle_evidence("Acquisition authorization", SQUIGGLE_AQA_PATH, "B")]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0008", "accessioned_into_permanent_collection", "accessioned", SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_AQA_ID], "The purchase authorized by Main Stage decision 1400081 was received, paid for, formally accepted, and accessioned into the permanent Collection.", [squiggle_evidence("Acquisition authorization", SQUIGGLE_AQA_PATH, "B"), squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")])], "collection_effect": "permanent_collection", "independent_acquisition_facts": squiggle_acquisition_facts, "public_credit": SQUIGGLE_PUBLIC_CREDIT, "evidence_refs": squiggle_acquisition_evidence,
    }, [squiggle_accession, squiggle_work, SQUIGGLE_GOVERNANCE_ID, SQUIGGLE_AQA_ID, SQUIGGLE_ACCESSION_CERTIFICATE_ID], squiggle_acquisition_evidence)
    add_entity(squiggle_still_media, "MEDIA_REFERENCE", "Official still: Chromie Squiggle #6529", None, None, SQUIGGLE_AT, media_profile(
        "token_linked_source_media", SQUIGGLE_PREVIEW_URL, SQUIGGLE_OFFICIAL_STILL_PATH, "image/png", True, 2400, 1600,
        SQUIGGLE_STILL_ALT, "provided", squiggle_work,
        SQUIGGLE_CREDIT, "cleared_with_conditions", "retrieved", [SQUIGGLE_OBJECT_ID, SQUIGGLE_RIGHTS_ID], SQUIGGLE_AT,
        {"status": "verified", "algorithm": "sha256", "digest": sha256_file(ROOT / SQUIGGLE_OFFICIAL_STILL_PATH), "verified_at": SQUIGGLE_AT, "basis": "Official Art Blocks still retained in the Museum technical evidence package."},
        ["view", "thumbnail", "hero", "alt_text", "zoom", "fullscreen", "open_token_source", "copy_citation"], source_byte_size=squiggle_still_entry["size"], rights_label=SQUIGGLE_RIGHTS_LABEL, rights_evidence_refs=[squiggle_evidence("Rights statement", SQUIGGLE_RIGHTS_PATH, "B"), squiggle_evidence("Licence transcript", SQUIGGLE_LICENCE_PATH, "B")], source_observation_evidence_refs=[squiggle_evidence("Official still fixity", SQUIGGLE_OFFICIAL_STILL_PATH, "A"), squiggle_evidence("Technical evidence manifest", SQUIGGLE_TECHNICAL_MANIFEST_PATH, "A")], accessibility_evidence_refs=[squiggle_evidence("Accession alt text", squiggle_paths["alt_text"], "B")]
    ), [SQUIGGLE_OBJECT_ID, SQUIGGLE_RIGHTS_ID, squiggle_work], [squiggle_evidence("Official still", SQUIGGLE_OFFICIAL_STILL_PATH, "A"), squiggle_evidence("Technical evidence manifest", SQUIGGLE_TECHNICAL_MANIFEST_PATH, "A")])
    add_entity(squiggle_live_media, "MEDIA_REFERENCE", "Live generator: Chromie Squiggle #6529", None, None, SQUIGGLE_AT, media_profile(
        "token_linked_source_media", SQUIGGLE_GENERATOR_URL, None, "text/html", True, 2400, 1600,
        SQUIGGLE_LIVE_ALT, "provided", squiggle_work,
        SQUIGGLE_CREDIT, "cleared_with_conditions", "mutable_external", [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID, SQUIGGLE_RIGHTS_ID], SQUIGGLE_AT,
        {"status": "unverified_not_retrieved", "algorithm": None, "digest": None, "verified_at": None, "basis": "The live generator is mutable external HTML; the Museum retains the on-chain script and token hash it renders, not the generator response."},
        ["interact_sandboxed", "fullscreen", "open_token_source", "copy_citation"], token_source_locator={"uri": SQUIGGLE_TOKEN_URI, "repository_path": SQUIGGLE_METADATA_PATH}, token_source_fixity={"status": "verified", "algorithm": "sha256", "digest": sha256_file(ROOT / SQUIGGLE_METADATA_PATH), "verified_at": SQUIGGLE_AT, "basis": "The Art Blocks token metadata is retained in the Museum technical evidence package; its token_hash equals the on-chain hash."}, rights_label=SQUIGGLE_RIGHTS_LABEL, rights_evidence_refs=[squiggle_evidence("Rights statement", SQUIGGLE_RIGHTS_PATH, "B")], source_observation_evidence_refs=[squiggle_evidence("Token metadata observation", SQUIGGLE_METADATA_PATH, "A"), squiggle_evidence("On-chain project script", SQUIGGLE_SCRIPT_PATH, "A")], accessibility_evidence_refs=[squiggle_evidence("Accession alt text", squiggle_paths["alt_text"], "B")]
    ), [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID, SQUIGGLE_RIGHTS_ID, squiggle_work], [squiggle_evidence("Token metadata observation", SQUIGGLE_METADATA_PATH, "A"), squiggle_evidence("On-chain project script", SQUIGGLE_SCRIPT_PATH, "A")])


    acquisition_facts_casey = {"mint": fact("verified", CASEY_AT, ["6529NM-ACC-2026-001"], "Existing accession records contain the token identity and receipt evidence."), "payment": fact("not_applicable", CASEY_AT, ["6529NM.2026.001"], "The completed gift is recorded as a donation."), "title": fact("verified", CASEY_AT, ["6529NM-ACC-2026-001"], "Title binding is recorded separately and is not copyright."), "custody": fact("verified", CASEY_AT, ["6529NM-ACC-2026-001"], "Custody receipt is recorded separately."), "rights": fact("verified_with_conditions", CASEY_AT, ["6529NM.2026.001.RIGHTS.01"], "Rights are recorded per object with attribution and noncommercial conditions."), "technical": fact("verified_with_conditions", CASEY_AT, ["6529NM.2026.001.COND.01"], "Technical and condition review passed with conditions."), "preservation": fact("in_progress", CASEY_AT, ["6529NM.2026.001.DILIGENCE-01"], "Autonomous generator preservation remains active stewardship."), "display": fact("verified_with_conditions", CASEY_AT, ["6529NM.2026.001.COND.01"], "Display is ready with conditions where the object record says so.")}
    acquisition_facts_keys = {key: fact(status, KEYS_AT, [keys_program_source], note) for key, status, note in [("mint", "not_established", "No primary mint evidence is recorded."), ("payment", "planned", "Program terms describe a planned purchase price only."), ("title", "not_established", "No title binding is recorded."), ("custody", "unverified", "Planned custody reference is not custody evidence."), ("rights", "unverified", "Conditional program terms are not an effective rights grant."), ("technical", "not_started", "No completed technical review is recorded."), ("preservation", "not_started", "No preservation completion is recorded."), ("display", "not_started", "No display authorization is recorded.")]}
    # The 6529 Network's selection (vote closed 9 July 2026) and the payments of
    # 16 September 2026 met the condition of the call (amendment 6529NM-AP-01-CC0-EFFECTIVE-2026-12-04-001).
    acquisition_facts_keys["rights"] = fact(
        "verified",
        KEYS_CC0_AT,
        [KEYS_CC0_AMENDMENT_PATH],
        "Each of the sixteen works is CC0 1.0, effective at the Museum's payment for "
        "its place on 16 September 2026; each has its own rights record. Consent of "
        "people shown and other rights that CC0 does not cover are recorded per work.",
        evidence_class="B",
        evidence_label="Keys and Gates CC0 amendment",
    )
    # The Museum Safe paid 0.5 ETH for each of the sixteen places on 16 September
    # 2026; place 10's payment is the transfer in transaction C (amendment
    # 6529NM-AP-01-PAYMENT-PLACE-10-2026-12-04-001).
    acquisition_facts_keys["payment"] = fact(
        "verified",
        KEYS_PLACE_10_PAYMENT_AT,
        [],
        "On 16 September 2026 the Museum Safe paid 0.5 ETH for each of the sixteen "
        "places, 8 ETH in three transactions. The payment for place 10, Checkpoint, "
        "went to an address the Museum cannot tie to a wallet on the artist's profile.",
        evidence_refs=[
            evidence("Keys and Gates payment amendment for place 10", KEYS_PLACE_10_PAYMENT_AMENDMENT_PATH, KEYS_PLACE_10_PAYMENT_AT, "B"),
            evidence("Keys and Gates payment transactions and wallet checks", KEYS_PAYMENTS_EVIDENCE_PATH, "2026-11-29T13:34:11Z", "A"),
        ],
    )
    acquisition_facts_keys["technical"] = fact(
        "verified_with_conditions",
        KEYS_MEDIA_DISPLAY_AT,
        [KEYS_MEDIA_DISPLAY_AUTHORITY_PATH, "6529NM-AP-01"],
        "The accession review verifies submitted-source dimensions and fixity, the "
        "deterministic WebP transform, derivative hashes, colour profile, and active "
        "public widths. Mint and token-manifestation checks remain open.",
    )
    acquisition_facts_keys["preservation"] = fact(
        "in_progress",
        KEYS_MEDIA_DISPLAY_AT,
        [KEYS_MEDIA_DISPLAY_AUTHORITY_PATH],
        "Presentation-surrogate fixity and reproducible transforms are recorded; "
        "source originals and future token manifestations are not yet Museum "
        "preservation objects.",
    )
    acquisition_facts_keys["display"] = fact(
        "verified_with_conditions",
        KEYS_MEDIA_DISPLAY_AT,
        [KEYS_MEDIA_DISPLAY_AUTHORITY_PATH],
        "Museum-hosted presentation derivatives are authorized for contextual public display. This authority does not establish mint, acquisition, title, custody, accession, or download; the CC0 dedication is recorded in each work's rights record.",
    )
    acquisition_facts_proposal = {key: fact(status, PROPOSAL_AT, ["6529NM-PG-2026-001"], note) for key, status, note in [("mint", "verified", "The proposal source and finalized chain observations establish the five external ERC-721 manifestations, not Museum acquisition."), ("payment", "not_established", "No Museum purchase is recorded."), ("title", "not_established", "No Museum title binding is recorded."), ("custody", "unverified", "Observed external owner is not Museum custody."), ("rights", "unknown", "The proposal records All Rights Reserved. Downstream accession review of contextual display rights follows Museum Wave selection."), ("technical", "not_started", "Downstream accession technical review follows Museum Wave selection."), ("preservation", "not_started", "The upstream files are not Museum preservation objects."), ("display", "not_started", "Downstream accession display review follows Museum Wave selection.")]}
    acquisition_facts_proposal["rights"] = fact(
        "verified_with_conditions",
        MAGNUM_MEDIA_CONTINUITY_AT,
        ["6529NM-PG-2026-001", MAGNUM_MEDIA_CONTINUITY_ID],
        "Downstream accession review retains All Rights Reserved and authorizes "
        "only contextual presentation of the five reviewed images; copyright "
        "transfer and broader reproduction rights are not established.",
        evidence_refs=[source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH, MAGNUM_MEDIA_CONTINUITY_AT)],
    )
    acquisition_facts_proposal["technical"] = fact(
        "verified_with_conditions",
        MAGNUM_MEDIA_CONTINUITY_AT,
        ["6529NM-PG-2026-001", MAGNUM_MEDIA_CONTINUITY_ID],
        "Downstream accession review verifies token identity, metadata, image "
        "fixity, finalized chain observations, and administrative mutability; "
        "transfer-time rechecks remain required.",
        evidence_refs=[source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH, MAGNUM_MEDIA_CONTINUITY_AT)],
    )
    acquisition_facts_proposal["display"] = fact(
        "verified_with_conditions",
        MAGNUM_MEDIA_CONTINUITY_AT,
        ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID],
        "Downstream accession review preserves the historical Wave locators and uses the exact fixity-verified token-source bytes for contextual acquisition, artist, and Work display. Download, zoom, fullscreen, derivative, and preservation claims remain blocked.",
        evidence_refs=[
            source_evidence("Historical Wave publication observation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT),
            source_evidence("Active accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH, MAGNUM_MEDIA_CONTINUITY_AT),
        ],
    )
    add_entity("6529NM-CA-2026-001", "CURATED_ACQUISITION", "The System in Seven States", "the-system-in-seven-states", "/museum/network/acquisitions/the-system-in-seven-states", CASEY_AT, {"profile_type": "CURATED_ACQUISITION", "title": "The System in Seven States", "thesis": "A Museum curatorial grouping reads seven accessioned Casey Reas works through related computational systems without claiming an artist-defined canonical group.", "acquisition_method": "donation", "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [gift_program], "source_record_ids": institution_refs}, "work_entity_ids": casey_work_ids, "source_work_record_ids": [obj["record_id"] for obj in casey_objects], "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": CASEY_AT, "evidence_refs": [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0001", "accessioned_into_permanent_collection", "accessioned", CASEY_AT, ["6529NM-ACC-2026-001"], "The completed Casey donation is accessioned into the permanent Collection.")], "collection_effect": "permanent_collection", "independent_acquisition_facts": acquisition_facts_casey, "public_credit": "Gift of punk6529", "evidence_refs": [source_evidence("Casey accession lot", "6529NM.2026.001", CASEY_AT), evidence("Curated acquisition thesis", "records/accessions/6529NM.2026.001/public/curatorial-accession-review.md", CASEY_AT, "E")]}, [gift_program, accession, *casey_work_ids, *[obj["record_id"] for obj in casey_objects], "6529NM-ACC-2026-001"], [source_evidence("Casey accession lot", "6529NM.2026.001", CASEY_AT), evidence("Curated acquisition thesis", "records/accessions/6529NM.2026.001/public/curatorial-accession-review.md", CASEY_AT, "E")])
    add_entity("6529NM-CA-2026-002", "CURATED_ACQUISITION", "Keys and Gates", "keys-and-gates", "/museum/network/acquisitions/keys-and-gates", KEYS_AT, {"profile_type": "CURATED_ACQUISITION", "title": "Keys and Gates", "thesis": "The program\u2019s selected group brings together photographs of access, exclusion, permission, surveillance, custody, autonomy, and exit; selection is complete, while acquisition and minting remain pending.", "acquisition_method": "purchase", "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [keys_program], "source_record_ids": [keys_program_source]}, "work_entity_ids": keys_work_ids, "source_work_record_ids": [row["record_id"] for row in outcomes], "lifecycle": {"status": "selected_through_acquisition_program_acquisition_pending", "as_of": KEYS_AT, "evidence_refs": [source_evidence("Keys and Gates selected-works index", keys_program_source, KEYS_AT)]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0002", "selected_through_acquisition_program_acquisition_pending", "selected_unminted", KEYS_AT, [keys_program_source], "Keys and Gates remains selected through its acquisition program with acquisition pending.")], "collection_effect": "none", "independent_acquisition_facts": acquisition_facts_keys, "public_credit": "Selected through the Keys and Gates acquisition program; acquisition pending", "evidence_refs": [source_evidence("Keys and Gates program record", "records/programs/6529NM-AP-01/program.json", KEYS_AT), evidence("Curated acquisition thesis", "records/programs/6529NM-AP-01/program.json", KEYS_AT, "E")]}, [keys_program, keys_program_source, *keys_work_ids, *[row["record_id"] for row in outcomes]], [source_evidence("Keys and Gates program record", "records/programs/6529NM-AP-01/program.json", KEYS_AT), evidence("Curated acquisition thesis", "records/programs/6529NM-AP-01/program.json", KEYS_AT, "E")])
    add_entity("6529NM-CA-2026-003", "CURATED_ACQUISITION", "Conflict at Its Edges", "conflict-at-its-edges", "/museum/network/acquisitions/conflict-at-its-edges", WINNER_AT, {"profile_type": "CURATED_ACQUISITION", "title": "Conflict at Its Edges", "thesis": "Five photographs made between 1952 and 2016 approach conflict through borders, religious and domestic space, smoke, ruins, and the uncertain aftermath of violence. Presented together by the selected proposal across two Magnum Photos 75 curations, they form a Museum acquisition under review whose coherence lies in how each image tests what documentary evidence can show and what remains unresolved.", "acquisition_method": "donation", "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [gift_program], "source_record_ids": ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID]}, "work_entity_ids": magnum_works, "source_work_record_ids": ["6529NM-PG-2026-001", *magnum_work_source_ids], "lifecycle": {"status": "selected_by_museum_wave_acquisition_review_in_progress", "as_of": WINNER_AT, "evidence_refs": [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Museum Wave drop page readback", WINNER_SOURCE_URL, WINNER_AT)]}, "lifecycle_observations": [lifecycle_observation("6529NM-CA-OBS-0003", "proposed_in_museum_wave", "PARTICIPATORY", PROPOSAL_AT, ["6529NM-PG-2026-001"], "The original PARTICIPATORY proposal observation remains part of the append-only lifecycle history.", [source_evidence("Original PARTICIPATORY proposal observation", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT)]), lifecycle_observation("6529NM-CA-OBS-0004", "selected_by_museum_wave_acquisition_review_in_progress", "WINNER", WINNER_AT, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID], "Signed-drop API WINNER status readback selects the proposed identity for Museum acquisition review only; it creates no accession or Collection membership.", [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Museum Wave drop page readback", WINNER_SOURCE_URL, WINNER_AT)])], "collection_effect": "none", "independent_acquisition_facts": acquisition_facts_proposal, "public_credit": "Selected by the Museum Wave; acquisition review in progress", "evidence_refs": [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Original proposed gift record", "6529NM-PG-2026-001", PROPOSAL_AT), evidence("Curated acquisition thesis", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/essays/conflict-at-its-edges.md", MAGNUM_PUBLICATION_AT, "E")]}, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID, *magnum_works, *magnum_work_source_ids], [source_evidence("Signed-drop API WINNER status readback (is_signed=true)", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Original proposed gift record", "records/proposed-gifts/6529NM-PG-2026-001/proposal.json", PROPOSAL_AT), evidence("Curated acquisition thesis", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/essays/conflict-at-its-edges.md", MAGNUM_PUBLICATION_AT, "E")], media_entity_ids=[media_derivative])
    conflict_path = "records/entities/6529NM-CA-2026-003.json"
    conflict_payload = records[conflict_path]["payload"]
    conflict_payload["profile"]["thesis"] = (
        "Five photographs made between 1952 and 2016 approach conflict through "
        "borders, religious and domestic space, smoke, ruins, and the uncertain "
        "aftermath of violence. Selected across two Magnum Photos 75 curations, "
        "they form a Museum acquisition undergoing accession processing whose "
        "coherence lies in how each image tests what documentary evidence can "
        "show and what remains unresolved."
    )
    conflict_payload["profile"]["public_credit"] = (
        "Selected by the Museum Wave; accession processing in progress"
    )
    records[conflict_path] = finish(conflict_payload, conflict_path)

    # Append the completed-accession observation without rewriting the proposal
    # and selection observations that established the earlier lifecycle states.
    for index, candidate_id in enumerate(magnum_work_source_ids, start=1):
        work_id = magnum_work_ids_by_candidate[candidate_id]
        object_id = f"{MAGNUM_ACCESSION_LOT}.{index:02d}"
        rights_id = f"{MAGNUM_ACCESSION_LOT}.RIGHTS.{index:02d}"
        condition_id = f"{MAGNUM_ACCESSION_LOT}.COND.{index:02d}"
        relative = f"records/entities/{work_id}.json"
        payload = records[relative]["payload"]
        profile = payload["profile"]
        completion_evidence = [
            evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"),
            source_evidence("Accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT),
            source_evidence("Accession object record", object_id, MAGNUM_CHAIN_AT),
        ]
        profile["work_lifecycle_status"] = "accessioned"
        profile["current_museum_relation"] = {
            "museum_entity_id": institution,
            "relation_status": "permanent_collection",
            "as_of": MAGNUM_CHAIN_AT,
            "evidence_refs": completion_evidence,
        }
        profile["collection_membership"] = {
            "status": "permanent_collection",
            "collection_entity_id": collection,
            "accession_entity_ids": [magnum_accession],
            "source_record_ids": [MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID, object_id],
            "evidence_refs": completion_evidence,
        }
        profile["accession_entity_ids"] = [magnum_accession]
        profile["component_references"] = [
            authoritative_typed_reference(
                "component",
                object_id,
                "WORK_DESCRIPTION",
                [source_evidence("Accession object record", object_id, MAGNUM_CHAIN_AT)],
                source_status="verified",
            )
        ]
        profile["lifecycle_observations"].append(
            lifecycle_observation(
                fixed_observation_id(work_id, "accessioned"),
                "accessioned",
                "accessioned",
                MAGNUM_CHAIN_AT,
                [MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID, object_id],
                "The completed gift admits the Work to the Museum's permanent Collection. Title, custody, rights, technical condition, preservation, and display remain separately documented facts.",
                completion_evidence,
            )
        )
        profile["identity_boundary"] = (
            "Work identity remains independent of the Curated Acquisition, accession lot, "
            "token manifestation, title, custody, rights, and public route."
        )
        profile["evidence_refs"] = list({
            json.dumps(item, sort_keys=True): item
            for item in [*profile["evidence_refs"], *completion_evidence]
        }.values())
        payload["effective_at"] = MAGNUM_CHAIN_AT
        payload["observed_at"] = MAGNUM_CHAIN_AT
        payload["status_observation"]["observed_at"] = MAGNUM_CHAIN_AT
        payload["status_observation"]["evidence_refs"] = completion_evidence
        payload["references"] = sorted(set([
            *payload["references"],
            magnum_accession,
            MAGNUM_ACCESSION_LOT,
            MAGNUM_ACCESSION_CERTIFICATE_ID,
            MAGNUM_GAA_ID,
            object_id,
            rights_id,
            condition_id,
        ]))
        payload["source_record_ids"] = list(payload["references"])
        payload["evidence_refs"] = list({
            json.dumps(item, sort_keys=True): item
            for item in [*payload["evidence_refs"], *completion_evidence]
        }.values())
        records[relative] = finish(payload, relative)

    conflict_payload = records[conflict_path]["payload"]
    conflict_profile = conflict_payload["profile"]
    conflict_profile["thesis"] = (
        "Five photographs made between 1952 and 2016 approach conflict through "
        "borders, religious and domestic space, smoke, ruins, and the uncertain "
        "aftermath of violence. Accessioned together from two Magnum Photos 75 "
        "curations, they test what documentary evidence can show and what remains unresolved."
    )
    conflict_profile["lifecycle"] = {
        "status": "accessioned_into_permanent_collection",
        "as_of": MAGNUM_CHAIN_AT,
        "evidence_refs": [
            evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"),
            source_evidence("Accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT),
        ],
    }
    conflict_profile["lifecycle_observations"].append(
        lifecycle_observation(
            "6529NM-CA-OBS-0005",
            "accessioned_into_permanent_collection",
            "accessioned",
            MAGNUM_CHAIN_AT,
            [MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_GAA_ID],
            "The completed gift is formally accepted and its five Works are accessioned into the permanent Collection.",
            [
                evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"),
                source_evidence("Accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT),
            ],
        )
    )
    conflict_profile["collection_effect"] = "permanent_collection"
    conflict_profile["public_credit"] = "Gift of punk6529"
    conflict_profile["source_work_record_ids"] = [
        *magnum_work_source_ids,
        *[f"{MAGNUM_ACCESSION_LOT}.{index:02d}" for index in range(1, 6)],
    ]
    conflict_profile["independent_acquisition_facts"] = {
        "mint": fact("verified", MAGNUM_CHAIN_AT, [MAGNUM_ACCESSION_CERTIFICATE_ID], "The five external ERC-721 token manifestations are verified independently of accession."),
        "payment": fact("not_applicable", MAGNUM_CHAIN_AT, [MAGNUM_GAA_ID], "The completed acquisition is a gift; no Museum purchase is recorded."),
        "title": fact("verified", MAGNUM_CHAIN_AT, [MAGNUM_GAA_ID, MAGNUM_ACCESSION_CERTIFICATE_ID], "The donor's full-gift offer, formal acceptance, and object schedule bind title to the five token manifestations. Copyright is not transferred."),
        "custody": fact("verified", MAGNUM_CHAIN_AT, [MAGNUM_ACCESSION_CERTIFICATE_ID], "Finalized Ethereum observations place all five token manifestations in the Museum Safe.", evidence_refs=[evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A")]),
        "rights": fact("verified_with_conditions", MAGNUM_CHAIN_AT, [f"{MAGNUM_ACCESSION_LOT}.RIGHTS.01"], "The works remain All Rights Reserved. Credited, contextual Museum display is documented; copyright transfer and broader reuse rights are not claimed."),
        "technical": fact("verified_with_conditions", MAGNUM_CHAIN_AT, [f"{MAGNUM_ACCESSION_LOT}.COND.01"], "Token identity, transfer receipts, ownership, metadata, source-image fixity, and display conditions are documented for the accession."),
        "preservation": fact("in_progress", MAGNUM_CHAIN_AT, [f"{MAGNUM_ACCESSION_LOT}.COND.01"], "Source-image retention, redundant replication, and continuing provenance enrichment are active stewardship work."),
        "display": fact("verified_with_conditions", MAGNUM_CHAIN_AT, [f"{MAGNUM_ACCESSION_LOT}.RIGHTS.01", f"{MAGNUM_ACCESSION_LOT}.COND.01"], "The five works are ready for credited, contextual Museum display subject to their recorded rights and source conditions."),
    }
    conflict_payload["effective_at"] = MAGNUM_CHAIN_AT
    conflict_payload["observed_at"] = MAGNUM_CHAIN_AT
    conflict_payload["status_observation"]["observed_at"] = MAGNUM_CHAIN_AT
    conflict_payload["references"] = sorted(set([
        *conflict_payload["references"],
        magnum_accession,
        MAGNUM_ACCESSION_LOT,
        MAGNUM_ACCESSION_CERTIFICATE_ID,
        MAGNUM_GAA_ID,
        *[f"{MAGNUM_ACCESSION_LOT}.{index:02d}" for index in range(1, 6)],
    ]))
    conflict_payload["source_record_ids"] = list(conflict_payload["references"])
    completion_evidence = [
        evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"),
        source_evidence("Accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT),
        source_evidence("Completed public accession status", MAGNUM_ACCESSION_STATUS_PATH, MAGNUM_CHAIN_AT),
    ]
    conflict_payload["evidence_refs"] = list({
        json.dumps(item, sort_keys=True): item
        for item in [*conflict_payload["evidence_refs"], *completion_evidence]
    }.values())
    conflict_profile["evidence_refs"] = list({
        json.dumps(item, sort_keys=True): item
        for item in [*conflict_profile["evidence_refs"], *completion_evidence]
    }.values())
    records[conflict_path] = finish(conflict_payload, conflict_path)

    project_relative = f"records/entities/{magnum_project}.json"
    project_payload = records[project_relative]["payload"]
    project_payload["profile"]["scope_statement"] = (
        "Magnum Photos 75 was a 2022 anniversary project that brought photographs "
        "from the Magnum archive into a tokenized publication context. This record "
        "concerns the five Works now accessioned through Conflict at Its Edges."
    )
    project_payload["profile"]["ownership_boundary"] = (
        "Magnum Photos 75 is the broader source project. Conflict at Its Edges is "
        "the Museum's Curated Acquisition; each photograph remains an independent "
        "Work, represented in the Collection by its accessioned token manifestation."
    )
    project_payload["references"] = sorted(set([*project_payload["references"], MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID]))
    project_payload["source_record_ids"] = list(project_payload["references"])
    records[project_relative] = finish(project_payload, project_relative)
    magnum_essay_path = MAGNUM_CATALOGUE_ESSAY_PATH
    add_entity(magnum_publication, "RESEARCH_PUBLICATION", "Conflict at Its Edges", "conflict-at-its-edges", "/museum/network/research/conflict-at-its-edges", MAGNUM_PUBLICATION_AT, {
        "profile_type": "RESEARCH_PUBLICATION", "publication_kind": "research_dossier", "title": "Conflict at Its Edges", "publication_date": "2026-08-09", "version": "1.0.1", "author_entity_ids": [institution], "subject_entity_ids": ["6529NM-CA-2026-003", magnum_org, magnum_project, *magnum_artist_ids, *magnum_works], "publication_document_uri": github_uri(magnum_essay_path), "publication_component_paths": list(MAGNUM_PUBLICATION_COMPONENT_PATHS), "evidence_refs": [source_evidence("Conflict at Its Edges catalogue essay", magnum_essay_path, MAGNUM_PUBLICATION_AT), source_evidence("Conflict at Its Edges publication record", MAGNUM_PUBLICATION_RECORD_PATH, MAGNUM_PUBLICATION_AT)],
    }, ["6529NM-PG-2026-001", "6529NM-CA-2026-003", magnum_org, magnum_project, *magnum_artist_ids, *magnum_works], [source_evidence("Conflict at Its Edges publication record", MAGNUM_PUBLICATION_RECORD_PATH, MAGNUM_PUBLICATION_AT), source_evidence("Conflict at Its Edges catalogue essay", magnum_essay_path, MAGNUM_PUBLICATION_AT)])

    retained_path = ROOT / "evidence/casey-reas/manifest.json"
    derivative_path = ROOT / "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png"
    manifest = load_json(ROOT / "records/programs/6529NM-AP-01/media-manifest.json")
    wave_storm = load_json(ROOT / "records/proposed-gifts/6529NM-PG-2026-001/wave-storm.json")
    wave_media_join = load_json(
        ROOT
        / "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/machine/wave-media-join.json"
    )
    wave_publication_record = load_json(ROOT / WAVE_PUBLICATION_OBSERVATION_PATH)
    wave_publication = wave_publication_record["payload"]
    media_description_record = load_json(ROOT / MEDIA_DESCRIPTION_AMENDMENT_PATH)
    media_description_amendment = media_description_record["payload"]
    casey_media_amendment_record = load_json(ROOT / CASEY_MEDIA_AMENDMENT_PATH)
    casey_media_amendment = casey_media_amendment_record["payload"]
    casey_media_corrections = {
        item["object_id"]: item for item in casey_media_amendment["presentation_corrections"]
    }
    wave_media_by_candidate = {
        part.get("candidate_object_id"): part.get("media", [])[0]
        for part in wave_storm.get("parts", [])
        if part.get("candidate_object_id") and part.get("media")
    }
    wave_join_by_candidate = {
        row["proposal_object_id"]: row
        for row in wave_media_join["works"]
    }
    wave_publication_by_candidate = {
        part["candidate_object_id"]: part
        for part in wave_publication["parts"]
        if part.get("candidate_object_id")
    }
    add_entity(media_retained, "MEDIA_REFERENCE", "Casey retained preservation evidence manifest", None, None, CASEY_AT, media_profile("museum_retained_preservation_object", github_uri("evidence/casey-reas/manifest.json"), "evidence/casey-reas/manifest.json", "application/json", False, None, None, None, "not_applicable", casey_work_ids_by_object["6529NM.2026.001.01"], "6529 Network Museum preservation evidence manifest", "cleared_with_conditions", "retrieved", ["6529NM.2026.001.01", "6529NM-ACC-2026-001"], CASEY_AT, {"status": "verified", "algorithm": "sha256", "digest": sha256_file(retained_path), "verified_at": GENERATED_AT, "basis": "Retrieved repository bytes hashed by the deterministic migration."}, ["view", "open_repository_path", "copy_citation"]), ["6529NM.2026.001.01", "6529NM-ACC-2026-001"] , [source_evidence("Retained evidence manifest", "evidence/casey-reas/manifest.json", CASEY_AT)])
    casey_first_object = casey_objects_by_id["6529NM.2026.001.01"]
    add_entity(media_token, "MEDIA_REFERENCE", "Casey token-linked metadata source", None, None, CASEY_AT, media_profile("token_linked_source_media", casey_first_object["chain_identity"]["metadata_uri"], None, "application/json", False, None, None, None, "not_applicable", casey_work_ids_by_object["6529NM.2026.001.01"], "Casey Reas, token-linked metadata source", "cleared_with_conditions", "retrieved", ["6529NM.2026.001.01", "6529NM.2026.001.RIGHTS.01"], CASEY_AT, {"status": "verified", "algorithm": "sha256", "digest": casey_first_object["chain_identity"]["metadata_sha256"], "verified_at": CASEY_AT, "basis": "Existing object record metadata snapshot fixity."}, ["view", "open_token_source", "copy_citation"]), ["6529NM.2026.001.01", "6529NM.2026.001.RIGHTS.01"], [source_evidence("Token-linked metadata record", "6529NM.2026.001.01", CASEY_AT)])
    for index, obj in enumerate(casey_objects):
        object_id = obj["record_id"]
        correction = casey_media_corrections[object_id]
        rights_id = correction["rights_record_id"]
        common_source_refs = [object_id, rights_id, "6529NM.2026.001.VO-01", CASEY_MEDIA_AMENDMENT_ID]
        rights_evidence_refs = [
            source_evidence("Casey per-object rights statement", rights_id, CASEY_AT),
            evidence("CC BY-NC 4.0 license", correction["license_url"], CASEY_AT, "D"),
        ]
        accessibility_evidence_refs = [
            source_evidence("Casey visual observation", "6529NM.2026.001.VO-01", CASEY_AT),
            source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT),
        ]
        still = correction["still"]
        still_dimensions = still["dimensions"]
        add_entity(casey_still_media_ids_by_object[object_id], "MEDIA_REFERENCE", f"{obj['title']} official Art Blocks still", None, None, CASEY_MEDIA_AT, media_profile(
            "token_linked_source_media",
            still["source_url"],
            None,
            still["media_type"],
            True,
            still_dimensions["width"],
            still_dimensions["height"],
            correction["accessibility_text"],
            "provided",
            casey_work_ids_by_object[object_id],
            correction["credit"],
            "cleared_with_conditions",
            "mutable_external",
            common_source_refs,
            CASEY_MEDIA_AT,
            {
                "status": "verified",
                "algorithm": "sha256",
                "digest": still["response_sha256"],
                "verified_at": CASEY_MEDIA_AT,
                "basis": "Verified only for the exact observed Art Blocks media-proxy image response at the recorded observation. The external locator remains mutable; future bytes may differ, and the observed response bytes were not retained as a Museum preservation master.",
            },
            still["allowed_ui_affordances"],
            rights_label="CC BY-NC 4.0",
            rights_evidence_refs=rights_evidence_refs,
            source_observation_evidence_refs=[
                evidence("Exact observed Art Blocks media-proxy image response", still["source_url"], CASEY_MEDIA_AT, "C"),
                source_evidence("Casey visual observation", "6529NM.2026.001.VO-01", CASEY_AT),
                source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT),
            ],
            accessibility_evidence_refs=accessibility_evidence_refs,
        ), common_source_refs, [source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT), source_evidence("Casey per-object rights statement", rights_id, CASEY_AT)])

        live = correction["live"]
        live_dimensions = live["observed_canvas_dimensions"]
        add_entity(casey_media_ids_by_object[obj["record_id"]], "MEDIA_REFERENCE", f"{obj['title']} official Art Blocks live generator", None, None, CASEY_MEDIA_AT, media_profile(
            "token_linked_source_media",
            live["source_url"],
            None,
            live["media_type"],
            True,
            live_dimensions["width"],
            live_dimensions["height"],
            live["accessibility_text"],
            "provided",
            casey_work_ids_by_object[object_id],
            correction["credit"],
            "cleared_with_conditions",
            "mutable_external",
            common_source_refs,
            CASEY_MEDIA_AT,
            {"status": "unverified_not_retrieved", "algorithm": None, "digest": None, "verified_at": None, "basis": "The official Art Blocks live generator is mutable external HTML. No digest is asserted for the generator or future responses, and the Museum retains observation evidence rather than generator response bytes."},
            live["allowed_ui_affordances"],
            rights_label="CC BY-NC 4.0",
            rights_evidence_refs=rights_evidence_refs,
            source_observation_evidence_refs=[
                source_evidence("Casey live generator observation", "6529NM.2026.001.VO-01", CASEY_AT),
                source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT),
            ],
            accessibility_evidence_refs=accessibility_evidence_refs,
        ), common_source_refs, [source_evidence("Append-only Casey media presentation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT), source_evidence("Casey per-object rights statement", rights_id, CASEY_AT)])
    signed_obj = proposal["objects"][0]
    wave_proposal_context = {
        "wave_id": wave_publication["wave_id"],
        "drop_id": wave_publication["drop_id"],
        "publication_record_id": "6529NM-PG-2026-001",
        "observation_record_id": WAVE_PUBLICATION_OBSERVATION_ID,
        "api_endpoint": wave_publication["api_endpoint"],
        "published_at": wave_publication["drop_created_at"],
        "publication_status": "historical_public_proposal_context",
    }
    first_receipt = wave_publication_by_candidate[signed_obj["candidate_object_id"]]
    first_source = wave_join_by_candidate[signed_obj["candidate_object_id"]]
    media_continuity_binding = {"amendment_id": MAGNUM_MEDIA_CONTINUITY_ID, "path": MAGNUM_MEDIA_CONTINUITY_MACHINE_PATH, "status": "active_downstream_accession_display_source", "observed_at": MAGNUM_MEDIA_CONTINUITY_AT}
    add_entity(media_wave, "MEDIA_REFERENCE", "Conflict at Its Edges historical Wave proposal image with downstream-accession display source", None, None, MAGNUM_MEDIA_CONTINUITY_AT, media_profile(
        "historical_wave_proposal_presentation",
        first_receipt["media_url"],
        None,
        first_receipt["mime_type"],
        True,
        signed_obj["image"]["width"],
        signed_obj["image"]["height"],
        wave_media_by_candidate[signed_obj["candidate_object_id"]]["alt_text"],
        "provided",
        magnum_work_ids_by_candidate[signed_obj["candidate_object_id"]],
        first_receipt["credit"],
        "restricted",
        "mutable_external",
        ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID],
        PROPOSAL_AT,
        {"status": "verified", "algorithm": "sha256", "digest": first_source["source_image_fixity"]["sha256"], "verified_at": WINNER_AT, "basis": "The exact Arweave token-source response was fixity-verified on 8 August 2026 in the accession media review. The historical Wave locator remains administratively mutable, and the bytes are not retained as a Museum preservation master."},
        ["view", "thumbnail", "hero", "alt_text", "open_wave_proposal_context", "copy_citation"],
        source_byte_size=wave_join_by_candidate[signed_obj["candidate_object_id"]]["source_image_fixity"]["bytes"],
        publication_part_number=wave_join_by_candidate[signed_obj["candidate_object_id"]]["part_number"],
        wave_proposal_context=wave_proposal_context,
        accessibility_subject_policy="non_identifying_sensitive_subject",
        publication_context_entity_ids=["6529NM-CA-2026-003"],
        token_source_locator={"uri": first_source["token_source_image_url"], "repository_path": None},
        token_source_fixity={"status": "verified", "algorithm": "sha256", "digest": first_source["source_image_fixity"]["sha256"], "verified_at": WINNER_AT, "basis": "The token-source locator is the exact Arweave response observed and fixity-verified on 8 August 2026. The bytes are not retained as a Museum preservation master."},
        active_display_source_amendment=media_continuity_binding,
        rights_label=first_receipt["rights_label"],
        source_observation_evidence_refs=[source_evidence("Historical public Wave proposal presentation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT), source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT), source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT)],
    ), ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID, "6529NM-CA-2026-003"], [source_evidence("Historical public Wave proposal presentation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT), source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT), source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT)])
    for signed_obj in proposal["objects"][1:]:
        candidate_id = signed_obj["candidate_object_id"]
        wave_media = wave_media_by_candidate[candidate_id]
        receipt = wave_publication_by_candidate[candidate_id]
        if candidate_id == "6529NM-PG-2026-001.OBJ-003":
            accessibility_text = media_description_amendment["current_accessibility_text"]
        elif candidate_id == "6529NM-PG-2026-001.OBJ-004":
            accessibility_text = "Black-and-white photograph of an apparently young person standing with head lowered before a white wall marked by many dark spots, beneath a caged lamp."
        else:
            accessibility_text = wave_media["alt_text"]
        media_source_refs = ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID]
        if candidate_id == "6529NM-PG-2026-001.OBJ-003":
            media_source_refs.append(MEDIA_DESCRIPTION_AMENDMENT_ID)
        source_fixity = wave_join_by_candidate[candidate_id]["source_image_fixity"]
        add_entity(magnum_media_ids_by_candidate[signed_obj["candidate_object_id"]], "MEDIA_REFERENCE", f"{signed_obj['title']} historical Wave proposal image with downstream-accession display source", None, None, MAGNUM_MEDIA_CONTINUITY_AT, media_profile(
            "historical_wave_proposal_presentation",
            receipt["media_url"],
            None,
            receipt["mime_type"],
            True,
            signed_obj["image"]["width"],
            signed_obj["image"]["height"],
            accessibility_text,
            "provided",
            magnum_work_ids_by_candidate[candidate_id],
            receipt["credit"],
            "restricted",
            "mutable_external",
            media_source_refs,
            PROPOSAL_AT,
            {"status": "verified", "algorithm": "sha256", "digest": source_fixity["sha256"], "verified_at": WINNER_AT, "basis": "The exact Arweave token-source response was fixity-verified on 8 August 2026 in the accession media review. The historical Wave locator remains administratively mutable, and the bytes are not retained as a Museum preservation master."},
            ["view", "thumbnail", "hero", "alt_text", "open_wave_proposal_context", "copy_citation"],
            source_byte_size=wave_join_by_candidate[candidate_id]["source_image_fixity"]["bytes"],
            publication_part_number=wave_join_by_candidate[candidate_id]["part_number"],
            wave_proposal_context=wave_proposal_context,
            accessibility_subject_policy="non_identifying_apparently_young_subject" if candidate_id == "6529NM-PG-2026-001.OBJ-004" else "non_identifying_sensitive_subject",
            identity_inference_prohibition={"status": "prohibited", "scope": "subject_identity_and_age_classification", "reason": "Do not infer or publish the subject's identity or age classification from this historical proposal image."} if candidate_id == "6529NM-PG-2026-001.OBJ-004" else None,
            publication_context_entity_ids=["6529NM-CA-2026-003"],
            token_source_locator={"uri": wave_join_by_candidate[candidate_id]["token_source_image_url"], "repository_path": None},
            token_source_fixity={"status": "verified", "algorithm": "sha256", "digest": source_fixity["sha256"], "verified_at": WINNER_AT, "basis": "The token-source locator is the exact Arweave response observed and fixity-verified on 8 August 2026. The bytes are not retained as a Museum preservation master."},
            active_display_source_amendment=media_continuity_binding,
            rights_label=receipt["rights_label"],
            source_observation_evidence_refs=[source_evidence("Historical public Wave proposal presentation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT), source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT), source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT)],
        ), [*media_source_refs, "6529NM-CA-2026-003"], [source_evidence("Historical public Wave proposal presentation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT), source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT), source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT)])
    width = 1600
    cover_accessibility_text = "Black, blue, and white square graphic with the printed words PROPOSED GIFT, CONFLICT AT ITS EDGES, Five Photographs of Evidence and Aftermath, 1952–2016, and 6529 NETWORK MUSEUM."
    add_entity(media_derivative, "MEDIA_REFERENCE", "Conflict at Its Edges historical proposal cover graphic", None, None, PROPOSAL_AT, media_profile("museum_authored_public_graphic", github_uri("records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png"), "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", "image/png", True, width, width, "Black, blue, and white square graphic with the printed words PROPOSED GIFT, CONFLICT AT ITS EDGES, Five Photographs of Evidence and Aftermath, 1952–2016, and 6529 NETWORK MUSEUM.", "provided", "6529NM-CA-2026-003", "6529 Network Museum, Conflict at Its Edges proposal cover, 2026.", "cleared", "retrieved", ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID, "6529NM-CA-2026-003"], PROPOSAL_AT, {"status": "verified", "algorithm": "sha256", "digest": sha256_file(derivative_path), "verified_at": GENERATED_AT, "basis": "Retrieved Museum-authored repository bytes hashed by the deterministic migration."}, ["view", "thumbnail", "alt_text", "open_repository_path", "copy_citation"], transform="Museum-authored text-only historical proposal graphic; independently authored, not derived from a source photograph, and not a selected-acquisition hero.", rights_label="CC0-1.0", rights_evidence_refs=[evidence("Wave publication cover rights label", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT, "B"), evidence("Museum-authored cover bytes and fixity", "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", PROPOSAL_AT, "C")], source_observation_evidence_refs=[evidence("Museum-authored cover bytes and fixity", "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", PROPOSAL_AT, "C")]), ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID, "6529NM-CA-2026-003"], [source_evidence("Museum-authored proposal cover", "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", PROPOSAL_AT)])

    for index, item in enumerate(manifest["items"]):
        outcome_id = item["record_id"]
        outcome = outcomes_by_id[outcome_id]
        derivatives = item["presentation"]["derivatives"]
        public_derivative = next(
            (row for row in derivatives if row["width"] == 1280),
            max(derivatives, key=lambda row: row["width"]),
        )
        display_title = KEYS_WORK_DISPLAY_TITLES.get(outcome_id, outcome["title"])
        display_credit = f"{outcome['artist']} — {display_title}"
        title_display_evidence = (
            [source_evidence("Keys and Gates title-display amendment", KEYS_TITLE_DISPLAY_AMENDMENT_PATH, KEYS_TITLE_DISPLAY_AMENDMENT_AT)]
            if outcome_id in KEYS_WORK_DISPLAY_TITLES
            else []
        )
        add_entity(keys_media_ids_by_outcome[outcome_id], "MEDIA_REFERENCE", f"{display_title} presentation record", None, None, KEYS_MEDIA_DISPLAY_AT, media_profile(
            "museum_generated_public_derivative",
            public_derivative["url"],
            public_derivative["repository_path"],
            "image/webp",
            True,
            public_derivative["width"],
            public_derivative["height"],
            item["presentation"]["alt_text"],
            "provided",
            keys_work_ids_by_outcome[outcome_id],
            f"{display_credit}; Keys and Gates presentation record",
            "cleared_with_conditions",
            "retrieved",
            [outcome_id, keys_program_source],
            KEYS_MEDIA_DISPLAY_AT,
            {"status": "verified", "algorithm": "sha256", "digest": public_derivative["sha256"], "verified_at": KEYS_MEDIA_DISPLAY_AT, "basis": "The Museum-hosted presentation derivative is retained in the repository and verified against the active media manifest; it is a display surrogate, not a source original or preservation master."},
            ["view", "thumbnail", "hero", "alt_text", "copy_citation"],
            transform=manifest["transform"]["profile"],
            source_observation_evidence_refs=[source_evidence("Keys and Gates active media manifest", "records/programs/6529NM-AP-01/media-manifest.json", KEYS_MEDIA_DISPLAY_AT), source_evidence("Keys and Gates contextual display authority", KEYS_MEDIA_DISPLAY_AUTHORITY_PATH, KEYS_MEDIA_DISPLAY_AT)],
            rights_evidence_refs=[source_evidence("Keys and Gates outcome rights statement", outcome_id, KEYS_AT), source_evidence("Keys and Gates contextual display authority", KEYS_MEDIA_DISPLAY_AUTHORITY_PATH, KEYS_MEDIA_DISPLAY_AT)],
            accessibility_evidence_refs=[
                source_evidence(
                    "Keys and Gates reviewed accessibility record",
                    "media/programs/6529NM-AP-01/accessibility.json",
                    KEYS_ACCESSIBILITY_REVIEW_AT,
                ),
                source_evidence(
                    "Keys and Gates independent accessibility review",
                    KEYS_ACCESSIBILITY_REVIEW_PATH,
                    KEYS_ACCESSIBILITY_REVIEW_AT,
                ),
            ],
        ), [outcome_id, keys_program_source], [source_evidence("Keys and Gates contextual public presentation", KEYS_MEDIA_DISPLAY_AUTHORITY_PATH, KEYS_MEDIA_DISPLAY_AT), *title_display_evidence])

    add_relation("6529NM-REL-0001", "INSTITUTION_HOLDS_COLLECTION", institution, collection, {}, CASEY_AT, institution_refs, [source_evidence("Institution collection relation", "6529NM.2026.001", CASEY_AT)])
    for index, work_id in enumerate(casey_work_ids):
        add_relation(f"6529NM-REL-{2 + index:04d}", "ARTIST_CREATES_WORK", casey_artist, work_id, {"role": "creator"}, CASEY_AT, [casey_objects[index]["record_id"]], [source_evidence("Casey object creator", casey_objects[index]["record_id"], CASEY_AT)])
    relation_number = 9
    for outcome_id, work_id in keys_work_ids_by_outcome.items():
        add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", keys_artist_ids_by_outcome[outcome_id], work_id, {"role": "creator"}, KEYS_AT, [outcome_id], [source_evidence("Keys and Gates artist creator", outcome_id, KEYS_AT)])
        relation_number += 1
    for candidate_id in magnum_work_source_ids:
        work_id = magnum_work_ids_by_candidate[candidate_id]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", magnum_artist_ids_by_candidate[candidate_id], work_id, {"role": "creator"}, PROPOSAL_AT, [candidate_id], [source_evidence("Proposed artist creator", "6529NM-PG-2026-001", PROPOSAL_AT)])
        relation_number += 1
    for project_name, project_id in projects.items():
        project_objects = [obj for obj in casey_objects if obj.get("project", {}).get("name") == project_name]
        project_source_ids = [obj["record_id"] for obj in project_objects] or ["6529NM.2026.001"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "AGENT_PLAYS_ROLE", casey_artist, project_id, {"role": "creator"}, CASEY_AT, project_source_ids, [source_evidence("Casey project agent source", project_source_ids[0], CASEY_AT)])
        relation_number += 1
    for project_name, project_id in projects.items():
        for obj in [item for item in casey_objects if item.get("project", {}).get("name") == project_name]:
            object_id = obj["record_id"]
            work_id = casey_work_ids_by_object[object_id]
            add_relation(f"6529NM-REL-{relation_number:04d}", "PROJECT_CONTEXTUALIZES_WORK", project_id, work_id, {"scope": "source_project"}, CASEY_AT, [object_id], [source_evidence("Casey project context", object_id, CASEY_AT)])
            relation_number += 1
        add_relation(f"6529NM-REL-{relation_number:04d}", "ORGANIZATION_PUBLISHES_PROJECT", art_blocks, project_id, {"role": "publisher"}, CASEY_AT, ["6529NM.2026.001.01"], [source_evidence("Art Blocks project publishing context", "6529NM.2026.001.01", CASEY_AT)])
        relation_number += 1
    magnum_project_source_paths_by_candidate = MAGNUM_WORK_PUBLICATION_PATHS
    for candidate_id in magnum_work_source_ids:
        work_id = magnum_work_ids_by_candidate[candidate_id]
        source_path = magnum_project_source_paths_by_candidate[candidate_id]
        add_relation(f"6529NM-REL-{relation_number:04d}", "PROJECT_CONTEXTUALIZES_WORK", magnum_project, work_id, {"scope": "proposal_work_set"}, PROPOSAL_AT, [candidate_id, "6529NM-PG-2026-001"], [source_evidence("Magnum Photos 75 project context", source_path, PROPOSAL_AT)])
        relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ORGANIZATION_ORIGINATES_PROJECT", magnum_org, magnum_project, {"role": "originator"}, PROPOSAL_AT, ["6529NM-PG-2026-001"], [source_evidence("Magnum Photos 75 project origin", f"{MAGNUM_SCHOLARSHIP_ROOT}/entities/magnum-photos-75.md", MAGNUM_PUBLICATION_AT)])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", gift_program, "6529NM-CA-2026-001", {}, CASEY_AT, institution_refs, [source_evidence("Gift pathway", "6529NM-GOV-1052812", CASEY_AT)])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", gift_program, "6529NM-CA-2026-003", {}, WINNER_AT, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID], [source_evidence("Gift pathway for selected proposal", "6529NM-PG-2026-001", PROPOSAL_AT), source_evidence("Museum Wave selection observation", WINNER_SOURCE_PATH, WINNER_AT)])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", keys_program, "6529NM-CA-2026-002", {}, KEYS_AT, [keys_program_source], [source_evidence("Keys and Gates program", keys_program_source, KEYS_AT)])
    relation_number += 1
    for index, work_id in enumerate(casey_work_ids):
        add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", "6529NM-CA-2026-001", work_id, {"display_order": index + 1, "selection_status": "selected", "scope": "museum_curatorial_grouping"}, CASEY_AT, [casey_objects[index]["record_id"]], [source_evidence("Casey curated acquisition", casey_objects[index]["record_id"], CASEY_AT)])
        relation_number += 1
    for index, work_id in enumerate(keys_work_ids):
        outcome_id = outcomes[index]["record_id"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", "6529NM-CA-2026-002", work_id, {"display_order": index + 1, "selection_status": "selected_unminted", "scope": "source_project"}, KEYS_AT, [outcome_id], [source_evidence("Keys and Gates selected outcome", outcome_id, KEYS_AT)])
        relation_number += 1
        add_relation(f"6529NM-REL-{relation_number:04d}", "PROGRAM_SELECTS_WORK", keys_program, work_id, {"display_order": index + 1, "selection_status": "selected_unminted", "mint_status": "pending"}, KEYS_AT, [outcome_id], [source_evidence("Keys and Gates selected outcome", outcome_id, KEYS_AT)])
        relation_number += 1
    for index, work_id in enumerate(magnum_works):
        add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", "6529NM-CA-2026-003", work_id, {"display_order": index + 1, "selection_status": "selected", "scope": "museum_curatorial_grouping"}, MAGNUM_CHAIN_AT, ["6529NM-PG-2026-001", WINNER_OBSERVATION_ID, MAGNUM_ACCESSION_LOT, MAGNUM_ACCESSION_CERTIFICATE_ID], [source_evidence("Published proposal work set", "6529NM-PG-2026-001", PROPOSAL_AT), source_evidence("Museum Wave selection observation", WINNER_SOURCE_PATH, WINNER_AT), source_evidence("Completed accession", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)])
        relation_number += 1
    for index, work_id in enumerate(casey_work_ids):
        object_id = casey_objects[index]["record_id"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ACCESSION_ADMITS_WORK", accession, work_id, {"accession_object_id": object_id}, CASEY_AT, ["6529NM-ACC-2026-001", object_id], [source_evidence("Accession certificate", "6529NM-ACC-2026-001", CASEY_AT)])
        relation_number += 1
        add_relation(f"6529NM-REL-{relation_number:04d}", "COLLECTION_CONTAINS_WORK", collection, work_id, {"collection_membership_status": "permanent_collection"}, CASEY_AT, ["6529NM-ACC-2026-001", object_id], [source_evidence("Collection accession relation", "6529NM-ACC-2026-001", CASEY_AT)])
        relation_number += 1
    for index, work_id in enumerate(magnum_works, start=1):
        object_id = f"{MAGNUM_ACCESSION_LOT}.{index:02d}"
        add_relation(f"6529NM-REL-{relation_number:04d}", "ACCESSION_ADMITS_WORK", magnum_accession, work_id, {"accession_object_id": object_id}, MAGNUM_CHAIN_AT, [MAGNUM_ACCESSION_CERTIFICATE_ID, object_id], [evidence("Finalized Museum custody observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A"), source_evidence("Accession certificate", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)])
        relation_number += 1
        add_relation(f"6529NM-REL-{relation_number:04d}", "COLLECTION_CONTAINS_WORK", collection, work_id, {"collection_membership_status": "permanent_collection"}, MAGNUM_CHAIN_AT, [MAGNUM_ACCESSION_CERTIFICATE_ID, object_id], [source_evidence("Collection accession relation", MAGNUM_ACCESSION_CERTIFICATE_ID, MAGNUM_CHAIN_AT)])
        relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", vera_artist, vera_work, {"role": "creator"}, VERA_AT, [VERA_OBJECT_ID], [vera_evidence("Vera Molnár creator credit", vera_profile_paths["work"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", martin_grasser_artist, vera_work, {"role": "creator"}, VERA_AT, [VERA_OBJECT_ID], [vera_evidence("Martin Grasser collaboration credit", vera_profile_paths["work"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "PROJECT_CONTEXTUALIZES_WORK", vera_project, vera_work, {"scope": "source_project"}, VERA_AT, [VERA_OBJECT_ID, VERA_CONDITION_ID], [vera_evidence("Themes and Variations project context", vera_profile_paths["work"], "E"), vera_evidence("On-chain project evidence", VERA_TECHNICAL_SUMMARY_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", gift_program, vera_acquisition, {}, VERA_AT, ["6529NM-GOV-1052812", VERA_GAA_ID], [source_evidence("Gift acquisition pathway", "6529NM-GOV-1052812", CASEY_AT), vera_evidence("Gift acceptance authorization", VERA_GAA_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", vera_acquisition, vera_work, {"display_order": 1, "selection_status": "selected", "scope": "museum_curatorial_grouping"}, VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID, VERA_OBJECT_ID], [vera_evidence("Curated acquisition record", vera_profile_paths["curatorial"], "E"), vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACCESSION_ADMITS_WORK", vera_accession, vera_work, {"accession_object_id": VERA_OBJECT_ID}, VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID, VERA_OBJECT_ID], [vera_evidence("Accession certificate", VERA_ACCESSION_CERTIFICATE_PATH, "B"), vera_evidence("Finalized custody summary", VERA_CUSTODY_EVIDENCE_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "COLLECTION_CONTAINS_WORK", collection, vera_work, {"collection_membership_status": "permanent_collection"}, VERA_AT, [VERA_ACCESSION_CERTIFICATE_ID, VERA_OBJECT_ID], [vera_evidence("Permanent Collection accession relation", VERA_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", vera_work, vera_still_media, {"media_context": "primary", "display_order": 1}, VERA_AT, [VERA_OBJECT_ID, VERA_RIGHTS_ID], [vera_evidence("Official still relation", VERA_PRESENTATION_MANIFEST_PATH, "B"), vera_evidence("Official preview fixity", VERA_OFFICIAL_STILL_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", vera_work, vera_live_media, {"media_context": "source", "display_order": 2}, VERA_AT, [VERA_OBJECT_ID, VERA_CONDITION_ID, VERA_RIGHTS_ID], [vera_evidence("Live generator relation", VERA_PRESENTATION_AUTHORITY_PATH, "B"), vera_evidence("Technical generator observation", VERA_TECHNICAL_MANIFEST_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "AGENT_PLAYS_ROLE", vera_artist, vera_project, {"role": "creator"}, VERA_AT, [VERA_PROPOSAL_ID, VERA_OBJECT_ID], [vera_evidence("Vera Molnár project credit", vera_profile_paths["work"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "AGENT_PLAYS_ROLE", martin_grasser_artist, vera_project, {"role": "creator"}, VERA_AT, [VERA_PROPOSAL_ID, VERA_OBJECT_ID], [vera_evidence("Martin Grasser project credit", vera_profile_paths["work"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", max_pain_artist, max_pain_work, {"role": "creator"}, MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID], [max_pain_evidence("XCOPY creator credit", max_pain_paths["object_entry"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "PROJECT_CONTEXTUALIZES_WORK", max_pain_project, max_pain_work, {"scope": "source_project"}, MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID, MAX_PAIN_CONDITION_ID], [max_pain_evidence("MAX PAIN AND FRENS project context", max_pain_paths["project"], "E"), max_pain_evidence("On-chain supply and provenance evidence", MAX_PAIN_TECHNICAL_SUMMARY_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", max_pain_acquisition, max_pain_work, {"display_order": 1, "selection_status": "selected", "scope": "museum_curatorial_grouping"}, MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_OBJECT_ID], [max_pain_evidence("Community-funded acquisition essay", max_pain_paths["acquisition"], "E"), max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACCESSION_ADMITS_WORK", max_pain_accession, max_pain_work, {"accession_object_id": MAX_PAIN_OBJECT_ID}, MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_OBJECT_ID], [max_pain_evidence("Accession certificate", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B"), max_pain_evidence("Finalized custody summary", MAX_PAIN_CUSTODY_EVIDENCE_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "COLLECTION_CONTAINS_WORK", collection, max_pain_work, {"collection_membership_status": "permanent_collection"}, MAX_PAIN_AT, [MAX_PAIN_ACCESSION_CERTIFICATE_ID, MAX_PAIN_OBJECT_ID], [max_pain_evidence("Permanent Collection accession relation", MAX_PAIN_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", max_pain_work, max_pain_poster_media, {"media_context": "primary", "display_order": 1}, MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID, MAX_PAIN_RIGHTS_ID], [max_pain_evidence("First-frame poster relation", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B"), max_pain_evidence("Poster derivative", max_pain_poster_relative, "C")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", max_pain_work, max_pain_animation_media, {"media_context": "source", "display_order": 2}, MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID, MAX_PAIN_CONDITION_ID, MAX_PAIN_RIGHTS_ID], [max_pain_evidence("Token-linked animation relation", MAX_PAIN_PRESENTATION_AUTHORITY_PATH, "B"), max_pain_evidence("Retained token GIF", MAX_PAIN_SOURCE_GIF_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "AGENT_PLAYS_ROLE", max_pain_artist, max_pain_project, {"role": "creator"}, MAX_PAIN_AT, [MAX_PAIN_OBJECT_ID], [max_pain_evidence("XCOPY project credit", max_pain_paths["project"], "E")])
    relation_number += 1
    squiggle_relation_resume = relation_number
    relation_number = 400
    add_relation(f"6529NM-REL-{relation_number:04d}", "ARTIST_CREATES_WORK", squiggle_artist, squiggle_work, {"role": "creator"}, SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID], [squiggle_evidence("Snowfro creator credit", squiggle_paths["object_entry"], "E")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "PROJECT_CONTEXTUALIZES_WORK", squiggle_project, squiggle_work, {"scope": "source_project"}, SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID], [squiggle_evidence("Chromie Squiggle project context", squiggle_paths["project"], "E"), squiggle_evidence("On-chain project and token state", SQUIGGLE_TECHNICAL_SUMMARY_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", squiggle_acquisition, squiggle_work, {"display_order": 1, "selection_status": "selected", "scope": "museum_curatorial_grouping"}, SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_OBJECT_ID], [squiggle_evidence("Acquisition narrative", squiggle_paths["acquisition"], "E"), squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ACCESSION_ADMITS_WORK", squiggle_accession, squiggle_work, {"accession_object_id": SQUIGGLE_OBJECT_ID}, SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_OBJECT_ID], [squiggle_evidence("Accession certificate", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B"), squiggle_evidence("Finalized custody summary", SQUIGGLE_CUSTODY_EVIDENCE_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "COLLECTION_CONTAINS_WORK", collection, squiggle_work, {"collection_membership_status": "permanent_collection"}, SQUIGGLE_AT, [SQUIGGLE_ACCESSION_CERTIFICATE_ID, SQUIGGLE_OBJECT_ID], [squiggle_evidence("Permanent Collection accession relation", SQUIGGLE_ACCESSION_CERTIFICATE_PATH, "B")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", squiggle_work, squiggle_still_media, {"media_context": "primary", "display_order": 1}, SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID, SQUIGGLE_RIGHTS_ID], [squiggle_evidence("Official still relation", SQUIGGLE_PRESENTATION_AUTHORITY_PATH, "B"), squiggle_evidence("Official still", SQUIGGLE_OFFICIAL_STILL_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", squiggle_work, squiggle_live_media, {"media_context": "source", "display_order": 2}, SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID, SQUIGGLE_CONDITION_ID, SQUIGGLE_RIGHTS_ID], [squiggle_evidence("Live generator relation", SQUIGGLE_PRESENTATION_AUTHORITY_PATH, "B"), squiggle_evidence("On-chain project script", SQUIGGLE_SCRIPT_PATH, "A")])
    relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "AGENT_PLAYS_ROLE", squiggle_artist, squiggle_project, {"role": "creator"}, SQUIGGLE_AT, [SQUIGGLE_OBJECT_ID], [squiggle_evidence("Snowfro project credit", squiggle_paths["project"], "E")])
    relation_number = squiggle_relation_resume
    for target in ["6529NM-CA-2026-001", *projects.values(), *casey_work_ids]:
        add_relation(f"6529NM-REL-{relation_number:04d}", "PUBLICATION_INTERPRETS_ENTITY", publication, target, {"role": "subject"}, CASEY_AT, ["6529NM.2026.001"], [source_evidence("The System in Seven States", "records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md", CASEY_AT)])
        relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "INSTITUTION_PUBLISHES_PUBLICATION", institution, publication, {}, CASEY_AT, ["6529NM.2026.001"], [source_evidence("Published collection essay", "records/accessions/6529NM.2026.001/public/casey-reas-collection-essay.md", CASEY_AT)])
    relation_number += 1
    for target in ["6529NM-CA-2026-002", *keys_work_ids, *keys_artist_ids]:
        add_relation(f"6529NM-REL-{relation_number:04d}", "PUBLICATION_INTERPRETS_ENTITY", keys_publication, target, {"role": "subject"}, KEYS_PUBLICATION_AT, [keys_program_source, target], [source_evidence("Keys and Gates Research Publication", keys_essay_path, KEYS_PUBLICATION_AT)])
        relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "INSTITUTION_PUBLISHES_PUBLICATION", institution, keys_publication, {}, KEYS_PUBLICATION_AT, [keys_program_source, keys_publication], [source_evidence("Keys and Gates Research Publication", keys_essay_path, KEYS_PUBLICATION_AT)])
    relation_number += 1
    for target in ["6529NM-CA-2026-003", magnum_org, magnum_project, *magnum_artist_ids, *magnum_works]:
        add_relation(f"6529NM-REL-{relation_number:04d}", "PUBLICATION_INTERPRETS_ENTITY", magnum_publication, target, {"role": "subject"}, MAGNUM_PUBLICATION_AT, ["6529NM-PG-2026-001", target], [source_evidence("Conflict at Its Edges Research Publication", magnum_essay_path, MAGNUM_PUBLICATION_AT)])
        relation_number += 1
    add_relation(f"6529NM-REL-{relation_number:04d}", "INSTITUTION_PUBLISHES_PUBLICATION", institution, magnum_publication, {}, MAGNUM_PUBLICATION_AT, ["6529NM-PG-2026-001", magnum_publication], [source_evidence("Conflict at Its Edges Research Publication", magnum_essay_path, MAGNUM_PUBLICATION_AT)])
    relation_number += 1
    for source, target, context, refs, observed, publication_context in [(casey_work_ids_by_object[casey_object_ids[0]], media_retained, "preservation", ["6529NM-ACC-2026-001"], CASEY_AT, None), (casey_work_ids_by_object[casey_object_ids[0]], media_token, "source", ["6529NM.2026.001.01"], CASEY_AT, None), (magnum_work_ids_by_candidate[first_magnum_candidate], media_wave, "source", ["6529NM-PG-2026-001"], PROPOSAL_AT, "6529NM-CA-2026-003"), ("6529NM-CA-2026-003", media_derivative, "documentation", ["6529NM-PG-2026-001", "6529NM-CA-2026-003"], PROPOSAL_AT, "6529NM-CA-2026-003")]:
        qualifier = {"media_context": context}
        if publication_context is not None:
            qualifier["publication_context_entity_id"] = publication_context
        add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", source, target, qualifier, observed, refs, [source_evidence("Typed media relation", refs[0], observed)])
        relation_number += 1
    for index, work_id in enumerate(casey_work_ids):
        object_id = casey_objects[index]["record_id"]
        rights_id = casey_media_corrections[object_id]["rights_record_id"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", work_id, casey_media_ids_by_object[object_id], {"media_context": "primary", "display_order": 2}, CASEY_MEDIA_AT, [object_id, rights_id, "6529NM.2026.001.VO-01", CASEY_MEDIA_AMENDMENT_ID], [source_evidence("Append-only Casey live presentation relation correction", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT)])
        relation_number += 1
    for index, work_id in enumerate(keys_work_ids):
        outcome_id = outcomes[index]["record_id"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", work_id, keys_media_ids_by_outcome[outcome_id], {"media_context": "documentation"}, KEYS_AT, [outcome_id], [source_evidence("Keys and Gates Work presentation-record relation", outcome_id, KEYS_AT)])
        relation_number += 1
    for candidate_id in magnum_work_source_ids[1:]:
        work_id = magnum_work_ids_by_candidate[candidate_id]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", work_id, magnum_media_ids_by_candidate[candidate_id], {"media_context": "source", "publication_context_entity_id": "6529NM-CA-2026-003"}, PROPOSAL_AT, [candidate_id, "6529NM-CA-2026-003"], [source_evidence("Historical public Wave proposal media relation", "records/proposed-gifts/6529NM-PG-2026-001/wave-storm.json", PROPOSAL_AT)])
        relation_number += 1
    for index, work_id in enumerate(casey_work_ids):
        object_id = casey_objects[index]["record_id"]
        rights_id = casey_media_corrections[object_id]["rights_record_id"]
        add_relation(f"6529NM-REL-{relation_number:04d}", "ENTITY_HAS_MEDIA", work_id, casey_still_media_ids_by_object[object_id], {"media_context": "primary", "display_order": 1}, CASEY_MEDIA_AT, [object_id, rights_id, "6529NM.2026.001.VO-01", CASEY_MEDIA_AMENDMENT_ID], [source_evidence("Append-only Casey primary still relation", CASEY_MEDIA_AMENDMENT_ID, CASEY_MEDIA_AT)])
        relation_number += 1
    standards_essay = fixed_id("RESEARCH_PUBLICATION", STANDARDS_ESSAY_SLUG)
    standards_essay_subjects = [collection, "6529NM-W-0024", "6529NM-W-0001", "6529NM-ART-0017", casey_artist, magnum_org]
    standards_essay_evidence = [evidence("Published essay", STANDARDS_ESSAY_PATH, STANDARDS_ESSAY_REVISED_AT, "E")]
    add_entity(standards_essay, "RESEARCH_PUBLICATION", STANDARDS_ESSAY_TITLE, STANDARDS_ESSAY_SLUG, f"/museum/network/research/{STANDARDS_ESSAY_SLUG}", STANDARDS_ESSAY_REVISED_AT, {
        "profile_type": "RESEARCH_PUBLICATION", "publication_kind": "collection_essay", "title": STANDARDS_ESSAY_TITLE, "publication_date": "2026-11-29", "version": "1.1.0",
        "author_entity_ids": [institution], "subject_entity_ids": standards_essay_subjects,
        "publication_document_uri": github_uri(STANDARDS_ESSAY_PATH), "evidence_refs": standards_essay_evidence,
    }, standards_essay_subjects, standards_essay_evidence)
    salgado_public_entities.add_records(
        sys.modules[__name__], records, relation_indexes, used_relation_keys,
        identity_inventory,
        review_arguments={
            "reviewed": reviewed,
            "reviewer_id": reviewer_id,
            "reviewed_at": reviewed_at,
            "reviewed_commit": reviewed_commit,
            "reviewed_manifest_sha256": reviewed_manifest_sha256,
            "reviewed_manifest_keccak": reviewed_manifest_keccak,
        } if review_salgado else None,
    )
    # The Assembly Collection modules run here, in ASSEMBLY_MODULES order.
    this_module = sys.modules[__name__]
    global_review_arguments = {
        "reviewed": reviewed,
        "reviewer_id": reviewer_id,
        "reviewed_at": reviewed_at,
        "reviewed_commit": reviewed_commit,
        "reviewed_manifest_sha256": reviewed_manifest_sha256,
        "reviewed_manifest_keccak": reviewed_manifest_keccak,
    }

    def add_assembly_b02() -> None:
        # Assembly Collection (6529NM.2026.007) artist batch B02: AGENT and ARTIST
        # authorities for seven photographers, bound through the identity inventory.
        # They form their own review scope, so earlier review bindings stay intact.
        b02_review = assembly_b02_review_arguments or {"reviewed": False, "reviewer_id": None}

        def finish_b02(payload: dict[str, Any], relative: str) -> dict[str, Any]:
            return finalize(
                payload,
                relative,
                b02_review.get("reviewed", False),
                b02_review.get("reviewer_id"),
                reviewed_at=b02_review.get("reviewed_at"),
                reviewed_commit=b02_review.get("reviewed_commit"),
                reviewed_manifest_sha256=b02_review.get("reviewed_manifest_sha256"),
                reviewed_manifest_keccak=b02_review.get("reviewed_manifest_keccak"),
            )

        assembly_artists_b02.add_records(sys.modules[__name__], records, identity_indexes, finish_b02, b02_review.get("reviewed", False))

    def add_assembly_artist_batches() -> None:
        # Assembly artist records, new and amended, form their own review scope:
        # they stay review-pending until reviewed, and every earlier record keeps
        # its existing review binding.
        assembly_args = assembly_review_arguments or {"reviewed": False, "reviewer_id": None}

        def finish_assembly(payload: dict[str, Any], relative: str) -> dict[str, Any]:
            return finalize(payload, relative, **assembly_args)

        def add_assembly_entity(*args: Any, **kwargs: Any) -> str:
            relative, payload = entity(*args, reviewed=bool(assembly_args.get("reviewed")), **kwargs)
            if relative in records:
                raise ValueError(f"duplicate generated entity record {relative}")
            records[relative] = finish_assembly(payload, relative)
            return payload["entity_id"]

        for assembly_batch in ASSEMBLY_ARTIST_BATCHES:
            lot = assembly_batch["lot"]
            constructor_id = assembly_batch["constructor_id"]
            constructed_at = assembly_batch["constructed_at"]
            for spec in assembly_batch["artists"]:
                source_key = f"{lot}:artist:{spec['key']}"
                agent_id = fixed_id("AGENT", source_key)
                artist_id = fixed_id("ARTIST", source_key)
                if (agent_id, artist_id) != (spec["agent_id"], spec["artist_id"]):
                    raise ValueError(f"assembly artist {spec['key']!r} IDs disagree with the identity inventory")
                study_evidence = evidence(assembly_study_evidence_label(spec, constructed_at, assembly_batch["batch"]), spec["study"], constructed_at, "E")
                authority_refs = unique_evidence([assembly_evidence(item) for item in spec["authority_sources"]])
                practice_refs = unique_evidence(
                    [study_evidence],
                    [assembly_evidence(item) for item in spec["practice_sources"]],
                    [assembly_evidence(item) for item in spec.get("holdings", [])],
                )
                add_assembly_entity(agent_id, "AGENT", spec["name"], None, None, constructed_at, {
                    "profile_type": "AGENT",
                    "agent_kind": spec["agent_kind"],
                    "authority": {"authority_status": spec["authority_status"], "authority_record_ids": [], "evidence_refs": authority_refs},
                    "name_variants": assembly_name_variants(spec["name_variants"]),
                    "role_contexts": spec["role_contexts"],
                }, [lot], authority_refs)
                artist_refs = unique_evidence([study_evidence], authority_refs)
                add_assembly_entity(artist_id, "ARTIST", spec["name"], slug_inventory[artist_id]["public_slug"], slug_inventory[artist_id]["canonical_route"], constructed_at, {
                    "profile_type": "ARTIST",
                    "authority": {"authority_status": spec["authority_status"], "authority_record_ids": [agent_id], "evidence_refs": artist_refs},
                    "practice": {"summary": spec["summary"], "areas": spec["areas"], "evidence_refs": practice_refs},
                    "name_variants": assembly_name_variants(spec["name_variants"]),
                }, [agent_id, lot], artist_refs)
            for entity_id, amendment in sorted(assembly_batch.get("amendments", {}).items()):
                relative = f"records/entities/{entity_id}.json"
                if relative not in records:
                    raise ValueError(f"assembly amendment target {entity_id} is not generated")
                payload = json.loads(json.dumps(records[relative]["payload"]))
                payload["record_version"] = amendment["record_version"]
                payload["constructor"] = {"id": constructor_id, "role": "constructor", "observed_at": constructed_at}
                for field in ("created_at", "observed_at", "effective_at"):
                    payload[field] = constructed_at
                payload["status_observation"]["observed_at"] = constructed_at
                profile = payload["profile"]
                added_refs = [assembly_evidence(item) for item in amendment["authority_sources"]]
                if "study" in amendment:
                    added_refs.insert(0, evidence(assembly_study_evidence_label(amendment, constructed_at, assembly_batch["batch"]), amendment["study"], constructed_at, "E"))
                if "authority_status" in amendment:
                    profile["authority"]["authority_status"] = amendment["authority_status"]
                profile["authority"]["evidence_refs"] = unique_evidence(profile["authority"]["evidence_refs"], added_refs)
                if "summary" in amendment:
                    practice_refs = [added_refs[0], *(assembly_evidence(item) for item in amendment["practice_sources"])]
                    profile["practice"] = {
                        "summary": amendment["summary"],
                        "areas": amendment["areas"],
                        "evidence_refs": unique_evidence(profile["practice"]["evidence_refs"], practice_refs),
                    }
                if "role_contexts" in amendment:
                    profile["role_contexts"] = list(amendment["role_contexts"])
                if "add_role_contexts" in amendment:
                    profile["role_contexts"] = list(dict.fromkeys([*profile["role_contexts"], *amendment["add_role_contexts"]]))
                relabels = amendment.get("relabel_evidence", {})
                if relabels:
                    def relabel(value: Any) -> Any:
                        if isinstance(value, dict):
                            updated = {key: relabel(child) for key, child in value.items()}
                            if "evidence_class" in updated and updated.get("label") in relabels:
                                updated["label"] = relabels[updated["label"]]
                            return updated
                        if isinstance(value, list):
                            return [relabel(child) for child in value]
                        return value
                    payload = relabel(payload)
                    profile = payload["profile"]
                profile["name_variants"] = [*profile["name_variants"], *assembly_name_variants(amendment.get("add_name_variants", []))]
                payload["references"] = sorted({*payload["references"], *amendment["add_source_record_ids"]})
                payload["source_record_ids"] = sorted({*payload["source_record_ids"], *amendment["add_source_record_ids"]})
                payload["evidence_refs"] = unique_evidence(payload["evidence_refs"], added_refs)
                amended_status = "published" if assembly_args.get("reviewed") else "review_pending"
                payload["entity_status"] = amended_status
                payload["status_observation"]["status_label"] = amended_status
                payload["reviewer"] = None
                payload["record_status"] = "review_pending"
                payload["review_status"] = "pending_independent_review"
                records[relative] = finish_assembly(payload, relative)

    def add_assembly_module(module: Any) -> None:
        if module is assembly_artists:
            add_assembly_artist_batches()
        elif module is assembly_artists_b02:
            add_assembly_b02()
        elif module in INDEPENDENT_ADDITIONS:
            module.add_records(
                this_module, records, identity_inventory,
                review_arguments=global_review_arguments if module.__name__ in reviewed_additions else None,
            )
        elif module is assembly_artists_b05:
            # Assembly artist batch B05 is an independently constructed addition. It
            # stays review-pending unless its own exact-candidate review is supplied.
            module.add_records(
                this_module, records, relation_indexes, used_relation_keys, identity_inventory,
                review_arguments=global_review_arguments if review_assembly_b05 else None,
            )
        elif module in SCOPED_EXTENSIONS:
            module.add_records(
                this_module, records, relation_indexes, used_relation_keys,
                identity_inventory, (scoped_review_arguments or {}).get(module.ACTOR),
            )
        elif module is assembly_media_public_entities:
            # Display media for every Work; it amends each Work's media list.
            module.add_records(this_module, records, relation_indexes, used_relation_keys)
        else:
            # B10, O3, O4 and the curatorial module: independently constructed,
            # review-pending additions. The curatorial module comes last because
            # it joins the Works to series, platforms and the Curated Acquisition.
            module.add_records(this_module, records, relation_indexes, used_relation_keys, identity_inventory)

    def dedupe_shared_evidence(value: Any) -> Any:
        """Each object batch cites the lot's certificate; keep one citation per source."""
        if isinstance(value, dict):
            return {key: dedupe_shared_evidence(child) for key, child in value.items()}
        if isinstance(value, list) and value and all(isinstance(item, dict) and "uri" in item and "evidence_class" in item for item in value):
            best: dict[tuple[str, str], dict[str, Any]] = {}
            order: list[tuple[str, str]] = []
            for item in value:
                key = (item["uri"], item["evidence_class"])
                if key not in best:
                    order.append(key)
                    best[key] = item
                elif ("sha256" in item, len(item.get("label", ""))) > ("sha256" in best[key], len(best[key].get("label", ""))):
                    best[key] = item
            return [best[key] for key in order]
        if isinstance(value, list):
            return [dedupe_shared_evidence(child) for child in value]
        return value

    def share_assembly_lot_records() -> None:
        object_modules = [module for module in ASSEMBLY_MODULES if module.__name__.startswith("assembly_objects_")]
        shared_at = max(module.CONSTRUCTED_AT for module in object_modules)
        for entity_id in ASSEMBLY_SHARED_RECORD_IDS:
            relative = f"records/entities/{entity_id}.json"
            if relative not in records:
                continue
            payload = dedupe_shared_evidence(json.loads(json.dumps(records[relative]["payload"])))
            payload["constructor"] = {"id": ASSEMBLY_SHARED_CONSTRUCTOR_ID, "role": "constructor", "observed_at": shared_at}
            for field in ("created_at", "observed_at", "effective_at"):
                payload[field] = shared_at
            payload["status_observation"]["observed_at"] = shared_at
            payload["status_observation"]["status_label"] = "review_pending"
            payload["entity_status"] = "review_pending"
            payload["reviewer"] = None
            payload["record_status"] = "review_pending"
            payload["review_status"] = "pending_independent_review"
            records[relative] = finalize(payload, relative, False, None)

    shared = False
    for module in ASSEMBLY_MODULES:
        if not shared and module in (assembly_media_public_entities, assembly_curatorial_007):
            share_assembly_lot_records()
            shared = True
        add_assembly_module(module)
    if not shared:
        share_assembly_lot_records()
    apply_assembly_authority_rule(records)
    generated_entities = [record["payload"] for relative, record in records.items() if relative.startswith("records/entities/")]
    actual_entity_types = {payload["entity_type"] for payload in generated_entities}
    if actual_entity_types != set(IDENTITY_BINDING_ENTITY_TYPES):
        raise ValueError(
            "public entity type inventory mismatch: "
            f"missing={sorted(set(IDENTITY_BINDING_ENTITY_TYPES) - actual_entity_types)}, "
            f"undeclared={sorted(actual_entity_types - set(IDENTITY_BINDING_ENTITY_TYPES))}"
        )
    for binding_type in IDENTITY_BINDING_ENTITY_TYPES:
        actual_ids = {payload["entity_id"] for payload in generated_entities if payload.get("entity_type") == binding_type}
        expected_ids = set(identity_indexes[binding_type].values())
        if actual_ids != expected_ids:
            raise ValueError(f"{binding_type} identity inventory mismatch: missing={sorted(expected_ids - actual_ids)}, unused={sorted(actual_ids - expected_ids)}")
    actual_observation_ids = {
        observation["observation_id"]
        for payload in generated_entities
        if payload.get("entity_type") == "WORK"
        for observation in payload.get("profile", {}).get("lifecycle_observations", [])
        if isinstance(observation, dict) and isinstance(observation.get("observation_id"), str)
    }
    expected_observation_ids = set(identity_indexes["WORK_LIFECYCLE_OBSERVATION"].values())
    if actual_observation_ids != expected_observation_ids:
        raise ValueError(f"WORK_LIFECYCLE_OBSERVATION identity inventory mismatch: missing={sorted(expected_observation_ids - actual_observation_ids)}, unused={sorted(actual_observation_ids - expected_observation_ids)}")
    for obj in proposal["objects"]:
        media_relative = f"records/entities/{magnum_media_ids_by_candidate[obj['candidate_object_id']]}.json"
        media_record = records[media_relative]
        media_payload = media_record["payload"]
        media_payload["preferred_label"] = f"{obj['title']} downstream-accession-reviewed historical proposal image"
        media = media_payload["profile"]["media"]
        media["source_observation"]["status"] = "mutable_external"
        wave_rights_evidence = [source_evidence("Signed-drop API rights-context readback", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT)]
        wave_source_evidence = [
            source_evidence("Historical Wave presentation locator observation", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT),
            source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT),
            source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT),
        ]
        media["rights"]["evidence_refs"] = wave_rights_evidence
        media["source_observation"]["evidence_refs"] = wave_source_evidence
        if obj["candidate_object_id"] == "6529NM-PG-2026-001.OBJ-003":
            media["accessibility_evidence_refs"] = [
                source_evidence("Museum direct visual observation recorded in the media-description amendment", MEDIA_DESCRIPTION_AMENDMENT_ID, DIRECT_VISUAL_AT)
            ]
        else:
            media["accessibility_evidence_refs"] = [source_evidence("Historical Wave presentation accessibility source", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT)]
        records[media_relative] = finish(media_payload, media_relative)

    # The proposal cover is an independently authored historical graphic. Its
    # CC0 basis is the Wave part-1 rights declaration plus retained repository
    # bytes; the acquisition is context, never license evidence.
    cover_relative = f"records/entities/{media_derivative}.json"
    cover_record = records[cover_relative]
    cover_media = cover_record["payload"]["profile"]["media"]
    cover_media["accessibility_text"] = cover_accessibility_text
    cover_media["rights"]["evidence_refs"] = [source_evidence("Wave part-1 rights declaration", WAVE_PUBLICATION_OBSERVATION_ID, WINNER_AT)]
    cover_media["source_observation"]["evidence_refs"] = [source_evidence("Retrieved Museum-authored cover bytes", "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", GENERATED_AT)]
    cover_media["accessibility_evidence_refs"] = [source_evidence("Retrieved Museum-authored cover bytes for accessibility", "records/proposed-gifts/6529NM-PG-2026-001/public/media/conflict-at-its-edges-cover.png", GENERATED_AT)]
    cover_media["source_record_ids"] = ["6529NM-PG-2026-001", WAVE_PUBLICATION_OBSERVATION_ID]
    records[cover_relative] = finish(cover_record["payload"], cover_relative)

    # The accession package contains finalized Ethereum verification for all
    # five Magnum objects. Keep mint, custody, and accession as distinct facts.
    for work_id in magnum_works:
        relative = f"records/entities/{work_id}.json"
        record = records[relative]
        record["payload"]["profile"]["mint_fact"] = fact(
            "verified",
            MAGNUM_CHAIN_AT,
            ["6529NM-PG-2026-001"],
            "Finalized Ethereum chain evidence verifies the existing ERC-721 token manifestation independently of title, custody, rights, and accession.",
            evidence_refs=[evidence("Finalized Ethereum custody and token observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A")],
        )
        records[relative] = finish(record["payload"], relative)

    # Keep the acquisition-level mint fact aligned with the same independent
    # chain evidence while retaining all Museum acquisition gates separately.
    ca3_relative = "records/entities/6529NM-CA-2026-003.json"
    ca3_record = records[ca3_relative]
    ca3_record["payload"]["profile"]["independent_acquisition_facts"]["mint"] = fact(
        "verified",
        MAGNUM_CHAIN_AT,
        ["6529NM-PG-2026-001"],
        "Finalized Ethereum chain evidence verifies the existing ERC-721 token manifestations independently of title, custody, rights, and accession.",
        evidence_refs=[evidence("Finalized Ethereum custody and token observation", MAGNUM_CUSTODY_EVIDENCE_PATH, MAGNUM_CHAIN_AT, "A")],
    )
    ca3_record["payload"]["profile"]["public_credit"] = "Gift of punk6529"
    ca3_record["payload"]["evidence_refs"].extend(
        [
            source_evidence("Completed accession status", MAGNUM_ACCESSION_STATUS_PATH, GENERATED_AT),
            source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT),
            source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT),
        ]
    )
    ca3_record["payload"]["profile"]["evidence_refs"].extend(
        [
            source_evidence("Completed accession status", MAGNUM_ACCESSION_STATUS_PATH, GENERATED_AT),
            source_evidence("Contextual public presentation authority", MAGNUM_PRESENTATION_AUTHORITY_PATH, GENERATED_AT),
            source_evidence("Accession-media source continuity amendment", MAGNUM_MEDIA_CONTINUITY_PATH, MAGNUM_MEDIA_CONTINUITY_AT),
        ]
    )
    records[ca3_relative] = finish(ca3_record["payload"], ca3_relative)
    # Sourced public-collection holdings amend existing ARTIST records in their
    # own review scope, leaving every earlier review binding unchanged.
    artist_public_collections.add_records(sys.modules[__name__], records, public_collections_review_arguments)
    # Art Blocks project facts amend the Art Blocks Works and their series in a
    # review scope of their own, after every other step has built them.
    art_blocks_project_facts.add_records(
        sys.modules[__name__], records, (scoped_review_arguments or {}).get(art_blocks_project_facts.ACTOR)
    )
    # The day each acquisition entered the Collection, and the restamp of the
    # retitled records, form one more review scope, after every Curated
    # Acquisition is built.
    acquisition_titles_and_entry_dates.add_records(
        sys.modules[__name__], records, (scoped_review_arguments or {}).get(acquisition_titles_and_entry_dates.ACTOR)
    )

    if used_relation_keys != set(relation_indexes):
        raise ValueError(f"relation identity inventory mismatch: missing={sorted(set(relation_indexes) - used_relation_keys)}, unused={sorted(used_relation_keys - set(relation_indexes))}")
    verify_evidence_paths(records)
    return records


def generated_directory_issues(
    records: dict[str, dict[str, Any]],
    entities_dir: Path = ENTITIES_DIR,
    relations_dir: Path = RELATIONS_DIR,
) -> tuple[list[str], list[str]]:
    """Classify exact-inventory mismatches for generator-owned JSON directories.

    The migration is intentionally append-only with respect to source records,
    but the generated projection itself must not retain retired entity or
    relation files. This helper compares the expected flat/generated paths to
    every JSON file below the two generator-owned directories. It never removes
    anything. The first result is unexpected stale JSON (write-fatal); the
    second is missing expected JSON (check-fatal but write-repairable).
    """

    def actual_paths(directory: Path, prefix: str) -> set[str]:
        if not directory.is_dir():
            return set()
        return {
            f"{prefix}/{path.relative_to(directory).as_posix()}"
            for path in directory.rglob("*.json")
            if path.is_file()
        }

    expected_entities = {relative for relative in records if relative.startswith("records/entities/")}
    expected_relations = {relative for relative in records if relative.startswith("records/relations/")}
    actual_entities = actual_paths(entities_dir, "records/entities")
    actual_relations = actual_paths(relations_dir, "records/relations")
    unexpected: list[str] = []
    missing: list[str] = []
    for relative in sorted(actual_entities - expected_entities):
        unexpected.append(f"unexpected generated JSON: {relative}")
    for relative in sorted(expected_entities - actual_entities):
        missing.append(f"missing generated JSON: {relative}")
    for relative in sorted(actual_relations - expected_relations):
        unexpected.append(f"unexpected generated JSON: {relative}")
    for relative in sorted(expected_relations - actual_relations):
        missing.append(f"missing generated JSON: {relative}")
    return unexpected, missing


def infer_existing_review_arguments(
    records: dict[str, dict[str, Any]],
    *,
    root: Path = ROOT,
) -> dict[str, Any]:
    """Derive one internally consistent generator mode from committed records.

    This is a deterministic replay aid, not an approval mechanism. Independent
    review authority remains enforced by the A-to-B catalog transition.
    """

    pending_paths: list[str] = []
    reviewed_bindings: list[tuple[str, str, str, str, str]] = []
    reviewed_additions: set[str] = set()
    skipped_addition_ids: set[str] = set()
    for addition in INDEPENDENT_ADDITIONS:
        states = {
            load_json(root / relative)["payload"].get("record_status")
            for relative in records
            if Path(relative).stem in addition.CONSTRUCTED_RECORD_IDS and (root / relative).is_file()
        }
        if len(states) > 1:
            raise ValueError(f"existing {addition.__name__} projections mix pending and reviewed states")
        if states == {"reviewed"}:
            reviewed_additions.add(addition.__name__)
        else:
            skipped_addition_ids.update(addition.CONSTRUCTED_RECORD_IDS)
    assembly_b05_states = {
        load_json(root / relative)["payload"]["record_status"]
        for relative in records
        if Path(relative).stem in assembly_artists_b05.CONSTRUCTED_RECORD_IDS
        and (root / relative).is_file()
    }
    if len(assembly_b05_states) > 1:
        raise ValueError("existing Assembly B05 projections mix pending and reviewed states")
    review_assembly_b05 = assembly_b05_states == {"reviewed"}
    salgado_states = {
        load_json(root / relative)["payload"]["record_status"]
        for relative in records
        if Path(relative).stem in salgado_public_entities.CONSTRUCTED_RECORD_IDS
        and (root / relative).is_file()
    }
    if len(salgado_states) > 1:
        raise ValueError("existing Salgado projections mix pending and reviewed states")
    review_salgado = salgado_states == {"reviewed"}
    for relative in sorted(records):
        # An independent addition keeps its own pending state while the
        # earlier published graph keeps its review binding. Assembly B05 is an
        # independently constructed addition too; its pending projection never
        # joins or promotes the earlier graph's review binding.
        if Path(relative).stem in skipped_addition_ids:
            continue
        if not review_assembly_b05 and Path(relative).stem in assembly_artists_b05.CONSTRUCTED_RECORD_IDS:
            continue
        # Salgado is an independently constructed addition. Its current
        # projection remains pending while the earlier published graph keeps
        # its original review binding; replay never promotes that addition.
        if not review_salgado and Path(relative).stem in salgado_public_entities.CONSTRUCTED_RECORD_IDS:
            continue
        source = root / relative
        if not source.is_file():
            continue
        try:
            record = load_json(source)
        except (OSError, UnicodeError, json.JSONDecodeError, DuplicateJsonKeyError) as exc:
            raise ValueError(f"cannot read existing generated record {relative}: {exc}") from exc
        payload = record.get("payload") if isinstance(record, dict) else None
        if not isinstance(payload, dict):
            raise ValueError(f"existing generated record has no payload: {relative}")
        # Lot 6529NM.2026.007 (The Assembly Collection) projections are built by
        # the modules in ASSEMBLY_MODULES after the earlier graph. They stay review
        # pending; replay never promotes them with the earlier review.
        if payload.get("record_status") == "review_pending" and is_assembly_record(payload):
            continue
        record_status = payload.get("record_status")
        review_status = payload.get("review_status")
        reviewer = payload.get("reviewer")
        if (
            record_status == "review_pending"
            and review_status in {"pending_independent_review", "review_pending"}
            and reviewer is None
        ):
            pending_paths.append(relative)
            continue
        if record_status != "reviewed" or review_status != "reviewed" or not isinstance(reviewer, dict):
            raise ValueError(f"existing generated record has an unsupported review state: {relative}")
        required = {
            "id",
            "role",
            "reviewed_at",
            "reviewed_commit",
            "reviewed_manifest_sha256",
            "reviewed_manifest_keccak",
            "reviewer_ids",
            "outcome",
        }
        if set(reviewer) != required or reviewer.get("role") != "reviewer" or reviewer.get("outcome") != "approved":
            raise ValueError(f"existing generated record has incomplete reviewer metadata: {relative}")
        reviewer_id = reviewer.get("id")
        reviewer_ids = reviewer.get("reviewer_ids")
        if reviewer_ids != [reviewer_id] or not isinstance(reviewer_id, str) or not reviewer_id:
            raise ValueError(f"existing generated record has an unsupported reviewer panel: {relative}")
        binding = (
            reviewer_id,
            reviewer.get("reviewed_at"),
            reviewer.get("reviewed_commit"),
            reviewer.get("reviewed_manifest_sha256"),
            reviewer.get("reviewed_manifest_keccak"),
        )
        if not all(isinstance(value, str) for value in binding):
            raise ValueError(f"existing generated record has non-string reviewer metadata: {relative}")
        if (
            not re.fullmatch(r"[0-9a-f]{40}", binding[2])
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", binding[3])
            or not re.fullmatch(r"0x[0-9a-f]{64}", binding[4])
        ):
            raise ValueError(f"existing generated record has invalid reviewer commitments: {relative}")
        try:
            review_time = datetime.datetime.fromisoformat(binding[1].replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"existing generated record has an invalid review time: {relative}") from exc
        if review_time.tzinfo is None:
            raise ValueError(f"existing generated record has a review time without an offset: {relative}")
        created_at_value = payload.get("created_at")
        if not isinstance(created_at_value, str):
            raise ValueError(f"existing generated record has no construction time: {relative}")
        try:
            created_at = datetime.datetime.fromisoformat(created_at_value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"existing generated record has an invalid construction time: {relative}") from exc
        if created_at.tzinfo is None or review_time <= created_at:
            raise ValueError(f"existing generated record has a review time at or before construction: {relative}")
        reviewed_bindings.append(binding)

    if pending_paths and reviewed_bindings:
        raise ValueError("existing generated records mix pending and reviewed states")
    if not reviewed_bindings:
        return {"reviewed": False, "reviewer_id": None}
    if len(set(reviewed_bindings)) != 1:
        raise ValueError("existing reviewed records do not share one review binding")
    reviewer_id, reviewed_at, reviewed_commit, reviewed_manifest_sha256, reviewed_manifest_keccak = reviewed_bindings[0]
    return {
        "reviewed": True,
        "reviewer_id": reviewer_id,
        "reviewed_at": reviewed_at,
        "reviewed_commit": reviewed_commit,
        "reviewed_manifest_sha256": reviewed_manifest_sha256,
        "reviewed_manifest_keccak": reviewed_manifest_keccak,
        **({"reviewed_additions": frozenset(reviewed_additions)} if reviewed_additions else {}),
        **({"review_assembly_b05": True} if review_assembly_b05 else {}),
        **({"review_salgado": True} if review_salgado else {}),
    }


def infer_scoped_review_arguments(records: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Replay the committed review state of the base graph and of each scope."""

    remaining = dict(records)
    amended_scope = {
        relative: record
        for relative, record in remaining.items()
        if record["payload"]["constructor"]["id"] == artist_public_collections.ACTOR
    }
    for relative in amended_scope:
        remaining.pop(relative)
    # Assembly batch B02 is its own review scope (scripts/assembly_artists_b02.py).
    b02_scope = {
        relative: record
        for relative, record in remaining.items()
        if record["payload"]["constructor"]["id"] == assembly_artists_b02.ACTOR
    }
    for relative in b02_scope:
        remaining.pop(relative)
    # The batches in scripts/assembly_artists/ share one review scope.
    assembly_actors = {batch["constructor_id"] for batch in ASSEMBLY_ARTIST_BATCHES}
    assembly_scope = {
        relative: record
        for relative, record in remaining.items()
        if record["payload"]["constructor"]["id"] in assembly_actors
    }
    for relative in assembly_scope:
        remaining.pop(relative)
    scoped: dict[str, dict[str, Any]] = {}
    for extension in scoped_extension_modules():
        scope = {
            relative: record
            for relative, record in remaining.items()
            if record["payload"]["constructor"]["id"] == extension.ACTOR
        }
        for relative in scope:
            remaining.pop(relative)
        scoped[extension.ACTOR] = infer_existing_review_arguments(scope)
    arguments = infer_existing_review_arguments(remaining)
    arguments["public_collections_review_arguments"] = infer_existing_review_arguments(amended_scope)
    arguments["assembly_b02_review_arguments"] = infer_existing_review_arguments(b02_scope)
    arguments["assembly_review_arguments"] = infer_existing_review_arguments(assembly_scope)
    arguments["scoped_review_arguments"] = scoped
    return arguments


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify generated bytes without writing")
    parser.add_argument("--reviewed", action="store_true", help="emit independently reviewed status")
    parser.add_argument(
        "--review-addition",
        action="append",
        default=[],
        choices=[addition.__name__ for addition in INDEPENDENT_ADDITIONS],
        help="include this independent addition in the exact candidate review (repeatable; requires --reviewed)",
    )
    parser.add_argument("--review-assembly-b05", action="store_true", help="include the Assembly B05 artist projections in this exact candidate review")
    parser.add_argument("--review-salgado", action="store_true", help="include the new Salgado projections in this exact candidate review")
    parser.add_argument("--reviewer-id", help="independent reviewer actor ID required with --reviewed")
    parser.add_argument("--reviewed-at", help="review completion time, after construction, required with --reviewed")
    parser.add_argument("--reviewed-commit", help="exact candidate A commit reviewed, required with --reviewed")
    parser.add_argument("--reviewed-manifest-sha256", help="candidate A manifest SHA-256, required with --reviewed")
    parser.add_argument("--reviewed-manifest-keccak", help="candidate A manifest Keccak-256, required with --reviewed")
    parser.add_argument(
        "--check-existing-review-state",
        action="store_true",
        help="with --check, replay the one consistent pending or reviewed state already committed",
    )
    parser.add_argument(
        "--preserve-existing-review-state",
        action="store_true",
        help="write mode: replay each committed review scope and refuse to change a reviewed record",
    )
    parser.add_argument(
        "--review-scope",
        help="with --reviewed and the review arguments: the ACTOR of one scoped extension to record as reviewed; "
        "every other scope and the base graph replay their committed review state unchanged",
    )
    args = parser.parse_args(argv)
    if args.review_addition and not args.reviewed:
        parser.error("--review-addition requires --reviewed and an independent exact-candidate review")
    if args.review_assembly_b05 and not args.reviewed:
        parser.error("--review-assembly-b05 requires --reviewed and an independent exact-candidate review")
    if args.review_salgado and not args.reviewed:
        parser.error("--review-salgado requires --reviewed and an independent exact-candidate review")
    explicit_review_arguments = any(
        value is not None
        for value in (
            args.reviewer_id,
            args.reviewed_at,
            args.reviewed_commit,
            args.reviewed_manifest_sha256,
            args.reviewed_manifest_keccak,
        )
    )
    if args.check_existing_review_state and (not args.check or args.reviewed or args.review_addition or args.review_assembly_b05 or args.review_salgado or explicit_review_arguments):
        parser.error("--check-existing-review-state requires --check and cannot be combined with explicit review arguments")
    generation_arguments: dict[str, Any] = {
        "reviewed": args.reviewed,
        "reviewer_id": args.reviewer_id,
        "reviewed_at": args.reviewed_at,
        "reviewed_commit": args.reviewed_commit,
        "reviewed_manifest_sha256": args.reviewed_manifest_sha256,
        "reviewed_manifest_keccak": args.reviewed_manifest_keccak,
        "reviewed_additions": frozenset(args.review_addition),
        "review_assembly_b05": args.review_assembly_b05,
        "review_salgado": args.review_salgado,
    }
    if args.preserve_existing_review_state and (args.check or args.reviewed or explicit_review_arguments):
        parser.error("--preserve-existing-review-state is a write mode and cannot be combined with --check or explicit review arguments")
    scope_actors = {extension.ACTOR for extension in scoped_extension_modules()}
    if args.review_scope is not None:
        if args.review_scope not in scope_actors:
            parser.error(f"--review-scope must name a scoped extension ACTOR: {sorted(scope_actors)}")
        if not args.reviewed or args.check_existing_review_state or args.preserve_existing_review_state:
            parser.error("--review-scope requires --reviewed and cannot be combined with the replay modes")
    if args.check_existing_review_state or args.preserve_existing_review_state or args.review_scope is not None:
        pending_records = build_records(False, None)
        try:
            replayed = infer_scoped_review_arguments(pending_records)
        except ValueError as exc:
            print(f"Public entity migration review-state replay refused: {exc}")
            return 1
        if args.review_scope is not None:
            replayed["scoped_review_arguments"][args.review_scope] = generation_arguments
        generation_arguments = replayed
    records = build_records(**generation_arguments)
    if args.preserve_existing_review_state or args.review_scope is not None:
        changed_reviewed = []
        for relative, record in sorted(records.items()):
            destination = ROOT / relative
            if not destination.is_file() or record["payload"].get("record_status") != "reviewed":
                continue
            if record["payload"]["constructor"]["id"] == args.review_scope:
                continue
            encoded = json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if destination.read_text(encoding="utf-8") != encoded:
                changed_reviewed.append(relative)
        if changed_reviewed:
            print("Public entity migration refused: a reviewed record would change under its existing review binding:")
            print("\n".join(f"- {path}" for path in changed_reviewed))
            return 1
    unexpected_inventory, missing_inventory = generated_directory_issues(records)
    inventory_issues = [*unexpected_inventory, *missing_inventory]
    # Missing expected outputs are repairable in write mode; stale unexpected
    # JSON is never removed or silently retained. --check remains strict on
    # both classes of inventory issue.
    mismatches: list[str] = list(inventory_issues if args.check else unexpected_inventory)
    if args.check:
        for relative, record in sorted(records.items()):
            destination = ROOT / relative
            encoded = json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            if not destination.is_file() or destination.read_text(encoding="utf-8") != encoded:
                mismatches.append(relative)
    else:
        if unexpected_inventory:
            print("Public entity migration refused: generated inventory mismatch:")
            print("\n".join(f"- {path}" for path in unexpected_inventory))
            print("Remove stale generated files explicitly, then rerun the migration.")
            return 1
        with tempfile.TemporaryDirectory(prefix=".public-entity-migration-", dir=ROOT) as staging_dir:
            staging_root = Path(staging_dir)
            for relative, record in sorted(records.items()):
                staged = staging_root / relative
                staged.parent.mkdir(parents=True, exist_ok=True)
                encoded = json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
                staged.write_text(encoded, encoding="utf-8", newline="\n")
            for relative in sorted(records):
                destination = ROOT / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                os.replace(staging_root / relative, destination)
    if mismatches:
        print("Public entity migration is stale:")
        print("\n".join(f"- {path}" for path in mismatches))
        return 1
    print(f"Public entity migration {'verified' if args.check else 'generated'}: {len(records)} records")
    return 0


if __name__ == "__main__":
    sys.exit(main())
