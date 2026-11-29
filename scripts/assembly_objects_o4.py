#!/usr/bin/env python3
"""Object records for batch O4 of The Assembly Collection, lot 6529NM.2026.007.

Forty works on the twenty-six contracts outside the platform groups:

* object records ``objects/6529NM.2026.007.NNN.json`` (WORK_DESCRIPTION);
* technical and condition records ``technical/6529NM.2026.007.NNN.json``
  (CONDITION_REPORT ``6529NM.2026.007.COND.NNN``);
* rights records ``rights/6529NM.2026.007.RIGHTS.NNN.json``;
* object entries ``public/6529NM.2026.007.NNN.md``.

The records are built from the lot shell (gift acceptance, custody evidence and,
once issued, the accession certificate with its title bindings), from the O4
source observation in ``evidence/assembly-collection-objects-o4/`` and from
the catalogue text in ``assembly_objects_o4_catalogue.py``.

``add_records`` adds the forty Work entities and their ``ARTIST_CREATES_WORK``
relations to the public entity migration.  Series, the Curated Acquisition and
the accession entity link their Works in the curatorial module, which runs
after this one.

Usage:

    python scripts/assembly_objects_o4.py            # write
    python scripts/assembly_objects_o4.py --check    # verify, write nothing
    python scripts/assembly_objects_o4.py --inventories   # add identity rows
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from canonical import canonicalize
from assembly_objects_o4_catalogue import WORKS

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
LOT_ID = "6529NM.2026.007"
LOT_DIR = ROOT / "records" / "accessions" / LOT_ID
BATCH_TOKENS = tuple(sorted(WORKS))
CONSTRUCTOR_ID = "claude-task:assembly-objects-o4-2026-11-29"
# Construction of this batch's records began after the condition check.
CONSTRUCTED_AT = "2026-11-29T14:30:00.000Z"
GAA_ID = f"{LOT_ID}.GAA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
WAVE_OBSERVATION_ID = "6529NM-WAVE-OBS-2026-11-29-004"
GOVERNANCE_DECISION_ID = "6529NM-GOV-1623969"
PROPOSAL_ID = "6529NM-PG-2026-004"
WAVE_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
# The Museum Wave decided proposal 1623969 at this time (Wave API WINNER readback).
DECIDED_AT = "2026-11-06T11:21:57.560Z"
MUSEUM_ADDRESS = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
DONOR_ADDRESS = "0x6daa633c23615a29471deafae351727867e7dad1"
INSTITUTION = "6529NM-I-0001"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
REL_FIRST = 2250  # O4 relation block 2250-2499
PATHS = {
    "custody": "evidence/assembly-collection-custody/summary.json",
    "wave": "evidence/assembly-collection-wave/summary.json",
    "deed": "evidence/deed-of-gift-2026-11-29/summary.json",
    "sources": "evidence/assembly-collection-objects-o4/summary.json",
    "dependencies": "evidence/assembly-collection-objects-o4/the-endings-431-dependencies.json",
    "gaa": f"records/accessions/{LOT_ID}/gift-acceptance-authorization.json",
    "certificate": f"records/accessions/{LOT_ID}/accession-certificate.json",
    "wave_observation": f"records/proposed-gifts/{PROPOSAL_ID}/wave-status-observation.json",
    "presentation": f"records/accessions/{LOT_ID}/public/presentation-manifest.json",
}
SCHEMA_IDS = {
    "WORK_DESCRIPTION": "0x5bb3543c4c007f4396474b74ec81dd8bca13028b6d945020e4b48ff236b26a3c",
    "RIGHTS_STATEMENT": "0xdfdea1c86219c12e182b4023d399be35bd5602461ef1dc727784c18d7742b967",
    "CONDITION_REPORT": "0x858704877558aaf0b797c652bf8620387145320c89bc6b31b997be9073b65e44",
}
DISPLAY_RULE = "6529NM-COLLECTION-DISPLAY-01"
CONTRACT_KIND = {
    "eip1167_clone": "an EIP-1167 minimal clone whose implementation cannot change",
    "eip1967_proxy": "an EIP-1967 proxy whose implementation its admin can upgrade",
    "own_code": "a contract with its own runtime code and no proxy",
}


def object_id(n: int) -> str:
    return f"{LOT_ID}.{n:03d}"


def work_id(n: int) -> str:
    return f"6529NM-W-{99 + n:04d}"


def observation_id(n: int) -> str:
    return f"6529NM-W-OBS-{99 + n:04d}"


def load(relative: str) -> Any:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def sha256_path(relative: str) -> str:
    return "sha256:" + hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()


def evidence(label: str, relative_or_uri: str, observed_at: str, evidence_class: str, notes: str | None = None) -> dict[str, Any]:
    if relative_or_uri.startswith(("https://", "ipfs://", "ar://")):
        ref = {"label": label, "uri": relative_or_uri, "observed_at": observed_at, "evidence_class": evidence_class}
    else:
        ref = {
            "label": label,
            "uri": GITHUB + relative_or_uri,
            "observed_at": observed_at,
            "evidence_class": evidence_class,
            "sha256": sha256_path(relative_or_uri),
        }
    if notes:
        ref["notes"] = notes
    return ref


def gateway(uri: str) -> str:
    """Return an HTTPS locator for an IPFS URI; other URIs pass through."""

    if uri.startswith("ipfs://"):
        return "https://ipfs.io/ipfs/" + uri[len("ipfs://"):]
    return uri


def thousands(value: int) -> str:
    return f"{value:,}"


class Lot:
    """The lot-shell facts every record of the batch binds to."""

    def __init__(self) -> None:
        self.custody = load(PATHS["custody"])
        self.custody_objects = {row["object_id"]: row for row in self.custody["objects"]}
        self.gaa = load(PATHS["gaa"])["payload"]
        self.gaa_assets = {row["object_id"]: row for row in self.gaa["assets"]}
        self.wave = load(PATHS["wave_observation"])["payload"]
        self.offered_at = self.wave["prior_observation"]["observed_at"]
        self.accepted_at = self.gaa["formal_acceptance_date"]
        self.certificate = None
        if (ROOT / PATHS["certificate"]).is_file():
            self.certificate = load(PATHS["certificate"])["payload"]
        self.bindings = {row["object_id"]: row for row in (self.certificate or {}).get("title_bindings", [])}
        self.sources = load(PATHS["sources"])
        self.source_objects = {row["object_id"]: row for row in self.sources["objects"]}
        self.finalized_block = self.custody["finalized_block"]["number"]
        self.custody_observed_at = self.custody["observed_at"]

    @property
    def accessioned(self) -> bool:
        return self.certificate is not None

    @property
    def accessioned_at(self) -> str | None:
        return self.certificate["effective_at"] if self.certificate else None

    @property
    def authority(self) -> str:
        return CERTIFICATE_ID if self.accessioned else GAA_ID


def creator_name(n: int) -> str:
    entry = WORKS[n]
    if entry["creator"]:
        return entry["creator"]
    path = ROOT / "records" / "entities" / f"{entry['artist_id']}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))["payload"]["preferred_label"]
    return "Unidentified photographer"


def primary_media(source: dict[str, Any]) -> dict[str, Any]:
    if source["schedule_number"] == 107:
        # OpenSea's stored original, not its 500-pixel resize.
        return max(source["media"], key=lambda row: row["bytes"])
    for row in source["media"]:
        if row["content_type"].startswith("text/html"):
            return row
    for row in source["media"]:
        if row["content_type"].startswith("video/"):
            return row
    return source["media"][0]


def image_media(source: dict[str, Any]) -> dict[str, Any] | None:
    for row in source["media"]:
        if row["content_type"].startswith("image/") and "decode" in row:
            return row
    return None


def media_description(n: int, source: dict[str, Any]) -> str:
    """Describe the token's media as files: format, size and duration."""

    parts = []
    for row in source["media"]:
        kind = row["content_type"].split(";")[0]
        if kind == "video/mp4":
            geometry = row.get("container", {})
            text = f"MP4 video, {thousands(geometry['width'])} × {thousands(geometry['height'])} pixels, {round(geometry['duration_seconds'])} seconds"
        elif kind == "text/html":
            text = "HTML page"
        else:
            decode = row["decode"]
            label = {"image/jpeg": "JPEG", "image/png": "PNG"}[kind]
            text = f"{label}, {thousands(decode['width'])} × {thousands(decode['height'])} pixels"
        if text not in parts:
            parts.append(text)
    if n == 107:
        parts = [parts[1] + " (OpenSea's stored copy)"]
    return "; ".join(parts)


