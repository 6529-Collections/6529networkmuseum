"""Builds a later release of the 6529 Network Museum catalog on the mainnet registry: release N for N > 1. Each subject
of the catalog at a Museum commit is compared with its current version on the registry, and the release holds the
next version of each subject that changed, with the reason and summary that --reasons gives it, and version 1 of
each new subject. Sends nothing, pins nothing, signs nothing.

    python build_next.py --config next.json

next.json is a mainnet.json (README.md) with three more fields:
- release: N, the release this build is for (2 or more);
- previous: the work folders of mainnet releases 1 to N-1, in order, each with build/records.json, build/payloads/
  and plan/manifest.json as its release published them;
- reasons: a JSON file {local_id: {"reason": "update" | "correction", "summary": "..."}} that gives every changed
  subject its revision. Its "$comment" key is ignored.
Its overlayBuild is the release 17 builder's build of the catalog at the commit (copy_builder.py, build_r17.sh),
never sent to Sepolia, and fileIndex and filesBuild name that build's file index and folder. deployDay stays release
1's, the day the registry declaration takes effect.

1. The catalog at the commit, as version 1 on this registry: build_mainnet.py, unchanged, run on the Sepolia state
   and that build, with a config written to <work>/catalog.json and its output in <work>/catalog/build. It converts
   every subject as release 1 was converted (profile V1.3, revision `initial`, Sepolia record citations by CID,
   the registry declaration as this registry's own) and runs release 1's gates over the whole catalog.
2. The registry's current catalog: each subject's newest version in releases 1 to N-1, read from the previous work
   folders. Each payload must hash to the digest its release's manifest row gives, and each manifest must be the
   one its plan.json names. publish_next.py checks the chain against the same values before anything is sent.
3. The comparison, as the Sepolia pipeline's build_rel17.py compares (README.md, "Later releases"). A subject's
   payload is unchanged when it equals its current version once `revision` is set aside, and the commit stamp: the
   builder writes ext.6529networkmuseum.commit, and dates some records at the commit (effective_at), with the
   commit the current version was built from. A subject whose label differs changes too: the registry keeps a
   version's label. A subject whose only difference is an earlier effective_at keeps its current version.
4. Each changed subject's next version: the catalog's payload with revision {reason, summary} from --reasons; a
   correction also gets `corrects`, which pins the current version by this registry, subject, version and digest.
   An effective_at before the current version's becomes the commit's time, or the current version's if that is
   later; an observation's stops the build instead.

Gates (exit 1 on any failure; the output folder is replaced only when every gate passes):
- release is 2 or more, and previous names releases 1 to N-1, each with the next release number;
- every previous payload hashes to its manifest row's digest, and every manifest is the one its plan.json names;
- every subject the registry holds is in the catalog, with the same record type and kind;
- every changed subject has an entry in --reasons, with reason update or correction and a summary of at most 1,000
  characters, and every entry names a changed subject;
- every payload of the release passes the toolkit's V1.3 profile checker under its envelope (version, effectiveAt,
  contentHash), and its effective_at is at or after every earlier version's and within (0, 2^40);
- no payload or label of the release names Sepolia or the Museum repository on GitHub (common.published_problem);
- no payload pins a version of this registry outside revision.corrects: the catalog holds none, and this build
  does not move pins;
- labels within 256 bytes.

Writes under <work>/build: payloads/<local_id>.json (RFC 8785 bytes), records.json (release N's rows, with each
version's expected prior version and digest), changes.json (each changed subject's differing fields),
file-index.local.json (the catalog's), build-gates.json."""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_mainnet import MAX_LABEL, flatten, put_in_place, unix  # noqa: E402
from common import (Config, hx, k256, load_json, need, published_problem, raw_cid, toolkit_check,  # noqa: E402
                    toolkit_info, write_json)

NS = "6529networkmuseum"
PROFILE = "PRV_PROFILE_V1.3"
STAMP_COMMIT = f"ext.{NS}.commit"
MISSING = object()
MAX_SUMMARY = 1000


class NextConfig(Config):
    """next.json: a mainnet.json with release, previous and reasons."""

    def __init__(self, path: str):
        super().__init__(path)
        c, base = self.raw, self.path.parent
        self.release: int = c.get("release", 0)
        need(isinstance(self.release, int) and self.release >= 2, f"release {self.release!r}: 2 or more")
        self.previous = [(base / p).resolve() for p in c.get("previous") or []]
        need(len(self.previous) == self.release - 1,
             f"previous names {len(self.previous)} work folders; release {self.release} follows {self.release - 1}")
        self.reasons = (base / c["reasons"]).resolve() if c.get("reasons") else None


