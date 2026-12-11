"""Plans release 1 on the mainnet registry from build_mainnet.py's output: the release manifest with its token map,
the release header, one publish record per subject with expectedVersion 0, and the transactions that carry them.
Sends nothing, pins nothing, signs nothing.

    python plan_mainnet.py --config mainnet.json

The manifest has the Sepolia releases' format and members (kind, registry, predecessor unless the lineage is
"fresh", profile, catalog, museum_commit, root_cid, records), each row with its local ID, record type, subject ID,
version, digest and CID, and the V1.3 `tokens` member from the toolkit's buildTokenIndex. Its bytes are RFC 8785. A manifest or file index
over 1 MiB takes the CID of its UnixFS layout (CIDv1, raw leaves, 1 MiB chunks), as the 6529 IPFS add endpoint
makes it; the release header names that CID.

Batches: records in build order, packed so each publish transaction's gas, by the model below, stays under
targetGas (mainnet.json, default 15,000,000, against the 16,777,216 cap of EIP-7825). In the fork rehearsal of 10
December 2026, each of the 47 batches used 1.3% to 2.4% less gas than the model gave it, and at most 14,764,780.
publish_mainnet.py estimates every batch on the chain before sending it and splits one that is over the target,
so the model only sets the starting sizes.

It stops unless the build is for mainnet.json's lineage and deployDay and was made with the toolkit as it is now,
and, with lineage "fresh", unless the release label, the manifest, plan.json and the file index's own text name no
Sepolia (common.TESTNET); none may name the Museum repository on GitHub. The files the index lists are not read here
(prepare_mainnet.py reports on them).

Writes <work>/plan/: manifest.json (the bytes to pin), plan.json (header, records, batches, calldata, the lineage,
deployDay, declarationAt and the toolkit's commit and dist hash), and prints plan.json's SHA-256, which
publish_mainnet.py shows before it asks for the password."""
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
from common import (JCS_ID, RECORD, RELEASE_INPUT, SEPOLIA_REGISTRY, Config, call_data, cid_text, hx, k256,  # noqa: E402
                    load_json, need, published_problem, toolkit_check, toolkit_info, unhex, write_json)

RELEASE = 1
MAX_LABEL = 256
# Gas of one record in a publish batch under the Osaka rules, by its label's storage words. Fitted to the fork
# rehearsal's receipts (README.md, "Rehearsal"); the first batch also carries no openRelease (that is its own
# transaction). BASE covers the transaction and the call.
BASE = 60_000
PER_RECORD = 158_000
PER_WORD = 22_200


def label_words(label: str) -> int:
    n = len(label.encode())
    return 0 if n == 0 else 1 if n <= 31 else 1 + (n + 31) // 32


def record_gas(r: dict) -> int:
    return PER_RECORD + PER_WORD * label_words(r["label"])


def record_tuple(r: dict):
    return (unhex(r["subjectId"]), k256(r["recordType"].encode()), unhex(r["schemaId"]), (1, unhex(r["digest"]), JCS_ID),
            r["effectiveAt"], unhex(r["cid"]), b"\x00" * 32, r["label"], 0)


def publish_data(records: list[dict]) -> str:
    return call_data(f"publish(uint32,{RECORD}[])", ["uint32", RECORD + "[]"], [RELEASE, [record_tuple(r) for r in records]])


def seal_data(n: int) -> str:
    return call_data("sealRelease(uint32,uint32)", ["uint32", "uint32"], [RELEASE, n])