def token_line(source: dict[str, Any]) -> str:
    standard = source["token_standard"]
    return f"Ethereum {standard} token"


def credit_line(n: int, lot: Lot) -> str:
    entry = WORKS[n]
    title = title_of(n, lot)
    return f"{creator_name(n)}, {title}, {entry['date'][0]}. The Assembly Collection, gift of punk6529, 2026."


def title_of(n: int, lot: Lot) -> str:
    source = lot.source_objects[object_id(n)]
    return (source["metadata_name"] or source["schedule_title"]).strip()


def rights_statement_text(source: dict[str, Any]) -> list[str]:
    out = []
    for row in source["metadata"]["rights_statements"]:
        if row["field"] == "properties.licence":
            out.append(f"licence document linked in the metadata, {row['value']}")
        elif row["field"] == "attributes.Copyright" and not row["value"].startswith("©"):
            out.append(f"Copyright: {row['value']}")
        elif row["field"] == "attributes.License":
            out.append(f"License: {row['value']}")
        else:
            out.append(row["value"])
    return out


def rights_holder(n: int, source: dict[str, Any]) -> str:
    statements = rights_statement_text(source)
    if n in (95, 96):
        return "The Guy Bourdin Estate (token metadata: © The Guy Bourdin Estate 2022; Licensed by Louise Alexander Gallery)"
    if statements:
        return f"{creator_name(n)} (token metadata: {'; '.join(statements)})"
    return f"{creator_name(n)}; the token metadata states no copyright or licence terms"


# ---------------------------------------------------------------------------
# Condition


def condition(n: int, source: dict[str, Any]) -> dict[str, str]:
    code = source["contract"]["code"]["kind"]
    media_kinds = {row["content_type"].split(";")[0] for row in source["media"]}
    video = "video/mp4" in media_kinds
    html = "text/html" in media_kinds
    secondary = source["metadata"]["secondary_source"]
    http_media = any(not row["source_uri"].startswith(("ipfs://", "https://arweave.net/")) and not re.match(r"^Qm[1-9A-Za-z]{44}$", row["source_uri"]) for row in source["media"])
    entry = WORKS[n]
    documentation = "green" if entry["date"][3] != "not_established" and entry["creator"] else "amber"
    values = {
        "token": "green",
        "metadata": "red" if secondary else ("amber" if html or http_media else "green"),
        "script": "amber" if html else "not_applicable",
        "dependencies": "amber" if html else ("amber" if http_media else "not_applicable"),
        "rendering": "amber" if secondary else "green",
        "behavior": "green" if video else ("amber" if html else "not_applicable"),
        "documentation": documentation,
    }
    return values


