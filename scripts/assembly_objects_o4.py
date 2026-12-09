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

``add_records`` adds the forty Work entities, accessioned into the permanent
Collection, with their ``ARTIST_CREATES_WORK``, ``ACCESSION_ADMITS_WORK`` and
``COLLECTION_CONTAINS_WORK`` relations, and extends the shared accession entity
``6529NM-ACC-ENT-0006`` and the Collection.  Series and the Curated
Acquisition link the Works in the curatorial module, which runs after this one.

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
from assembly_objects_o4_catalogue import CREDIT_BASIS, WORKS
from assembly_provenance import cite, provenance_line

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
LOT_ID = "6529NM.2026.007"
LOT_DIR = ROOT / "records" / "accessions" / LOT_ID
BATCH_TOKENS = tuple(sorted(WORKS))
CONSTRUCTOR_ID = "claude-task:assembly-objects-o4-2026-11-29"
# Scope name for a migration that replays each Assembly batch's review state separately.
ACTOR = CONSTRUCTOR_ID
# Construction of this batch's records began after the condition check.
CONSTRUCTED_AT = "2026-11-29T14:40:00.000Z"
GAA_ID = f"{LOT_ID}.GAA-01"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
WAVE_OBSERVATION_ID = "6529NM-WAVE-OBS-2026-11-29-004"
GOVERNANCE_DECISION_ID = "6529NM-GOV-1623969"
PROPOSAL_ID = "6529NM-PG-2026-004"
WAVE_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
MUSEUM_ADDRESS = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
DONOR_ADDRESS = "0x6daa633c23615a29471deafae351727867e7dad1"
INSTITUTION = "6529NM-I-0001"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
REL_FIRST = 2250  # O4 relation block 2250-2499
PATHS = {
    "custody": "evidence/assembly-collection-custody/summary.json",
    "wave": "evidence/assembly-collection-wave/summary.json",
    "deed": "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signature.json",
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
CREDIT = "Gift of punk6529, 2026"
CONTRACT_KIND = {
    "eip1167_clone": "an EIP-1167 minimal clone whose implementation cannot change",
    "eip1967_proxy": "an EIP-1967 proxy",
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
    if source["schedule_number"] == 107:
        return primary_media(source)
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
    if n == 104:
        parts = ["HTML page", "cover image " + parts[0]]
    return "; ".join(parts)


def token_line(source: dict[str, Any]) -> str:
    standard = source["token_standard"]
    return f"Ethereum {standard} token"


def date_label(n: int) -> str:
    entry = WORKS[n]
    return "n.d." if entry["date"][3] == "not_established" else entry["date"][0]


def credit_line(n: int, lot: Lot) -> str:
    return CREDIT


def title_of(n: int, lot: Lot) -> str:
    # A catalogue "title" overrides the token's name: a title in square
    # brackets is the Museum's description of a work whose own title is not
    # recorded, and the list of works, the entry and the Work use it alike.
    if WORKS[n].get("title"):
        return WORKS[n]["title"]
    source = lot.source_objects[object_id(n)]
    return (source["metadata_name"] or source["schedule_title"]).strip()


def styled_title(title: str) -> str:
    return title if title.startswith("[") else f"*{title}*"


def rights_statement_text(source: dict[str, Any]) -> list[str]:
    out = []
    for row in source["metadata"]["rights_statements"]:
        if row["field"] == "properties.licence":
            out.append(f"Licence document linked in the metadata: {row['value']}")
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
    fields = {row["field"] for row in source["metadata"]["rights_statements"]}
    if fields - {"properties.licence"}:
        return f"{creator_name(n)} (token metadata: {'; '.join(statements)})"
    if statements:
        licence = next(row["value"] for row in source["metadata"]["rights_statements"] if row["field"] == "properties.licence")
        return f"Not stated in the token metadata, which links a licence document at {licence}"
    return "Not stated in the token metadata"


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
    if n == 104:
        # The gateway every URL of the book names refused requests on 29 November 2026.
        values.update(metadata="amber", dependencies="red", rendering="red", behavior="red")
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
        parts.append(
            "All 635 files the book loads were retrieved by CID through another IPFS gateway and hashed. The gateway named in "
            "the token URI, the page and every file URL, theendings.mypinata.cloud, answered HTTP 403 (account disabled) on "
            "29 November 2026, so the book does not open from its own URLs."
        )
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
        return (
            "Token verified and every file held with its digest. The book does not open from its published URLs: the "
            "gateway they name is disabled. Display needs the Museum's copies served by CID."
        )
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
        evidence("Delivery and custody of the 160 works in the gift", PATHS["custody"], lot.custody_observed_at, "A"),
        evidence("Token metadata and media, with their digests, 29 November 2026", PATHS["sources"], observed, "C"),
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

    display = "The Museum displays every work it holds, under its display rule."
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
             if no_physical_copy else "No print right is granted; print rights stay with the copyright holder."),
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
        {"state": "authorized", "observed_at": lot.wave["observed_at"], "evidence_refs": [GOVERNANCE_DECISION_ID, WAVE_OBSERVATION_ID]},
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
        items.append("The contract is an EIP-1967 proxy; whether its implementation can be replaced, and who can reset token URIs, was not tested.")
    if n == 104:
        items.append("Whether the files stay pinned on IPFS after the dedicated gateway theendings.mypinata.cloud was disabled is unknown; the Museum holds copies with digests.")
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
            "claim_type": "attribution" if entry.get("attribution") else "source_credit",
            "evidence_class": "D" if entry.get("attribution") else "B",
            "preferred_name": creator,
            "source_refs": [GAA_ID, entry["artist_id"]],
        },
        "medium": f"{medium_text(n, source)}; {source['token_standard']} token on Ethereum",
        "credit_line": credit_line(n, lot),
        "chain_identity": chain_identity(n, lot),
        "title_binding": title_binding(n, lot),
        "claims": {
            "artist_statement": (
                entry["attribution"] if entry.get("attribution") else f"Attribution to {creator}: {CREDIT_BASIS[n]}"
            ),
            "documented_fact": (entry["date"][4] if entry["date"][3] == "not_established" else f"Date: {entry['date'][0]}. {entry['date'][4]}"),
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
        "copyright. The Museum displays every work it holds, under its display rule."
    )
    if statements:
        basis += " The token metadata states: " + "; ".join(value.rstrip(".") for value in statements) + "."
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
        "6529NM-ART-0193": "ahmet-sel", "6529NM-ART-0195": "eman-ali",
    }
    slug = slug_by_artist.get(WORKS[n]["artist_id"])
    if slug and (LOT_DIR / "public" / "artists" / f"{slug}-artist-practice.md").is_file():
        return f"artists/{slug}-artist-practice.md"
    return None


