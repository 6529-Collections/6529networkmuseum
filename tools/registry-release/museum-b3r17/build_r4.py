"""Builds release 4 of the 6529 Network Museum catalog for the beta.1 Sepolia registry, as profile V1.2,
from one commit of the Museum repository. Re-runnable; sends nothing and pins nothing.

    python build_r4.py --repo PATH --rev COMMIT [--out DIR] [--report-sha]

Release 4 is release 3's builder (museum-r3/build_r3.py, which this file copies) run on the new commit, with
four fixes, and then compared with the current catalog. The release-3 build over release 2 gives the payload
every subject should have now; release 4 publishes the next version of each subject whose payload differs
from its current newest version (releases 2 and 3, current.json), and version 1 of each new subject. The
fixes:

1. Work terms match the Museum's current wording of `medium` (build_v12.work_terms, in this folder), a
   term an earlier version had is kept unless the source removes its basis, and a new version's
   effective_at is never earlier than any version it follows.
2. Every reference in every active record to a superseded subject names its replacement, and no active
   record names a non-active subject.
3. Every SHA-256 beside a CID or a repository path is checked against those bytes (sha_check.py). A
   mismatch fails the build; --report-sha reports it instead, for a dry run.
4. RegularDad's signed statement is left out until it carries its second signature.

Round 2 (Museum PR #112, 4 Dec), applied after the comparison's inputs are built:

5. A relation the Museum retires (schemas/public-relation-identity-inventory.json `retired_relation_ids`)
   gets a new version with status `withdrawn` (core.md: the institution no longer stands by it), reason
   `correction`.
6. A FIELD_CORRECTION_AMENDMENT is published as a `correction` decision, and each `corrected_fields[].current`
   is applied at its pointer in the corrected record's payload (`ext.<ns>` + pointer), after checking that
   the field still holds `recorded`; each corrected record gets a `correction` version.
7. Every rights record names the URI of its expression in docs/rights/registry.json (`body.licence = {name:
   short_label, uri: canonical_uri}`, when the expression has a URI), and the work its object carries
   (same accession number and CAIP-19) as a second `primary` in `about`.

Release 2 on beta.3 (museum-b3r2 copy, Museum PR #117, 5 Dec 2026):

8. A Keys and Gates payment amendment (records/programs/6529NM-AP-01/public/place-N-payment-amendment-*.md)
   that names a transfer the evidence summary lists under `unmatched_transfers` makes that transfer the payment
   event of its place, shaped like the others, with the amendment as evidence and the payee in role `payee` (the
   address is not tied to the artist's profile). An amendment that disagrees with the evidence, or that has no
   Record row the build can read, fails the build.
9. A decision whose Museum record has a `title` takes it as its on-chain label (PRV_DECISION V1.2 has no body
   field for a name; the title stays in ext.6529networkmuseum.title). write_r4 writes the labels to
   decision-labels.json for build_b3.py.
10. build_v12.work_terms classifies a work as photographs (Getty AAT 300046300) when its medium's first clause
    names a photograph or a photographic print (see build_v12.py), and its artist as a photographer only when the
    medium does not call the photograph found.
11. (release 4 on beta.3, Museum PR #120) A signed statement a SIGNED_STATEMENT_AMENDMENT records, with the same
    bytes (SHA-256) and signer, is published even when EXCLUDED_STATEMENTS names it: the Museum's amendment is the
    decision the hold waited for. When the amendment gives a signer_link (the signing wallet is on the signatory's
    6529 profile and is not the wallet that paid), the statement is bound to the events the amendment lists in
    agent_events, each read back from the chain (status, sender, recipient, value, block), with a purchase sent from
    signer_link.acting_address; the amendment is published with the statement. A statement recorded without a
    signer_link (Shelby's, MadaCollects's) is bound as before.
12. (release 4, Museum PR #120's merge commit) A signed statement's time is the Museum's verification time; without
    one, its `signed_on` day, and without that the end of its `signed_between` window, which replaces `signed_on`
    in RegularDad's signature.json and amendment (with `published_on`). The amendment's whole signed_statement
    block, window included, stays in its ext as before.

Unless --report-sha is given, any failed check exits 1. Release 3's own description follows.

Release 3 (build_r3.py):

    python build_r3.py --repo PATH --rev COMMIT [--out DIR]

Release 3 maps the catalogue model (docs/catalogue-model.md, "Mapping to 6529 Provenance") onto the
profile: decisions with their Wave status observations, policies, the Collection, acquisitions and
series as classified sets, works, one agent subject per person, texts, events (each custody receipt,
each sale or payment, each mint), chain-state, condition, fixity and technical observations, rights,
and title documents bound to the transfers. It publishes:

- version 1 of every subject release 2 does not hold;
- the next version of every release-2 subject whose Museum source changed, or that release 3 merges
  or classifies (reason `update`; `migration` and `initial` never recur, core.md);
- nothing for a release-2 subject that is unchanged.

Inputs: the Museum tree at --rev (read with git, never checked out), release 2 in ../museum-v12
(records.json and payloads), the release-1 document IDs in ../museum-profile/doc-ids.json, the Getty
confirmations in aat_terms.json, and the donor's signed Deed of Gift in the MUSEUM_NOTES_DIR folder until the
Museum repository holds it.

Writes under --out: payloads/<local_id>.json (RFC 8785 bytes), records.json, files.json (every file a
payload names, for the file index), file-index.json (the release's root document), gaps.json and
coverage.json. Every payload is checked with the profile's own checker under its V1.2 envelope. The build is
written to --out.new, which replaces --out only when every check passes; a failed build leaves --out as it was."""
from __future__ import annotations

import argparse
import base64
import calendar
import copy
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
SCRATCH = HERE.parent
PROFILE_DIR = SCRATCH / "toolkit-0.7.2" / "profile"   # toolkit v0.7.2 (bec0b1d), built beside this folder
# the MUSEUM_NOTES_DIR folder (README); default: notes/ beside this folder
NOTES = pathlib.Path(os.environ.get("MUSEUM_NOTES_DIR", str(SCRATCH / "notes")))
sys.path.insert(0, str(PROFILE_DIR / "tools"))
sys.path.insert(0, str(SCRATCH / "museum-v12"))
import rfc8785  # noqa: E402
import check  # noqa: E402
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402
from Crypto.Hash import keccak  # noqa: E402
import build_v12  # noqa: E402  (release 2's enrichment: authority IDs, AAT on works, roles and media)

R2 = SCRATCH / "museum-v12"
R3_BUILD = SCRATCH / "museum-r3" / "build"         # release 3 as sent and sealed (read only)
R3_COMMIT = "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3"
OBJECT_ENTRY = re.compile(r"6529NM\.[0-9]{4}\.[0-9]{3}\.[0-9]{2,3}\.md")   # change 26: an object's entry
# release 3's path -> document ID table, fixed when release 3 was sent; a later release starts from it
R3_DOC_IDS = json.loads((R3_BUILD / "doc-ids.json").read_text(encoding="utf8"))
# change 17: the path -> ID table release 16 was built and sent with. Release 3 on beta.3 numbered two Keys and Gates
# amendments DOC-0593 and DOC-0594 after beta.1's table; a later new path must not take their numbers by sorting first.
PUBLISHED_DOC_IDS = json.loads((SCRATCH / "museum-b3r16" / "r4" / "doc-ids.json").read_text(encoding="utf8"))
# change 24 (release 13): the acquisitions the Museum retitled on 7 December 2026 (Museum PR #137) whose on-chain label
# the predecessor registry fixed. Release 12 published their new titles in the payload; the label follows here.
RETITLED_LABELS = {"6529NM-CA-2026-004"}
# change 25 (release 14): numbers the Museum's prose spells out, 1 to 99, as cardinals or ordinals
_ONES = "one two three four five six seven eight nine".split()
_TEENS = "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
_ORD = {"first": "one", "second": "two", "third": "three", "fifth": "five", "eighth": "eight", "ninth": "nine",
        "twelfth": "twelve"}
_VALS = ({w: i + 1 for i, w in enumerate(_ONES)} | {w: i + 10 for i, w in enumerate(_TEENS)}
         | {w: 20 + 10 * i for i, w in enumerate(_TENS)})


def word_number(word, ordinal=False):
    """'twenty' -> 20, 'Twenty-seven' -> 27; with ordinal, 'sixth' -> 6, 'twenty-first' -> 21. Else None."""
    parts = word.lower().split("-")
    if ordinal:
        last = parts[-1]
        if last in _ORD:
            last = _ORD[last]
        elif last.endswith("ieth"):
            last = last[:-4] + "y"
        elif last.endswith("th"):
            last = last[:-2]
        else:
            return None
        parts[-1] = last
    if len(parts) == 1:
        return _VALS.get(parts[0])
    if len(parts) == 2 and parts[0] in _TENS and parts[1] in _ONES:
        return _VALS[parts[0]] + _VALS[parts[1]]
    return None
# RegularDad's statement (lot .006) waits for a second signature from the paying wallet; it is left out
# however it reaches the tree (folder name, signatory or the statement's own words)
EXCLUDED_STATEMENTS = {"name": "regulardad", "text": b"I, RegularDad,",
                       "signers": {"0x7b5af6790381f932abae790e8b0d0ff50e287f8e"}}
# any address of the Museum's GitHub repository: the site, raw files, or the API
GH_ANY = re.compile(r"github(?:usercontent)?\.com/(?:repos/)?6529-Collections/6529networkmuseum")
REGISTRY = "eip155:11155111:0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03"
OLD_REGISTRY = "eip155:11155111:0xee91c45a1893fbb45ce8eea170ef05d8d85bb850"
PROFILE = "PRV_PROFILE_V1.2"
NS = "6529networkmuseum"
GH = "https://github.com/6529-Collections/6529networkmuseum"
INSTITUTION = "6529NM-I-0001"
COLLECTION = "6529NM-C-0001"
MUSEUM_ADDR = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
ETH = "eip155:1/slip44:60"
WETH = "eip155:1/erc20:0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
MUSEUM_WAVE = "5f207393-5418-4a75-8738-e40edb44a94d"
MAIN_STAGE = "b6128077-ea78-4dd9-b381-52c4eadb2077"
AAT = "http://vocab.getty.edu/aat/"
TIME_RE = re.compile(r"^[0-9]{4}-[0-1][0-9]-[0-3][0-9]T[0-2][0-9]:[0-5][0-9]:[0-6][0-9]Z$")
URI_RE = re.compile(r"^[a-z][a-z0-9+.-]*:[!-~]+$")
TOKEN_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ONE_MIB = 1 << 20

FAMILY_ORDER = ["PRV_REGISTRY", "PRV_ENTITY", "PRV_RELATION", "PRV_DECISION", "PRV_EVENT", "PRV_OBSERVATION",
                "PRV_RIGHTS", "PRV_ATTESTATION", "PRV_DOCUMENT"]
ENTITY_KIND = {
    "WORK": "work", "ARTIST": "agent", "AGENT": "agent", "INSTITUTION": "group", "ORGANIZATION": "group",
    "COLLECTION": "collection", "ACQUISITION_PROGRAM": "program", "PROJECT_OR_SERIES": "collection",
    "CURATED_ACQUISITION": "set", "ACCESSION": "set", "MEDIA_REFERENCE": "digital_object",
    "RESEARCH_PUBLICATION": "publication",
}
RELATION = {  # Museum relation_type -> (profile kind, swap); release 1's table
    "ARTIST_CREATES_WORK": ("created_by", True), "AGENT_PLAYS_ROLE": ("created_by", True),
    "ORGANIZATION_PUBLISHES_PROJECT": ("created_by", True), "ORGANIZATION_ORIGINATES_PROJECT": ("created_by", True),
    "INSTITUTION_PUBLISHES_PUBLICATION": ("created_by", True), "INSTITUTION_HOLDS_COLLECTION": ("held_by", True),
    "COLLECTION_CONTAINS_WORK": ("member_of", True), "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK": ("member_of", True),
    "ACCESSION_ADMITS_WORK": ("member_of", True), "PROGRAM_SELECTS_WORK": ("member_of", True),
    "PROJECT_CONTEXTUALIZES_WORK": ("member_of", True), "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION": ("member_of", True),
    "PUBLICATION_INTERPRETS_ENTITY": ("documents", False), "ENTITY_HAS_MEDIA": ("documents", True),
}
MEDIA_ROLE = {"museum_generated_public_derivative": "derivative", "museum_authored_public_graphic": "manifestation"}
WAVE_RESULT_KEYS = ["source_status", "drop_type", "rating", "realtime_rating", "rater_count", "serial_no",
                    "signed", "api_reported_is_signed"]
# Museum record types release 3 does not publish, with the reason (notes and gaps.json list them).
NOT_PUBLISHED = {
    "PUBLICATION_CATALOG": "the Museum's own publication catalog; release 3's manifest and file index replace it",
    "MEDIA_PRESENTATION_AMENDMENT": "registrar amendment to a display manifest; the media entities carry its result",
    "MEDIA_DESCRIPTION_AMENDMENT": "registrar amendment to a media description; the media entity carries its result",
    "WAVE_PUBLICATION_OBSERVATION": "a capture of the Wave publication of a proposal; the decision's api_status covers the status",
}
R1_COMMIT = "92966f2836ebf2af06edfe0fe2cff25041307c92"  # the Museum commit releases 1 and 2 restate
# Museum workflow fields: a change to these alone (a review flag, a constructor, the payload's own hash)
# does not change what the record says, so it does not make a new version.
WORKFLOW_KEYS = {"payload_sha256", "record_status", "review_status", "reviewer", "entity_status", "constructor",
                 "status_observation", "record_control"}
MAX_SAFE = 2**53 - 1
SKIP_DIRS = ("tests/", "release-artifacts/", "schemas/", "templates/", "notes/", "specs/", ".github/")
# The release's Getty terms, each confirmed on Getty's SPARQL endpoint (aat_terms.json holds the evidence).
TERM = {
    "lot": AAT + "300411308",        # lots (object groupings)
    "series": AAT + "300027349",     # series (object groupings)
    "gift": AAT + "300417637",       # gift (method of acquisition)
    "purchase": AAT + "300417642",   # purchase (method of acquisition)
}


# ---- small helpers -----------------------------------------------------------------------------

def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def hx(b: bytes) -> str:
    return "0x" + b.hex()


def raw_cid(sha: bytes) -> str:
    return "b" + base64.b32encode(b"\x01\x55\x12\x20" + sha).decode().lower().rstrip("=")