def protocol_state(n: int, source: dict[str, Any]) -> str:
    contract = source["contract"]
    code = contract["code"]
    implementation = f" (implementation {code['implementation']})" if code.get("implementation") else f" ({thousands(code['runtime_bytes'])} bytes)"
    metadata = source["metadata"]
    storage = metadata["storage"]
    location = {
        "ipfs": "on IPFS, content-addressed",
        "arweave": "on Arweave, content-addressed",
    }.get(storage, "at a dedicated Pinata gateway on IPFS, content-addressed by CID")
    text = (
        f"{source['token_standard']} token {source['token_id']} on contract {contract['address']} ({contract['name'].strip()}), "
        f"{CONTRACT_KIND[code['kind']]}{implementation}. Token URI {metadata['token_uri']}; metadata {location}. "
        f"Media: {media_description(n, source)}."
    )
    if n == 104:
        dependencies = source["dependencies"]
        text += (
            f" The HTML book loads {dependencies['count']} files ({dependencies['by_content_type']['image/jpeg']} JPEG, "
            f"{dependencies['by_content_type']['video/mp4']} MP4, {dependencies['by_content_type']['image/png']} PNG; "
            f"{thousands(dependencies['total_bytes'])} bytes) from theendings.mypinata.cloud."
        )
    if n == 80:
        text += " The image and the video are served by Nifty Gateway's media host; the video equals the IPFS file the metadata names in image_hash."
    if n == 107:
        text += " The Arweave data for the token URI returned 404 on 29 November 2026; metadata and image come from OpenSea's cache."
    return text


def condition_narrative(n: int, source: dict[str, Any]) -> str:
    entry = WORKS[n]
    media = primary_media(source)
    parts = [entry["observed"]]
    image = image_media(source)
    if n == 96:
        parts.append(
            "The harvested copy of the image is incomplete (15,253,504 of 18,120,825 bytes); a second copy from the same "
            "Arweave transaction is complete and matches the digest the metadata declares."
        )
    elif image and image["decode"].get("decoded"):
        parts.append(f"The {image['decode']['format']} file decodes in full at {thousands(image['decode']['width'])} × {thousands(image['decode']['height'])} pixels.")
    if media["content_type"].startswith("video/"):
        playback = media.get("playback", {})
        parts.append(f"The MP4 plays in a browser media element: {thousands(playback.get('width', 0))} × {thousands(playback.get('height', 0))} pixels, {playback.get('duration_seconds')} seconds.")
    if n == 104:
        parts.append("All 635 files the book loads were retrieved and hashed; the book depends on the gateway that serves them.")
    if source.get("declared_image") and source["declared_image"]["harvested_copy_matches"]:
        parts.append("The image digest equals the one the token metadata declares.")
    if n == 107:
        parts.append("The token's own metadata is unavailable at its Arweave address; the work is checked against OpenSea's stored copy.")
    return " ".join(parts)


def condition_outcome(n: int, values: dict[str, str]) -> str:
    if n == 107:
        return "Token and custody verified. The metadata at the token URI could not be retrieved; the image is held from OpenSea's cache and displays."
    if n == 96:
        return "Token, metadata and media verified at their source. Display derivatives must be made from the complete copy."
    if n == 104:
        return "Token and metadata verified; the book renders from its HTML page and 635 retrieved files served by one dedicated gateway."
    if "amber" in values.values():
        return "Token, metadata and media verified; the record names each dependency that is outside content-addressed storage."
    return "Token, metadata and media verified; the work displays from content-addressed files."


# ---------------------------------------------------------------------------
# Records


def common(record_type: str, record_id: str, effective_at: str, references: list[str], source_ids: list[str]) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "record_type": record_type,
        "schema_id": SCHEMA_IDS[record_type],
        "subject_id": record_id,
        "visibility": "public",
        "record_version": "1.0.0",
        "created_at": CONSTRUCTED_AT,
        "observed_at": CONSTRUCTED_AT,
        "effective_at": effective_at,
        "constructor": {"id": CONSTRUCTOR_ID, "role": "constructor", "observed_at": CONSTRUCTED_AT},
        "reviewer": None,
        "record_status": "review_pending",
        "review_status": "pending_independent_review",
        "payload_sha256": "sha256:" + "0" * 64,
        "references": sorted(set(references)),
        "source": {"source_record_ids": sorted(set(source_ids))},
    }


def finalize(payload: dict[str, Any], relative: str) -> dict[str, Any]:
    from validate import keccak256

    payload["payload_sha256"] = "sha256:" + "0" * 64
    payload["payload_sha256"] = "sha256:" + hashlib.sha256(canonicalize(payload)).hexdigest()
    record_type = payload["record_type"]
    effective = int(datetime.datetime.fromisoformat(payload["effective_at"].replace("Z", "+00:00")).timestamp())
    jcs = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
    zero = "0x" + "0" * 64
    return {
        "$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json",
        "envelope": {
            "recordType": record_type,
            "subjectId": "0x" + keccak256(f"6529networkmuseum.subject.{record_type.lower()}.v1:{payload['record_id']}".encode("utf-8")).hex(),
            "contentHash": {"algorithm": 1, "digest": "0x" + keccak256(canonicalize(payload)).hex(), "canonicalizationId": jcs},
            "uri": "https://6529networkmuseum.org/" + relative,
            "schemaId": payload["schema_id"],
            "signatureScheme": zero,
            "signatureHash": {"algorithm": 2, "digest": zero, "canonicalizationId": jcs},
            "effectiveAt": effective,
        },
        "payload": payload,
    }