def media_link_label(row: dict[str, Any]) -> str:
    kind = row["content_type"].split(";")[0]
    if kind.startswith("video/"):
        return "token video"
    if kind == "text/html":
        return "book page"
    return "token image"


def medium_text(n: int, source: dict[str, Any]) -> str:
    """The medium line as printed: the work's medium, then the file a visitor sees."""

    entry = WORKS[n]
    if entry.get("medium_full"):
        return entry["medium_full"]
    image = image_media(source)
    decode = image["decode"]
    kind = {"image/jpeg": "JPEG", "image/png": "PNG"}[image["content_type"].split(";")[0]]
    return f"{entry['medium']}; digital image ({kind}), {thousands(decode['width'])} × {thousands(decode['height'])} px"


def copyright_line(source: dict[str, Any]) -> str | None:
    for row in source["metadata"]["rights_statements"]:
        value = row["value"].strip().rstrip(".")
        if row["field"] == "attributes.Copyright":
            value = value if value.startswith("©") else f"© {value}"
        elif row["field"] == "description" and value.startswith("Copyright:"):
            value = value.removeprefix("Copyright:").strip()
        else:
            continue
        return value.replace(" All Rights Reserved", ". All rights reserved.")
    return None


def entry_markdown(n: int, lot: Lot) -> str:
    entry = WORKS[n]
    oid = object_id(n)
    source = lot.source_objects[oid]
    title = title_of(n, lot)
    media = primary_media(source)
    lines = [f"# {title}", ""]
    artist_line = entry.get("artist_line") or creator_name(n)
    name, _, rest = artist_line.partition(" (")
    tombstone = [f"**{name}**" + (f" ({rest}" if rest else ""), f"{styled_title(title)}, {date_label(n)}"]
    if entry.get("series") and entry["series"] != title:
        tombstone.append(f"From *{entry['series']}*")
    tombstone.append(medium_text(n, source))
    if entry.get("edition"):
        tombstone.append(entry["edition"])
    tombstone.append(f"{source['token_standard']} token {source['token_id']} on Ethereum")
    tombstone.append(f"Accession number {oid}")
    tombstone.append(CREDIT)
    lines.append("  \n".join(tombstone))
    lines += ["", entry["label"], "", "## Record", ""]
    record = [f"**Image description:** {entry['alt']}", f"**Acquisition:** The Assembly Collection, {LOT_ID}"]
    notice = copyright_line(source)
    if notice:
        record.append(f"**Copyright:** {notice}")
    etherscan = f"https://etherscan.io/nft/{source['contract']['address']}/{source['token_id']}"
    links = [f"[token on Etherscan]({etherscan})"]
    if n == 104:
        cid_metadata = source["metadata"]["token_uri"].split("/ipfs/", 1)[1]
        cid_page = media["source_uri"].split("/ipfs/", 1)[1]
        links += [
            f"[token metadata](https://ipfs.filebase.io/ipfs/{cid_metadata})",
            f"[book page](https://ipfs.filebase.io/ipfs/{cid_page})",
        ]
        token = ", ".join(links) + ". The token names theendings.mypinata.cloud, which refused requests on 29 November 2026."
    elif n == 107:
        links += [
            f"[token metadata, OpenSea's copy]({source['metadata']['fetched_from']})",
            f"[token image, OpenSea's stored copy]({media['source_uri']})",
        ]
        token = ", ".join(links) + ". The token's own metadata on Arweave returned 404 on 29 November 2026."
    else:
        media_uri = media["source_uri"]
        media_url = gateway(media_uri) if media_uri.startswith(("ipfs://", "https://")) else gateway("ipfs://" + media_uri)
        links += [f"[token metadata]({gateway(source['metadata']['token_uri'])})", f"[{media_link_label(media)}]({media_url})"]
        licence = [row["value"] for row in source["metadata"]["rights_statements"] if row["field"] == "properties.licence"]
        if licence:
            links.append(f"[licence]({gateway(licence[0])})")
        token = ", ".join(links)
    record.append(f"**Token:** {token}")
    record.append(provenance_line(oid))
    documentation = (
        f"[object record](../objects/{oid}.json), [technical and condition record](../technical/{oid}.json), "
        f"[rights record](../rights/{LOT_ID}.RIGHTS.{n:03d}.json)"
    )
    study = study_link(n)
    if study:
        documentation += f", [artist study]({study})"
    record.append(f"**Documentation:** {documentation}")
    # A source may carry a note printed after its link, as (label, url, class, note).
    outside = [f"[{source[0]}]({source[1]})" + (f", {source[3]}" if len(source) > 3 else "") for source in entry["sources"]]
    record.append(cite("**Sources:** the token metadata" + ("; " + "; ".join(outside) if outside else "") + "."))
    lines.append("  \n".join(record))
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


