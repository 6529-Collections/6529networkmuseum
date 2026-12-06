"""Release 6 of the 6529 Network Museum catalog on the beta.3 Sepolia registry
0xD21b24aE64D82685B0752db11Fe6af473999A55C, from one Museum commit. Sends nothing, pins nothing, signs nothing.

    python build_rel6.py [--b3 b3] [--out build] [--reasons FILE]

(Release 6 copy, S/museum-b3r6: release 5's build_rel5.py with release 5 added to the baseline. The name is not
build_r4.py, which is beta.1's release-4 builder this build runs first.)

A copy of release 2's build_r2.py (S/museum-b3r2) by way of release 3's build_r3.py and release 4's build_rel4.py, with every builder change kept (they are in this
folder's build_r4.py, build_v12.py and build_b3.py). Input: build_b3.py's output for the Museum commit (--b3,
default b3/): the whole catalog at that commit, built with every fix and gate of build_r4.py, as version 1 on the
beta.3 registry. The baseline is the registry's current catalog after releases 1 to 5: each subject's newest
version, read from the chain by ../museum-b3r6-chain/beta3_state.mjs (beta3-state.json), which checks every version
against the payloads of releases 1 to 5 (S/museum-b3/build, S/museum-b3r2/build, S/museum-b3r3/build, S/museum-b3r4/build, S/museum-b3r5/build) byte for byte. Each subject
of the build is compared with its current version:

- a subject the registry does not hold gets version 1, reason `initial` (the build's);
- a subject whose payload differs from its current version, `revision` aside, gets the next version with the
  build's payload and a new revision (profile/docs/core.md): reason `correction` where the change fixes an error,
  with `corrects` pinning the version it corrects (registry, subject, version, digest), else `update`; the summary
  says what changed. effective_at is never before the current version's: a version the build dates earlier takes
  the Museum commit's time, or the current version's if that is later (an observation, whose effective_at is its
  observed_to, fails instead);
- a subject whose on-chain label at the commit differs from the one the registry holds (a decision taking its
  Museum title) gets the next version too, since the registry keeps a version's label and has no call to change
  it; its summary says the statement is otherwise unchanged;
- an unchanged subject is not republished. "Unchanged" ignores `revision` and the stamp the builder puts on a
  record it dates at the Museum commit: effective_at equal to the commit's time where the current version has the
  time of the commit its release was built from, and ext.6529networkmuseum.commit equal to the commit where the
  current version has its release's commit (release 1: fd33769f, release 2: 4c7ea4f7, release 3: b00e91d8, release 4: d5123a49, release 5: 100bed74);
- a record reference {registry, subject, version, digest} to this registry that pins a subject's current version
  names the version current after release 6 (revision.corrects excepted, which pins the corrected version); a
  subject whose pin moves gets a new version too;
- the second-review observation 6529NM-REVIEW-<commit> is new only when its result differs from the newest one
  the registry holds; earlier ones stay as published, like any commit-specific observation;
- a subject the registry holds that the build no longer gives fails the build (REVIEW observations excepted).

`correction` is given when the build withdraws the subject, when a correction decision new or changed at this
commit (kind `correction`) names the subject in `about` with role `corrects` or `amends`, or when --reasons says
so. --reasons is a JSON object
{local_id: {"reason": "update" | "correction", "note": "...", "summary": "..."}} for the person preparing the
release; a note goes before the generated summary, and a summary replaces it. A key "re:<pattern>" applies to every
republished subject whose local_id the pattern matches whole (a subject's own key comes first); each key must match
at least one republished subject.

Gates (exit 1 on any failure): the registry holds releases 1 to 5 exactly (beta3-state.json); every release-6 payload
passes the profile checker of toolkit v0.5.5 under its V1.2 envelope (version, effectiveAt, contentHash); reason
rules (version 1 initial; later update or correction, a correction pinning the previous version); effective_at at or
after every earlier version's and within (0, 2^40); record type and kind unchanged; no GitHub address of the Museum
repository in any payload; the predecessor's address only in the declaration's `predecessor`; every subject
reference resolves in the catalog after release 6 and no active record names a non-active subject; every pinned
reference to this registry names its target's current version (revision.corrects aside); labels within 256 bytes;
and the catalog after release 6 equals the build at the commit, subject by subject (everything but `revision`; for
an unchanged subject also the commit stamp; for a republished one also a raised effective_at, listed).

Writes under --out: payloads/ (release 6's payloads), records.json (release 6's rows, sequence order), changes.json
(each changed subject: why, the changed fields, the summary), current-after.json (the catalog after release 6, for
sha_check.py), rel6-gates.json, and copies of the build's files.json, folders.json, extra/ and index-additions.json for
release 6's file index (the whole catalog's files, as each earlier release named)."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
sys.path.insert(0, str(HERE))
import build_r4 as B  # noqa: E402  (helpers: subject IDs, Keccak-256, RFC 8785, flatten, refs_in)

NEW = "eip155:11155111:0xd21b24ae64d82685b0752db11fe6af473999a55c"
OLD_HEX = "10e1c00d13c9281d9aed0c8581c41fea95c2bc03"
R1_BUILD = S / "museum-b3" / "build"
R1_COMMIT = "fd33769fcba051c42bc8bbd54112de08b257f08b"
# the releases the registry holds: their build folders (read only) and the Museum commits they were built from
RELEASES = {1: (R1_BUILD, R1_COMMIT), 2: (S / "museum-b3r2" / "build", "4c7ea4f7d952db8f30aa3419003f029aef22844a"),
            3: (S / "museum-b3r3" / "build", "b00e91d83c6ccd78259ff5bcf909799c999c5347"),
            4: (S / "museum-b3r4" / "build", "d5123a495eb28e9b8d9221ad5e929e32cd557181"),
            5: (S / "museum-b3r5" / "build", "100bed74c3adcfca4893ee8a7cab07a2c6166970")}
STATE = S / "museum-b3r6-chain" / "beta3-state.json"
NS = "6529networkmuseum"
RELEASE = 6
MAX_LABEL = 256
NOT_ACTIVE = {"superseded", "withdrawn"}
REVIEW = "6529NM-REVIEW-"
MISSING = object()


def jcs(p) -> bytes:
    return B.rfc8785.dumps(p)


def keccak(b: bytes) -> str:
    return B.hx(B.k256(b))


def iso(ts: int) -> str:
    return B.time.strftime("%Y-%m-%dT%H:%M:%SZ", B.time.gmtime(ts))


def commit_time(repo, commit) -> str:
    return iso(int(subprocess.run(["git", "-C", repo, "show", "-s", "--format=%ct", commit], capture_output=True,
                                  text=True, check=True).stdout.strip()))


def strip_rev(p: dict) -> dict:
    q = copy.deepcopy(p)
    q.pop("revision", None)
    return q


def pins(o, path=""):
    """(path, ref) for each pinned record reference to this registry, revision.corrects excepted."""
    if isinstance(o, dict):
        if o.get("registry") == NEW and "subject" in o and "version" in o:
            if path != "revision.corrects":
                yield path, o
            return
        for k, v in o.items():
            yield from pins(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from pins(v, f"{path}[{i}]")


def set_at(o, path, value):
    """Replaces the object at a flatten() path."""
    parts = re.findall(r"[^.\[\]]+|\[\d+\]", path)
    for part in parts[:-1]:
        o = o[int(part[1:-1])] if part.startswith("[") else o[part]
    last = parts[-1]
    if last.startswith("["):
        o[int(last[1:-1])] = value
    else:
        o[last] = value


def short(v, n=90) -> str:
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[: n - 1] + "…"


AAT_LABELS = {k: v.get("label") for k, v in json.loads((HERE / "aat_terms.json").read_text(encoding="utf8"))["terms"].items()}
AAT_LABELS.update({"300046300": "photographs", "300025687": "photographers", "300025103": "artists (visual artists)"})


def term_name(t: str) -> str:
    if not t.startswith(B.AAT):
        return t
    n = t.rsplit("/", 1)[1]
    return f"{AAT_LABELS[n]} (AAT {n})" if AAT_LABELS.get(n) else f"AAT {n}"


def describe(lid, old, new, real, files_by_cid, commit, repins, repin_paths) -> list[str]:
    """One sentence per kind of change, from the leaves that differ (revision and stamps aside)."""
    fo, fn = B.flatten(strip_rev(old)), B.flatten(strip_rev(new))
    text, owned = [], set()
    if old["status"] != new["status"]:
        sb = (new.get("superseded_by") or {}).get("local_id")
        text.append(f"Status {old['status']} to {new['status']}" + (f", superseded by {sb}" if sb else "") + ".")
        owned |= {k for k in real if k == "status" or k.startswith("superseded_by")}
    if new["record_type"] == "PRV_DOCUMENT" and any(k.startswith("body.content.") for k in real):
        c = new["body"].get("content") or {}
        size = f"{c['bytes']:,} bytes" if isinstance(c.get("bytes"), int) else "size not given"
        text.append(f"The Museum revised the text: content {c.get('cid')} ({size}) in place of "
                    f"{(old['body'].get('content') or {}).get('cid')}.")
        owned |= {k for k in real if k.startswith("body.content.")}
    for field in ("title", "name", "label", "display_title"):
        ks = [k for k in real if k.startswith(f"body.{field}.") or k == f"body.{field}"]
        if ks:
            now = (new.get("body") or {}).get(field)
            was = (old.get("body") or {}).get(field)
            en = lambda v: (v.get("en") if isinstance(v, dict) else v)  # noqa: E731
            text.append(f"{field.replace('_', ' ').capitalize()} now “{short(en(now))}” (was “{short(en(was))}”).")
            owned |= set(ks)
    term_keys = [k for k in real if re.search(r"(classified_as|materials|techniques|role_classified_as)(\[\d+\])?$", k)]
    if term_keys:
        def terms(p):
            return {(re.sub(r"\[\d+\]$", "", k), v) for k, v in B.flatten(strip_rev(p)).items()
                    if re.search(r"(classified_as|materials|techniques|role_classified_as)\[\d+\]$", k)}
        a, b = terms(old), terms(new)
        add, rem = sorted({t for _, t in b - a}), sorted({t for _, t in a - b})
        bits = ([f"adds {', '.join(term_name(t) for t in add)}"] if add else []) + \
               ([f"removes {', '.join(term_name(t) for t in rem)}"] if rem else [])
        if bits:
            text.append("Terms: " + "; ".join(bits) + ".")
        owned |= set(term_keys)
    ref_keys = [k for k in real if k.endswith(".local_id") and not k.startswith("subject")]
    moved = sorted({(fo.get(k), fn.get(k)) for k in ref_keys if fo.get(k) is not None and fn.get(k) is not None})
    if moved:
        text.append("Names " + "; ".join(f"{b} in place of {a}" for a, b in moved) + ".")
        owned |= {k for k in ref_keys if fo.get(k) is not None and fn.get(k) is not None}
    if repins:
        text.append("Pins " + "; ".join(f"version {v} of {t}" for t, v in sorted(repins)) +
                    ", the version release 6 publishes.")
        owned |= {k for k in real if any(k == pp or k.startswith(pp + ".") for pp in repin_paths)}
    prose = sorted({re.sub(r"\.[a-z]{2,3}(-[A-Za-z0-9]+)*$", "", k) for k in real if k not in owned
                    and re.fullmatch(r"body\.(text|description|summary|outcome|statement|note|notes|terms|basis)(\.[a-z]{2,3}(-[A-Za-z0-9]+)*)?", k)})
    if prose:
        text.append("Revises " + ", ".join(prose) + ".")
        owned |= {k for k in real if any(k == f or k.startswith(f + ".") for f in prose)}
    review = [k for k in real if k not in owned and re.fullmatch(rf"ext\.{NS}\.(review_status|record_status|entity_status)", k)]
    if review:
        text.append("Museum review fields: " + ", ".join(f"{k.rsplit('.', 1)[1]} now “{fn.get(k)}”" for k in review) + ".")
        owned |= set(review)
    statuses = [k for k in real if k not in owned and k.endswith(".status") and k != "status"]
    for k in statuses:
        parts = [x for x in re.sub(r"\[\d+\]", "", k).split(".")[:-1] if x not in ("ext", NS, "profile", "body")]
        what = " ".join(parts[-2:]).replace("_", " ") or "status"
        text.append(f"{what[:1].upper() + what[1:]}: status now “{fn.get(k)}” (was “{fo.get(k)}”).")
        owned.add(k)
        # the fact's own notes, date and sources move with its status
        base = k[: -len(".status")]
        owned |= {x for x in real if x.startswith(base + ".")}
    rest = [k for k in real if k not in owned]
    cid_like = [k for k in rest if k.endswith((".sha256", ".bytes", ".cid")) or
                (isinstance(fn.get(k), str) and fn.get(k, "").startswith(("ipfs://", "bafk", "bafy")))]
    cites = []
    if cid_like:
        named = sorted({(e.get("repo_path") or pth, (e.get("commit") or commit)[:7])
                        for k in cid_like for c in re.findall(r"baf[a-z2-7]{50,}", str(fn.get(k)))
                        if c in files_by_cid for pth, e in [files_by_cid[c]]})
        if named:
            cites.append("Cites " + "; ".join(f"{p} by the CID of its bytes at {c}" for p, c in named) +
                         ": the Museum revised that file.")
        owned |= set(cid_like)
    rest = [k for k in rest if k not in owned]
    # the new version's own date, the Museum commit it was built at and the source's own hash say nothing about
    # what changed once something else does
    quiet = {"effective_at", f"ext.{NS}.commit", f"ext.{NS}.payload_sha256"}
    if text or cites:
        rest = [k for k in rest if k not in quiet]
    if rest:
        def group(k):
            # the Museum's own blocks (ext.<ns>.profile, .claims, .rights) are named one level deeper
            depth = 4 if re.match(rf"ext\.{NS}\.(profile|claims|rights)\.", k) else 3 if k.startswith("ext.") else 2
            return re.sub(r"\[\d+\].*$", "", ".".join(k.split(".")[:depth]))
        by_group = defaultdict(list)
        for k in rest:
            by_group[group(k)].append(k)
        added = sorted(g for g, ks in by_group.items() if all(k not in fo for k in ks))
        removed = sorted(g for g, ks in by_group.items() if all(k not in fn for k in ks))
        changed_ = sorted(g for g in by_group if g not in added and g not in removed)
        if added:
            text.append("Adds " + ", ".join(added) + ".")
        if removed:
            text.append("Removes " + ", ".join(removed) + ".")
        if changed_:
            text.append("Changes " + ", ".join(changed_) + ".")
    return (text + cites) or ["Updates the record."]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b3", default=str(HERE / "b3"))
    ap.add_argument("--out", default=str(HERE / "build"))
    ap.add_argument("--reasons", help="JSON {local_id: {reason, summary}} from the person preparing the release")
    a = ap.parse_args()
    b3dir, out = pathlib.Path(a.b3), pathlib.Path(a.out)
    overrides = json.loads(pathlib.Path(a.reasons).read_text(encoding="utf8")) if a.reasons else {}
    overrides.pop("$comment", None)

    def override_for(lid):
        """A subject's entry in --reasons: its own local_id first, then the first "re:<pattern>" key that matches it
        whole (in the file's order)."""
        if lid in overrides:
            return overrides[lid]
        return next((ov for k, ov in overrides.items() if k.startswith("re:") and re.fullmatch(k[3:], lid)), {})
    fails: list[str] = []
    gates: dict = {}

    # -- what the registry holds: releases 1 to 5, checked against the chain ---------------------------------
    state = json.loads(STATE.read_text(encoding="utf8"))
    r1meta = json.loads((R1_BUILD / "records.json").read_text(encoding="utf8"))
    # where each current payload's state was carried from (release 2, 3 or 4 of beta.1), for sha_check.py
    carried_of = {r["local_id"]: r["carried"]["release"] for r in r1meta["records"]}
    for rel in sorted(RELEASES)[1:]:
        rafter = json.loads((RELEASES[rel][0] / "current-after.json").read_text(encoding="utf8"))
        carried_of.update({lid: a["release"] for lid, a in rafter.items() if a.get("beta3Release") == rel})
    prior = {}
    for lid, c in state["subjects"].items():
        path = pathlib.Path(c["payload"])
        b = path.read_bytes()
        prior[lid] = {"bytes": b, "payload": json.loads(b), "version": c["version"], "digest": c["digest"].lower(),
                      "subjectId": c["subjectId"], "label": c["label"], "release": c["releaseId"],
                      "earlier": [v["effectiveAt"] for v in c["versions"]], "path": path}
        if keccak(b) != prior[lid]["digest"] or c["versions"][-1]["version"] != c["version"]:
            fails.append(f"{lid}: the local payload of version {c['version']} is not what the registry holds")
    if state["failures"] or state["overview"]["releaseCount"] != RELEASE - 1 or state["overview"]["openReleaseId"] != 0:
        fails.append(f"beta3-state.json: the registry is not releases 1 to {RELEASE - 1}, sealed ({state['failures'][:3]})")
    if len(prior) != state["overview"]["subjectCount"]:
        fails.append("the registry's subjects differ from the state read")
    gates["registry"] = {"block": state["block"], "subjects": len(prior), "releaseCount": state["overview"]["releaseCount"],
                         "safeNonce": state["safeNonce"]}

    # -- the build at the commit ------------------------------------------------------------------------------
    bmeta = json.loads((b3dir / "records.json").read_text(encoding="utf8"))
    commit, repo = bmeta["museumCommit"], bmeta["museumRepo"]
    t_new = commit_time(repo, commit)
    t_rel = {rel: commit_time(repo, c_) for rel, (_, c_) in RELEASES.items()}
    t_old = t_rel[1]
    build = {}
    for r in bmeta["records"]:
        b = (b3dir / r["payload"]).read_bytes()
        build[r["local_id"]] = {"row": r, "payload": json.loads(b), "bytes": b}
    if bmeta["registry"] != NEW or bmeta["declarationAt"] != r1meta["declarationAt"]:
        fails.append(f"the build is not for this registry or its declaration day differs from release 1's "
                     f"({bmeta['declarationAt']} vs {r1meta['declarationAt']})")

    # the second-review observation: new only if it says something new
    D = {lid: x for lid, x in build.items()}
    review_note = None
    new_rev = f"{REVIEW}{commit[:12]}"
    prior_revs = sorted((lid for lid in prior if lid.startswith(REVIEW)),
                        key=lambda l: (prior[l]["payload"]["effective_at"], l))
    if new_rev in D and new_rev not in prior and prior_revs:
        last = prior_revs[-1]
        if D[new_rev]["payload"]["body"]["result"] == prior[last]["payload"]["body"]["result"]:
            del D[new_rev]
            review_note = f"the second-review gate at {commit[:7]} is the same as {last}'s; no new observation"
        else:
            o, n = prior[last]["payload"]["body"]["result"], D[new_rev]["payload"]["body"]["result"]
            review_note = (f"{new_rev}: the gate changed since {last} (pending {len(o['second_review_pending'])} to "
                           f"{len(n['second_review_pending'])}, complete {len(o['second_review_complete'])} to "
                           f"{len(n['second_review_complete'])})")
    carried_reviews = sorted(l for l in prior if l.startswith(REVIEW) and l not in D)
    removed = sorted(l for l in prior if l not in D and not l.startswith(REVIEW))
    for l in removed:
        fails.append(f"{l}: the registry holds it, the build at {commit[:7]} gives no payload for it")

    # -- compare ----------------------------------------------------------------------------------------------
    sid_to_lid = {p["subjectId"].lower(): l for l, p in prior.items()}
    for l, x in D.items():
        sid_to_lid.setdefault(x["row"]["subjectId"].lower(), l)

    def is_stamp(k, old_v, new_v, rel=None):
        """A commit stamp: the build's time or commit where the current version has its own release's."""
        rels = [rel] if rel else list(RELEASES)
        return any((k == "effective_at" and old_v == t_rel[r] and new_v == t_new) or
                   (k == f"ext.{NS}.commit" and old_v == RELEASES[r][1] and new_v == commit) for r in rels)

    def normalized(p, current):
        """The payload with every pin to this registry that names its target's current version as CURRENT."""
        q = strip_rev(p)
        for path, ref in list(pins(q)):
            t = sid_to_lid.get(ref["subject"].lower())
            if t and current(t) == (ref["version"], ref["digest"]):
                set_at(q, path, {"registry": NEW, "subject": ref["subject"], "pin": "CURRENT"})
        return q

    prior_current = lambda t: (prior[t]["version"], "keccak256:" + prior[t]["digest"]) if t in prior else None  # noqa: E731
    # the build pins version 1 of a subject's state at the commit: that is its current version, whatever it is
    build_current = lambda t: (1, "keccak256:" + keccak(build[t]["bytes"])) if t in build else None  # noqa: E731

    new_subjects, changed, unchanged, stamped = [], {}, [], Counter()
    for lid, x in sorted(D.items()):
        p = x["payload"]
        if lid not in prior:
            if p["revision"].get("reason") != "initial":
                fails.append(f"{lid}: new to the registry, but the build gives reason {p['revision'].get('reason')}")
            new_subjects.append(lid)
            continue
        old = prior[lid]["payload"]
        if p["record_type"] != old["record_type"] or p["kind"] != old["kind"]:
            fails.append(f"{lid}: the build gives {p['record_type']} {p['kind']}; the subject is {old['record_type']} {old['kind']}")
            continue
        fo, fn = B.flatten(normalized(old, prior_current)), B.flatten(normalized(p, build_current))
        diff = sorted(k for k in fo.keys() | fn.keys() if fo.get(k, MISSING) != fn.get(k, MISSING))
        stamps = [k for k in diff if is_stamp(k, fo.get(k), fn.get(k), prior[lid]["release"])]
        real = [k for k in diff if k not in stamps]
        stamped.update(stamps)
        # a new label needs a new version: the registry holds a version's label and has no call to change it
        lab = (prior[lid]["label"], x["row"]["label"]) if x["row"]["label"] != prior[lid]["label"] else None
        if real or lab:
            changed[lid] = {"real": real, "stamps": stamps, "label": lab}
        else:
            unchanged.append(lid)

    # pins that name a current version: after release 6 they name the new one, so their subject changes too
    repins = defaultdict(set)
    while True:
        grew = False
        for lid in sorted(set(D) | set(carried_reviews)):
            src = D[lid]["payload"] if lid in D else prior[lid]["payload"]
            for path, ref in pins(src):
                t = sid_to_lid.get(ref["subject"].lower())
                if t in changed and t in prior and t != lid and (t, path) not in repins[lid]:
                    repins[lid].add((t, path))
                    if lid not in changed:
                        changed[lid] = {"real": [], "stamps": [], "label": None}
                        if lid in unchanged:
                            unchanged.remove(lid)
                    grew = True
        if not grew:
            break

    # -- the payloads of release 6 ----------------------------------------------------------------------------
    files = json.loads((b3dir / "files.json").read_text(encoding="utf8"))
    files_by_cid = {e["cid"]: (p, e) for p, e in files.items() if e.get("cid")}
    corr_decisions = {}       # subject -> correction decisions new or changed at this commit that name it
    for lid in list(changed) + new_subjects:
        p = D[lid]["payload"]
        if p["record_type"] == "PRV_DECISION" and p["kind"] == "correction":
            # the subjects it corrects or amends (about roles `corrects` and `amends`, as the Museum's
            # FIELD-, TITLE- and STMT-AMD decisions name them)
            for a in p.get("about") or []:
                if a.get("role") in ("corrects", "amends") and isinstance(a.get("ref"), dict) and "local_id" in a["ref"]:
                    corr_decisions.setdefault(a["ref"]["local_id"], set()).add(lid)
    q, why, eff_raised = {}, {}, {}
    for lid in new_subjects:
        q[lid] = copy.deepcopy(D[lid]["payload"])
        q[lid]["revision"] = {k: v for k, v in q[lid]["revision"].items() if k in ("reason", "summary")}
        q[lid]["revision"]["reason"] = "initial"
        why[lid] = ["new subject"]
    for lid, c in changed.items():
        p = copy.deepcopy(D[lid]["payload"]) if lid in D else copy.deepcopy(prior[lid]["payload"])
        old = prior[lid]["payload"]
        reasons = []
        if c["real"]:
            reasons.append("build")
        if repins.get(lid):
            reasons.append("repin")
        floor = max(prior[lid]["earlier"])
        if B.unix(p["effective_at"]) < floor:
            if p["record_type"] == "PRV_OBSERVATION":
                fails.append(f"{lid}: the build dates the observation {p['effective_at']}, before version "
                             f"{prior[lid]['version']}'s {iso(floor)}; its observed_to cannot move")
            else:
                new_eff = t_new if B.unix(t_new) >= floor else iso(floor)
                eff_raised[lid] = (p["effective_at"], new_eff)
                p["effective_at"] = new_eff
        q[lid] = p
        why[lid] = reasons

    # final bytes: pins to targets in dependency order
    final, visiting = {}, set()

    def deps(lid):
        out_ = set()
        for path, ref in pins(q[lid]):
            t = sid_to_lid.get(ref["subject"].lower())
            if t in q and t != lid:
                out_.add(t)
        return out_

    def current_after(t):
        if t in q:
            return final_bytes(t)
        return prior[t]["bytes"]

    def version_after(t):
        return (prior[t]["version"] + 1 if t in prior else 1) if t in q else prior[t]["version"]

    def final_bytes(lid):
        if lid in final:
            return final[lid]
        if lid in visiting:
            raise SystemExit(f"a cycle of pinned references through {lid}")
        visiting.add(lid)
        for t in deps(lid):
            final_bytes(t)
        p = q[lid]
        # every pin here names its target's current version: the build pins the state at the commit (version 1
        # there), and a current payload taken up again pins the registry's current one; both become the version
        # current after release 6. (The catalog holds no pinned reference to this registry today.)
        for path, ref in list(pins(p)):
            t = sid_to_lid.get(ref["subject"].lower())
            if t is None:
                fails.append(f"{lid}: pins {ref['subject']} at {path}, which the registry does not hold")
                continue
            cur_bytes = current_after(t)
            set_at(p, path, {"registry": NEW, "subject": ref["subject"], "version": version_after(t),
                             "digest": "keccak256:" + keccak(cur_bytes)})
        # revision, now that every leaf is final
        if lid in changed:
            old = prior[lid]["payload"]
            rp = sorted((t, version_after(t)) for t, _ in repins.get(lid, ()))
            real = sorted(k for k in set(B.flatten(strip_rev(old))) | set(B.flatten(strip_rev(p)))
                          if B.flatten(strip_rev(old)).get(k, MISSING) != B.flatten(strip_rev(p)).get(k, MISSING)
                          and not is_stamp(k, B.flatten(strip_rev(old)).get(k), B.flatten(strip_rev(p)).get(k),
                                           prior[lid]["release"]))
            text = describe(lid, old, p, real, files_by_cid, commit, rp, [pp for _, pp in repins.get(lid, ())])
            lab = changed[lid].get("label")
            if lab:
                if real:
                    text.insert(0, f"Its on-chain label is now “{lab[1]}” (was “{lab[0]}”).")
                else:
                    text = [f"Its on-chain label is now “{lab[1]}”, the title the Museum's record gives it (was "
                            f"“{lab[0]}”); the statement is unchanged."]
            if lid in eff_raised:
                text.append(f"Its effective_at is {eff_raised[lid][1]}, not before version {prior[lid]['version']}'s.")
            correction = []
            if p["status"] == "withdrawn" and old["status"] != "withdrawn":
                correction.append("withdrawn")
            if corr_decisions.get(lid):
                correction.append("correction decision " + ", ".join(sorted(corr_decisions[lid])))
            ov = override_for(lid)
            reason = ov.get("reason") or ("correction" if correction else "update")
            summary = (ov.get("summary") or " ".join(([ov["note"]] if ov.get("note") else []) + text))[:1000]
            p["revision"] = {"reason": reason, "summary": summary}
            if reason == "correction":
                p["revision"]["corrects"] = {"registry": NEW, "subject": prior[lid]["subjectId"],
                                             "version": prior[lid]["version"],
                                             "digest": "keccak256:" + prior[lid]["digest"]}
                why[lid] = why[lid] + [f"correction: {', '.join(correction) or 'given in --reasons'}"]
            changed[lid]["final_real"] = real
        final[lid] = jcs(p)
        visiting.discard(lid)
        return final[lid]

    for lid in q:
        final_bytes(lid)
    for lid, ov in overrides.items():
        hits = [x for x in changed if re.fullmatch(lid[3:], x)] if lid.startswith("re:") else [lid] if lid in changed else []
        if not hits:
            fails.append(f"--reasons names {lid}, which matches no subject release 6 republishes")
        elif ov.get("reason") not in (None, "update", "correction"):
            fails.append(f"--reasons gives {lid} reason {ov.get('reason')}")

    # -- the catalog after release 6 ----------------------------------------------------------------------------
    cat = {}
    for lid in prior:
        cat[lid] = {"payload": prior[lid]["payload"], "bytes": prior[lid]["bytes"], "version": prior[lid]["version"],
                    "release": prior[lid]["release"]}
    for lid in q:
        cat[lid] = {"payload": json.loads(final[lid]), "bytes": final[lid],
                    "version": prior[lid]["version"] + 1 if lid in prior else 1, "release": RELEASE}

    # gate: the catalog equals the build at the commit, subject by subject
    eq_fail = []
    if set(cat) != set(D) | set(carried_reviews):
        eq_fail.append(f"subjects: catalog only {sorted(set(cat) - set(D) - set(carried_reviews))[:5]}, "
                       f"build only {sorted(set(D) - set(cat))[:5]}")
    for lid in sorted(D):
        c, d = cat.get(lid), D[lid]
        if c is None:
            continue
        cur_fn = lambda t: (cat[t]["version"], "keccak256:" + keccak(cat[t]["bytes"])) if t in cat else None  # noqa: E731
        fa = B.flatten(normalized(c["payload"], cur_fn))
        fb = B.flatten(normalized(d["payload"], build_current))
        diff = sorted(k for k in fa.keys() | fb.keys() if fa.get(k, MISSING) != fb.get(k, MISSING))
        if c["release"] != RELEASE:
            diff = [k for k in diff if not is_stamp(k, fa.get(k), fb.get(k), c["release"])]
        elif lid in eff_raised:
            diff = [k for k in diff if k != "effective_at"]
        if diff:
            eq_fail.append(f"{lid}: differs from the build at {diff[:4]}")
        cat_label = prior[lid]["label"] if c["release"] != RELEASE else d["row"]["label"]
        if cat_label != d["row"]["label"]:
            eq_fail.append(f"{lid}: label “{cat_label}”, the build's “{d['row']['label']}”")
    fails += eq_fail
    gates["catalog_equals_build"] = {"subjects": len(cat), "build": len(D), "carried_reviews": carried_reviews,
                                     "stamp_only_differences": len([l for l in unchanged
                                                                    if B.flatten(strip_rev(prior[l]['payload'])) != B.flatten(strip_rev(D[l]['payload']))]),
                                     "effective_at_raised": eff_raised, "failures": len(eq_fail)}

    # gates on each release-2 payload
    rows, jobs, gh, old_hits, long_labels = [], [], [], [], []
    pdir = out / "payloads"
    if out.exists():
        shutil.rmtree(out)
    pdir.mkdir(parents=True)
    order = sorted(q, key=lambda x: (B.FAMILY_ORDER.index(q[x]["record_type"]), x))
    for lid in order:
        b = final[lid]
        p = json.loads(b)
        rt = p["record_type"]
        sid = B.subject_id(rt, lid)
        version = cat[lid]["version"]
        prior_v = prior[lid]["version"] if lid in prior else 0
        if lid in prior and sid != prior[lid]["subjectId"]:
            fails.append(f"{lid}: subject ID {sid}, the registry's {prior[lid]['subjectId']}")
        rev = p["revision"]
        if version == 1 and rev["reason"] != "initial":
            fails.append(f"{lid}: version 1 with reason {rev['reason']}")
        if version > 1:
            if rev["reason"] not in ("update", "correction") or not rev.get("summary"):
                fails.append(f"{lid}: version {version} with reason {rev['reason']} or no summary")
            if rev["reason"] == "correction":
                c = rev.get("corrects") or {}
                if c != {"registry": NEW, "subject": prior[lid]["subjectId"], "version": prior_v,
                         "digest": "keccak256:" + prior[lid]["digest"]}:
                    fails.append(f"{lid}: corrects {c}, not version {prior_v}")
            if B.unix(p["effective_at"]) < max(prior[lid]["earlier"]):
                fails.append(f"{lid}: effective_at {p['effective_at']} is before version {prior_v}'s")
        eff = B.unix(p["effective_at"])
        if not 0 < eff < 1 << 40 or p["profile"] != "PRV_PROFILE_V1.2":
            fails.append(f"{lid}: profile {p['profile']} or effective_at out of range")
        s = b.decode("utf8")
        if B.GH_ANY.search(s):
            gh.append(lid)
        if OLD_HEX in s.lower() and not (lid == "declaration" and p["body"].get("predecessor", "").endswith(OLD_HEX)
                                         and s.lower().count(OLD_HEX) == 1):
            old_hits.append(lid)
        label = D[lid]["row"]["label"] if lid in D else prior[lid]["label"]
        if len(label.encode()) > MAX_LABEL:
            long_labels.append(lid)
        name = re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json"
        (pdir / name).write_bytes(b)
        digest = keccak(b)
        env = {"registry": NEW, "recordType": rt, "schema": rt + "_V1.2", "subjectId": sid, "version": version,
               "effectiveAt": eff, "contentHash": "keccak256:" + digest}
        jobs.append({"envelope": env, "payload": str(pdir / name)})
        rows.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.2", "subjectId": sid,
                     "version": version, "priorVersion": prior_v,
                     "priorContentHash": prior[lid]["digest"] if lid in prior else None,
                     "contentHash": digest, "canonicalization": "RFC8785_JCS",
                     "rawCid": "0x01551220" + hashlib.sha256(b).hexdigest(), "bytes": len(b), "effectiveAt": eff,
                     "label": label, "payload": "payloads/" + name, "reason": rev["reason"], "status": p["status"],
                     "summary": rev.get("summary"), "why": why.get(lid, [])})
    fails += [f"{lid}: names the Museum's GitHub repository" for lid in gh]
    fails += [f"{lid}: names the predecessor registry" for lid in old_hits]
    fails += [f"{lid}: label over {MAX_LABEL} bytes" for lid in long_labels]

    # the profile checker of toolkit v0.5.5, in its own process
    (out / "check055-jobs.json").write_text(json.dumps(jobs), encoding="utf8")
    cr = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "check055.py"), str(out / "check055-jobs.json")],
                        capture_output=True, text=True)
    if cr.returncode != 0:
        fails.append(f"check055.py failed: {cr.stderr[-500:]}")
        checked = {"checked": 0, "errors": {}}
    else:
        checked = json.loads(cr.stdout)
    for path, errs in checked["errors"].items():
        fails.append(f"{pathlib.Path(path).name}: checker {errs[:2]}")
    gates["checker_055"] = {"checked": checked["checked"], "errors": len(checked["errors"]), "checker": checked.get("checker")}

    # links over the catalog after release 6
    status = {l: c["payload"]["status"] for l, c in cat.items()}
    rtype = {l: c["payload"]["record_type"] for l, c in cat.items()}
    links = Counter()
    for lid, c in cat.items():
        p = c["payload"]
        for r in B.refs_in(p):
            t = r["local_id"]
            if t not in cat or rtype[t] != r["record_type"]:
                fails.append(f"{lid}: names {r['record_type']} {t}, which the registry does not hold")
                links["unknown"] += 1
            elif p["status"] == "active" and status[t] in NOT_ACTIVE:
                fails.append(f"{lid}: active, names {status[t]} {t}")
                links["active to inactive"] += 1
            else:
                links[f"{p['status']} to {status[t]}"] += 1
        sb = p.get("superseded_by")
        if isinstance(sb, dict) and sb.get("local_id") not in cat:
            fails.append(f"{lid}: superseded_by {sb.get('local_id')} is not in the registry")
        # pins to this registry name the target's current version (revision.corrects aside)
        for path, ref in pins(p):
            t = sid_to_lid.get(ref["subject"].lower())
            if t is None or (ref["version"], ref["digest"]) != (cat[t]["version"], "keccak256:" + keccak(cat[t]["bytes"])):
                if t is not None and ref["version"] < cat[t]["version"] and c["release"] != RELEASE and t not in q:
                    continue
                fails.append(f"{lid}: pins {t or ref['subject']} version {ref['version']} at {path}, not its current version")
        if B.GH_ANY.search(c["bytes"].decode("utf8")):
            fails.append(f"{lid}: its current version names the Museum's GitHub repository")
    gates["links"] = dict(links)

    # a work's title basis (Museum PR #118, profile.title_basis): every entity record at the commit that carries one
    # carries it into its current payload, at ext.6529networkmuseum.profile.title_basis, field for field (a GitHub
    # address in it is rewritten to the IPFS CID of the file, as everywhere in the payload)
    tb_hits = subprocess.run(["git", "-C", repo, "grep", "-l", '"title_basis"', commit, "--", "records/entities"],
                             capture_output=True, text=True).stdout.split()
    title_basis = {}
    for hit in tb_hits:
        path = hit.split(":", 1)[1]
        rec = json.loads(subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"], capture_output=True,
                                        check=True).stdout)
        src_p = rec.get("payload", rec)
        tb = (src_p.get("profile") or {}).get("title_basis")
        if tb is None:
            continue
        lid = src_p.get("entity_id") or pathlib.PurePosixPath(path).stem
        got = (((cat.get(lid) or {}).get("payload") or {}).get("ext") or {}).get(NS, {}).get("profile", {}).get("title_basis")
        fs, fg = B.flatten(tb), B.flatten(got) if got is not None else {}
        diff = [k for k in fs.keys() | fg.keys() if fs.get(k, MISSING) != fg.get(k, MISSING)
                and not (k.endswith(".uri") and isinstance(fs.get(k), str) and B.GH_ANY.search(fs[k]))]
        title_basis[lid] = {"carried": got is not None and not diff, "release": (cat.get(lid) or {}).get("release"),
                            "version": (cat.get(lid) or {}).get("version"), "differs": diff[:4]}
        if got is None or diff:
            fails.append(f"{lid}: its Museum record's profile.title_basis is not in its current payload ({diff[:3]})")
    gates["title_basis"] = title_basis
    gates["pins_to_this_registry"] = sum(1 for c in cat.values() for _ in pins(c["payload"]))

    # write
    meta = {"$comment": "Release 3 of the 6529 Network Museum catalog on the beta.3 Sepolia registry: the subjects "
                        "whose payload at the Museum commit differs from their current version after releases 1 and "
                        "2, and new subjects "
                        "(build_r2.py over build_b3.py's output).",
            "registry": NEW, "release": RELEASE, "profile": "PRV_PROFILE_V1.2", "museumCommit": commit,
            "museumRepo": repo, "catalogId": bmeta["catalogId"], "priorReleases": {str(r): c_ for r, (_, c_) in RELEASES.items()},
            "registryAtBlock": state["block"], "records": rows}
    (out / "records.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf8")
    (out / "changes.json").write_text(json.dumps(
        {lid: {"version": cat[lid]["version"], "reason": json.loads(final[lid])["revision"]["reason"],
               "summary": json.loads(final[lid])["revision"].get("summary"), "why": why.get(lid),
               "changed": (c.get("final_real") or c["real"]), "stamps": c["stamps"], "label": c.get("label"),
               "repinned": sorted(repins.get(lid, [])), "effective_at_raised": eff_raised.get(lid)}
         for lid, c in changed.items()} | {lid: {"version": 1, "reason": "initial", "why": ["new subject"]}
                                           for lid in new_subjects}, indent=1, ensure_ascii=False), encoding="utf8")
    after = {}
    for lid, c in sorted(cat.items()):
        carried_rel = (D[lid]["row"].get("carried") or {}).get("release") if lid in D else None
        if c["release"] != RELEASE:
            carried_rel = carried_of.get(lid)
            path = prior[lid]["path"].resolve().relative_to(S.resolve()).as_posix()
        else:
            path = f"{HERE.name}/{out.name}/payloads/" + re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json"
        after[lid] = {"release": carried_rel or 4, "beta3Release": c["release"], "version": c["version"],
                      "status": c["payload"]["status"], "payload": path, "digest": keccak(c["bytes"]),
                      "subjectId": B.subject_id(c["payload"]["record_type"], lid)}
    (out / "current-after.json").write_text(json.dumps(after, indent=1), encoding="utf8")
    for n in ("folders.json", "doc-ids.json", "gaps.json", "cited-missing.json"):
        if (b3dir / n).exists():
            shutil.copyfile(b3dir / n, out / n)
    if (b3dir / "extra").exists():
        shutil.copytree(b3dir / "extra", out / "extra")
    # the file index lists every file a current payload names. A current payload release 6 leaves alone (a
    # commit-specific observation, say) can name a file at an earlier release's commit that the tree at this commit
    # no longer holds: it is added from that release's file list (release 2's first, then release 1's) under
    # at/<commit>/<path>, as build_b3.py adds files only beta.1 release 3's commit holds.
    have = {e["cid"] for e in files.values() if e.get("cid")}
    have |= {v["cid"] for v in json.loads((b3dir / "folders.json").read_text(encoding="utf8")).values()}
    r1_by_cid = {}
    for rel in sorted(RELEASES, reverse=True):
        rdir, rcommit = RELEASES[rel]
        for path, e in json.loads((rdir / "files.json").read_text(encoding="utf8")).items():
            if e.get("cid"):
                r1_by_cid.setdefault(e["cid"], (path, {**e, "commit": e.get("commit") or rcommit}, rdir))
    added = {}
    for lid, c in sorted(cat.items()):
        s = c["bytes"].decode("utf8")
        for cid in sorted(set(re.findall(r'ipfs://(baf[a-z2-7]{50,})(?![a-z2-7])', s)) |
                          set(re.findall(r'"cid":"(baf[a-z2-7]{50,})"', s))):
            if cid in have or cid not in r1_by_cid:
                continue
            path, e, rdir = r1_by_cid[cid]
            commit_of = e["commit"]
            key = path if path.startswith("at/") else f"at/{commit_of}/{e.get('repo_path') or path}"
            if key not in files:
                files[key] = {**e, "commit": commit_of, "repo_path": e.get("repo_path") or path}
                added[key] = lid
                if e.get("origin") not in ("museum", "museum-media") and not e.get("git_blob"):
                    (out / "extra" / key).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(rdir / "extra" / path, out / "extra" / key)
            have.add(cid)
    (out / "files.json").write_text(json.dumps(files, indent=1, sort_keys=True), encoding="utf8")
    adds = json.loads((b3dir / "index-additions.json").read_text(encoding="utf8")) if (b3dir / "index-additions.json").exists() else {}
    adds["added_release_6"] = added
    (out / "index-additions.json").write_text(json.dumps(adds, indent=1), encoding="utf8")
    gates["index_additions_from_earlier_releases"] = added
    gates["counts"] = {"records": len(rows), "new_subjects": len(new_subjects), "new_versions": len(changed),
                       "unchanged": len(unchanged), "by_family": dict(Counter(r["record_type"] for r in rows)),
                       "by_reason": dict(Counter(r["reason"] for r in rows)),
                       "by_family_reason": {f"{k[0]} {k[1]}": v for k, v in sorted(Counter((r["record_type"], r["reason"]) for r in rows).items())},
                       "stamp_fields": dict(stamped)}
    gates["review"] = review_note
    gates["failures"] = fails
    (out / "rel6-gates.json").write_text(json.dumps(gates, indent=1, ensure_ascii=False), encoding="utf8")

    print(f"Museum {commit} ({t_new}); releases {', '.join(f'{r} at {c_[:8]}' for r, (_, c_) in sorted(RELEASES.items()))}; registry read at "
          f"block {state['block']}; current versions {dict(Counter(p_['version'] for p_ in prior.values()))}")
    print(f"release 6: {len(rows)} records: {len(new_subjects)} new subjects (version 1), {len(changed)} new versions; "
          f"{len(unchanged)} subjects unchanged and not republished; {len(carried_reviews)} earlier review "
          f"observations kept as published")
    print("  by family:", gates["counts"]["by_family"], "| by reason:", gates["counts"]["by_reason"])
    print("  stamp-only fields left out of the comparison:", dict(stamped))
    print(f"  review gate: {review_note or 'no new observation at this commit'}")
    print(f"  effective_at raised: {len(eff_raised)}; pins moved to release 6's versions: {sum(len(v) for v in repins.values())}")
    print(f"  checker v0.5.5: {checked['checked']} payloads, {len(checked['errors'])} with errors; links {dict(links)}; "
          f"GitHub {len(gh)}; predecessor address {len(old_hits)}; labels over {MAX_LABEL} bytes {len(long_labels)}")
    print(f"  catalog after release 6: {len(cat)} subjects; equals the build at the commit: "
          f"{'yes' if not eq_fail else 'NO'}")
    print(f"  file index: {len(files)} files; {len(added)} added from earlier releases' lists: {sorted(added)}")
    tb_text = ", ".join(f"{k} v{v['version']} {'carried' if v['carried'] else 'MISSING'}" for k, v in sorted(title_basis.items()))
    print(f"  title basis (profile.title_basis in the Museum's entity records): {len(title_basis)}: {tb_text or 'none'}")
    for r in rows[:60]:
        print(f"    {r['local_id']} v{r['version']} {r['reason']}: {short(r['summary'] or '', 160)}")
    for f in fails[:40]:
        print("  FAIL", f)
    print(f"failures: {len(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