def source_evidence_refs(n: int, lot: Lot) -> list[dict[str, Any]]:
    source = lot.source_objects[object_id(n)]
    observed = lot.sources["observed_at"]
    refs = [
        evidence("Delivery receipts and custody at one finalized block for all 160 scheduled tokens", PATHS["custody"], lot.custody_observed_at, "A"),
        evidence("Metadata and media digests, decoding and dependencies for batch O4", PATHS["sources"], observed, "C"),
        evidence(
            "Token metadata" + (" (OpenSea's cache; the Arweave address returned 404)" if source["metadata"]["secondary_source"] else ""),
            gateway(source["metadata"]["fetched_from"] if source["metadata"]["secondary_source"] else source["metadata"]["token_uri"]),
            source["metadata"]["fetched_at"].replace("+00:00", "Z"),
            "D" if source["metadata"]["secondary_source"] else "B",
            notes=f"SHA-256 of the bytes read: {source['metadata']['sha256']}",
        ),
    ]
    if n == 104:
        refs.append(evidence("The 635 files the book loads, with digests", PATHS["dependencies"], observed, "C"))
    return refs


def chain_identity(n: int, lot: Lot) -> dict[str, Any]:
    oid = object_id(n)
    custody = lot.custody_objects[oid]
    asset = lot.gaa_assets[oid]
    source = lot.source_objects[oid]
    if asset["caip19"] != custody["caip19"] or asset["caip19"] != source["caip19"]:
        raise ValueError(f"{oid}: CAIP-19 differs between the gift acceptance, custody evidence and sources")
    if asset["custody_receipt_log"] != custody["log_index"]:
        raise ValueError(f"{oid}: delivery log differs between the gift acceptance and custody evidence")
    identity = {
        "caip19": custody["caip19"],
        "chain_id": 1,
        "contract": custody["contract"],
        "token_id": custody["token_id"],
        "token_standard": custody["token_standard"],
        "acquisition_transaction": custody["transaction_hash"],
        "custody_receipt_transaction": custody["transaction_hash"],
        "custody_receipt_block": custody["block_number"],
        "custody_receipt_log": custody["log_index"],
        "custody_account": f"eip155:1:{MUSEUM_ADDRESS}",
        "custody_status": "verified",
        "custody_verified_at": lot.custody_observed_at,
        "custody_block": lot.finalized_block,
        "metadata_sha256": source["metadata"]["sha256"],
    }
    uri = gateway(source["metadata"]["token_uri"])
    if uri.startswith("https://"):
        identity["metadata_uri"] = uri
    return identity


def title_binding(n: int, lot: Lot) -> dict[str, Any]:
    oid = object_id(n)
    custody = lot.custody_objects[oid]
    binding = lot.bindings.get(oid)
    if binding is not None:
        if binding["transfer_transaction"] != custody["transaction_hash"] or binding["block_number"] != custody["block_number"]:
            raise ValueError(f"{oid}: the certificate's title binding differs from the delivery evidence")
        return dict(binding)
    return {
        "object_id": oid,
        "status": "pending",
        "instrument_sha256": None,
        "custodian_reference": "networkmuseum.6529.eth",
        "transfer_transaction": custody["transaction_hash"],
        "block_number": custody["block_number"],
        "from": DONOR_ADDRESS,
        "to": MUSEUM_ADDRESS,
        "bound_at": None,
        "basis": f"Title instrument {LOT_ID}.TITLE-01 binds the donor's interest to this delivery once the donor executes it.",
    }


def rights_grants(n: int, source: dict[str, Any], observed_at: str, rights_id: str) -> dict[str, dict[str, Any]]:
    statements = rights_statement_text(source)
    no_physical_copy = any("cannot be printed" in value for value in statements)
    html = any(row["content_type"].startswith("text/html") for row in source["media"])
    video = any(row["content_type"].startswith("video/") for row in source["media"])

    def grant(status: str, basis: str) -> dict[str, Any]:
        return {"grant_status": status, "basis": basis, "observed_at": observed_at, "evidence_ref": rights_id}

    display = (
        f"The Museum displays every work it holds ({DISPLAY_RULE}). Holding the token carries its display, as on the "
        "platforms where the work is shown."
    )
    return {
        "exhibition": grant("granted", display),
        "publication": grant("granted", display + " The work's page and catalogue entry carry the credit line."),
        "accessibility": grant("granted", "Alt text, descriptions and accessible display derivatives on the Museum's own pages."),
        "reproduction": grant(
            "granted",
            "Limited to the Museum's display derivatives and documentation copies; a derivative gives a visitor no reuse right.",
        ),
        "print": grant(
            "denied",
            ("The token metadata states that the NFT cannot be printed or copied in any physical medium."
             if no_physical_copy else "The token terms grant no print right; prints belong to the copyright holder."),
        ),
        "derivative_use": grant("denied", "No derivative right is granted; copyright stays with the rights holder."),
        "ai_training": grant("denied", "No training or dataset use is granted."),
        "preservation": grant("granted", "Preservation copies of the token's metadata and media, held with their digests for continued display."),
        "migration_emulation": grant(
            "granted" if (html or video) else "not_applicable",
            ("Migration of the HTML book and the files it loads to Museum-held copies, so that it keeps opening in a browser."
             if html else "Migration of the video to current formats for continued playback."
             if video else "A still image needs no migration or emulation to be shown."),
        ),
    }