ACCESSION_ENTITY = "6529NM-ACC-ENT-0006"
COLLECTION = "6529NM-C-0001"
# O4 relation block 2250-2499; the media stream keeps 2440-2499.
RELATION_BASE = {"ARTIST_CREATES_WORK": 2250, "ACCESSION_ADMITS_WORK": 2290, "COLLECTION_CONTAINS_WORK": 2330}


def relation_keys() -> list[tuple[str, str]]:
    rows = []
    for index, n in enumerate(BATCH_TOKENS):
        sources = {
            "ARTIST_CREATES_WORK": WORKS[n]["artist_id"],
            "ACCESSION_ADMITS_WORK": ACCESSION_ENTITY,
            "COLLECTION_CONTAINS_WORK": COLLECTION,
        }
        for relation_type, base in RELATION_BASE.items():
            rows.append((f"6529NM-REL-{base + index:04d}", f"{relation_type}|{sources[relation_type]}|{work_id(n)}"))
    return rows


def _array_end(text: str, key: str) -> int:
    """Return the index of the closing bracket of the JSON array under ``key``."""

    cursor = text.index(f'"{key}"')
    cursor = text.index("[", cursor)
    depth = 0
    in_string = False
    escaped = False
    for index in range(cursor, len(text)):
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
        elif char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError(f"unterminated array {key}")