def unix(t: str) -> int:
    return calendar.timegm(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ"))


def to_second(t) -> str | None:
    if not isinstance(t, str):
        return None
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?(Z|\+00:00)", t)
    return m.group(1) + "Z" if m else None


def subject_id(rt: str, lid: str) -> str:
    return hx(k256(f"{NS}.subject.{rt.lower()}.v1:{lid}".encode()))


def sref(lid: str, rt: str = "PRV_ENTITY") -> dict:
    return {"record_type": rt, "local_id": lid}


def lang(s: str) -> dict:
    return {"en": s}


def caip10(addr: str) -> str:
    return "eip155:1:" + addr.lower()


def eth(wei: int) -> str:
    whole, frac = divmod(int(wei), 10**18)
    f = f"{frac:018d}".rstrip("0")
    return f"{whole}{'.' + f if f else ''} ETH"


def wei_of(d: dict) -> int | None:
    for k in ("value_wei", "amount_wei"):
        if isinstance(d.get(k), str) and d[k].isdigit():
            return int(d[k])
    for k in ("value_eth", "amount_eth"):
        v = d.get(k)
        if isinstance(v, str) and re.fullmatch(r"\d+(\.\d+)?", v):
            whole, _, frac = v.partition(".")
            return int(whole) * 10**18 + int((frac + "0" * 18)[:18])
    return None


REGISTRAR = [{"agent": sref(INSTITUTION), "role": "registrar"}]


# ---- the Museum tree ---------------------------------------------------------------------------

class Tree:
    """The Museum repository at one commit, read through git without a checkout."""

    def __init__(self, repo: str, rev: str):
        self.repo = str(pathlib.Path(repo).resolve())
        self.commit = self.git("rev-parse", rev + "^{commit}").decode().strip()
        out = self.git("ls-tree", "-r", "-l", "-z", self.commit)
        self.files: dict[str, tuple[str, int]] = {}
        for ent in out.split(b"\0"):
            if not ent:
                continue
            meta, path = ent.split(b"\t", 1)
            _, typ, blob, size = meta.split()
            if typ == b"blob":
                self.files[path.decode()] = (blob.decode(), int(size))
        self.proc = subprocess.Popen(["git", "-C", repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE)
        self.cache: dict[str, bytes] = {}
        self._sha: dict[str, str] = {}

    def git(self, *a) -> bytes:
        return subprocess.run(["git", "-C", self.repo, *a], capture_output=True, check=True).stdout

    def read(self, path: str) -> bytes:
        if path not in self.cache:
            self.proc.stdin.write((self.files[path][0] + "\n").encode())
            self.proc.stdin.flush()
            hdr = self.proc.stdout.readline().split()
            n = int(hdr[2])
            b = self.proc.stdout.read(n)
            self.proc.stdout.read(1)
            self.cache[path] = b
        return self.cache[path]

    def json(self, path: str):
        return json.loads(self.read(path))

    def sha256(self, path: str) -> str:
        if path not in self._sha:
            self._sha[path] = hashlib.sha256(self.read(path)).hexdigest()
        return self._sha[path]

    def blob_url(self, path: str) -> str:
        return f"{GH}/blob/{self.commit}/{path}"


# ---- release 2 ---------------------------------------------------------------------------------

class Prior:
    def __init__(self):
        meta = json.loads((R2 / "records.json").read_text(encoding="utf8"))
        self.meta = meta
        self.rows = {}
        for r in meta["records"]:
            b = (R2 / r["payload"]).read_bytes()
            if hx(k256(b)) != r["contentHash"]:
                sys.exit(f"release 2: {r['local_id']}'s payload hash {hx(k256(b))} is not its contentHash {r['contentHash']}")
            self.rows[r["local_id"]] = {**r, "payload": json.loads(b), "bytes_": b}
        self.doc_ids = json.loads((SCRATCH / "museum-profile" / "doc-ids.json").read_text(encoding="utf8"))
        self.by_path = {}
        for lid, r in self.rows.items():
            src = r.get("source") or {}
            if src.get("path"):
                self.by_path[src["path"]] = lid


# ---- the build ---------------------------------------------------------------------------------

def amendment_for(sig: dict, mpath: str, amendments, recorded) -> dict | None:
    """11 (review fix, release 2 on mainnet): the amendment that records this statement. Its signed_statement names
    this statement's ID and this statement's own bytes (mpath), with the SHA-256, signer and signature this
    signature.json gives; recorded(st) checks that the tree holds those bytes and that signature. A statement ID
    alone is not enough: two folders may carry the same ID."""
    low = lambda d, k: (d.get(k) or "").lower()  # noqa: E731
    for a in amendments:
        st = a.get("signed_statement") or {}
        if (st.get("reference") == sig.get("statement_id") and st.get("message_path") == mpath
                and st.get("message_sha256") == sig.get("message_sha256")
                and low(st, "signer_address") == low(sig, "signer_address") and low(st, "signature") == low(sig, "signature")
                and recorded(st)):
            return a
    return None


def fallback_transfer(signer: str, sender: str, label: str, sid: str) -> tuple[str, str, str]:
    """A payment no event records yet becomes a funding transfer (review fix, release 2 on mainnet): the contributor
    is the wallet the chain says sent it. (contributor, how the text names the sender, how it names the statement).
    The signer is named as the sender only when the signer sent it; a linked amendment's payment can come from
    another wallet."""
    if sender.lower() == signer.lower():
        return signer, f"{signer} ({label})", f"the sender's signed statement {sid}"
    return sender, sender, f"signed statement {sid} by {signer} ({label})"


def manifest_mismatches(entries: dict, items) -> list[str]:
    """Builder change 22, review fix (release 2 on mainnet): each (path in the package, bytes) whose SHA-256 is not
    the reviewed manifest's entry for that path, or that the manifest does not list."""
    return [rel for rel, raw in items if entries.get(rel) != hashlib.sha256(raw).hexdigest()]


def tombstone_conflict(rid: str, src: dict, commit: str) -> str | None:
    """Review fix (release 2 on mainnet): a relation on the Museum's tombstone list that a source at the commit still
    makes is a contradiction, and the build stops on it rather than retire the relation or keep it active. The
    Museum's own migration refuses a tombstoned relation ID that an active binding reuses. A source left unchanged
    emits no version, so neither the build's records nor D tell this case apart; the sources at the commit do."""
    if rid not in src:
        return None
    return f"{rid}: on the Museum's tombstone list, yet {src[rid]['path']} at {commit[:7]} still makes it"


def retire_applies(rid: str, D: dict, cur_rows, cur_payloads) -> bool:
    """5, review fix (release 2 on mainnet): whether a relation on the Museum's tombstone list gets a withdrawn or
    superseded version. Only a relation the registry holds as active, and only when no source at the commit makes
    it: release 2's payload, which D carries for every subject, does not keep it active, and neither does a new
    version that only carries it forward (remap_relations, rewrite_all)."""
    if rid not in cur_rows or cur_payloads[rid]["status"] != "active":
        return False
    return rid not in D or D[rid].get("origin") == "release 2" or bool(D[rid].get("carried"))


def keeps_role(t: str, basis, p: dict) -> bool:
    """Fix 1, review fix (release 2 on mainnet): whether a creator role term an earlier version carried stays. The
    photographer term stays only on a photograph whose artist made it, not on a found photograph."""
    return t != build_v12.PHOTOGRAPHERS or (basis == build_v12.PHOTOGRAPHS and build_v12.photographer(p))


def deed_signature(notes_sig: dict | None, rs: dict | None, msg: bytes) -> tuple[dict, list[str]]:
    """The Deed of Gift's signature record, from the copy in MUSEUM_NOTES_DIR with the Museum tree's signature.json
    on top (review fix, release 2 on mainnet). With no notes copy, a complete signature.json beside the signed bytes
    in the tree is enough. (record, problems)."""
    need = ("signature", "signer_address", "message_sha256", "signed_on", "lots", "published_verification")
    if notes_sig is None:
        if not isinstance(rs, dict) or any(not rs.get(k) for k in need):
            raise SystemExit("the Deed of Gift needs MUSEUM_NOTES_DIR's deed-of-gift-signature.json, or a "
                             "signature.json beside the signed bytes in the Museum tree with " + ", ".join(need))
        sig = {"message_sha256": rs["message_sha256"], "message_utf8": msg.decode("utf8"), "signed_on": rs["signed_on"]}
    else:
        sig = dict(notes_sig)
    problems = []
    if rs is not None:
        if notes_sig is not None and rs["signature"].lower() != notes_sig["signature"].lower():
            problems.append("the tree's signature.json holds another signature than MUSEUM_NOTES_DIR's "
                            "deed-of-gift-signature.json")
        sig.update({"signature": rs["signature"], "signer_address": rs["signer_address"],
                    "published": rs.get("published_verification") or sig.get("published"),
                    "lots": rs.get("lots") or sig.get("lots")})
    return sig, problems


class Build:
    def __init__(self, tree: Tree, prior: Prior, out: pathlib.Path):
        self.t = tree
        self.prior = prior
        self.out_dir = out
        self.records: dict[str, dict] = {}     # local_id -> {payload, label, reason, summary, sources}
        self.gaps: list[dict] = []
        self.files: dict[str, dict] = {}       # path -> {sha256, bytes, cid|None, media_type, origin}
        self.src: dict[str, dict] = {}         # Museum local_id -> {rt, path, payload}
        self.merged: dict[str, str] = {}       # Museum local_id -> surviving local_id
        self.lot_objects: dict[str, list] = {}
        self.object_token: dict[str, str] = {}
        self.object_work: dict[str, str] = {}
        self.lot_ca: dict[str, str] = {}
        self.receipts: dict[str, list] = defaultdict(list)   # lot -> receipt event local ids
        self.coverage: dict[str, list] = defaultdict(list)
        self._unixfs: dict[str, str] = {}
        self.decision_titles: dict[str, str] = {}   # 9: decision local_id -> the title its Museum record gives
        self.kg_amended_payments: list[str] = []    # 8: payment events an amendment makes
        self.build_failures: list[str] = []         # 8: an amendment that disagrees with the evidence
        self.aat = json.loads((HERE / "aat_terms.json").read_text(encoding="utf8"))
        for name, uri in TERM.items():
            ent = self.aat["terms"].get(uri.rsplit("/", 1)[1])
            if not (ent and ent["confirmed"]):
                self.build_failures.append(f"AAT term for {name} not confirmed in aat_terms.json")

    # -- bookkeeping --------------------------------------------------------------------------

    def gap(self, area: str, text: str, **kw):
        self.gaps.append({"area": area, "gap": text, **kw})

    def add_file(self, path: str, data: bytes, media_type: str, origin: str, commit: str | None = None,
                 repo_path: str | None = None) -> dict:
        sha = hashlib.sha256(data).digest()
        ent = {"sha256": sha.hex(), "bytes": len(data), "media_type": media_type, "origin": origin,
               "cid": raw_cid(sha) if len(data) <= ONE_MIB else self.unixfs_cid(path, data)}
        if commit and commit != self.t.commit:
            ent["commit"], ent["repo_path"] = commit, repo_path or path
        if path.startswith("git-blob/"):
            ent["git_blob"] = path.split("/", 1)[1]
        old = self.files.get(path)
        if old is not None and old["sha256"] != ent["sha256"]:   # the first entry stays
            self.build_failures.append(f"{path}: added with SHA-256 {ent['sha256']}, already listed with {old['sha256']}")
            return old
        if origin != "museum" and origin != "museum-media":
            f = self.out_dir / "extra" / path      # bytes the Museum tree does not hold, for the pin
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
        self.files[path] = ent
        return ent

    def unixfs_cid(self, path: str, data: bytes) -> str | None:
        """The CID IPFS gives a file over 1 MiB (raw leaves, 1 MiB chunks), from unixfs.py, which matches the
        toolkit's unixfsFileCidV1; pin_r3.py compares it with the pin's answer."""
        return unixfs.cid_text(unixfs.file_node(data)[0])

    def content_ref(self, path: str, data: bytes, media_type: str, origin: str = "museum") -> dict | None:
        ent = self.add_file(path, data, media_type, origin)
        if ent["cid"] is None:
            return None
        return {"cid": ent["cid"], "sha256": "0x" + ent["sha256"], "bytes": ent["bytes"], "media_type": media_type,
                "canonicalization": "RAW_BYTES_LF" if media_type.startswith("text/") else "RAW_BYTES"}

    def source_evidence(self, rt: str, lid: str, path: str) -> dict:
        item = {"class": "B", "ref": self.t.blob_url(path), "supports": "source_record", "label": f"{rt} {lid}"[:200]}
        c = self.content_ref(path, self.t.read(path), "application/json")
        if c:
            item["content"] = c
        return item

    def emit(self, p: dict, label: str, *, reason: str | None = None, summary: str | None = None,
             corrects: dict | None = None, kind_area: str | None = None, sources=(), src_rev: str | None = None,
             carried: bool = False):
        lid = p["subject"]["local_id"]
        if lid in self.records:                  # the first entry stays
            self.build_failures.append(f"duplicate subject {lid}")
            return
        if not (isinstance(p.get("effective_at"), str) and TIME_RE.match(p["effective_at"])):
            self.build_failures.append(f"{lid}: not emitted; effective_at {p.get('effective_at')!r} is not a UTC time")
            return
        n = [0]

        def fix(o):  # core.md Numbers: a fraction or an integer past 2^53 - 1 becomes a string
            if isinstance(o, dict):
                return {kk: fix(v) for kk, v in o.items()}
            if isinstance(o, list):
                return [fix(v) for v in o]
            if isinstance(o, float) or (isinstance(o, int) and not isinstance(o, bool) and abs(o) > MAX_SAFE):
                n[0] += 1
                return repr(o) if isinstance(o, float) else str(o)
            return o
        p = fix(p)
        if n[0]:
            self.numbers_fixed[lid] = n[0]
        rt = p["record_type"]
        prior = self.prior.rows.get(lid)
        if prior:
            if prior["record_type"] != rt:
                self.build_failures.append(f"{lid}: release 2 record type {prior['record_type']}, the build gives {rt}")
            if prior["kind"] != p["kind"]:
                self.gap("kind", f"{lid}: release 2 kind {prior['kind']}, release 3 source gives {p['kind']}; "
                                 f"the subject keeps {prior['kind']} (a kind never changes)")
                p["kind"] = prior["kind"]
            p["revision"] = {"reason": reason or "update", "summary": (summary or "Updates the record.")[:1000]}
            if corrects:
                p["revision"]["corrects"] = corrects
        else:
            p["revision"] = {"reason": "initial"}
            if summary:
                p["revision"]["summary"] = summary[:1000]
        label = (label or lid).replace("\n", " ").strip()
        if rt not in ("PRV_ENTITY", "PRV_DOCUMENT") and lid not in self.decision_titles:
            label = short_label(lid, rt, label)
        label = label.encode()[:128].decode("utf8", "ignore") or lid
        self.records[lid] = {"payload": p, "label": label, "sources": list(sources),
                             "src_rev": src_rev or self.t.commit, "carried": carried}
        if kind_area:
            self.coverage[kind_area].append(lid)

    def core(self, family: str, kind: str, lid: str, effective_at: str, body: dict, evidence: list, *,
             about=None, mode="asserted", ext=None, certainty=None, status="active", superseded_by=None) -> dict:
        if not (isinstance(effective_at, str) and TIME_RE.match(effective_at)):
            self.build_failures.append(f"{lid}: effective_at {effective_at!r} is not a UTC time")
        p = {"profile": PROFILE, "record_type": family, "kind": kind, "subject": {"ns": NS, "local_id": lid},
             "effective_at": effective_at, "revision": {"reason": "initial"}, "status": status,
             "assertion": {"mode": mode, "asserted_by": copy.deepcopy(REGISTRAR)}, "lang": "en",
             "visibility": "public", "evidence": evidence, "body": body}
        if certainty:
            p["assertion"]["certainty"] = certainty
        if superseded_by:
            p["superseded_by"] = superseded_by
        if about:
            p["about"] = about
        if ext:
            p["ext"] = {NS: ext}
        return p

    def ref(self, lid: str, rt: str = "PRV_ENTITY") -> dict:
        return sref(self.merged.get(lid, lid), rt)

    # -- sources ------------------------------------------------------------------------------

    def load_sources(self):
        skipped = Counter()
        for path in sorted(self.t.files):
            if not path.endswith(".json") or path.startswith(SKIP_DIRS):
                continue
            try:
                j = self.t.json(path)
            except ValueError:
                continue
            env = j.get("envelope") if isinstance(j, dict) else None
            if not (isinstance(env, dict) and "recordType" in env and isinstance(j.get("payload"), dict)):
                continue
            rt, pl = env["recordType"], j["payload"]
            if rt in NOT_PUBLISHED:
                skipped[rt] += 1
                continue
            digest = hx(k256(rfc8785.dumps(pl)))
            if digest != env["contentHash"]["digest"]:
                self.gap("source", f"{path}: payload hash {digest} differs from its envelope "
                                   f"{env['contentHash']['digest']}; built from the payload as it stands")
            lid = pl.get("record_id") or pl.get("entity_id")
            if rt == "GOVERNANCE_DECISION" and pl.get("decision_id"):
                lid = pl["decision_id"]
            if pl.get("visibility") != "public":
                self.gap("source", f"{path}: visibility {pl.get('visibility')!r}; not published")
                continue
            if lid in self.src:
                self.gap("source", f"{lid} is recorded twice: {self.src[lid]['path']} and {path}; the first is used")
                continue
            if lid != (pl.get("record_id") or lid):
                self.gap("decisions", f"{path} (record {pl.get('record_id')}) records Wave decision {lid}; release 3 "
                                      f"publishes it as that decision's subject, in place of the register's entry")
            self.src[lid] = {"rt": rt, "path": path, "payload": pl, "digest": digest}
        for rt, n in sorted(skipped.items()):
            self.gap("not_published", f"{n} {rt} record(s): {NOT_PUBLISHED[rt]}")
        self.entities = {lid: s["payload"] for lid, s in self.src.items() if s["rt"] == "PUBLIC_ENTITY"}
        # the SHA-256 each Museum evidence reference gives for the file it names, by repository path
        self.cited_sha = {}

        def cites(o):
            if isinstance(o, dict):
                u, sh = o.get("uri"), o.get("sha256")
                if isinstance(u, str) and isinstance(sh, str) and sh.startswith("sha256:"):
                    m = re.search(r"/blob/[^/]+/(.+)$", u)
                    if m:
                        self.cited_sha[m.group(1).split("#")[0]] = sh[7:]
                for v in o.values():
                    cites(v)
            elif isinstance(o, list):
                for v in o:
                    cites(v)
        for s_ in self.src.values():
            cites(s_["payload"])
        self.wd = {lid: s["payload"] for lid, s in self.src.items() if s["rt"] == "WORK_DESCRIPTION"}
        for lid, w in self.wd.items():
            self.object_token[lid] = w["chain_identity"]["caip19"]
        for lid, s in self.src.items():   # tokens named by the lot's authorization, where no object record exists yet
            if s["rt"] in ("GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION"):
                for a in s["payload"].get("assets") or []:
                    if a.get("object_id") and isinstance(a.get("caip19"), str):
                        self.object_token.setdefault(a["object_id"], a["caip19"].lower())
        for lid, s in self.src.items():
            if s["rt"] == "ACCESSION_LOT":
                self.lot_objects[lid] = list(s["payload"].get("object_ids") or [])
        # works by the object they carry as their accession number
        for eid, e in self.entities.items():
            if e["entity_type"] == "WORK":
                for c in e["profile"].get("component_references") or []:
                    if c.get("target_type") == "WORK_DESCRIPTION":
                        self.object_work[c["record_id"]] = eid
        inst = [e for e in self.entities.values() if e["entity_type"] == "INSTITUTION"]
        self.institution_name = inst[0]["preferred_label"] if inst else "6529 Network Museum"
        self.index_by_sha = defaultdict(list)
        for path, (blob, size) in self.t.files.items():
            if path.startswith("media/"):
                self.index_by_sha[self.t.sha256(path)].append(path)

    # -- merges: one agent per person, one acquisition per lot ---------------------------------

    def plan_merges(self):
        arts = {k: e for k, e in self.entities.items() if e["entity_type"] == "ARTIST"}
        agts = {k: e for k, e in self.entities.items() if e["entity_type"] == "AGENT"}

        def norm(s):
            return re.sub(r"\s+", " ", s).strip().casefold()
        by_label = defaultdict(list)
        for k, e in arts.items():
            by_label[norm(e["preferred_label"])].append(k)
        for g, e in sorted(agts.items()):
            refs = set(json.dumps(e)) and set(re.findall(r"6529NM-ART-\d{4}", json.dumps(e)))
            back = {a for a, ae in arts.items() if g in json.dumps(ae)}
            cands = sorted((refs & set(arts)) | back | set(by_label.get(norm(e["preferred_label"]), [])))
            if len(cands) == 1:
                self.merged[g] = cands[0]
            elif len(cands) > 1:
                self.gap("agents", f"{g} ({e['preferred_label']}) matches several artist records {cands}; kept apart")
        # every acquisition is its curated acquisition; the accession entity of the same lot merges into it
        for k, e in self.entities.items():
            if e["entity_type"] != "CURATED_ACQUISITION":
                continue
            lots = set(re.findall(r"6529NM\.\d{4}\.\d{3}(?![.\d])", json.dumps(e)))
            accs = [a for a in re.findall(r"6529NM-ACC-ENT-\d{4}", json.dumps(e)) if a in self.entities]
            for a in sorted(set(accs)):
                self.merged[a] = k
                self.lot_ca[self.entities[a]["profile"].get("accession_number")] = k
            if len(lots) == 1 and not accs:
                self.lot_ca.setdefault(lots.pop(), k)
        for a, e in self.entities.items():
            if e["entity_type"] == "ACCESSION" and a not in self.merged:
                self.gap("acquisitions", f"{a} ({e['preferred_label']}) has no curated acquisition naming it; "
                                         f"published as its own set")

    # -- entity records -----------------------------------------------------------------------

    def caip19_of_work(self, src):
        s = json.dumps(src)
        own = sorted(set(re.findall(r"eip155:1/erc(?:721|1155):0x[0-9a-f]{40}/[0-9]+", s)))
        wd_ids = [c["record_id"] for c in src["profile"].get("component_references") or []
                  if c.get("target_type") == "WORK_DESCRIPTION"]
        obj = wd_ids[0] if len(wd_ids) == 1 else None
        if len(own) == 1:
            return own[0], obj
        if obj in self.wd:
            return self.wd[obj]["chain_identity"]["caip19"], obj
        return None, obj

    def convert_evidence(self, refs):
        if not isinstance(refs, list) or not refs:
            return [], False
        out, exact = [], True
        for e in refs:
            if not isinstance(e, dict) or not isinstance(e.get("uri"), str) or not URI_RE.match(e["uri"]) \
                    or len(e["uri"]) > 512:
                exact = False
                continue
            ec = e.get("evidence_class")
            if ec not in ("A", "B", "C", "D", "E"):
                self.gap("evidence", f"{e['uri']}: evidence class {ec!r} is not A to E; published as class B")
                ec = "B"
            item = {"class": ec, "ref": e["uri"]}
            if isinstance(e.get("label"), str) and 1 <= len(e["label"]) <= 200:
                item["label"] = e["label"]
            else:
                exact = False
            t = to_second(e.get("observed_at"))
            if t:
                item["observed_at"] = t
                if t != e.get("observed_at"):
                    exact = False
            else:
                exact = False
            if set(e) != {"evidence_class", "label", "observed_at", "uri"}:
                exact = False
            # a GitHub path the tree holds at this commit, with the same SHA-256, gets its bytes by CID
            m = re.match(re.escape(GH) + r"/blob/[^/]+/(.+)$", e["uri"])
            sha = (e.get("sha256") or "").removeprefix("sha256:")
            if m and m.group(1) in self.t.files and sha and self.t.sha256(m.group(1)) == sha:
                path = m.group(1)
                mt = "application/json" if path.endswith(".json") else "text/plain" if path.endswith(".txt") else \
                    "text/markdown" if path.endswith(".md") else "application/octet-stream"
                c = self.content_ref(path, self.t.read(path), mt)
                if c:
                    item["content"] = c
            out.append(item)
        return out, exact

    def migrate(self, rt, lid, path, src, family, kind, *, body, consumed, effective_at=None, about=None,
                mode="asserted", status="active", superseded_by=None):
        consumed = set(consumed) | {"record_id", "visibility"}
        ea = to_second(src.get("effective_at")) or to_second(src.get("created_at"))
        if effective_at is None:
            effective_at = ea
        if src.get("effective_at") == effective_at:
            consumed.add("effective_at")
        evidence = [self.source_evidence(rt, lid, path)]
        items, exact = self.convert_evidence(src.get("evidence_refs"))
        evidence += items
        if exact:
            consumed.add("evidence_refs")
        for kk in ("subject_id", "entity_id", "relation_id", "observation_id", "authorization_id"):
            if src.get(kk) == lid:
                consumed.add(kk)
        ext = {kk: v for kk, v in src.items() if kk not in consumed}
        gate = second_review(src)
        if gate:
            ext["second_review"] = gate
        return self.core(family, kind, lid, effective_at, body, evidence, about=about, mode=mode, ext=ext,
                         status=status, superseded_by=superseded_by)

    def public_entity(self, lid, s):
        src, path = s["payload"], s["path"]
        et, pr = src["entity_type"], src.get("profile") or {}
        body = {"label": lang(src["preferred_label"])}
        about, ids = None, []
        if et == "WORK":
            caip, obj = self.caip19_of_work(src)
            if caip:
                ids.append({"scheme": "caip19", "value": caip})
                about = [{"role": "primary", "ref": caip}]
            if obj:
                ids.append({"scheme": "accession_number", "value": obj})
            creators = pr.get("creator_entity_ids") or []
            if creators:
                body["created_by"] = [{"agent": self.ref(a), "role": "artist" if self.entities.get(a, {}).get(
                    "entity_type") == "ARTIST" or a in self.merged else "creator"} for a in creators]
            cd = pr.get("creation_date") or {}
            y = cd.get("display")
            if cd.get("status") == "established" and isinstance(y, str) and re.fullmatch(r"[0-9]{4}", y) \
                    and cd.get("earliest") == f"{y}-01-01" and cd.get("latest") == f"{y}-12-31":
                body["date"] = y
        elif et == "ACCESSION":
            if pr.get("accession_number"):
                ids.append({"scheme": "accession_number", "value": pr["accession_number"]})
            if pr.get("admitted_work_entity_ids"):
                body["members"] = [self.ref(w) for w in pr["admitted_work_entity_ids"]]
        elif et == "CURATED_ACQUISITION":
            if pr.get("work_entity_ids"):
                body["members"] = [self.ref(w) for w in pr["work_entity_ids"]]
        elif et == "RESEARCH_PUBLICATION":
            if pr.get("author_entity_ids"):
                body["created_by"] = [{"agent": self.ref(a), "role": "author"} for a in pr["author_entity_ids"]]
            if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", pr.get("publication_date") or ""):
                body["date"] = pr["publication_date"]
        elif et == "MEDIA_REFERENCE":
            m = pr.get("media") or {}
            d = (m.get("fixity") or {}).get("digest")
            hits = self.index_by_sha.get(d[len("sha256:"):]) if isinstance(d, str) and d.startswith("sha256:") else None
            if hits:
                mpath = sorted(hits)[0]
                mt = m.get("media_type") or "application/octet-stream"
                c = self.content_ref(mpath, self.t.read(mpath), mt, "museum-media")
                if c and m.get("media_role") in MEDIA_ROLE:
                    body["media"] = [{"role": MEDIA_ROLE[m["media_role"]], "content": c}]
                elif not c:
                    self.gap("media", f"{lid}: no CID for {mpath}")
        if ids:
            body["identifiers"] = ids
        if "members" in body and not body["members"]:
            del body["members"]
        kind = ENTITY_KIND[et]
        if et == "PROJECT_OR_SERIES" and lid not in self.prior.rows:
            # the catalogue model's Series is a set of the works the relations place in it; release 1's series
            # keep `collection`, since a kind never changes
            members = sorted({r["payload"]["source_entity_id"] if RELATION[r["payload"]["relation_type"]][1] is False
                              else r["payload"]["target_entity_id"]
                              for r in self.src.values() if r["rt"] == "PUBLIC_RELATION"
                              and r["payload"].get("relation_type") == "PROJECT_CONTEXTUALIZES_WORK"
                              and r["payload"].get("source_entity_id") == lid})
            if members:
                kind = "set"
                body["members"] = [self.ref(w) for w in members]
            else:
                self.gap("series", f"{lid}: no PROJECT_CONTEXTUALIZES_WORK relation names a work, so the series is "
                                   f"published as kind collection with no members")
        return self.migrate("PUBLIC_ENTITY", lid, path, src, "PRV_ENTITY", kind, body=body,
                            consumed={"preferred_label"}, about=about)

    def work_description(self, lid, s):
        src = s["payload"]
        caip = src["chain_identity"]["caip19"]
        body = {"label": lang(src.get("title") or lid),
                "identifiers": [{"scheme": "caip19", "value": caip}, {"scheme": "accession_number", "value": lid}]}
        return self.migrate("WORK_DESCRIPTION", lid, s["path"], src, "PRV_ENTITY", "object", body=body,
                            consumed={"title"}, about=[{"role": "primary", "ref": caip}])

    def accession_lot(self, lid, s):
        src = s["payload"]
        body = {"label": lang(lid), "identifiers": [{"scheme": "accession_number", "value": src.get("accession_number") or lid}]}
        if src.get("object_ids"):
            body["members"] = [sref(o) for o in src["object_ids"]]
        return self.migrate("ACCESSION_LOT", lid, s["path"], src, "PRV_ENTITY", "set", body=body,
                            consumed={"object_ids"})

    def public_relation(self, lid, s):
        src = s["payload"]
        if src["relation_type"] not in RELATION:
            self.gap("relations", f"{lid}: relation type {src['relation_type']} has no profile mapping; not published")
            return None
        kind, swap = RELATION[src["relation_type"]]
        a, b = src["source_entity_id"], src["target_entity_id"]
        if swap:
            a, b = b, a
        body = {"source": self.ref(a), "target": self.ref(b)}
        consumed = {"source_entity_id", "target_entity_id", "assertion_status"}
        if src.get("qualifier"):
            if all(TOKEN_RE.match(q) and len(q) <= 64 for q in src["qualifier"]):
                body["qualifier"] = src["qualifier"]
                consumed.add("qualifier")
        else:
            consumed.add("qualifier")
        return self.migrate("PUBLIC_RELATION", lid, s["path"], src, "PRV_RELATION", kind, body=body,
                            consumed=consumed, about=[{"role": "primary", "ref": self.ref(a)}])

    # -- decisions from the Museum's lot records -----------------------------------------------

    def accession(self, lid, s):
        src = s["payload"]
        lot = src["accession_number"]
        objs = src.get("object_ids") or []
        text = (f"Accession {lot}: {len(objs)} object{'s' if len(objs) != 1 else ''} ({', '.join(objs)}) "
                f"accessioned by {src.get('acquiring_institution', self.institution_name)}; acquisition method: "
                f"{src.get('acquisition_method')}; acceptance date: {src.get('acceptance_date')}.")
        body = {"decided_by": [{"agent": sref(INSTITUTION), "role": "accessioning_institution"}],
                "text": lang(text), "outcome": "accessioned"}
        auth = (src.get("source") or {}).get("acquisition_authorization") or next(
            (r for r in src.get("references") or [] if isinstance(r, str) and (".GAA-" in r or ".AQA-" in r)), None)
        if auth and auth in self.src:
            body["authority"] = sref(auth, "PRV_DECISION")
        about = [{"role": "primary", "ref": sref(lot)}] + [{"role": "object", "ref": sref(o)} for o in objs]
        self.coverage["step:accessioned"].append(lid)
        return self.migrate("ACCESSION", lid, s["path"], src, "PRV_DECISION", "accession", body=body,
                            consumed=set(), about=about)

    def authorization(self, lid, s, kind):
        src = s["payload"]
        status = src.get("authorization_status") or "authorized"
        text = src.get("permanent_collection_intent") or src.get("outcome") or lid
        if src.get("public_credit"):
            text += f" Credit line: {src['public_credit']}."
        role = "accepting_institution" if kind == "gift_acceptance" else "acquiring_institution"
        body = {"decided_by": [{"agent": sref(INSTITUTION), "role": role}], "text": lang(text),
                "outcome": status if TOKEN_RE.match(status) else "authorized"}
        gov = [g.get("decision_id") for g in src.get("governing_basis") or [] if isinstance(g, dict)
               and str(g.get("decision_id", "")).startswith("6529NM-GOV-")]
        if gov:
            body["authority"] = sref(gov[0], "PRV_DECISION")
        subj = src.get("subject_id") or lid.split(".GAA")[0].split(".AQA")[0]
        about = [{"role": "primary", "ref": sref(subj)}] + \
                [{"role": "object", "ref": sref(a["object_id"])} for a in src.get("assets") or [] if a.get("object_id")]
        consumed = {"permanent_collection_intent", "authorization_status"} if kind == "gift_acceptance" else set()
        return self.migrate(s["rt"], lid, s["path"], src, "PRV_DECISION", kind, body=body, consumed=consumed,
                            about=about)

    LICENCES = [  # (words in the Museum's basis, licence name, URI or None)
        (("CC BY-NC 4.0",), "CC BY-NC 4.0", "https://creativecommons.org/licenses/by-nc/4.0/"),
        (("CC0", "Creative Commons Zero"), "CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/"),
        (("Chromie Squiggles NFT License",), "Chromie Squiggles NFT License", None),
    ]

    def title_amendment(self, lid, s):
        """A TITLE_BINDING_AMENDMENT adds the Deed of Gift to the title bindings of an accession certificate.
        It is the Museum's act, so a PRV_DECISION `correction`: it names the accession decision it amends
        and the deed, and the deed's bound_to relations carry the bindings themselves."""
        src = s["payload"]
        text = src.get("supersession_reason") or lid
        body = {"decided_by": [{"agent": sref(INSTITUTION), "role": "registrar"}], "text": lang(text),
                "outcome": "amended"}
        about = [{"role": "primary", "ref": sref(src.get("accession_lot_id") or src.get("subject_id"))}]
        if src.get("supersedes") in self.src or src.get("supersedes") in self.prior.rows:
            about.append({"role": "amends", "ref": sref(src["supersedes"], "PRV_DECISION")})
        if any(b.get("added_instrument_sha256") == "sha256:" + self.DEED_SHA for b in src.get("title_bindings") or []):
            about.append({"role": "instrument", "ref": sref(self.DEED_ID, "PRV_DOCUMENT")})
        self.coverage["step:title"].append(lid)
        return self.migrate("TITLE_BINDING_AMENDMENT", lid, s["path"], src, "PRV_DECISION", "correction", body=body,
                            consumed={"supersession_reason"}, about=about)

    def field_amendment(self, lid, s):
        """A FIELD_CORRECTION_AMENDMENT corrects named fields of accessioned records without rewriting them: a
        correction decision about the lot that names each record it corrects. Release4.field_corrections
        applies the corrected values to those records' payloads."""
        src = s["payload"]
        body = {"decided_by": [{"agent": sref(INSTITUTION), "role": "registrar"}],
                "text": lang(src.get("supersession_reason") or lid), "outcome": "amended"}
        lot = src.get("accession_lot_id") or src.get("subject_id")
        about = [{"role": "primary", "ref": sref(lot)}]
        for rid in dict.fromkeys(r["record_id"] for r in src.get("corrected_fields") or []):
            if rid != lot:
                about.append({"role": "corrects", "ref": sref(rid)})
        self.coverage["step:correction"].append(lid)
        return self.migrate("FIELD_CORRECTION_AMENDMENT", lid, s["path"], src, "PRV_DECISION", "correction",
                            body=body, consumed={"supersession_reason"}, about=about)

    def statement_amendment(self, lid, s):
        """A SIGNED_STATEMENT_AMENDMENT adds a signed statement to an acquisition's record: a correction
        decision that names the record it amends and the statement."""
        src = s["payload"]
        st = src.get("signed_statement") or {}
        if EXCLUDED_STATEMENTS["name"] in json.dumps(st).lower() and not self.recorded_statement(st):
            self.gap("statements", f"{lid}: amends with RegularDad's statement, which is left out; not published")
            return None
        body = {"decided_by": [{"agent": sref(INSTITUTION), "role": "registrar"}],
                "text": lang(src.get("supersession_reason") or lid), "outcome": "amended"}
        about = [{"role": "primary", "ref": sref(src.get("accession_lot_id") or src.get("subject_id"))}]
        if src.get("supersedes") in self.src or src.get("supersedes") in self.prior.rows:
            about.append({"role": "amends", "ref": sref(src["supersedes"], "PRV_DECISION")})
        ref = (src.get("signed_statement") or {}).get("reference")
        if ref:
            about.append({"role": "instrument", "ref": sref(ref, "PRV_DOCUMENT")})
        self.coverage["step:title"].append(lid)
        return self.migrate("SIGNED_STATEMENT_AMENDMENT", lid, s["path"], src, "PRV_DECISION", "correction", body=body,
                            consumed={"supersession_reason"}, about=about)

    def rights(self, lid, s):
        """Release 1's mapping for its subjects (kind licence). A new rights record states the position the
        Museum's basis gives, as information: a named licence (kind licence), a public-domain dedication, or
        copyright held by the artist (kind copyright_status, status in_copyright). Display is never gated."""
        src = s["payload"]
        basis = src.get("basis") or lid
        self.coverage["step:rights"].append(lid)
        # the object it is about; a rights record about a work (Keys and Gates, #112) names the work instead
        target = next((src[k] for k in ("object_id", "work_entity_id", "entity_id", "subject_entity_id", "subject_id")
                       if isinstance(src.get(k), str) and src.get(k) != lid), None)
        if target is None:
            self.gap("rights", f"{lid}: names no object or work; not published")
            return None
        about = [{"role": "primary", "ref": sref(target)}]
        if lid in self.prior.rows:
            statuses = {g.get("grant_status") for g in (src.get("grants") or {}).values() if isinstance(g, dict)}
            body = {"scope": "all_listed_uses", "status": "restricted" if "denied" in statuses else "licensed",
                    "terms": lang(basis)}
            if "CC BY-NC 4.0" in basis:
                body["licence"] = {"name": "CC BY-NC 4.0", "uri": "https://creativecommons.org/licenses/by-nc/4.0/"}
            kind = "licence"
        else:
            body = {"scope": "all_listed_uses", "terms": lang(basis)}
            # the basis text only: a licence named elsewhere in the record (a note, a source title) is not its basis
            hit = next(((n, u) for words, n, u in self.LICENCES if any(w in str(basis) for w in words)), None)
            if hit:
                kind = "licence"
                body["licence"] = {"name": hit[0]}
                if hit[1]:
                    body["licence"]["uri"] = hit[1]
                body["status"] = "public_domain" if hit[0].startswith("CC0") else "licensed"
            else:
                kind = "copyright_status"
                body["status"] = "in_copyright"
        return self.migrate("RIGHTS_STATEMENT", lid, s["path"], src, "PRV_RIGHTS", kind, body=body,
                            consumed={"basis", "object_id"}, about=about)

    def observation(self, rt, lid, s, kind, method, target, result, consumed, observed_from=None):
        src = s["payload"]
        observed_to = to_second(src.get("observed_at")) or to_second(src.get("effective_at"))
        body = {"method": {"name": method}, "observed_from": observed_from or observed_to,
                "observed_to": observed_to, "target": target, "result": result}
        return self.migrate(rt, lid, s["path"], src, "PRV_OBSERVATION", kind, body=body, consumed=consumed,
                            effective_at=observed_to, about=[{"role": "primary", "ref": target}], mode="observed")

    def condition(self, lid, s):
        src = s["payload"]
        self.coverage["step:condition"].append(lid)
        return self.observation("CONDITION_REPORT", lid, s, "condition", "condition_report", sref(src["object_id"]),
                                {"assessments": src.get("assessments"), "outcome": src.get("outcome")},
                                {"assessments", "outcome", "object_id"})

    def visual(self, lid, s):
        src = s["payload"]
        times = re.findall(r'"\w+_at": "([^"]+)"', json.dumps(src.get("objects")))
        start = min(to_second(t) for t in times if to_second(t))
        return self.observation("VISUAL_OBSERVATION", lid, s, "render_capture", src["observation_kind"],
                                sref(src["subject_id"]), {"objects": src["objects"]}, {"objects", "observation_kind"},
                                observed_from=start)

    def wave_status(self, lid, s):
        src = s["payload"]
        result = {kk: src[kk] for kk in WAVE_RESULT_KEYS if kk in src}
        self.coverage["step:api_status"].append(lid)
        return self.observation("WAVE_STATUS_OBSERVATION", lid, s, "api_status", src["observation_method"],
                                src["source_url"], result, set(result) | {"observation_method", "source_url"})

    def program(self, lid, s):
        src = s["payload"]
        body = {"label": lang(src.get("title") or lid)}
        desc = " ".join(x for x in (src.get("subtitle"), src.get("curatorial_premise")) if isinstance(x, str))
        if desc:
            body["description"] = lang(desc[:4000])
        return self.migrate("ACCESSION_PROGRAM", lid, s["path"], src, "PRV_ENTITY", "program", body=body,
                            consumed={"title"})

    # -- governance decisions -------------------------------------------------------------------

    GOV_KIND = {"collection_preapproval": "governance", "collecting_scope": "policy_adoption",
                "donation_policy": "policy_adoption"}

    def gov_kind(self, src, lid=None) -> str:
        """policy_adoption when a policy text names the decision as adopting it (or it names the policy);
        gift_acceptance when a gift acceptance rests on it or it names a proposed gift; approval when a
        purchase authorization or a program rests on it; governance when the approved-collections register
        names it, or for a collecting-scope decision; approval otherwise."""
        lid = lid or src.get("decision_id")
        if lid in self.adopts:
            return "policy_adoption"
        if src.get("decision_class") in self.GOV_KIND:
            return self.GOV_KIND[src["decision_class"]]
        if lid in self.scope_govs:
            return "governance"
        if lid in self.gift_govs or any(r.startswith("6529NM-PG-") for r in src.get("references") or []
                                        if isinstance(r, str)):
            return "gift_acceptance"
        if lid in self.purchase_govs or lid in self.program_govs:
            return "approval"
        first = re.split(r"(?<=[.;])\s", (src.get("authority_effect") or src.get("title") or ""))[0].lower()
        if "collecting scope" in first or "within the collection's scope" in first or "preapprov" in first:
            return "governance"
        return "approval"

    def check_decision_time(self, lid, decided, src):
        """The record's effective_at against the decision time its own evidence states, and the live API's."""
        blob = json.dumps(src)
        stated = None
        m = re.search(r"decision_time (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", blob)
        if m:
            stated = m.group(1) + "Z"
        m2 = re.search(r"decided (\d{1,2}) (January|February|March|April|May|June|July|August|September|October|"
                       r"November|December) (\d{4}) at (\d\d):(\d\d) UTC", blob)
        if m2 and decided:
            d = time.strptime(f"{m2.group(1)} {m2.group(2)} {m2.group(3)} {m2.group(4)}:{m2.group(5)}", "%d %B %Y %H:%M")
            if time.strftime("%Y-%m-%dT%H:%M", d) != decided[:16]:
                self.gap("decision_time", f"{lid}: effective_at {decided} differs from the decision time its "
                                          f"evidence states ({m2.group(0)})", decision=lid)
        if stated and decided and stated != decided:
            self.gap("decision_time", f"{lid}: effective_at {decided} differs from decision_time {stated} in its "
                                      f"evidence", decision=lid)
        live = self.live_wave.get(lid.rsplit("-", 1)[-1], {}).get("decided")
        if live and decided and live != decided:
            self.gap("decision_time", f"{lid}: effective_at {decided}; the live Wave API decision time is {live}",
                     decision=lid)

    def plan_decision_links(self):
        self.gov_about = defaultdict(list)
        self.gift_govs, self.purchase_govs, self.program_govs, self.scope_govs = set(), set(), set(), set()
        for lid, s in self.src.items():
            for g in s["payload"].get("governing_basis") or [] if isinstance(s["payload"], dict) else []:
                gid = g.get("decision_id") if isinstance(g, dict) else None
                if gid and s["rt"] == "ACQUISITION_AUTHORIZATION" and gid.startswith("6529NM-GOV-"):
                    self.purchase_govs.add(gid)
            if s["rt"] == "WAVE_STATUS_OBSERVATION" and str(s["payload"].get("proposal_id", "")).startswith("6529NM-PG-"):
                self.gift_govs.add(f"6529NM-GOV-{s['payload'].get('serial_no')}")
            if s["rt"] == "GIFT_ACCEPTANCE_AUTHORIZATION":
                self.gift_govs |= {r for r in s["payload"].get("references") or []
                                   if isinstance(r, str) and r.startswith("6529NM-GOV-")}
                lot = s["payload"].get("subject_id")
                for g in s["payload"].get("governing_basis") or []:
                    obs = self.src.get(g.get("decision_id")) if isinstance(g, dict) else None
                    if obs and obs["rt"] == "WAVE_STATUS_OBSERVATION" and lot:
                        gid = f"6529NM-GOV-{obs['payload'].get('serial_no')}"
                        ref = self.lot_ca.get(lot) or lot
                        if ref not in self.gov_about[gid]:
                            self.gov_about[gid].append(ref)
            if s["rt"] == "GOVERNANCE_DECISION":
                for r in s["payload"].get("references") or []:
                    if isinstance(r, str) and re.fullmatch(r"6529NM\.\d{4}\.\d{3}", r):
                        ref = self.lot_ca.get(r) or r
                        if ref not in self.gov_about[lid]:
                            self.gov_about[lid].append(ref)
            if s["rt"] == "ACCESSION_PROGRAM":
                gid = ((s["payload"].get("authorities_and_sources") or {}).get("authorizing_decision") or {}).get(
                    "governance_record_id")
                if gid:
                    self.program_govs.add(gid)
        for eid, e in self.entities.items():
            if e["entity_type"] in ("ACQUISITION_PROGRAM", "CURATED_ACQUISITION") and "6529NM-AP-01" in json.dumps(e):
                self.program_govs |= set(re.findall(r"6529NM-GOV-943899", json.dumps(e)))
        # Keys and Gates: the Main Stage card that funded the open call; its selections cite it as authority
        if "6529NM-AP-ENT-0002" in self.entities and not self.gov_about.get("6529NM-GOV-943899"):
            self.gov_about["6529NM-GOV-943899"] = ["6529NM-AP-ENT-0002"]
            self.program_govs.add("6529NM-GOV-943899")
        ac = "records/collections/approved-collections.json"
        if ac in self.t.files:
            self.scope_govs = set(re.findall(r"6529NM-GOV-\d+", self.t.read(ac).decode("utf8", "replace")))
        for lid, s in self.src.items():
            if s["rt"] in ("GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION"):
                lot = s["payload"].get("subject_id")
                for g in s["payload"].get("governing_basis") or []:
                    gid = g.get("decision_id") if isinstance(g, dict) else None
                    if gid and gid.startswith("6529NM-GOV-") and lot:
                        ref = self.lot_ca.get(lot) or lot
                        if ref not in self.gov_about[gid]:
                            self.gov_about[gid].append(ref)
        for eid, e in self.entities.items():
            if e["entity_type"] in ("ACQUISITION_PROGRAM", "CURATED_ACQUISITION"):
                for gid in sorted(set(re.findall(r"6529NM-GOV-\d+", json.dumps(e)))):
                    if eid not in self.gov_about[gid] and not (e["entity_type"] == "ACQUISITION_PROGRAM"
                                                               and self.gov_about[gid]):
                        self.gov_about[gid].append(eid)
        for lid, s in self.src.items():
            if s["rt"] == "ACCESSION_PROGRAM":
                gid = ((s["payload"].get("authorities_and_sources") or {}).get("authorizing_decision") or {}).get(
                    "governance_record_id")
                if gid:
                    self.gov_about[gid] = [lid]

    def derived_gift_decisions(self):
        """A proposed gift's Wave decision, where the Museum holds its Wave status observation and no
        GOVERNANCE_DECISION record: 1276093 (lot .002) and 1296797 (lot .003)."""
        for lid, s in sorted(self.src.items()):
            if s["rt"] != "WAVE_STATUS_OBSERVATION":
                continue
            pl = s["payload"]
            serial = str(pl.get("serial_no"))
            gid = f"6529NM-GOV-{serial}"
            if gid in self.src or gid in self.records:
                continue
            # the one gift acceptance that names the serial as a whole number (1276093 must not match 12760931)
            serial_re = re.compile(rf"(?<!\d){re.escape(serial)}(?!\d)")
            gaas = [a for a in self.src.values()
                    if a["rt"] == "GIFT_ACCEPTANCE_AUTHORIZATION" and serial_re.search(json.dumps(a["payload"]))]
            if len(gaas) != 1:
                self.build_failures.append(f"{lid}: Wave serial {serial} has no GOVERNANCE_DECISION record and is named "
                                           f"by {len(gaas)} gift acceptances, not one; no decision derived")
                continue
            lot = gaas[0]["payload"].get("subject_id")
            m = re.search(r"decision time (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)", json.dumps(gaas[0]["payload"]))
            decided = m.group(1) + "Z" if m else None
            observed = to_second(pl.get("observed_at") or pl.get("effective_at"))
            status = pl.get("source_status") or pl.get("drop_type")
            text = (f"The 6529 Network decided proposed gift {pl.get('proposal_id')} in the Museum Wave "
                    f"(drop {pl.get('drop_id')}, serial {serial}): Wave status {status}"
                    f"{', rating ' + str(pl['rating']) + ' TDH from ' + str(pl.get('rater_count')) + ' raters' if pl.get('rating') else ''}. "
                    f"The Museum's gift acceptance {lot + '.GAA-01' if lot else ''} and accession follow from it.")
            about = [{"role": "primary", "ref": pl["source_url"]}] if URI_RE.match(pl.get("source_url") or "") else []
            if lot:
                about.append({"role": "acquisition", "ref": sref(self.lot_ca.get(lot) or lot)})
            ev = [{"class": "B", "ref": sref(lid, "PRV_OBSERVATION"), "supports": "wave_status",
                   "label": f"Wave API status {status}, observed {observed}"},
                  self.source_evidence("WAVE_STATUS_OBSERVATION", lid, s["path"])]
            p = self.core("PRV_DECISION", "gift_acceptance", gid, decided or observed,
                          {"decided_by": [{"agent": f"https://6529.io/waves/{pl.get('wave_id') or MUSEUM_WAVE}",
                                           "role": "tdh_vote"}],
                           "text": lang(text), "outcome": "adopted" if status == "WINNER" else "open"},
                          ev, about=about or None,
                          ext={"wave_serial": serial, "proposal_id": pl.get("proposal_id"),
                               "derived_from": lid, "decision_time_source": "gift acceptance record" if decided
                               else "observation time; the Museum record gives no decision time"})
            self.emit(p, f"Wave decision {serial}: proposed gift {pl.get('proposal_id')}",
                      kind_area="decision:gift_acceptance", sources=[s["path"]])
            if not decided:
                self.gap("decisions", f"{gid}: no decision time in the Museum's records; effective_at is the "
                                      f"observation time {observed}")
            self.gap("decisions", f"{gid}: no GOVERNANCE_DECISION record in the Museum repository; release 3 "
                                  f"derives the decision from {lid} (add a GOV record)")

    def wave_decision(self, lid, s=None, entry=None):
        """A decision of the 6529 Network in a Wave: one PRV_DECISION and one api_status observation."""
        if s:
            src, path = s["payload"], s["path"]
            source = src.get("source") or {}
            serial = str(source.get("wave_serial") or lid.rsplit("-", 1)[1])
            status = source.get("status")
            observed = to_second(src.get("observed_at") or source.get("status_observed_at"))
            decided = to_second(src.get("effective_at"))     # the Wave decision time, per the record
            self.check_decision_time(lid, decided, src)
            first = re.split(r"(?<=[.;])\s", src.get("authority_effect") or "")[0]
            title = src.get("title") or f"Wave decision {serial}: {first}"
            if isinstance(src.get("title"), str) and src["title"].strip():
                self.decision_titles[lid] = src["title"].strip()      # 9: the record's own title
            text = src.get("authority_effect") or title
            outcome = {"adopted": "adopted", "not_adopted": "not_adopted"}.get(src.get("decision_status"),
                                                                               src.get("decision_status") or "open")
            drop = source.get("drop_id")
            url = source.get("uri")
            api = source.get("status_evidence_uri") or (f"https://api.6529.io/api/drops/{drop}" if drop else url)
            notes = " ".join(e.get("notes", "") for e in src.get("evidence_refs") or [] if isinstance(e, dict))
            kind = self.gov_kind(src, lid)
            wave = MAIN_STAGE if MAIN_STAGE in (url or "") else MUSEUM_WAVE
        else:
            src, path = entry, "records/governance/decisions.json"
            serial = str(entry["serial_no"])
            status = entry.get("observed_wave_status")
            observed = to_second(self.register_snapshot)
            decided = to_second(entry.get("created_at"))
            self.gap("decision_time", f"{lid}: no per-decision governance record, and the register gives no decision "
                                      f"time; effective_at is the proposal's creation time {decided}"
                                      + (f". The live Wave API gives decision time {self.live_wave[serial]['decided']}"
                                         if self.live_wave.get(serial, {}).get("decided") else ""), decision=lid)
            title = entry["title"]
            if isinstance(title, str) and title.strip():
                self.decision_titles[lid] = title.strip()             # 9: the register's title
            text = f"{entry['title']}. Governance effect recorded by the Museum's register: {entry.get('governance_effect')}."
            outcome = {"adopted": "adopted", "not_adopted": "not_adopted"}.get(entry.get("governance_effect"), "open")
            drop = entry.get("drop_id")
            url = entry.get("source_url")
            api = f"https://api.6529.io/api/drops/{drop}" if drop else url
            notes = f"drop_type {status}; rating {entry.get('rating')}; raters_count {entry.get('raters_count')}"
            kind = self.gov_kind(entry, lid)
            wave = MUSEUM_WAVE
        live = self.live_wave.get(serial)
        if live and status and live["status"] != status:
            self.gap("decisions", f"{lid}: the Museum record says {status} (observed {observed}); the live Wave API "
                                  f"read on {live['observed']} says {live['status']}. The record publishes the Museum's "
                                  f"value; a register revision is needed", decision=lid)
        if not observed:
            self.gap("decisions", f"{lid}: no observation time for its Wave status")
            observed = decided
        result = {"drop_type": status, "wave_serial": serial}
        m = re.search(r"\b(\d+) voters\b", notes)
        if m:
            result["raters_count"] = int(m.group(1))     # the Museum's newer wording: "27 voters; decided ..."
        # change 25 (release 14): the Museum's prose now spells out numbers under a hundred ("Twenty voters; no
        # decision yet", "sixth in the Wave"), as in the 7 December 2026 correction of 6529NM-GOV-1052714
        if "raters_count" not in result:
            n = [word_number(w) for w in re.findall(r"\b([A-Za-z]+(?:-[A-Za-z]+)?) voters\b", notes)]
            if any(x is not None for x in n):
                result["raters_count"] = next(x for x in n if x is not None)
        if not re.search(r"place (\d+)", notes):
            n = [word_number(w, ordinal=True) for w in re.findall(r"\b([A-Za-z]+(?:-[A-Za-z]+)?) in the Wave\b", notes)]
            if any(x is not None for x in n):
                result["place"] = next(x for x in n if x is not None)
        m = re.search(r"decided (\d{1,2} \w+ \d{4} at \d\d:\d\d) UTC", notes)
        if m:
            result["decided"] = m.group(1) + " UTC"
        for key, rx in (("rating", r"\brating (\d+)"), ("raters_count", r"raters_count (\d+)"),
                        ("decision_time", r"decision_time (\S+?Z)"), ("place", r"place (\d+)")):
            m = re.search(rx, notes)
            if m:
                result[key] = int(m.group(1)) if m.group(1).isdigit() else m.group(1)
        if drop:
            result["drop_id"] = drop
        obs_id = f"{lid}.API-01"
        ev = [{"class": "B", "ref": self.t.blob_url(path), "supports": "source_record", "label": f"Museum record {lid}"}]
        c = self.content_ref(path, self.t.read(path), "application/json")
        if c:
            ev[0]["content"] = c
        more, _ = self.convert_evidence(src.get("evidence_refs")) if s else ([], False)
        obs = self.core("PRV_OBSERVATION", "api_status", obs_id, observed,
                        {"method": {"name": "wave_api_drop_readback", "ref": api} if api and URI_RE.match(api)
                                    else {"name": "wave_api_drop_readback"},
                         "observed_from": observed, "observed_to": observed,
                         "target": api if api and URI_RE.match(api) else (url or f"{GH}"), "result": result},
                        ev + more, about=[{"role": "primary", "ref": sref(lid, "PRV_DECISION")}], mode="observed")
        self.emit(obs, f"Wave status of decision {serial}: {status}", kind_area="step:api_status", sources=[path])
        body = {"decided_by": [{"agent": f"https://6529.io/waves/{wave}", "role": "tdh_vote"}],
                "text": lang(text[:8000] or title), "outcome": outcome if TOKEN_RE.match(outcome) else "open"}
        # PRV_DECISION authority is the policy or mandate the decision rests on. General references do not
        # establish that mandate; they remain in ext.6529networkmuseum.references (Museum issue 198).
        about = [{"role": "primary", "ref": url}] if url and URI_RE.match(url) else []
        for ref in (self.gov_about.get(lid, []) if kind not in ("policy_adoption", "governance") else []):
            about.append({"role": "program" if ref in self.src and self.src[ref]["rt"] == "ACCESSION_PROGRAM"
                          or self.entities.get(ref, {}).get("entity_type") == "ACQUISITION_PROGRAM" else "acquisition",
                          "ref": sref(ref)})
        # Builder change 13 (release 5 on beta.3): a governance vote that covered an acquisition in advance, such as
        # the 5 June 2026 preapproval of Art Blocks gifts behind lot .001, names that curated acquisition with role
        # `authority`, so a reader links the gift to the Network's vote without calling the vote the acquisition.
        if kind == "governance":
            for ref in self.gov_about.get(lid, []):
                if self.entities.get(ref, {}).get("entity_type") == "CURATED_ACQUISITION":
                    about.append({"role": "authority", "ref": sref(ref)})
        pols = sorted(self.adopts.get(lid, []))
        for pid in pols:
            doc = self.policy_docs.get(pid)
            if doc:
                about.append({"role": "adopts", "ref": sref(doc, "PRV_DOCUMENT")})
            if kind != "policy_adoption":
                self.gap("decisions", f"{lid} names policy {pid} but its kind is {kind}")
        if kind == "policy_adoption" and not pols:
            self.gap("decisions", f"{lid}: a policy adoption whose policy text the build cannot find")
        about = about or None
        ev2 = ev + [{"class": "B", "ref": sref(obs_id, "PRV_OBSERVATION"), "supports": "wave_status",
                     "label": f"Wave API status {status}, observed {observed}"}] + more
        # change 25 (release 14): an open vote has no decision time; its effective_at is the time of the read
        ext = {"title": title, "wave_serial": serial, "source_path": path,
               "effective_at_basis": ("wave_status_read" if outcome == "open" else "wave_decision_time") if s
               else "proposal_created_at"}
        if s:
            ext.update({kk: v for kk, v in src.items() if kk in ("decision_status", "record_status", "review_status",
                                                                  "proposal_text_sha256", "references")})
        else:
            ext.update({kk: v for kk, v in entry.items() if kk not in ("title",)})
        p = self.core("PRV_DECISION", kind, lid, decided or observed, body, ev2, about=about, ext=ext)
        self.emit(p, title or lid, kind_area=f"decision:{kind}", sources=[path])

    # -- events ---------------------------------------------------------------------------------

    def block_time(self, num) -> str | None:
        """The UTC time of an Ethereum mainnet block, from blocktimes.json or a read of both public endpoints that
        agree (then cached)."""
        if num is None:
            return None
        key = str(int(num))
        if key not in self.blocktimes:
            x, y = rpc_both("eth_getBlockByNumber", [hex(int(num)), False])
            if (x["hash"].lower(), int(x["timestamp"], 16)) != (y["hash"].lower(), int(y["timestamp"], 16)):
                raise SystemExit(f"block {key}: the endpoints disagree ({x['hash']} at {x['timestamp']}; "
                                 f"{y['hash']} at {y['timestamp']})")
            ts = int(x["timestamp"], 16)
            self.blocktimes[key] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
            (HERE / "blocktimes.json").write_text(json.dumps(self.blocktimes, indent=1, sort_keys=True), encoding="utf8")
        return self.blocktimes[key]

    def event(self, lid, kind, when, objects, participants, summary, evidence, about, effective_at, area, sources):
        body = {"when": when, "objects": objects, "summary": lang(summary)}
        if participants:
            body["participants"] = participants
        p = self.core("PRV_EVENT", kind, lid, effective_at, body, evidence, about=about, certainty="certain")
        self.emit(p, summary[:128], kind_area=area, sources=sources)
        return lid

    def chain_ev(self, tx, label, block=None):
        item = {"class": "A", "ref": f"https://etherscan.io/tx/{tx}", "supports": "transaction", "label": label[:200]}
        return item

    def lot_events(self):
        """Receipts (one event per transaction into the Museum), mints, and the sale of each purchase."""
        for lot in sorted(set(self.lot_objects) | {s["payload"].get("subject_id") for s in self.src.values()
                                                   if s["rt"] in ("GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION")}):
            if not lot or not re.fullmatch(r"6529NM\.\d{4}\.\d{3}", lot):
                continue
            auths = [(lid, s) for lid, s in self.src.items() if s["rt"] in (
                "GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION") and s["payload"].get("subject_id") == lot]
            stmt = self.src.get(lot)
            objs = self.lot_objects.get(lot, [])
            ca = self.lot_ca.get(lot)
            receipts = []
            for alid, s in auths:
                pl = s["payload"]
                rs = pl.get("custody_receipts") or ([pl["custody_receipt"]] if pl.get("custody_receipt") else [])
                for r in rs:
                    receipts.append((r, alid, s["path"]))
            seen = set()
            receipts.sort(key=lambda x: (x[0]["block_number"], x[0]["transaction_hash"]))
            n = 0
            for r, alid, path in receipts:
                tx = r["transaction_hash"].lower()
                to = r.get("to")
                if not isinstance(to, str) or to.lower() != MUSEUM_ADDR:   # a receipt is a transfer to the Museum
                    raise SystemExit(f"{lot}: custody receipt {tx} is to {to!r}, not {MUSEUM_ADDR}")
                if tx in seen:
                    continue
                seen.add(tx)
                n += 1
                moved = [lg["object_id"] for lg in r.get("logs") or [] if lg.get("object_id")]
                if not moved and r.get("transfer_count") == len(objs):
                    moved = list(objs)
                if not moved:
                    self.gap("events", f"{lot}: receipt {tx} names no objects")
                    continue
                tokens = [self.object_token.get(o) or o for o in moved]
                when = to_second(r.get("block_time")) or ""
                parts = [{"agent": caip10(r["from"]), "role": "sender"},
                         {"agent": sref(INSTITUTION), "role": "recipient"}]
                summ = (f"{len(moved)} token{'s' if len(moved) != 1 else ''} of lot {lot} "
                        f"({', '.join(moved)}) transferred from {r['from'].lower()} to the Museum's custody address "
                        f"{MUSEUM_ADDR} (networkmuseum.6529.eth) in transaction {tx}, block {r['block_number']}.")
                ev = [self.chain_ev(tx, f"Ethereum transaction {tx}"),
                      {"class": "B", "ref": sref(alid, "PRV_DECISION"), "supports": "custody_receipt",
                       "label": f"Custody receipt recorded in {alid}"}]
                about = [{"role": "primary", "ref": sref(o)} for o in moved]
                if ca:
                    about.append({"role": "acquisition", "ref": sref(ca)})
                lid = self.event(f"{lot}.RECEIPT.{n:02d}", "transfer", when, tokens, parts, summ, ev, about,
                                 when or self.fallback_time, "step:received", [path])
                self.receipts[lot].append(lid)
            if not receipts:
                self.gap("events", f"{lot}: no custody receipt in its authorization record; no transfer event",
                         lot=lot)
            # mints and the Museum's own purchase payment
            if stmt:
                sched = (stmt["payload"].get("provenance_schedule") or {}).get("objects") or []
                for o in sched:
                    for e in o.get("events") or []:
                        if e.get("kind") == "mint":
                            when = to_second(e.get("time"))
                            self.event(f"{o['object_id']}.MINT", "mint", when, [o["chain_object"]],
                                       [{"agent": caip10(e["to"]), "role": "first_holder"}],
                                       f"{o['chain_object']} minted to {e['to']} in transaction {e['tx']}, "
                                       f"block {e['block']}.",
                                       [self.chain_ev(e["tx"], f"Mint transaction {e['tx']}"),
                                        {"class": "A", "ref": sref(lot), "supports": "provenance_schedule",
                                         "label": f"Provenance schedule of {lot}"}],
                                       [{"role": "primary", "ref": sref(o["object_id"])}], when, "step:minted",
                                       [stmt["path"]])
                if not sched:
                    self.gap("events", f"{lot}: no provenance schedule in its accession statement; no mint events",
                             lot=lot)
            for alid, s in auths:
                pay = (s["payload"].get("consideration") or {}).get("payment_transaction")
                if not pay:
                    continue
                wei = wei_of(pay) or wei_of(s["payload"]["consideration"])
                tx = pay["transaction_hash"].lower()
                when = to_second(pay.get("block_time"))
                agent = (s["payload"].get("executing_agent") or {})
                summ = (f"Purchase of lot {lot} ({', '.join(objs)}): {eth(wei)} paid by {pay['from'].lower()}"
                        f"{' (' + agent.get('role', '').replace('_', ' ') + ')' if agent.get('role') else ''} "
                        f"to {pay['to'].lower()} in transaction {tx}, block {pay['block_number']}.")
                self.sale_txs.add(tx)
                about = [{"role": "primary", "ref": sref(o)} for o in objs] + \
                        ([{"role": "acquisition", "ref": sref(ca)}] if ca else [])
                self.event(f"{lot}.SALE.01", "sale", when, [self.object_token.get(o, o) for o in objs],
                           [{"agent": caip10(pay["from"]), "role": "buyer_agent"},
                            {"agent": caip10(pay["to"]), "role": "payee"},
                            {"agent": sref(INSTITUTION), "role": "acquiring_institution"}],
                           summ, [self.chain_ev(tx, f"Payment transaction {tx}"),
                                  {"class": "B", "ref": sref(alid, "PRV_DECISION"), "supports": "consideration",
                                   "label": f"Consideration recorded in {alid}"}],
                           about, when, "step:paid", [s["path"]])

    def funding_events(self):
        """Money that funded acquisitions and programs: card payouts to the Museum Safe, contributions, and
        the Safe's transfers to purchasing wallets. Each is a transfer of ETH."""
        packages = {
            "evidence/chromie-squiggle-6529-funding/summary.json": ("6529NM.2026.006", None),
            "evidence/xcopy-max-pain-4188-funding/summary.json": ("6529NM.2026.004", None),
            "evidence/permanent-pepe-program/summary.json": (None, "6529NM-AP-02"),
            "evidence/keys-and-gates-artist-payments/summary.json": (None, "6529NM-AP-ENT-0002"),
            "evidence/terraforms-acquisition-authorization/summary.json": (None, "6529NM-AP-03"),
        }
        n = Counter()
        for path, (lot, prog) in packages.items():
            if path not in self.t.files:
                self.gap("events", f"{path} is not in the tree; its payments are not published")
                continue
            j = self.t.json(path)
            subject = self.lot_ca.get(lot) if lot else prog
            key = lot or prog

            def walk(o, name):
                if isinstance(o, dict):
                    tx = o.get("transaction_hash") or o.get("tx_hash")
                    if isinstance(tx, str) and re.fullmatch(r"0x[0-9a-fA-F]{64}", tx) and o.get("from") and o.get("to") \
                            and name not in ("payments", "transfers", "purchases"):
                        yield name, o
                    for kk, v in o.items():
                        yield from walk(v, kk)
                elif isinstance(o, list):
                    for v in o:
                        yield from walk(v, name)
            extra = []
            for o in j.get("outgoing_transactions") or []:
                if o.get("recipient_role") == "museum_safe" and j.get("acquisition_agent_address"):
                    extra.append((o.get("role") or "transfer_to_museum_safe",
                                  {**o, "from": j["acquisition_agent_address"], "to": MUSEUM_ADDR}))
            def safe_calls(o, name):   # Museum Safe executions: the value leaves the Safe in an inner call
                if isinstance(o, dict):
                    tx = o.get("transaction_hash") or o.get("tx_hash")
                    ic = o.get("inner_call")
                    if tx and isinstance(ic, dict) and wei_of(ic) and (o.get("to") or "").lower() == MUSEUM_ADDR:
                        yield name, {**o, "from": MUSEUM_ADDR, "to": ic["to"], "value_wei": str(wei_of(ic))}
                    for item in o.get("safe_executions_in_batch") or []:
                        if tx and wei_of(item) and item.get("to"):
                            yield name, {**o, "from": MUSEUM_ADDR, "to": item["to"], "value_wei": str(wei_of(item))}
                    for kk, v in o.items():
                        yield from safe_calls(v, kk)
                elif isinstance(o, list):
                    for v in o:
                        yield from safe_calls(v, name)
            extra += list(safe_calls(j, ""))
            cands = extra + list(walk(j, ""))
            cands.sort(key=lambda no: (int(no[1].get("block_number") or 0), (no[1].get("transaction_hash") or no[1].get("tx_hash")).lower()))
            for name, o in cands:
                tx = (o.get("transaction_hash") or o.get("tx_hash")).lower()
                wei = wei_of(o)
                transfer = (tx, o["from"].lower(), o["to"].lower(), wei)    # one transaction can make several transfers
                if tx in self.sale_txs or transfer in self.funding_txs or not wei:
                    continue
                self.funding_txs.add(transfer)
                n[key] += 1
                when = to_second(o.get("block_time") or o.get("block_timestamp")) or self.block_time(o.get("block_number"))
                role = name.replace("_", " ").strip() or "transfer"
                summ = (f"{eth(wei)} transferred from {o['from'].lower()} to {o['to'].lower()} in transaction {tx}, "
                        f"block {o.get('block_number')}: {role}, for {key}.")
                about = [{"role": "primary", "ref": sref(subject)}] if subject else None
                self.event(f"{key}.FUNDS.{n[key]:02d}", "transfer", when, [ETH],
                           [{"agent": caip10(o["from"]), "role": self.fund_role(name, o["from"], True)},
                            {"agent": caip10(o["to"]), "role": self.fund_role(name, o["to"], False)}],
                           summ, [self.chain_ev(tx, f"Transaction {tx}"),
                                  {"class": "A", "ref": self.t.blob_url(path), "supports": "funding_evidence",
                                   "label": f"Museum evidence package {path.split('/')[1]}"}],
                           about, when, "step:paid", [path])
            if not n[key]:
                self.gap("events", f"{path}: no funding transaction found")

    MEMES_PAYOUT = "0x4b76837f8d8ad0a28590d06e53dcd44b6b7d4554"   # the address that pays Meme Card artist proceeds

    def fund_role(self, name: str, addr: str, payer: bool) -> str:
        """The role of each side of a funding transfer: the Museum Safe, Meme Card proceeds, a contributor,
        a purchasing agent, or plainly payer and payee."""
        a = addr.lower()
        if a == MUSEUM_ADDR:
            return "museum_safe"
        if a == self.MEMES_PAYOUT:
            return "meme_card_proceeds"
        if payer and "contribution" in name:
            return "contributor"
        if not payer and ("purchas" in name or "safe_transfer" in name):
            return "purchasing_agent"
        if payer and "residual" in name:
            return "acquisition_agent"
        return "payer" if payer else "payee"

    def keys_and_gates(self):
        """The open call: one selection decision per selected work (its Wave status observed), and the
        payment of each selected artist."""
        sel = "records/programs/6529NM-AP-01/selected-works.json"
        outs = sorted(p for p in self.t.files if re.match(r"records/programs/6529NM-AP-01/outcomes/OUT-\d{3}\.json$", p))
        out_work = {}
        for rid, s in self.src.items():
            pass
        for eid, e in self.entities.items():
            if e["entity_type"] == "WORK":
                for m in re.findall(r"6529NM-AP-01-OUT-\d{3}", json.dumps(e)):
                    out_work.setdefault(m, eid)
        for path in outs:
            o = self.t.json(path)
            rid = o["record_id"]
            se = o.get("selection_evidence") or {}
            work = out_work.get(rid)
            if not work:
                self.gap("keys_and_gates", f"{rid}: no work entity names this outcome")
                continue
            observed = to_second(se.get("observed_at"))
            decided = to_second(se.get("decision_at"))
            api = f"https://api.6529.io/api/drops/{se['submission_drop_id']}"
            obs_id = f"{rid}.API-01"
            ev = [{"class": "B", "ref": self.t.blob_url(path), "supports": "source_record", "label": f"PROGRAM_OUTCOME {rid}"}]
            c = self.content_ref(path, self.t.read(path), "application/json")
            if c:
                ev[0]["content"] = c
            obs = self.core("PRV_OBSERVATION", "api_status", obs_id, observed,
                            {"method": {"name": "wave_api_drop_readback", "ref": api}, "observed_from": observed,
                             "observed_to": observed, "target": api,
                             "result": {"drop_type": se.get("drop_type"), "winner_place": se.get("winner_place"),
                                        "vote_total": se.get("vote_total"), "voter_count": se.get("voter_count"),
                                        "submission_serial_no": se.get("submission_serial_no"),
                                        "decision_at": se.get("decision_at")}},
                            ev, about=[{"role": "primary", "ref": sref(rid, "PRV_DECISION")}], mode="observed")
            self.emit(obs, f"Keys and Gates selection {rid}: {se.get('drop_type')}", kind_area="step:api_status",
                      sources=[path])
            text = (f"The Keys and Gates open call selected \"{o.get('title')}\" by {o['artist']['handle']} "
                    f"(place {se.get('winner_place')}, {se.get('voter_count')} voters) for acquisition by the "
                    f"6529 Network Museum. The work is selected and unminted; it is not accessioned.")
            p = self.core("PRV_DECISION", "selection", rid, decided or observed,
                          {"decided_by": [{"agent": f"https://6529.io/waves/{se['wave_id']}", "role": "tdh_vote"}],
                           "text": lang(text), "outcome": "selected",
                           "authority": sref("6529NM-GOV-943899", "PRV_DECISION")},
                          ev + [{"class": "B", "ref": sref(obs_id, "PRV_OBSERVATION"), "supports": "wave_status",
                                 "label": f"Wave API status {se.get('drop_type')}, observed {observed}"}],
                          about=[{"role": "primary", "ref": sref(work)},
                                 {"role": "program", "ref": sref("6529NM-AP-ENT-0002")}],
                          ext={"status": o.get("status"), "source_path": path})
            self.emit(p, f"Keys and Gates selection: {o.get('title')}", kind_area="decision:selection", sources=[path])
            self.kg_out_work[rid] = work
        # payments to the artists
        path = "evidence/keys-and-gates-artist-payments/summary.json"
        if path not in self.t.files:
            self.gap("keys_and_gates", "no artist payment evidence in the tree")
            return
        j = self.t.json(path)
        n = 0
        for pay in j.get("payments") or []:
            for tr in pay.get("transfers") or []:
                matched = tr.get("matched_outcomes") or []
                for mo in matched:                # an empty match is listed under unmatched_transfers below
                    rid = mo["outcome_id"]
                    work = self.kg_out_work.get(rid)
                    if not work:
                        continue
                    wei = wei_of(tr) // len(matched)
                    n += 1
                    when = to_second(pay.get("block_timestamp"))
                    tx = pay["tx_hash"].lower()
                    self.sale_txs.add(tx)
                    share = (f" ({len(matched)} selected works paid in one transfer of {eth(wei_of(tr))})"
                             if len(matched) > 1 else "")
                    self.event(f"{rid}.PAYMENT", "sale", when, [sref(work)],
                               [{"agent": sref(INSTITUTION), "role": "buyer"},
                                {"agent": caip10(tr["payee"]), "role": "artist_payee"}],
                               f"The Museum Safe paid {eth(wei)} to {mo['handle']} ({tr['payee'].lower()}) for the "
                               f"selected Keys and Gates work {work}{share} in transaction {tx}, block "
                               f"{pay['block_number']}.",
                               [self.chain_ev(tx, f"Safe transaction {tx}"),
                                {"class": "A", "ref": self.t.blob_url(path), "supports": "payment_evidence",
                                 "label": "Keys and Gates artist payments evidence package"}],
                               [{"role": "primary", "ref": sref(work)},
                                {"role": "program", "ref": sref("6529NM-AP-ENT-0002")}],
                               when, "step:paid", [path])
        # 8. a payment amendment names an unmatched transfer as the payment of its place
        amended = {}
        row_re = re.compile(r"^\|\s*(\d+)\s*\|[^|]*`(6529NM-W-\d{4})`[^|]*\|\s*([^|]+?)\s*\|\s*`(0x[0-9a-fA-F]{40})`\s*\|"
                            r"\s*([\d.]+) ETH\s*\|\s*(?:[A-Z]+:\s*)?`(0x[0-9a-fA-F]{64})`\s*\|\s*([\d,]+)\s*\|", re.M)
        for apath in sorted(x for x in self.t.files
                            if re.fullmatch(r"records/programs/6529NM-AP-01/public/place-\d+-payment-amendment-[\d-]+\.md", x)):
            atext = self.t.read(apath).decode("utf8")
            arid = re.search(r"Record ID `(6529NM-AP-01-PAYMENT-[A-Z0-9-]+)`", atext)
            if not arid:
                self.build_failures.append(f"{apath}: no record ID")
                continue
            rows_found = 0
            for m in row_re.finditer(atext):
                place, work, artist, payee, amount, tx, block = m.groups()
                rows_found += 1
                amended[(tx.lower(), payee.lower())] = {"place": int(place), "work": work, "artist": artist.strip(),
                                                        "amount": amount, "block": int(block.replace(",", "")),
                                                        "path": apath, "record_id": arid.group(1)}
            if not rows_found:      # a payment amendment the build cannot read must not drop its payment silently
                self.build_failures.append(f"{apath}: no Record row (place, work, artist, payee, amount, "
                                           f"transaction, block) the build can read")
        paid_places = set()
        by_tx = {pay["tx_hash"].lower(): pay for pay in j.get("payments") or []}
        for u in j.get("unmatched_transfers") or []:
            a = amended.pop((u["tx_hash"].lower(), u["payee"].lower()), None)
            pay = by_tx.get(u["tx_hash"].lower())
            if a is None:
                self.gap("keys_and_gates", f"payment {u['tx_hash']} of {u.get('value_eth')} ETH to {u['payee']} matches "
                                           f"no selected artist's profile wallet and no payment amendment names it; not "
                                           f"published as a sale")
                continue
            rid = f"6529NM-AP-01-OUT-{a['place']:03d}"
            problems = []
            if self.kg_out_work.get(rid) != a["work"]:
                problems.append(f"the amendment names {a['work']}, outcome {rid} is {self.kg_out_work.get(rid)}")
            if str(u.get("value_eth")) != a["amount"]:
                problems.append(f"the amendment says {a['amount']} ETH, the evidence {u.get('value_eth')}")
            if not pay or int(pay["block_number"]) != a["block"]:
                problems.append(f"block {a['block']} is not the transaction's")
            if a["place"] not in (j.get("outcome_places_without_profile_wallet_match") or []):
                problems.append(f"place {a['place']} is not listed without a wallet match")
            if any(mo.get("place") == a["place"] for p_ in j.get("payments") or [] for tr in p_.get("transfers") or []
                   for mo in tr.get("matched_outcomes") or []):
                problems.append(f"place {a['place']} already has a matched payment")
            wei = wei_of({"value_eth": a["amount"]})     # exact: no float
            if wei is None:
                problems.append(f"the amount {a['amount']} ETH is not a decimal amount of ETH")
            if problems:
                self.build_failures.append(f"{a['path']}: {'; '.join(problems)}")
                continue
            work = a["work"]
            when = to_second(pay.get("block_timestamp"))
            tx = pay["tx_hash"].lower()
            payee = u["payee"].lower()
            self.sale_txs.add(tx)
            paid_places.add(a["place"])
            n += 1
            self.event(f"{rid}.PAYMENT", "sale", when, [sref(work)],
                       [{"agent": sref(INSTITUTION), "role": "buyer"},
                        {"agent": caip10(payee), "role": "payee"}],
                       f"The Museum Safe paid {eth(wei)} to {payee} for the selected Keys and Gates work {work} (place "
                       f"{a['place']}, {a['artist']}) in transaction {tx}, block {pay['block_number']}. The Museum cannot "
                       f"tie the receiving address to a wallet on the artist's 6529 profile; its amendment "
                       f"{a['record_id']} records this transfer as the payment for the place.",
                       [self.chain_ev(tx, f"Safe transaction {tx}"),
                        {"class": "A", "ref": self.t.blob_url(path), "supports": "payment_evidence",
                         "label": "Keys and Gates artist payments evidence package"},
                        {"class": "B", "ref": self.t.blob_url(a["path"]), "supports": "payment_amendment",
                         "label": f"Keys and Gates payment amendment {a['record_id']}"}],
                       [{"role": "primary", "ref": sref(work)},
                        {"role": "program", "ref": sref("6529NM-AP-ENT-0002")}],
                       when, "step:paid", [path, a["path"]])
            self.kg_amended_payments.append(f"{rid}.PAYMENT")
        for (tx, payee), a in amended.items():
            self.build_failures.append(f"{a['path']}: names transfer {tx} to {payee}, which the evidence does not list "
                                       f"under unmatched_transfers")
        for u in j.get("outcome_places_without_profile_wallet_match") or []:
            if u in paid_places:
                continue
            self.gap("keys_and_gates", f"selected place {u}: no payment the evidence ties to the artist's wallet, "
                                       f"so its work has no payment event")

    def pepe_purchases(self):
        s = self.src.get("6529NM-AP-02")
        if not s:
            return
        ex = ((s["payload"].get("authorities_and_sources") or {}).get("observed_execution") or {})
        for i, pu in enumerate(ex.get("purchases") or [], 1):
            when = to_second(pu.get("received_at"))
            tx = pu["receipt_tx_hash"].lower()
            self.event(f"6529NM-AP-02.PURCHASE.{i:02d}", "sale", when, [pu["caip19"]],
                       [{"agent": caip10(ex["purchasing_address"]), "role": "buyer_agent"}],
                       f"Permanent Pepe purchase: {pu['vault_title']} received at the program's purchasing address "
                       f"{ex['purchasing_address']} in transaction {tx}; paid {pu.get('paid_eth')} ETH and "
                       f"{pu.get('paid_weth_incl_fees')} WETH including fees. Held at the purchasing address, not yet "
                       f"in the Museum Safe.",
                       [self.chain_ev(tx, f"Receipt transaction {tx}"),
                        {"class": "B", "ref": sref("6529NM-AP-02"), "supports": "program_record",
                         "label": "Permanent Pepe program record"}],
                       [{"role": "program", "ref": sref("6529NM-AP-02")}], when, "step:paid", [s["path"]])

    # -- chain state, fixity, technical ----------------------------------------------------------

    def chain_state(self):
        def museum_holds(o):     # 20: an ERC-721 owner (owner_of or owner), or an ERC-1155 balance of at least one
            bal = o.get("balance_of_museum")
            return (o.get("owner_of") or o.get("owner") or "").lower() == MUSEUM_ADDR or \
                (isinstance(bal, int) and not isinstance(bal, bool) and bal >= 1) or \
                (isinstance(bal, str) and bal.isdigit() and int(bal) >= 1)
        for path in sorted(p for p in self.t.files if re.match(r"evidence/[^/]+-custody(-[0-9-]+)?/summary\.json$", p)):
            j = self.t.json(path)
            fb = j.get("finalized_block") or {}
            # per-object rows: an owner, an owner_of, or (ERC-1155) a balance_of_museum
            rows = [o for o in j.get("objects") or [] if isinstance(o, dict) and o.get("object_id")
                    and (o.get("owner") or o.get("owner_of") or "balance_of_museum" in o)]
            per = [o for o in rows if o.get("owner")]     # the per-lot reading: each token's owner
            if per and not fb.get("owner_of"):
                lots = {re.match(r"(6529NM\.\d{4}\.\d{3})", o["object_id"]).group(1) for o in per}
                when = to_second(j.get("observed_at"))
                for lot in sorted(lots):
                    rows = [o for o in per if o["object_id"].startswith(lot + ".")]
                    if not when:
                        continue
                    result = {"owners": {o["caip19"]: o["owner"].lower() for o in rows},
                              "museum_holds_every_token": all(o["owner"].lower() == MUSEUM_ADDR for o in rows)}
                    if (j.get("assertions") or {}).get("all_reads_share_one_finalized_block_hash"):
                        result["one_finalized_block"] = True
                    self.chain_state_record(lot, path, when, result, [o["object_id"] for o in rows],
                                            "erc721_owner_of_at_finalized_block")
                continue
            owner = fb.get("owner_of")
            lot = j.get("accession_id") or j.get("accession_lot_id")
            num = fb.get("block_number") or fb.get("number")
            if not lot:
                m = re.search(r'"(6529NM\.\d{4}\.\d{3})"', json.dumps(j))
                lot = m.group(1) if m else None
            if not (lot and num):
                self.gap("chain_state", f"{path}: no finalized-block reading with a lot; no chain_state record")
                continue
            when = to_second(fb.get("block_time") or fb.get("timestamp"))
            objs = self.lot_objects.get(lot, [])
            if not owner:
                # 20: no owner_of at the finalized block; the per-object rows must cover every object of the lot and
                # each must show the Museum holding its token. No fallback to the custodian or the Museum's address.
                missing = sorted(set(objs) - {o["object_id"] for o in rows})
                other = sorted(o["object_id"] for o in rows if not museum_holds(o))
                if not (objs and rows) or missing or other:
                    raise SystemExit(f"{path}: no owner_of at the finalized block, and its {len(rows)} per-object rows do "
                                     f"not show the Museum holding all {len(objs)} objects of {lot} (not covered: "
                                     f"{missing[:5]}; not the Museum's: {other[:5]})")
                owner = MUSEUM_ADDR
            tokens = [self.object_token[o] for o in objs if o in self.object_token]
            result = {"block_number": num, "block_hash": fb.get("block_hash") or fb.get("hash"),
                      "owner": owner.lower(), "tokens": tokens, "museum_holds_every_token": owner.lower() == MUSEUM_ADDR}
            self.chain_state_record(lot, path, when, result, objs, "erc721_owner_of_at_finalized_block")
        reg = "records/accessions/register.json"
        if reg in self.t.files:
            for row in self.t.json(reg).get("lots") or []:
                lot = row.get("accession_lot_id")
                cu = row.get("custody") or {}
                if lot in self.lot_objects and cu.get("address") and to_second(cu.get("observed_at")) and \
                        not any(r.startswith(lot + ".CHAIN.") for r in self.records):
                    self.chain_state_record(lot, reg, to_second(cu["observed_at"]),
                                            {"custody_address": cu["address"].lower(), "ens": cu.get("ens"),
                                             "chain": cu.get("chain_id"), "evidence_class": cu.get("evidence_class")},
                                            self.lot_objects[lot], "accession_register_custody_observation")
        for lot in sorted(self.lot_objects):
            if not any(r.startswith(lot + ".CHAIN.") for r in self.records):
                self.gap("chain_state", f"{lot}: no custody evidence package with a finalized ownerOf reading", lot=lot)

    def chain_state_record(self, lot, path, when, result, objs, method):
        n = sum(1 for r in self.records if r.startswith(lot + ".CHAIN.")) + 1
        tokens = [self.object_token.get(o) for o in objs if self.object_token.get(o)]
        result = {**result, "tokens": tokens}
        ev = [{"class": "A", "ref": self.t.blob_url(path), "supports": "rpc_readings",
               "label": f"Museum custody evidence {path.split('/')[1]}"}]
        c = self.content_ref(path, self.t.read(path), "application/json")
        if c:
            ev[0]["content"] = c
        target = tokens[0] if len(tokens) == 1 else sref(self.lot_ca.get(lot) or lot)
        p = self.core("PRV_OBSERVATION", "chain_state", f"{lot}.CHAIN.{n:02d}", when,
                      {"method": {"name": method}, "observed_from": when, "observed_to": when, "target": target,
                       "result": result, "environment": {"chain": "eip155:1"}},
                      ev, about=[{"role": "primary", "ref": sref(o)} for o in objs] or None, mode="observed")
        self.emit(p, f"Custody of lot {lot}, {when[:10]}", kind_area="step:received", sources=[path])

    def stewardship(self):
        """Fixity from each accession statement's preservation manifest; technical analysis from each
        technical evidence summary."""
        for lot, objs in sorted(self.lot_objects.items()):
            s = self.src.get(lot)
            pm = (s["payload"].get("preservation_manifest") if s else None) or {}
            if pm.get("fixity_sha256") or pm.get("manifest_sha256"):
                when = to_second(s["payload"].get("observed_at")) or to_second(s["payload"].get("effective_at"))
                uri = pm.get("manifest_uri")
                ev, _ = self.convert_evidence([{"evidence_class": "C", "label": "Preservation manifest", "uri": uri,
                                                "observed_at": s["payload"].get("observed_at"),
                                                "sha256": pm.get("manifest_sha256")}] if uri else [])
                ev = [self.source_evidence("ACCESSION_LOT", lot, s["path"])] + ev
                p = self.core("PRV_OBSERVATION", "fixity", f"{lot}.FIXITY.01", when,
                              {"method": {"name": "sha256_manifest"}, "observed_from": when, "observed_to": when,
                               "target": uri if uri and URI_RE.match(uri) else sref(lot),
                               "result": {"manifest_sha256": pm.get("manifest_sha256"),
                                          "fixity_sha256": pm.get("fixity_sha256"), "status": pm.get("status"),
                                          "objects": [{kk: v for kk, v in o.items() if kk.endswith(("sha256", "status", "object_id"))}
                                                      for o in pm.get("objects") or []]}},
                              ev, about=[{"role": "primary", "ref": sref(o)} for o in objs] or None, mode="observed")
                self.emit(p, f"Fixity of lot {lot}", kind_area="step:fixity", sources=[s["path"]])
            else:
                self.gap("stewardship", f"{lot}: no preservation manifest with a fixity digest in its accession "
                                        f"statement; no fixity record", lot=lot)
        for path in sorted(p for p in self.t.files if re.match(r"evidence/[^/]+-technical/summary\.json$", p)):
            j = self.t.json(path)
            blob = json.dumps(j)
            lot = j.get("accession_id")
            if not lot:
                m = re.search(r"(6529NM\.\d{4}\.\d{3})(?:\.\d{2,3})?\b", blob)
                lot = m.group(1) if m else None
            if not lot:
                tok = {v: o for o, v in self.object_token.items()}
                hit = next((tok[c] for c in re.findall(r"eip155:1/erc(?:721|1155):0x[0-9a-f]{40}/\d+", blob) if c in tok), None)
                lot = hit.rsplit(".", 1)[0] if hit else None
            if not lot:
                self.gap("stewardship", f"{path}: names no lot; no technical_analysis record")
                continue
            when = to_second(j.get("observed_at")) or to_second(j.get("generated_at")) or \
                to_second((j.get("observation") or {}).get("observed_at"))
            if not when:
                ts = [to_second(t) for t in re.findall(r'"observed_at": "([^"]+)"', json.dumps(j))]
                ts = [t for t in ts if t]
                when = max(ts) if ts else None
            if not when:
                self.gap("stewardship", f"{path}: no observation time; no technical_analysis record")
                continue
            scal = {kk: v for kk, v in j.items() if isinstance(v, (str, int, bool)) and len(str(v)) <= 300}
            objs = self.lot_objects.get(lot, [])
            ev = [{"class": "C", "ref": self.t.blob_url(path), "supports": "technical_evidence",
                   "label": f"Museum technical evidence {path.split('/')[1]}"}]
            c = self.content_ref(path, self.t.read(path), "application/json")
            if c:
                ev[0]["content"] = c
            p = self.core("PRV_OBSERVATION", "technical_analysis", f"{lot}.TECH.01", when,
                          {"method": {"name": "museum_technical_evidence_package"}, "observed_from": when,
                           "observed_to": when, "target": sref(objs[0]) if len(objs) == 1 else sref(lot),
                           "result": scal or {"package": path}},
                          ev, about=[{"role": "primary", "ref": sref(o)} for o in objs] or None, mode="observed")
            self.emit(p, f"Technical analysis of lot {lot}", kind_area="step:technical", sources=[path])

    # -- the donor's Deed of Gift -----------------------------------------------------------------

    DEED_ID = "6529NM-DEED-2026-11-29-01"   # the Museum's instrument_id (evidence/title-instruments/...)
    DEED_SHA = "0f65a5914ab1bbf19fdc4a355bcbb7e45d14fe3b9309dd0b34aec2617c435038"

    def deed_of_gift(self):
        """The donor's signed Deed of Gift: the exact signed bytes as a document, the signature and its
        verification as a technical_analysis observation, and one bound_to relation from the deed to each
        custody receipt of the lots it covers. PRV_ATTESTATION does not fit: its eip191 scheme signs the
        statement digest, and this signature is an EIP-191 personal_sign over the message bytes."""
        msg_name, sig_name = "deed-of-gift-signed-message.txt", "deed-of-gift-signature.json"
        notes_sig = json.loads((NOTES / sig_name).read_text(encoding="utf8")) if (NOTES / sig_name).exists() else None
        copies = sorted(p for p, (_, size) in self.t.files.items() if size == 1266 and p.startswith("evidence/")
                        and self.t.sha256(p) == self.DEED_SHA)
        if len(copies) > 1:
            self.gap("title", f"The Deed of Gift's signed bytes are in the Museum tree {len(copies)} times: "
                              f"{', '.join(copies)}. Release 3 cites {copies[-1]}; one copy is enough")
        problems = []       # each check must pass before anything is emitted
        if copies:
            mpath = copies[-1]
            msg = self.t.read(mpath)
            side = mpath.rsplit("/", 1)[0] + "/signature.json"
            rs = self.t.json(side) if side in self.t.files else None
            sig, sig_problems = deed_signature(notes_sig, rs, msg)
            problems += [f"{side}: {x}" for x in sig_problems]
            if rs is not None:
                self.DEED_ID = rs.get("instrument_id") or self.DEED_ID
            origin = "museum"
        else:
            msg = (NOTES / msg_name).read_bytes()
            sig = json.loads((NOTES / sig_name).read_text(encoding="utf8"))
            origin, mpath = "notes", "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signed-message.txt"
            self.gap("title", "The Deed of Gift is not in the Museum repository at this commit; release 3 takes it "
                              "from the MUSEUM_NOTES_DIR folder (the .005 and .007 PRs add it)")
        if b"\r" in msg:
            problems.append(f"{mpath} holds a carriage return")
        if "sha256:" + hashlib.sha256(msg).hexdigest() != sig["message_sha256"]:
            problems.append(f"{mpath}'s SHA-256 is not the signature record's message_sha256 {sig['message_sha256']}")
        if sig["message_utf8"].encode() != msg:
            problems.append(f"{mpath} is not the signature record's message_utf8")
        signer = sig["signer_address"].lower()
        try:
            recovered = recover_personal_sign(msg, sig["signature"])
        except ValueError as e:
            recovered = None
            problems.append(str(e))
        if recovered is not None and recovered != signer:
            problems.append(f"the signature recovers {recovered}, not the signer {signer}")
        if problems:
            self.build_failures.extend(f"Deed of Gift {self.DEED_ID}: {x}" for x in problems)
            return
        verified_at = "2026-11-29T14:01:59Z"   # the Museum's cast check (signature.json); repeated at build
        mcont = self.content_ref(mpath, msg, "text/plain", origin)
        mev = {"class": "B", "ref": self.t.blob_url(mpath) if origin == "museum" else sig["published"],
               "content": mcont, "supports": "signed_message", "label": "The exact signed bytes of the deed"}
        # the signature file the record cites: the scheme, signer, signature and the message by hash and CID
        sigdoc = {"kind": "6529-provenance detached signature v1", "scheme": "eip191_personal_sign",
                  "signer": caip10(signer), "signature": sig["signature"].lower(),
                  "message": {"cid": mcont["cid"], "sha256": mcont["sha256"], "bytes": mcont["bytes"],
                              "media_type": "text/plain"},
                  "signed_on": sig["signed_on"],
                  "verify": "keccak256(\"\\x19Ethereum Signed Message:\\n\" + decimal byte length + message bytes); "
                            "ecrecover with the 65-byte r||s||v signature gives the signer"}
        sigbytes = rfc8785.dumps(sigdoc)
        spath = "release-3/deed-of-gift-2026-11-29/signature.jcs.json"
        scont = self.content_ref(spath, sigbytes, "application/json", "release-3")
        lots = sig["lots"]
        holders = [{"agent": caip10(signer), "role": "donor_signer"}]
        title = "Deed of Gift, punk6529 for himself and 6529 Holdings LLC and its subsidiaries, 29 November 2026"
        ev_sig = {"class": "C", "content": scont, "supports": "signature",
                  "label": f"EIP-191 personal_sign by {signer} over the deed's exact bytes"}
        ev_ver = {"class": "C", "ref": sref(self.DEED_ID + ".SIG-01", "PRV_OBSERVATION"), "supports": "signature_verification",
                  "label": "The Museum's recovery of the signer from the signature"}
        ev_pub = {"class": "D", "ref": sig["published"], "supports": "signature_publication",
                  "label": "One published copy of the signed message (Etherscan verified signatures)"}
        about = [{"role": "acquisition", "ref": sref(self.lot_ca.get(l) or l)} for l in lots]
        doc = self.core("PRV_DOCUMENT", "report", self.DEED_ID, verified_at,
                        {"title": lang(title), "content": mcont, "content_lang": "en", "authors": holders},
                        [mev, ev_sig, ev_ver, ev_pub], about=about,
                        ext={"instrument": "deed_of_gift", "lots": lots, "signature_scheme": "eip191_personal_sign",
                             "signer": caip10(signer), "signature": sig["signature"].lower(),
                             "message_sha256": "0x" + hashlib.sha256(msg).hexdigest()})
        self.emit(doc, "Deed of Gift, punk6529, 29 November 2026", kind_area="step:title", sources=[mpath])
        obs = self.core("PRV_OBSERVATION", "technical_analysis", self.DEED_ID + ".SIG-01", verified_at,
                        {"method": {"name": "eip191_personal_sign_ecrecover"}, "observed_from": verified_at,
                         "observed_to": verified_at, "target": sref(self.DEED_ID, "PRV_DOCUMENT"),
                         "observer": {"agent": sref(INSTITUTION), "role": "registrar"},
                         "result": {"scheme": "eip191_personal_sign", "signer": caip10(signer),
                                    "signature": sig["signature"].lower(), "message_cid": mcont["cid"],
                                    "message_sha256": mcont["sha256"], "message_bytes": mcont["bytes"],
                                    "recovered_signer": caip10(recovered), "valid": recovered == signer}},
                        [ev_sig, mev, ev_pub],
                        about=[{"role": "primary", "ref": sref(self.DEED_ID, "PRV_DOCUMENT")}], mode="observed")
        self.emit(obs, "Signature check of the Deed of Gift: valid", kind_area="step:title", sources=[mpath])
        n = 0
        for lot in lots:
            evs = self.receipts.get(lot) or []
            if not evs:
                self.gap("title", f"Deed of Gift: lot {lot} has no receipt event at this commit; no bound_to "
                                  f"relation yet", lot=lot)
            for e in evs:
                n += 1
                r = self.core("PRV_RELATION", "bound_to", f"{self.DEED_ID}.BIND.{n:03d}", verified_at,
                              {"source": sref(self.DEED_ID, "PRV_DOCUMENT"), "target": sref(e, "PRV_EVENT"),
                               "qualifier": {"instrument": "deed_of_gift", "lot": lot}},
                              [ev_sig, ev_ver], about=[{"role": "primary", "ref": sref(self.DEED_ID, "PRV_DOCUMENT")}])
                self.emit(r, f"Deed of Gift bound to {e}", kind_area="step:title", sources=[mpath])

    # -- signed statements of people who acted for the Network ---------------------------------

    def tx_facts(self, tx: str) -> dict:
        """A mainnet transaction's sender, recipient, value, block, time and status, from chainfacts.json or
        a read of both public endpoints that agree (then cached)."""
        tx = tx.lower()
        if tx not in self.chainfacts:
            seen = [{"from": t["from"].lower(), "to": (t["to"] or "").lower(), "value_wei": str(int(t["value"], 16)),
                     "block": int(t["blockNumber"], 16), "status": r["status"]}
                    for t, r in zip(rpc_both("eth_getTransactionByHash", [tx]), rpc_both("eth_getTransactionReceipt", [tx]))]
            if seen[0] != seen[1]:
                raise SystemExit(f"{tx}: the endpoints disagree ({seen[0]}; {seen[1]})")
            self.chainfacts[tx] = {**seen[0], "time": self.block_time(seen[0]["block"])}
            (HERE / "chainfacts.json").write_text(json.dumps(self.chainfacts, indent=1, sort_keys=True), encoding="utf8")
        return self.chainfacts[tx]

    def recorded_statement(self, st: dict) -> bool:
        """11: whether an amendment's signed_statement names bytes and a signature the tree holds: the message file
        with the stated SHA-256, and a signature.json beside it for the same statement, signer and signature."""
        mpath = st.get("message_path")
        if not (isinstance(mpath, str) and mpath in self.t.files):
            return False
        if "sha256:" + hashlib.sha256(self.t.read(mpath)).hexdigest() != st.get("message_sha256"):
            return False
        spath = mpath.rsplit("/", 1)[0] + "/signature.json"
        if spath not in self.t.files:
            return False
        sig = self.t.json(spath)
        return (sig.get("statement_id") == st.get("reference") and sig.get("message_sha256") == st.get("message_sha256")
                and (sig.get("signer_address") or "").lower() == (st.get("signer_address") or "").lower()
                and (sig.get("signature") or "").lower() == (st.get("signature") or "").lower())

    def signed_statements(self):
        """Statements signed by people who acted for the Network, published like the deed: the exact signed
        bytes as a document, a technical_analysis record of the signature check, and a bound_to relation to the
        event for the transaction the statement names. Only the Museum tree is a source:
        evidence/signed-statements/<name>/signature.json and the signed bytes beside it. The signature is
        recovered, and the named payment read back from the chain, before anything is built."""
        for spath in sorted(p for p in self.t.files if re.match(r"evidence/signed-statements/[^/]+/signature\.json$", p)):
            sig = self.t.json(spath)
            folder = spath.rsplit("/", 1)[0]
            mpath = f"{folder}/{sig.get('message_path') or 'signed-message.txt'}"
            if mpath not in self.t.files:
                self.gap("statements", f"{spath}: the signed bytes {mpath} are not in the tree; not published")
                continue
            msg = self.t.read(mpath)
            who = " ".join(str(sig.get(k) or "") for k in ("statement_id", "signatory", "signer_ens", "statement_type"))
            # 11: the amendment that records this statement, if any (same statement, bytes, signer and signature)
            amd = amendment_for(sig, mpath, [r["payload"] for r in self.src.values()
                                             if r["rt"] == "SIGNED_STATEMENT_AMENDMENT"], self.recorded_statement)
            if (EXCLUDED_STATEMENTS["name"] in (folder + " " + who).lower() or EXCLUDED_STATEMENTS["text"] in msg
                    or (sig.get("signer_address") or "").lower() in EXCLUDED_STATEMENTS["signers"]) and amd is None:
                self.excluded_statements.append(spath)
                self.gap("statements", f"{spath}: RegularDad's statement waits for its second signature; left out")
                continue
            sha = hashlib.sha256(msg).hexdigest()
            if "sha256:" + sha != sig.get("message_sha256"):
                self.gap("statements", f"{spath}: the bytes' SHA-256 differs from the record's; not published")
                continue
            signer = sig["signer_address"].lower()
            try:
                recovered = recover_personal_sign(msg, sig["signature"])
            except ValueError as e:
                self.gap("statements", f"{spath}: {e}; not published")
                continue
            if recovered != signer:
                self.gap("statements", f"{spath}: the signature recovers {recovered}, not {signer}; not published")
                continue
            sid = sig.get("statement_id") or sig.get("instrument_id")
            if not sid:
                self.gap("statements", f"{spath}: no statement ID; not published")
                continue
            lot = sig.get("lot") or (re.search(r"6529NM\.\d{4}\.\d{3}", sid) or [None])[0]
            when = to_second((sig.get("verification") or {}).get("verified_at")) or \
                (sig.get("signed_on") + "T00:00:00Z" if re.fullmatch(r"\d{4}-\d\d-\d\d", sig.get("signed_on") or "") else None) \
                or to_second((sig.get("signed_between") or {}).get("latest")) \
                or self.update_time
            published = sig.get("published_verification") or sig.get("published")
            mcont = self.content_ref(mpath, msg, "text/plain")
            sigdoc = {"kind": "6529-provenance detached signature v1", "scheme": "eip191_personal_sign",
                      "signer": caip10(signer), "signature": sig["signature"].lower(),
                      "message": {"cid": mcont["cid"], "sha256": mcont["sha256"], "bytes": mcont["bytes"],
                                  "media_type": "text/plain"},
                      "verify": "keccak256(\"\\x19Ethereum Signed Message:\\n\" + decimal byte length + message bytes); "
                                "ecrecover with the 65-byte r||s||v signature gives the signer"}
            scont = self.content_ref(f"release-3/{folder.rsplit('/', 1)[1]}/signature.jcs.json", rfc8785.dumps(sigdoc),
                                     "application/json", "release-3")
            mev = {"class": "B", "ref": self.t.blob_url(mpath), "content": mcont, "supports": "signed_message",
                   "label": "The exact signed bytes of the statement"}
            sev = self.source_evidence("SIGNED_STATEMENT", sid, spath)
            ev_sig = {"class": "C", "content": scont, "supports": "signature",
                      "label": f"EIP-191 personal_sign by {signer} over the statement's exact bytes"}
            ev_ver = {"class": "C", "ref": sref(sid + ".SIG-01", "PRV_OBSERVATION"), "supports": "signature_verification",
                      "label": "The Museum's recovery of the signer from the signature"}
            ev_pub = [{"class": "D", "ref": published, "supports": "signature_publication",
                       "label": "One published copy of the signed message (Etherscan verified signatures)"}] if published else []
            ca = self.lot_ca.get(lot) if lot else None
            about = [{"role": "acquisition", "ref": sref(ca or lot)}] if lot else None
            # the events the statement is about: each transaction it names (its `payment`, and each of its
            # `events`), bound to the existing event for that transaction; a payment no event records yet becomes
            # a funding transfer with the signer as contributor
            named = []
            link = (amd or {}).get("signed_statement", {}).get("signer_link") if amd else None
            if link:
                # 11: the signer is not the wallet that paid; the amendment lists the events the statement is bound to
                named = [(e.get("role") or f"event{i}", e) for i, e in enumerate(amd.get("agent_events") or [], 1)
                         if isinstance(e, dict)]
            else:
                if isinstance(sig.get("payment"), dict):
                    named.append(("payment", sig["payment"]))
                for name, e in (sig.get("events") or {}).items() if isinstance(sig.get("events"), dict) else []:
                    if isinstance(e, dict):
                        named.append((name, e))
            targets = []
            for name, pay in named:
                tx = (pay.get("transaction_hash") or pay.get("tx_hash") or pay.get("hash") or "").lower()
                if not re.fullmatch(r"0x[0-9a-f]{64}", tx):
                    continue
                facts = self.tx_facts(tx)
                rec = {"from": (pay.get("from") or "").lower(), "to": (pay.get("to") or "").lower(),
                       "value_wei": str(wei_of(pay)) if wei_of(pay) is not None else "", "block": pay.get("block_number")}
                sender_ok = (facts["from"] == signer if not link else
                             facts["from"] == (link.get("acting_address") or "").lower() if name == "purchase" else
                             bool(rec["from"]) and facts["from"] == rec["from"])
                if facts["status"] != "0x1" or not sender_ok or \
                        any(rec[k] and str(rec[k]) != str(facts[k]) for k in ("from", "to", "value_wei", "block")):
                    self.gap("statements", f"{sid}: the chain does not match the record's {name} {tx}; not bound")
                    continue
                target = next((lid for lid, r in self.records.items() if r["payload"]["record_type"] == "PRV_EVENT"
                               and tx in json.dumps(r["payload"]["evidence"])), None)
                if not target and name == "payment" and int(facts["value_wei"]):
                    key = lot or "6529NM"
                    n = sum(1 for lid in self.records if lid.startswith(f"{key}.FUNDS.")) + 1
                    target = f"{key}.FUNDS.{n:02d}"
                    wei = int(facts["value_wei"])
                    to_role = "purchasing_agent" if facts["to"] != MUSEUM_ADDR else "museum_safe"
                    sender, from_text, as_text = fallback_transfer(
                        signer, facts["from"], sig.get('signer_ens') or sig.get('signatory') or 'the signer', sid)
                    self.event(target, "transfer", facts["time"], [ETH],
                               [{"agent": caip10(sender), "role": "contributor"},
                                {"agent": caip10(facts["to"]), "role": to_role}],
                               f"{eth(wei)} transferred from {from_text} "
                               f"to {facts['to']} in transaction {tx}, block {facts['block']}: "
                               f"{(sig.get('statement_type') or 'a statement').lower()} toward lot {lot}, as "
                               f"{as_text} says.",
                               [self.chain_ev(tx, f"Transaction {tx}"),
                                {"class": "B", "ref": sref(sid, "PRV_DOCUMENT"), "supports": "signed_statement",
                                 "label": f"Signed statement {sid}"}, sev],
                               about, facts["time"], "step:paid", [spath])
                if target:
                    targets.append((target, tx, name, str(int(facts["value_wei"]))))
                else:
                    self.gap("statements", f"{sid}: no event records {name} {tx}; not bound")
            title = f"{sig.get('signatory') or sig.get('signer_ens') or signer}, {sig.get('statement_type') or 'signed statement'}" + \
                (f" (lot {lot})" if lot else "")
            doc = self.core("PRV_DOCUMENT", "report", sid, when,
                            {"title": lang(title), "content": mcont, "content_lang": "en",
                             "authors": [{"agent": caip10(signer), "role": "signer"}]},
                            [mev, sev, ev_sig, ev_ver] + ev_pub, about=about,
                            ext={"instrument": "signed_statement", "statement_type": sig.get("statement_type"),
                                 "signature_scheme": "eip191_personal_sign", "signer": caip10(signer),
                                 "signer_ens": sig.get("signer_ens"), "signature": sig["signature"].lower(),
                                 "message_sha256": "0x" + sha, "source_path": spath})
            self.emit(doc, title, kind_area="step:title", sources=[spath, mpath])
            obs = self.core("PRV_OBSERVATION", "technical_analysis", sid + ".SIG-01", when,
                            {"method": {"name": "eip191_personal_sign_ecrecover"}, "observed_from": when,
                             "observed_to": when, "target": sref(sid, "PRV_DOCUMENT"),
                             "observer": {"agent": sref(INSTITUTION), "role": "registrar"},
                             "result": {"scheme": "eip191_personal_sign", "signer": caip10(signer),
                                        "signature": sig["signature"].lower(), "message_cid": mcont["cid"],
                                        "message_sha256": mcont["sha256"], "message_bytes": mcont["bytes"],
                                        "recovered_signer": caip10(recovered), "valid": True}},
                            [ev_sig, mev] + ev_pub, about=[{"role": "primary", "ref": sref(sid, "PRV_DOCUMENT")}],
                            mode="observed")
            self.emit(obs, f"Signature check of {sid}", kind_area="step:title", sources=[spath])
            for i, (target, tx, name, wei) in enumerate(targets, 1):
                rel = self.core("PRV_RELATION", "bound_to", f"{sid}.BIND.{i:03d}", when,
                                {"source": sref(sid, "PRV_DOCUMENT"), "target": sref(target, "PRV_EVENT"),
                                 "qualifier": {"instrument": "signed_statement", "transaction": tx, "names": name,
                                               "value_wei": wei}},
                                [ev_sig, ev_ver], about=[{"role": "primary", "ref": sref(sid, "PRV_DOCUMENT")}])
                self.emit(rel, f"{sid} bound to {target}", kind_area="step:title", sources=[spath])

    # -- texts ----------------------------------------------------------------------------------

    def doc_paths(self):
        paths = set()
        inv = "schemas/public-publication-inventory.json"
        if inv in self.t.files:
            for e in self.t.json(inv).get("entries") or []:
                if e.get("path", "").endswith(".md") and e["path"] in self.t.files:
                    paths.add(e["path"])
        for p in self.t.files:
            if p.endswith(".md") and (p.startswith(("records/", "policies/"))):
                paths.add(p)
        return sorted(paths - self.LEAVE_OFF)

    def doc_about(self, path):
        if path.startswith("policies/"):
            return [{"role": "primary", "ref": sref(INSTITUTION)}]
        m = re.match(r"records/accessions/(6529NM\.\d{4}\.\d{3})/", path)
        if m:
            lot = m.group(1)
            ca = self.lot_ca.get(lot)
            return [{"role": "primary", "ref": sref(ca or lot)}]
        m = re.match(r"records/programs/([^/]+)/", path)
        if m:
            prog = {"6529NM-AP-01": "6529NM-AP-ENT-0002"}.get(m.group(1), m.group(1))
            if prog in self.entities or prog in self.src:
                return [{"role": "primary", "ref": sref(prog)}]
        return None

    def doc_ids_now(self):
        ids = dict(R3_DOC_IDS["ids"])                        # release 3's path -> ID, fixed when it was sent
        problems = [f"release 3's table gives {p} {ids.get(p)}, release 1's {i}" for p, i in self.prior.doc_ids.items()
                    if i not in R3_DOC_IDS["superseded"] and ids.get(p) != i]
        published_refiled = PUBLISHED_DOC_IDS.get("superseded", {})
        for path, i in PUBLISHED_DOC_IDS["ids"].items():        # change 17: every published number stays
            # change 28 (release 17): a path an earlier release re-filed (change 26) has its new number in the
            # published table, and the table's `superseded` map names its release-3 number as the old one
            if ids.get(path, i) != i and published_refiled.get(ids.get(path)) != i:
                problems.append(f"{path}: release 3's table gives {ids.get(path)}, the published table {i}")
            ids[path] = i
        # called more than once in a build: each problem is listed once
        self.build_failures += [x for x in problems if x not in self.build_failures]
        nxt = max(int(v.rsplit("-", 1)[1]) for v in ids.values()) + 1
        for path in self.doc_paths():
            if path not in ids:
                ids[path] = f"6529NM-DOC-{nxt:04d}"
                nxt += 1
        return ids

    def policies(self):
        """Each policy text by its Museum ID (6529NM-POL-NNN), and the decisions that adopt it: those the text
        or the policies README names beside it, and those whose own record names the policy ID."""
        self.policy_docs, self.policy_adopters = {}, defaultdict(set)
        ids = self.doc_ids_now()
        readme = "policies/README.md"
        rtext = self.t.read(readme).decode("utf8", "replace") if readme in self.t.files else ""
        for path in sorted(p for p in self.t.files if p.startswith("policies/") and p.endswith(".md")
                           and p != readme):
            text = self.t.read(path).decode("utf8", "replace")
            m = re.search(r"6529NM-POL-\d{3}", text)
            if not m:
                continue
            pid = m.group(0)
            self.policy_docs[pid] = ids[path]
            self.policy_adopters[pid] |= set(re.findall(r"6529NM-GOV-\d+", text))
            name = path.rsplit("/", 1)[1]
            for line in rtext.splitlines():
                if name in line:
                    self.policy_adopters[pid] |= set(re.findall(r"6529NM-GOV-\d+", line))
        for lid, s in self.src.items():
            if s["rt"] == "GOVERNANCE_DECISION":
                first = re.split(r"(?<=[.;])\s", s["payload"].get("authority_effect") or "")[0]
                for pid in re.findall(r"6529NM-POL-\d{3}", first):
                    self.policy_adopters[pid].add(lid)
        self.adopts = defaultdict(list)                      # decision -> policy IDs it adopts
        for pid, decs in self.policy_adopters.items():
            for d in decs:
                self.adopts[d].append(pid)

    # Texts the Museum does not publish as part of its record (from the site review, 29 Nov).
    LEAVE_OFF = {"CONTRIBUTING.md", "docs/public-museum-experience-standard.md", "docs/casey-accession-control.md"}
    ABOUT_ROLE = "about_museum"   # an `about` role the site files under About

    ABOUT_CLASSES = "records/publication/about-classes.json"

    def about_classes(self) -> dict:
        """Builder change 19 (release 8): the class of each text filed under About, from the Museum's register."""
        if not hasattr(self, "_about_classes"):
            self._about_classes = (self.t.json(self.ABOUT_CLASSES)["classes"] if self.ABOUT_CLASSES in self.t.files
                                   else {})
        return self._about_classes

    def doc_kind_r3(self, path: str, lid: str) -> tuple[str, str | None]:
        kind, about_class = self.doc_kind_r3_default(path, lid)
        if about_class is not None and path in self.about_classes():
            about_class = self.about_classes()[path]          # change 19: the Museum's register decides the class
        return kind, about_class

    def doc_kind_r3_default(self, path: str, lid: str) -> tuple[str, str | None]:
        """The document kind, and the class of a text the site files under About. Only a policy the Network
        adopted (a policy_adoption decision names it) is `policy_text`. Every other text release 1 called a
        policy, such as the Museum's own standards and its founding note, is a `report` filed under About."""
        kind = build_v12_doc_kind(path)
        if lid in self.adopted_docs:
            return "policy_text", None
        # how the Museum works is About, not an Essay (the catalogue model's Essay is writing about art)
        # builder change 15 (release 6): the Museum's own statement of what it is joins the About statements
        if path in ("docs/open-museum.md", "docs/onchain-transition.md", "docs/the-museum-of-the-network.md"):
            return "report", "institutional_statement"
        if path == "docs/data-architecture.md" or path.startswith("docs/data-architecture/"):
            return "report", "museum_standard"
        if kind == "policy_text":
            return "report", ("founding_note" if path.startswith("policies/") else "museum_standard")
        # change 26 (release 16): release 1's object-entry pattern takes two-digit object numbers only
        # (6529NM.YYYY.NNN.NN.md), so the Assembly Collection's entries (6529NM.2026.007.001.md, three digits) were
        # filed as `report`. An object entry with a two- or three-digit object number is a catalogue entry.
        if kind == "report" and OBJECT_ENTRY.fullmatch(path.rsplit("/", 1)[-1]):
            return "catalogue_entry", None
        return kind, None

    RECORD_SUMMARIES = "records/publication/record-summaries.json"

    def record_summaries(self):
        """Builder change 20 (release 8): a plain one-line summary from the Museum's register, in
        ext.6529networkmuseum.summary of each record it names by local ID."""
        if self.RECORD_SUMMARIES not in self.t.files:
            return
        for lid, text in sorted(self.t.json(self.RECORD_SUMMARIES)["summaries"].items()):
            r = self.records.get(lid)
            if r is None:
                self.gap("texts", f"{self.RECORD_SUMMARIES} names {lid}, which this build does not publish")
                continue
            r["payload"].setdefault("ext", {}).setdefault(NS, {})["summary"] = text

    ESSAY_SECTIONS = "records/publication/essay-sections.json"

    def essay_marks(self) -> dict:
        """Builder change 14 (release 6): the Essays page's section and one-line summary of each essay-like text,
        from the Museum's records/publication/essay-sections.json, keyed by repository path."""
        if self.ESSAY_SECTIONS not in self.t.files:
            return {}
        marks = {}
        for path, e in self.t.json(self.ESSAY_SECTIONS)["essays"].items():
            if path not in self.t.files:
                self.gap("texts", f"{self.ESSAY_SECTIONS} names {path}, which the tree does not hold")
                continue
            marks[path] = {"essay_section": e["section"], "summary": e["summary"]}
        return marks

    def documents(self):
        marks = self.essay_marks()
        self.adopted_docs = {a["ref"]["local_id"] for r in self.records.values()
                             if r["payload"]["record_type"] == "PRV_DECISION" and r["payload"]["kind"] == "policy_adoption"
                             for a in r["payload"].get("about") or [] if a.get("role") == "adopts"}
        # release 3's path -> ID table, then new paths after its highest ID (never a re-sort)
        ids = self.doc_ids_now()
        present = self.doc_paths()
        # release-2 texts whose path left the tree
        for path, lid in sorted(self.prior.doc_ids.items(), key=lambda kv: kv[1]):
            if path not in self.t.files:
                self.gap("texts", f"{lid}: {path} is no longer in the Museum tree; release 3 leaves version 2 as it "
                                  f"stands (withdraw or supersede it by decision)", subject=lid)
        # texts left off the published set: a release-2 subject is withdrawn
        for path in sorted(self.LEAVE_OFF):
            lid = self.prior.doc_ids.get(path)
            prior = self.prior.rows.get(lid) if lid else None
            if prior and prior["payload"]["status"] == "active":
                q = copy.deepcopy(prior["payload"])
                q["status"] = "withdrawn"
                q["effective_at"] = self.update_time
                self.emit(q, prior["label"], summary="Withdrawn from the Museum's published texts: it is not an "
                          "adopted policy, and the Museum does not publish it as part of its record.",
                          kind_area="texts:withdrawn", sources=[path], src_rev=R1_COMMIT)
        # a release-2 text whose kind is now wrong moves to a new subject; the old one is superseded by it
        refiled = {}
        r3_rows = self.r3_doc_rows()
        for path in present:
            lid = ids[path]
            # change 26: a text release 3 first published (such as the Assembly Collection's entries) re-files too
            prior = self.prior.rows.get(lid) or r3_rows.get(lid)
            if prior and prior["kind"] != self.doc_kind_r3(path, lid)[0]:
                refiled[path] = lid
        nxt = max(int(v.rsplit("-", 1)[1]) for v in ids.values()) + 1
        for path in sorted(refiled):
            ids[path] = f"6529NM-DOC-{nxt:04d}"
            nxt += 1
        # release 3's re-filings (old ID -> new ID), and any new one
        self.refiled = dict(R3_DOC_IDS["superseded"])
        self.refiled.update({old: ids[path] for path, old in refiled.items()})
        self.refiled_as = {old: self.doc_kind_r3(path, ids[path])[0] for path, old in refiled.items()}   # change 26
        # change 28 (release 17): the re-filings an earlier release published stay; each old subject is built as
        # superseded by its new one, as release 3's are
        path_of = {v: k for k, v in ids.items()}
        for old, new in PUBLISHED_DOC_IDS.get("superseded", {}).items():
            if old not in self.refiled and new in path_of:
                self.refiled[old] = new
                self.refiled_as[old] = self.doc_kind_r3(path_of[new], new)[0]
        # the path -> ID table after release 3; a later release starts from this file, not from a re-sort
        self.out_dir.mkdir(parents=True, exist_ok=True)
        (self.out_dir / "doc-ids.json").write_text(json.dumps(
            {"ids": dict(sorted(ids.items(), key=lambda kv: kv[1])), "superseded": dict(sorted(self.refiled.items())),
             "withdrawn": sorted(self.prior.doc_ids[x] for x in self.LEAVE_OFF if x in self.prior.doc_ids)},
            indent=1, ensure_ascii=False), encoding="utf8")
        for old, new in sorted(self.refiled.items()):
            base = self.prior.rows.get(old) or r3_rows[old]
            q = copy.deepcopy(base["payload"])
            q["status"] = "superseded"
            q["superseded_by"] = sref(new, "PRV_DOCUMENT")
            q["effective_at"] = self.update_time
            if old in R3_DOC_IDS["superseded"]:
                summary = (f"Filed under About: the text is republished as {new}, a report about how the Museum "
                           f"works, which supersedes this {base['kind']} (a kind never changes).")
            else:      # change 26
                summary = (f"Filed as a catalogue entry: the text is republished as {new}, the entry for its "
                           f"object, which supersedes this {base['kind']} (a kind never changes).")
            self.emit(q, base["label"], src_rev=R1_COMMIT if old in self.prior.rows else R3_COMMIT,
                      summary=summary, kind_area="texts:superseded", sources=[])
        for path in present:
            lid = ids[path]
            kind, about_class = self.doc_kind_r3(path, lid)
            b = self.t.read(path).replace(b"\r\n", b"\n")
            sha = hashlib.sha256(b).hexdigest()
            prior = self.prior.rows.get(lid)
            want = marks.get(path, {})
            have = {k: v for k, v in ((prior or {}).get("payload", {}).get("ext", {}).get(NS, {}) or {}).items()
                    if k in ("essay_section", "summary")}
            if prior and prior["payload"]["body"]["content"]["sha256"] == "0x" + sha:
                if want == have:
                    continue
                # change 14b: the text is unchanged and only its Essays marks differ, so the new version is the
                # published payload with the marks set. Rebuilding it would drop what an earlier build gave it
                # (release 1's migration evidence and catalog entry) and call an unchanged file revised.
                q = copy.deepcopy(prior["payload"])
                q.pop("revision", None)
                e = q.setdefault("ext", {}).setdefault(NS, {})
                for k in ("essay_section", "summary"):
                    e.pop(k, None)
                e.update(want)
                area = "kind:Policy" if kind == "policy_text" else "kind:About" if about_class else "kind:Essay"
                self.emit(q, prior["label"], kind_area=area, sources=[path],
                          summary=(f"Adds the text's Essays section, {want['essay_section']}, and a one-line summary "
                                   f"of it." if want else "Removes the text's Essays section and summary."))
                continue
            m = re.search(rb"^# (.+)$", b, re.M)
            title = m.group(1).decode().strip() if m else path.rsplit("/", 1)[-1]
            c = self.content_ref(path, b, "text/markdown")
            if c is None:
                self.gap("texts", f"{path} is over 1 MiB; not published")
                continue
            log = self.t.git("log", "-1", "--format=%cI", self.t.commit, "--", path).decode().strip()
            eff = to_second(re.sub(r"[+-]\d\d:\d\d$", "Z", log)) if log.endswith(("+00:00", "Z")) else None
            if not eff:
                ts = int(self.t.git("log", "-1", "--format=%ct", self.t.commit, "--", path).decode().strip() or 0)
                eff = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
            ext = {"path": path, "commit": self.t.commit}
            ext.update(marks.get(path, {}))
            old = next((o for o, n in self.refiled.items() if n == lid), None)
            if about_class:
                ext["document_class"] = about_class
            if old:
                ext["supersedes"] = old
            p = {"profile": PROFILE, "record_type": "PRV_DOCUMENT", "kind": kind,
                 "subject": {"ns": NS, "local_id": lid}, "effective_at": eff, "revision": {"reason": "initial"},
                 "status": "active", "assertion": {"mode": "asserted", "asserted_by": copy.deepcopy(REGISTRAR)},
                 "lang": "en", "visibility": "public",
                 "evidence": [{"class": "C", "ref": self.t.blob_url(path), "content": c, "supports": "content",
                               "label": f"Museum text {path}"[:200]}],
                 "body": {"title": lang(title), "content": c, "content_lang": "en"},
                 "ext": {NS: ext}}
            about = self.doc_about(path) or []
            if about_class:
                about = [{"role": self.ABOUT_ROLE, "ref": sref(INSTITUTION)}] + \
                        [x for x in about if x["ref"] != sref(INSTITUTION)]
            if about:
                p["about"] = about
            build_v12.edit(old or lid, p, None)
            for a in p.get("about") or []:     # fix 2: release 2's edit names ACC-ENT-0002; name its survivor
                if isinstance(a.get("ref"), dict) and a["ref"].get("local_id") in self.merged:
                    a["ref"] = self.ref(a["ref"]["local_id"], a["ref"].get("record_type", "PRV_ENTITY"))
            area ="kind:Policy" if kind == "policy_text" else "kind:About" if about_class else "kind:Essay"
            if prior:
                self.emit(p, p["body"]["title"]["en"], summary="The Museum revised the text.",
                          kind_area=area, sources=[path])
            else:
                filed = "the entry for its object" if kind == "catalogue_entry" else "a text filed under About"
                self.emit(p, p["body"]["title"]["en"], kind_area=area, sources=[path],
                          summary=f"Republishes {old}, which this supersedes, as {filed}." if old else None)

    def r3_doc_rows(self) -> dict:
        """Change 26: the predecessor's release 3 documents (S/museum-r3/build, read only), each with its payload and
        kind, for the texts release 3 first published."""
        if not hasattr(self, "_r3_doc_rows"):
            meta = json.loads((R3_BUILD / "records.json").read_text(encoding="utf8"))
            rows = {}
            for r in meta["records"]:
                if r["record_type"] != "PRV_DOCUMENT":
                    continue
                b = (R3_BUILD / r["payload"]).read_bytes()
                if hx(k256(b)) != r["contentHash"]:
                    sys.exit(f"release 3: {r['local_id']}'s payload hash {hx(k256(b))} is not its contentHash")
                rows[r["local_id"]] = {**r, "payload": json.loads(b)}
            self._r3_doc_rows = rows
        return self._r3_doc_rows

    def doc_paths_filtered(self):
        return [p for p in self.doc_paths() if p not in self.LEAVE_OFF]

    # -- the per-record pass --------------------------------------------------------------------

    def museum_records(self):
        b = {"WORK_DESCRIPTION": self.work_description, "ACCESSION_LOT": self.accession_lot,
             "PUBLIC_RELATION": self.public_relation, "ACCESSION": self.accession,
             "RIGHTS_STATEMENT": self.rights, "CONDITION_REPORT": self.condition,
             "VISUAL_OBSERVATION": self.visual, "WAVE_STATUS_OBSERVATION": self.wave_status,
             "ACCESSION_PROGRAM": self.program, "TITLE_BINDING_AMENDMENT": self.title_amendment,
             "SIGNED_STATEMENT_AMENDMENT": self.statement_amendment,
             "FIELD_CORRECTION_AMENDMENT": self.field_amendment}
        for lid, s in sorted(self.src.items()):
            rt = s["rt"]
            if rt == "GOVERNANCE_DECISION":
                self.wave_decision(lid, s)
                continue
            if rt == "PUBLIC_ENTITY":
                if self.src[lid]["payload"]["entity_type"] in ("AGENT", "ACCESSION") and lid in self.merged \
                        and lid not in self.prior.rows:
                    continue                          # a new agent or accession record folds into its survivor
                p = self.public_entity(lid, s)
            elif rt == "GIFT_ACCEPTANCE_AUTHORIZATION":
                p = self.authorization(lid, s, "gift_acceptance")
            elif rt == "ACQUISITION_AUTHORIZATION":
                p = self.authorization(lid, s, "approval")
            elif rt in b:
                p = b[rt](lid, s)
            else:
                self.gap("not_published", f"{lid}: Museum record type {rt} has no mapping ({s['path']})")
                continue
            if p is None:
                continue
            self.finish_museum_record(lid, s, p)

    def finish_museum_record(self, lid, s, p):
        """Release 2's enrichment, the merges and classifications, then emit with the right revision. A
        release-2 subject whose Museum source is unchanged keeps its release-2 payload and takes only the
        merge or classification; one whose source changed is rebuilt from the source."""
        prior = self.prior.rows.get(lid)
        changed = self.source_changed(s) if prior else True
        if prior and not changed:
            p = copy.deepcopy(prior["payload"])
            p["effective_at"] = self.update_time
            gate = second_review(s["payload"])
            if gate:
                p.setdefault("ext", {}).setdefault(NS, {})["second_review"] = gate
            corr, upd = [], []
        else:
            corr, upd = build_v12.edit(lid, p, None)
        if prior:
            corr, upd = [], []          # release 2 already made and described these
        notes = []
        body = p["body"]
        ent = s["payload"] if s["rt"] == "PUBLIC_ENTITY" else None
        et = ent["entity_type"] if ent else None
        if et == "ARTIST":
            folded = sorted(g for g, a in self.merged.items() if a == lid and g.startswith("6529NM-AGT-"))
            if folded:
                ids = body.setdefault("identifiers", [])
                for g in folded:
                    for i in (self.payload_of(g) or {}).get("body", {}).get("identifiers", []):
                        if i not in ids:
                            ids.append(i)
                p["ext"][NS]["merged_agent_records"] = folded
                for g in folded:
                    p["ext"][NS].setdefault("agent_record_profiles", {})[g] = self.entities[g].get("profile")
                notes.append(f"One agent subject for the person: carries the Museum's agent record"
                             f"{'s' if len(folded) > 1 else ''} {', '.join(folded)}.")
        if et == "AGENT" and lid in self.merged:
            p["status"] = "superseded"
            p["superseded_by"] = sref(self.merged[lid])
            notes.append(f"The person's single agent subject is {self.merged[lid]}; this record is superseded by it.")
        if et == "ACCESSION" and lid in self.merged:
            p["status"] = "superseded"
            p["superseded_by"] = sref(self.merged[lid])
            notes.append(f"The acquisition is {self.merged[lid]}; this accession entity is superseded by it.")
        if et == "CURATED_ACQUISITION":
            terms = [TERM["lot"]]
            # the acquisition's own method (profile.acquisition_method), never a word found elsewhere in the record
            method = (ent.get("profile") or {}).get("acquisition_method")
            if method in ("gift", "donation"):
                terms.append(TERM["gift"])
            elif method == "purchase":
                terms.append(TERM["purchase"])
            else:
                self.build_failures.append(f"{lid}: profile.acquisition_method is {method!r}, not gift, donation or "
                                           f"purchase; no method of acquisition term")
            body["classified_as"] = terms
            for a, k in self.merged.items():
                if k == lid and a.startswith("6529NM-ACC-ENT-"):
                    num = self.entities[a]["profile"].get("accession_number")
                    if num:
                        body.setdefault("identifiers", [])
                        if {"scheme": "accession_number", "value": num} not in body["identifiers"]:
                            body["identifiers"].append({"scheme": "accession_number", "value": num})
            p["ext"][NS]["acquisition_path"] = self.acquisition_path(lid)
            notes.append("Classified as an acquisition lot with its method of acquisition (Getty AAT).")
        if et == "PROJECT_OR_SERIES":
            body["classified_as"] = [TERM["series"]]
            notes.append("Classified as a series (Getty AAT).")
        area = {"WORK": "kind:Work", "ARTIST": "kind:Artist", "AGENT": "kind:Artist", "ORGANIZATION": "kind:Artist",
                "COLLECTION": "kind:Collection", "CURATED_ACQUISITION": "kind:Acquisition",
                "ACCESSION": "kind:Acquisition", "PROJECT_OR_SERIES": "kind:Series",
                "ACQUISITION_PROGRAM": "kind:Acquisition", "MEDIA_REFERENCE": "kind:Work",
                "RESEARCH_PUBLICATION": "kind:Essay", "INSTITUTION": "kind:About"}.get(et)
        if not area:
            area = {"WORK_DESCRIPTION": "kind:Work", "ACCESSION_LOT": "kind:Acquisition",
                    "PUBLIC_RELATION": "links", "ACCESSION_PROGRAM": "kind:Acquisition",
                    "GIFT_ACCEPTANCE_AUTHORIZATION": "decision:gift_acceptance",
                    "ACQUISITION_AUTHORIZATION": "decision:approval", "ACCESSION": "decision:accession"}.get(s["rt"], s["rt"])
        label = (s["payload"].get("preferred_label") or s["payload"].get("title") or lid)
        if s["rt"] == "ACCESSION":
            label = f"Accession of lot {s['payload'].get('accession_number')}"
        elif s["rt"] in ("GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION"):
            label = f"{'Gift acceptance' if s['rt'].startswith('GIFT') else 'Acquisition authorization'} for lot " \
                    f"{s['payload'].get('subject_id')}"
        if p["record_type"] == "PRV_DOCUMENT":
            label = p["body"]["title"]["en"]
        if prior:
            if not changed and not notes:
                return
            summary = " ".join((["The Museum revised its record."] if changed else []) + notes)
            # change 24 (release 13): an acquisition the Museum retitled on 7 December 2026 (Museum PR #137) takes its
            # record's title as its on-chain label; every other subject keeps the label the predecessor registry held
            label = label if lid in RETITLED_LABELS else prior["label"]
            self.emit(p, label, summary=summary, kind_area=area, sources=[s["path"]],
                      src_rev=None if changed else R1_COMMIT)
        else:
            self.emit(p, label, summary=" ".join(notes) or None, kind_area=area, sources=[s["path"]])

    def source_changed(self, s) -> bool:
        """Whether the Museum record says something different from the one release 2 restates, leaving out
        workflow fields."""
        if s["path"] not in self.old.files:
            return True
        old = self.old.json(s["path"]).get("payload") or {}
        a = {kk: v for kk, v in old.items() if kk not in WORKFLOW_KEYS}
        b = {kk: v for kk, v in s["payload"].items() if kk not in WORKFLOW_KEYS}
        if a != b:
            return True
        if old != s["payload"]:
            self.workflow_only.append(s["path"])
        return False

    def remap_relations(self):
        """A release-2 relation whose source or target is now superseded points at the survivor in a new
        version, so a reader that skips superseded subjects keeps the edge (Linked Art drops it otherwise)."""
        for lid, pr in sorted(self.prior.rows.items()):
            if pr["record_type"] != "PRV_RELATION" or lid in self.records:
                continue
            p = copy.deepcopy(pr["payload"])
            moved = []
            for side in ("source", "target"):
                ref = p["body"].get(side)
                if isinstance(ref, dict) and ref.get("local_id") in self.merged:
                    new = self.merged[ref["local_id"]]
                    moved.append(f"{ref['local_id']} to {new}")
                    p["body"][side] = sref(new, ref.get("record_type", "PRV_ENTITY"))
            for a in p.get("about") or []:
                if isinstance(a.get("ref"), dict) and a["ref"].get("local_id") in self.merged:
                    a["ref"] = sref(self.merged[a["ref"]["local_id"]], a["ref"].get("record_type", "PRV_ENTITY"))
            if not moved:
                continue
            p["effective_at"] = self.update_time
            self.emit(p, pr["label"], summary="The edge now names the subject that replaces a superseded one: "
                                              + "; ".join(moved) + ".", kind_area="links", sources=[], src_rev=R1_COMMIT,
                      carried=True)

    def payload_of(self, lid):
        r = self.records.get(lid)
        if r:
            return r["payload"]
        pr = self.prior.rows.get(lid)
        return pr["payload"] if pr else None

    # a purchase authorization's funding_basis.kind -> its acquisition path; an unknown kind fails the build
    FUNDING_PATH = {"voter_contribution_equal_shares": "community_purchase",
                    "governance_authorized_restricted_fund": "meme_card_funding"}

    def acquisition_path(self, ca):
        """The acquisition's path into the Museum (catalogue model): gift, community_purchase,
        meme_card_funding or open_call, from the authorization behind its lot or the program it names."""
        ent = json.dumps(self.entities.get(ca, {}))
        if "6529NM-AP-01" in ent:
            return "open_call"
        lots = [l for l, c in self.lot_ca.items() if c == ca]
        for lid, s in self.src.items():
            if s["rt"] in ("GIFT_ACCEPTANCE_AUTHORIZATION", "ACQUISITION_AUTHORIZATION") and                     s["payload"].get("subject_id") in lots:
                if s["rt"] == "GIFT_ACCEPTANCE_AUTHORIZATION":
                    return "gift"
                basis = s["payload"].get("funding_basis")
                kind = basis.get("kind") if isinstance(basis, dict) else None
                if kind not in self.FUNDING_PATH:
                    self.build_failures.append(f"{ca}: {lid} gives funding_basis.kind {kind!r}, which has no acquisition "
                                               f"path")
                    return None
                return self.FUNDING_PATH[kind]
        self.gap("acquisitions", f"{ca}: no authorization names its lot, so its path is not established")
        return None

    # -- the whole build ------------------------------------------------------------------------

    def run(self):
        self.sale_txs, self.funding_txs, self.kg_out_work = set(), set(), {}
        self.excluded_statements = []
        self.numbers_fixed, self.workflow_only = {}, []
        self.folders, self.rewritten, self._trees, self._revs = {}, Counter(), {}, {}
        bt = HERE / "blocktimes.json"
        self.blocktimes = json.loads(bt.read_text(encoding="utf8")) if bt.exists() else {}
        cf = HERE / "chainfacts.json"
        self.chainfacts = json.loads(cf.read_text(encoding="utf8")) if cf.exists() else {}
        self.old = Tree(self.t.repo, R1_COMMIT)
        ct = int(self.t.git("log", "-1", "--format=%ct", self.t.commit).decode().strip())
        self.update_time = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ct))   # the Museum commit's time
        self.fallback_time = "2026-11-29T00:00:00Z"
        self.live_wave = load_live_wave()
        self.load_sources()
        self.plan_merges()
        self.policies()
        self.plan_decision_links()
        reg = "records/governance/decisions.json"
        self.register_snapshot = self.t.json(reg).get("snapshot_at") if reg in self.t.files else None
        self.museum_records()
        self.remap_relations()
        if reg in self.t.files:
            for e in self.t.json(reg)["records"]:
                lid = e["decision_id"]
                if lid in self.src:
                    continue
                self.wave_decision(lid, entry=e)
        self.derived_gift_decisions()
        self.lot_events()
        self.funding_events()
        self.keys_and_gates()
        self.pepe_purchases()
        self.chain_state()
        self.museum_safe_signers()
        self.flash_reviews()
        self.vote_tallies()
        self.stewardship()
        self.deed_of_gift()
        self.signed_statements()
        self.documents()
        self.record_summaries()
        self.review_state()
        self.rewrite_all()
        self.cited_files()
        self.check_targets()
        if not any(e["entity_type"] == "EXHIBITION" for e in self.entities.values()):
            self.gap("kinds", "Exhibition: the Museum has no exhibition record yet, so release 3 has none")
        self.gap("kinds", "Tool: the Museum repository holds no tool (the CENTURY explorer lives in the 6529.io "
                          "frontend); a Tool record needs the tool's files and a Museum record naming them")

    def museum_safe_signers(self):
        """Builder change 16 (release 6): the Museum Safe's signers and threshold, with every owner and threshold
        change since its creation and each signer's 6529-chain identity where one exists, as one chain_state
        observation per evidence snapshot (evidence/museum-safe-signers-<date>/safe-signers.json). A later
        snapshot is a new subject, as the profile wants for a second report."""
        for path in sorted(p for p in self.t.files
                           if re.fullmatch(r"evidence/museum-safe-signers-\d{4}-\d{2}-\d{2}/safe-signers\.json", p)):
            day = path.split("/")[1].rsplit("-", 3)[-3:]
            lid = f"6529NM-SAFE-SIGNERS-{''.join(day)}"
            raw = self.t.read(path)
            j = json.loads(raw)
            c = self.content_ref(path, raw, "application/json")
            ev = [{"class": "A", "ref": self.t.blob_url(path), "supports": "chain_state",
                   "label": "Museum Safe signers and history, read from Ethereum and the 6529 chain"}]
            if c:
                ev[0]["content"] = c
            result = {k: j[k] for k in ("threshold", "owners", "nonce", "last_change", "changes", "identities",
                                        "replay_matches_chain") if k in j}
            result["observed_block"] = j["observed_block"]
            result["safe"] = copy.deepcopy(j["safe"])  # address, caip10, version, creation: readers take the address here
            body = {"method": {"name": "safe_signer_history", "version": "1"},
                    "observed_from": j["safe"]["creation"]["time"], "observed_to": j["observed_at"],
                    "observer": copy.deepcopy(REGISTRAR[0]), "target": j["safe"]["caip10"], "result": result}
            obs = self.core("PRV_OBSERVATION", "chain_state", lid, j["observed_at"], body, ev,
                            about=[{"role": "primary", "ref": sref(INSTITUTION)}], mode="observed",
                            ext={"record_type": "MUSEUM_SAFE_SIGNERS_OBSERVATION", "path": path})
            self.emit(obs, f"Museum Safe signers: {j['threshold']} of {len(j['owners'])}, read {j['observed_at'][:10]}",
                      kind_area="step:safe_signers", sources=[path])

    def vote_tallies(self):
        """Builder change 22 (release 10): the full tally of each Museum decision taken by a Wave vote, as one
        api_status observation per tally file (evidence/wave-vote-tallies-<date>/tallies/<decision>.json), named
        <decision>.TALLY-NN in date order, so a later read is a new subject, as the profile wants for a second
        report. body.result is the file's `result`, unchanged: each voter's 6529 profile ID, handle, primary wallet,
        direction, counted weight, vote as cast and vote changes, with the Wave's rules, dates and totals. The
        observation cites the tally and every API answer it was derived from by their bytes.

        The decision the tally names then cites it with `supports: vote_tally`, never `wave_status`, which stays
        with the decision's Wave status observation. Where the Wave has decided (a decision_time), the decision
        gives the tally's totals in body.vote, `for` and `against` as the sums of the list, so a reader can check
        them against the voters. An undecided vote gets no body.vote.

        A package publishes only with its review receipt, review.json: an independent reviewer, not the
        constructor, approved the package's manifest by its SHA-256 (docs/record-model.md, Constructor and
        reviewer). Without one, or when the manifest has changed since, the build fails."""
        pat = re.compile(r"evidence/(wave-vote-tallies-\d{4}-\d{2}-\d{2})/tallies/([^/]+)\.json")
        paths = sorted((p for p in self.t.files if pat.fullmatch(p)), key=lambda p: (pat.fullmatch(p).group(1), p))
        count: dict[str, int] = {}
        reviews: dict[str, dict | None] = {}
        entries: dict[str, dict] = {}
        for path in paths:
            folder = path.rsplit("/tallies/", 1)[0]
            if folder not in reviews:
                rv = self.t.json(f"{folder}/review.json") if f"{folder}/review.json" in self.t.files else None
                man = self.t.sha256(f"{folder}/manifest.json") if f"{folder}/manifest.json" in self.t.files else None
                ok = (isinstance(rv, dict) and rv.get("outcome") == "approved" and man is not None
                      and rv.get("manifest_sha256") == man and rv.get("reviewer") and rv.get("constructor") and rv.get("reviewed_commit")
                      and rv["reviewer"] != rv["constructor"])
                reviews[folder] = rv if ok else None
                entries[folder] = {e.get("path"): e.get("sha256") for e in self.t.json(f"{folder}/manifest.json").get("entries")
                                   or [] if isinstance(e, dict)} if ok else {}
                if not ok:
                    self.build_failures.append(f"{folder}: no independent review approves manifest sha256 {man}")
            review = reviews[folder]
            if review is None:
                continue
            raw = self.t.read(path)
            j = json.loads(raw)
            dec = j["decision"]
            if pat.fullmatch(path).group(2) != dec or j.get("record_type") != "WAVE_VOTE_TALLY":
                self.gap("vote_tallies", f"{path}: not a vote tally for {pat.fullmatch(path).group(2)}")
                continue
            target = self.records.get(dec)
            if not target or target["payload"]["record_type"] != "PRV_DECISION":
                self.gap("vote_tallies", f"{path}: the build has no decision {dec}")
                continue
            src = j["sources"]
            named = ([(src["wave"], "the Wave's voting rules"), (src["drop"], "the proposal and its status")]
                     + [(f, "the voters and each voter's weight" + (f", page {i + 1}" if i else ""))
                        for i, f in enumerate(src["voters"])]
                     + [(f, "the vote changes" + (f", from change {100 * i + 1}" if i else ""))
                        for i, f in enumerate(src["changes"])])
            bad = manifest_mismatches(entries[folder], [(path[len(folder) + 1:], raw)]
                                      + [(rel, self.t.read(f"{folder}/{rel}")) for rel, _ in named])
            if bad:
                self.build_failures.append(f"{path}: the bytes of {bad[:3]} are not the ones the reviewed manifest lists")
                continue
            count[dec] = count.get(dec, 0) + 1
            lid = f"{dec}.TALLY-{count[dec]:02d}"
            r = j["result"]
            wave, drop = r["wave"]["id"], r["drop_id"]
            ev = [{"class": "B", "ref": self.t.blob_url(path), "supports": "vote_tally",
                   "label": "The tally, derived from the 6529 API's answers cited with it"}]
            c = self.content_ref(path, raw, "application/json")
            if c:
                ev[0]["content"] = c
            for rel, what in named:
                fpath = f"{folder}/{rel}"
                fraw = self.t.read(fpath)
                item = {"class": "B", "ref": self.t.blob_url(fpath), "supports": "api_response",
                        "label": f"The 6529 API's answer: {what}"}
                fc = self.content_ref(fpath, fraw, "application/json")
                if fc:
                    item["content"] = fc
                ev.append(item)
            body = {"method": {"name": "wave_vote_tally_readback", "version": "1",
                               "ref": f"https://api.6529.io/api/waves/{wave}/voters?drop_id={drop}"},
                    "observed_from": j["read_from"], "observed_to": j["read_to"],
                    "observer": copy.deepcopy(REGISTRAR[0]),
                    "target": f"https://6529.io/waves/{wave}?drop={drop}", "result": copy.deepcopy(r)}
            obs = self.core("PRV_OBSERVATION", "api_status", lid, j["read_to"], body, ev,
                            about=[{"role": "primary", "ref": sref(dec, "PRV_DECISION")}], mode="observed",
                            ext={"record_type": "WAVE_VOTE_TALLY", "path": path,
                                 "constructor": review["constructor"], "reviewer": review["reviewer"],
                                 "reviewed_commit": review["reviewed_commit"]})
            self.emit(obs, f"Vote tally of {dec}", kind_area="step:vote_tally", sources=[path])
            d = target["payload"]
            decided = "decision_time" in r
            if decided:
                d["body"]["vote"] = {"for": r["for"], "against": r["against"]}
            day = time.strptime(j["read_to"], "%Y-%m-%dT%H:%M:%SZ")
            label = (f"Vote tally: {r['voter_count']} voters, {r['for']:,} TDH for and {r['against']:,} against"
                     if decided else
                     f"Vote tally on {day.tm_mday} {time.strftime('%B %Y', day)}, while voting was open: "
                     f"{r['voter_count']} voters")
            d["evidence"].append({"class": "B", "ref": sref(lid, "PRV_OBSERVATION"), "supports": "vote_tally",
                                  "label": label})
            if path not in target["sources"]:
                target["sources"].append(path)

    def flash_reviews(self):
        """Builder change 21 (release 9): an independent flash review of an animation, as one technical_analysis
        observation of the animation's media object per review (evidence/<lot evidence>/flash-review-<date>.json).
        The review re-measures the retained animation under WCAG 2.2 success criterion 2.3.1 and confirms or revises
        the size limit the lot's presentation manifest gives. It cites the review evidence and the reviewed
        manifest by their bytes."""
        paths = sorted(p for p in self.t.files if re.fullmatch(r"evidence/[^/]+/flash-review-\d{4}-\d{2}-\d{2}\.json", p))
        count = {}
        for path in paths:
            raw = self.t.read(path)
            j = json.loads(raw)
            lot = j["accession_lot_id"]
            count[lot] = count.get(lot, 0) + 1
            lid = f"{lot}.FLASH-{count[lot]:02d}"
            media = j["subject_media_reference_entity_id"]
            ev = [{"class": "B", "ref": self.t.blob_url(path), "supports": "flash_review",
                   "label": "The independent flash review: the reviewer's measurements, method and verdict"}]
            c = self.content_ref(path, raw, "application/json")
            if c:
                ev[0]["content"] = c
            manifest = f"records/accessions/{lot}/public/presentation-manifest.json"
            if manifest in self.t.files:
                mraw = self.t.read(manifest)
                mc = self.content_ref(manifest, mraw, "application/json")
                e2 = {"class": "B", "ref": self.t.blob_url(manifest), "supports": "display_rules",
                      "label": "The lot's presentation manifest, with the animation's reviewed display rules"}
                if mc:
                    e2["content"] = mc
                ev.append(e2)
            # the Museum sets the display rule after the review; where it chose otherwise than the reviewer, both stand
            decision = j.get("museum_decision") or j["verdict"]
            result = {"max_css_width_px": decision["max_css_width_px"],
                      "max_css_width_status": decision["max_css_width_status"],
                      "reviewer_verdict": {k: j["verdict"][k] for k in ("outcome", "max_css_width_px", "reason")
                                           if k in j["verdict"]},
                      "figures": copy.deepcopy(j["figures"]),
                      "source_sha256": j["source"]["sha256"], "standard": j["standard"]}
            if j.get("museum_decision"):
                result["museum_decision"] = copy.deepcopy(j["museum_decision"])
            body = {"method": {"name": "wcag22_sc_2_3_1_flash_measurement", "version": "1"},
                    "observed_from": j["reviewed_at"], "observed_to": j["reviewed_at"],
                    "observer": copy.deepcopy(REGISTRAR[0]), "target": sref(media), "result": result}
            obs = self.core("PRV_OBSERVATION", "technical_analysis", lid, j["reviewed_at"], body, ev,
                            about=[{"role": "primary", "ref": sref(media)}], mode="observed",
                            ext={"record_type": "FLASH_REVIEW", "path": path, "reviewer_id": j["reviewer_id"],
                                 "reviewed_commit": j["reviewed_commit"], "limitations": list(j.get("limitations", []))})
            self.emit(obs, f"Flash review of the animation of {j.get('work_title', lot)}: "
                           f"at most {decision['max_css_width_px']} CSS px",
                      kind_area="step:flash_review", sources=[path, manifest])

    def review_state(self):
        """One publication_capture observation of the second-review gate of every Museum record at the
        release's commit. A record whose only change is its review flag gets no new version, so this is where
        a reader finds the current gate for all of them."""
        pending, complete = [], []
        for lid, s in sorted(self.src.items()):
            g = second_review(s["payload"])
            (pending if g == "pending" else complete if g == "complete" else []).append(lid)
        lid = f"6529NM-REVIEW-{self.t.commit[:12]}"
        when = self.update_time
        p = self.core("PRV_OBSERVATION", "publication_capture", lid, when,
                      {"method": {"name": "museum_record_review_fields"},
                       "observed_from": when, "observed_to": when,
                       "target": self.t.blob_url("release-artifacts/latest/record-manifest.json"),
                       "result": {"second_review_pending": pending, "second_review_complete": complete,
                                  "meaning": "The Museum's internal second-review gate (review_status, record_status "
                                             "and entity_status in each record). It is not a publication state: "
                                             "every record is published and displayed whatever it says.",
                                  "folded_records": {k: v for k, v in sorted(self.merged.items())}}},
                      [{"class": "C", "ref": self.t.blob_url("release-artifacts/latest/record-manifest.json"),
                        "supports": "source_records",
                        "label": f"The Museum's record manifest at commit {self.t.commit}"}],
                      about=None, mode="observed")
        self.emit(p, f"Second review at {self.t.commit[:7]}", kind_area="review_state", sources=[])

    GH_API_RE = re.compile(r"https?://api\.github\.com/repos/6529-Collections/6529networkmuseum/git/blobs/([0-9a-f]{40})")
    GH_RE = re.compile(r"https?://(?:github\.com/6529-Collections/6529networkmuseum/(blob|tree)/([^/\s\"'<>()\[\]`]+)"
                       r"(?:/([^\s\"'<>()\[\]`#?]*))?|raw\.githubusercontent\.com/6529-Collections/6529networkmuseum/"
                       r"([^/\s\"'<>()\[\]`]+)/([^\s\"'<>()\[\]`#?]+))(#[^\s\"'<>()\[\]`]*)?")

    def rev_files(self, rev: str) -> dict:
        if rev not in self._trees:
            self._trees[rev] = Tree(self.t.repo, rev).files if rev != self.t.commit else self.t.files
        return self._trees[rev]

    def resolve_rev(self, ref: str, default: str) -> str | None:
        if ref == "main":
            return default
        if ref not in self._revs:
            r = subprocess.run(["git", "-C", self.t.repo, "rev-parse", "--verify", "-q", ref + "^{commit}"],
                               capture_output=True, text=True)
            self._revs[ref] = r.stdout.strip() or None
        return self._revs[ref]

    def git_bytes(self, rev: str, path: str) -> bytes:
        if rev == self.t.commit:
            return self.t.read(path)
        return self.t.git("show", f"{rev}:{path}")

    def holder(self, path: str, rev: str | None = None, history_only: bool = False) -> str | None:
        """The last commit that held path: in rev's history first, then (unless history_only) on any ref."""
        cands = []
        if rev:
            cands += self.t.git("rev-list", "--full-history", rev, "--", path).decode().split()
        if not (rev and history_only):
            cands += self.t.git("log", "--all", "--full-history", "--format=%H", "--", path).decode().split()
        for c in cands:
            if path in self.rev_files(c):
                return c
            for par in self.t.git("log", "-1", "--format=%P", c).decode().split():
                if path in self.rev_files(par):
                    return par
        return None

    def ipfs_for(self, kind: str, ref: str, path: str, default_rev: str, where: str) -> str | None:
        """ipfs://<CID> for a file (blob) or folder (tree) of the Museum repository at a ref, and the file or
        folder registered for pinning and the file index."""
        import urllib.parse
        rev = self.resolve_rev(ref, default_rev)
        if not rev:
            self.gap("github", f"{where}: ref {ref} is not a commit the clone holds")
            return None
        path = urllib.parse.unquote(path or "").strip("/")
        files = self.rev_files(rev)
        key = lambda p_: p_ if rev == self.t.commit else f"at/{rev}/{p_}"
        mt = lambda p_: ("application/json" if p_.endswith(".json") else "text/markdown" if p_.endswith(".md")
                         else "text/plain" if p_.endswith((".txt", ".csv")) else "image/webp" if p_.endswith(".webp")
                         else "image/png" if p_.endswith(".png") else "image/jpeg" if p_.endswith((".jpg", ".jpeg"))
                         else "application/octet-stream")
        if kind == "blob" and path not in files:
            stripped = path.rstrip(".,;:")
            if stripped in files:
                path = stripped
        if kind == "blob" and path in files:
            data = self.git_bytes(rev, path)
            if path.endswith(".md"):
                data = data.replace(b"\r\n", b"\n")
            ent = self.add_file(key(path), data, mt(path), "museum", rev, path)
            return "ipfs://" + ent["cid"]
        prefix = path + "/" if path else ""
        inside = sorted(p_ for p_ in files if p_.startswith(prefix))
        if inside:                      # a folder (tree), or a blob address that names a folder
            if not path:
                self.gap("github", f"{where}: names the whole repository at {rev[:7]}; not rewritten")
                return None
            fk = key(path)
            if fk not in self.folders:
                contents = {}
                for p_ in inside:
                    data = self.git_bytes(rev, p_)
                    contents[p_[len(prefix):]] = data
                    self.add_file(key(p_), data, mt(p_), "museum", rev, p_)
                cid = unixfs.folder_cid(contents)
                self.folders[fk] = {"commit": rev, "path": path, "cid": cid, "files": len(contents),
                                    "bytes": sum(len(v) for v in contents.values())}
            return "ipfs://" + self.folders[fk]["cid"]
        # gone at that commit: the bytes at the last commit in the cited commit's own history that held the path
        # (review fix, release 2 on mainnet: never a commit outside that history)
        prev = self.holder(path, rev, history_only=True)
        if prev:
            if path in self.rev_files(prev):
                self.gap("github", f"{where}: {path} is not in {rev[:7]}; it points at the bytes of {prev[:7]}, "
                                   f"the last commit that held it")
                data = self.git_bytes(prev, path)
                ent = self.add_file(f"at/{prev}/{path}", data, mt(path), "museum", prev, path)
                return "ipfs://" + ent["cid"]
        sha = self.cited_sha.get(path)
        if sha:
            self.gap("github", f"{where}: {path} is in no commit; the Museum cites it by SHA-256 {sha[:12]}…, so it is "
                               f"named by that hash (ni:///sha-256), with no location")
            return "ni:///sha-256;" + base64.urlsafe_b64encode(bytes.fromhex(sha)).decode().rstrip("=")
        self.gap("github", f"{where}: {path} is in no commit before {rev[:7]}; not rewritten")
        return None

    def rewrite_github(self, lid: str, p: dict, default_rev: str) -> dict:
        def sub(m):
            if m.group(1):
                kind, ref, path = m.group(1), m.group(2), m.group(3)
            else:
                kind, ref, path = "blob", m.group(4), m.group(5)
            uri = self.ipfs_for(kind, ref, path, default_rev, lid)
            if not uri:
                return m.group(0)
            self.rewritten[lid] += 1
            return uri + (m.group(6) or "")

        def api(m):
            # a git blob by object ID: its bytes from the clone, by IPFS CID
            sha1 = m.group(1)
            r = subprocess.run(["git", "-C", self.t.repo, "cat-file", "blob", sha1], capture_output=True)
            if r.returncode:
                self.gap("github", f"{lid}: git blob {sha1} is not in the clone; not rewritten")
                return m.group(0)
            ent = self.add_file(f"git-blob/{sha1}", r.stdout, "application/octet-stream", "museum", None, None)
            ent["git_blob"] = sha1
            self.rewritten[lid] += 1
            return "ipfs://" + ent["cid"]

        def walk(o):
            if isinstance(o, dict):
                return {k: walk(v) for k, v in o.items()}
            if isinstance(o, list):
                return [walk(v) for v in o]
            if isinstance(o, str) and ("github" in o):
                return self.GH_API_RE.sub(api, self.GH_RE.sub(sub, o))
            return o
        return walk(p)

    def rewrite_all(self):
        """Every record release 3 publishes, then every release-2 subject whose current payload still points
        at GitHub: a new version with the same statement, its sources named by IPFS CID."""
        for lid, r in self.records.items():
            r["payload"] = self.rewrite_github(lid, r["payload"], r.get("src_rev") or self.t.commit)
        n = 0
        for lid, pr in sorted(self.prior.rows.items()):
            if lid in self.records or not GH_ANY.search(pr["bytes_"].decode("utf8", "replace")):
                continue
            q = self.rewrite_github(lid, copy.deepcopy(pr["payload"]), R1_COMMIT)
            if q["record_type"] != "PRV_OBSERVATION":     # an observation's effective_at is its observed_to
                q["effective_at"] = self.update_time
            self.records_ipfs_prior = True
            self.emit(q, pr["label"], summary="Names each source file by its IPFS CID instead of a GitHub address; "
                                              "the files and what the record says are unchanged.",
                      kind_area="ipfs_sources", sources=[], src_rev=R1_COMMIT, carried=True)
            n += 1
        self.prior_rewritten = n
        left = [lid for lid, r in self.records.items()
                if re.search(r"github(?:usercontent)?\.com/6529-Collections/6529networkmuseum", json.dumps(r["payload"]))]
        if left:
            self.gap("github", f"{len(left)} payloads still name GitHub: {left[:5]}")

    TOP = ("records/", "evidence/", "docs/", "policies/", "media/", "schemas/", "scripts/", "specs/", "templates/",
           "release-artifacts/", "governance/", "tests/")
    ROOT_FILES = ("CONTRIBUTING.md", "RIGHTS.md", "AGENTS.md", "INDEX.md", "README.md")
    PATH_RE = re.compile(r"(?<![A-Za-z0-9_./-])((?:records|evidence|docs|policies|media|schemas|scripts|specs|templates|"
                         r"release-artifacts|governance|tests)/[A-Za-z0-9_./%@+~-]*[A-Za-z0-9_/-]|"
                         r"(?:CONTRIBUTING|RIGHTS|AGENTS|INDEX|README)\.md)")
    LINK_RE = re.compile(r"\]\(([^)\s#]+)(?:#[^)]*)?\)")

    def cited_in(self, path: str, data: bytes) -> set:
        """The repository paths a Museum text or record names: bare repository paths, and Markdown links
        resolved against the text's own folder."""
        import posixpath, urllib.parse
        text = data.decode("utf8", "replace")
        out = set(m.group(1).rstrip("/.") for m in self.PATH_RE.finditer(text))
        if path.endswith(".md"):
            base = posixpath.dirname(path)
            for m in self.LINK_RE.finditer(text):
                t = urllib.parse.unquote(m.group(1))
                if re.match(r"^[a-z][a-z0-9+.-]*:", t) or t.startswith(("/", "<")):
                    continue
                out.add(posixpath.normpath(posixpath.join(base, t)))
        return {c for c in out if c and not c.startswith("..")}

    def cited_files(self):
        """Every file a published text or record cites, pinned and indexed, so each cited path resolves through
        the file index. A folder adds every file in it, and is pinned as a UnixFS folder. Release 3's texts and
        records are read at the build's commit; release 2's at the commit it restates. The website's list of
        unresolved paths (MUSEUM_UNRESOLVED_SOURCE_PATHS) is read as a minimum. A path no commit holds is listed."""
        import posixpath
        todo = defaultdict(set)                       # rev -> paths
        sources = {src for r in self.records.values() for src in r["sources"] if src in self.t.files}
        for path in sorted(sources | {pth for pth in self.files if pth in self.t.files and
                                      pth.endswith((".md", ".json")) and not pth.startswith("media/")}):
            for c in self.cited_in(path, self.t.read(path)):
                todo[self.t.commit].add(c)
        old = self.rev_files(R1_COMMIT)
        for lid, pr in self.prior.rows.items():
            src = (pr.get("source") or {}).get("path")
            if src and src in old:
                for c in self.cited_in(src, self.git_bytes(R1_COMMIT, src)):
                    todo[R1_COMMIT].add(c)
        lst = pathlib.Path(os.environ.get("MUSEUM_UNRESOLVED_SOURCE_PATHS", str(NOTES / "unresolved-source-paths.txt")))
        if lst.exists():
            for line in lst.read_text(encoding="utf8").splitlines():
                cols = line.split("\t")
                if line.startswith("#") or len(cols) < 3 or cols[0].startswith(("<", "(")):
                    continue
                todo[self.t.commit if "3" in cols[2] else R1_COMMIT].add(cols[0].strip().rstrip("/"))
        self.cited_missing, self.cited_large, self.cited_moved = [], [], []
        # every path any commit on any ref has held, with the newest commit that held it
        self.ever, self.ever_dirs = {}, set()
        cur = None
        for line in self.t.git("log", "--all", "--name-only", "--format=@%H").decode("utf8", "replace").splitlines():
            if line.startswith("@"):
                cur = line[1:]
            elif line.strip():
                self.ever.setdefault(line, cur)
                d = line
                while "/" in d:
                    d = d.rsplit("/", 1)[0]
                    self.ever_dirs.add(d)
        added_files, added_folders = 0, 0

        def mt_of(c):
            return ("text/markdown" if c.endswith(".md") else "application/json" if c.endswith(".json")
                    else "text/plain" if c.endswith(".txt") else "application/octet-stream")
        for rev, paths in todo.items():
            files = self.rev_files(rev)
            for c in sorted(paths):
                key = c if rev == self.t.commit else f"at/{rev}/{c}"
                if c in files:
                    data = self.git_bytes(rev, c)
                    if c.endswith(".md"):
                        data = data.replace(b"\r\n", b"\n")
                    if rev != self.t.commit and c in self.t.files and self.t.sha256(c) == hashlib.sha256(data).hexdigest():
                        key = c                        # the same bytes as at the build's commit
                    if key not in self.files:
                        self.add_file(key, data, mt_of(c), "museum", rev, c)
                        added_files += 1
                elif any(f_.startswith(c + "/") for f_ in files):
                    inside = [f_ for f_ in files if f_.startswith(c + "/")]
                    before = len(self.files)
                    for f_ in inside:
                        k_ = f_ if rev == self.t.commit else f"at/{rev}/{f_}"
                        if rev != self.t.commit and f_ in self.t.files and k_ not in self.files:
                            if self.t.sha256(f_) == hashlib.sha256(self.git_bytes(rev, f_)).hexdigest():
                                k_ = f_                # the same bytes as at the build's commit
                        if k_ not in self.files:
                            self.add_file(k_, self.git_bytes(rev, f_), mt_of(f_), "museum", rev, f_)
                    added_files += len(self.files) - before
                    added_folders += 1
                    self.cited_large.append({"path": c, "rev": rev, "files": len(inside)})
                elif self.holder(c, rev):
                    held = self.holder(c, rev)
                    k_ = c if c not in self.t.files and c not in self.files else f"at/{held}/{c}"
                    if k_ not in self.files:
                        self.add_file(k_, self.git_bytes(held, c), mt_of(c), "museum", held, c)
                        added_files += 1
                    self.cited_moved.append({"path": c, "cited_at": rev, "bytes_from": held, "indexed_as": k_,
                                             "cid": self.files[k_]["cid"]})
                else:
                    held = self.ever.get(c)
                    self.cited_missing.append(
                        {"path": c, "rev": rev, "kind": "moved or removed" if held or c in self.ever_dirs
                         else "not a repository path",
                         "why": (f"not at {rev[:7]}; last held by {held[:7]}" if held else
                                 f"a folder, not at {rev[:7]}" if c in self.ever_dirs else
                                 "no commit on any ref holds it (a citation's text read as a path)")})
        self.gap("cited_files", f"{added_files} cited files and {added_folders} cited folders added to the pin and the "
                               f"index; {len(self.cited_missing)} cited paths are in no file at their commit "
                               f"(cited-missing.json)")

    def check_targets(self):
        """Every subject reference must name a subject the registry holds after release 3."""
        known = {(r["record_type"], lid) for lid, r in self.prior.rows.items()}
        known |= {(r["payload"]["record_type"], lid) for lid, r in self.records.items()}
        missing = Counter()
        for lid, r in self.records.items():
            for m in re.finditer(r'\{"local_id": "([^"]+)", "record_type": "([A-Z_]+)"\}',
                                 json.dumps(r["payload"], sort_keys=True)):
                if (m.group(2), m.group(1)) not in known:
                    missing[(m.group(2), m.group(1))] += 1
        groups = defaultdict(list)
        for (rt, l), n in sorted(missing.items()):
            m = re.match(r"(6529NM\.\d{4}\.\d{3})\.\d{2,3}$", l)
            groups[(rt, m.group(1) + " objects" if m else l)].append((l, n))
        for (rt, g), items in sorted(groups.items()):
            n = sum(x[1] for x in items)
            ids = ", ".join(x[0] for x in items[:3]) + (f" … ({len(items)} subjects)" if len(items) > 3 else "")
            self.gap("references", f"{n} reference(s) to {rt} {g} ({ids}), which neither release 2 nor release 3 "
                                   f"publishes at this commit")