def state_history(n: int, lot: Lot) -> list[dict[str, Any]]:
    history = [
        {"state": "offered", "observed_at": lot.offered_at, "evidence_refs": [PROPOSAL_ID]},
        {"state": "authorized", "observed_at": DECIDED_AT, "evidence_refs": [GOVERNANCE_DECISION_ID, WAVE_OBSERVATION_ID]},
        {"state": "acquired", "observed_at": lot.accepted_at, "evidence_refs": [GAA_ID]},
        {"state": "received_onchain", "observed_at": lot.accepted_at, "evidence_refs": [GAA_ID]},
    ]
    if lot.accessioned:
        history.append({
            "state": "accessioned",
            "observed_at": lot.accessioned_at,
            "evidence_refs": [CERTIFICATE_ID, f"{LOT_ID}.RIGHTS.{n:03d}", f"{LOT_ID}.COND.{n:03d}"],
        })
    return history


def uncertainties(n: int, source: dict[str, Any]) -> list[str]:
    entry = WORKS[n]
    items = []
    if entry["date"][3] == "not_established":
        items.append("The token metadata and the cited sources give no date for the photograph.")
    if not entry["creator"]:
        items.append("The photographer is not named in the token, its contract or the gift schedule; attribution research is recorded on the ARTIST entity.")
    if source["metadata"]["secondary_source"]:
        items.append("The metadata at the token's Arweave address returned 404 from arweave.net and six other nodes on 29 November 2026; the record uses OpenSea's cache.")
    if source["contract"]["code"]["kind"] == "eip1967_proxy":
        items.append("The contract is an upgradeable proxy; its admin can change the logic that returns the token URI.")
    if n == 104:
        items.append("The HTML book loads its files from one dedicated gateway, theendings.mypinata.cloud; the files are on IPFS by CID, and the Museum holds copies with digests.")
    if n == 80:
        items.append("The token's image and animation URLs point to Nifty Gateway's media host, not to IPFS; the metadata's image_hash names the IPFS copy of the video.")
    return items


def object_record(n: int, lot: Lot) -> dict[str, Any]:
    entry = WORKS[n]
    oid = object_id(n)
    source = lot.source_objects[oid]
    rights_id = f"{LOT_ID}.RIGHTS.{n:03d}"
    cond_id = f"{LOT_ID}.COND.{n:03d}"
    history = state_history(n, lot)
    effective_at = history[-1]["observed_at"]
    references = [LOT_ID, GAA_ID, rights_id, cond_id, WAVE_OBSERVATION_ID, GOVERNANCE_DECISION_ID]
    if lot.accessioned:
        references.append(CERTIFICATE_ID)
    payload = common("WORK_DESCRIPTION", oid, effective_at, references, [PROPOSAL_ID, WAVE_OBSERVATION_ID, GAA_ID] + ([CERTIFICATE_ID] if lot.accessioned else []))
    del payload["source"]
    observed = lot.sources["observed_at"]
    values = condition(n, source)
    media = primary_media(source)
    title = title_of(n, lot)
    creator = creator_name(n)
    payload.update({
        "object_id": oid,
        "accession_lot_id": LOT_ID,
        "title": title,
        "creator": creator,
        "artist": {
            "claim_type": "source_credit" if entry["creator"] else "attribution_pending",
            "evidence_class": "B" if entry["creator"] else "E",
            "preferred_name": creator,
            "source_refs": [GAA_ID, entry["artist_id"]],
        },
        "medium": f"{entry['medium']}; {media_description(n, source)}; {token_line(source)}",
        "credit_line": credit_line(n, lot),
        "chain_identity": chain_identity(n, lot),
        "title_binding": title_binding(n, lot),
        "claims": {
            "artist_statement": (
                f"The token metadata names the work {title}" + (f" and credits {creator}." if entry["creator"] else "; it names no photographer.")
            ),
            "documented_fact": f"Date: {entry['date'][0]}. {entry['date'][4]}",
            "evidence_class": "A/B/C/E",
            "museum_interpretation": entry["label"].replace("*", ""),
            "technical_observation": condition_narrative(n, source),
        },
        "rights": rights_grants(n, source, observed, rights_id),
        "condition": {
            **values,
            "protocol_state": protocol_state(n, source),
            "method": lot.sources["method"],
            "narrative": condition_narrative(n, source),
            "observed_at": observed,
        },
        "current_state": history[-1]["state"],
        "state_history": history,
        "state_history_semantics": (
            "Lifecycle times record when the Museum entered each state. The delivery transaction and its block, and the "
            f"custody read at finalized block {lot.finalized_block}, are kept in chain_identity and the custody evidence."
        ),
        "preservation": {
            "status": "in_progress",
            "package_uri": GITHUB + PATHS["sources"],
            "fixity_sha256": (source["refetch"]["sha256"] if n == 96 else media["sha256"]),
            "render_environment": (
                "A current web browser opening the HTML page, with the 635 files it loads."
                if n == 104 else "A current web browser playing the MP4 file in a media element."
                if media["content_type"].startswith("video/") else "Any current image viewer or web browser."
            ),
            "observed_at": observed,
        },
        "display": {
            "status": "ready",
            "manifest_uri": GITHUB + PATHS["presentation"],
            "credit_line": credit_line(n, lot),
            "observed_at": observed,
        },
        "evidence_grade": "A/B/C/E",
        "evidence_refs": source_evidence_refs(n, lot),
        "source_refs": [PATHS["sources"], PATHS["custody"]],
    })
    payload["source"] = {"source_record_ids": sorted({PROPOSAL_ID, WAVE_OBSERVATION_ID, GAA_ID} | ({CERTIFICATE_ID} if lot.accessioned else set()))}
    items = uncertainties(n, source)
    if items:
        payload["uncertainties"] = items
    return payload


