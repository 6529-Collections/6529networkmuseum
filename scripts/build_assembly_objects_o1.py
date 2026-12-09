#!/usr/bin/env python3
"""Build the object, technical and rights records and the object entries for Assembly batch O1.

Batch O1 is the 52 works of lot 6529NM.2026.007 on the OpenSea Shared Storefront, schedule items 108 to 159.
For each work the builder writes:

* ``objects/6529NM.2026.007.NNN.json``: the WORK_DESCRIPTION object record;
* ``technical/6529NM.2026.007.NNN.json``: the CONDITION_REPORT with the technical record and condition check;
* ``rights/6529NM.2026.007.RIGHTS.NNN.json``: the RIGHTS_STATEMENT;
* ``public/6529NM.2026.007.NNN.md``: the object entry (tombstone, label, alt text).

Inputs are the lot shell (gift acceptance authorization, custody evidence, Wave status observation), the
storefront technical evidence and the catalogue text in ``assembly_objects_o1_catalogue.py``.  ``--check``
verifies the committed bytes without writing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
import sys

from Crypto.Hash import keccak

from canonical import canonicalize
import assembly_objects_o1_catalogue as catalogue
from assembly_provenance import cite, provenance_line


ROOT = Path(__file__).resolve().parents[1]
LOT = "6529NM.2026.007"
LOT_DIR = f"records/accessions/{LOT}"
GAA_ID = f"{LOT}.GAA-01"
GAA_PATH = f"{LOT_DIR}/gift-acceptance-authorization.json"
CERTIFICATE_ID = "6529NM-ACC-2026-007"
CERTIFICATE_PATH = f"{LOT_DIR}/accession-certificate.json"
WAVE_OBS_PATH = "records/proposed-gifts/6529NM-PG-2026-004/wave-status-observation.json"
CUSTODY_PATH = "evidence/assembly-collection-custody/summary.json"
STOREFRONT_DIR = "evidence/assembly-collection-opensea-storefront"
STOREFRONT_PATH = f"{STOREFRONT_DIR}/summary.json"
PROPOSAL_PART_ARTISTS = "records/proposed-gifts/6529NM-PG-2026-004/public/wave-storm/03-documentary-archives-and-moving-images.md"
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"
CONSTRUCTOR = "claude-task:assembly-objects-o1-2026-11-29"
# Observed UTC clock when this batch's records were constructed; the lifecycle events keep their own times.
CONSTRUCTED_AT = "2026-11-29T15:30:00Z"
NUMBERS = range(108, 160)
JCS_ID = "0x886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044"
ZERO32 = "0x" + "0" * 64
SCHEMA_IDS = {
    "WORK_DESCRIPTION": "0x5bb3543c4c007f4396474b74ec81dd8bca13028b6d945020e4b48ff236b26a3c",
    "CONDITION_REPORT": "0x858704877558aaf0b797c652bf8620387145320c89bc6b31b997be9073b65e44",
    "RIGHTS_STATEMENT": "0xdfdea1c86219c12e182b4023d399be35bd5602461ef1dc727784c18d7742b967",
}
MUSEUM = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
DONOR = "0x6daa633c23615a29471deafae351727867e7dad1"
CREDIT = "Gift of punk6529, 2026"
DISPLAY_RULE = "6529NM-COLLECTION-DISPLAY-01"
WAVE_DROP_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
PRESENTATION_MANIFEST_URI = GITHUB + f"{LOT_DIR}/public/presentation-manifest.json"
ARTISTS = {
    "matthew-porter": "6529NM-ART-0104",
    "samedixs": "6529NM-ART-0196",
    "ben-zank": "6529NM-ART-0103",
    "alejandro-cartagena": "6529NM-ART-0150",
    "poulomi-basu": "6529NM-ART-0141",
    "grayson-lauffenburger": "6529NM-ART-0171",
    "michelle-viljoen": "6529NM-ART-0184",
    "claudia-pawlak": "6529NM-ART-0181",
    "mickey-smith": "6529NM-ART-0151",
    "michael-christopher-brown": "6529NM-ART-0143",
    "hans-kemp": "6529NM-ART-0153",
    "luiz-braga": "6529NM-ART-0154",
    "kris-graves": "6529NM-ART-0142",
    "daniel-gordon": "6529NM-ART-0102",
}
RIGHTS_HOLDERS = {
    "alejandro-cartagena": "Alejandro Cartagena, for the archive, its digitization and the token; the photographer of the original print is not identified. The gift does not transfer copyright.",
    "samedixs": "Yener Torun. The account samedixs.eth issued the token. The gift does not transfer copyright.",
}


def load(relative: str) -> object:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def sha256_file(relative: str) -> str:
    return "sha256:" + hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()


def keccak256(value: bytes) -> str:
    digest = keccak.new(digest_bits=256)
    digest.update(value)
    return "0x" + digest.hexdigest()


def object_id(number: int) -> str:
    return f"{LOT}.{number:03d}"


def evidence(label: str, relative: str, observed_at: str, evidence_class: str, *, url: str | None = None, digest: str | None = None) -> dict[str, object]:
    ref: dict[str, object] = {
        "label": label,
        "uri": url or GITHUB + relative,
        "observed_at": observed_at,
        "evidence_class": evidence_class,
    }
    if digest or relative:
        ref["sha256"] = digest or sha256_file(relative)
    return ref


def envelope(payload: dict[str, object], relative: str) -> dict[str, object]:
    payload["payload_sha256"] = "sha256:" + "0" * 64
    payload["payload_sha256"] = "sha256:" + hashlib.sha256(canonicalize(payload)).hexdigest()
    record_type = str(payload["record_type"])
    effective = int(datetime.fromisoformat(str(payload["effective_at"]).replace("Z", "+00:00")).timestamp())
    return {
        "$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json",
        "envelope": {
            "contentHash": {"algorithm": 1, "canonicalizationId": JCS_ID, "digest": keccak256(canonicalize(payload))},
            "effectiveAt": effective,
            "recordType": record_type,
            "schemaId": payload["schema_id"],
            "signatureHash": {"algorithm": 2, "canonicalizationId": JCS_ID, "digest": ZERO32},
            "signatureScheme": ZERO32,
            "subjectId": keccak256(f"6529networkmuseum.subject.{record_type.lower()}.v1:{payload['record_id']}".encode("utf-8")),
            "uri": GITHUB + relative,
        },
        "payload": payload,
    }


def common(record_type: str, record_id: str, observed_at: str, references: list[str], source_ids: list[str]) -> dict[str, object]:
    return {
        "record_id": record_id,
        "record_type": record_type,
        "schema_id": SCHEMA_IDS[record_type],
        "subject_id": record_id,
        "visibility": "public",
        "record_version": "1.0.0",
        "created_at": CONSTRUCTED_AT,
        "observed_at": observed_at,
        "effective_at": CONSTRUCTED_AT,
        "constructor": {"id": CONSTRUCTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT},
        "reviewer": None,
        "record_status": "review_pending",
        "review_status": "pending_independent_review",
        "payload_sha256": "sha256:" + "0" * 64,
        "references": references,
        "source": {"source_record_ids": source_ids},
    }


def short_hash(value: str) -> str:
    digest = value.removeprefix("sha256:")
    return f"{digest[:8]}…{digest[-4:]}"


def file_description(check: dict[str, object]) -> str:
    kind = {"JPEG": "JPEG", "PNG": "PNG"}[str(check["format"])]
    profile = check.get("icc_profile_description") or "no embedded profile"
    text = f"{kind}, {check['width']} × {check['height']} pixels, {check['mode']} with an {profile} profile, {int(check['bytes']):,} bytes"
    return text


def build() -> dict[str, bytes]:
    gaa = load(GAA_PATH)["payload"]
    certificate = load(CERTIFICATE_PATH)["payload"]
    bindings = {binding["object_id"]: binding for binding in certificate["title_bindings"]}
    accessioned_at = certificate["effective_at"]
    wave = load(WAVE_OBS_PATH)["payload"]
    custody = load(CUSTODY_PATH)
    storefront = load(STOREFRONT_PATH)
    works = {work["n"]: work for work in catalogue.WORKS}
    if sorted(works) != list(NUMBERS):
        raise ValueError("the catalogue must hold exactly items 108-159")
    assets = {asset["object_id"]: asset for asset in gaa["assets"]}
    receipts = {}
    for receipt in gaa["custody_receipts"]:
        for log in receipt["logs"]:
            receipts[log["object_id"]] = (receipt, log)
    custody_objects = {item["object_id"]: item for item in custody["objects"]}
    technical = {item["object_id"]: item for item in storefront["objects"]}
    finalized = custody["finalized_block"]
    custody_observed = custody["observed_at"]
    storefront_observed = storefront["observed_at"]
    accepted_at = gaa["formal_acceptance_date"]
    wave_observed = wave["observed_at"]
    offered_at = wave["prior_observation"]["observed_at"]
    gaa_ref = evidence("Gift acceptance authorization", GAA_PATH, accepted_at, "B")
    custody_ref = evidence("Delivery receipts and custody at one finalized block", CUSTODY_PATH, custody_observed, "A")
    storefront_ref = evidence("OpenSea Shared Storefront contract, token URI, metadata and media check", STOREFRONT_PATH, storefront_observed, "A")
    outputs: dict[str, bytes] = {}

    for number in NUMBERS:
        work = works[number]
        oid = object_id(number)
        asset = assets[oid]
        receipt, log = receipts[oid]
        binding = bindings[oid]
        if binding["status"] != "executed" or binding["transfer_transaction"] != receipt["transaction_hash"]:
            raise ValueError(f"{oid}: the certificate's title binding does not match the delivery transaction")
        chain = custody_objects[oid]
        tech = technical[oid]
        check = tech["museum_media_check"]
        if asset["caip19"] != chain["caip19"] or asset["caip19"] != tech["caip19"] or log["log_index"] != chain["log_index"] or asset["custody_receipt_log"] != chain["log_index"]:
            raise ValueError(f"{oid}: chain identity differs between the lot shell and the storefront evidence")
        if receipt["transaction_hash"] != chain["transaction_hash"]:
            raise ValueError(f"{oid}: delivery transaction differs between the GAA and the custody evidence")
        if tech["total_supply"] != 1 or not tech["uri_is_template"] or not tech["metadata"]["identical_bytes"]:
            raise ValueError(f"{oid}: storefront evidence no longer matches the recorded technical state")
        rights_id = f"{LOT}.RIGHTS.{number:03d}"
        condition_id = f"{LOT}.COND.{number:03d}"
        artist_id = ARTISTS[work["artist"]]
        object_path = f"{LOT_DIR}/objects/{oid}.json"
        technical_path = f"{LOT_DIR}/technical/{oid}.json"
        rights_path = f"{LOT_DIR}/rights/{rights_id}.json"
        entry_path = f"{LOT_DIR}/public/{oid}.md"
        metadata_capture = f"{STOREFRONT_DIR}/{tech['metadata']['contract_uri_capture']}"
        harvest_capture = f"{STOREFRONT_DIR}/{tech['metadata']['harvest_capture']}"
        metadata_ref = evidence("Token metadata served at the contract's URI", metadata_capture, tech["metadata"]["contract_uri_observed_at"], "B")
        harvest_ref = evidence("Token metadata captured by the Museum's harvest", harvest_capture, tech["metadata"]["harvest_observed_at"].replace("+00:00", "Z"), "B")
        original = tech["original_image"]
        original_ref = evidence("Original image file, fetched and hashed by the Museum", "", original["observed_at"].replace("+00:00", "Z"), "C", url=original["url"], digest=original["sha256"])
        transparent = check.get("alpha_fully_transparent_fraction")
        file_text = f"{file_description(check)}, SHA-256 {short_hash(original['sha256'])}"
        if transparent is not None:
            file_text += f". The print is cut out along its edge, and {float(transparent) * 100:.1f} % of the pixels around it are fully transparent"
        condition_note = catalogue.CONDITION_NOTES["scan_of_print" if number in catalogue.SCAN_OF_PRINT else "born_digital"]
        documentation = work["documentation"]

        # Technical record and condition check.
        protocol_state = (
            "Static image. ERC-1155 token on the OpenSea Shared Storefront, a contract with its own code and no proxy. "
            "uri(id) returns OpenSea's metadata template; no token-specific URI is set, so OpenSea's API serves the metadata "
            "and can change it. The image is on OpenSea's image CDN; the metadata names no content-addressed copy."
        )
        assessments = {
            "token": "green",
            "metadata": "amber",
            "script": "not_applicable",
            "dependencies": "amber",
            "rendering": "green",
            "behavior": "not_applicable",
            "documentation": documentation,
        }
        method = (
            f"Read uri(id), totalSupply(id), the contract's runtime code and its EIP-1967 implementation slot at finalized block "
            f"{finalized['number']:,}. Fetched the metadata at the contract's URI and compared it byte for byte with the harvest "
            "capture. Decoded the Museum's copy of the original image in full, compared its SHA-256 and size with the harvest "
            "record, and looked at the whole image."
        )
        outcome = (
            f"Token held by the Museum, total supply 1, maximum supply 1 in the token ID. The metadata served at "
            f"{tech['metadata']['contract_uri_observed_at'][11:16]} UTC matched the {tech['metadata']['harvest_observed_at'][11:16]} UTC "
            f"capture byte for byte (SHA-256 {short_hash(tech['metadata']['contract_uri_sha256'])}); the Museum keeps both captures. "
            f"Original file: {file_text}. It decodes completely and matches the harvest record. "
            f"{condition_note}"
        )
        cond = common("CONDITION_REPORT", condition_id, storefront_observed, sorted({LOT, oid, GAA_ID}), [GAA_ID, oid])
        cond.update({
            "object_id": oid,
            "protocol_state": protocol_state,
            "assessments": assessments,
            "method": method,
            "outcome": outcome,
            "events": [{
                "event_id": f"{condition_id}.EVENT.01",
                "event_type": "condition_assessment",
                "occurred_at": check["checked_at"],
                "authority_reference": GAA_ID,
                "evidence_refs": [storefront_ref, custody_ref, metadata_ref, original_ref],
            }],
            "evidence_refs": [storefront_ref, custody_ref, metadata_ref, harvest_ref, original_ref],
        })

        # Rights record.
        holder = RIGHTS_HOLDERS.get(work["artist"], f"{work['creator']}. The gift does not transfer copyright.")
        rights_basis = (
            "The token metadata states no licence, and OpenSea's terms govern use of its platform and API. Copyright stays "
            "with the artist. The Museum displays, reproduces and publishes every work it holds, with credit, under its "
            "display rule."
        )
        grant_basis = {
            "reproduction": ("granted", "The Museum reproduces the works it holds for display, documentation and its own publications, with credit."),
            "publication": ("granted", "The Museum publishes the works it holds in its catalogue and on its site, with credit."),
            "exhibition": ("granted", "The Museum displays every work it holds."),
            "accessibility": ("granted", "Alt text, descriptions and accessible derivatives belong to the Museum's display of the work."),
            "preservation": ("granted", "The Museum keeps the original file and makes preservation copies of the works it holds."),
            "migration_emulation": ("not_applicable", "A static image needs no emulation."),
            "print": ("denied", "No print licence is recorded; copyright stays with the artist."),
            "derivative_use": ("denied", "No licence for derivative works is recorded; copyright stays with the artist."),
            "ai_training": ("denied", "No licence for AI training is recorded; copyright stays with the artist."),
        }
        grants = {
            name: {"grant_status": status, "basis": basis, "observed_at": storefront_observed, "evidence_ref": DISPLAY_RULE if status == "granted" else rights_id}
            for name, (status, basis) in grant_basis.items()
        }
        rights = common("RIGHTS_STATEMENT", rights_id, storefront_observed, sorted({LOT, oid, GAA_ID}), [GAA_ID, oid])
        rights.update({
            "object_id": oid,
            "rights_holder_reference": holder,
            "basis": rights_basis,
            "grants": {name: {key: value for key, value in grant.items() if key != "evidence_ref"} for name, grant in grants.items()},
            "events": [{
                "event_id": f"{rights_id}.EVENT.01",
                "event_type": "rights_assertion",
                "occurred_at": storefront_observed,
                "authority_reference": GAA_ID,
                "evidence_refs": [metadata_ref, gaa_ref],
            }],
            "evidence_refs": [metadata_ref, gaa_ref],
        })

        # Object record.
        date = work["date"]
        display_credit = CREDIT
        delivery_time = chain["block_time"]
        record = common("WORK_DESCRIPTION", oid, storefront_observed, sorted({LOT, GAA_ID, CERTIFICATE_ID, wave["observation_id"], rights_id, condition_id}), [GAA_ID, CERTIFICATE_ID, wave["observation_id"], "6529NM-PG-2026-004"])
        record.update({
            "object_id": oid,
            "accession_lot_id": LOT,
            "title": work["title"],
            "creator": work["creator"],
            "artist": {"claim_type": "source_credit", "evidence_class": "B", "preferred_name": work["creator"], "source_refs": [GAA_ID, metadata_capture]},
            "medium": work_medium(work, check),
            "credit_line": CREDIT,
            "chain_identity": {
                "caip19": asset["caip19"],
                "chain_id": 1,
                "contract": asset["contract"],
                "token_id": asset["token_id"],
                "token_standard": "ERC-1155",
                "acquisition_transaction": receipt["transaction_hash"],
                "custody_receipt_transaction": receipt["transaction_hash"],
                "custody_receipt_block": receipt["block_number"],
                "custody_receipt_log": log["log_index"],
                "custody_account": f"eip155:1:{MUSEUM}",
                "custody_status": "verified",
                "custody_verified_at": custody_observed,
                "custody_block": finalized["number"],
                "metadata_uri": tech["metadata_url"],
                "metadata_sha256": tech["metadata"]["contract_uri_sha256"],
            },
            "metadata_snapshot": {
                "fixity_scope": "Exact bytes served at the contract's metadata URI; identical to the harvest capture made earlier the same day.",
                "keccak256": keccak256((ROOT / metadata_capture).read_bytes()),
                "metadata_token_name": tech["metadata"]["name"],
                "observed_at": tech["metadata"]["contract_uri_observed_at"],
                "raw_capture_path": metadata_capture,
                "raw_capture_sha256": tech["metadata"]["contract_uri_sha256"],
                "sha256": tech["metadata"]["contract_uri_sha256"],
            },
            "title_binding": binding,
            "rights": {name: {"grant_status": grant["grant_status"], "basis": grant["basis"], "observed_at": grant["observed_at"], "evidence_ref": grant["evidence_ref"]} for name, grant in grants.items()},
            "condition": {
                "token": assessments["token"],
                "metadata": assessments["metadata"],
                "script": assessments["script"],
                "dependencies": assessments["dependencies"],
                "rendering": assessments["rendering"],
                "behavior": assessments["behavior"],
                "documentation": assessments["documentation"],
                "protocol_state": protocol_state,
                "method": method,
                "narrative": outcome,
                "observed_at": check["checked_at"],
            },
            "current_state": "accessioned",
            "state_history": [
                {"state": "offered", "observed_at": offered_at, "evidence_refs": ["6529NM-PG-2026-004"]},
                {"state": "authorized", "observed_at": wave_observed, "evidence_refs": [wave["observation_id"]]},
                {"state": "acquired", "observed_at": accepted_at, "evidence_refs": [GAA_ID]},
                {"state": "received_onchain", "observed_at": accepted_at, "evidence_refs": [GAA_ID]},
                {"state": "accessioned", "observed_at": accessioned_at, "evidence_refs": [CERTIFICATE_ID]},
            ],
            "state_history_semantics": (
                "Lifecycle observed_at values record when the Museum verified and entered each state. The token reached the "
                f"Museum earlier, at {delivery_time} in transaction {receipt['transaction_hash']}, recorded in chain_identity and "
                "the custody evidence."
            ),
            "preservation": {
                "status": "in_progress",
                "package_uri": GITHUB.replace("/blob/", "/tree/") + STOREFRONT_DIR,
                "fixity_sha256": original["sha256"],
                "render_environment": "Static image; any current browser or image viewer displays it.",
                "observed_at": check["checked_at"],
            },
            "display": {
                "status": "ready",
                "manifest_uri": PRESENTATION_MANIFEST_URI,
                "credit_line": display_credit,
                "observed_at": check["checked_at"],
            },
            "evidence_grade": "A/B/C",
            "uncertainties": [
                "OpenSea's API serves the metadata and can change it; the Museum keeps the captures of 29 November 2026.",
                "The image file is served from OpenSea's CDN; the Museum keeps a copy identified by its SHA-256.",
            ] + ([f"Date ({date['display']}): {date['basis']}"] if date["status"] != "established" else []),
            "source_refs": sorted({STOREFRONT_PATH, CUSTODY_PATH, metadata_capture}),
            "evidence_refs": [storefront_ref, custody_ref, metadata_ref, gaa_ref],
        })
        outputs[object_path] = envelope(record, object_path)
        outputs[technical_path] = envelope(cond, technical_path)
        outputs[rights_path] = envelope(rights, rights_path)
        outputs[entry_path] = object_entry(work, oid, check, metadata_capture)
    return {path: (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8") if not isinstance(value, bytes) else value for path, value in outputs.items()}


def work_medium(work: dict[str, object], check: dict[str, object]) -> str:
    """The medium line: the photograph as made, the digital file and the token."""

    number = int(work["n"])
    size = f"{int(check['width']):,} × {int(check['height']):,} px"
    if str(check["format"]) == "PNG" and check.get("alpha_fully_transparent_fraction"):
        file_text = f"digital image (PNG) cut out along the print's edge, {size}"
    else:
        file_text = f"digital image ({check['format']}), {size}"
    return f"{catalogue.PROCESS[number]}; {file_text}; ERC-1155 token on OpenSea's shared contract, Ethereum"


def artist_study(work: dict[str, object]) -> str:
    slug = catalogue.ARTIST_SLUGS.get(str(work["artist"]), str(work["artist"]))
    return GITHUB + f"{LOT_DIR}/public/artists/{slug}-artist-practice.md"


def object_entry(work: dict[str, object], oid: str, check: dict[str, object], metadata_capture: str) -> bytes:
    number = int(work["n"])
    lines = [f"# {work['title']}", ""]
    note = catalogue.ARTIST_NOTES.get(str(work["artist"]))
    block = [f"**{work['creator']}**" + (f" ({note})" if note else "")]
    if work.get("photographer"):
        block.append(f"Photographer {str(work['photographer']).lower()}")
    block.append(catalogue.TITLE_LINES.get(number, f"*{work['title']}*, {work['date']['display']}"))
    if number in catalogue.FROM_LINES:
        block.append(catalogue.FROM_LINES[number])
    block.append(work_medium(work, check))
    if number in catalogue.INSCRIPTIONS:
        block.append(catalogue.INSCRIPTIONS[number])
    block += ["Unique", f"Object number {oid}", CREDIT]
    lines += [line + "  " for line in block[:-1]] + [block[-1]]
    lines += ["", "## Label", "", str(work["label"]), ""]
    slug = catalogue.ARTIST_SLUGS.get(str(work["artist"]), str(work["artist"]))
    sources = [("Token metadata, captured 29 November 2026", GITHUB + metadata_capture), ("Chain readings of the token, 29 November 2026", GITHUB + STOREFRONT_PATH), (f"{work['creator']}, artist study", artist_study(work))]
    if work["artist"] == "alejandro-cartagena":
        sources.append(("Museum Wave proposal 1623969, part 3", GITHUB + PROPOSAL_PART_ARTISTS))
    sources += [tuple(item) for item in catalogue.STUDY_SOURCES.get(str(work["artist"]), [])]
    sources += [tuple(item) for item in work.get("sources", [])]
    token = (
        "ERC-1155 token on OpenSea's shared contract (the OpenSea Shared Storefront), Ethereum; one token exists, and the "
        "Museum holds it. OpenSea's servers supply the token's metadata and image, and OpenSea can change them; the Museum "
        "keeps the metadata as served on 29 November 2026 and a copy of the image file."
    )
    lines += [
        "## Record",
        "",
        f"**Image description:** {work['alt']}  ",
        f"**Token:** {token}  ",
        f"**Artist:** [{work['creator']}](/museum/network/artists/{slug})  ",
        f"{provenance_line(oid)}  ",
        cite("**Sources:** " + "; ".join(f"[{label}]({url})" for label, url in sources) + "."),
    ]
    return ("\n".join(lines) + "\n").encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed records without writing")
    args = parser.parse_args(argv)
    outputs = build()
    stale = []
    for relative, data in sorted(outputs.items()):
        target = ROOT / relative
        if args.check:
            if not target.is_file() or target.read_bytes() != data:
                stale.append(relative)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    if stale:
        print("Assembly O1 records are stale:")
        print("\n".join(f"- {path}" for path in stale))
        return 1
    print(f"Assembly O1 records {'verified' if args.check else 'written'}: {len(outputs)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
