"""The 6529 Network Museum catalog for a fresh Sepolia registry of contract v1.0.0-beta.3, as one release
("whole catalog once"). Sends nothing, pins nothing, signs nothing.

    python build_b3.py --deploy-day YYYY-MM-DD [--deployed] [--r4 r4] [--out build]

(Release 2 copy, museum-b3r2: --deployed takes release 1's declaration day for a registry that is already
deployed, so the build at a later Museum commit gives the declaration release 1 holds; and a decision whose
Museum record has a title takes it as its label, from build_r4.py's decision-labels.json.)

Input: build_r4.py's output for the same Museum commit (--r4, default r4/). Its current-after.json gives every
subject's state after release 4's fixes and gates: the payloads of releases 2 and 3 that release 4 leaves
current, and release 4's new versions. Each of those states becomes version 1 on the new registry:

- revision: a subject the predecessor registry (beta.1, 0x10e1...) holds gets reason `migration`, the reason
  profile/docs/core.md gives for a subject carried into a successor registry ("keeps its ns, so its subject ID,
  and starts there at version 1 with this reason"). The summary names the predecessor's newest version and,
  when release 4 changed the state, release 4's reason and summary. `corrects` goes: a version 1 corrects nothing
  on its own registry. A subject the predecessor never held keeps release 4's `initial`.
- references: a record reference to the predecessor `{registry, subject, version, digest}` whose version and
  digest are the subject's carried state becomes `{registry: NEW, subject, version: 1, digest}` of the new
  version 1. Any other pinned reference to the predecessor (an older version, or one release 4 replaced)
  cannot name a version on the new registry; it is kept as it is, a pin to the predecessor, and listed in
  remaps.json. An unpinned reference to the predecessor becomes one to the new registry.
- the registry declaration is the new registry's own (`initial`): `body.registry` and `about` name the new
  registry and `body.predecessor` the beta.1 registry (PRV_REGISTRY: "predecessor, successor: the registries
  before and after this one").
- effective_at, status, kind, body, about, evidence and ext are the carried state's; only the declaration takes
  a new effective_at: 00:00:00 UTC on the deployment day (--deploy-day, required; not before the Museum commit's
  day), as the beta.1 declaration's version 1 took its deployment day.
- labels: the on-chain label the predecessor holds for the carried version, or release 4's for a version
  release 4 made. Every label fits 128 bytes, the smallest limit of any known build (beta.3 takes 256).

Gates (exit 1 on any failure): one version 1 per subject, all of them; each payload passes the profile checker
of toolkit v0.5.2 under its V1.2 envelope on the new registry; each payload equals its carried state except
revision and the remapped references (and the declaration's registry fields and time); effective_at unchanged
and at or after every earlier version on the predecessor; kind unchanged; the predecessor's address only in the
declaration's predecessor and the listed pins; no GitHub address; every subject reference resolves inside the
release, and no active record names a non-active subject; labels within 128 bytes.

The build is written to <out>.new, which takes the place of --out only when every gate passes: a failed build
leaves --out as it was. Writes under --out: payloads/, records.json (version 1 of every subject, expectedVersion 0), remaps.json,
current-after.json (for sha_check.py BUILD_DIR), and copies of release 4's files.json, folders.json and extra/
for the file index."""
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

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
sys.path.insert(0, str(HERE))
import build_r4 as B  # noqa: E402  (the release-4 builder: helpers, the profile checker of toolkit v0.5.2)

NEW = "eip155:11155111:0xd21b24ae64d82685b0752db11fe6af473999a55c"   # CREATE2, salt keccak256("6529networkmuseum.sepolia.v1.0.0-beta.3")
OLD = B.REGISTRY                                                       # beta.1, eip155:11155111:0x10e1...
OLD_HEX = OLD.rsplit(":", 1)[1]
PROFILE = "PRV_PROFILE_V1.2"
MAX_LABEL = 128
NOT_ACTIVE = {"superseded", "withdrawn"}


def jcs(p) -> bytes:
    return B.rfc8785.dumps(p)


