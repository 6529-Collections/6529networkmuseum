"""Gates release 17 needs on top of build_rel17.py's own, from the written files alone (build/, ../museum-b3r17-chain):

1. Every IPFS CID a current payload names (the catalog after release 17) is in release 17's file index
   (build/file-index.local.json, the header's rootCid), or a folder the build pins whole (build/folders.json), or a
   third-party CID no Museum file has (listed) with a reason in reviewed-external-cids.json. Release 3's index lists
   the whole catalog's files, as releases 1 to 16's did, so the newest release's index covers the catalog.
2. No GitHub address of the Museum repository in release 17's payloads, the file index, the manifest, plan.json,
   registrations.json, batches.json or safetxs.json.
3. The predecessor's address in no release-17 payload but the declaration's `predecessor`, and in the manifest only
   in `predecessor`.
4. The manifest lists every release-17 record once, in plan order, with its version, the payload's digest and raw
   CID, and is at most 1 MiB (its raw CID in the header); plan rows carry the expected prior version the registry
   holds (beta3-state.json) and labels within 256 bytes.
5. The file index against release 16's, the newest (S/museum-b3r16/build/file-index.json): files added, removed or changed.

    python rel17_checks.py         exit 1 on any failure; writes build/rel17-checks.json"""
import base64, hashlib, json, pathlib, re, sys
from collections import defaultdict

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
BUILD = HERE / "build"
CHAIN = S / "museum-b3r17-chain"
R1 = S / "museum-b3r16" / "build"      # the newest release before this one: release 16
GH = re.compile(r"github(?:usercontent)?\.com/(?:repos/)?6529-Collections/6529networkmuseum")
OLD_HEX = "10e1c00d13c9281d9aed0c8581c41fea95c2bc03"
fails, report = [], {}

meta = json.loads((BUILD / "records.json").read_text(encoding="utf8"))
after = json.loads((BUILD / "current-after.json").read_text(encoding="utf8"))
plan = json.loads((CHAIN / "plan.json").read_text(encoding="utf8"))
state = json.loads((CHAIN / "beta3-state.json").read_text(encoding="utf8"))
index = json.loads((BUILD / "file-index.local.json").read_text(encoding="utf8"))
folders = json.loads((BUILD / "folders.json").read_text(encoding="utf8"))
files = json.loads((BUILD / "files.json").read_text(encoding="utf8"))
reviewed = json.loads((HERE / "reviewed-external-cids.json").read_text(encoding="utf8"))   # {cid: reason}
payloads = {r["local_id"]: (BUILD / r["payload"]).read_text(encoding="utf8") for r in meta["records"]}
current = {lid: (S / a["payload"]).read_text(encoding="utf8") for lid, a in after.items()}

# 1
indexed = {e["cid"] for e in index["files"].values()}
folder_cids = {v["cid"] if isinstance(v, dict) else v for v in folders.values()}
named = defaultdict(set)
for lid, s in current.items():
    for c in set(re.findall(r'ipfs://(baf[a-z2-7]{50,})(?![a-z2-7])', s)) | set(re.findall(r'"cid":"(baf[a-z2-7]{50,})"', s)):
        named[c].add(lid)
not_indexed = {c: sorted(v) for c, v in named.items() if c not in indexed}
other = {c: v for c, v in not_indexed.items() if c not in folder_cids}
museum_cids = {e.get("cid") for e in files.values()}
for f_ in (S / "museum-b3" / "build" / "files.json", S / "museum-b3r2" / "build" / "files.json",
           S / "museum-b3r3" / "build" / "files.json", S / "museum-b3r4" / "build" / "files.json",
           S / "museum-b3r5" / "build" / "files.json",
           S / "museum-b3r6" / "build" / "files.json",
           S / "museum-b3r7" / "build" / "files.json",
           S / "museum-b3r8" / "build" / "files.json",
           S / "museum-b3r9" / "build" / "files.json",
           S / "museum-b3r10" / "build" / "files.json",
           S / "museum-b3r11" / "build" / "files.json",
           S / "museum-b3r12" / "build" / "files.json",
           S / "museum-b3r13" / "build" / "files.json",
           S / "museum-b3r15" / "build" / "files.json",
           S / "museum-b3r16" / "build" / "files.json",
           S / "museum-r3" / "build" / "files.json"):
    museum_cids |= {e.get("cid") for e in json.loads(f_.read_text(encoding="utf8")).values()}
for c, v in other.items():
    if c in museum_cids:
        fails.append(f"CID {c} is a Museum file (this build's, releases 1 to 16's or beta.1 release 3's list) but not in "
                     f"the index ({v[:2]})")
    elif c not in reviewed:
        fails.append(f"third-party CID {c} ({v[:2]}) has no reason in reviewed-external-cids.json")
