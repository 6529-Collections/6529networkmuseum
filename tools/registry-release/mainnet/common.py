"""Shared helpers for the mainnet release tools: hashing, CIDs, ABI encoding, a JSON-RPC client and the settings
file. Reads no key and sends nothing.

The settings file (mainnet.json) names the chain, the owner Safe, the publisher address, the salt, the folders and
the toolkit. Every tool takes it with --config; see README.md."""
from __future__ import annotations

import base64
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

from Crypto.Hash import keccak
from eth_abi import decode, encode

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402

CREATE2_DEPLOYER = "0x4e59b44847b379578588920cA78FbF26c0B4956C"
CREATE2_DEPLOYER_CODEHASH = "0x2fa86add0aed31f33a762c9d88e807c475bd51d0f52bd0955754b2608f7e4989"
# The MultiSendCallOnly Safe{Wallet} batches through for each Safe version: the one of the Safe's own version
# (safe-wallet-monorepo, _tryDeploymentVersions), at its canonical address and code hash in safe-deployments.
MULTI_SEND_BY_VERSION = {
    "1.5.0": ("0xA83c336B20401Af773B6219BA5027174338D1836", "0xcdbdcec38d2f1c7d961b0029ff8416b7e86e9974d6f0e9c9580c7d17fcfb6663"),
    "1.4.1": ("0x9641d764fc13c8B624c04430C7356C1C7C8102e2", "0xecd5bd14a08c5d2122379900b2f272bdf107a7e92423c10dd5fe3254386c9939"),
    "1.3.0": ("0x40A2aCCbd92BCA938b02010E17A5b8929b49130D", "0xa9865ac2d9c7a1591619b188c4d88167b50df6cc0c5327fcbd1c8c75f7c066ad"),
}
# The canonical Safe and SafeL2 singletons of each version on mainnet, with their code hashes (safe-deployments,
# src/assets/v<version>/safe.json and safe_l2.json; gnosis_safe*.json for 1.3.0). A Safe proxy keeps its singleton
# in storage slot 0.
SAFE_SINGLETONS = {
    "1.5.0": {"0xFf51A5898e281Db6DfC7855790607438dF2ca44b": "0xdda019cbd7c867a533a2a86e5c53434fdc50b13122b5a5ddb4a8df61b31c20f2",
              "0xEdd160fEBBD92E350D4D398fb636302fccd67C7e": "0x180193227186ccb85316c94db1f0d156ed932b14712cfaac78901899178572dc"},
    "1.4.1": {"0x41675C099F32341bf84BFc5382aF534df5C7461a": "0x1fe2df852ba3299d6534ef416eefa406e56ced995bca886ab7a553e6d0c5e1c4",
              "0x29fcB43b46531BcA003ddC8FCB67FFE91900C762": "0xb1f926978a0f44a2c0ec8fe822418ae969bd8c3f18d61e5103100339894f81ff"},
    "1.3.0": {"0xd9Db270c1B5E3Bd161E8c8503c55cEABeE709552": "0xbba688fbdb21ad2bb58bc320638b43d94e7d100f6f3ebaab0a4e4de6304b1c2e",
              "0x69f4D1788e39c87893C980c06EdF4b7f686e2938": "0xbba688fbdb21ad2bb58bc320638b43d94e7d100f6f3ebaab0a4e4de6304b1c2e",
              "0x3E5c63644E683549055b9Be8653de26E0B4CD36E": "0x21842597390c4c6e3c1239e434a682b054bd9548eee5e9b1d6a4482731023c0f",
              "0xfb1bffC9d739B8D520DaF37dF666da4C687191EA": "0x21842597390c4c6e3c1239e434a682b054bd9548eee5e9b1d6a4482731023c0f"},
}
JCS_ID = bytes.fromhex("886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044")  # keccak256("RFC8785_JCS")
TX_GAS_CAP = 1 << 24          # EIP-7825, mainnet since Fusaka
HASHREF = "(uint16,bytes32,bytes32)"
RECORD = f"(bytes32,bytes32,bytes32,{HASHREF},uint64,bytes,bytes32,string,uint32)"
RELEASE_INPUT = f"(bytes,{HASHREF},bytes,bytes32,bytes20,string)"
# IProvenanceRegistry.Release of v1.0.0: releaseId, isSealed, openedAt, sealedAt, firstSequence, recordCount,
# openedBy, sealedBy, manifestCid, manifestHash, rootCid, arweaveId, sourceCommit, label
RELEASE_T = f"(uint32,bool,uint40,uint40,uint32,uint32,address,address,bytes,{HASHREF},bytes,bytes32,bytes20,string)"
SEPOLIA_REGISTRY = "eip155:11155111:0xd21b24ae64d82685b0752db11fe6af473999a55c"   # the predecessor
# With lineage "fresh", what release 1 writes itself names no Sepolia: the payloads, the labels, the manifest, the
# file index's own text, plan.json and the Safe batch (scan_published). That excludes the word, its chain ID in decimal
# or hex, the Museum's three Sepolia registries (records 0xee91c45a…, then the catalog's 0x10e1c00d… and 0xd21b24ae…),
# and the Sepolia test Safe. A chain ID counts only where no hex digit touches it, so the hex of a digest cannot match.
# The files the index lists are the Museum's own, as they are at their commits; scan_under_root reports on them.
TESTNET = re.compile(r"sepolia|(?<![0-9a-f])11155111(?![0-9a-f])|(?<![0-9a-f])0xaa36a7(?![0-9a-f])|"
                     r"ee91c45a1893fbb45ce8eea170ef05d8d85bb850|10e1c00d13c9281d9aed0c8581c41fea95c2bc03|"
                     r"d21b24ae64d82685b0752db11fe6af473999a55c|87bd1be4fbdef9251c318b4870542217aa2adb68", re.I)
