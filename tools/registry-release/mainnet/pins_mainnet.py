"""Lists exactly what release 1 on the mainnet registry needs on 6529 IPFS that no earlier pin covers. Uploads nothing.

    python pins_mainnet.py --config mainnet.json --sepolia-folder S [--gateway-check]

Release 1's content is addressed by CID:
- the 3,676-odd payloads (raw CIDv1 of each payload's RFC 8785 bytes): new bytes, since every payload names profile
  V1.3, so none can be pinned yet. Each payload's CID must be the one plan.json gives its record;
- the manifest (plan.json's manifestCid; over 1 MiB it is the UnixFS root of 1 MiB raw leaves, which the 6529 add
  endpoint makes with cid-version=1, raw-leaves=true, chunker=size-1048576);
- the file index (plan.json's rootCid) and every file it lists, and every folder a payload names (folders.json);
- the documents the registrations name by CID: the 9 profile V1.3 schemas, as their RFC 8785 bytes, and the 3
  canonicalization pages, written to <work>/pins/registration for the upload; those no pin record covers count with
  the release;
- every CID a payload's evidence names (`ref` ipfs://<CID> or `content.cid`): the sources a record cites. Those no
  earlier pin covers, and that are no file or folder the release pins, are the artists' media; they are listed for
  the owner and are not counted or pinned with the release.

The pinned set is the one the Sepolia pipeline keeps in S (or a copy of it): every pinned.json of the Sepolia
releases, and the file index of the newest release with a pinned.json. Read only. With --gateway-check, each item the pinned set does not cover, and the
12 registration documents, is also read from media.6529.io (a GET of its first byte, 8 seconds at most): an item served
there is listed as served, which a pin on the 6529 service still has to keep. An item no node holds times out.

Writes <work>/pins/pin-list.json and prints the totals."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402
from common import Config, hx, load_json, need, toolkit_check, write_json  # noqa: E402

GATEWAY = "https://media.6529.io/ipfs/"


def pinned_sets(S: pathlib.Path) -> tuple[set, set, list[str]]:
    """(file and item CIDs, folder CIDs, the files read) from the Sepolia pipeline's pin records."""
    cids, folders, read = set(), set(), []
    for p in [S / "pin-catalog" / "pinned.json", S / "museum-v12" / "pinned.json", S / "museum-r3-chain" / "pinned.json"]:
        if p.exists():
            cids |= set(json.loads(p.read_text()).values())
            read.append(str(p))
    for p in sorted(S.glob("museum-b3*-chain/pinned.json")):
        d = json.loads(p.read_text())
        cids |= {v for k, v in d.items() if not k.startswith("folder:")}
        folders |= {k[len("folder:"):] for k in d if k.startswith("folder:")}
        read.append(str(p))
    # The file index of the newest release with a pin record: its pins kept every file it lists.
    pinned = [p.parent.name[:-len("-chain")] for p in S.glob("museum-b3*-chain/pinned.json")]
    newest = max(pinned, key=lambda n: int(n[len("museum-b3r"):]) if n.startswith("museum-b3r") else 1, default=None)
    idx = S / newest / "build" / "file-index.json" if newest else None
    if idx and idx.exists():
        cids |= {e["cid"] for e in json.loads(idx.read_text())["files"].values()}
        read.append(str(idx))
    return cids, folders, read


def payload_items(build: pathlib.Path, recs: list[dict], plan: dict, known: set) -> list[dict]:
    """Each payload of the build with its raw CID, which must be the CID plan.json gives its record: the list is of what
    the release sends, so a payload changed after the plan stops it."""
    planned = {r["path"]: r["cid"] for r in plan["records"]}
    need(sorted(planned) == sorted(r["local_id"] for r in recs),
         "the build and plan.json list other records: plan again")
    out = []
    for r in recs:
        b = (build / r["payload"]).read_bytes()
        raw = unixfs.raw_cid(b)
        need(hx(raw) == planned[r["local_id"]],
             f"{r['local_id']}: the payload is not the one plan.json names: build and plan again")
        cid = unixfs.cid_text(raw)
        out.append({"local_id": r["local_id"], "cid": cid, "bytes": len(b), "pinnedBefore": cid in known})
    return out


