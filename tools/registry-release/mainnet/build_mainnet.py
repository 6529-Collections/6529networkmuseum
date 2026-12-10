"""Builds release 1 of the 6529 Network Museum catalog on a new Ethereum mainnet registry: every subject the Sepolia
registry holds, at its current version, as version 1 under profile V1.3. Sends nothing, pins nothing, signs nothing.

    python build_mainnet.py --config mainnet.json

Input (paths in mainnet.json):
- sepoliaState: the Sepolia registry's state as read by the release pipeline (beta3_state.mjs): for every subject its
  versions, each with its digest, CID, label, effectiveAt and the path of its payload's bytes.
- overlayBuild (optional): a Sepolia release build not yet on the chain (records.json and payloads/). Its records
  are taken as the subjects' current versions, so the mainnet build can be previewed before that release lands.
  Each overlay record must follow the state: its prior version and prior digest are the subject's current ones.
- fileIndex: the file index of the Museum commit the catalog was built at (file-index.local.json).
- toolkit: the provenance toolkit checkout; its profile tools check every payload under profile V1.3.

What changes from the Sepolia payload, and nothing else:
- `profile` becomes PRV_PROFILE_V1.3, and the record's schema `<record_type>_V1.3`.
- `revision`, by mainnet.json's lineage. With "migration" (the default) it becomes {reason: migration, summary},
  the reason profile docs/core.md gives for a subject carried into a successor registry (it keeps its ns, so its
  subject ID, and starts at version 1); the summary names the version on the predecessor. With "fresh" it becomes
  {reason: initial}. Either way a Sepolia `corrects` pin goes: a version 1 corrects nothing on its own registry.
- the registry declaration is the new registry's own (`initial`): `body.registry` and `about` name the mainnet
  registry, `body.profile_version` PRV_PROFILE_V1.3, the name drops "(Sepolia test)", and `effective_at` is
  00:00:00 UTC on the deployment day (deployDay). With "migration", `body.predecessor` is the Sepolia registry; with
  "fresh", the declaration has no predecessor.

Gates (exit 1 on any failure; the output folder is replaced only when every gate passes):
- every source payload's bytes hash to the digest and raw CID its version holds on Sepolia (or the overlay names);
- one version 1 per subject, every subject of the state and the overlay; subject IDs derive from ns, record type
  and local ID;
- every payload passes the toolkit's profile checker under its V1.3 envelope on the mainnet registry;
- each payload equals its source except the fields above; status, kind, body, about, evidence, ext and effective_at
  are kept (the declaration's effective_at excepted);
- the Sepolia registry's address only in the declaration's predecessor ("migration") or nowhere ("fresh"); no
  GitHub address of the Museum repository;
- every subject reference {record_type, local_id} resolves to a subject of the build;
- labels within 256 bytes (contract v1.0.0); effective_at between 1 and 2^40 - 1.

Writes under <work>/build: payloads/<local_id>.json (RFC 8785 bytes), records.json, file-index.local.json (a copy),
build-gates.json."""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import pathlib
import re
import shutil
import sys

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (Config, SEPOLIA_REGISTRY, cid_text, hx, k256, load_json, need, raw_cid,  # noqa: E402
                    subject_id, write_json)

NS = "6529networkmuseum"
OLD_PROFILE, NEW_PROFILE = "PRV_PROFILE_V1.2", "PRV_PROFILE_V1.3"
SEPOLIA_HEX = SEPOLIA_REGISTRY.rsplit(":", 1)[1]
MAX_LABEL = 256
GH_ANY = re.compile(r"github(?:usercontent)?\.com/(?:repos/)?6529-Collections/6529networkmuseum", re.I)
DECLARATION_NAME = "6529 Network Museum catalog registry"


def migration_summary(version: int) -> str:
    return (f"Moved from the predecessor registry the declaration names, where it is version {version}, "
            f"with its profile changed from V1.2 to V1.3.")