def iso(ts: int) -> str:
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def strip_rev(p: dict) -> dict:
    q = copy.deepcopy(p)
    q.pop("revision", None)
    return q


def registry_pins(v, registry: str, at: str = ""):
    """(path, object) for each {registry, subject, version} object that names this registry, revision.corrects
    excepted."""
    if isinstance(v, dict):
        if str(v.get("registry", "")).lower() == registry and "subject" in v and "version" in v:
            if at != "revision.corrects":
                yield at, v
            return
        for k, x in v.items():
            yield from registry_pins(x, registry, f"{at}.{k}" if at else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from registry_pins(x, registry, f"{at}[{i}]")


def commit_time(repo: str, commit: str) -> str:
    r = subprocess.run(["git", "-C", repo, "show", "-s", "--format=%ct", commit], capture_output=True, text=True)
    need(r.returncode == 0, f"{repo} does not hold the commit {commit}: {r.stderr.strip()[:200]}")
    return iso(int(r.stdout.strip()))


def read_previous(cfg: NextConfig, sepolia_commits: dict[int, str]) -> tuple[dict, list[dict]]:
    """The registry's current catalog after releases 1 to N-1: for each subject its newest version's payload, digest,
    label and effective_at, every earlier effective_at, and the commit its payload's stamp names. Each payload must
    hash to its manifest row's digest, and each manifest must be the one its plan.json names."""
    current: dict[str, dict] = {}
    releases = []
    for i, work in enumerate(cfg.previous, start=1):
        recs = load_json(work / "build" / "records.json")
        plan = load_json(work / "plan" / "plan.json")
        mb = (work / "plan" / "manifest.json").read_bytes()
        need(recs.get("release") == i and plan.get("release") == i,
             f"previous[{i - 1}] ({work}) holds release {recs.get('release')}, not {i}")
        need(recs.get("registry") == cfg.caip_registry and plan.get("registry") == cfg.caip_registry,
             f"previous[{i - 1}] is a release of {recs.get('registry')}, not {cfg.caip_registry}")
        need(hx(k256(mb)) == plan["manifestDigest"], f"release {i}'s manifest.json is not the one its plan.json names")
        rows = {r["subject_id"].lower(): r for r in json.loads(mb)["records"]}
        need(len(rows) == len(recs["records"]) == plan["recordCount"],
             f"release {i}: {len(rows)} manifest rows, {len(recs['records'])} records, plan {plan['recordCount']}")
        for r in recs["records"]:
            lid = r["local_id"]
            b = (work / "build" / r["payload"]).read_bytes()
            row = rows.get(r["subjectId"].lower())
            need(row is not None and row["version"] == r["version"] and hx(k256(b)) == row["digest"].lower()
                 == r["contentHash"].lower(), f"release {i}: {lid}'s payload is not the one its manifest row names")
            cur = current.get(lid)
            need(r["version"] == (cur["version"] + 1 if cur else 1),
                 f"release {i}: {lid} is version {r['version']}; the releases before it hold {cur and cur['version']}")
            if "sepolia" in r:      # release 1: each payload's stamp is that of the Sepolia release it came from
                m = re.fullmatch(r"Sepolia release (\d+)( \(not sent\))?", r["sepolia"]["from"])
                need(m, f"{lid}: release {i} names its source as {r['sepolia']['from']!r}")
                stamp = recs["museumCommit"] if m.group(2) else sepolia_commits.get(int(m.group(1)))
                need(stamp, f"{lid}: no commit for {r['sepolia']['from']}")
            else:
                stamp = recs["museumCommit"]
            current[lid] = {"version": r["version"], "digest": r["contentHash"].lower(), "label": r["label"],
                            "effectiveAt": r["effectiveAt"], "subjectId": r["subjectId"], "release": i,
                            "payload": json.loads(b), "bytes": b, "stamp": stamp,
                            "earlier": (cur["earlier"] if cur else []) + [r["effectiveAt"]],
                            "record_type": r["record_type"]}
        releases.append({"release": i, "work": str(work), "records": len(recs["records"]),
                         "manifestDigest": plan["manifestDigest"], "museumCommit": recs["museumCommit"]})
    return current, releases


def run_catalog(cfg: NextConfig) -> pathlib.Path:
    """build_mainnet.py over the Sepolia state and the build at the commit, into <work>/catalog/build."""
    keys = ("chainId", "rpc", "owner", "publisher", "salt", "registry", "deployDay", "toolkitTag", "toolkitDistSha256",
            "provenanceTag", "runtimeCodeHash", "creationCodeHash", "lineage", "maxFeeGwei", "tipGwei", "targetGas")
    paths = ("toolkit", "provenanceRepo", "sepoliaState", "overlayBuild", "fileIndex", "filesBuild", "museumRepo")
    base = cfg.path.parent
    c = {k: cfg.raw[k] for k in keys if k in cfg.raw}
    c.update({k: str((base / cfg.raw[k]).resolve()) for k in paths if cfg.raw.get(k)})
    c["work"] = str((cfg.work / "catalog").resolve())
    cfg.work.mkdir(parents=True, exist_ok=True)
    cpath = cfg.work / "catalog.json"
    write_json(cpath, c, indent=2)
    r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "build_mainnet.py"), "--config", str(cpath)])
    need(r.returncode == 0, "build_mainnet.py stopped on the catalog at the commit; its gates are in "
                            f"{cfg.work / 'catalog' / 'build-gates.failed.json'}")
    return cfg.work / "catalog" / "build"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--skip-catalog", action="store_true",
                    help="use the catalog build already in <work>/catalog/build (made by this script)")
    a = ap.parse_args()
    cfg = NextConfig(a.config)
    need(cfg.registry, "next.json names no registry address")
    need(cfg.lineage == "fresh", f"lineage {cfg.lineage}: the mainnet registry's lineage is fresh")
    toolkit_check(cfg)
    sys.path.insert(0, str(cfg.toolkit / "profile" / "tools"))
    import rfc8785  # noqa: E402
    import check  # noqa: E402  (the toolkit's profile checker)
    reg = cfg.caip_registry
    state = load_json(cfg.state)
    sepolia_commits = {b["id"]: b["commit"] for b in state["releaseBuilds"]}
    current, releases = read_previous(cfg, sepolia_commits)
    cat_dir = cfg.work / "catalog" / "build" if a.skip_catalog else run_catalog(cfg)
    cat = load_json(cat_dir / "records.json")
    need(cat["registry"] == reg and cat["release"] == 1 and cat["lineage"] == "fresh" and cat["profile"] == PROFILE,
         "the catalog build is not this registry's, as version 1 under profile V1.3 with lineage fresh")
    toolkit = toolkit_info(cfg.toolkit)
    need({k: toolkit[k] for k in ("commit", "distSha256")} == {k: cat["toolkit"][k] for k in ("commit", "distSha256")},
         "the catalog build was made with another toolkit: build again without --skip-catalog")
    commit, catalog_id = cat["museumCommit"], cat["catalogId"]
    repo = cfg.museum_repo or load_json(cfg.files_build / "records.json")["museumRepo"]
    t_new = commit_time(repo, commit)
    stamp_time = {c: commit_time(repo, c) for c in {x["stamp"] for x in current.values()}}
    overrides = load_json(cfg.reasons) if cfg.reasons else {}
    need(isinstance(overrides, dict), f"--reasons {cfg.reasons}: needs a JSON object of local_id -> {{reason, summary}}")
    overrides.pop("$comment", None)

    fails: list[str] = []
    build = {}
    for r in cat["records"]:
        b = (cat_dir / r["payload"]).read_bytes()
        build[r["local_id"]] = {"row": r, "payload": json.loads(b), "bytes": b}
    for lid in sorted(set(current) - set(build)):
        fails.append(f"{lid}: the registry holds it; the catalog at {commit[:8]} gives no payload for it")

    def is_stamp(k, old_v, new_v, stamp: str) -> bool:
        return ((k == "effective_at" and old_v == stamp_time[stamp] and new_v == t_new) or
                (k == STAMP_COMMIT and old_v == stamp and new_v == commit))

    new_subjects, changed, unchanged, date_kept, stamped = [], {}, [], [], {}
    for lid, x in build.items():
        p = x["payload"]
        for at, _ in registry_pins(p, reg):
            fails.append(f"{lid}: pins a version of this registry at {at}; this build does not move pins")
        cur = current.get(lid)
        if cur is None:
            new_subjects.append(lid)
            continue
        old = cur["payload"]
        if p["record_type"] != old["record_type"] or p["kind"] != old["kind"]:
            fails.append(f"{lid}: the catalog gives {p['record_type']} {p['kind']}; the subject is "
                         f"{old['record_type']} {old['kind']}")
            continue
        fo, fn = flatten(strip_rev(old)), flatten(strip_rev(p))
        diff = sorted(k for k in fo.keys() | fn.keys() if fo.get(k, MISSING) != fn.get(k, MISSING))
        stamps = [k for k in diff if is_stamp(k, fo.get(k), fn.get(k), cur["stamp"])]
        real = [k for k in diff if k not in stamps]
        for k in stamps:
            stamped[k] = stamped.get(k, 0) + 1
        lab = (cur["label"], x["row"]["label"]) if x["row"]["label"] != cur["label"] else None
        if real == ["effective_at"] and not lab and unix(p["effective_at"]) < unix(old["effective_at"]):
            date_kept.append(lid)       # an earlier date alone: the current version and its date stand
            real = []
        if real or lab:
            changed[lid] = {"real": real, "stamps": stamps, "label": lab}
        else:
            unchanged.append(lid)

    for k, ov in overrides.items():
        if k not in changed:
            fails.append(f"--reasons names {k}, which is not a subject this release changes"
                         + (" (a new subject is version 1, reason initial)" if k in new_subjects else ""))
        elif not isinstance(ov, dict) or ov.get("reason") not in ("update", "correction") \
                or not isinstance(ov.get("summary"), str) \
                or not ov["summary"].strip() or len(ov["summary"]) > MAX_SUMMARY or set(ov) - {"reason", "summary"}:
            fails.append(f"--reasons {k}: needs reason update or correction and a summary of 1 to {MAX_SUMMARY} "
                         f"characters, and nothing else")
    for lid in sorted(changed):
        if lid not in overrides:
            fails.append(f"{lid}: changed ({(changed[lid]['real'] or ['its label'])[:4]}), with no entry in --reasons")

    stage = cfg.work / "build.new"
    if stage.exists():
        shutil.rmtree(stage)
    (stage / "payloads").mkdir(parents=True)
    records, changes, eff_raised = [], {}, {}
    order = [r["local_id"] for r in cat["records"]]
    for lid in order:
        if lid not in changed and lid not in new_subjects:
            continue
        x = build[lid]
        p = copy.deepcopy(x["payload"])
        cur = current.get(lid)
        version = cur["version"] + 1 if cur else 1
        if cur:
            ov = overrides.get(lid) if isinstance(overrides.get(lid), dict) else {}   # a bad entry already failed
            p["revision"] = {"reason": ov.get("reason", "update"), "summary": ov.get("summary", "")}
            if ov.get("reason") == "correction":
                p["revision"]["corrects"] = {"digest": "keccak256:" + cur["digest"], "registry": reg,
                                             "subject": cur["subjectId"].lower(), "version": cur["version"]}
            floor = max(cur["earlier"])
            if unix(p["effective_at"]) < floor:
                if p["record_type"] == "PRV_OBSERVATION":
                    fails.append(f"{lid}: the catalog dates the observation {p['effective_at']}, before version "
                                 f"{cur['version']}'s {iso(floor)}; its observed_to cannot move")
                else:
                    new_eff = t_new if unix(t_new) >= floor else iso(floor)
                    eff_raised[lid] = (p["effective_at"], new_eff)
                    p["effective_at"] = new_eff
        label = x["row"]["label"]
        nb = rfc8785.dumps(p)
        eff = unix(p["effective_at"])
        rt = p["record_type"]
        if not 0 < eff < 1 << 40:
            fails.append(f"{lid}: effective_at out of range")
        if cur and eff < max(cur["earlier"]):
            fails.append(f"{lid}: effective_at {p['effective_at']} is before an earlier version's")
        if len(label.encode()) > MAX_LABEL:
            fails.append(f"{lid}: the label is over {MAX_LABEL} bytes")
        for what, text in (("its payload", nb.decode("utf8")), ("its label", label)):
            why = published_problem(text, True)
            if why:
                fails.append(f"{lid}: {what} {why}")
        digest = k256(nb)
        env = {"registry": reg, "recordType": rt, "schema": rt + "_V1.3", "subjectId": x["row"]["subjectId"],
               "version": version, "effectiveAt": eff, "contentHash": "keccak256:" + hx(digest)}
        res = check.check_record({"envelope": env, "payload": p}, cfg.toolkit / "profile", check.ROOT)
        if res.errors:
            fails.append(f"{lid}: the V1.3 checker reports {res.errors[:3]}")
        (stage / "payloads" / f"{lid}.json").write_bytes(nb)
        records.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.3",
                        "subjectId": x["row"]["subjectId"], "version": version,
                        "priorVersion": cur["version"] if cur else 0,
                        "priorDigest": cur["digest"] if cur else None, "contentHash": hx(digest),
                        "canonicalization": "RFC8785_JCS", "rawCid": hx(raw_cid(nb)), "bytes": len(nb),
                        "effectiveAt": eff, "label": label, "payload": f"payloads/{lid}.json",
                        "reason": p["revision"]["reason"], "status": p.get("status")})
        if cur:
            fo, fn = flatten(strip_rev(cur["payload"])), flatten(strip_rev(p))
            changes[lid] = {"version": version, "reason": p["revision"]["reason"],
                            "summary": p["revision"].get("summary"), "corrects": p["revision"].get("corrects"),
                            "fields": sorted(k for k in fo.keys() | fn.keys()
                                             if fo.get(k, MISSING) != fn.get(k, MISSING)),
                            "label": changed[lid]["label"], "effectiveAtRaised": eff_raised.get(lid)}
    gates = {"release": cfg.release, "registry": reg, "museumCommit": commit, "catalogId": catalog_id,
             "previous": releases, "catalogSubjects": len(build), "registrySubjects": len(current),
             "newSubjects": sorted(new_subjects), "changed": sorted(changed), "unchanged": len(unchanged),
             "dateKept": sorted(date_kept), "stampOnlyFields": stamped, "effectiveAtRaised": eff_raised,
             "toolkit": toolkit, "failures": fails}
    if not records:
        fails.append(f"the catalog at {commit[:8]} equals what the registry holds: there is nothing to release")
    if fails:
        shutil.rmtree(stage)
        write_json(cfg.work / "build-gates.failed.json", gates)
        print("\n".join(fails[:40]))
        sys.exit(f"STOP: {len(fails)} gate failures; the last good build is unchanged")
    fidx = cfg.file_index.read_bytes()
    need(fidx == (cat_dir / "file-index.local.json").read_bytes(), "the file index is not the catalog build's")
    (stage / "file-index.local.json").write_bytes(fidx)
    write_json(stage / "records.json", {
        "$comment": f"Release {cfg.release} of the 6529 Network Museum catalog on the Ethereum mainnet registry: each "
                    f"subject of the catalog at the Museum commit that differs from its current version, as its next "
                    f"version under profile V1.3, and each new subject as version 1 (build_next.py).",
        "chainId": cfg.chain_id, "registry": reg, "lineage": cfg.lineage, "predecessor": None, "profile": PROFILE,
        "museumCommit": commit, "catalogId": catalog_id, "release": cfg.release, "deployDay": cfg.deploy_day,
        "declarationAt": f"{cfg.deploy_day}T00:00:00Z", "toolkit": toolkit,
        "catalogRecordsSha256": hashlib.sha256((cat_dir / "records.json").read_bytes()).hexdigest(),
        "previous": releases, "records": records})
    write_json(stage / "changes.json", changes)
    write_json(stage / "build-gates.json", gates)
    put_in_place(stage, cfg.work / "build")
    print(f"build: release {cfg.release} of {reg} (Museum {commit[:8]}): {len(records)} records, "
          f"{len(changes)} new versions and {len(new_subjects)} new subjects; {len(unchanged)} subjects unchanged; "
          f"stamp-only fields left out of the comparison {stamped}; earlier dates kept {len(date_kept)}; "
          f"effective_at raised {len(eff_raised)}; V1.3 checker 0 errors; gates passed")
    for lid, c in changes.items():
        print(f"  {lid} v{c['version']} {c['reason']}: {len(c['fields'])} fields "
              f"({', '.join(c['fields'][:4])}{', ...' if len(c['fields']) > 4 else ''})"
              f"{'; label' if c['label'] else ''}")


if __name__ == "__main__":
    main()
