#!/usr/bin/env python3
"""Build the object, technical, rights and entry records for Assembly objects .011-.024 and .028-.044.

Inputs:

* ``scripts/assembly_objects_o2_catalogue.py``: catalogue titles, dates,
  media, labels and alt text;
* ``evidence/assembly-collection-objects-o2/summary.json``: chain, metadata,
  mint and media readings for the 31 tokens;
* ``evidence/assembly-collection-custody/summary.json`` and the lot records
  (gift acceptance authorization and accession certificate): delivery receipts
  and executed title bindings.

Outputs, per object ``NNN``:

* ``records/accessions/6529NM.2026.007/objects/6529NM.2026.007.NNN.json``
* ``records/accessions/6529NM.2026.007/technical/6529NM.2026.007.NNN.json``
* ``records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.NNN.json``
* ``records/accessions/6529NM.2026.007/public/6529NM.2026.007.NNN.md``

``--check`` verifies that every output is current without writing.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from canonical import canonicalize
from validate import keccak256
import assembly_objects_o2_catalogue as catalogue


ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/6529-Collections/6529networkmuseum"
LOT_ID = "6529NM.2026.007"
LOT_DIR = ROOT / "records" / "accessions" / LOT_ID
PROPOSAL_ID = "6529NM-PG-2026-004"
OBSERVATION_ID = "6529NM-WAVE-OBS-2026-11-29-004"
GAA_ID = f"{LOT_ID}.GAA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
EVIDENCE_DIR = ROOT / "evidence" / "assembly-collection-objects-o2"
CUSTODY_SUMMARY = ROOT / "evidence" / "assembly-collection-custody" / "summary.json"
CANONICALIZATION_ID = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
ZERO_HASH = "0x" + "0" * 64
SCHEMA_IDS = {
    "WORK_DESCRIPTION": "0x5bb3543c4c007f4396474b74ec81dd8bca13028b6d945020e4b48ff236b26a3c",
    "CONDITION_REPORT": "0x858704877558aaf0b797c652bf8620387145320c89bc6b31b997be9073b65e44",
    "RIGHTS_STATEMENT": "0xdfdea1c86219c12e182b4023d399be35bd5602461ef1dc727784c18d7742b967",
}
CONSTRUCTED_AT = "2026-11-29T14:30:00.000Z"
CONSTRUCTOR_ID = "claude-task:assembly-objects-o2-2026-11-29"
MUSEUM = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
FOUNDATION = "0x3b3ee1931dc30c1957379fac9aba94d1c48a5405"
QUANTUM = "0x46ac8540d698167fcbb9e846511beb8cf8af9bd8"
PRESENTATION_MANIFEST = f"{REPO}/blob/main/records/accessions/{LOT_ID}/public/presentation-manifest.json"
DISPLAY_RULE = f"{REPO}/blob/main/RIGHTS.md"
# Lifecycle times shared by the whole lot (the lot records and O3 use the same).
OFFERED_AT = "2026-11-04T22:01:14.933Z"
AUTHORIZED_AT = "2026-11-29T13:24:43.051Z"
ACCEPTED_AT = "2026-11-29T13:30:00.000Z"
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
SCHEDULE = [*range(11, 25), *range(28, 45)]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: JSON root must be an object")
    return value


def file_sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def blob(relative: str) -> str:
    return f"{REPO}/blob/main/{relative}"


def payload_sha(payload: dict[str, Any]) -> str:
    material = {key: value for key, value in payload.items() if key != "payload_sha256"}
    return "sha256:" + hashlib.sha256(canonicalize(material)).hexdigest()


def subject_hash(record_type: str, subject_id: str) -> str:
    return "0x" + keccak256(f"6529networkmuseum.subject.{record_type.lower()}.v1:{subject_id}".encode()).hex()


def unix_seconds(value: str) -> int:
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def seal(relative: str, payload: dict[str, Any]) -> bytes:
    payload["reviewer"] = None
    payload["record_status"] = "review_pending"
    payload["review_status"] = "pending_independent_review"
    payload["payload_sha256"] = payload_sha(payload)
    record_type = str(payload["record_type"])
    envelope = {
        "recordType": record_type,
        "subjectId": subject_hash(record_type, str(payload["subject_id"])),
        "contentHash": {"algorithm": 1, "digest": "0x" + keccak256(canonicalize(payload)).hex(), "canonicalizationId": CANONICALIZATION_ID},
        "uri": blob(relative),
        "schemaId": SCHEMA_IDS[record_type],
        "signatureScheme": ZERO_HASH,
        "signatureHash": {"algorithm": 2, "digest": ZERO_HASH, "canonicalizationId": CANONICALIZATION_ID},
        "effectiveAt": unix_seconds(str(payload["effective_at"])),
    }
    record = {"$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json", "envelope": envelope, "payload": payload}
    return (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def constructor() -> dict[str, str]:
    return {"id": CONSTRUCTOR_ID, "observed_at": CONSTRUCTED_AT, "role": "constructor"}


def short(address: str) -> str:
    return f"{address[:6]}…{address[-4:]}"


def long_date(value: str) -> str:
    moment = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return f"{moment.day} {MONTHS[moment.month - 1]} {moment.year}"


def pixels(media: dict[str, Any]) -> str:
    facts = media.get("image") or media.get("moving_image")
    return f"{facts['width']:,} × {facts['height']:,} pixels".replace(",", ",")


class Context:
    def __init__(self) -> None:
        self.evidence = load(EVIDENCE_DIR / "summary.json")
        self.evidence_sha = file_sha256(EVIDENCE_DIR / "summary.json")
        self.manifest_sha = file_sha256(EVIDENCE_DIR / "manifest.json")
        self.custody = load(CUSTODY_SUMMARY)
        self.custody_sha = file_sha256(CUSTODY_SUMMARY)
        self.certificate = load(LOT_DIR / "accession-certificate.json")["payload"]
        self.certificate_sha = file_sha256(LOT_DIR / "accession-certificate.json")
        self.gaa_sha = file_sha256(LOT_DIR / "gift-acceptance-authorization.json")
        self.id_map_works = {n: f"6529NM-W-{n + 99:04d}" for n in SCHEDULE}
        self.readings = {int(item["schedule_number"]): item for item in self.evidence["objects"]}
        self.receipts = {item["object_id"]: item for item in self.custody["objects"]}
        self.bindings = {item["object_id"]: item for item in self.certificate["title_bindings"]}
        if set(self.readings) != set(SCHEDULE) or set(catalogue.WORKS) != set(SCHEDULE):
            raise ValueError("evidence or catalogue does not cover exactly the 31 objects")

    def evidence_ref(self, label: str, evidence_class: str = "A") -> dict[str, Any]:
        return {
            "evidence_class": evidence_class,
            "label": label,
            "observed_at": self.evidence["observed_at"],
            "sha256": self.evidence_sha,
            "uri": blob("evidence/assembly-collection-objects-o2/summary.json"),
        }

    def custody_ref(self) -> dict[str, Any]:
        return {
            "evidence_class": "A",
            "label": "Delivery receipt and custody at one finalized block",
            "observed_at": self.custody["observed_at"],
            "sha256": self.custody_sha,
            "uri": blob("evidence/assembly-collection-custody/summary.json"),
        }

    def certificate_ref(self) -> dict[str, Any]:
        return {
            "evidence_class": "B",
            "label": "Accession certificate 6529NM-ACC-2026-007 with the executed title binding",
            "observed_at": ACCESSIONED_AT,
            "sha256": self.certificate_sha,
            "uri": blob(f"records/accessions/{LOT_ID}/accession-certificate.json"),
        }


def platform_terms(reading: dict[str, Any], evidence: dict[str, Any]) -> dict[str, str]:
    contract = evidence["contracts"][reading["contract"]]
    if reading["contract"] == FOUNDATION:
        return {
            "platform": "Foundation",
            "contract_kind": "proxy",
            "contract_text": (
                f"Foundation's shared ERC-721 contract {reading['contract']} (FND), an EIP-1967 proxy. Its implementation "
                f"{contract['eip1967_implementation']} ({contract['implementation_code_bytes']:,} bytes) can be replaced "
                f"through the proxy's upgradeTo function by the admin contract {contract['eip1967_admin']}, owned by "
                f"{contract['admin_owner']}."
            ),
            "creator_text": (
                f"tokenCreator({reading['token_id']}) returns {reading['token_creator']}, which also receives the "
                f"{reading['royalty_basis_points'] / 100:g}% royalty."
            ),
            "service_text": (
                "Foundation's site shows a closure notice dated 27 April 2026 (status 200, title \"Foundation is "
                "offline\", read 29 November 2026). The contract stays on Ethereum and the metadata and media stay "
                "on IPFS, independent of the site."
            ),
        }
    return {
        "platform": "Quantum Art",
        "contract_kind": "own_code",
        "contract_text": (
            f"Quantum Art's ERC-721 contract {reading['contract']} (QART), with its own code ({contract['runtime_code_bytes']:,} "
            f"bytes; no EIP-1967 proxy) and owner {contract['owner']}. The code contains the setBaseURI(string) selector, "
            "so the owner can repoint token URIs."
        ),
        "creator_text": (
            f"The token metadata names the artist and the artist address {reading['metadata']['artist_address']}; "
            f"royaltyInfo pays {reading['royalty_basis_points'] / 100:g}% to the platform address {reading['royalty_receiver']}."
        ),
        "service_text": (
            "Quantum Art's metadata links to https://quantum.art. The contract stays on Ethereum and the metadata "
            "and media stay on IPFS, independent of that site."
        ),
    }


def media_text(media: dict[str, Any]) -> str:
    if "image" in media:
        image = media["image"]
        parts = [
            f"{media['content_type']}, {image['width']:,} × {image['height']:,} pixels, {media['byte_length']:,} bytes, {image['mode']}",
            "embedded ICC profile" if image["icc_profile_embedded"] else "no embedded ICC profile",
        ]
        if image.get("exif_camera"):
            # EXIF gives make and model, and the model often repeats the make.
            words = str(image["exif_camera"]).split()
            repeat = next((index for index in range(1, len(words)) if words[index].lower() == words[0].lower()), None)
            parts.append("EXIF device " + " ".join(words[repeat:] if repeat else words))
        if image.get("exif_date_time_original"):
            parts.append(f"EXIF capture time {image['exif_date_time_original']}")
        return "; ".join(parts) + "; decodes completely"
    video = media["moving_image"]
    sound = "an AAC audio track" if video.get("audio_codec") == "mp4a" else "no audio track"
    return (
        f"{media['content_type']} ({video['container']}), {video['video_codec']} video {video['width']:,} × {video['height']:,} "
        f"pixels at {video['frame_rate']:g} frames per second, {video['duration_seconds']:g} seconds, with {sound}; "
        f"{media['byte_length']:,} bytes"
    )


AUDIO_OBSERVATIONS = {
    19: "Decoded in Chromium on 29 November 2026, the audio track is silent (peak level 0).",
    23: "Decoded in Chromium on 29 November 2026, the audio track carries sound.",
    24: "Decoded in Chromium on 29 November 2026, the audio track carries the sound score.",
}


def build(context: Context, number: int) -> dict[Path, bytes]:
    object_id = f"{LOT_ID}.{number:03d}"
    work = catalogue.WORKS[number]
    artist = catalogue.ARTISTS[str(work["artist_key"])]
    reading = context.readings[number]
    receipt = context.receipts[object_id]
    binding = context.bindings[object_id]
    media = reading["media"][0]
    mint = reading["mint"]
    terms = platform_terms(reading, context.evidence)
    is_video = "moving_image" in media
    rights_id = f"{LOT_ID}.RIGHTS.{number:03d}"
    condition_id = f"{LOT_ID}.COND.{number:03d}"
    title = str(work["title"])
    date = work["date"]  # type: ignore[assignment]
    artist_name = str(artist["name"])
    unidentified = work["artist_key"] == catalogue.UNIDENTIFIED
    creator_name = artist_name if not unidentified else f"Unidentified photographer (Foundation account {reading['token_creator']})"
    date_display = str(date["display"])  # type: ignore[index]
    credit = f"{artist_name}, {title}, {date_display}{'' if date_display.endswith('.') else '.'} The Assembly Collection, gift of punk6529, 2026."
    medium = f"{work['medium']}, {pixels(media)}"
    metadata = reading["metadata"]
    raw_metadata = EVIDENCE_DIR / metadata["raw"]
    metadata_keccak = "0x" + keccak256(raw_metadata.read_bytes()).hex()

    # ---------------------------------------------------------------- rights
    holder = (
        f"Copyright: {artist_name}." if not unidentified
        else f"Copyright: the photographer who issued the token from Foundation account {reading['token_creator']}, not yet identified."
    )
    licence = "The token metadata names no licence."
    gaa_quote = "The gift transferred the token; the gift acceptance authorization records that it does not transfer copyright."
    grants = {
        "exhibition": ("granted", "The Museum displays every work it holds (RIGHTS.md, Display of the collection, 6529NM-COLLECTION-DISPLAY-01)."),
        "publication": ("granted", "The Museum's catalogue, records and public pages for the work."),
        "accessibility": ("granted", "Alt text, descriptions and accessible presentation of the work."),
        "preservation": ("granted", "Museum preservation copies of the token's metadata and media."),
        "migration_emulation": ("granted", "Format migration of the Museum's preservation copies for continued display."),
        "reproduction": ("denied", f"No reproduction licence passes with the token; copyright stays with the artist. {licence}"),
        "print": ("denied", "No print licence passes with the token."),
        "derivative_use": ("denied", "No licence for derivative works passes with the token."),
        "ai_training": ("denied", "No licence for machine-learning training passes with the token."),
    }
    rights_payload: dict[str, Any] = {
        "basis": f"{licence} {gaa_quote} The Museum's display of the work rests on holding it.",
        "constructor": constructor(),
        "created_at": CONSTRUCTED_AT,
        "effective_at": CONSTRUCTED_AT,
        "events": [
            {
                "authority_reference": GAA_ID,
                "event_id": f"{rights_id}.EVENT.rights_assertion.{context.evidence['finalized_block']['number']}",
                "event_type": "rights_assertion",
                "evidence_refs": [
                    {
                        "evidence_class": "A",
                        "label": "Token metadata, retained byte for byte (no licence field)",
                        "observed_at": metadata["observed_at"],
                        "sha256": metadata["sha256"],
                        "uri": reading["token_uri"],
                    },
                    {
                        "evidence_class": "B",
                        "label": "Gift acceptance authorization 6529NM.2026.007.GAA-01",
                        "observed_at": ACCEPTED_AT,
                        "sha256": context.gaa_sha,
                        "uri": blob(f"records/accessions/{LOT_ID}/gift-acceptance-authorization.json"),
                    },
                    {
                        "evidence_class": "B",
                        "label": "Display of the collection, rule 6529NM-COLLECTION-DISPLAY-01",
                        "observed_at": CONSTRUCTED_AT,
                        "uri": DISPLAY_RULE,
                    },
                ],
                "occurred_at": CONSTRUCTED_AT,
            }
        ],
        "grants": {key: {"basis": basis, "grant_status": status, "observed_at": CONSTRUCTED_AT} for key, (status, basis) in grants.items()},
        "object_id": object_id,
        "observed_at": CONSTRUCTED_AT,
        "record_id": rights_id,
        "record_type": "RIGHTS_STATEMENT",
        "record_version": "1.0.0",
        "references": [LOT_ID, GAA_ID, object_id],
        "rights_holder_reference": holder,
        "schema_id": SCHEMA_IDS["RIGHTS_STATEMENT"],
        "source": {"source_record_ids": [GAA_ID, object_id]},
        "subject_id": rights_id,
        "visibility": "public",
    }

    # ------------------------------------------------------------ technical
    documentation = "amber" if unidentified else "green"
    assessments = {
        "contract": "amber",
        "dependencies": "amber",
        "documentation": documentation,
        "media": "green",
        "metadata": "green",
        "rendering": "green",
        "token": "green",
    }
    protocol_state = (
        f"ERC-721 token {reading['token_id']} on {terms['contract_text']} Token URI {reading['token_uri']} (IPFS). "
        f"Metadata fields: {', '.join(metadata['fields'])}. Media {media['source_uri']} (IPFS), named in the metadata field "
        f"{', '.join(media['metadata_fields'])}."
    )
    method = (
        f"Read tokenURI, royaltyInfo{' and tokenCreator' if reading['contract'] == FOUNDATION else ''}, the contract code "
        f"and its EIP-1967 slots at finalized block {context.evidence['finalized_block']['number']:,}; fetched the metadata "
        f"from IPFS through {context.evidence['ipfs_gateway']} and kept it byte for byte; found the mint by bisecting "
        "ownerOf over archive state and kept the Transfer log from the zero address; hashed and decoded the Museum's "
        f"copy of the media retrieved from IPFS by the harvest of 29 November 2026; looked at the whole image"
        f"{' and at frames across the video' if is_video else ''} on 29 November 2026."
    )
    audio = AUDIO_OBSERVATIONS.get(number)
    outcome = (
        f"Good condition. Media: {media_text(media)}; SHA-256 {media['sha256'][7:]}."
        + (f" {audio}" if audio else "")
        + f" Metadata: {metadata['byte_length']:,} bytes, SHA-256 {metadata['sha256'][7:]}, identical to the harvest's copy. "
        f"Minted in block {mint['block_number']:,} on {long_date(mint['block_time'])} to {mint['minted_to']} "
        f"(transaction {mint['transaction_hash']}). {terms['creator_text']} {terms['service_text']} "
        "Dependencies: IPFS retrieval through public gateways; the Museum keeps its own copies of the metadata and media."
    )
    technical_payload: dict[str, Any] = {
        "assessments": assessments,
        "constructor": constructor(),
        "created_at": CONSTRUCTED_AT,
        "effective_at": CONSTRUCTED_AT,
        "events": [
            {
                "authority_reference": CERTIFICATE_ID,
                "event_id": f"{condition_id}.EVENT.condition_assessment.{context.evidence['finalized_block']['number']}",
                "event_type": "condition_assessment",
                "evidence_refs": [
                    context.evidence_ref("Chain, metadata, mint and media readings for objects .011-.024 and .028-.044"),
                    {
                        "evidence_class": "A",
                        "label": "Evidence package manifest",
                        "observed_at": context.evidence["observed_at"],
                        "sha256": context.manifest_sha,
                        "uri": blob("evidence/assembly-collection-objects-o2/manifest.json"),
                    },
                    context.custody_ref(),
                    {
                        "evidence_class": "A",
                        "label": "Token media on IPFS",
                        "notes": f"Retrieved by the harvest through {media['harvest_retrieval']['gateway_url']} at {media['harvest_retrieval']['retrieved_at']}.",
                        "observed_at": media["hashed_at"],
                        "sha256": media["sha256"],
                        "uri": media["source_uri"],
                    },
                ],
                "occurred_at": CONSTRUCTED_AT,
            }
        ],
        "method": method,
        "object_id": object_id,
        "observed_at": context.evidence["observed_at"],
        "outcome": outcome,
        "protocol_state": protocol_state,
        "record_id": condition_id,
        "record_type": "CONDITION_REPORT",
        "record_version": "1.0.0",
        "references": [LOT_ID, object_id],
        "schema_id": SCHEMA_IDS["CONDITION_REPORT"],
        "source": {"source_record_ids": [object_id, CERTIFICATE_ID]},
        "subject_id": condition_id,
        "visibility": "public",
    }

    # --------------------------------------------------------------- object
    if reading["contract"] == FOUNDATION:
        artist_claim = {
            "claim_type": "onchain_token_creator",
            "evidence_class": "A",
            "preferred_name": creator_name,
            "source_refs": ["evidence/assembly-collection-objects-o2/summary.json", PROPOSAL_ID],
        }
    else:
        artist_claim = {
            "claim_type": "platform_metadata_artist",
            "evidence_class": "B",
            "preferred_name": creator_name,
            "source_refs": ["evidence/assembly-collection-objects-o2/summary.json", PROPOSAL_ID],
        }
    uncertainties = []
    if unidentified:
        uncertainties.append(f"The photographer who issued the token from Foundation account {reading['token_creator']} is not identified.")
    if date["status"] == "not_established":  # type: ignore[index]
        uncertainties.append("No source states when the photograph was made; the token was minted on " + long_date(mint["block_time"]) + ".")
    uncertainties.append(
        "The proxy admin can replace the contract's code." if reading["contract"] == FOUNDATION
        else "The contract owner can repoint token URIs with setBaseURI."
    )
    condition_narrative = (
        f"The token, its metadata and its media are intact, and the media file decodes completely. {terms['service_text']}"
    )
    rights_grants = {
        key: {"basis": value["basis"], "evidence_ref": rights_id, "grant_status": value["grant_status"], "observed_at": CONSTRUCTED_AT}
        for key, value in rights_payload["grants"].items()
    }
    object_payload: dict[str, Any] = {
        "accession_lot_id": LOT_ID,
        "artist": artist_claim,
        "chain_identity": {
            "acquisition_transaction": receipt["transaction_hash"],
            "caip19": reading["caip19"],
            "chain_id": 1,
            "contract": reading["contract"],
            "custody_account": f"eip155:1:{MUSEUM}",
            "custody_block": context.custody["finalized_block"]["number"],
            "custody_receipt_block": receipt["block_number"],
            "custody_receipt_log": receipt["log_index"],
            "custody_receipt_transaction": receipt["transaction_hash"],
            "custody_status": "verified",
            "custody_verified_at": context.custody["observed_at"],
            "metadata_sha256": metadata["sha256"],
            "mint_transaction": mint["transaction_hash"],
            "token_id": reading["token_id"],
            "token_standard": "ERC-721",
        },
        "condition": {
            "behavior": "green" if is_video else "not_applicable",
            "dependencies": "amber",
            "documentation": documentation,
            "metadata": "amber",
            "method": f"Condition check {condition_id}.",
            "narrative": condition_narrative,
            "observed_at": context.evidence["observed_at"],
            "protocol_state": "ERC-721 token with IPFS metadata and IPFS media; " + ("moving image" if is_video else "still image"),
            "rendering": "green",
            "script": "not_applicable",
            "token": "green",
        },
        "constructor": constructor(),
        "created_at": CONSTRUCTED_AT,
        "creator": creator_name,
        "credit_line": credit,
        "current_state": "accessioned",
        "display": {
            "credit_line": credit,
            "manifest_uri": PRESENTATION_MANIFEST,
            "observed_at": CONSTRUCTED_AT,
            "status": "ready",
        },
        "effective_at": CONSTRUCTED_AT,
        "evidence_grade": "A/B/C",
        "medium": medium,
        "metadata_snapshot": {
            "fixity_scope": "The token's metadata document as served from IPFS, byte for byte.",
            "keccak256": metadata_keccak,
            "metadata_token_name": metadata["name"],
            "observed_at": metadata["observed_at"],
            "raw_capture_path": f"evidence/assembly-collection-objects-o2/{metadata['raw']}",
            "raw_capture_sha256": metadata["sha256"],
            "sha256": metadata["sha256"],
        },
        "object_id": object_id,
        "observed_at": context.evidence["observed_at"],
        "preservation": {
            "fixity_sha256": context.manifest_sha,
            "observed_at": context.evidence["observed_at"],
            "package_uri": blob("evidence/assembly-collection-objects-o2/manifest.json"),
            "render_environment": "A current web browser plays the MP4 or QuickTime file." if is_video else "A current web browser displays the JPEG.",
            "status": "in_progress",
        },
        "record_id": object_id,
        "record_type": "WORK_DESCRIPTION",
        "record_version": "1.0.0",
        "references": [LOT_ID, GAA_ID, CERTIFICATE_ID, rights_id, condition_id],
        "rights": rights_grants,
        "schema_id": SCHEMA_IDS["WORK_DESCRIPTION"],
        "source": {"source_record_ids": [PROPOSAL_ID, GAA_ID, CERTIFICATE_ID]},
        "source_refs": ["evidence/assembly-collection-objects-o2", "evidence/assembly-collection-custody"],
        "state_history": [
            {"evidence_refs": [PROPOSAL_ID], "observed_at": OFFERED_AT, "state": "offered"},
            {"evidence_refs": [OBSERVATION_ID], "observed_at": AUTHORIZED_AT, "state": "authorized"},
            {"evidence_refs": [GAA_ID], "observed_at": ACCEPTED_AT, "state": "acquired"},
            {"evidence_refs": [GAA_ID], "observed_at": ACCEPTED_AT, "state": "received_onchain"},
            {"evidence_refs": [CERTIFICATE_ID], "observed_at": ACCESSIONED_AT, "state": "accessioned"},
        ],
        "state_history_semantics": (
            "Lifecycle observed_at values record when the Museum verified and entered each institutional state. The "
            f"delivery transfer happened earlier, at {receipt['block_time']} in block {receipt['block_number']:,}, and is "
            "kept in chain_identity and the custody evidence."
        ),
        "subject_id": object_id,
        "title": title,
        "title_binding": binding,
        "uncertainties": uncertainties,
        "visibility": "public",
    }

    # ---------------------------------------------------------------- entry
    work_id = context.id_map_works[number]
    series = work.get("series")
    title_line = f"*{title}*, {date_display}"
    if series:
        title_line = f"*{title}*, from the series *{series}*, {date_display}"
    contract_name = "Foundation" if reading["contract"] == FOUNDATION else "Quantum Art"
    sources = [f"[token metadata]({reading['token_uri']})"]
    for label, path in work.get("sources", []):  # type: ignore[union-attr]
        sources.append(f"[{label[0].lower() + label[1:]}]({blob(str(path))})")
    sources.append(f"[technical evidence]({blob('evidence/assembly-collection-objects-o2/summary.json')})")
    entry_lines = [
        f"# {title}",
        "",
        f"**{creator_name if unidentified else artist_name}**  ",
        f"{title_line}  ",
        f"{medium}  ",
        f"Ethereum token (ERC-721) on {contract_name}, token {reading['token_id']}, minted {long_date(mint['block_time'])}  ",
        "The Assembly Collection. Gift of punk6529, 2026  ",
        f"Object number {object_id} · Work {work_id}",
        "",
        str(work["label"]),
        "",
        f"**Alt text:** {work['alt']}",
        "",
        f"**Token:** `{reading['caip19']}`  ",
        *([f"**Token name:** {reading['metadata']['name']}  "] if title != reading["metadata"]["name"] else []),
        f"**Records:** [object]({blob(f'records/accessions/{LOT_ID}/objects/{object_id}.json')}), "
        f"[technical and condition]({blob(f'records/accessions/{LOT_ID}/technical/{object_id}.json')}), "
        f"[rights]({blob(f'records/accessions/{LOT_ID}/rights/{rights_id}.json')})  ",
        "**Sources:** " + ", ".join(sources) + ".",
        "",
    ]

    outputs = {
        LOT_DIR / "objects" / f"{object_id}.json": object_payload,
        LOT_DIR / "technical" / f"{object_id}.json": technical_payload,
        LOT_DIR / "rights" / f"{rights_id}.json": rights_payload,
    }
    encoded = {path: seal(path.relative_to(ROOT).as_posix(), payload) for path, payload in outputs.items()}
    encoded[LOT_DIR / "public" / f"{object_id}.md"] = "\n".join(entry_lines).encode("utf-8")
    return encoded


def outputs() -> dict[Path, bytes]:
    context = Context()
    result: dict[Path, bytes] = {}
    for number in SCHEDULE:
        result.update(build(context, number))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale: list[str] = []
    for path, data in outputs().items():
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        print("Assembly O2 object records are stale:\n" + "\n".join(f"- {item}" for item in stale))
        return 1
    print(f"Assembly O2 object records {'are current' if args.check else 'written'}: {len(SCHEDULE)} objects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