# What release 1 writes itself names the Museum's repository by IPFS CID, never by a GitHub address.
GH_ANY = re.compile(r"github(?:usercontent)?\.com/(?:repos/)?6529-Collections/6529networkmuseum", re.I)
# The toolkit release 1 is built and checked with, as the fork rehearsal on the tools' commit ran it (README.md,
# "The toolkit pin"): its tag and commit, the hash of its dist/ (toolkit_info), and the digest of the 21 registration
# calls its bootstrap.py prints for profile V1.3. Another toolkit needs a new rehearsal and a change here.
TOOLKIT_PIN = {"tag": "v0.7.3", "commit": "8a12a3cebc0807471a1e480d3f5e487f1a374791",
               "distSha256": "9b5c45a15d266f5a6c1af2cb893bf81274c6b1a0d7381c85361aecdbefc98401",
               "registrationsDigest": "0xc6d241e19e6151736727a3622789e3ea08e13f67affe3f65d37b59dedd5c9e12"}


def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def hx(b: bytes) -> str:
    return "0x" + b.hex()


def unhex(s: str) -> bytes:
    return bytes.fromhex(s[2:] if s.startswith("0x") else s)


def sel(sig: str) -> bytes:
    return k256(sig.encode())[:4]


def call_data(sig: str, types: list[str], values: list) -> str:
    return hx(sel(sig) + encode(types, values))


def raw_cid(b: bytes) -> bytes:
    return unixfs.raw_cid(b)


def cid_text(cid: bytes) -> str:
    return unixfs.cid_text(cid)


def cid_bytes(text: str) -> bytes:
    if not text.startswith("b"):
        raise ValueError(f"{text}: not a base32 CIDv1")
    s = text[1:].upper()
    return base64.b32decode(s + "=" * (-len(s) % 8))


def checksum(addr: str) -> str:
    a = addr.lower().removeprefix("0x")
    h = k256(a.encode()).hex()
    return "0x" + "".join(c.upper() if c.isalpha() and int(h[i], 16) >= 8 else c for i, c in enumerate(a))


def subject_id(ns: str, record_type: str, local_id: str) -> str:
    """profile docs/subject-ids.md, derivation v1."""
    return hx(k256(f"{ns}.subject.{record_type.lower()}.v1:{local_id}".encode()))


