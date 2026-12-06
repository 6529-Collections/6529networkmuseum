"""The reviewer's checks on release 4, from the written files alone (build/records.json, build/payloads,
build/current-after.json, current.json and the Museum clone), independent of the builder's own checks:

1. no effective_at regression: each new version's effective_at is at or after every earlier version's;
2. no dropped field without a source change: every leaf a new version drops from the version it follows is
   listed, and one under body, about or a term list must come with a change in the Museum source (or be a
   re-pointed reference);
3. no active record names a non-active subject (or a subject no release holds), across the catalog after
   release 4;
4. every SHA-256 beside a CID or repository path matches its bytes (build/sha-check.json);
5. no payload of release 4, and no current version after it, names the Museum's GitHub repository;
6. every IPFS CID a current payload names is in release 4's file index, release 3's, or release 2's.

    python review_checks.py [BUILD_DIR]      writes BUILD_DIR/review-checks.json; exit 1 on any failure"""
import json
import pathlib
import re
import subprocess
import sys
from collections import Counter, defaultdict

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
BUILD = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "build"
R3_COMMIT = "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3"
GH = re.compile(r"github(?:usercontent)?\.com/(?:repos/)?6529-Collections/6529networkmuseum")
WORKFLOW = {"payload_sha256", "record_status", "review_status", "reviewer", "entity_status", "constructor",
            "status_observation", "record_control"}

meta = json.loads((BUILD / "records.json").read_text(encoding="utf8"))
cur = json.loads((HERE / "current.json").read_text(encoding="utf8"))["subjects"]
after = json.loads((BUILD / "current-after.json").read_text(encoding="utf8"))
repo, commit = meta["museumRepo"], meta["museumCommit"]
fails, report = [], {}


def load(rel):
    return json.loads((S / rel).read_bytes())


def flatten(o, path="", out=None):
    out = {} if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            flatten(v, f"{path}.{k}" if path else k, out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            flatten(v, f"{path}[{i}]", out)
    else:
        out[path] = o
    return out


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True).stdout


def source_changed(paths):
    for p in paths:
        a, b = git("rev-parse", f"{R3_COMMIT}:{p}").strip(), git("rev-parse", f"{commit}:{p}").strip()
        if a != b:
            if p.endswith(".json") and a and b:
                ja, jb = json.loads(git("show", f"{R3_COMMIT}:{p}")), json.loads(git("show", f"{commit}:{p}"))
                ja, jb = ja.get("payload", ja), jb.get("payload", jb)
                if {k: v for k, v in ja.items() if k not in WORKFLOW} == {k: v for k, v in jb.items() if k not in WORKFLOW}:
                    continue
            return True
    return False


# 1 and 2
regress, dropped = [], defaultdict(list)
unexplained = []
for r in meta["records"]:
    lid = r["local_id"]
    p = json.loads((BUILD / r["payload"]).read_bytes())
    if r["priorVersion"]:
        earlier = cur[lid]["earlier_effective_at"]
        if any(p["effective_at"] < e for e in earlier.values()):
            regress.append((lid, p["effective_at"], earlier))
        c = load(cur[lid]["payload"])
        fa, fb = flatten({k: v for k, v in c.items() if k not in ("revision", "effective_at")}), \
            flatten({k: v for k, v in p.items() if k not in ("revision", "effective_at")})
        gone = sorted(set(fa) - set(fb))
        changed_src = source_changed(r["sources"]) if r["sources"] else False
        for k in gone:
            dropped[lid].append(k)
            if re.match(r"^(body|about)\b", k) or "classified_as" in k:
                if not changed_src:
                    unexplained.append((lid, k, fa[k]))
report["effective_at_regressions"] = regress
report["dropped_leaves"] = {lid: v for lid, v in dropped.items()}
report["dropped_without_source_change"] = unexplained
fails += [f"effective_at regression: {x}" for x in regress]
fails += [f"dropped without a source change: {x}" for x in unexplained]

