"""Builds release 2 of the 6529 Network Museum catalog for the beta.1 Sepolia registry: version 2 of
every subject, as profile V1.2, with the record-data corrections and the verified enrichment. Reads
the release-1 V1.1 payloads in ../museum-v11, writes payloads/, records.json and changes.json here,
and checks every payload with the profile's own checker under a V1.2 envelope. Sends nothing.

Every Getty and Wikidata ID below was checked on 29 Nov 2026: each Wikidata item by its label and a
second fact (Magnum membership, birth year, nationality, occupation), and each ULAN and AAT ID on
Getty's SPARQL endpoint."""
import calendar
import copy
import hashlib
import json
import pathlib
import re
import sys
import time

PROFILE_DIR = pathlib.Path(__file__).resolve().parent.parent / "toolkit-0.7.2" / "profile"   # toolkit v0.7.2 (bec0b1d)
sys.path.insert(0, str(PROFILE_DIR / "tools"))
import rfc8785  # noqa: E402
import check  # noqa: E402
from Crypto.Hash import keccak  # noqa: E402

HERE = pathlib.Path(__file__).parent
SRC = HERE.parent / "museum-v11"
REGISTRY = "eip155:11155111:0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03"
PROFILE = "PRV_PROFILE_V1.2"
EFFECTIVE = "2026-11-29T00:00:00Z"
AAT = "http://vocab.getty.edu/aat/"

# Agents and groups: (wikidata, ulan or None).
AUTHORITY = {
    "6529NM-ART-0001": ("Q5006090", None),    # Casey Reas, American artist, born 1972
    "6529NM-AGT-0001": ("Q5006090", None),
    "6529NM-ART-0017": ("Q375282", "500069009"),  # David Seymour (Chim), Magnum, 1911-1956; ULAN "Chim"
    "6529NM-AGT-0018": ("Q375282", "500069009"),
    "6529NM-ART-0018": ("Q3218112", None),    # Larry Towell, Canadian photographer, Magnum, born 1953
    "6529NM-AGT-0019": ("Q3218112", None),
    "6529NM-ART-0019": ("Q939289", "500115294"),  # Micha Bar-Am, Israeli photographer, Magnum, born 1930
    "6529NM-AGT-0020": ("Q939289", "500115294"),
    "6529NM-ART-0020": ("Q28606420", None),   # Moises Saman, conflict photojournalist, born 1974
    "6529NM-AGT-0021": ("Q28606420", None),
    "6529NM-ART-0022": ("Q1658002", "500164506"),  # Vera Molnar, Hungarian computer artist, 1924-2023
    "6529NM-ORG-0002": ("Q372899", "500372881"),   # Magnum Photos, cooperative founded 1947
}
GENERATIVE = [AAT + "300266042", AAT + "300386810"]   # generative art; digital art (visual works)
PHOTOGRAPHS = [AAT + "300046300"]                     # photographs
NFT = [AAT + "300444149"]                             # non-fungible tokens
ROLE_TERMS = {"artist": AAT + "300025103", "author": AAT + "300025492"}  # artists (visual artists); authors
PHOTOGRAPHERS = AAT + "300025687"
MEDIA_TERMS = {"image/": AAT + "300215302", "text/html": AAT + "300264578", "application/json": AAT + "300460383"}
# digital images; Web pages (documents); datasets
ACCESSION_002 = {"record_type": "PRV_ENTITY", "local_id": "6529NM-ACC-ENT-0002"}
ESSAY_TITLE = "The System in Seven States: Casey Reas in the 6529 Network Museum"