def put_in_place(stage: pathlib.Path, out: pathlib.Path):
    """A build that passed every gate takes the place of the last one: out to out.old, the stage to out, then out.old
    goes. Two renames in one folder, since Windows cannot replace a folder that holds files."""
    old = out.with_name(out.name + ".old")
    if old.exists() and not out.exists():
        old.rename(out)     # a run that stopped between the two renames left the last build only in out.old
    if old.exists():
        shutil.rmtree(old)
    if out.exists():
        out.rename(old)
    try:
        stage.rename(out)
    except OSError:
        if old.exists() and not out.exists():
            old.rename(out)
        raise
    if old.exists():
        shutil.rmtree(old)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r4", default=str(HERE / "r4"))
    ap.add_argument("--out", default=str(HERE / "build"))
    ap.add_argument("--deploy-day", required=True, help="the deployment day, YYYY-MM-DD (UTC): the declaration's effective_at")
    ap.add_argument("--deployed", action="store_true",
                    help="release 2 copy: the registry was deployed on --deploy-day already (release 1's declaration "
                         "day), so a later Museum commit is allowed")
    a = ap.parse_args()
    r4dir, out = pathlib.Path(a.r4), pathlib.Path(a.out)
    # the build goes to <out>.new and takes the place of --out only when every gate passes; current-after.json
    # names each payload by its path from S under the final --out
    stage = out.with_name(out.name + ".new")
    try:
        out_rel = out.resolve().relative_to(S).as_posix()
    except ValueError:
        sys.exit(f"--out {out} is not under {S}, from where current-after.json names each payload")
    fails: list[str] = []

    r4meta = json.loads((r4dir / "records.json").read_text(encoding="utf8"))
    r4rows = {r["local_id"]: r for r in r4meta["records"]}
    # release 2 copy: a decision whose Museum record has a title takes it as its label (build_r4.py change 9)
    dl = r4dir / "decision-labels.json"
    decision_labels = json.loads(dl.read_text(encoding="utf8")) if dl.exists() else {}
    after = json.loads((r4dir / "current-after.json").read_text(encoding="utf8"))
    cur = json.loads((HERE / "current.json").read_text(encoding="utf8"))["subjects"]
    commit, repo = r4meta["museumCommit"], r4meta["museumRepo"]
    commit_time = subprocess.run(["git", "-C", repo, "show", "-s", "--format=%ct", commit], capture_output=True,
                                 text=True, check=True).stdout.strip()
    decl_at = f"{a.deploy_day}T00:00:00Z"
    if not (re.fullmatch(r"\d{4}-\d\d-\d\d", a.deploy_day) and B.TIME_RE.match(decl_at)):
        sys.exit(f"--deploy-day {a.deploy_day} is not YYYY-MM-DD")
    B.unix(decl_at)                                    # a real calendar day
    commit_day = B.time.strftime("%Y-%m-%d", B.time.gmtime(int(commit_time)))
    if a.deploy_day < commit_day and not a.deployed:
        sys.exit(f"--deploy-day {a.deploy_day} is before the Museum commit's day {commit_day}")

    # the carried state of every subject
    carried, sid_of, lid_of = {}, {}, {}
    for lid, x in after.items():
        b = (S / x["payload"]).read_bytes()
        if B.hx(B.k256(b)) != x["digest"]:
            fails.append(f"{lid}: carried bytes differ from current-after.json")
        p = json.loads(b)
        rt = p["record_type"]
        sid = B.subject_id(rt, lid)
        carried[lid] = {"payload": p, "release": x["release"], "status": x["status"], "digest": x["digest"]}
        sid_of[lid] = sid
        lid_of[sid.lower()] = lid
    missing = set(cur) - set(carried)
    if missing:
        fails.append(f"{len(missing)} predecessor subjects are not carried: {sorted(missing)[:5]}")

    # the predecessor's newest version of each subject, as the chain holds it (current.json)
    def old_state(lid):
        c = cur.get(lid)
        return (c["version"], "keccak256:" + c["digest"].lower()) if c else None

    unchanged = {lid for lid, c in carried.items() if lid in cur and c["release"] != 4}

    # pass 1: rewrite revision and the declaration; collect every reference to the predecessor
    remaps, kept_pins, dropped_corrects, unpinned = [], [], [], []
    deps = defaultdict(set)
    q = {}
    for lid, c in carried.items():
        p = copy.deepcopy(c["payload"])
        rev = p.get("revision", {})
        if rev.get("corrects"):
            dropped_corrects.append({"local_id": lid, "corrects": rev["corrects"], "reason": rev.get("reason")})
        if lid == "declaration":
            p["about"] = [{"role": "primary", "ref": NEW}]
            p["body"]["registry"] = NEW
            p["body"]["predecessor"] = OLD
            p["effective_at"] = decl_at
            p["revision"] = {"reason": "initial",
                             "summary": "Declares the 6529 Network Museum catalog registry on contract v1.0.0-beta.3. It "
                                        "takes the catalog over from the predecessor registry, whose releases stay "
                                        "readable there."}
        elif lid in cur:
            ov = cur[lid]["version"]
            if c["release"] != 4:
                summary = (f"Moved unchanged from the predecessor registry the declaration names, where it is version "
                           f"{ov}.")
            else:
                r4rev = c["payload"]["revision"]
                summary = (f"Moved from the predecessor registry the declaration names, where its newest version is "
                           f"{ov}. Since then ({r4rev['reason']}): {r4rev.get('summary') or 'the record changed.'}")
            p["revision"] = {"reason": "migration", "summary": summary[:1000]}
        else:
            if p["revision"].get("reason") != "initial":
                fails.append(f"{lid}: new to the catalog, but release 4 gives reason {p['revision'].get('reason')}")
            p["revision"].pop("corrects", None)
        q[lid] = p

    def visit_refs(lid, o, path, fn):
        if isinstance(o, dict):
            if isinstance(o.get("registry"), str) and "subject" in o:
                r = fn(lid, o, path)
                if r is not None:
                    return r
            return {k: visit_refs(lid, v, f"{path}.{k}" if path else k, fn) for k, v in o.items()}
        if isinstance(o, list):
            return [visit_refs(lid, v, f"{path}[{i}]", fn) for i, v in enumerate(o)]
        return o

    def plan_ref(lid, o, path):
        if o["registry"].lower() != OLD:
            return None
        t = lid_of.get(o["subject"].lower())
        if "version" not in o:
            unpinned.append({"local_id": lid, "at": path, "target": t})
            return {**o, "registry": NEW}
        if t and t in unchanged and (o["version"], o["digest"].lower()) == old_state(t):
            deps[lid].add(t)
            remaps.append({"local_id": lid, "at": path, "target": t, "old_version": o["version"],
                           "old_digest": o["digest"]})
            return {"registry": NEW, "subject": o["subject"], "version": 1, "digest": f"PENDING:{t}"}
        why = ("no subject the predecessor holds" if not t else
               "the target's carried state is release 4's new version, so the pinned statement is not on the new "
               "registry" if t in carried and carried[t]["release"] == 4 else
               "an earlier version than the predecessor's newest" if t in cur and o["version"] < cur[t]["version"]
               else "the digest differs from the predecessor's version")
        kept_pins.append({"local_id": lid, "at": path, "target": t, "version": o["version"], "digest": o["digest"],
                          "why": why})
        return None

    for lid in list(q):
        q[lid] = visit_refs(lid, q[lid], "", plan_ref)

    # pass 2: digests in dependency order (a pin needs its target's final bytes)
    final, state = {}, {}

    def fill(lid, o):
        if isinstance(o, dict):
            if isinstance(o.get("digest"), str) and o["digest"].startswith("PENDING:"):
                t = o["digest"].split(":", 1)[1]
                return {**o, "digest": "keccak256:" + B.hx(B.k256(final_bytes(t)))}
            return {k: fill(lid, v) for k, v in o.items()}
        if isinstance(o, list):
            return [fill(lid, v) for v in o]
        return o

    def final_bytes(lid):
        if lid in final:
            return final[lid]
        if state.get(lid) == "visiting":
            raise SystemExit(f"a cycle of pinned references through {lid}")
        state[lid] = "visiting"
        for t in deps.get(lid, ()):
            final_bytes(t)
        q[lid] = fill(lid, q[lid])
        final[lid] = jcs(q[lid])
        state[lid] = "done"
        return final[lid]

    for lid in q:
        final_bytes(lid)

    # gates on each payload
    old_hits, gh_hits, label_long, checker_errors = [], [], [], []
    allowed_old = {(k["local_id"], k["at"]) for k in kept_pins}
    rows = []
    names_ci = {}                 # lowercased payload file name -> local_id
    pdir = stage / "payloads"
    if stage.exists():
        shutil.rmtree(stage)
    pdir.mkdir(parents=True)
    for lid in sorted(q, key=lambda x: (B.FAMILY_ORDER.index(q[x]["record_type"]), x)):
        p, b = q[lid], final[lid]
        rt = p["record_type"]
        c = carried[lid]
        # equal to the carried state except revision, the remapped pins and the declaration's own fields
        fa, fb = B.flatten(c["payload"]), B.flatten(p)
        diff = {k for k in set(fa) | set(fb) if fa.get(k, object()) != fb.get(k, object())}
        allowed = {k for k in diff if k.startswith("revision")}
        rem_paths = [r["at"] for r in remaps if r["local_id"] == lid] + \
                    [u["at"] for u in unpinned if u["local_id"] == lid]
        allowed |= {k for k in diff if any(k == rp + s for rp in rem_paths for s in (".registry", ".version", ".digest"))}
        if lid == "declaration":
            allowed |= {k for k in diff if k in ("effective_at", "body.registry", "body.predecessor") or k.startswith("about")}
        if diff - allowed:
            fails.append(f"{lid}: differs from its carried state at {sorted(diff - allowed)[:5]}")
        if lid != "declaration" and p["effective_at"] != c["payload"]["effective_at"]:
            fails.append(f"{lid}: effective_at changed")
        if lid in cur:
            earlier = cur[lid]["earlier_effective_at"].values()
            if lid != "declaration" and any(B.unix(p["effective_at"]) < B.unix(e) for e in earlier):
                fails.append(f"{lid}: effective_at {p['effective_at']} is before a predecessor version's")
            old_kind = json.loads((S / cur[lid]["payload"]).read_bytes())["kind"]
            if old_kind != p["kind"]:
                fails.append(f"{lid}: kind {p['kind']}, the predecessor's {old_kind}")
        # the predecessor's address: only the declaration's predecessor and the listed pins
        for k, v in B.flatten(p).items():
            if isinstance(v, str) and OLD_HEX in v.lower():
                at = re.sub(r"\.registry$", "", k)
                if not ((lid == "declaration" and k == "body.predecessor") or (lid, at) in allowed_old):
                    old_hits.append((lid, k))
        if B.GH_ANY.search(b.decode("utf8")):
            gh_hits.append(lid)
        sid = B.subject_id(rt, lid)
        env = {"registry": NEW, "recordType": rt, "schema": rt + "_V1.2", "subjectId": sid, "version": 1,
               "effectiveAt": B.unix(p["effective_at"]), "contentHash": "keccak256:" + B.hx(B.k256(b))}
        errs, _ = B.check.check_example({"envelope": env, "payload": p}, B.PROFILE_DIR)
        if errs:
            checker_errors.append((lid, errs[:3]))
        if p["profile"] != PROFILE or B.unix(p["effective_at"]) >= 1 << 40 or B.unix(p["effective_at"]) <= 0:
            fails.append(f"{lid}: profile {p['profile']} or effective_at out of range")
        if lid == "declaration":
            label = "Registry declaration"
        elif c["release"] == 4 or lid in B.RETITLED_LABELS:
            label = r4rows[lid]["label"]     # change 24: a retitled acquisition's label follows its record
        else:
            label = cur[lid]["label"]
        if lid in decision_labels:
            label = decision_labels[lid]
        if len(label.encode()) > MAX_LABEL:
            label_long.append(lid)
        if not re.fullmatch(r"[A-Za-z0-9._-]+", lid):
            fails.append(f"{lid}: a local ID a payload file name cannot hold as it is (not [A-Za-z0-9._-]+)")
        name = re.sub(r"[^A-Za-z0-9._-]", "_", lid) + ".json"
        if name.lower() in names_ci:
            fails.append(f"{lid}: payload file name {name} is {names_ci[name.lower()]}'s but for case")
        names_ci[name.lower()] = lid
        (pdir / name).write_bytes(b)
        rows.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.2", "subjectId": sid,
                     "version": 1, "priorVersion": 0, "contentHash": B.hx(B.k256(b)), "canonicalization": "RFC8785_JCS",
                     "rawCid": "0x01551220" + hashlib.sha256(b).hexdigest(), "bytes": len(b),
                     "effectiveAt": B.unix(p["effective_at"]), "label": label, "payload": "payloads/" + name,
                     "reason": p["revision"]["reason"], "status": p["status"],
                     "carried": {"release": c["release"], "digest": c["digest"],
                                 "predecessorVersion": cur[lid]["version"] if lid in cur else None,
                                 "predecessorDigest": cur[lid]["digest"] if lid in cur else None}})
    # links: every subject reference resolves inside the release; no active record names a non-active subject
    status = {lid: q[lid]["status"] for lid in q}
    rtype = {lid: q[lid]["record_type"] for lid in q}
    links = Counter()
    for lid, p in q.items():
        for r in B.refs_in(p):
            t = r["local_id"]
            if t not in q or rtype[t] != r["record_type"]:
                fails.append(f"{lid}: names {r['record_type']} {t}, which the release does not hold")
                links["unknown"] += 1
            elif p["status"] == "active" and status[t] in NOT_ACTIVE:
                fails.append(f"{lid}: active, names {status[t]} {t}")
                links["active to inactive"] += 1
            else:
                links[f"{p['status']} to {status[t]}"] += 1
        if p.get("superseded_by"):
            sb = p["superseded_by"]
            if isinstance(sb, dict) and "local_id" in sb and sb["local_id"] not in q:
                fails.append(f"{lid}: superseded_by {sb['local_id']} is not in the release")
    fails += [f"{lid}: checker {e}" for lid, e in checker_errors]
    fails += [f"{lid}: names the predecessor at {k}" for lid, k in old_hits]
    fails += [f"{lid}: names the Museum's GitHub repository" for lid in gh_hits]
    fails += [f"{lid}: label over {MAX_LABEL} bytes" for lid in label_long]
    if len(rows) != len(carried) or len({r["subjectId"] for r in rows}) != len(rows):
        fails.append("not one version 1 per subject")

    meta = {"$comment": "The 6529 Network Museum catalog for the beta.3 Sepolia registry: every subject's current "
                        "state as version 1 (build_b3.py over build_r4.py's output).",
            "registry": NEW, "predecessor": OLD, "profile": PROFILE, "museumCommit": commit, "museumRepo": repo,
            "catalogId": r4meta["catalogId"], "predecessorAtBlock": r4meta.get("currentAtBlock"),
            "declarationAt": decl_at, "records": rows}
    (stage / "records.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf8")
    (stage / "remaps.json").write_text(json.dumps(
        {"remapped": remaps, "unpinned_to_new": unpinned, "kept_pins_to_predecessor": kept_pins,
         "dropped_corrects": dropped_corrects}, indent=1), encoding="utf8")
    (stage / "current-after.json").write_text(json.dumps(          # the final --out, not the stage
        {r["local_id"]: {"release": r["carried"]["release"], "version": 1, "status": r["status"],
                         "payload": f"{out_rel}/{r['payload']}", "digest": r["contentHash"]}
         for r in rows}, indent=1), encoding="utf8")
    for n in ("folders.json", "doc-ids.json", "gaps.json", "cited-missing.json"):
        if (r4dir / n).exists():
            shutil.copyfile(r4dir / n, stage / n)
    # the file index: release 4's (every file the build at this commit names, and the display media), plus each
    # file a carried payload names by CID that the tree at this commit no longer holds, from the release-3 build's
    # file list at the commit that held it, under at/<commit>/<path> as the builder names older files. On the new
    # registry this release's index is the only one a header names.
    files = json.loads((r4dir / "files.json").read_text(encoding="utf8"))
    have = {e["cid"] for e in files.values() if e.get("cid")}
    folders = json.loads((r4dir / "folders.json").read_text(encoding="utf8"))
    have |= {v["cid"] for v in folders.values()}
    r3files = json.loads((B.R3_BUILD / "files.json").read_text(encoding="utf8"))
    by_cid = {}
    for path, e in r3files.items():
        if e.get("cid") and e.get("origin") == "museum":
            by_cid.setdefault(e["cid"], (path, e))
    added, third_party = {}, defaultdict(list)
    for lid, b in final.items():
        s = b.decode("utf8")
        for cid in set(re.findall(r'ipfs://(baf[a-z2-7]{50,})(?![a-z2-7])', s)) | set(re.findall(r'"cid":"(baf[a-z2-7]{50,})"', s)):
            if cid in have:
                continue
            if cid in by_cid:
                path, e = by_cid[cid]
                commit_of = e.get("commit") or B.R3_COMMIT
                key = path if path.startswith("at/") else f"at/{commit_of}/{e.get('repo_path') or path}"
                if key not in files:
                    files[key] = {**e, "commit": commit_of, "repo_path": e.get("repo_path") or path}
                    added[key] = lid
                elif files[key].get("cid") != cid:
                    # the index holds another file under that name, so this CID would be missing from it
                    fails.append(f"{lid}: names {cid}, {key} in the release-3 build's file list, where the index "
                                 f"holds {files[key].get('cid')}")
                have.add(cid)
            else:
                third_party[cid].append(lid)
    (stage / "files.json").write_text(json.dumps(files, indent=1, sort_keys=True), encoding="utf8")
    (stage / "index-additions.json").write_text(json.dumps({"added": added, "third_party": third_party}, indent=1),
                                                encoding="utf8")
    if (r4dir / "extra").exists():
        shutil.copytree(r4dir / "extra", stage / "extra")

    fam = Counter(r["record_type"] for r in rows)
    reasons = Counter((r["record_type"], r["reason"]) for r in rows)
    print(f"Museum {commit}; {len(rows)} records, all version 1, for {NEW}")
    print("  by family:", dict(sorted(fam.items())))
    print("  by reason:", dict(Counter(r["reason"] for r in rows)), "| status:", dict(Counter(r["status"] for r in rows)))
    print("  carried from:", dict(Counter(f"release {r['carried']['release']}" for r in rows)),
          f"| unchanged from the predecessor {len(unchanged)}")
    for k, v in sorted(reasons.items()):
        print("   ", k, v)
    print(f"  references to the predecessor: {len(remaps)} pins remapped to version 1, {len(unpinned)} unpinned "
          f"references moved, {len(kept_pins)} pins kept on the predecessor, {len(dropped_corrects)} revision.corrects "
          f"dropped")
    for k in kept_pins[:20]:
        print("    kept:", k["local_id"], k["at"], "->", k["target"], f"v{k['version']}", "|", k["why"])
    print(f"  links: {dict(links)}; labels over {MAX_LABEL} bytes: {len(label_long)}; checker errors: "
          f"{len(checker_errors)}; GitHub: {len(gh_hits)}; predecessor address elsewhere: {len(old_hits)}")
    print(f"  file index: release 4's {len(files) - len(added)} files plus {len(added)} a carried payload names that the "
          f"tree at this commit no longer holds; {len(third_party)} third-party CIDs no Museum file has")
    for key, lid in added.items():
        print(f"    added {key} ({lid})")
    print(f"  declaration: registry {q['declaration']['body']['registry']}, predecessor "
          f"{q['declaration']['body']['predecessor']}, effective_at {decl_at}")
    for f in fails[:40]:
        print("  FAIL", f)
    if fails:
        print(f"{out} is left as it was; this build is in {stage}")
        print(f"failures: {len(fails)}")
        sys.exit(1)
    print(f"failures: {len(fails)}")
    put_in_place(stage, out)


if __name__ == "__main__":
    main()
