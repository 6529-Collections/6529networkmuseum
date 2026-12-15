"""Plans a later release on the mainnet registry from build_next.py's output: the release manifest with its token map,
the release header, one publish record per version with its expected prior version, and the transactions that carry
them. Sends nothing, pins nothing, signs nothing.

    python plan_next.py --config next.json

The manifest has release 1's format and members (kind, registry, profile, catalog, museum_commit, root_cid,
records, tokens), with one row per version of this release: its local ID, record type, subject ID, version, digest
and CID. `tokens` is the toolkit's buildTokenIndex over this release's payloads (profile docs/token-index.md: a
release's map lists the tokens its own records name). Its bytes are RFC 8785. A manifest or file index over 1 MiB
takes the CID of its UnixFS layout, as in release 1.

Each publish record carries its expected prior version: the subject's current version, or 0 for a new subject. The
registry refuses a record whose subject is at another version (VersionMismatch), so a record cannot land twice or on
a version this build did not compare with. Batches are packed under targetGas as plan_mainnet.py packs them, and
publish_next.py estimates each on the chain before it sends it.

It stops unless the build is release N of mainnet.json's registry, made with the toolkit as it is now, and unless
the release label, the manifest, plan.json and the file index's own text name neither Sepolia nor the Museum
repository on GitHub.

Writes <work>/plan/: manifest.json, tokens.json and plan.json (header, records, batches, call data, the previous
releases' manifest digests, the first sequence and the toolkit's commit and dist hash), and prints plan.json's
SHA-256, which publish_next.py shows before it asks for the password."""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import subprocess
import sys

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402
from build_next import NextConfig  # noqa: E402
from common import (JCS_ID, RECORD, RELEASE_INPUT, call_data, cid_text, hx, k256, load_json, need,  # noqa: E402
                    published_problem, toolkit_check, toolkit_info, unhex)
from plan_mainnet import MAX_LABEL, pack  # noqa: E402


def record_tuple(r: dict):
    return (unhex(r["subjectId"]), k256(r["recordType"].encode()), unhex(r["schemaId"]), (1, unhex(r["digest"]), JCS_ID),
            r["effectiveAt"], unhex(r["cid"]), b"\x00" * 32, r["label"], r["expectedVersion"])


def publish_data(release: int, records: list[dict]) -> str:
    return call_data(f"publish(uint32,{RECORD}[])", ["uint32", RECORD + "[]"],
                     [release, [record_tuple(r) for r in records]])


def seal_data(release: int, n: int) -> str:
    return call_data("sealRelease(uint32,uint32)", ["uint32", "uint32"], [release, n])