def k(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def raw_cid(b):
    return b"\x01\x55\x12\x20" + hashlib.sha256(b).digest()


def unix(t):
    return calendar.timegm(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ"))


PHOTO_HEAD = re.compile(r"\b(photographs?|photomicrographs?|gelatin silver prints?|polaroid prints?|contact prints?|"
                        r"cyanotypes?|(?:colou?r|kodachrome|black-and-white|monochrome)\s+slides?|positive film|"
                        r"transparenc(?:y|ies))\b", re.I)
NOT_STILL = re.compile(r"\b(animat\w*|video|gif|moving image)\b", re.I)
FOUND = re.compile(r"\b(?:prints?|photographs?),?\s+found\b|\bfound\s+(?:prints?|photographs?)\b", re.I)
PHOTO_WORKS: dict[str, dict] = {}     # local_id -> why work_terms classified it as photographs


def photo_basis(medium: str) -> str | None:
    """Release 2 on beta.3 (museum-b3r2, Museum PR #117): what in a work's medium says it is a photograph. The
    medium's first clause (before the first ";") is what the work is; the rest is its file and token. It names a
    photograph when it holds the word photograph(s) or photomicrograph(s), a photographic print by process
    (gelatin silver print, Polaroid print, contact print, cyanotype) or a photographic transparency (a colour,
    Kodachrome, black-and-white or monochrome slide, positive film, a transparency): each sits under photographs,
    300046300, in the Getty AAT's hierarchy. A first clause that begins with a collage, or names an animation, a video or a GIF,
    is not a still photograph. "Photography" alone (as in "a photography magazine") is not a photograph."""
    first = medium.split(";")[0]
    if NOT_STILL.search(first) or re.match(r"\s*(digital\s+)?collage\b", first, re.I):
        return None
    m = PHOTO_HEAD.search(first)
    return m.group(1) if m else None


def work_terms(p):
    """Release 4 copy (museum-r4): the release-1 works' terms from their medium, in the wording of release 1
    and in the wording since Museum PR #105 (577102a4), which reworded "On-chain generative software
    associated with ..." as "Generative program (p5.js|JavaScript), ..." and "photograph" as "Photograph;
    digital image (JPEG), ...". Release 2 on beta.3 (museum-b3r2) adds photo_basis: a medium whose first clause
    names a photograph or a photographic print classifies the work as photographs too."""
    medium = p.get("ext", {}).get("6529networkmuseum", {}).get("profile", {}).get("medium", "") or ""
    if "generative software" in medium or medium.startswith("Generative program ("):
        return GENERATIVE
    # the release-1 wording as a whole word (review fix, release 2 on mainnet): "photograph", "photographs" and
    # "photographic", never "photography" (as in "a photography magazine"), which photo_basis rejects
    if re.match(r"photograph(?:s|ic)?\b", medium) or medium.startswith("Photograph; digital image ("):
        return PHOTOGRAPHS
    basis = photo_basis(medium)
    if basis:
        lid = (p.get("subject") or {}).get("local_id")
        if lid:
            PHOTO_WORKS[lid] = {"basis": basis, "medium": medium.split(";")[0].strip(),
                                "photographer": not FOUND.search(medium.split(";")[0])}
        return PHOTOGRAPHS
    return None


def photographer(p) -> bool:
    """Whether the work's artist made the photograph: not when the medium calls it a found print or photograph."""
    medium = p.get("ext", {}).get("6529networkmuseum", {}).get("profile", {}).get("medium", "") or ""
    return not FOUND.search(medium.split(";")[0])


def add_role_terms(body, photo):
    n = 0
    for item in body.get("created_by", []) or []:
        t = ROLE_TERMS.get(item.get("role"))
        if t:
            terms = [t] + ([PHOTOGRAPHERS] if photo and item["role"] == "artist" else [])
            item["role_classified_as"] = terms
            n += 1
    return n


def edit(lid, p, v1):
    """Applies this record's corrections and additions. Returns (corrections, updates), each a list
    of sentences for the revision summary."""
    corr, upd = [], []
    rt, kind, body = p["record_type"], p["kind"], p.get("body", {})
    if rt == "PRV_REGISTRY":
        body["name"] = {"en": "6529 Network Museum catalog registry (Sepolia test)"}
        body["profile_version"] = PROFILE
        corr.append("The registry's name no longer says profile v1.")
        upd.append("The registry takes profile V1.2 records; its V1.1 records stay as published.")
    if lid == "6529NM-AGT-0001":
        body["label"] = {"en": "Casey Reas"}
        corr.append("Spells the artist's name Casey Reas, as the Museum's artist record does.")
    if rt == "PRV_DOCUMENT" and "Casey REAS" in body.get("title", {}).get("en", ""):
        body["title"]["en"] = body["title"]["en"].replace("Casey REAS", "Casey Reas")
        corr.append("Spells the artist's name Casey Reas in the title.")
    if lid == "6529NM-DOC-0040":
        body["title"] = {"en": ESSAY_TITLE}
        corr.append("The title now includes the essay's subtitle, as the text gives it.")
    if lid == "6529NM.2026.003.RIGHTS.01" and "uri" not in body.get("licence", {}):
        body["licence"]["uri"] = "https://creativecommons.org/licenses/by-nc/4.0/"
        upd.append("Adds the URI of the CC BY-NC 4.0 licence the record names.")
    path = p.get("ext", {}).get("6529networkmuseum", {}).get("path", "")
    if rt == "PRV_DOCUMENT" and "records/proposed-gifts/6529NM-PG-2026-001/" in path and not p.get("about"):
        p["about"] = [{"role": "primary", "ref": copy.deepcopy(ACCESSION_002)}]
        upd.append("Links the text to the accession it belongs to, 6529NM.2026.002.")
    if lid in AUTHORITY:
        q, ulan = AUTHORITY[lid]
        ids = body.setdefault("identifiers", [])
        ids.append({"scheme": "wikidata", "value": q})
        if ulan:
            ids.append({"scheme": "ulan", "value": ulan})
        upd.append("Adds the " + ("Getty ULAN and Wikidata IDs." if ulan else "Wikidata ID."))
    if rt == "PRV_ENTITY" and kind == "work":
        terms = work_terms(p)
        if terms:
            body["classified_as"] = list(terms)
            upd.append("Classifies the work with Getty AAT terms.")
        if add_role_terms(body, terms == PHOTOGRAPHS and photographer(p)):
            upd.append("Classifies the creator roles with Getty AAT terms.")
    elif rt == "PRV_ENTITY" and kind == "object" and any(i.get("scheme") == "caip19" for i in body.get("identifiers", [])):
        body["classified_as"] = list(NFT)
        upd.append("Classifies the object as a non-fungible token (Getty AAT).")
    elif rt == "PRV_ENTITY" and add_role_terms(body, False):
        upd.append("Classifies the creator roles with Getty AAT terms.")
    if rt == "PRV_ENTITY" and kind == "digital_object" and not body.get("media"):
        mt = p.get("ext", {}).get("6529networkmuseum", {}).get("profile", {}).get("media", {}).get("media_type", "")
        term = next((t for prefix, t in MEDIA_TERMS.items() if mt.startswith(prefix)), None)
        if term:
            body["classified_as"] = [term]
            upd.append("Classifies the file's type with a Getty AAT term, since its bytes are not in the catalog.")
    return corr, upd


def main():
    src = json.loads((SRC / "records.json").read_text(encoding="utf8"))
    out_dir = HERE / "payloads"
    rows, errors, changes, blobs = [], [], {}, {}      # blobs: payload file name -> bytes, written once all pass
    for r in src["records"]:
        lid = r["local_id"]
        v1b = (SRC / r["payload"]).read_bytes()
        if "0x" + k(v1b).hex() != r["contentHash"]:
            sys.exit(f"{lid}: the release-1 payload's Keccak-256 is not its contentHash")
        v1 = json.loads(v1b)
        if v1["profile"] != "PRV_PROFILE_V1.1":
            sys.exit(f"{lid}: the release-1 payload is {v1['profile']}, not PRV_PROFILE_V1.1")
        p = copy.deepcopy(v1)
        p["profile"] = PROFILE
        corr, upd = edit(lid, p, v1)
        summary = " ".join(corr + upd)
        if corr:
            p["revision"] = {"reason": "correction", "summary": summary,
                             "corrects": {"registry": REGISTRY, "subject": r["subjectId"], "version": 1,
                                          "digest": "keccak256:" + r["contentHash"]}}
            p["effective_at"] = EFFECTIVE
        elif upd:
            p["revision"] = {"reason": "update", "summary": summary}
            p["effective_at"] = EFFECTIVE
        else:
            p["revision"] = {"reason": "migration",
                             "summary": "Restates version 1 under profile V1.2, unchanged in meaning."}
        if len(p["revision"]["summary"]) > 1000:
            sys.exit(f"{lid}: revision summary over 1000 characters")
        b = rfc8785.dumps(p)
        schema = r["record_type"] + "_V1.2"
        eff = unix(p["effective_at"])
        envelope = {"registry": REGISTRY, "recordType": r["record_type"], "schema": schema,
                    "subjectId": r["subjectId"], "version": 2, "effectiveAt": eff,
                    "contentHash": "keccak256:0x" + k(b).hex()}
        errs, _ = check.check_example({"envelope": envelope, "payload": p}, PROFILE_DIR)
        if errs:
            errors.append((lid, errs[:3]))
        label = r["label"]
        if r["record_type"] == "PRV_DOCUMENT":
            label = p["body"]["title"]["en"]
        elif lid == "6529NM-AGT-0001":
            label = "Casey Reas"
        label = label.encode()[:128].decode("utf8", "ignore")
        name = r["payload"].split("/")[-1]
        blobs[name] = b
        rows.append({**r, "schema": schema, "contentHash": "0x" + k(b).hex(), "rawCid": "0x" + raw_cid(b).hex(),
                     "bytes": len(b), "effectiveAt": eff, "label": label, "payload": "payloads/" + name,
                     "version": 2, "reason": p["revision"]["reason"], "v1ContentHash": r["contentHash"]})
        if corr or upd:
            changes[lid] = {"reason": p["revision"]["reason"], "corrections": corr, "updates": upd}
    from collections import Counter
    print(f"{len(rows)} payloads, {len(errors)} with checker errors;", dict(Counter(x['reason'] for x in rows)))
    for e in errors[:15]:
        print("  ", e)
    if errors:
        sys.exit("nothing written")
    out_dir.mkdir(exist_ok=True)
    for name, b in blobs.items():
        (out_dir / name).write_bytes(b)
    meta = {k_: v for k_, v in src.items() if k_ != "records"}
    meta.update({"$comment": "Release 2: version 2 of every subject of the 6529 Network Museum catalog, as profile V1.2.",
                 "profile": PROFILE, "records": rows})
    (HERE / "records.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf8")
    (HERE / "changes.json").write_text(json.dumps(changes, indent=1, ensure_ascii=False), encoding="utf8")


if __name__ == "__main__":
    main()