def predict(owner: str, salt: str, creation_code: bytes) -> tuple[str, bytes]:
    """(address, init code hash) of a registry deployed through the CREATE2 deployer."""
    init_hash = k256(creation_code + encode(["address"], [owner]))
    a = k256(b"\xff" + unhex(CREATE2_DEPLOYER) + unhex(salt) + init_hash)[12:]
    return checksum(hx(a)), init_hash


def need(ok, msg: str):
    if not ok:
        sys.exit(f"STOP: {msg}")


def load_json(p) -> dict:
    return json.loads(pathlib.Path(p).read_text(encoding="utf8"))


def write_json(p, value, indent=1):
    pathlib.Path(p).write_text(json.dumps(value, indent=indent, ensure_ascii=False) + "\n", encoding="utf8")


# A hex run of 7 bytes or more: the shortest text TESTNET or GH_ANY matches is 7 characters ("sepolia").
HEX_RUN = re.compile(r"0x((?:[0-9a-fA-F]{2}){7,})")
PERCENT = re.compile(r"%[0-9a-fA-F]{2}")


# Characters that show nothing or only steer how text is shown: soft hyphen, combining grapheme joiner, Arabic
# letter mark, Mongolian vowel separator, zero-width space, joiners and marks, bidi embeddings and overrides, word
# joiner and invisible operators, bidi isolates, variation selectors, and the byte order mark.
INVISIBLE = re.compile("[\u00ad\u034f\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufe00-\ufe0f"
                       "\ufeff\U000e0100-\U000e01ef]")


def text_views(text: str) -> list[str]:
    """The readings of text the scans match: as it is, as JSON with every \\u escape decoded when it parses, and each
    0x hex run as bytes read as Latin-1 and as UTF-8, so a string ABI-encoded in call data is read too. Each also
    NFKC-folded without invisible characters (so full-width letters and zero-width joins read as plain text), and
    percent-decoded, and the percent-decoded reading folded again. NFKC does not fold letters of other scripts that
    look Latin."""
    def fold(v: str) -> str:
        return v if v.isascii() else INVISIBLE.sub("", unicodedata.normalize("NFKC", v))
    views = [text]
    try:
        views.append(json.dumps(json.loads(text), ensure_ascii=False))
    except ValueError:
        pass
    for m in HEX_RUN.finditer(text):
        b = bytes.fromhex(m.group(1))
        views.append(b.decode("latin-1"))
        if (u := b.decode("utf-8", errors="replace")) != views[-1]:
            views.append(u)   # UTF-8 text in hex: a zero-width space or a full-width letter is folded as text
    out = []
    for v in views:
        out.append(v)
        folded = fold(v)
        if folded != v:
            out.append(folded)
        if PERCENT.search(folded) and (u := urllib.parse.unquote(folded)) != folded:
            out.append(u)
            if (uf := fold(u)) != u:
                out.append(uf)
    return out


def names_in(text: str) -> dict:
    """What text names in any of its readings: the first Sepolia match (or None), and whether it names the Museum
    repository on GitHub."""
    sep, gh = None, False
    for v in text_views(text):
        m = TESTNET.search(v)
        sep = sep or (m.group(0) if m else None)
        gh = gh or bool(GH_ANY.search(v))
    return {"sepolia": sep, "github": gh}


def published_problem(text: str, fresh: bool = True) -> str | None:
    """Why text cannot go out in release 1: it names Sepolia (lineage fresh only) or the Museum repo on GitHub, in
    any reading text_views gives."""
    n = names_in(text)
    if fresh and n["sepolia"]:
        return f"names Sepolia ({n['sepolia']})"
    if n["github"]:
        return "names the Museum repository on GitHub"
    return None


TEST_WORD = re.compile(r"\btest\w*", re.I)