def second_review(pl: dict) -> str | None:
    """The Museum's second-review gate for one record, as `pending` or `complete`. It is the repository's
    internal review state, not a publication state: release 3 publishes every record as an active version
    whatever this says."""
    rs, st, es = pl.get("review_status"), pl.get("record_status"), pl.get("entity_status")
    if (isinstance(rs, str) and rs.startswith("pending")) or "review_pending" in (st, es):
        return "pending"
    if rs == "reviewed" or st == "reviewed" or (isinstance(pl.get("record_control"), dict)
                                                 and pl["record_control"].get("record_status") == "reviewed"):
        return "complete"
    return None


def short_label(lid: str, rt: str, label: str) -> str:
    """An on-chain label of at most 31 bytes for a decision, event, observation, relation or rights record.
    In release 3's simulation each further 32 bytes of label cost about 110,000 gas; the payload holds the
    full text, and entities and documents keep their titles."""
    m = re.match(r"6529NM-GOV-(\d+)$", lid)
    if m:
        return f"Wave decision {m.group(1)}"
    m = re.match(r"6529NM-GOV-(\d+)\.TALLY-\d+$", lid)          # change 22
    if m:
        return f"Vote tally {m.group(1)}"
    m = re.match(r"6529NM-AP-01-(OUT-\d{3})\.TALLY-\d+$", lid)   # change 22
    if m:
        return f"Keys and Gates {m.group(1)} tally"
    m = re.match(r"6529NM-AP-01-(OUT-\d{3})$", lid)
    if m:
        return f"Keys and Gates {m.group(1)}"
    m = re.match(r"(6529NM\.\d{4}\.\d{3})\.(GAA|AQA)-\d+$", lid)
    if m:
        return ("Gift acceptance " if m.group(2) == "GAA" else "Authorization ") + m.group(1)
    m = re.match(r"6529NM-ACC-(\d{4})-(\d{3})$", lid)
    if m:
        return f"Accession 6529NM.{m.group(1)}.{m.group(2)}"
    if len(lid.encode()) <= 31:
        return lid
    return re.sub(r"^6529NM[-.]", "", lid)[:31]