def _append(text: str, key: str, blocks: list[str]) -> str:
    """Append preformatted elements to a JSON array without reformatting the file."""

    if not blocks:
        return text
    close = _array_end(text, key)
    last = text.rindex("}", 0, close) + 1
    return text[:last] + "".join("," + block for block in blocks) + text[last:]


def update_inventories() -> None:
    """Add this batch's identity, typed-reference and relation rows, once each.

    The rows are appended as text so that the rest of each governed file keeps
    its formatting and parallel batches merge cleanly.
    """

    identity_path = ROOT / "schemas" / "public-entity-identity-inventory.json"
    relation_path = ROOT / "schemas" / "public-relation-identity-inventory.json"
    sources = load(PATHS["sources"])
    by_object = {row["object_id"]: row for row in sources["objects"]}
    text = identity_path.read_text(encoding="utf-8")
    identity = json.loads(text)
    bindings = identity["identity_bindings"]
    works = {row["entity_id"] for row in bindings["WORK"]}
    observations = {row["entity_id"] for row in bindings["WORK_LIFECYCLE_OBSERVATION"]}
    typed = {row["target_id"] for row in identity["typed_reference_registry"]}
    work_rows, observation_rows, typed_rows = [], [], []
    for n in BATCH_TOKENS:
        oid = object_id(n)
        if work_id(n) not in works:
            work_rows.append(f'\n      {{"source_key": "{oid}", "entity_id": "{work_id(n)}"}}')
        if observation_id(n) not in observations:
            observation_rows.append(f'\n      {{"source_key":"{work_id(n)}:accessioned","entity_id":"{observation_id(n)}"}}')
        caip19 = by_object[oid]["caip19"]
        if caip19.split("/")[1].startswith("erc721:") and f"{oid}.TOKEN" not in typed:
            typed_rows.append(
                "\n    {\n"
                '      "registry_id": "PUBLIC_TYPED_REFERENCE_REGISTRY_V1",\n'
                f'      "target_id": "{oid}.TOKEN",\n'
                '      "reference_type": "manifestation",\n'
                '      "target_type": "ERC721_TOKEN_MANIFESTATION",\n'
                f'      "authoritative_record_id": "{oid}",\n'
                '      "authoritative_record_type": "WORK_DESCRIPTION",\n'
                f'      "caip19": "{caip19}"\n'
                "    }"
            )
    aliases = {row["alias"] for row in identity["work_aliases"]}
    alias_rows = [
        f'\n    {{"alias": "{object_id(n)}", "canonical_entity_id": "{work_id(n)}", "alias_kind": "accession_object"}}'
        for n in BATCH_TOKENS
        if object_id(n) not in aliases
    ]
    accession_rows = []
    if LOT_ID not in {row["source_key"] for row in bindings["ACCESSION"]}:
        accession_rows.append(f'\n      {{"source_key": "{LOT_ID}", "entity_id": "{ACCESSION_ENTITY}"}}')
    text = _append(text, "work_aliases", alias_rows)
    text = _append(text, "typed_reference_registry", typed_rows)
    # The WORK, WORK_LIFECYCLE_OBSERVATION and ACCESSION arrays sit inside identity_bindings.
    head, tail = text.split('"identity_bindings"', 1)
    tail = _append(tail, "WORK", work_rows)
    tail = _append(tail, "WORK_LIFECYCLE_OBSERVATION", observation_rows)
    tail = _append(tail, "ACCESSION", accession_rows)
    text = head + '"identity_bindings"' + tail
    json.loads(text)
    identity_path.write_bytes(text.encode("utf-8"))
    text = relation_path.read_text(encoding="utf-8")
    present = {row["relation_id"] for row in json.loads(text)["relation_bindings"]}
    blocks = []
    for relation_id, key in relation_keys():
        if relation_id not in present:
            blocks.append(
                "\n                              {\n"
                f'                                  "relation_id":  "{relation_id}",\n'
                f'                                  "source_key":  "{key}"\n'
                "                              }"
            )
    text = _append(text, "relation_bindings", blocks)
    json.loads(text)
    relation_path.write_bytes(text.encode("utf-8"))
    print("Assembly O4 inventory rows present")