def scan_published(work: pathlib.Path, fresh: bool = True, plan_bytes: bytes | None = None) -> dict:
    """published_problem over what release 1 writes itself: each payload, each record label (on chain in its publish
    call), the manifest, plan.json (the release label and every call's data), the file index's own text and the Safe
    batch. The files the index lists are not read here (scan_under_root reports on them), nor are the texts the
    payloads cite by CID. Words that start with "test" are counted for a reader to check, and stop nothing.
    plan_bytes, when given, is the caller's read of plan.json, and the scan reads that in place of the file."""
    build, plan = work / "build", work / "plan"
    recs = load_json(build / "records.json")["records"]
    items = [(f"payload {r['local_id']}", (build / r["payload"]).read_bytes().decode("utf8")) for r in recs]
    items += [(f"label of {r['local_id']}", r["label"]) for r in recs]
    missing = []
    for name, p in (("manifest.json", plan / "manifest.json"), ("plan.json", plan / "plan.json"),
                    ("the file index", build / "file-index.local.json"), ("safe-tx-builder.json", work / "safe-tx-builder.json")):
        if name == "plan.json" and plan_bytes is not None:
            b = plan_bytes
        elif p.exists():
            b = p.read_bytes()
        else:
            missing.append(name)
            continue
        items.append((name, b.decode("utf8")))
    hits = [{"item": name, "problem": prob} for name, text in items if (prob := published_problem(text, fresh))]
    words = collections.Counter(m.group(0).lower() for _, text in items for m in TEST_WORD.finditer(text))
    return {"items": len(items), "payloads": len(recs), "labels": len(recs), "missing": missing, "hits": hits,
            "testWords": dict(words.most_common())}


def git_objects(repo: str, names: list[str]) -> list[bytes | None]:
    """The contents of each git object name (a blob id or <commit>:<path>) in the clone repo, None for one it lacks."""
    if not names:
        return []
    r = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="".join(n + "\n" for n in names).encode(),
                       capture_output=True)
    need(r.returncode == 0, f"git cat-file in {repo} failed: {r.stderr.decode(errors='replace')[-300:]}")
    b, i, out = r.stdout, 0, []
    for _ in names:
        j = b.index(b"\n", i)
        head = b[i:j].split()
        if len(head) == 3 and head[1] in (b"blob", b"tree", b"commit", b"tag") and head[2].isdigit():
            size = int(head[2])
            out.append(b[j + 1:j + 1 + size])
            i = j + 1 + size + 1
        else:  # "<name> missing" or "<name> ambiguous"
            out.append(None)
            i = j + 1
    return out


def scan_under_root(cfg: "Config") -> dict:
    """A report that stops nothing: which files the file index lists name Sepolia or the Museum repository on GitHub.
    They are the Museum's own files, published under release 1's root as they are at their commits; scan_published
    reads only the index's own text. Each file's bytes come from where gateway_mainnet.mjs reads them (filesBuild's
    files.json, the Museum clone, filesBuild/extra), and a file counts as read only when they have the index entry's
    size and sha256."""
    index = load_json(cfg.work / "build" / "file-index.local.json")["files"]
    out = {"files": len(index), "read": 0, "unread": [], "sepolia": [], "github": []}
    if not cfg.files_build:
        out["unread"] = sorted(index)
        out["note"] = "mainnet.json names no filesBuild or overlayBuild: no file was read"
        return out
    files = load_json(cfg.files_build / "files.json")
    meta = load_json(cfg.files_build / "records.json")
    git_paths, names, local = [], [], {}
    for path in sorted(index):
        f = files.get(path)
        if f is None:
            out["unread"].append(path)
        elif f.get("git_blob"):
            git_paths.append(path)
            names.append(f["git_blob"])
        elif f.get("origin") in ("museum", "museum-media"):
            git_paths.append(path)
            names.append(f"{f.get('commit') or meta['museumCommit']}:{f.get('repo_path') or path}")
        else:
            local[path] = cfg.files_build / "extra" / path
    got = dict(zip(git_paths, git_objects(cfg.museum_repo or meta["museumRepo"], names)))
    for path, x in local.items():
        got[path] = x.read_bytes() if x.is_file() else None
    for path in sorted(got):
        b, e = got[path], index[path]
        if b is not None and path.endswith(".md") and not files[path].get("git_blob"):
            b = b.replace(b"\r\n", b"\n")   # as the gateway serves a Markdown file
        if b is None or len(b) != e["bytes"] or hashlib.sha256(b).hexdigest() != e["sha256"]:
            out["unread"].append(path)
            continue
        out["read"] += 1
        try:
            n = names_in(b.decode("utf8"))
        except UnicodeDecodeError:   # not text: its bytes as they are
            t = b.decode("latin-1")
            m = TESTNET.search(t)
            n = {"sepolia": m.group(0) if m else None, "github": bool(GH_ANY.search(t))}
        if n["sepolia"]:
            out["sepolia"].append({"path": path, "cid": e["cid"], "match": n["sepolia"]})
        if n["github"]:
            out["github"].append(path)
    out["unread"].sort()
    return out