def declaration_summary(lineage: str) -> str:
    if lineage == "fresh":
        return "Declares the 6529 Network Museum catalog registry on Ethereum, contract v1.0.0."
    return ("Declares the 6529 Network Museum catalog registry on Ethereum, contract v1.0.0. It takes the catalog "
            "over from the predecessor registry on Sepolia, whose releases stay readable there.")


def flatten(v, p=""):
    out = {}
    if isinstance(v, dict):
        for k, x in v.items():
            out.update(flatten(x, f"{p}.{k}" if p else k))
    elif isinstance(v, list):
        for i, x in enumerate(v):
            out.update(flatten(x, f"{p}[{i}]"))
    else:
        out[p] = v
    return out


def subject_refs(v, at=""):
    """Every {record_type, local_id} object in a payload, with where it sits."""
    if isinstance(v, dict):
        if set(v) >= {"record_type", "local_id"} and set(v) <= {"record_type", "local_id", "ns"} \
                and isinstance(v.get("local_id"), str) and at:
            yield at, v
        for k, x in v.items():
            yield from subject_refs(x, f"{at}.{k}" if at else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from subject_refs(x, f"{at}[{i}]")


def unix(t: str) -> int:
    return int(datetime.datetime.fromisoformat(t.replace("Z", "+00:00")).timestamp())


def put_in_place(stage: pathlib.Path, out: pathlib.Path):
    old = out.with_name(out.name + ".old")
    if old.exists():
        shutil.rmtree(old)
    if out.exists():
        out.rename(old)
    stage.rename(out)
    if old.exists():
        shutil.rmtree(old)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfg = Config(a.config)
    need(cfg.registry, "mainnet.json names no registry address: run prepare_mainnet.py first")
    sys.path.insert(0, str(cfg.toolkit / "profile" / "tools"))
    import rfc8785  # noqa: E402
    import check  # noqa: E402  (the toolkit's profile checker)

    new_reg = cfg.caip_registry
    state = load_json(cfg.state)
    need(state.get("failures") == [], "the Sepolia state records failures")
    need(state["registry"].lower() == SEPOLIA_HEX, f"the state is of {state['registry']}, not {SEPOLIA_REGISTRY}")
    fails: list[str] = []

    # The current version of every subject: the state's newest, then the overlay's.
    src: dict[str, dict] = {}
    order: list[str] = []
    for lid, s in sorted(state["subjects"].items(), key=lambda kv: kv[1]["versions"][0]["sequence"]):
        v = s["versions"][-1]
        need(v["version"] == s["version"] and v["digest"] == s["digest"], f"{lid}: the state's newest version is unclear")
        src[lid] = {"subjectId": s["subjectId"], "version": v["version"], "digest": v["digest"], "cid": v["cid"],
                    "label": v["label"], "effectiveAt": v["effectiveAt"], "path": pathlib.Path(v["payload"]),
                    "from": f"Sepolia release {v['releaseId']}"}
        order.append(lid)
    commit = state["releaseBuilds"][-1]["commit"]
    catalog = None
    if cfg.overlay:
        ov = load_json(cfg.overlay / "records.json")
        need(ov["registry"] == SEPOLIA_REGISTRY, "the overlay is not a build for the Sepolia registry")
        need(ov["release"] == state["overview"]["releaseCount"] + 1,
             f"the overlay is release {ov['release']}; the state holds {state['overview']['releaseCount']} releases")
        for r in ov["records"]:
            lid = r["local_id"]
            cur = src.get(lid)
            need((cur["version"] if cur else 0) == r["priorVersion"],
                 f"{lid}: the overlay follows version {r['priorVersion']}, the state holds {cur and cur['version']}")
            if cur:
                need(r.get("priorContentHash") == cur["digest"], f"{lid}: the overlay follows another digest")
            src[lid] = {"subjectId": r["subjectId"], "version": r["version"], "digest": r["contentHash"],
                        "cid": r["rawCid"], "label": r["label"], "effectiveAt": r["effectiveAt"],
                        "path": cfg.overlay / r["payload"], "from": f"Sepolia release {ov['release']} (not sent)"}
            if not cur:
                order.append(lid)
        commit, catalog = ov["museumCommit"], ov["catalogId"]
    catalog = catalog or f"6529NM-PUBCAT-{commit}"
    fidx = cfg.file_index.read_bytes()
    need(json.loads(fidx).get("catalog") == catalog, f"the file index is not the index of catalog {catalog}")

    deploy_at = f"{cfg.deploy_day}T00:00:00Z"
    need(re.fullmatch(r"\d{4}-\d\d-\d\d", cfg.deploy_day), "deployDay is not YYYY-MM-DD")
    out_dir = cfg.work / "build"
    stage = cfg.work / "build.new"
    if stage.exists():
        shutil.rmtree(stage)
    (stage / "payloads").mkdir(parents=True)
    records, payloads = [], {}
    order.remove("declaration")
    order.insert(0, "declaration")
    for lid in order:
        s = src[lid]
        b = s["path"].read_bytes()
        if hx(k256(b)) != s["digest"]:
            fails.append(f"{lid}: {s['path']} does not hash to the digest {s['digest']}")
            continue
        if hx(raw_cid(b)) != s["cid"]:
            fails.append(f"{lid}: {s['path']} is not the bytes of CID {s['cid']}")
            continue
        old = json.loads(b)
        p = copy.deepcopy(old)
        rt = p["record_type"]
        if p.get("profile") != OLD_PROFILE:
            fails.append(f"{lid}: profile {p.get('profile')}, not {OLD_PROFILE}")
            continue
        if subject_id(NS, rt, lid) != s["subjectId"] or p.get("subject", {}).get("local_id") != lid:
            fails.append(f"{lid}: the subject ID does not derive from {NS}, {rt} and the local ID")
        p["profile"] = NEW_PROFILE
        if lid == "declaration":
            body = p["body"]
            body["registry"] = new_reg
            if cfg.lineage == "migration":
                body["predecessor"] = SEPOLIA_REGISTRY
            else:
                body.pop("predecessor", None)
            body["profile_version"] = NEW_PROFILE
            body["name"] = {**body["name"], "en": DECLARATION_NAME}
            p["about"] = [{"ref": new_reg, "role": "primary"}]
            p["effective_at"] = deploy_at
            p["revision"] = {"reason": "initial", "summary": declaration_summary(cfg.lineage)}
            label = "Registry declaration"
        else:
            p["revision"] = ({"reason": "migration", "summary": migration_summary(s["version"])}
                             if cfg.lineage == "migration" else {"reason": "initial"})
            label = s["label"]
        nb = rfc8785.dumps(p)
        # Only the fields this build changes differ from the source.
        fo, fn = flatten(old), flatten(p)
        diff = {k for k in set(fo) | set(fn) if fo.get(k, "<none>") != fn.get(k, "<none>")}
        allowed = {k for k in diff if k == "profile" or k.startswith("revision.")}
        if lid == "declaration":
            allowed |= {k for k in diff if k in ("effective_at", "body.registry", "body.predecessor",
                                                 "body.profile_version", "body.name.en") or k.startswith("about")}
        if diff - allowed:
            fails.append(f"{lid}: differs from its Sepolia version at {sorted(diff - allowed)[:5]}")
        for kpath, v in fn.items():
            if isinstance(v, str) and SEPOLIA_HEX in v.lower() and not (
                    cfg.lineage == "migration" and lid == "declaration" and kpath == "body.predecessor"):
                fails.append(f"{lid}: names the Sepolia registry at {kpath}")
        if GH_ANY.search(nb.decode("utf8")):
            fails.append(f"{lid}: names the Museum repository on GitHub")
        eff = unix(p["effective_at"])
        if not 0 < eff < 1 << 40:
            fails.append(f"{lid}: effective_at out of range")
        if lid != "declaration" and eff != s["effectiveAt"]:
            fails.append(f"{lid}: effective_at {p['effective_at']} is not the Sepolia version's {s['effectiveAt']}")
        if len(label.encode()) > MAX_LABEL:
            fails.append(f"{lid}: the label is over {MAX_LABEL} bytes")
        digest = k256(nb)
        env = {"registry": new_reg, "recordType": rt, "schema": rt + "_V1.3", "subjectId": s["subjectId"],
               "version": 1, "effectiveAt": eff, "contentHash": "keccak256:" + hx(digest)}
        res = check.check_record({"envelope": env, "payload": p}, cfg.toolkit / "profile", check.ROOT)
        if res.errors:
            fails.append(f"{lid}: the V1.3 checker reports {res.errors[:3]}")
        name = f"{lid}.json"
        (stage / "payloads" / name).write_bytes(nb)
        payloads[lid] = p
        records.append({"local_id": lid, "record_type": rt, "kind": p["kind"], "schema": rt + "_V1.3",
                        "subjectId": s["subjectId"], "version": 1, "priorVersion": 0, "contentHash": hx(digest),
                        "canonicalization": "RFC8785_JCS", "rawCid": hx(raw_cid(nb)), "bytes": len(nb),
                        "effectiveAt": eff, "label": label, "payload": f"payloads/{name}",
                        "reason": p["revision"]["reason"], "status": p.get("status"),
                        "sepolia": {"version": s["version"], "digest": s["digest"], "from": s["from"]}})
    # Every subject reference resolves inside the build.
    have = {(r["record_type"], r["local_id"]) for r in records}
    unresolved = sorted({(at.split("[")[0], v["record_type"], v["local_id"]) for lid, p in payloads.items()
                         for at, v in subject_refs(p) if (v["record_type"], v["local_id"]) not in have})
    if unresolved:
        fails.append(f"{len(unresolved)} subject references resolve to no subject of the build: {unresolved[:5]}")
    want = len(set(state["subjects"]) | (set(r["local_id"] for r in load_json(cfg.overlay / "records.json")["records"])
                                         if cfg.overlay else set()))
    if len(records) != want or len({r["subjectId"] for r in records}) != len(records):
        fails.append(f"{len(records)} records for {want} subjects, or a subject twice")
    gates = {"records": len(records), "subjects": want, "registry": new_reg, "museumCommit": commit,
             "catalogId": catalog, "sepoliaBlock": state["block"], "overlay": str(cfg.overlay) if cfg.overlay else None,
             "checker": str(cfg.toolkit), "failures": fails}
    if fails:
        write_json(cfg.work / "build-gates.failed.json", gates)
        print("\n".join(fails[:40]))
        sys.exit(f"STOP: {len(fails)} gate failures; the last good build is unchanged")
    (stage / "file-index.local.json").write_bytes(fidx)
    write_json(stage / "records.json", {
        "$comment": "Release 1 of the 6529 Network Museum catalog on the Ethereum mainnet registry: every subject of "
                    "the Sepolia registry at its current version, as version 1 under profile V1.3 (build_mainnet.py).",
        "chainId": cfg.chain_id, "registry": new_reg, "lineage": cfg.lineage,
        "predecessor": SEPOLIA_REGISTRY if cfg.lineage == "migration" else None, "profile": NEW_PROFILE,
        "museumCommit": commit, "catalogId": catalog, "sepoliaBlock": state["block"], "release": 1,
        "declarationAt": deploy_at, "records": records})
    write_json(stage / "build-gates.json", gates)
    put_in_place(stage, out_dir)
    total = sum(r["bytes"] for r in records)
    by_reason = {x: sum(r["reason"] == x for r in records) for x in ("initial", "migration")}
    print(f"build ({cfg.lineage}): {len(records)} records for {new_reg} (Museum {commit[:8]}, Sepolia block {state['block']}"
          f"{', overlay ' + cfg.overlay.name if cfg.overlay else ''}); {by_reason}; payloads {total:,} bytes; "
          f"V1.3 checker 0 errors; gates passed")


if __name__ == "__main__":
    main()