_R1 = None


def build_v12_doc_kind(path: str) -> str:
    """Release 1's document kinds (museum-profile/build.py doc_kind), loaded by file path."""
    global _R1
    if _R1 is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("museum_profile_build", SCRATCH / "museum-profile" / "build.py")
        _R1 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_R1)
    return _R1.doc_kind(path)


def load_live_wave() -> dict:
    """The live Wave decisions read on 29 Nov (museum-wave/decisions.json beside this folder), only to compare."""
    f = SCRATCH / "museum-wave" / "decisions.json"
    out = {}
    if not f.exists():
        return out
    j = json.loads(f.read_text(encoding="utf8"))
    rows = j if isinstance(j, list) else j.get("data") or j.get("decisions") or []

    def walk(o):
        if isinstance(o, dict):
            if "serial_no" in o and ("drop_type" in o or "winning_context" in o):
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for d in walk(rows):
        dt = (d.get("winning_context") or {}).get("decision_time")
        out[str(d["serial_no"])] = {"status": d.get("drop_type"), "observed": "2026-11-29",
                                    "decided": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(dt // 1000)) if dt else None}
    return out


# README: MUSEUM_MAINNET_RPC and MUSEUM_MAINNET_RPC_ALT
RPC_ENDPOINTS = (os.environ.get("MUSEUM_MAINNET_RPC", "https://ethereum-rpc.publicnode.com"),
                 os.environ.get("MUSEUM_MAINNET_RPC_ALT", "https://rpc1.6529.io"))


def rpc_both(method: str, params: list) -> list:
    """29: one JSON-RPC read from each public endpoint, a few tries each (a load-balanced node can lack a receipt
    for a moment). Every endpoint must answer; the caller compares the answers."""
    import urllib.request
    out = []
    for url in RPC_ENDPOINTS:
        res = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, json.dumps(
                    {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
                    {"content-type": "application/json", "user-agent": "6529-provenance-release-3"})
                res = json.load(urllib.request.urlopen(req, timeout=60)).get("result")
            except Exception:
                res = None
            if res:
                break
            time.sleep(3)
        if not res:
            raise SystemExit(f"{method} {params}: no answer from {url}")
        out.append(res)
    return out


def recover_personal_sign(msg: bytes, sig_hex: str) -> str:
    """ecrecover of an EIP-191 personal_sign signature over the exact message bytes. A signature that is not
    65 bytes (r || s || v, v one of 0, 1, 27, 28) raises ValueError."""
    from eth_keys import keys
    from eth_keys.exceptions import BadSignature, ValidationError
    if not (isinstance(sig_hex, str) and re.fullmatch(r"0x[0-9a-fA-F]{130}", sig_hex)):
        raise ValueError(f"the signature is not 65 bytes of hex: {sig_hex!r}")
    sig = bytes.fromhex(sig_hex[2:])
    if sig[64] not in (0, 1, 27, 28):
        raise ValueError(f"the signature's v is {sig[64]}, not 0, 1, 27 or 28")
    v = sig[64] - 27 if sig[64] >= 27 else sig[64]
    h = k256(b"\x19Ethereum Signed Message:\n" + str(len(msg)).encode() + msg)
    try:
        pub = keys.Signature(sig[:64] + bytes([v])).recover_public_key_from_msg_hash(h)
    except (BadSignature, ValidationError) as e:     # r or s out of range: no signer to recover
        raise ValueError(f"the signature recovers no key: {e}") from e
    return pub.to_checksum_address().lower()


# ---- output ------------------------------------------------------------------------------------

def payload_name_errors(lid: str, name: str, names: dict) -> list:
    """33: a payload's file name is its local ID, which must be [A-Za-z0-9._-]+ and differ from every other name in
    the folder in more than letter case (a Windows or macOS folder holds one of two such files)."""
    errs = []
    if not re.fullmatch(r"[A-Za-z0-9._-]+", lid):
        errs.append((lid, [("PAYLOAD_NAME", f"the local ID is not [A-Za-z0-9._-]+; its payload would be {name}")]))
    other = names.setdefault(name.lower(), lid)
    if other != lid:
        errs.append((lid, [("PAYLOAD_NAME", f"payload {name} collides with {other}'s (names compared without letter case)")]))
    return errs


def write(build: Build, out: pathlib.Path):
    pdir = out / "payloads"
    pdir.mkdir(parents=True, exist_ok=True)
    for f in pdir.glob("*.json"):
        f.unlink()
    rows, errors, names = [], [], {}
    order = sorted(build.records.items(), key=lambda kv: (FAMILY_ORDER.index(kv[1]["payload"]["record_type"]), kv[0]))
    for lid, r in order:
        p = r["payload"]
        b = rfc8785.dumps(p)
        rt = p["record_type"]
        prior = build.prior.rows.get(lid)
        version = (prior["version"] + 1) if prior else 1
        sid = subject_id(rt, lid)
        if prior and prior["subjectId"] != sid:
            errors.append((lid, [("SUBJECT_ID", f"release 2's subject ID {prior['subjectId']} is not {sid}")]))
        env = {"registry": REGISTRY, "recordType": rt, "schema": rt + "_V1.2", "subjectId": sid, "version": version,
               "effectiveAt": unix(p["effective_at"]), "contentHash": "keccak256:" + hx(k256(b))}
        errs, _ = check.check_example({"envelope": env, "payload": p}, PROFILE_DIR)
        if errs:
            errors.append((lid, errs[:4]))
        name = re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json"
        errors += payload_name_errors(lid, name, names)
        (pdir / name).write_bytes(b)
        rows.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.2", "subjectId": sid,
                     "version": version, "priorVersion": prior["version"] if prior else 0,
                     "priorContentHash": prior["contentHash"] if prior else None,
                     "contentHash": hx(k256(b)), "canonicalization": "RFC8785_JCS",
                     "rawCid": "0x01551220" + hashlib.sha256(b).hexdigest(), "bytes": len(b),
                     "effectiveAt": unix(p["effective_at"]), "label": r["label"], "payload": "payloads/" + name,
                     "reason": p["revision"]["reason"], "status": p["status"], "sources": r["sources"]})
    meta = {"$comment": "Release 3 of the 6529 Network Museum catalog (profile V1.2): new subjects and new versions.",
            "registry": REGISTRY, "profile": PROFILE, "museumCommit": build.t.commit, "museumRepo": build.t.repo,
            "catalogId": f"6529NM-PUBCAT-{build.t.commit}", "records": rows}
    (out / "records.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf8")
    # the file index: every file a payload names, plus the Museum's display media
    for path in sorted(p for p in build.t.files if p.startswith("media/")):
        mt = {"webp": "image/webp", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "gif": "image/gif",
              "svg": "image/svg+xml", "json": "application/json", "mp4": "video/mp4", "html": "text/html"}.get(
            path.rsplit(".", 1)[-1].lower(), "application/octet-stream")
        if path not in build.files:
            build.add_file(path, build.t.read(path), mt, "museum-media")
    (out / "files.json").write_text(json.dumps(build.files, indent=1, sort_keys=True), encoding="utf8")
    (out / "folders.json").write_text(json.dumps(build.folders, indent=1, sort_keys=True), encoding="utf8")
    (out / "cited-missing.json").write_text(json.dumps({"missing": build.cited_missing, "moved": build.cited_moved, "cited_folders": build.cited_large},
                                                       indent=1), encoding="utf8")
    (out / "github-rewrite.json").write_text(json.dumps({"uris": sum(build.rewritten.values()),
                                                         "records": len(build.rewritten),
                                                         "release2_versions": build.prior_rewritten,
                                                         "per_record": dict(sorted(build.rewritten.items()))},
                                                        indent=1), encoding="utf8")
    index = {"kind": "6529-provenance file index v1", "catalog": f"6529NM-PUBCAT-{build.t.commit}",
             "files": {p: {"sha256": e["sha256"], "bytes": e["bytes"], "cid": e["cid"] or "PENDING_PIN"}
                       for p, e in sorted(build.files.items())}}
    (out / "file-index.draft.json").write_text(json.dumps(index, indent=1), encoding="utf8")
    cov = {k: sorted(v) for k, v in sorted(build.coverage.items())}
    (out / "coverage.json").write_text(json.dumps(cov, indent=1), encoding="utf8")
    (out / "gaps.json").write_text(json.dumps(build.gaps, indent=1, ensure_ascii=False), encoding="utf8")
    return rows, errors


# ---- release 4: the build against the current catalog -------------------------------------------

import sha_check  # noqa: E402

TERM_KEYS = ("classified_as", "role_classified_as")
# Minted IDs whose number comes from an order: the same ID must keep naming the same thing.
MINTED = re.compile(r"\.(RECEIPT|FUNDS|SALE|PAYMENT|PURCHASE|MINT|CHAIN|FIXITY|TECH|BIND|SIG|API)[.-]?\d*$|^6529NM-DOC-\d+$")


class Current:
    """The catalog before release 4: each subject's newest version (current.json, written by current.py from
    the payloads of releases 1 to 3 and checked against the registry at a finalized block)."""

    def __init__(self):
        j = json.loads((HERE / "current.json").read_text(encoding="utf8"))
        self.chain_block = j["chainBlock"]
        self.overview = j["overview"]
        self.rows = j["subjects"]
        self.bytes_ = {lid: (SCRATCH / r["payload"]).read_bytes() for lid, r in self.rows.items()}
        self.payloads = {lid: json.loads(b) for lid, b in self.bytes_.items()}
        for lid, b in self.bytes_.items():
            if hx(k256(b)) != self.rows[lid]["digest"]:
                sys.exit(f"current.json: {lid}'s payload hash {hx(k256(b))} is not its digest {self.rows[lid]['digest']}")
        # every subject's payload in releases 2 and 3, for the terms any earlier version carried
        self.versions = defaultdict(list)
        for rel_dir in (R2, R3_BUILD):
            meta = json.loads((rel_dir / "records.json").read_text(encoding="utf8"))
            for r in meta["records"]:
                self.versions[r["local_id"]].append(json.loads((rel_dir / r["payload"]).read_bytes()))

    def terms(self, lid: str, merged: dict) -> set:
        return {t for p in self.versions.get(lid, []) for t in term_paths(p, merged)}


def agent_key(a) -> str:
    return a["local_id"] if isinstance(a, dict) else str(a)


def term_paths(p: dict, merged: dict | None = None):
    """(where, term) for each Getty term a payload classifies with: the body's classified_as and each
    creator's role_classified_as, keyed by the creator (its surviving subject, when `merged` is given)."""
    body = p.get("body") or {}
    for t in body.get("classified_as") or []:
        yield ("classified_as", t)
    for c in body.get("created_by") or []:
        a = agent_key(c.get("agent"))
        a = (merged or {}).get(a, a)
        for t in c.get("role_classified_as") or []:
            yield (f"created_by:{a}", t)


def refs_in(o, top=True):
    """Each {record_type, local_id} object in a payload, except the payload's own subject and superseded_by."""
    if isinstance(o, dict):
        if set(o) == {"record_type", "local_id"}:
            yield o
            return
        for k, v in o.items():
            if top and k in ("subject", "superseded_by"):
                continue
            yield from refs_in(v, False)
    elif isinstance(o, list):
        for v in o:
            yield from refs_in(v, False)


def flatten(o, path="", out=None):
    out = {} if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            flatten(v, f"{path}.{k}" if path else k, out)
        if not o:
            out[path] = {}
    elif isinstance(o, list):
        for i, v in enumerate(o):
            flatten(v, f"{path}[{i}]", out)
        if not o:
            out[path] = []
    else:
        out[path] = o
    return out


def comparable(p: dict) -> dict:
    """What a version says: the payload without its revision note and effective_at, and without a text's
    commit when the text's bytes are the same (the bytes are what the document records)."""
    q = copy.deepcopy(p)
    q.pop("revision", None)
    q.pop("effective_at", None)
    if q["record_type"] == "PRV_DOCUMENT":
        (q.get("ext") or {}).get(NS, {}).pop("commit", None)
    return q


def identity(p: dict):
    """What a minted ID names, for the check that no ID moved to another thing."""
    rt = p["record_type"]
    if rt == "PRV_EVENT":
        return tuple(sorted(set(re.findall(r"etherscan\.io/tx/(0x[0-9a-f]{64})", json.dumps(p["evidence"])))))
    if rt == "PRV_DOCUMENT":
        x = (p.get("ext") or {}).get(NS, {})
        return x.get("path") or x.get("source_path") or p["body"].get("title", {}).get("en")
    if rt == "PRV_RELATION":
        return (p["kind"], json.dumps(p["body"]["source"], sort_keys=True), json.dumps(p["body"]["target"], sort_keys=True))
    if rt == "PRV_OBSERVATION":
        return (p["kind"], p["body"]["method"]["name"])
    return p["kind"]


class Release4:
    def __init__(self, b: Build, cur: Current, report_sha: bool):
        self.b, self.cur, self.report_sha = b, cur, report_sha
        self.failures: list[str] = []
        self.notes: dict[str, list[str]] = defaultdict(list)     # local_id -> why it has a new version

    def fail(self, msg: str):
        self.failures.append(msg)
        print("  FAIL", msg)

    def desired(self):
        """D: the payload every subject should have now. Release 2's payloads, with the release-3 build at the
        new commit on top; commit-specific observations of earlier releases stay as published."""
        b = self.b
        D = {lid: {"payload": r["payload"], "label": r["label"], "sources": [], "src_rev": R1_COMMIT, "origin": "release 2"}
             for lid, r in b.prior.rows.items()}
        for lid, r in b.records.items():
            D[lid] = {"payload": r["payload"], "label": r["label"], "sources": r["sources"], "src_rev": r["src_rev"],
                      "origin": "build", "carried": r.get("carried", False)}
        for lid, row in self.cur.rows.items():
            if lid.startswith("6529NM-REVIEW-") and lid not in D:
                D[lid] = {"payload": self.cur.payloads[lid], "label": row["label"], "sources": [], "src_rev": R3_COMMIT,
                          "origin": "current"}
        # the review gate at this commit is a new observation only if it says something new
        new_rev = f"6529NM-REVIEW-{b.t.commit[:12]}"
        old_revs = sorted(l for l in self.cur.rows if l.startswith("6529NM-REVIEW-"))
        if new_rev in D and old_revs and old_revs[-1] != new_rev:
            a = D[new_rev]["payload"]["body"]["result"]
            o = self.cur.payloads[old_revs[-1]]["body"]["result"]
            if a == o:
                del D[new_rev]
                self.review_note = f"the second-review gate at {b.t.commit[:7]} is the same as {old_revs[-1]}'s; no new observation"
            else:
                moved = {k: (len(o.get(k) or []), len(a.get(k) or [])) for k in ("second_review_pending", "second_review_complete")}
                self.review_note = f"{new_rev}: the gate changed since {old_revs[-1]} (pending, complete: {moved})"
        # 5. relations the Museum retired (its tombstone list): a withdrawn version of each one the registry holds
        self.retired = {}
        inv_path = "schemas/public-relation-identity-inventory.json"
        if inv_path in b.t.files:
            inv = b.t.json(inv_path)
            for r in inv.get("retired_relation_ids") or []:
                rid = r["relation_id"]
                conflict = tombstone_conflict(rid, b.src, b.t.commit)
                if conflict:
                    self.fail(conflict)
                    continue
                if not retire_applies(rid, D, self.cur.rows, self.cur.payloads):
                    continue
                q = copy.deepcopy(self.cur.payloads[rid])
                if r.get("superseded_by") and r["superseded_by"] in D:
                    q["status"] = "superseded"
                    q["superseded_by"] = sref(r["superseded_by"], "PRV_RELATION")
                else:
                    q["status"] = "withdrawn"
                q["effective_at"] = to_second(r.get("retired_at")) or b.update_time
                q.setdefault("ext", {}).setdefault(NS, {})["retired"] = {
                    "retired_at": r.get("retired_at"), "reason": r.get("reason"), "source_key": r.get("source_key"),
                    "superseded_by": r.get("superseded_by"), "inventory": inv_path,
                    "inventory_version": inv.get("inventory_version")}
                D[rid] = {"payload": q, "label": self.cur.rows[rid]["label"], "sources": [inv_path],
                          "src_rev": b.t.commit, "origin": "retired"}
                self.retired[rid] = r
        self.D = D
        self.removed = sorted(l for l in self.cur.rows if l not in D)
        self.reverted = sorted(l for l, row in self.cur.rows.items() if row["release"] == 3 and l in D
                               and D[l]["origin"] == "release 2")
        for l in self.removed:
            self.fail(f"{l} is in the current catalog but the build at {b.t.commit[:7]} gives no payload for it")
        for l in self.reverted:
            self.fail(f"{l}: the build gives release 2's payload back for a subject release 3 changed")

    def repoint(self):
        """Fix 2: every reference an active record makes to a superseded subject names its replacement."""
        D = self.D
        succ = {l: d["payload"]["superseded_by"]["local_id"] for l, d in D.items()
                if d["payload"]["status"] == "superseded" and d["payload"].get("superseded_by")}

        def final(l):
            seen = set()
            while l in succ and l not in seen:
                seen.add(l)
                l = succ[l]
            return l
        self.succ, self.final = succ, final
        self.repointed = defaultdict(set)
        for lid, d in D.items():
            p = d["payload"]
            if p["status"] != "active" or not any(r["local_id"] in succ for r in refs_in(p)):
                continue
            moved = self.repointed[lid]

            def walk(o, top):
                if isinstance(o, dict):
                    if set(o) == {"record_type", "local_id"} and o["local_id"] in succ:
                        new = final(o["local_id"])
                        moved.add((o["local_id"], new))
                        return {"record_type": D[new]["payload"]["record_type"], "local_id": new}
                    return {k: (v if top and k in ("subject", "superseded_by") else walk(v, False)) for k, v in o.items()}
                if isinstance(o, list):
                    return [walk(v, False) for v in o]
                return o
            d["payload"] = walk(p, True)

    def field_corrections(self):
        """6. Each FIELD_CORRECTION_AMENDMENT's corrected_fields: the field at `pointer` in the record's Museum
        fields (`ext.<ns>`) must hold `recorded`; it then takes `current`. The record cites the amendment."""
        self.corrected = defaultdict(list)
        for aid, s in sorted(self.b.src.items()):
            if s["rt"] != "FIELD_CORRECTION_AMENDMENT":
                continue
            when = to_second(s["payload"].get("effective_at"))
            for row in s["payload"].get("corrected_fields") or []:
                lid = row["record_id"]
                d = self.D.get(lid)
                if d is None:
                    self.fail(f"{aid} corrects {lid}, which no release holds")
                    continue
                if not self.corrected[lid]:
                    d["payload"] = copy.deepcopy(d["payload"])
                node = (d["payload"].get("ext") or {}).get(NS)
                for part in row["pointer"].strip("/").split("/"):
                    part = part.replace("~1", "/").replace("~0", "~")
                    node = node.get(part) if isinstance(node, dict) else \
                        node[int(part)] if isinstance(node, list) and part.isdigit() and int(part) < len(node) else None
                    if node is None:
                        break
                if not isinstance(node, dict):
                    self.fail(f"{aid}: {lid} has no object at ext.{NS}{row['pointer']}")
                    continue
                if any(node.get(k) != v for k, v in (row.get("recorded") or {}).items()):
                    self.fail(f"{aid}: {lid} at {row['pointer']} holds {[node.get(k) for k in row['recorded']]}, "
                              f"not the recorded {list(row['recorded'].values())}")
                    continue
                node.update(row["current"])
                self.corrected[lid].append((aid, row["pointer"], when))
        for lid, rows in self.corrected.items():
            p = self.D[lid]["payload"]
            for aid in dict.fromkeys(a for a, _, _ in rows):
                ev = {"class": "B", "ref": sref(aid, "PRV_DECISION"), "supports": "field_correction",
                      "label": f"Museum field correction {aid}"}
                if ev not in p["evidence"]:
                    p["evidence"].append(ev)

    # the registry's instrument_kind -> the rights record's (kind, status)
    RIGHTS_KIND = {"public_domain_dedication": ("licence", "public_domain"), "public_license": ("licence", "licensed"),
                   "custom_terms": ("licence", "licensed"), "descriptive_status": ("copyright_status", "in_copyright")}

    def rights_pass(self):
        """7. Each rights record names its expression's URI from the Museum's rights registry, and the work its
        object carries as a second primary subject: the one active work whose accession number and CAIP-19
        are the object's. No match, or more than one, is reported and nothing is added. Its kind and status must
        be the ones its expression's instrument_kind gives (RIGHTS_KIND)."""
        b = self.b
        reg_path = "docs/rights/registry.json"
        self.rights_licence, self.rights_work, self.rights_unmatched = {}, {}, []
        self.rights_about_work = {}
        if reg_path not in b.t.files:
            self.fail(f"{reg_path} is not in the tree")
            return
        reg = b.t.json(reg_path)
        exprs = {e["id"]: e for e in reg.get("expressions") or []}
        by_path = {a["rights_record_path"]: a for a in reg.get("object_assignments") or []}
        def target_of(a):        # an assignment names an object, or (Keys and Gates) a work
            return next((a[k] for k in ("object_id", "work_id", "entity_id", "subject_id") if isinstance(a.get(k), str)), None)
        by_obj = defaultdict(list)
        for a in reg.get("object_assignments") or []:
            by_obj[target_of(a)].append(a)
        self.rights_assignments = len(by_path)

        def ids_of(p):
            return {(i["scheme"], i["value"]) for i in (p.get("body") or {}).get("identifiers") or []}
        works = defaultdict(list)
        for lid, d in self.D.items():
            p = d["payload"]
            if p["record_type"] == "PRV_ENTITY" and p["kind"] == "work" and p["status"] == "active":
                ids = ids_of(p)
                for _, acc in (x for x in ids if x[0] == "accession_number"):
                    for _, caip in (x for x in ids if x[0] == "caip19"):
                        works[(acc, caip)].append(lid)
        seen_paths = set()
        for lid, d in sorted(self.D.items()):
            p = d["payload"]
            if p["record_type"] != "PRV_RIGHTS" or p["status"] != "active":
                continue
            prim = [a for a in p.get("about") or [] if a.get("role") == "primary" and isinstance(a.get("ref"), dict)]
            obj = prim[0]["ref"]["local_id"] if prim else None
            prim_ids = {a["ref"]["local_id"] for a in prim}
            path = next((x for x in d["sources"] if x.endswith(".json")), None) or \
                ((b.prior.rows.get(lid) or {}).get("source") or {}).get("path")
            a = by_path.get(path) or (by_obj[obj][0] if len(by_obj.get(obj, [])) == 1 else None)
            if not a:
                self.fail(f"{lid}: no assignment in {reg_path} for {path or obj}")
                continue
            if target_of(a) not in prim_ids:
                self.fail(f"{lid}: its assignment is for {target_of(a)}, the record is about {sorted(prim_ids)}")
                continue
            seen_paths.add(a["rights_record_path"])
            q = copy.deepcopy(p)
            e = exprs.get(a["expression_id"])
            if e is None:
                self.fail(f"{lid}: expression {a['expression_id']} is not in {reg_path}")
            elif e.get("canonical_uri"):
                lic = {"name": e.get("short_label") or e["label"], "uri": e["canonical_uri"]}
                if q["body"].get("licence") != lic:
                    self.rights_licence[lid] = (q["body"].get("licence"), lic)
                    q["body"]["licence"] = lic
            if e is not None:       # the record's kind and status must be the ones the expression's instrument gives
                want = self.RIGHTS_KIND.get(e.get("instrument_kind"))
                have = (q["kind"], q["body"].get("status"))
                # release 1's mapping keeps kind licence and makes the status restricted where a grant is denied
                # (6529NM.2026.003.RIGHTS.01)
                src = (b.src.get(lid) or {}).get("payload") or {}
                denied = lid in b.prior.rows and "denied" in {g.get("grant_status") for g in (src.get("grants") or {}).values()
                                                               if isinstance(g, dict)}
                if want is None:
                    self.fail(f"{lid}: {reg_path} gives {a['expression_id']} instrument_kind "
                              f"{e.get('instrument_kind')!r}, which maps to no kind and status")
                elif have != want and not (denied and have == ("licence", "restricted") and want == ("licence", "licensed")):
                    self.fail(f"{lid}: the record is {have[0]} {have[1]}; {reg_path} gives {a['expression_id']} "
                              f"({e.get('instrument_kind')}), which is {want[0]} {want[1]}")
            o = self.D.get(obj)
            caips = [v for s_, v in ids_of(o["payload"]) if s_ == "caip19"] if o else []
            cands = sorted({w for c in caips for w in works.get((obj, c), [])})
            already = sorted(x for x in prim_ids if (self.D.get(x) or {}).get("payload", {}).get("kind") == "work")
            if already:            # about the work already (Keys and Gates): nothing to add
                self.rights_about_work[lid] = already
            elif len(cands) == 1:
                ref = sref(cands[0])
                if not any(x.get("ref") == ref for x in q.get("about") or []):
                    i = q["about"].index(prim[0]) + 1
                    q["about"].insert(i, {"role": "primary", "ref": ref})
                    self.rights_work[lid] = cands[0]
            else:
                self.rights_unmatched.append({"rights": lid, "object": obj, "caip19": caips, "works": cands})
            d["payload"] = q
        missing = sorted(set(by_path) - seen_paths)
        for m in missing:
            self.fail(f"{reg_path} assigns {m}, whose rights record no release holds or builds")

    def check_links(self):
        """No active record names a non-active subject, or a subject the registry does not hold."""
        self.links = Counter()
        for lid, d in sorted(self.D.items()):
            p = d["payload"]
            if p["status"] != "active":
                continue
            for r in refs_in(p):
                t = self.D.get(r["local_id"])
                if t is None:
                    self.fail(f"{lid} names {r['record_type']} {r['local_id']}, which no release publishes")
                elif t["payload"]["record_type"] != r["record_type"]:
                    self.fail(f"{lid} names {r['local_id']} as {r['record_type']}; it is a {t['payload']['record_type']}")
                elif t["payload"]["status"] != "active":
                    self.fail(f"{lid} (active) names {r['local_id']}, which is {t['payload']['status']}")
                else:
                    self.links["active to active"] += 1

    def keep_terms(self):
        """Fix 1: a term any earlier version carried stays, unless the Museum source removed its basis (the
        medium wording build_v12.work_terms reads, or the creator)."""
        self.terms_kept = {}
        for lid, d in self.D.items():
            p = d["payload"]
            if p["record_type"] != "PRV_ENTITY" or p["status"] != "active":
                continue
            merged = self.b.merged
            earlier = self.cur.terms(lid, merged)
            now = set(term_paths(p, merged))
            lost = earlier - now
            if not lost:
                continue
            basis = build_v12.work_terms(p) if p["kind"] == "work" else None
            body = p["body"]
            kept = []
            for where, t in sorted(lost):
                if where == "classified_as" and basis and t in basis:
                    body.setdefault("classified_as", []).append(t)
                    kept.append(t)
                elif where.startswith("created_by:"):
                    agent = where[len("created_by:"):]
                    c = next((c for c in body.get("created_by") or []
                              if merged.get(agent_key(c.get("agent")), agent_key(c.get("agent"))) == agent), None)
                    if c and keeps_role(t, basis, p):
                        c.setdefault("role_classified_as", []).append(t)
                        kept.append(t)
                    else:
                        self.fail(f"{lid}: the build drops role term {t} of {agent}, and its basis is gone")
                else:
                    self.fail(f"{lid}: the build drops term {t} ({where}), and its basis in the medium is gone")
            if kept:
                self.terms_kept[lid] = kept

    def source_changed(self, lid: str, d: dict) -> bool:
        """Whether a Museum record the payload is built from says something different at the new commit than at
        release 3's commit (workflow fields left out, as release 3 did)."""
        for path in d["sources"]:
            new = self.b.t.files.get(path)
            old = self.r3_files.get(path)
            if not new or not old:
                return True
            if new[0] == old[0]:
                continue
            if path.endswith(".json"):
                a = json.loads(self.b.git_bytes(R3_COMMIT, path))
                c = self.b.t.json(path)
                a, c = (x.get("payload", x) if isinstance(x, dict) else x for x in (a, c))
                if isinstance(a, dict) and isinstance(c, dict):
                    if {k: v for k, v in a.items() if k not in WORKFLOW_KEYS} == {k: v for k, v in c.items() if k not in WORKFLOW_KEYS}:
                        continue
            return True
        return False

    def compare(self):
        """Release 4: version 1 of each new subject; the next version of each subject whose payload differs
        from its current newest version."""
        b, cur = self.b, self.cur
        self.r3_files = Tree(b.t.repo, R3_COMMIT).files
        self.rel4 = {}
        for lid, d in sorted(self.D.items()):
            p = d["payload"]
            row = cur.rows.get(lid)
            if row is None:
                self.rel4[lid] = d
                continue
            c = cur.payloads[lid]
            if row["subjectId"] != subject_id(p["record_type"], lid):
                self.fail(f"{lid}: the current subject ID {row['subjectId']} is not {subject_id(p['record_type'], lid)}, "
                          f"the ID of the build's {p['record_type']}")
                continue
            if p["record_type"] != c["record_type"] or p["kind"] != c["kind"]:
                self.fail(f"{lid}: the build gives {p['record_type']} {p['kind']}; the subject is {c['record_type']} {c['kind']}")
                continue
            if MINTED.search(lid) and identity(p) != identity(c):
                self.fail(f"{lid}: the minted ID now names {identity(p)}, not {identity(c)} as published")
            if rfc8785.dumps(comparable(p)) == rfc8785.dumps(comparable(c)):
                continue
            self.rel4[lid] = d

    def describe(self):
        """The revision of each new version: why it differs, and an effective_at never earlier than any version
        before it."""
        b, cur = self.b, self.cur
        self.why = {}
        self.eff_raised = {}
        for lid, d in self.rel4.items():
            p = d["payload"]
            row = cur.rows.get(lid)
            if row is None:
                p["revision"] = {"reason": "initial", **({"summary": p["revision"]["summary"]}
                                                          if p.get("revision", {}).get("summary") else {})}
                self.why[lid] = ["new subject"]
                continue
            c = cur.payloads[lid]
            fa, fc = flatten(comparable(c)), flatten(comparable(p))
            changed = sorted(k for k in fa.keys() | fc.keys() if fa.get(k, None) != fc.get(k, None))
            reasons, text = [], []
            # a reference moved from a superseded subject to its replacement, here or in the build itself
            # (documents() maps release 2's ACC-ENT-0002 through the merges)
            rp = set(self.repointed.get(lid, ()))
            rp |= {(fa[k], fc[k]) for k in changed if k.endswith(".local_id") and fa.get(k) in self.succ
                   and fc.get(k) == self.final(fa[k])}
            if rp:
                reasons.append("repoint")
                text.append("Names " + "; ".join(f"{n} in place of {o}, which {n} supersedes"
                                                 for o, n in sorted(rp)) + ".")
                self.repointed[lid] = set(self.repointed.get(lid, ())) | rp
            owned = []                      # leaves a named reason accounts for
            correction = False
            if lid in self.retired:
                r = self.retired[lid]
                reasons.append("retired")
                text.append(f"Withdrawn: the Museum retired this relation on {r.get('retired_at')}. {r.get('reason') or ''}".strip())
                owned += ["status", "superseded_by", f"ext.{NS}.retired"]
                correction = True
            # change 26 (release 16): a text re-filed under a new subject because its kind changed; release 3 first
            # published it, so the build emitted its superseding version as a first version and this pass gives it
            # the summary that says why
            if lid in b.refiled and p.get("status") == "superseded" and c.get("status") != "superseded":
                new = b.refiled[lid]
                filed = ("the entry for its object" if b.refiled_as.get(lid) == "catalogue_entry"
                         else "a report about how the Museum works")
                reasons.append("refiled")
                text.append(f"Filed anew: the text is republished as {new}, {filed}, which supersedes this "
                            f"{c['kind']} (a kind never changes).")
                owned += ["status", "superseded_by"]
            if self.corrected.get(lid):
                aids = sorted({a for a, _, _ in self.corrected[lid]})
                n = len(self.corrected[lid])
                reasons.append("field_correction")
                text.append(f"Corrects {n} field{'s' if n != 1 else ''} as the Museum's {', '.join(aids)} records: each "
                            f"sha256 beside the published release manifest is now the hash of the file's bytes, and the "
                            f"hash of the manifest's canonical body it held is kept as manifest_sha256.")
                owned += [f"ext.{NS}." + ptr.strip("/").replace("/", ".") for _, ptr, _ in self.corrected[lid]]
                owned += [k for k in changed if k.startswith("evidence[") and k not in fa]
                p["effective_at"] = max(w for _, _, w in self.corrected[lid] if w) or p["effective_at"]
                correction = True
            if lid in self.rights_licence or lid in self.rights_work:
                reasons.append("rights")
                bits = []
                if lid in self.rights_licence:
                    lic = self.rights_licence[lid][1]
                    bits.append(f"Names the URI of its rights statement, {lic['uri']} ({lic['name']}), from the Museum's "
                                f"rights registry")
                if lid in self.rights_work:
                    bits.append(("and names" if bits else "Names") + f" the work {self.rights_work[lid]}, which carries "
                                f"the object's accession number and CAIP-19, as a second primary subject")
                text.append(" ".join(bits) + ".")
                owned += ["body.licence", "about["]
            if lid in self.terms_kept or any("classified_as" in k for k in changed):
                gained = sorted(set(term_paths(p, b.merged)) - set(term_paths(c, b.merged)))
                if gained:
                    reasons.append("terms")
                    text.append("Restores the Getty AAT terms version 2 carried ("
                                + ", ".join(sorted({t.rsplit('/', 1)[1] for _, t in gained}))
                                + "), which version 3 left out after the Museum reworded the medium.")
            if p["record_type"] == "PRV_DOCUMENT" and fa.get("body.content.sha256") != fc.get("body.content.sha256"):
                reasons.append("text")
                text.append("The Museum revised the text.")
            elif d["origin"] == "build" and d["sources"] and self.source_changed(lid, d):
                reasons.append("source")
                text.append("The Museum revised its record.")
            rest = [k for k in changed if not (k.endswith(".local_id") and (fa.get(k), fc.get(k)) in rp)
                    and not any(k == o or k.startswith(o if o.endswith("[") else o + ".") or k.startswith(o + "[")
                                for o in owned)
                    and not ("classified_as" in k and "terms" in reasons)
                    and not (p["record_type"] == "PRV_DOCUMENT" and k == f"ext.{NS}.commit")]
            if rest and not ({"source", "text"} & set(reasons)):
                cids = all(isinstance(fc.get(k), str) and fc.get(k, "").startswith(("ipfs://", "bafk", "bafy"))
                           or k.endswith((".sha256", ".bytes", ".cid")) for k in rest)
                if cids:
                    reasons.append("cited_file")
                    by_cid = {e["cid"]: (pth, e) for pth, e in b.files.items() if e.get("cid")}
                    named = sorted({(e.get("repo_path") or pth, (e.get("commit") or b.t.commit)[:7])
                                    for k in rest for c in re.findall(r"baf[a-z2-7]{50,}", str(fc.get(k)))
                                    if c in by_cid for pth, e in [by_cid[c]]})
                    text.append("Names " + "; ".join(f"{pth} by the CID of its bytes at {cm}" for pth, cm in named)
                                + ": the Museum revised that file. What the record says is unchanged.")
                else:
                    reasons.append("other")
                    text.append("Updates " + ", ".join(sorted({re.sub(r'\[\d+\].*$|\..*$', '', k) for k in rest})) + ".")
            # a release-2 payload that takes only a re-pointed reference is dated at the Museum commit, as
            # release 3's remap_relations dated its re-pointed edges (an observation keeps its observed_to)
            if d["origin"] == "release 2" and p["record_type"] != "PRV_OBSERVATION":
                p["effective_at"] = b.update_time
            # effective_at: never earlier than a version it follows
            floor = max(row["earlier_effective_at"].values())
            if p["effective_at"] < floor:
                new_eff = b.update_time if b.update_time >= floor else floor
                self.eff_raised[lid] = (p["effective_at"], new_eff)
                p["effective_at"] = new_eff
                last = max(int(n) for n, t in row["earlier_effective_at"].items() if t == floor)
                text.append(f"Its effective_at is the Museum commit's time, not earlier than version {last}'s.")
            p["revision"] = {"reason": "update", "summary": " ".join(text)[:1000] or "Updates the record."}
            if correction:   # core.md: the previous statement was wrong
                p["revision"] = {"reason": "correction", "summary": p["revision"]["summary"],
                                 "corrects": {"registry": REGISTRY, "subject": row["subjectId"], "version": row["version"],
                                              "digest": "keccak256:" + row["digest"]}}
            self.why[lid] = reasons
            d["changed"] = changed
        for lid, d in self.rel4.items():
            row = cur.rows.get(lid)
            if row and d["payload"]["effective_at"] < max(row["earlier_effective_at"].values()):
                self.fail(f"{lid}: effective_at {d['payload']['effective_at']} is earlier than an earlier version's")

    def sha(self):
        """Fix 3 over the catalog after release 4: every SHA-256 beside a CID or a repository path."""
        r3files = json.loads((R3_BUILD / "files.json").read_text(encoding="utf8"))
        r3folders = json.loads((R3_BUILD / "folders.json").read_text(encoding="utf8"))
        cache = HERE / "ipfs-cache" / "sha256.json"
        extra = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
        res = sha_check.Resolver(self.b.t.repo, [self.b.files, r3files], [self.b.folders, r3folders],
                                 SCRATCH / "pin-catalog" / "files", tip=self.b.t.commit)
        res.fetched = extra
        rows = []
        for lid, d in sorted(self.after.items()):
            commits = {"4": [self.b.t.commit, R3_COMMIT, R1_COMMIT], "3": [R3_COMMIT, self.b.t.commit, R1_COMMIT],
                       "2": [R1_COMMIT, R3_COMMIT, self.b.t.commit]}[str(d["release"])]
            rows += sha_check.check(lid, d["payload"], res, commits)
        self.sha_rows = rows
        bad = [r for r in rows if r["result"] == "mismatch"]
        for r in bad:
            msg = (f"sha256 {r['sha256'][:12]}… at {r['subject']} {r['at']} ({r['key']}) does not match "
                   f"{r['ref'][:80]} ({r['why']}: {r['actual'][:12]}…)")
            if self.report_sha:
                print("  SHA (reported)", msg)
            else:
                self.fail(msg)

    def run(self):
        self.desired()
        self.repoint()
        self.field_corrections()
        self.rights_pass()
        self.keep_terms()
        self.check_links()
        self.compare()
        self.describe()
        # the catalog after release 4: each subject's newest payload
        self.after = {}
        for lid, row in self.cur.rows.items():
            self.after[lid] = {"payload": self.cur.payloads[lid], "release": row["release"], "version": row["version"],
                               "bytes": self.cur.bytes_[lid], "status": row["status"]}
        for lid, d in self.rel4.items():
            row = self.cur.rows.get(lid)
            self.after[lid] = {"payload": d["payload"], "release": 4, "version": row["version"] + 1 if row else 1,
                               "bytes": rfc8785.dumps(d["payload"]), "status": d["payload"]["status"]}
        self.sha()
        gh = [lid for lid, d in self.after.items() if GH_ANY.search(d["bytes"].decode("utf8", "replace"))]
        for lid in gh:
            self.fail(f"{lid}: its current version after release 4 names the Museum's GitHub repository")
        self.github_left = gh


def write_r4(r4: Release4, out: pathlib.Path, name_out: str | None = None):
    """Writes release 4 into `out`; stored paths name the folder `name_out` (14: the folder `out` becomes)."""
    b, cur = r4.b, r4.cur
    pdir = out / "payloads"
    pdir.mkdir(parents=True, exist_ok=True)
    for f in pdir.glob("*.json"):
        f.unlink()
    rows, errors, names = [], [], {}
    order = sorted(r4.rel4.items(), key=lambda kv: (FAMILY_ORDER.index(kv[1]["payload"]["record_type"]), kv[0]))
    for lid, d in order:
        p = d["payload"]
        bts = rfc8785.dumps(p)
        rt = p["record_type"]
        row = cur.rows.get(lid)
        version = row["version"] + 1 if row else 1
        sid = subject_id(rt, lid)
        if row and row["subjectId"] != sid:
            errors.append((lid, [("SUBJECT_ID", f"the current subject ID {row['subjectId']} is not {sid}")]))
        env = {"registry": REGISTRY, "recordType": rt, "schema": rt + "_V1.2", "subjectId": sid, "version": version,
               "effectiveAt": unix(p["effective_at"]), "contentHash": "keccak256:" + hx(k256(bts))}
        errs, _ = check.check_example({"envelope": env, "payload": p}, PROFILE_DIR)
        if errs:
            errors.append((lid, errs[:4]))
        name = re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json"
        errors += payload_name_errors(lid, name, names)
        (pdir / name).write_bytes(bts)
        label = d["label"]
        if row and rt not in ("PRV_ENTITY", "PRV_DOCUMENT") and lid not in b.decision_titles:
            label = row["label"]                 # an on-chain label stays as published (9: not a titled decision's)
        rows.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.2", "subjectId": sid,
                     "version": version, "priorVersion": row["version"] if row else 0,
                     "priorContentHash": row["digest"] if row else None, "priorRelease": row["release"] if row else None,
                     "contentHash": hx(k256(bts)), "canonicalization": "RFC8785_JCS",
                     "rawCid": "0x01551220" + hashlib.sha256(bts).hexdigest(), "bytes": len(bts),
                     "effectiveAt": unix(p["effective_at"]), "label": label, "payload": "payloads/" + name,
                     "reason": p["revision"]["reason"], "status": p["status"], "sources": d["sources"],
                     "why": r4.why.get(lid, [])})
    meta = {"$comment": "Release 4 of the 6529 Network Museum catalog (profile V1.2): new subjects and new versions "
                        "against the catalog of releases 1 to 3.",
            "registry": REGISTRY, "profile": PROFILE, "museumCommit": b.t.commit, "museumRepo": b.t.repo,
            "catalogId": f"6529NM-PUBCAT-{b.t.commit}", "currentAtBlock": cur.chain_block, "records": rows}
    (out / "records.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf8")
    changes = {lid: {"version": next(r["version"] for r in rows if r["local_id"] == lid), "why": r4.why.get(lid),
                     "summary": d["payload"]["revision"].get("summary"), "changed": d.get("changed", []),
                     "repointed": sorted(r4.repointed.get(lid, [])), "terms_kept": r4.terms_kept.get(lid),
                     "effective_at_raised": r4.eff_raised.get(lid)}
               for lid, d in r4.rel4.items()}
    (out / "changes.json").write_text(json.dumps(changes, indent=1, ensure_ascii=False), encoding="utf8")
    (out / "current-after.json").write_text(json.dumps(
        {lid: {"release": d["release"], "version": d["version"], "status": d["status"],
               "payload": (f"{HERE.name}/{name_out or out.name}/payloads/" + re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json")
               if d["release"] == 4 else cur.rows[lid]["payload"], "digest": hx(k256(d["bytes"]))}
         for lid, d in sorted(r4.after.items())}, indent=1), encoding="utf8")
    (out / "sha-check.json").write_text(json.dumps(r4.sha_rows, indent=1), encoding="utf8")
    # 9: each titled decision's label, for build_b3.py (a decision release 4 leaves alone keeps its payload)
    (out / "decision-labels.json").write_text(json.dumps(
        {lid: b.records[lid]["label"] for lid in sorted(b.decision_titles) if lid in b.records}, indent=1,
        ensure_ascii=False), encoding="utf8")
    (out / "round2.json").write_text(json.dumps(
        {"retired": r4.retired, "corrected": {k: v for k, v in r4.corrected.items()},
         "rights_licence": r4.rights_licence, "rights_work": r4.rights_work, "rights_unmatched": r4.rights_unmatched,
         "rights_about_work": r4.rights_about_work},
        indent=1, ensure_ascii=False), encoding="utf8")
    return rows, errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--rev", required=True)
    ap.add_argument("--out", default=str(HERE / "build"))
    ap.add_argument("--report-sha", action="store_true", help="report SHA-256 mismatches instead of failing (dry run)")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    # 14: the build writes into a staging folder; `out` is replaced by it only when every check passes
    stage = out.with_name(out.name + ".new")
    if stage.exists():
        shutil.rmtree(stage)
    tree = Tree(a.repo, a.rev)
    print(f"Museum {tree.commit}; toolkit profile {PROFILE_DIR}; enrichment {build_v12.__file__}", flush=True)
    b = Build(tree, Prior(), stage)
    b.run()
    # the release-3 build at this commit, in full (its payloads, file list, folders, gaps and coverage)
    full_rows, full_errors = write(b, stage / "full")
    for n in ("files.json", "folders.json", "file-index.draft.json", "cited-missing.json", "github-rewrite.json",
              "coverage.json", "gaps.json", "doc-ids.json"):
        src = stage / "full" / n if (stage / "full" / n).exists() else stage / n
        if src != stage / n:
            (stage / n).write_bytes(src.read_bytes())
    print(f"commit {tree.commit}: the release-3 build gives {len(full_rows)} payloads over release 2, "
          f"{len(full_errors)} with checker errors; files named {len(b.files)}, folders {len(b.folders)}")
    r4 = Release4(b, Current(), a.report_sha)
    r4.run()
    rows, errors = write_r4(r4, stage, out.name)
    c = Counter((r["record_type"], r["reason"]) for r in rows)
    print(f"release 4: {len(rows)} payloads ({sum(1 for r in rows if r['reason'] == 'initial')} new subjects, "
          f"{sum(1 for r in rows if r['reason'] == 'update')} new versions), {len(errors)} with checker errors")
    for kk, v in sorted(c.items()):
        print("  ", kk, v)
    print("  why:", dict(Counter(w for r in rows for w in r["why"])))
    print(f"  re-pointed: {sum(1 for v in r4.repointed.values() if v)} records; terms kept: {len(r4.terms_kept)}; "
          f"effective_at raised: {len(r4.eff_raised)}; statements left out: {b.excluded_statements}")
    print(f"  review gate: {getattr(r4, 'review_note', 'no earlier observation')}")
    print(f"  retired relations withdrawn: {sorted(r4.retired)}")
    print(f"  payment events from amendments: {b.kg_amended_payments}; decisions labelled with their title: "
          f"{len(b.decision_titles)}; works classified as photographs: {len(build_v12.PHOTO_WORKS)}")
    for f in b.build_failures:
        r4.fail(f)
    print(f"  field corrections: {sum(len(v) for v in r4.corrected.values())} fields in {len(r4.corrected)} records")
    print(f"  rights: {r4.rights_assignments} registry assignments; licence URI set on {len(r4.rights_licence)}, "
          f"work added to about on {len(r4.rights_work)}, already about a work {len(r4.rights_about_work)}, "
          f"no unique work for {len(r4.rights_unmatched)}")
    for u in r4.rights_unmatched:
        print("    no unique work:", u)
    print(f"  links: {dict(r4.links)}; sha256: {sha_check.summary(r4.sha_rows)}")
    print(f"gate: {sum(1 for r in rows if GH_ANY.search((stage / r['payload']).read_text(encoding='utf8')))} release-4 "
          f"payloads and {len(r4.github_left)} current versions after release 4 name the Museum's GitHub repository")
    for e in errors[:25]:
        print("  ERR", e)
    for f in r4.failures[:40]:
        print("  FAIL", f)
    print(f"failures: {len(r4.failures)}")
    if errors or full_errors or r4.failures:
        print(f"{out} is unchanged; this build is in {stage}")
        sys.exit(1)
    # 14: swap the passing build in: out -> .old, stage -> out, then delete .old
    old = out.with_name(out.name + ".old")
    if old.exists():
        shutil.rmtree(old)
    if out.exists():
        out.rename(old)
    try:
        stage.rename(out)
    except OSError:
        if old.exists():
            old.rename(out)          # put the previous build back
        raise
    if old.exists():
        shutil.rmtree(old)
    sys.exit(0)


if __name__ == "__main__":
    main()