def technical_record(n: int, lot: Lot) -> dict[str, Any]:
    oid = object_id(n)
    source = lot.source_objects[oid]
    cond_id = f"{LOT_ID}.COND.{n:03d}"
    observed = lot.sources["observed_at"]
    values = condition(n, source)
    contract_kind = source["contract"]["code"]["kind"]
    assessments = {
        **values,
        "contract": "amber" if contract_kind == "eip1967_proxy" else "green",
        "media_fixity": "amber" if n in (96, 107) else "green",
    }
    payload = common("CONDITION_REPORT", cond_id, observed, [LOT_ID, oid], [GAA_ID, oid])
    refs = source_evidence_refs(n, lot)
    payload.update({
        "object_id": oid,
        "protocol_state": protocol_state(n, source),
        "assessments": assessments,
        "method": lot.sources["method"],
        "outcome": condition_outcome(n, values),
        "observed_at": observed,
        "evidence_refs": refs,
        "events": [{
            "event_id": f"{cond_id}.EVENT.condition_assessment.{lot.finalized_block}",
            "event_type": "condition_assessment",
            "occurred_at": observed,
            "authority_reference": GAA_ID,
            "evidence_refs": refs,
        }],
    })
    payload["observed_at"] = observed
    payload["created_at"] = CONSTRUCTED_AT
    return payload


def rights_record(n: int, lot: Lot) -> dict[str, Any]:
    oid = object_id(n)
    source = lot.source_objects[oid]
    rights_id = f"{LOT_ID}.RIGHTS.{n:03d}"
    observed = lot.sources["observed_at"]
    statements = rights_statement_text(source)
    basis = (
        f"Copyright stays with the rights holder; the gift transfers the token and the donor's interest in it, and no "
        f"copyright. The Museum displays every work it holds ({DISPLAY_RULE})."
    )
    if statements:
        basis += " The token metadata states: " + "; ".join(statements) + "."
    else:
        basis += " The token metadata carries no copyright or licence statement."
    if source["royalty"]["receiver"] and source["contract"]["erc2981"]:
        basis += f" The contract reports an ERC-2981 royalty of {source['royalty']['basis_points'] / 100:g}% to {source['royalty']['receiver']}."
    payload = common("RIGHTS_STATEMENT", rights_id, observed, [LOT_ID, oid], [GAA_ID, oid])
    refs = source_evidence_refs(n, lot)[1:3]
    payload.update({
        "object_id": oid,
        "rights_holder_reference": rights_holder(n, source),
        "basis": basis,
        "grants": rights_grants(n, source, observed, rights_id),
        "observed_at": observed,
        "evidence_refs": refs,
        "events": [{
            "event_id": f"{rights_id}.EVENT.rights_assertion.{lot.finalized_block}",
            "event_type": "rights_assertion",
            "occurred_at": observed,
            "authority_reference": GAA_ID,
            "evidence_refs": refs,
        }],
    })
    return payload


# ---------------------------------------------------------------------------
# Object entries


def study_link(n: int) -> str | None:
    slug_by_artist = {
        "6529NM-ART-0146": "pietro-paolini", "6529NM-ART-0182": "gregory-eddi-jones", "6529NM-ART-0166": "ella-barnes",
        "6529NM-ART-0191": "shane-lavalette", "6529NM-ART-0185": "omar-z-robles", "6529NM-ART-0110": "joel-meyerowitz",
        "6529NM-ART-0126": "kristin-lee-moolman", "6529NM-ART-0165": "akosua-viktoria-adu-sanyah", "6529NM-ART-0190": "robin-friend",
        "6529NM-ART-0112": "alec-soth", "6529NM-ART-0186": "ryan-struck", "6529NM-ART-0160": "yatreda", "6529NM-ART-0116": "pelle-cass",
        "6529NM-ART-0155": "trevor-traynor", "6529NM-ART-0111": "bruce-gilden", "6529NM-ART-0156": "caitlin-cronenberg",
        "6529NM-ART-0120": "guy-bourdin", "6529NM-ART-0103": "ben-zank", "6529NM-ART-0106": "maria-lax", "6529NM-ART-0135": "simon-roberts",
        "6529NM-ART-0125": "amanda-lopez", "6529NM-ART-0136": "stephan-gladieu",
    }
    slug = slug_by_artist.get(WORKS[n]["artist_id"])
    if slug and (LOT_DIR / "public" / "artists" / f"{slug}-artist-practice.md").is_file():
        return f"artists/{slug}-artist-practice.md"
    return None