report["cids"] = {"named": len(named), "in_index": len(named) - len(not_indexed),
                  "pinned_folders": len(not_indexed) - len(other), "third_party": other}

# 2
texts = [("release-17 payloads", "".join(payloads.values())), ("file index", json.dumps(index))]
for n in ("manifest.json", "plan.json", "registrations.json", "batches.json", "safetxs.json"):
    if (CHAIN / n).exists():
        texts.append((n, (CHAIN / n).read_text(encoding="utf8")))
for name, b in texts:
    if GH.search(b):
        fails.append(f"GitHub address in {name}")
report["github"] = [n for n, _ in texts]

# 3
olds = [lid for lid, s in payloads.items() if OLD_HEX in s.lower()
        and not (lid == "declaration" and s.lower().count(OLD_HEX) == 1 and OLD_HEX in json.loads(s)["body"]["predecessor"])]
if olds:
    fails.append(f"the predecessor's address in release-17 payloads {olds[:5]}")

# 4
rows = []
if plan["records"]:
    mbytes = (CHAIN / "manifest.json").read_bytes()
    manifest = json.loads(mbytes)
    if mbytes.decode().lower().count(OLD_HEX) != 1 or OLD_HEX not in manifest["predecessor"]:
        fails.append("the manifest names the predecessor other than in `predecessor`")
    if len(mbytes) > 1 << 20:
        fails.append(f"manifest {len(mbytes)} bytes, over 1 MiB")
    rows = manifest["records"]
    if not ([r["local_id"] for r in rows] == [r["path"] for r in plan["records"]] == [r["local_id"] for r in meta["records"]]):
        fails.append("manifest rows, plan and records.json differ in order")
    by = {r["local_id"]: r for r in meta["records"]}
    for row, pr in zip(rows, plan["records"]):
        r = by[row["local_id"]]
        b = (BUILD / r["payload"]).read_bytes()
        cid = "b" + base64.b32encode(b"\x01\x55\x12\x20" + hashlib.sha256(b).digest()).decode().lower().rstrip("=")
        if (row["version"] != r["version"] or row["digest"] != r["contentHash"] or row["cid"] != cid
                or row["subject_id"] != r["subjectId"] or pr["version"] != r["version"]):
            fails.append(f"manifest row {row['local_id']} differs from its payload")
        held = state["subjects"].get(r["local_id"])
        if pr["expectedVersion"] != (held["version"] if held else 0):
            fails.append(f"{r['local_id']}: expected version {pr['expectedVersion']}, the registry holds "
                         f"{held['version'] if held else 0}")
        if len(pr["label"].encode()) > 256:
            fails.append(f"{r['local_id']}: label over 256 bytes")
    if manifest["root_cid"] != plan["rootCid"] or manifest["museum_commit"] != meta["museumCommit"]:
        fails.append("the manifest's root_cid or museum_commit differs from the plan")
    report["manifest"] = {"bytes": len(mbytes), "rows": len(rows)}

# 5
r1 = json.loads((R1 / "file-index.json").read_text(encoding="utf8"))["files"]
now = index["files"]
added = sorted(set(now) - set(r1))
removed = sorted(set(r1) - set(now))
changed = sorted(p for p in set(now) & set(r1) if now[p] != r1[p])
new_cids = sorted({now[p]["cid"] for p in added + changed} - {e["cid"] for e in r1.values()})
report["index_vs_release_1"] = {"files": len(now), "added": added, "removed": removed, "changed": changed,
                                "new_cids": len(new_cids), "new_bytes": sum(now[p]["bytes"] for p in added + changed)}
print(f"1. CIDs named by the catalog after release 17: {len(named)}; in release 17's file index: "
      f"{report['cids']['in_index']}; pinned folders: {report['cids']['pinned_folders']}; neither (third-party): {len(other)}")
for c, v in other.items():
    print(f"     {c} named by {v}: {reviewed.get(c, 'NOT REVIEWED')[:100]}")
print(f"2. GitHub: none in {', '.join(report['github'])}" if not any("GitHub" in f for f in fails) else "2. GitHub: FOUND")
print(f"3. the predecessor's address: {'only where a release may name it (the manifest, a declaration predecessor)' if not olds else olds}")
print(f"4. manifest: {len(rows)} rows" + (f", {report['manifest']['bytes']:,} bytes" if rows else " (no release)"))
print(f"5. file index: {len(now)} files; against release 16's: {len(added)} added, {len(removed)} removed, "
      f"{len(changed)} changed, {len(new_cids)} CIDs not in release 16's index")
for p in (added + removed + changed)[:12]:
    print("     ", p)
for f in fails[:30]:
    print("  FAIL", f)
print(f"failures: {len(fails)}")
(BUILD / "rel17-checks.json").write_text(json.dumps(report, indent=1), encoding="utf8")
sys.exit(1 if fails else 0)