def add_records(m: Any, records: dict[str, Any], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any], review_arguments: dict[str, Any] | None = None) -> None:
    """Add the forty O4 Works and their relations, and amend the shared accession and Collection.

    ``6529NM-ACC-ENT-0006`` is shared by the four Assembly object batches: the
    module creates it when no batch has yet, and otherwise adds its Works to the
    existing record, so the batches can run in any order.  It extends the
    Collection's ``admitted_work_entity_ids`` the same way.
    """

    lot = Lot()
    if not lot.accessioned:
        raise ValueError("Assembly O4 Works need accession certificate 6529NM-ACC-2026-007")
    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    accessioned_at = lot.accessioned_at
    observed = lot.sources["observed_at"]
    certificate_ref = evidence("Accession certificate", PATHS["certificate"], accessioned_at, "B")
    statement_ref = evidence("Accession statement", f"records/accessions/{LOT_ID}/accession-statement.json", accessioned_at, "B")
    custody_ref = evidence("Delivery and custody of the 160 works in the gift", PATHS["custody"], lot.custody_observed_at, "A")
    sources_ref = evidence("Token metadata and media, with their digests, 29 November 2026", PATHS["sources"], observed, "C")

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
        records[relative] = m.finalize(payload, relative, **args)

    def relation(relation_type: str, source: str, target: str, qualifier: dict[str, Any], refs: list[str], evidence_refs: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(relation_type, source, target, qualifier)
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f"missing or repeated Assembly O4 relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], relation_type, source, target, qualifier, accessioned_at, refs, evidence_refs)
        finish(relative, payload)

    works = [work_id(n) for n in BATCH_TOKENS]
    for n in BATCH_TOKENS:
        entry = WORKS[n]
        oid = object_id(n)
        wid = work_id(n)
        aid = entry["artist_id"]
        source = lot.source_objects[oid]
        if m.resolve_identity_ids(identity_inventory, "WORK", [oid]) != [wid]:
            raise ValueError(f"{oid}: identity inventory does not bind {wid}")
        object_ref = evidence("Object record", f"records/accessions/{LOT_ID}/objects/{oid}.json", CONSTRUCTED_AT, "B")
        entry_ref = evidence("Object entry", f"records/accessions/{LOT_ID}/public/{oid}.md", CONSTRUCTED_AT, "E")
        date_display, earliest, latest, status, basis = entry["date"]
        metadata = source["metadata"]
        date_refs = [evidence(
            "Token metadata" + (" (OpenSea's cache)" if metadata["secondary_source"] else ""),
            gateway(metadata["fetched_from"] if metadata["secondary_source"] else metadata["token_uri"]),
            metadata["fetched_at"].replace("+00:00", "Z"),
            "D" if metadata["secondary_source"] else "B",
            notes=basis,
        )]
        if status != "not_established":
            date_refs += [evidence(label.replace("*", ""), url, CONSTRUCTED_AT, cls) for label, url, cls, *_note in entry["sources"]]
        title_basis = None
        if entry.get("title_basis"):
            # Where the title comes from, in the shape of the date's evidence.
            title_note, title_sources = entry["title_basis"]
            title_basis = {"evidence_refs": [evidence(
                "Token metadata" + (" (OpenSea's cache)" if metadata["secondary_source"] else ""),
                gateway(metadata["fetched_from"] if metadata["secondary_source"] else metadata["token_uri"]),
                metadata["fetched_at"].replace("+00:00", "Z"),
                "D" if metadata["secondary_source"] else "B",
                notes=title_note,
            )] + [evidence(label.replace("*", ""), url, CONSTRUCTED_AT, cls) for label, url, cls in title_sources]}
        manifestations = []
        if source["token_standard"] == "ERC-721":
            manifestations.append(m.governed_typed_reference(identity_inventory, "manifestation", f"{oid}.TOKEN", oid, [custody_ref], source_status="verified"))
        profile = {
            "profile_type": "WORK",
            "title": title_of(n, lot),
            "creator_entity_ids": [aid],
            "creation_date": {"display": date_display, "status": status, "earliest": earliest, "latest": latest, "evidence_refs": date_refs},
            "medium": medium_text(n, source),
            "work_lifecycle_status": "accessioned",
            "current_museum_relation": {"museum_entity_id": INSTITUTION, "relation_status": "permanent_collection", "as_of": accessioned_at, "evidence_refs": [certificate_ref]},
            "mint_fact": {
                "status": "verified",
                "as_of": lot.custody_observed_at,
                "evidence_refs": [custody_ref],
                "notes": "Minted before the gift; held by the Museum since 29 November 2026.",
            },
            "collection_membership": {"status": "permanent_collection", "collection_entity_id": COLLECTION, "accession_entity_ids": [ACCESSION_ENTITY], "source_record_ids": [LOT_ID, CERTIFICATE_ID], "evidence_refs": [certificate_ref]},
            "project_or_series_entity_ids": [],
            "acquisition_entity_ids": [],
            "program_entity_ids": [GIFT_PROGRAM],
            "accession_entity_ids": [ACCESSION_ENTITY],
            "lifecycle_observations": [m.lifecycle_observation(
                observation_id(n), "accessioned_into_permanent_collection", "accessioned", accessioned_at,
                [CERTIFICATE_ID, oid], "Accessioned with The Assembly Collection, gift of punk6529.", [certificate_ref],
            )],
            "component_references": [m.authoritative_typed_reference("component", oid, "WORK_DESCRIPTION", [object_ref])],
            "manifestation_references": manifestations,
            "identity_boundary": f"{title_of(n, lot)}, held by the Museum as {source['token_standard']} token {source['token_id']} on Ethereum.",
            "evidence_refs": [entry_ref, object_ref, sources_ref],
        }
        if title_basis is not None:
            profile["title_basis"] = title_basis
        references = [LOT_ID, oid, GAA_ID, CERTIFICATE_ID, aid, ACCESSION_ENTITY, COLLECTION, GIFT_PROGRAM]
        relative, payload = m.entity(wid, "WORK", title_of(n, lot), wid, f"/museum/network/works/{wid}", accessioned_at, profile, references, [entry_ref, object_ref, certificate_ref, sources_ref])
        finish(relative, payload)
        relation("ARTIST_CREATES_WORK", aid, wid, {"role": "creator"}, [oid, GAA_ID], [object_ref, sources_ref])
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
        records[accession_path] = m.finalize(payload, accession_path, **args)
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
        relative, payload = m.entity(ACCESSION_ENTITY, "ACCESSION", "The Assembly Collection, gift of punk6529", None, None, accessioned_at, profile, [CERTIFICATE_ID, LOT_ID, GAA_ID, *works], [statement_ref, certificate_ref, custody_ref])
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
    records[collection_path] = m.finalize(payload, collection_path, False, None)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(main())
