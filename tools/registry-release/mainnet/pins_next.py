"""Lists what a later release (N > 1) on the mainnet registry needs on 6529 IPFS, and the folder that announces it.
Uploads nothing, pins nothing.

    python pins_next.py --config next.json

To pin with the release:
- its payloads: the raw CID of each payload's RFC 8785 bytes, which must be the CID plan.json gives its record;
- the manifest and the file index, under plan.json's manifestCid and rootCid (UnixFS with 1 MiB raw leaves above
  1 MiB, as the 6529 add endpoint makes them);
- every file the index lists whose CID no earlier mainnet release's file index lists: the files that changed or
  were added since. The others are pinned with the release that first listed them, and must have the size and
  SHA-256 that release's index gave them.

The evidence CIDs the release's payloads cite that no earlier release's payload cites, and that are no file of the
index, are listed apart for the owner: the release does not pin them.

6529's IPFS node announces only what its MFS holds, so a release is announced through one folder that links what
it publishes, as release 1's folder /6529-museum/mainnet/release-1 does: manifest.json, file-index.json,
files/<path> for every file the index lists, and records/<subject_id>.json for each payload of the release. Every
entry links a CID the pins above or an earlier release hold; nothing is added twice.

Writes <work>/pins/pin-list.json (the items, their sizes, CIDs and SHA-256) and <work>/pins/mfs.tsv (each folder
path and the CID it links, tab-separated, in path order), and prints the totals."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402
from build_next import NextConfig  # noqa: E402
from common import git_objects, hx, load_json, need, write_json  # noqa: E402


def cited(payload: dict) -> set[str]:
    out = set()
    for e in payload.get("evidence") or []:
        ref, c = e.get("ref"), e.get("content") if isinstance(e.get("content"), dict) else {}
        if isinstance(ref, str) and ref.startswith("ipfs://"):
            out.add(ref[len("ipfs://"):].split("/")[0])
        if c.get("cid"):
            out.add(c["cid"])
    return out


def file_bytes(cfg: NextConfig, paths: list[str]) -> dict[str, bytes | None]:
    """The bytes of each listed file, from where gateway_mainnet.mjs reads them."""
    files = load_json(cfg.files_build / "files.json")
    meta = load_json(cfg.files_build / "records.json")
    names, git_paths, out = [], [], {}
    for p in paths:
        f = files.get(p) or {}
        if f.get("git_blob"):
            git_paths.append(p)
            names.append(f["git_blob"])
        elif f.get("origin") in ("museum", "museum-media"):
            git_paths.append(p)
            names.append(f"{f.get('commit') or meta['museumCommit']}:{f.get('repo_path') or p}")
        else:
            x = cfg.files_build / "extra" / p
            out[p] = x.read_bytes() if x.is_file() else None
    for p, b in zip(git_paths, git_objects(cfg.museum_repo or meta["museumRepo"], names)):
        f = files[p]
        if b is not None and p.endswith(".md") and not f.get("git_blob"):
            b = b.replace(b"\r\n", b"\n")
        out[p] = b
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfg = NextConfig(a.config)
    N = cfg.release
    build, plan_dir = cfg.work / "build", cfg.work / "plan"
    plan = load_json(plan_dir / "plan.json")
    recs = load_json(build / "records.json")["records"]
    planned = {r["path"]: r for r in plan["records"]}
    need(sorted(planned) == sorted(r["local_id"] for r in recs), "the build and plan.json list other records")
    payloads, mfs = [], {}
    for r in recs:
        b = (build / r["payload"]).read_bytes()
        cid = unixfs.raw_cid(b)
        need(hx(cid) == planned[r["local_id"]]["cid"], f"{r['local_id']}: the payload is not the one plan.json names")
        payloads.append({"local_id": r["local_id"], "cid": unixfs.cid_text(cid), "bytes": len(b),
                         "sha256": hashlib.sha256(b).hexdigest()})
        mfs[f"records/{r['subjectId'].lower()}.json"] = unixfs.cid_text(cid)
    mb = (plan_dir / "manifest.json").read_bytes()
    ib = (build / "file-index.local.json").read_bytes()
    need(unixfs.cid_text(unixfs.file_node(mb)[0]) == plan["manifestCid"], "manifest.json does not give its CID")
    need(unixfs.cid_text(unixfs.file_node(ib)[0]) == plan["rootCid"], "the file index does not give plan.json's rootCid")
    mfs["manifest.json"], mfs["file-index.json"] = plan["manifestCid"], plan["rootCid"]
    index = json.loads(ib)["files"]
    earlier, earlier_cited, last = {}, set(), {}
    for work in cfg.previous:
        last = load_json(work / "build" / "file-index.local.json")["files"]
        for e in last.values():
            earlier.setdefault(e["cid"], (e["bytes"], e["sha256"]))
        for r in load_json(work / "build" / "records.json")["records"]:
            earlier_cited |= cited(json.loads((work / "build" / r["payload"]).read_bytes()))
    for p, e in index.items():
        need(e["cid"] not in earlier or earlier[e["cid"]] == (e["bytes"], e["sha256"]),
             f"{p}: an earlier index gives its CID {e['cid']} another size or SHA-256")
    new_paths = sorted(p for p, e in index.items() if e["cid"] not in earlier)
    moved = {"changed": sorted(p for p in index if p in last and last[p]["cid"] != index[p]["cid"]),
             "added": sorted(p for p in index if p not in last), "removed": sorted(p for p in last if p not in index)}
    got = file_bytes(cfg, new_paths)
    new_files = []
    for p in new_paths:
        e, b = index[p], got.get(p)
        need(b is not None and len(b) == e["bytes"] and hashlib.sha256(b).hexdigest() == e["sha256"]
             and unixfs.cid_text(unixfs.file_node(b)[0]) == e["cid"], f"{p}: the bytes are not the index entry's")
        new_files.append({"path": p, "cid": e["cid"], "bytes": e["bytes"], "sha256": e["sha256"]})
    for p, e in index.items():
        mfs[f"files/{p}"] = e["cid"]
    now_cited = set()
    for r in recs:
        now_cited |= cited(json.loads((build / r["payload"]).read_bytes()))
    index_cids = {e["cid"] for e in index.values()}
    unpinned_cited = sorted(now_cited - earlier_cited - index_cids - {p["cid"] for p in payloads})
    out = {"release": N, "registry": plan["registry"], "museumCommit": plan["museumCommit"],
           "payloads": {"count": len(payloads), "bytes": sum(p["bytes"] for p in payloads), "items": payloads},
           "manifest": {"cid": plan["manifestCid"], "bytes": len(mb), "sha256": hashlib.sha256(mb).hexdigest(),
                        "file": str(plan_dir / "manifest.json")},
           "fileIndex": {"cid": plan["rootCid"], "bytes": len(ib), "sha256": hashlib.sha256(ib).hexdigest(),
                         "file": str(build / "file-index.local.json")},
           "files": {"inIndex": len(index), "notInAnEarlierIndex": len(new_files),
                     "bytes": sum(f["bytes"] for f in new_files), "items": new_files},
           "evidenceForTheOwner": {"note": "cited by this release's payloads, by no earlier release's, and no file "
                                           "of the index: not pinned with the release", "items": unpinned_cited},
           "mfs": {"folder": f"/6529-museum/mainnet/release-{N}", "entries": len(mfs)}}
    total = out["payloads"]["bytes"] + len(mb) + len(ib) + out["files"]["bytes"]
    out["toPin"] = {"items": len(payloads) + 2 + len(new_files), "bytes": total}
    (cfg.work / "pins").mkdir(parents=True, exist_ok=True)
    write_json(cfg.work / "pins" / "pin-list.json", out)
    (cfg.work / "pins" / "mfs.tsv").write_bytes("".join(f"{k}\t{mfs[k]}\n" for k in sorted(mfs)).encode("utf8"))
    print(f"to pin with release {N}: {len(payloads)} payloads ({out['payloads']['bytes']:,} bytes), the manifest "
          f"{plan['manifestCid']} ({len(mb):,} bytes), the file index {plan['rootCid']} ({len(ib):,} bytes) and "
          f"{len(new_files)} files no earlier index lists ({out['files']['bytes']:,} bytes): "
          f"{out['toPin']['items']} items, {total:,} bytes")
    print(f"against release {N - 1}'s index: {len(moved['changed'])} paths with a new CID, {len(moved['added'])} added, "
          f"{len(moved['removed'])} removed")
    for k in ("changed", "added", "removed"):
        for p in moved[k]:
            print(f"  {k} {p}")
    for f in new_files:
        print(f"  {f['path']} {f['cid']} ({f['bytes']:,} bytes)")
    print(f"MFS folder {out['mfs']['folder']}: {len(mfs):,} entries (pins/mfs.tsv); evidence CIDs for the owner, not "
          f"pinned: {len(unpinned_cited)}")


if __name__ == "__main__":
    main()