def raw_cid_names(cid: str, sha256_hex: str) -> bool:
    """True when cid is a raw CIDv1 (sha2-256) whose digest is sha256_hex."""
    try:
        b = cid_bytes(cid)
    except ValueError:
        return False
    return b[:4] == bytes([0x01, 0x55, 0x12, 0x20]) and b[4:].hex() == sha256_hex.lower().removeprefix("0x")


def toolkit_info(toolkit: pathlib.Path) -> dict:
    """The toolkit checkout as it is: HEAD, the tags at HEAD, a clean tree, a hash of dist/ (path and sha256 of every
    file, in path order), which git does not track, and the sha256 of the pnpm lock file in the tree and of the one
    pnpm wrote into node_modules when it installed (node_modules/.pnpm/lock.yaml)."""
    def git(*a) -> str | None:
        """git's output, or None when git fails: a failed `git status` must not read as a clean tree."""
        r = subprocess.run(["git", "-C", str(toolkit), *a], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None
    dist = toolkit / "dist"
    files = sorted(p for p in dist.rglob("*") if p.is_file()) if dist.is_dir() else []
    h = hashlib.sha256()
    for p in files:
        h.update(p.relative_to(dist).as_posix().encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    def sha(p: pathlib.Path):
        return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    return {"commit": git("rev-parse", "HEAD"), "tags": sorted((git("tag", "--points-at", "HEAD") or "").split()),
            "clean": git("status", "--porcelain") == "", "distFiles": len(files), "distSha256": h.hexdigest(),
            "pnpmLockSha256": sha(toolkit / "pnpm-lock.yaml"),
            "installedLockSha256": sha(toolkit / "node_modules" / ".pnpm" / "lock.yaml")}


def toolkit_check(cfg: "Config") -> dict:
    """The toolkit as TOOLKIT_PIN pins it, which mainnet.json's toolkitTag and toolkitDistSha256 must name: HEAD at the
    pinned commit, which the tag names, a clean tree, dist/ with the pinned hash, and node_modules installed from the
    tree's pnpm lock file. It builds the payload checks, the token index, the 21 registrations and verify-release."""
    pin = TOOLKIT_PIN
    need((cfg.toolkit_tag, cfg.toolkit_dist) == (pin["tag"], pin["distSha256"]),
         f"mainnet.json's toolkitTag and toolkitDistSha256 are {cfg.toolkit_tag or 'missing'} and "
         f"{cfg.toolkit_dist or 'missing'}; the pin committed in common.TOOLKIT_PIN is {pin['tag']} and {pin['distSha256']}")
    t = toolkit_info(cfg.toolkit)
    tagc = subprocess.run(["git", "-C", str(cfg.toolkit), "rev-parse", f"{pin['tag']}^{{commit}}"],
                          capture_output=True, text=True).stdout.strip()
    need(t["commit"] and t["commit"] == tagc == pin["commit"],
         f"the toolkit is at {t['commit'] or 'no commit'} and its tag {pin['tag']} names {tagc or 'nothing'}; the pin is "
         f"{pin['commit']}")
    need(t["clean"], f"the toolkit checkout {cfg.toolkit} has changes")
    need(t["distSha256"] == pin["distSha256"], f"the toolkit's dist/ hashes to {t['distSha256']}, not the pinned "
                                               f"{pin['distSha256']}")
    need(t["installedLockSha256"] and t["installedLockSha256"] == t["pnpmLockSha256"],
         "the toolkit's node_modules was not installed from its pnpm-lock.yaml: run pnpm install --frozen-lockfile")
    return {"tag": pin["tag"], "commit": t["commit"], "distSha256": t["distSha256"]}


def scan_summary(fresh: bool) -> str:
    """What a clean scan of the published files shows, for the lineage: only lineage fresh is scanned for Sepolia."""
    return ("none names Sepolia or the repository on GitHub" if fresh else
            "none names the repository on GitHub (lineage migration: the scan does not look for Sepolia)")


def build_problems(cfg: "Config", work: pathlib.Path, prep: dict | None = None,
                   plan_bytes: bytes | None = None) -> list[str]:
    """Where build/records.json, plan/plan.json, mainnet.json and prepare.json (when given) disagree on the registry,
    the lineage, the deploy day or the toolkit, where plan/manifest.json or build/file-index.local.json is not the
    file plan.json names by its SHA-256, and where a payload in the build does not give the CID plan.json names for
    its record. plan_bytes, when given, is the caller's read of plan.json, and every check here uses it in place of
    the file."""
    out = []
    recs = load_json(work / "build" / "records.json")
    if plan_bytes is None:
        plan_bytes = (work / "plan" / "plan.json").read_bytes()
    plan = json.loads(plan_bytes.decode("utf8"))
    day = f"{cfg.deploy_day}T00:00:00Z"
    want = {"registry": cfg.caip_registry, "lineage": cfg.lineage, "declarationAt": day}
    for name, d in (("build/records.json", recs), ("plan/plan.json", plan)):
        for k, v in want.items():
            if d.get(k) != v:
                out.append(f"{name} has {k} {d.get(k)!r}; mainnet.json gives {v!r}")
    for k in ("commit", "distSha256"):
        if (recs.get("toolkit") or {}).get(k) != (plan.get("toolkit") or {}).get(k):
            out.append(f"build/records.json and plan/plan.json were made with another toolkit {k}")
    for name, d in (("build/records.json", recs), ("plan/plan.json", plan)):
        if (d.get("toolkit") or {}).get("clean") is not True:
            out.append(f"{name} was made from a toolkit checkout with changes")
    # The manifest and the file index the scans read and the pins upload are the ones plan.json names.
    for name, f, key in (("plan/manifest.json", work / "plan" / "manifest.json", "manifestSha256"),
                         ("build/file-index.local.json", work / "build" / "file-index.local.json", "rootSha256")):
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != plan.get(key):
            out.append(f"{name} is not the file plan/plan.json names ({key})")
    # Each payload the build holds is the one plan.json names: its raw CID is the record's CID in the plan.
    planned = {r.get("path"): r.get("cid") for r in plan.get("records") or []}
    if sorted(planned) != sorted(r.get("local_id") for r in recs.get("records") or []):
        out.append("build/records.json and plan/plan.json list other records")
    for r in recs.get("records") or []:
        f = work / "build" / r["payload"]
        if not f.is_file() or hx(raw_cid(f.read_bytes())) != planned.get(r["local_id"]):
            out.append(f"{r['local_id']}: build/{r['payload']} is not the payload plan/plan.json names")
    if prep is not None:
        for k in ("lineage", "deployDay"):
            if prep.get(k) != (cfg.lineage if k == "lineage" else cfg.deploy_day):
                out.append(f"prepare.json has {k} {prep.get(k)!r}; mainnet.json gives another")
        for k in ("commit", "distSha256"):
            if (prep.get("toolkit") or {}).get(k) != (plan.get("toolkit") or {}).get(k):
                out.append(f"prepare.json and plan/plan.json name another toolkit {k}")
        if prep.get("planSha256") != hashlib.sha256(plan_bytes).hexdigest():
            out.append("plan/plan.json is not the plan prepare.json was made from")
    return out


class Config:
    """mainnet.json, with every path made absolute against the file's folder."""

    def __init__(self, path: str):
        self.path = pathlib.Path(path).resolve()
        c = load_json(self.path)
        self.raw = c
        base = self.path.parent
        self.chain_id: int = c["chainId"]
        self.rpc: str = c["rpc"]
        self.owner: str = checksum(c["owner"])
        self.publisher: str = checksum(c["publisher"])
        self.salt: str = c["salt"]
        need(re.fullmatch(r"0x[0-9a-fA-F]{64}", self.salt), f"salt {self.salt}: not 32 bytes of hex")
        self.registry: str = checksum(c["registry"]) if c.get("registry") else ""
        self.deploy_day: str = c["deployDay"]
        self.work = (base / c["work"]).resolve()
        self.toolkit = (base / c["toolkit"]).resolve()
        self.toolkit_tag: str = c.get("toolkitTag", "")
        self.toolkit_dist: str = c.get("toolkitDistSha256", "")
        self.provenance = (base / c["provenanceRepo"]).resolve()
        self.state = (base / c["sepoliaState"]).resolve()
        self.overlay = (base / c["overlayBuild"]).resolve() if c.get("overlayBuild") else None
        self.file_index = (base / c["fileIndex"]).resolve()
        # The Sepolia build whose files.json, extra/ and records.json (museumRepo, museumCommit) give the bytes of
        # every file the index lists: the overlay by default.
        fb = c.get("filesBuild") or c.get("overlayBuild")
        self.files_build = (base / fb).resolve() if fb else None
        # A Museum clone holding the commits files.json names, read with git only; records.json's museumRepo if unset.
        self.museum_repo = str((base / c["museumRepo"]).resolve()) if c.get("museumRepo") else ""
        self.runtime_hash: str = c["runtimeCodeHash"]
        self.creation_hash: str = c["creationCodeHash"]
        self.max_fee_gwei: float = c.get("maxFeeGwei", 3.0)
        self.tip_gwei: float = c.get("tipGwei", 0.05)
        self.target_gas: int = c.get("targetGas", 15_000_000)
        # How release 1 relates to the Sepolia registry: "fresh" (each record initial; no predecessor named), the
        # owner's choice for release 1, or "migration" (each record moved from it, the declaration's predecessor).
        self.lineage: str = c.get("lineage", "fresh")
        need(self.lineage in ("migration", "fresh"), f"lineage {self.lineage}: migration or fresh")

    @property
    def caip_registry(self) -> str:
        return f"eip155:{self.chain_id}:{self.registry.lower()}"


class Rpc:
    """A JSON-RPC client that retries a public endpoint's rate limits and transient errors. It holds no key."""

    def __init__(self, url: str, quiet: bool = False):
        self.url = url
        self.quiet = quiet
        self._id = 0

    def raw(self, method: str, params: list):
        last = None
        for attempt in range(10):
            self._id += 1
            body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}).encode()
            req = urllib.request.Request(self.url, body, {"content-type": "application/json",
                                                          "user-agent": "6529-museum-release"})
            try:
                return json.load(urllib.request.urlopen(req, timeout=120))
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code not in (408, 425, 429, 500, 502, 503, 504):
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = str(e)
            time.sleep(min(30, 2 + 3 * attempt))
        raise RuntimeError(f"{method}: the endpoint did not answer after 10 tries ({last})")

    def __call__(self, method: str, *params):
        r = self.raw(method, list(params))
        if "error" in r:
            raise RpcError(method, r["error"])
        return r["result"]

    def chain_id(self) -> int:
        return int(self("eth_chainId"), 16)

    def block(self, tag="latest") -> dict:
        return self("eth_getBlockByNumber", tag, False)

    def code(self, addr: str, block="latest") -> bytes:
        return unhex(self("eth_getCode", addr, block))

    def storage(self, addr: str, slot: int, block="latest") -> bytes:
        return unhex(self("eth_getStorageAt", addr, hex(slot), block)).rjust(32, b"\0")

    def is_anvil(self) -> bool:
        return "anvil" in self.client_version().lower()

    def balance(self, addr: str, block="latest") -> int:
        return int(self("eth_getBalance", addr, block), 16)

    def nonce(self, addr: str, block="latest") -> int:
        return int(self("eth_getTransactionCount", addr, block), 16)

    def call(self, to: str, data: str, frm: str | None = None, block="latest") -> bytes:
        tx = {"to": to, "data": data}
        if frm:
            tx["from"] = frm
        return unhex(self("eth_call", tx, block))

    def estimate(self, frm: str, to: str, data: str, block="latest") -> int:
        return int(self("eth_estimateGas", {"from": frm, "to": to, "data": data}, block), 16)

    def receipt(self, txh: str) -> dict | None:
        return self("eth_getTransactionReceipt", txh)

    def client_version(self) -> str:
        try:
            return self("web3_clientVersion")
        except RpcError:
            return ""