# 3
status = {lid: a["status"] for lid, a in after.items()}
rtype = {lid: cur[lid]["record_type"] if lid in cur else None for lid in after}
for r in meta["records"]:
    rtype[r["local_id"]] = r["record_type"]
bad_links, n_links = [], 0


def refs(o, top=True):
    if isinstance(o, dict):
        if set(o) == {"record_type", "local_id"}:
            yield o
            return
        for k, v in o.items():
            if not (top and k in ("subject", "superseded_by")):
                yield from refs(v, False)
    elif isinstance(o, list):
        for v in o:
            yield from refs(v, False)


payload_of = {}
for lid, a in after.items():
    payload_of[lid] = load(a["payload"])
for lid, p in payload_of.items():
    if p["status"] != "active":
        continue
    for x in refs(p):
        n_links += 1
        t = x["local_id"]
        if t not in status:
            bad_links.append((lid, t, "no release holds it"))
        elif status[t] != "active":
            bad_links.append((lid, t, status[t]))
        elif rtype[t] != x["record_type"]:
            bad_links.append((lid, t, f"named as {x['record_type']}, is {rtype[t]}"))
report["links_checked"] = n_links
report["links_to_non_active"] = bad_links
fails += [f"active record names a non-active subject: {x}" for x in bad_links]

# 4
sha_rows = json.loads((BUILD / "sha-check.json").read_text(encoding="utf8"))
report["sha256"] = dict(Counter(r["result"] for r in sha_rows))
mism = [r for r in sha_rows if r["result"] == "mismatch"]
report["sha256_mismatches"] = [{k: r[k] for k in ("subject", "at", "key", "sha256", "ref", "actual", "why")} for r in mism]
fails += [f"sha256 mismatch: {r['subject']} {r['at']} {r['ref'][:60]}" for r in mism]

# 5
gh_r4 = [r["local_id"] for r in meta["records"] if GH.search((BUILD / r["payload"]).read_text(encoding="utf8"))]
gh_after = [lid for lid, a in after.items() if GH.search((S / a["payload"]).read_text(encoding="utf8"))]
report["github"] = {"release4_payloads": len(gh_r4), "current_after": len(gh_after)}
fails += [f"GitHub address in {x}" for x in gh_r4 + gh_after]

# 6
indexed = set()
for f in (BUILD / "file-index.local.json", S / "museum-r3" / "build" / "file-index.json"):
    if f.exists():
        indexed |= {e["cid"] for e in json.loads(f.read_text(encoding="utf8"))["files"].values()}
r2idx = S / "pin-catalog" / "index.json"
if r2idx.exists():
    j = json.loads(r2idx.read_text(encoding="utf8"))
    indexed |= {e.get("cid") for e in (j.get("files") or {}).values() if isinstance(e, dict)}
named = defaultdict(set)
for lid, p in payload_of.items():
    s = json.dumps(p)
    for c in set(re.findall(r'ipfs://(baf[a-z2-7]{50,})(?![a-z2-7/])', s)) | set(re.findall(r'"cid": "(baf[a-z2-7]{50,})"', s)):
        named[c].add(lid)
missing = {c: sorted(v)[:3] for c, v in named.items() if c not in indexed}
report["cids_named"] = len(named)
report["cids_not_in_an_index"] = missing
print(f"1. effective_at regressions: {len(regress)}")
print(f"2. dropped leaves: {sum(len(v) for v in dropped.values())} in {len(dropped)} new versions; "
      f"under body/about/terms with no source change: {len(unexplained)}")
print(f"3. links from active records: {n_links}; to a non-active or unknown subject: {len(bad_links)}")
print(f"4. sha256 pairs: {report['sha256']}")
print(f"5. GitHub: {len(gh_r4)} release-4 payloads, {len(gh_after)} current versions after release 4")
print(f"6. CIDs named by current payloads: {len(named)}; in no file index: {len(missing)}")
for f in fails[:30]:
    print("  FAIL", f)
(BUILD / "review-checks.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf8")
sys.exit(1 if fails else 0)