def entry_markdown(n: int, lot: Lot) -> str:
    entry = WORKS[n]
    oid = object_id(n)
    source = lot.source_objects[oid]
    title = title_of(n, lot)
    media = primary_media(source)
    lines = [f"# {title}", ""]
    tombstone = [
        f"**{creator_name(n)}**" + (" (Ava Silvery)" if n in (64, 65, 66) else ""),
        f"*{title}*, {entry['date'][0]}",
    ]
    if entry.get("series") and entry["series"] != title:
        tombstone.append(f"From *{entry['series']}*")
    tombstone.append(f"{entry['medium']}; {media_description(n, source)}")
    if entry.get("edition"):
        tombstone.append(f"Edition: {entry['edition']}")
    tombstone.append(f"{token_line(source)} `{source['caip19']}`")
    tombstone.append("The Assembly Collection. Gift of punk6529, 2026")
    tombstone.append(f"Object `{oid}`, Work `{work_id(n)}`")
    lines.append("  \n".join(tombstone))
    lines += ["", entry["label"], "", f"**Alt text:** {entry['alt']}", ""]
    rights = rights_statement_text(source)
    rights_line = "; ".join(rights) if rights else "No copyright or licence statement in the token metadata"
    record_links = (
        f"[object record](../objects/{oid}.json), [technical and condition record](../technical/{oid}.json), "
        f"[rights record](../rights/{LOT_ID}.RIGHTS.{n:03d}.json)"
    )
    study = study_link(n)
    if study:
        record_links += f", [artist study]({study})"
    lines.append(f"**Records:** {record_links}  ")
    lines.append(f"**Rights:** {rights_line}. Copyright stays with the rights holder; the Museum displays every work it holds.  ")
    metadata_uri = source["metadata"]["token_uri"]
    lines.append(f"**Token metadata:** [{metadata_uri}]({gateway(metadata_uri)})" + (" (unavailable; OpenSea's cache was read)" if source["metadata"]["secondary_source"] else "") + "  ")
    media_uri = media["source_uri"]
    lines.append(f"**Media:** [{media['content_type'].split(';')[0]}]({gateway(media_uri) if media_uri.startswith(('ipfs://', 'https://')) else gateway('ipfs://' + media_uri)}), SHA-256 `{media['sha256'].split(':')[1]}`")
    outside = [f"[{label}]({url})" for label, url, _cls in entry["sources"]]
    if outside:
        lines += ["", "Sources: token metadata; " + "; ".join(outside) + "."]
    else:
        lines += ["", "Source: token metadata."]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Writing and checking


