"""Display media of The Assembly Collection (lot 6529NM.2026.007) in the public entity graph.

Every work gets a ``museum_generated_public_derivative`` media reference: the
largest display derivative in the lot's presentation manifest, with view,
zoom, full screen and a link to the token's own media. Video works and The
Endings also get a ``token_linked_source_media`` reference for the playable
video or the HTML book. Each is joined to its Work by ``ENTITY_HAS_MEDIA``.

The module runs after the object modules that create the Works. It adds its
media identifiers to each Work's ``media_entity_ids`` (keeping any already
listed) and re-finalizes the Work in that Work's own review scope.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

ACTOR = "claude-task:assembly-media-007-2026-11-29"
LOT = "6529NM.2026.007"
BASE = f"records/accessions/{LOT}"
MANIFEST = f"{BASE}/public/presentation-manifest.json"
SOURCES = "evidence/assembly-collection-media/sources.json"
DEPENDENCIES = "evidence/assembly-collection-media/the-endings-431-dependencies.json"
RULE_PATH = "RIGHTS.md"
DISPLAY_AFFORDANCES = [
    "view",
    "thumbnail",
    "hero",
    "alt_text",
    "zoom",
    "fullscreen",
    "open_token_source",
    "copy_citation",
]
VIDEO_AFFORDANCES = ["alt_text", "play", "open_token_source", "copy_citation"]
BOOK_AFFORDANCES = ["open_token_source", "copy_citation"]
CREDIT_LINE = "Gift of punk6529, 2026."
CONTENT_ADDRESSED = ("ipfs://", "ar://", "https://arweave.net/")


def _generator(m):
    path = m.ROOT / "scripts" / "generate_assembly_media.py"
    spec = importlib.util.spec_from_file_location("generate_assembly_media", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _content_addressed(uri: str) -> bool:
    return uri.startswith(CONTENT_ADDRESSED) or "/ipfs/Qm" in uri or "/ipfs/bafy" in uri


def _scope_arguments(payload: dict[str, Any]) -> dict[str, Any]:
    """Re-finalization arguments that keep a record in its own review scope."""

    reviewer = payload.get("reviewer")
    if not isinstance(reviewer, dict):
        return {"reviewed": False, "reviewer_id": None}
    return {
        "reviewed": True,
        "reviewer_id": reviewer["id"],
        "reviewed_at": reviewer["reviewed_at"],
        "reviewed_commit": reviewer["reviewed_commit"],
        "reviewed_manifest_sha256": reviewer["reviewed_manifest_sha256"],
        "reviewed_manifest_keccak": reviewer["reviewed_manifest_keccak"],
    }


def media_source_key(number: int, kind: str) -> str:
    """Identity-inventory source key of a work's display image, video or HTML book."""

    suffix = {"display": "display", "playable_video": "video", "html_book": "html-book"}[kind]
    return f"assembly:{LOT}.{number:03d}:{suffix}"