class RpcError(Exception):
    def __init__(self, method, err):
        self.method, self.err = method, err
        super().__init__(f"{method}: {err.get('message')} {err.get('data', '')}")

    @property
    def data(self) -> str:
        d = self.err.get("data")
        if isinstance(d, dict):
            d = d.get("data")
        return d if isinstance(d, str) else ""


# The registry's custom errors that a release can meet, by selector, for messages a person can read.
ERRORS = {sel(s).hex(): s for s in [
    "NotOwner(address)", "NotPublisher(address)", "RegistryFrozen()", "ReleaseStillOpen(uint32)",
    "ReleaseNotOpen(uint32,uint32)", "RecordCountMismatch(uint32,uint32)", "EmptyBatch()", "InvalidLiteral(string)",
    "SchemaAlreadyRegistered(bytes32)", "RecordTypeAlreadyRegistered(bytes32)",
    "CanonicalizationAlreadyRegistered(bytes32)", "UnknownSchema(bytes32)", "UnknownRecordType(bytes32)",
    "UnknownCanonicalization(bytes32)", "InvalidHash(uint16,bytes32)", "InvalidCid(bytes)", "NoStorageLocation()",
    "LabelTooLong(uint256)", "InvalidSubject()", "InvalidEffectiveAt(uint64)",
    "RecordTypeMismatch(bytes32,bytes32,bytes32)", "VersionMismatch(bytes32,uint32,uint32)",
    "UnchangedRecord(bytes32)", "UnknownSubject(bytes32)", "PublisherUnchanged(address,bool)", "InvalidAddress(address)",
]}