def outputs() -> dict[str, bytes]:
    lot = Lot()
    files: dict[str, bytes] = {}
    for n in BATCH_TOKENS:
        oid = object_id(n)
        for relative, builder in (
            (f"records/accessions/{LOT_ID}/objects/{oid}.json", object_record),
            (f"records/accessions/{LOT_ID}/technical/{oid}.json", technical_record),
            (f"records/accessions/{LOT_ID}/rights/{LOT_ID}.RIGHTS.{n:03d}.json", rights_record),
        ):
            record = finalize(builder(n, lot), relative)
            files[relative] = (json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        files[f"records/accessions/{LOT_ID}/public/{oid}.md"] = entry_markdown(n, lot).encode("utf-8")
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify the outputs without writing")
    parser.add_argument("--inventories", action="store_true", help="add this batch's identity and relation rows")
    args = parser.parse_args(argv)
    if args.inventories:
        update_inventories()
        return 0
    files = outputs()
    stale = []
    for relative, data in sorted(files.items()):
        path = ROOT / relative
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(relative)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    if stale:
        print("Assembly O4 records are stale:\n" + "\n".join(f"- {item}" for item in stale))
        return 1
    print(f"Assembly O4 records {'verified' if args.check else 'written'}: {len(files)} files")
    return 0


# ---------------------------------------------------------------------------
# Public entities


CONSTRUCTED_RECORD_IDS = {
    *(work_id(n) for n in BATCH_TOKENS),
    *(f"6529NM-REL-{REL_FIRST + index:04d}" for index in range(len(BATCH_TOKENS))),
}


def relation_keys() -> list[tuple[str, str]]:
    return [
        (f"6529NM-REL-{REL_FIRST + index:04d}", f"ARTIST_CREATES_WORK|{WORKS[n]['artist_id']}|{work_id(n)}")
        for index, n in enumerate(BATCH_TOKENS)
    ]


def update_inventories() -> None:
    """Add this batch's identity, typed-reference and relation rows, once each."""

    identity_path = ROOT / "schemas" / "public-entity-identity-inventory.json"
    relation_path = ROOT / "schemas" / "public-relation-identity-inventory.json"
    sources = load(PATHS["sources"])
    by_object = {row["object_id"]: row for row in sources["objects"]}
    identity = json.loads(identity_path.read_text(encoding="utf-8"))
    bindings = identity["identity_bindings"]
    works = {row["entity_id"] for row in bindings["WORK"]}
    observations = {row["entity_id"] for row in bindings["WORK_LIFECYCLE_OBSERVATION"]}
    typed = {row["target_id"] for row in identity["typed_reference_registry"]}
    for n in BATCH_TOKENS:
        oid = object_id(n)
        if work_id(n) not in works:
            bindings["WORK"].append({"source_key": oid, "entity_id": work_id(n)})
        if observation_id(n) not in observations:
            bindings["WORK_LIFECYCLE_OBSERVATION"].append({"source_key": f"{work_id(n)}:accession_review_in_progress", "entity_id": observation_id(n)})
        caip19 = by_object[oid]["caip19"]
        if caip19.split("/")[1].startswith("erc721:") and f"{oid}.TOKEN" not in typed:
            identity["typed_reference_registry"].append({
                "registry_id": "PUBLIC_TYPED_REFERENCE_REGISTRY_V1",
                "target_id": f"{oid}.TOKEN",
                "reference_type": "manifestation",
                "target_type": "ERC721_TOKEN_MANIFESTATION",
                "authoritative_record_id": oid,
                "authoritative_record_type": "WORK_DESCRIPTION",
                "caip19": caip19,
            })
    bindings["WORK"].sort(key=lambda row: row["entity_id"])
    bindings["WORK_LIFECYCLE_OBSERVATION"].sort(key=lambda row: row["entity_id"])
    identity_path.write_text(json.dumps(identity, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    relations = json.loads(relation_path.read_text(encoding="utf-8"))
    present = {row["relation_id"] for row in relations["relation_bindings"]}
    for relation_id, key in relation_keys():
        if relation_id not in present:
            relations["relation_bindings"].append({"relation_id": relation_id, "source_key": key})
    relations["relation_bindings"].sort(key=lambda row: row["relation_id"])
    relation_path.write_text(json.dumps(relations, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Assembly O4 inventory rows present")


def add_records(m: Any, records: dict[str, Any], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any]) -> None:
    """Add the forty O4 Work entities and their creator relations, review pending."""

    lot = Lot()
    observed = lot.sources["observed_at"]
    gaa_ref = evidence("Gift acceptance authorization", PATHS["gaa"], lot.accepted_at, "B")
    custody_ref = evidence("Delivery receipts and custody at one finalized block for all 160 scheduled tokens", PATHS["custody"], lot.custody_observed_at, "A")
    sources_ref = evidence("Metadata and media digests, decoding and dependencies for batch O4", PATHS["sources"], observed, "C")
    wave_ref = evidence("Wave decision 1623969 readback", PATHS["wave_observation"], lot.wave["observed_at"], "B")

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"duplicate Assembly O4 projection: {relative}")
        payload.update(
            created_at=CONSTRUCTED_AT,
            observed_at=CONSTRUCTED_AT,
            constructor={"id": CONSTRUCTOR_ID, "role": "constructor", "observed_at": CONSTRUCTED_AT},
        )
        if isinstance(payload.get("status_observation"), dict):
            payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
        records[relative] = m.finalize(payload, relative, False, None)

    for index, n in enumerate(BATCH_TOKENS):
        entry = WORKS[n]
        oid = object_id(n)
        wid = work_id(n)
        source = lot.source_objects[oid]
        object_ref = evidence("Object record", f"records/accessions/{LOT_ID}/objects/{oid}.json", CONSTRUCTED_AT, "B")
        entry_ref = evidence("Object entry", f"records/accessions/{LOT_ID}/public/{oid}.md", CONSTRUCTED_AT, "E")
        date_display, earliest, latest, status, basis = entry["date"]
        date_refs = [evidence("Token metadata", gateway(source["metadata"]["token_uri"]) if not source["metadata"]["secondary_source"] else gateway(source["metadata"]["fetched_from"]), source["metadata"]["fetched_at"].replace("+00:00", "Z"), "D" if source["metadata"]["secondary_source"] else "B", notes=basis)]
        date_refs += [evidence(label.replace("*", ""), url, CONSTRUCTED_AT, cls) for label, url, cls in entry["sources"] if status != "not_established"]
        references = [LOT_ID, oid, GAA_ID, entry["artist_id"], WAVE_OBSERVATION_ID]
        manifestations = []
        if source["token_standard"] == "ERC-721":
            manifestations.append(m.governed_typed_reference(identity_inventory, "manifestation", f"{oid}.TOKEN", oid, [custody_ref], source_status="verified"))
        profile = {
            "profile_type": "WORK",
            "title": title_of(n, lot),
            "creator_entity_ids": [entry["artist_id"]],
            "creation_date": {"display": date_display, "status": status, "earliest": earliest, "latest": latest, "evidence_refs": date_refs},
            "medium": entry["medium"],
            "work_lifecycle_status": "accession_review_in_progress",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "selected_by_museum_wave", "as_of": lot.accepted_at, "evidence_refs": [gaa_ref, wave_ref]},
            "mint_fact": {"status": "verified", "as_of": lot.custody_observed_at, "evidence_refs": [custody_ref], "notes": f"The token exists on Ethereum and was held by the Museum at finalized block {lot.finalized_block}."},
            "collection_membership": {"status": "not_in_collection", "collection_entity_id": None, "accession_entity_ids": [], "source_record_ids": [LOT_ID, oid], "evidence_refs": [gaa_ref, object_ref]},
            "project_or_series_entity_ids": [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [],
            "lifecycle_observations": [m.lifecycle_observation(
                observation_id(n), "accession_review_in_progress", "accession_review_in_progress", lot.accepted_at,
                [GAA_ID, WAVE_OBSERVATION_ID], "Formally accepted as part of the Assembly gift and received at networkmuseum.6529.eth.", [gaa_ref, custody_ref],
            )],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [object_ref])],
            "manifestation_references": manifestations,
            "identity_boundary": "The photograph, its token, the Museum's title, its copyright and the accession are separate records.",
            "evidence_refs": [entry_ref, object_ref, sources_ref],
        }
        relative, payload = m.entity(wid, "WORK", title_of(n, lot), wid, f"/museum/network/works/{wid}", lot.accepted_at, profile, references, [object_ref, entry_ref, custody_ref, sources_ref])
        finish(relative, payload)
        key = m.semantic_relation_key("ARTIST_CREATES_WORK", entry["artist_id"], wid, {})
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f"missing or repeated Assembly O4 relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], "ARTIST_CREATES_WORK", entry["artist_id"], wid, {"role": "creator"}, lot.accepted_at, [oid, GAA_ID], [object_ref, sources_ref])
        finish(relative, payload)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