def pack(records: list[dict], target: int) -> list[dict]:
    batches, cur, used = [], [], BASE
    for r in records:
        g = record_gas(r)
        if cur and used + g > target:
            batches.append(cur)
            cur, used = [], BASE
        cur.append(r)
        used += g
    if cur:
        batches.append(cur)
    return [{"part": i + 1, "of": len(batches), "records": len(b), "first": b[0]["path"], "last": b[-1]["path"],
             "modelGas": BASE + sum(record_gas(r) for r in b), "paths": [r["path"] for r in b]}
            for i, b in enumerate(batches)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    cfg = Config(a.config)
    toolkit_check(cfg)   # the toolkit as pinned, before any of its code is imported or run
    sys.path.insert(0, str(cfg.toolkit / "profile" / "tools"))
    import rfc8785  # noqa: E402
    build = cfg.work / "build"
    src = load_json(build / "records.json")
    need(src["registry"] == cfg.caip_registry and src["profile"] == "PRV_PROFILE_V1.3" and src["release"] == RELEASE,
         f"the build is for {src['registry']}, {src['profile']}: not release 1 of {cfg.caip_registry}; build again")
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
        records.append({"path": lid, "recordType": r["record_type"], "subjectId": r["subjectId"],
                        "schemaId": ids[r["schema"]], "digest": r["contentHash"], "effectiveAt": r["effectiveAt"],
                        "cid": hx(cid), "label": r["label"], "reason": r["reason"]})
        rows.append({"local_id": lid, "record_type": r["record_type"], "subject_id": r["subjectId"], "version": 1,
                     "digest": r["contentHash"], "cid": cid_text(cid)})
    need(len({x["subjectId"] for x in records}) == len(records), "two records name the same subject")
    plan_dir = cfg.work / "plan"
    plan_dir.mkdir(parents=True, exist_ok=True)
    tok_file = plan_dir / "tokens.json"
    t = subprocess.run(["node", str(HERE / "tokens_mainnet.mjs"), str(build), str(cfg.toolkit), str(tok_file)],
                       capture_output=True, text=True)
    print(t.stdout.strip() or t.stderr.strip())
    need(t.returncode == 0, "the token map did not build")
    need(src.get("lineage", "migration") == cfg.lineage, "the build was made with another lineage: build again")
    need(src.get("declarationAt") == f"{cfg.deploy_day}T00:00:00Z" and src.get("deployDay") == cfg.deploy_day,
         f"the build is for deployDay {src.get('deployDay')}, not mainnet.json's {cfg.deploy_day}: build again")
    toolkit = toolkit_info(cfg.toolkit)
    need({k: toolkit[k] for k in ("commit", "distSha256")} == {k: (src.get("toolkit") or {}).get(k) for k in ("commit", "distSha256")},
         "the build was made with another toolkit: build again")
    manifest = {"kind": "6529-provenance release manifest v1", "registry": cfg.caip_registry,
                "predecessor": SEPOLIA_REGISTRY, "profile": "PRV_PROFILE_V1.3", "catalog": src["catalogId"],
                "museum_commit": commit, "root_cid": cid_text(root_cid), "records": rows,
                "tokens": load_json(tok_file)}
    if cfg.lineage == "fresh":
        del manifest["predecessor"]    # the registry names no predecessor
    mjcs = rfc8785.dumps(manifest)
    m_cid = unixfs.file_node(mjcs)[0]     # raw CIDv1 up to 1 MiB, the dag-pb root of 1 MiB raw leaves above
    label = f"6529 Network Museum catalog 6529NM-PUBCAT-{commit[:7]}, profile V1.3, release {RELEASE}"
    need(len(label.encode()) <= MAX_LABEL, "the release label is over 256 bytes")
    header = (m_cid, (1, k256(mjcs), JCS_ID), root_cid, b"\x00" * 32, bytes.fromhex(commit), label)
    open_release = call_data(f"openRelease({RELEASE_INPUT})", [RELEASE_INPUT], [header])
    batches = pack(records, cfg.target_gas)
    by_path = {r["path"]: r for r in records}
    for bt in batches:
        bt["data"] = publish_data([by_path[p] for p in bt["paths"]])
        bt["calldataBytes"] = (len(bt["data"]) - 2) // 2
    plan = {"chainId": cfg.chain_id, "registry": cfg.caip_registry, "address": cfg.registry, "owner": cfg.owner,
            "publisher": cfg.publisher, "release": RELEASE, "firstSequence": 1, "museumCommit": commit,
            "catalogId": src["catalogId"], "label": label, "lineage": cfg.lineage, "deployDay": cfg.deploy_day,
            "declarationAt": src["declarationAt"], "toolkit": toolkit,
            "manifestDigest": hx(k256(mjcs)), "manifestCid": cid_text(m_cid), "manifestBytes": len(mjcs),
            "manifestSha256": hashlib.sha256(mjcs).hexdigest(),
            "rootCid": cid_text(root_cid), "rootBytes": len(root_bytes), "rootSha256": hashlib.sha256(root_bytes).hexdigest(),
            "openRelease": open_release, "seal": seal_data(len(records)), "recordCount": len(records),
            "targetGas": cfg.target_gas, "records": records, "batches": batches}
    pb = json.dumps(plan, indent=1).encode()
    # What the release writes itself names neither Sepolia (lineage fresh) nor the Museum repository on GitHub.
    for name, text in (("the release label", label), ("manifest.json", mjcs.decode("utf8")),
                       ("plan.json", pb.decode("utf8")), ("the file index", root_bytes.decode("utf8"))):
        why = published_problem(text, cfg.lineage == "fresh")
        need(not why, f"{name} {why}")
    # Written after every check, and the manifest first: a plan that stops leaves the earlier pair as it was.
    (plan_dir / "manifest.json").write_bytes(mjcs)
    (plan_dir / "plan.json").write_bytes(pb)
    sizes = [b["records"] for b in batches]
    print(f"plan: release {RELEASE} of {cfg.caip_registry}: {len(records)} records in {len(batches)} publish "
          f"transactions of {min(sizes)} to {max(sizes)} records (model gas up to "
          f"{max(b['modelGas'] for b in batches):,}), plus openRelease and sealRelease")
    print(f"manifest {plan['manifestCid']} ({len(mjcs):,} bytes{', over 1 MiB: UnixFS root' if len(mjcs) > 1 << 20 else ''}); "
          f"file index {plan['rootCid']} ({len(root_bytes):,} bytes); label \"{label}\"")
    print(f"plan.json sha256 {hashlib.sha256(pb).hexdigest()}")


if __name__ == "__main__":
    main()