def add_records(m, records, relation_indexes, used_relation_keys, review_arguments=None):
    """Append the lot's media references and relations; amend each Work's media list."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    generator = _generator(m)
    ids = generator.allocation()
    manifest = m.load_json(m.ROOT / MANIFEST)
    sources = {row["schedule_number"]: row for row in m.load_json(m.ROOT / SOURCES)["works"]}
    at = manifest["generated_at"]
    bindings = m.identity_binding_indexes(m.load_json(m.IDENTITY_INVENTORY_PATH))["MEDIA_REFERENCE"]

    def bound(number: int, kind: str, media_id: str) -> str:
        key = media_source_key(number, kind)
        if bindings.get(key) != media_id:
            raise ValueError(f"Assembly media identity binding {key!r} must name {media_id}")
        return media_id

    def ev(label: str, path: str, kind: str) -> dict[str, Any]:
        return m.evidence(label, path, at, kind)

    manifest_ev = ev("Lot presentation manifest", MANIFEST, "B")
    sources_ev = ev("Token media sources, sizes and SHA-256", SOURCES, "C")
    rule_ev = ev("Display of the collection (6529NM-COLLECTION-DISPLAY-01)", RULE_PATH, "B")

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly media projection path: {relative}")
        payload.update(created_at=at, constructor={"id": ACTOR, "role": "constructor", "observed_at": at})
        records[relative] = m.finalize(payload, relative, **args)

    def relation(kind: str, source: str, target: str, qualifier: dict[str, Any], refs: list[str], evidence: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(kind, source, target, qualifier)
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f"Missing or repeated Assembly media relation binding: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], kind, source, target, qualifier, at, refs, evidence)
        finish(relative, payload)

    def media_entity(media_id: str, label: str, profile: dict[str, Any], refs: list[str], evidence: list[dict[str, Any]]) -> None:
        relative, payload = m.entity(media_id, "MEDIA_REFERENCE", label, None, None, at, profile, refs, evidence,
                                     reviewed=args.get("reviewed", False))
        finish(relative, payload)

    for item in manifest["items"]:
        number = int(item["object_id"].rsplit(".", 1)[1])
        row = ids[number]
        source = sources[number]
        work = item["work_entity_id"]
        work_relative = f"records/entities/{work}.json"
        if work_relative not in records:
            raise ValueError(f"Assembly media needs the Work entity {work}; merge the object records first")
        work_payload = records[work_relative]["payload"]
        object_id = item["object_id"]
        rights_path = f"{BASE}/rights/{LOT}.RIGHTS.{number:03d}.json"
        entry_path = item["presentation"]["alt_text_source"]
        rights_id = f"{LOT}.RIGHTS.{number:03d}"
        refs = [object_id, rights_id]
        title = work_payload["profile"]["title"]
        creators = [
            records[f"records/entities/{creator}.json"]["payload"]["preferred_label"]
            for creator in work_payload.get("profile", {}).get("creator_entity_ids", [])
            if f"records/entities/{creator}.json" in records
        ]
        named = f"{' and '.join(creators)}, {title}" if creators else title
        credit = f"{named}. {CREDIT_LINE}"
        rights_ev = [ev("Work rights record", rights_path, "B"), rule_ev]
        alt = item["presentation"]["alt_text"]
        alt_ev = [ev("Object entry alt text", entry_path, "B")]

        largest = item["presentation"]["derivatives"][-1]
        token_uri = item["source"]["url"]
        token_sha = item["source"]["sha256"]
        token_verified_at = source["display_source"]["frame"]["captured_at"] if source["display_source"]["frame"] else next(
            media["fetched_at"] for media in source["token_media"] if media["sha256"] == token_sha
        )
        if item["source"]["frame"] is not None:
            video = source["token_media"][source["token_media_index"]]
            token_uri = video["uri"]
            token_sha = video["sha256"]
            token_verified_at = video["fetched_at"]
        display_profile = m.media_profile(
            "museum_generated_public_derivative",
            largest["url"],
            largest["repository_path"],
            "image/webp",
            True,
            largest["width"],
            largest["height"],
            alt,
            "provided",
            work,
            credit,
            "cleared_with_conditions",
            "retrieved",
            refs,
            at,
            {
                "algorithm": "sha256",
                "basis": "The Museum display derivative is in the repository and listed in the lot presentation manifest; it is a display copy, not the token's media.",
                "digest": largest["sha256"],
                "status": "verified",
                "verified_at": at,
            },
            list(DISPLAY_AFFORDANCES),
            derived_from=row["token_media_entity_id"] if item["source"]["frame"] is not None else None,
            transform=generator.TRANSFORM_PROFILE,
            token_source_locator={"uri": token_uri, "repository_path": None},
            token_source_fixity={
                "algorithm": "sha256",
                "basis": "SHA-256 of the token media the Museum read; the bytes are kept in the Museum's media store, not in this repository.",
                "digest": token_sha,
                "status": "verified",
                "verified_at": token_verified_at,
            },
            rights_evidence_refs=rights_ev,
            source_observation_evidence_refs=[manifest_ev, sources_ev],
            accessibility_evidence_refs=alt_ev,
        )
        display_profile["media"]["rights"]["notes"] = (
            "The gift transferred the token, and copyright stays with the rights holder."
        )
        display_id = bound(number, "display", row["display_media_entity_id"])
        media_entity(display_id, f"{title}: display image", display_profile, refs, [manifest_ev, sources_ev])
        relation("ENTITY_HAS_MEDIA", work, display_id, {"media_context": "primary", "display_order": 1}, refs,
                 [manifest_ev, sources_ev])
        media_ids = [display_id]

        for token_item in item["token_media"]:
            if token_item["media_reference_entity_id"] != row["token_media_entity_id"]:
                raise ValueError(f"{object_id}: token media ID differs from the allocation")
            media_id = bound(number, token_item["role"], row["token_media_entity_id"])
            uri = token_item["url"]
            addressed = _content_addressed(uri)
            fetched_at = next(
                (media["fetched_at"] for media in source["token_media"] if media["uri"] == uri),
                next(media["fetched_at"] for media in source["token_media"] if media["sha256"] == token_item["sha256"]),
            )
            if token_item["role"] == "playable_video":
                visual, width, height = True, token_item["pixel_width"], token_item["pixel_height"]
                accessibility, affordances = alt, list(VIDEO_AFFORDANCES)
                label = f"{title}: video"
                basis = "SHA-256 of the video the Museum read; the bytes are kept in the Museum's media store and are not retained in this repository."
                evidence = [manifest_ev, sources_ev]
                accessibility_evidence = alt_ev
            else:
                visual, width, height = False, None, None
                accessibility, affordances = None, list(BOOK_AFFORDANCES)
                label = f"{title}: HTML book"
                basis = (
                    "SHA-256 of the HTML book the Museum read; the book and the "
                    f"{token_item['dependencies']['count']} files it loads are kept in the Museum's media store and are not retained in this repository."
                )
                evidence = [manifest_ev, sources_ev, ev("HTML book dependency inventory", DEPENDENCIES, "C")]
                accessibility_evidence = alt_ev
            if not addressed:
                basis = "The host can change what this URL serves (mutable). " + basis
            elif "animation_url" not in token_item["token_metadata_fields"] and token_item.get("same_bytes_at"):
                # W-0179: the manifest cites the IPFS address the token metadata names for
                # the same bytes as its animation_url, which is on a mutable host.
                fields = " and ".join(token_item["token_metadata_fields"])
                basis = (
                    f"This CID is the token metadata's own {fields}. The token's animation_url names the same bytes at "
                    f"{', '.join(token_item['same_bytes_at'])}, a host that can change what it serves. " + basis
                )
            profile = m.media_profile(
                "token_linked_source_media",
                uri,
                None,
                token_item["mime_type"],
                visual,
                width,
                height,
                accessibility,
                "provided" if accessibility else "not_applicable",
                work,
                credit,
                "cleared_with_conditions",
                "retrieved" if addressed else "mutable_external",
                refs,
                at,
                {
                    "algorithm": "sha256",
                    "basis": basis,
                    "digest": token_item["sha256"],
                    "status": "verified",
                    "verified_at": fetched_at,
                },
                affordances,
                source_byte_size=token_item["byte_size"],
                token_source_locator={"uri": uri, "repository_path": None},
                token_source_fixity={
                    "algorithm": "sha256",
                    "basis": basis,
                    "digest": token_item["sha256"],
                    "status": "verified",
                    "verified_at": fetched_at,
                },
                rights_evidence_refs=rights_ev,
                source_observation_evidence_refs=evidence,
                accessibility_evidence_refs=accessibility_evidence,
            )
            profile["media"]["rights"]["notes"] = display_profile["media"]["rights"]["notes"]
            media_entity(media_id, label, profile, refs, evidence)
            relation("ENTITY_HAS_MEDIA", work, media_id, {"media_context": "source", "display_order": 2}, refs, evidence)
            media_ids.append(media_id)

        listed = list(work_payload.get("media_entity_ids") or [])
        merged = list(dict.fromkeys([*media_ids, *[media for media in listed if media not in media_ids]]))
        if merged != listed:
            work_payload["media_entity_ids"] = merged
            records[work_relative] = m.finalize(work_payload, work_relative, **_scope_arguments(work_payload))