def release_label(commit: str, release: int) -> str:
    return f"6529 Network Museum catalog 6529NM-PUBCAT-{commit[:7]}, profile V1.3, release {release}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfg = NextConfig(a.config)
    toolkit_check(cfg)
    sys.path.insert(0, str(cfg.toolkit / "profile" / "tools"))
    import rfc8785  # noqa: E402
    N = cfg.release
    build = cfg.work / "build"
    src = load_json(build / "records.json")
    need(src["registry"] == cfg.caip_registry and src["profile"] == "PRV_PROFILE_V1.3" and src["release"] == N,
         f"the build is release {src['release']} of {src['registry']}: not release {N} of {cfg.caip_registry}")
    toolkit = toolkit_info(cfg.toolkit)
    need({k: toolkit[k] for k in ("commit", "distSha256")} == {k: src["toolkit"][k] for k in ("commit", "distSha256")},
         "the build was made with another toolkit: build again")
    prev = [load_json(pathlib.Path(p["work"]) / "plan" / "plan.json") for p in src["previous"]]
    need([p["release"] for p in prev] == list(range(1, N)), "the build's previous releases are not 1 to N-1")
    for p, q in zip(prev, src["previous"]):
        need(p["manifestDigest"] == q["manifestDigest"], f"release {p['release']}'s plan.json changed since the build")
    first_sequence = sum(p["recordCount"] for p in prev) + 1
    prof = load_json(cfg.toolkit / "profile" / "profile.json")
    ids = {x["literal"]: x["id"] for x in prof["recordTypes"] + prof["schemas"]}
    commit = src["museumCommit"]
    root_bytes = (build / "file-index.local.json").read_bytes()
    root_cid = unixfs.file_node(root_bytes)[0]
    records, rows = [], []
    for r in src["records"]:
        lid = r["local_id"]
        b = (build / r["payload"]).read_bytes()
        cid = unixfs.raw_cid(b)
        need(hx(cid) == r["rawCid"] and hx(k256(b)) == r["contentHash"], f"{lid}: the payload is not the build's")
        need(r["schema"].endswith("_V1.3") and hx(k256(r["schema"].encode())) == ids[r["schema"]],
             f"{lid}: {r['schema']} is not a V1.3 schema of the toolkit's profile.json")
        need(len(r["label"].encode()) <= MAX_LABEL, f"{lid}: the label is over {MAX_LABEL} bytes")
        need(0 < r["effectiveAt"] < 1 << 40, f"{lid}: effectiveAt out of range")
        need(r["version"] == r["priorVersion"] + 1, f"{lid}: version {r['version']} does not follow {r['priorVersion']}")
        records.append({"path": lid, "recordType": r["record_type"], "subjectId": r["subjectId"],
                        "schemaId": ids[r["schema"]], "digest": r["contentHash"], "effectiveAt": r["effectiveAt"],
                        "cid": hx(cid), "label": r["label"], "reason": r["reason"], "version": r["version"],
                        "expectedVersion": r["priorVersion"], "priorDigest": r["priorDigest"]})
        rows.append({"local_id": lid, "record_type": r["record_type"], "subject_id": r["subjectId"],
                     "version": r["version"], "digest": r["contentHash"], "cid": cid_text(cid)})
    need(records, "the build holds no record")
    need(len({x["subjectId"] for x in records}) == len(records), "two records name the same subject")
    plan_dir = cfg.work / "plan"
    plan_dir.mkdir(parents=True, exist_ok=True)
    tok_file = plan_dir / "tokens.json"
    t = subprocess.run(["node", str(HERE / "tokens_mainnet.mjs"), str(build), str(cfg.toolkit), str(tok_file)],
                       capture_output=True, text=True)
    print(t.stdout.strip() or t.stderr.strip())
    need(t.returncode == 0, "the token map did not build")
    manifest = {"kind": "6529-provenance release manifest v1", "registry": cfg.caip_registry,
                "profile": "PRV_PROFILE_V1.3", "catalog": src["catalogId"], "museum_commit": commit,
                "root_cid": cid_text(root_cid), "records": rows, "tokens": load_json(tok_file)}
    mjcs = rfc8785.dumps(manifest)
    m_cid = unixfs.file_node(mjcs)[0]
    label = release_label(commit, N)
    need(len(label.encode()) <= MAX_LABEL, "the release label is over 256 bytes")
    header = (m_cid, (1, k256(mjcs), JCS_ID), root_cid, b"\x00" * 32, bytes.fromhex(commit), label)
    open_release = call_data(f"openRelease({RELEASE_INPUT})", [RELEASE_INPUT], [header])
    batches = pack(records, cfg.target_gas)
    by_path = {r["path"]: r for r in records}
    for bt in batches:
        bt["data"] = publish_data(N, [by_path[p] for p in bt["paths"]])
        bt["calldataBytes"] = (len(bt["data"]) - 2) // 2
    plan = {"chainId": cfg.chain_id, "registry": cfg.caip_registry, "address": cfg.registry, "owner": cfg.owner,
            "publisher": cfg.publisher, "release": N, "firstSequence": first_sequence, "museumCommit": commit,
            "catalogId": src["catalogId"], "label": label, "lineage": cfg.lineage,
            "previous": [{"release": p["release"], "manifestDigest": p["manifestDigest"], "label": p["label"],
                          "recordCount": p["recordCount"]} for p in prev],
            "toolkit": toolkit, "manifestDigest": hx(k256(mjcs)), "manifestCid": cid_text(m_cid),
            "manifestBytes": len(mjcs), "manifestSha256": hashlib.sha256(mjcs).hexdigest(),
            "rootCid": cid_text(root_cid), "rootBytes": len(root_bytes),
            "rootSha256": hashlib.sha256(root_bytes).hexdigest(),
            "openRelease": open_release, "seal": seal_data(N, len(records)), "recordCount": len(records),
            "targetGas": cfg.target_gas, "records": records, "batches": batches}
    pb = json.dumps(plan, indent=1).encode()
    for name, text in (("the release label", label), ("manifest.json", mjcs.decode("utf8")),
                       ("plan.json", pb.decode("utf8")), ("the file index", root_bytes.decode("utf8"))):
        why = published_problem(text, True)
        need(not why, f"{name} {why}")
    (plan_dir / "manifest.json").write_bytes(mjcs)
    (plan_dir / "plan.json").write_bytes(pb)
    print(f"plan: release {N} of {cfg.caip_registry}: {len(records)} records "
          f"({sum(r['expectedVersion'] > 0 for r in records)} new versions, "
          f"{sum(r['expectedVersion'] == 0 for r in records)} new subjects) in {len(batches)} publish "
          f"transaction{'s' if len(batches) > 1 else ''}, sequences {first_sequence:,} to "
          f"{first_sequence + len(records) - 1:,}, plus openRelease and sealRelease")
    print(f"manifest {plan['manifestCid']} ({len(mjcs):,} bytes); file index {plan['rootCid']} "
          f"({len(root_bytes):,} bytes); label \"{label}\"")
    print(f"plan.json sha256 {hashlib.sha256(pb).hexdigest()}")


if __name__ == "__main__":
    main()