def explain_revert(data: str) -> str:
    if not data or len(data) < 10:
        return "reverted without a reason"
    s = ERRORS.get(data[2:10])
    return f"{s} {data[10:][:256]}" if s else f"reverted with {data[:138]}"


# Registry reads.
def r_uint(rpc: Rpc, reg: str, sig: str, block="latest") -> int:
    return decode(["uint256"], rpc.call(reg, hx(sel(sig)), block=block))[0]


def r_owner(rpc: Rpc, reg: str, block="latest") -> str:
    return checksum(decode(["address"], rpc.call(reg, hx(sel("owner()")), block=block))[0])


def r_is_publisher(rpc: Rpc, reg: str, who: str, block="latest") -> bool:
    return decode(["bool"], rpc.call(reg, call_data("isPublisher(address)", ["address"], [who]), block=block))[0]


def r_release(rpc: Rpc, reg: str, release_id: int, block="latest"):
    return decode([RELEASE_T], rpc.call(reg, call_data("getRelease(uint32)", ["uint32"], [release_id]), block=block))[0]


def r_subjects(rpc: Rpc, reg: str, block="latest") -> list[str]:
    """Every subject ID the registry holds, in the order they were first published."""
    n = r_uint(rpc, reg, "subjectCount()", block)
    out = []
    while len(out) < n:
        page = decode(["bytes32[]"], rpc.call(reg, call_data("subjects(uint256,uint256)", ["uint256", "uint256"],
                                                             [len(out), 500]), block=block))[0]
        if not page:
            break
        out += [hx(x) for x in page]
    return out


def r_listed(rpc: Rpc, reg: str, count_sig: str, at_sig: str, block="latest") -> list[str]:
    n = r_uint(rpc, reg, count_sig, block)
    return [hx(decode(["bytes32"], rpc.call(reg, call_data(at_sig, ["uint256"], [i]), block=block))[0])
            for i in range(n)]