def registration_documents(toolkit: pathlib.Path, prof: dict, known: set, jcs, out: pathlib.Path) -> list[dict]:
    """The documents the registrations name by CID: the profile's V1.3 schemas as their RFC 8785 bytes (jcs), and its
    canonicalization pages. Each must give its CID. Their bytes are written to out for the upload, and pinnedBefore
    says whether a pin record covers them."""
    out.mkdir(parents=True, exist_ok=True)
    docs = [(s["literal"], s["documentCid"], jcs(json.loads((toolkit / "profile" / s["file"]).read_bytes())), ".json")
            for s in prof["schemas"] if s["literal"].endswith("_V1.3")]
    docs += [(c["literal"], c["specCid"], (toolkit / "profile" / c["spec"]).read_bytes(), ".md")
             for c in prof["canonicalizations"]]
    items = []
    for literal, cid, b, ext in docs:
        need(unixfs.cid_text(unixfs.file_node(b)[0]) == cid, f"{literal}: the toolkit's bytes do not give {cid}")
        f = out / (literal + ext)
        f.write_bytes(b)
        items.append({"literal": literal, "cid": cid, "bytes": len(b), "file": str(f), "pinnedBefore": cid in known})
    return items


def served(cid: str) -> str:
    req = urllib.request.Request(GATEWAY + cid, headers={"Range": "bytes=0-0", "user-agent": "6529-museum-release"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            return "served" if r.status in (200, 206) else f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}"
    except Exception as e:  # noqa: BLE001
        return type(e).__name__


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--sepolia-folder", required=True, help="the Sepolia release pipeline's folder (read only)")
    ap.add_argument("--gateway-check", action="store_true")
    a = ap.parse_args()
    cfg = Config(a.config)
    toolkit_check(cfg)   # the toolkit's profile.json and rfc8785 make the registration documents
    S = pathlib.Path(a.sepolia_folder)
    build, plan_dir = cfg.work / "build", cfg.work / "plan"
    plan = load_json(plan_dir / "plan.json")
    recs = load_json(build / "records.json")["records"]
    known, known_folders, read = pinned_sets(S)
    out = {"pinnedSetsRead": read, "gateway": GATEWAY if a.gateway_check else None}
    pays = payload_items(build, recs, plan, known)
    # manifest and index
    mb = (plan_dir / "manifest.json").read_bytes()
    need(unixfs.cid_text(unixfs.file_node(mb)[0]) == plan["manifestCid"], "manifest.json does not give plan.json's CID")
    ib = (build / "file-index.local.json").read_bytes()
    need(unixfs.cid_text(unixfs.file_node(ib)[0]) == plan["rootCid"], "the file index does not give plan.json's rootCid")
    out["manifest"] = {"cid": plan["manifestCid"], "bytes": len(mb), "layout": "raw" if len(mb) <= 1 << 20 else
                       "UnixFS, 1 MiB raw leaves", "file": str(plan_dir / "manifest.json"), "pinnedBefore": plan["manifestCid"] in known}
    out["fileIndex"] = {"cid": plan["rootCid"], "bytes": len(ib), "file": str(build / "file-index.local.json"),
                        "pinnedBefore": plan["rootCid"] in known}
    # files and folders, from the Sepolia build whose index this is
    fb = cfg.files_build
    files = load_json(fb / "files.json")
    index = json.loads(ib)["files"]
    new_files = [{"path": p, "cid": e["cid"], "bytes": e["bytes"], "sha256": e["sha256"]}
                 for p, e in sorted(index.items()) if e["cid"] not in known]
    need(all(p in files for p in index), "the file index lists a file that files.json does not")
    folders = load_json(fb / "folders.json") if (fb / "folders.json").exists() else {}
    new_folders = [{"name": k, "cid": f["cid"], "commit": f["commit"], "path": f["path"]}
                   for k, f in sorted(folders.items()) if f["cid"] not in known_folders]
    # evidence: every CID a payload cites. Those no pin record covers are listed for the owner, apart from the
    # release's own files and folders and every folder pinned before: they are the artists' media, which the release
    # does not pin.
    cited = {}
    for r in recs:
        for e in json.loads((build / r["payload"]).read_bytes()).get("evidence") or []:
            ref, c = e.get("ref"), e.get("content") if isinstance(e.get("content"), dict) else {}
            for cid in {ref[len("ipfs://"):] if isinstance(ref, str) and ref.startswith("ipfs://") else None, c.get("cid")}:
                if cid:
                    cited.setdefault(cid, {"cid": cid, "bytes": c.get("bytes") if c.get("cid") == cid else None,
                                           "citedBy": r["local_id"]})
    covered = known | known_folders | {f["cid"] for f in folders.values()} | {f["cid"] for f in new_files}
    new_cited = [v for k, v in sorted(cited.items()) if k not in covered]
    # registration documents
    prof = load_json(cfg.toolkit / "profile" / "profile.json")
    sys.path.insert(0, str(cfg.toolkit / "profile" / "tools"))
    import rfc8785  # noqa: E402  (the toolkit's)
    regdocs = registration_documents(cfg.toolkit, prof, known, rfc8785.dumps, cfg.work / "pins" / "registration")
    new_regdocs = [d for d in regdocs if not d["pinnedBefore"]]
    out.update({"payloads": {"count": len(pays), "bytes": sum(p["bytes"] for p in pays),
                             "pinnedBefore": sum(p["pinnedBefore"] for p in pays),
                             "items": [p for p in pays]},
                "files": {"inIndex": len(index), "notPinnedBefore": len(new_files),
                          "bytes": sum(f["bytes"] for f in new_files), "items": new_files},
                "folders": {"named": len(folders), "notPinnedBefore": len(new_folders), "items": new_folders},
                "evidence": {"cited": len(cited), "notPinnedBefore": len(new_cited), "items": new_cited},
                "registrationDocuments": regdocs})
    if a.gateway_check:
        items = ([("payload", p["cid"]) for p in pays[:3]] + [("manifest", plan["manifestCid"]), ("index", plan["rootCid"])]
                 + [("file", f["cid"]) for f in new_files] + [("folder", f["cid"]) for f in new_folders]
                 + [("evidence", f["cid"]) for f in new_cited]
                 + [("registration", d["cid"]) for d in regdocs])
        with concurrent.futures.ThreadPoolExecutor(16) as ex:
            res = dict(zip([c for _, c in items], ex.map(served, [c for _, c in items])))
        out["gatewayCheck"] = {"note": "the first 3 payloads, the manifest, the index, every file and folder no pin "
                                       "record covers, and the 12 registration documents",
                               "results": {c: res[c] for _, c in items}}
        for d in regdocs:
            d["gateway"] = res[d["cid"]]
        for f in new_files + new_cited:
            f["gateway"] = res[f["cid"]]
        out["fileIndex"]["gateway"] = res[plan["rootCid"]]
        out["manifest"]["gateway"] = res[plan["manifestCid"]]
    (cfg.work / "pins").mkdir(parents=True, exist_ok=True)
    to_pin = (len(pays) - out["payloads"]["pinnedBefore"]) + (not out["manifest"]["pinnedBefore"]) \
        + (not out["fileIndex"]["pinnedBefore"]) + len(new_files) + len(new_folders) + len(new_regdocs)
    tot = out["payloads"]["bytes"] + len(mb) * (not out["manifest"]["pinnedBefore"]) \
        + len(ib) * (not out["fileIndex"]["pinnedBefore"]) + out["files"]["bytes"] \
        + sum(d["bytes"] for d in new_regdocs)
    out["toPin"] = {"items": to_pin, "bytes": tot, "note": "payloads, the manifest, the file index, files, folders and "
                                                           "registration documents no pin record covers; the folders' "
                                                           "bytes are their files'"}
    write_json(cfg.work / "pins" / "pin-list.json", out)
    print(f"to pin with the release: {len(pays) - out['payloads']['pinnedBefore']} payloads ({out['payloads']['bytes']:,} "
          f"bytes), the manifest {plan['manifestCid']} ({len(mb):,} bytes, {out['manifest']['layout']}), the file index "
          f"{'(pinned before)' if out['fileIndex']['pinnedBefore'] else plan['rootCid'] + f' ({len(ib):,} bytes)'}, "
          f"{len(new_files)} files ({out['files']['bytes']:,} bytes), {len(new_folders)} folders and "
          f"{len(new_regdocs)} registration documents ({sum(d['bytes'] for d in new_regdocs):,} bytes, in "
          f"{cfg.work / 'pins' / 'registration'}): {to_pin:,} items, {tot:,} bytes")
    print(f"for the owner, not pinned with the release: {len(new_cited)} of {len(cited):,} cited evidence CIDs that no "
          f"pin record covers (pin-list.json, evidence.items)")
    if a.gateway_check:
        bad = [d["literal"] for d in regdocs if d["gateway"] != "served"]
        print(f"registration documents served by media.6529.io: {12 - len(bad)} of 12{'; not served: ' + ', '.join(bad) if bad else ''}")


if __name__ == "__main__":
    main()
