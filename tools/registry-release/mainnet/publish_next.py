"""Publishes a later release (N > 1) on the mainnet registry with the publisher key, after one password prompt.

    python publish_next.py --config next.json preflight [--plan-sha256 HEX]
    python publish_next.py --config next.json run --keystore PATH --plan-sha256 HEX
    python publish_next.py --config next.json status
    python publish_next.py --config next.json verify [--local-gateway] [--gateway URL[,URL]] [--release N] [--files]

`preflight` and `status` read the chain and hold no key. `run` reads the keystore, asks for its password once in
the terminal, and keeps the key in this process's memory only, as publish_mainnet.py does (it uses that script's
signing, sending, logging and resume code). The key signs three kinds of transaction and nothing else: openRelease
with plan.json's header, each publish batch, and sealRelease with plan.json's record count. No Safe transaction is
needed: the key is an authorized publisher and the release's schemas are registered, which the script checks.

Before the password, every subcommand checks that:
- the chain is mainnet.json's (1, or an Anvil node), the registry holds the approved runtime code, its owner is the
  owner Safe, it is not frozen, and the key is an authorized publisher;
- the registry has every record type, schema and canonicalization the release's records name;
- releases 1 to N-1 are sealed with the manifest digests, labels and record counts plan.json names, and no other
  release is open;
- each record's subject is at the version and digest the build compared with (its expected prior version), or
  already at the record's own version and digest from an earlier run of this script;
- build/records.json, plan.json, manifest.json and the file index agree; openRelease, every batch and the seal
  encode again, from the manifest, the file index and the records, to plan.json's call data; and what the release
  writes itself names neither Sepolia nor the Museum repository on GitHub;
- plan.json's SHA-256 is the one --plan-sha256 gives (`run` requires it on chain 1; on an Anvil fork it is optional);
- the openRelease estimate is within the per-transaction gas cap, and the remaining work within next.json's
  optional `maxTotalGas`.

A batch or seal whose estimate is over the per-transaction gas cap stops the run before it is signed.

Every step is read from the chain before it is taken, so a run that stops starts again where the chain stands: a
record already at its version is not sent again, and the registry refuses one sent twice (VersionMismatch). Each
transaction is logged to <work>/logs/receipts.jsonl before it is broadcast, as in publish_mainnet.py."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import socket
import subprocess
import sys
import time

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_next import NextConfig  # noqa: E402
import unixfs  # noqa: E402
from common import (JCS_ID, RELEASE_INPUT, TX_GAS_CAP, Rpc, RpcError, call_data, cid_text, hx, k256,  # noqa: E402
                    load_json, need, published_problem, r_is_publisher, r_listed, r_owner, r_release, r_uint, raw_cid,
                    toolkit_check, toolkit_info)
from eth_abi import decode  # noqa: E402
from plan_next import publish_data, release_label, seal_data  # noqa: E402
from publish_mainnet import GWEI, Run, say  # noqa: E402

VERSION_T = "(uint32,uint32,uint32,bytes32,(uint16,bytes32,bytes32),uint64,uint40,address,bool,uint32,bytes,bytes32,string)"
OPEN_GAS_GUESS, SEAL_GAS_GUESS = 400_000, 100_000
FINALITY_WAIT = 2 * 3600   # verify waits at most this long for the finalized block to reach the seal


def r_latest(rpc: Rpc, reg: str, subject: str, block="latest") -> tuple[int, str] | None:
    """(version, digest) of a subject's latest version, or None for a subject the registry does not hold."""
    try:
        out = rpc.call(reg, call_data("latest(bytes32)", ["bytes32"], [bytes.fromhex(subject[2:])]), block=block)
    except RpcError as e:
        if e.data and e.data[2:10] == k256(b"UnknownSubject(bytes32)")[:4].hex():
            return None
        raise
    v = decode([VERSION_T], out)[0]
    return v[0], hx(v[4][1])


def scan_release(work: pathlib.Path, plan_bytes: bytes) -> dict:
    """published_problem over what the release writes itself: each payload and label, the manifest, plan.json and the
    file index's own text."""
    build, plan = work / "build", work / "plan"
    recs = load_json(build / "records.json")["records"]
    items = [(f"payload {r['local_id']}", (build / r["payload"]).read_bytes().decode("utf8")) for r in recs]
    items += [(f"label of {r['local_id']}", r["label"]) for r in recs]
    items += [("manifest.json", (plan / "manifest.json").read_bytes().decode("utf8")),
              ("plan.json", plan_bytes.decode("utf8")),
              ("the file index", (build / "file-index.local.json").read_bytes().decode("utf8"))]
    hits = [{"item": n, "problem": p} for n, t in items if (p := published_problem(t, True))]
    return {"items": len(items), "hits": hits}


class NextRun(Run):
    """publish_mainnet.Run's sending, logging, resume and key handling, for release N > 1."""

    def __init__(self, cfg: NextConfig, rpc: Rpc):   # noqa: super().__init__ reads release 1's prepare.json
        self.cfg, self.rpc = cfg, rpc
        self.plan_bytes = (cfg.work / "plan" / "plan.json").read_bytes()
        self.plan = json.loads(self.plan_bytes.decode("utf8"))
        self.plan_sha = hashlib.sha256(self.plan_bytes).hexdigest()
        self.N = self.plan["release"]
        self.reg = cfg.registry
        self.logs = cfg.work / "logs"
        self.logs.mkdir(parents=True, exist_ok=True)
        self.acct = None
        need(self.N == cfg.release and self.plan["address"] == self.reg and self.plan["owner"] == cfg.owner
             and self.plan["publisher"] == cfg.publisher and self.plan["chainId"] == cfg.chain_id,
             "plan.json and next.json name another release, registry, owner, publisher or chain: plan again")
        need(not self.problems(), "; ".join(self.problems()) + ": build and plan again")
        self.toolkit = toolkit_check(cfg)
        self.by_path = {r["path"]: r for r in self.plan["records"]}
        for b in self.plan["batches"]:
            need(publish_data(self.N, [self.by_path[p] for p in b["paths"]]) == b["data"],
                 f"batch {b['part']}: its records do not encode to plan.json's call data")
        need(sorted(p for b in self.plan["batches"] for p in b["paths"]) == sorted(self.by_path),
             "plan.json's batches do not carry each record once")
        self.check_header()

    def check_header(self):
        """openRelease and the seal, encoded again from the manifest, the file index, the commit and the record count
        (problems() has checked the two files against plan.json's SHA-256), and the releases before this one."""
        plan, N, work = self.plan, self.N, self.cfg.work
        need([p["release"] for p in plan["previous"]] == list(range(1, N)),
             f"plan.json names releases {[p['release'] for p in plan['previous']]} before release {N}, not 1 to {N - 1}")
        need(plan["recordCount"] == len(plan["records"]) and seal_data(N, len(plan["records"])) == plan["seal"],
             "plan.json's seal is not sealRelease of this release and its record count")
        mb = (work / "plan" / "manifest.json").read_bytes()
        rb = (work / "build" / "file-index.local.json").read_bytes()
        m_cid, r_cid = unixfs.file_node(mb)[0], unixfs.file_node(rb)[0]
        label = release_label(plan["museumCommit"], N)
        need(plan["label"] == label and plan["manifestCid"] == cid_text(m_cid) and plan["rootCid"] == cid_text(r_cid)
             and plan["manifestDigest"] == hx(k256(mb)),
             "plan.json's label, manifest CID, manifest digest or file index CID is not the files'")
        header = (m_cid, (1, k256(mb), JCS_ID), r_cid, b"\x00" * 32, bytes.fromhex(plan["museumCommit"]), label)
        need(call_data(f"openRelease({RELEASE_INPUT})", [RELEASE_INPUT], [header]) == plan["openRelease"],
             "plan.json's openRelease does not encode the manifest, the file index, the commit and the label")

    def check_plan_sha(self, want: str | None):
        """plan.json's SHA-256 against the reviewed value: required on chain 1, optional on an Anvil fork."""
        if want is None:
            need(self.rpc.is_anvil(), "pass --plan-sha256 with the reviewed plan.json's SHA-256")
            return
        need(want.lower() == self.plan_sha, f"plan.json's SHA-256 is {self.plan_sha}, not {want.lower()} "
                                            f"(--plan-sha256)")

    def gas_for(self, step: str, est: int, margin: int) -> int:
        """The gas limit for a step whose estimate is est: refused over the per-transaction cap, never cut to it."""
        need(est <= TX_GAS_CAP, f"{step}: the estimate {est:,} gas is over the per-transaction cap {TX_GAS_CAP:,}")
        return min(TX_GAS_CAP, est + margin)

    def problems(self) -> list[str]:
        """Where build/records.json, plan.json, manifest.json, the file index and the toolkit disagree."""
        work, out = self.cfg.work, []
        recs = load_json(work / "build" / "records.json")
        plan = self.plan
        if recs.get("release") != self.N or recs.get("registry") != plan["registry"]:
            out.append("build/records.json is for another release or registry")
        for name, f, key in (("plan/manifest.json", work / "plan" / "manifest.json", "manifestSha256"),
                             ("build/file-index.local.json", work / "build" / "file-index.local.json", "rootSha256")):
            if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != plan.get(key):
                out.append(f"{name} is not the file plan.json names")
        planned = {r["path"]: r for r in plan["records"]}
        if sorted(planned) != sorted(r["local_id"] for r in recs["records"]):
            out.append("build/records.json and plan.json list other records")
        for r in recs["records"]:
            p = planned.get(r["local_id"]) or {}
            b = (work / "build" / r["payload"]).read_bytes()
            if hx(raw_cid(b)) != p.get("cid") or hx(k256(b)) != p.get("digest") \
                    or r["priorVersion"] != p.get("expectedVersion") or r["priorDigest"] != p.get("priorDigest"):
                out.append(f"{r['local_id']}: the build's payload or prior version is not plan.json's")
        t = toolkit_info(self.cfg.toolkit)
        for name, d in (("build/records.json", recs), ("plan.json", plan)):
            if {k: (d.get("toolkit") or {}).get(k) for k in ("commit", "distSha256")} != \
                    {k: t[k] for k in ("commit", "distSha256")} or (d.get("toolkit") or {}).get("clean") is not True:
                out.append(f"{name} was made with another toolkit, or one with changes")
        return out

    def check_chain(self):
        cid = self.rpc.chain_id()
        need(cid == self.cfg.chain_id, f"the endpoint serves chain {cid}, not {self.cfg.chain_id}")
        need(cid == 1 or self.rpc.is_anvil(), f"chain {cid}: the registry is on Ethereum mainnet, chain 1")

    def registry_state(self) -> dict:
        rpc, reg, plan = self.rpc, self.reg, self.plan
        code = rpc.code(reg)
        need(code and hx(k256(code)) == self.cfg.runtime_hash, f"{reg} does not hold the approved runtime code")
        need(r_owner(rpc, reg) == self.cfg.owner, f"the registry's owner is not {self.cfg.owner}")
        need(not r_uint(rpc, reg, "frozen()"), "the registry is frozen")
        st = {"publisher": r_is_publisher(rpc, reg, self.cfg.publisher)}
        need(st["publisher"], f"{self.cfg.publisher} is not an authorized publisher of {reg}")
        have = set(r_listed(rpc, reg, "schemaCount()", "schemaAt(uint256)")
                   + r_listed(rpc, reg, "recordTypeCount()", "recordTypeAt(uint256)")
                   + r_listed(rpc, reg, "canonicalizationCount()", "canonicalizationAt(uint256)"))
        want = {hx(JCS_ID)} | {r["schemaId"] for r in plan["records"]} \
            | {hx(k256(r["recordType"].encode())) for r in plan["records"]}
        need(want <= have, f"the registry lacks registrations the release needs: {sorted(want - have)[:3]}")
        st["releaseCount"] = r_uint(rpc, reg, "releaseCount()")
        st["openReleaseId"] = r_uint(rpc, reg, "openReleaseId()")
        need(st["releaseCount"] in (self.N - 1, self.N),
             f"the registry holds {st['releaseCount']} releases; this is release {self.N}")
        for p in plan["previous"]:
            rel = r_release(rpc, reg, p["release"])
            need(rel[1] and hx(rel[9][1]) == p["manifestDigest"] and rel[13] == p["label"] and rel[5] == p["recordCount"],
                 f"release {p['release']} on the registry is not sealed with the manifest, label and record count "
                 f"plan.json names")
        need(st["openReleaseId"] in (0, self.N), f"release {st['openReleaseId']} is open, not {self.N}")
        st["opened"] = st["releaseCount"] == self.N
        st["sealed"] = False
        if st["opened"]:
            rel = r_release(rpc, reg, self.N)
            need(hx(rel[9][1]) == plan["manifestDigest"] and rel[13] == plan["label"],
                 f"release {self.N} on the registry has another manifest or label than plan.json")
            st["sealed"], st["recordCount"] = rel[1], rel[5]
        st["sequenceCount"] = r_uint(rpc, reg, "sequenceCount()")
        done, todo = set(), set()
        for r in plan["records"]:
            got = r_latest(rpc, reg, r["subjectId"])
            if got == (r["version"], r["digest"]):
                done.add(r["path"])
            elif (got is None and r["expectedVersion"] == 0) or (got and got == (r["expectedVersion"], r["priorDigest"])):
                todo.add(r["path"])
            else:
                sys.exit(f"STOP: {r['path']} is at {got} on the registry; the plan expects version "
                         f"{r['expectedVersion']} ({r['priorDigest']}) or {r['version']} ({r['digest']})")
        need(not done or st["opened"], "records of this release are on the registry, but the release is not open")
        need(st["sequenceCount"] == plan["firstSequence"] - 1 + len(done),
             f"the registry's sequence count is {st['sequenceCount']}; the plan expects "
             f"{plan['firstSequence'] - 1 + len(done)}: something else was published")
        st["done"], st["todo"] = done, todo
        st["published"] = len(done)
        return st

    def remaining_gas(self, st: dict) -> int:
        g = 0 if st.get("opened") else OPEN_GAS_GUESS
        g += 0 if st.get("sealed") else SEAL_GAS_GUESS
        for b in self.plan["batches"]:
            todo = [p for p in b["paths"] if p in st["todo"]]
            g += b["modelGas"] * len(todo) // b["records"]
        return g

    def check_budget(self, st: dict):
        """next.json's optional maxTotalGas against the remaining work, before the password."""
        cap = self.cfg.raw.get("maxTotalGas")
        if cap is not None:
            g = self.remaining_gas(st)
            need(isinstance(cap, int) and g <= cap, f"the remaining work is about {g:,} gas, over next.json's "
                                                    f"maxTotalGas {cap!r}")

    def check_files(self):
        scan = scan_release(self.cfg.work, self.plan_bytes)
        need(not scan["hits"], f"what the release writes itself: {scan['hits'][:3]}")
        say(f"{scan['items']} published items read again: none names Sepolia or the repository on GitHub")

    def run(self, keystore: pathlib.Path, from_stdin: bool, today: str | None = None, plan_sha256: str | None = None):
        self.check_chain()
        say(f"chain {self.cfg.chain_id}; registry {self.reg}; publisher {self.cfg.publisher}; release {self.N}")
        say(f"plan.json sha256 {self.plan_sha}: {self.plan['recordCount']} records in {len(self.plan['batches'])} "
            f"batch{'es' if len(self.plan['batches']) > 1 else ''}; manifest {self.plan['manifestCid']}")
        self.check_plan_sha(plan_sha256)
        if plan_sha256:
            say("plan.json is the one --plan-sha256 names")
        self.check_files()
        self.settle()
        st = self.registry_state()
        if st["sealed"]:
            say(f"release {self.N} is already sealed; nothing to send")
            return self.summary()
        self.check_budget(st)
        if not st["opened"]:   # the cap, before the password; the gas limit is set from a new estimate after it
            self.gas_for("openRelease", self.estimate(self.reg, self.plan["openRelease"]), 0)
        self.unlock(keystore, from_stdin)
        self.wait_funds(st)
        if not st["opened"]:
            est = self.estimate(self.reg, self.plan["openRelease"])
            self.send("openRelease", self.reg, self.plan["openRelease"], self.gas_for("openRelease", est, est // 5))
            st = self.registry_state()
        need(st["openReleaseId"] == self.N, f"release {self.N} is not open (open release {st['openReleaseId']})")
        for b in self.plan["batches"]:
            todo = [self.by_path[p] for p in b["paths"] if p in st["todo"]]
            if todo:
                self.wait_funds(st)
                self.publish(f"publish {b['part']} of {b['of']}", todo)
                st = self.registry_state()
        need(st["published"] == self.plan["recordCount"], f"{st['published']} of {self.plan['recordCount']} records on "
                                                          f"the registry after every batch")
        est = self.estimate(self.reg, self.plan["seal"])
        self.send("sealRelease", self.reg, self.plan["seal"], self.gas_for("sealRelease", est, est // 2))
        st = self.registry_state()
        need(st["sealed"] and st["recordCount"] == self.plan["recordCount"], f"release {self.N} is not sealed after "
                                                                             f"the seal")
        say(f"release {self.N} sealed with {st['recordCount']} records")
        return self.summary()

    def publish(self, step: str, recs: list[dict]):
        data = publish_data(self.N, recs)
        est = self.estimate(self.reg, data)
        if est > self.cfg.target_gas and len(recs) > 1:
            say(f"{step}: {len(recs)} records estimate {est:,} gas, over {self.cfg.target_gas:,}; split in two")
            half = len(recs) // 2
            self.publish(step + "a", recs[:half])
            self.publish(step + "b", recs[half:])
            return
        self.send(step, self.reg, data, self.gas_for(step, est, max(est // 20, 100_000)),
                  {"records": len(recs), "first": recs[0]["path"], "last": recs[-1]["path"], "estimate": est})

    def summary(self):
        rc = [r for r in self.rows() if r["event"] == "receipt"]
        gas = sum(r["gasUsed"] for r in rc)
        eth = sum(r["costEth"] for r in rc)
        say(f"release {self.N}: {len(rc)} transactions, {gas:,} gas, {eth:.6f} ETH (receipts.jsonl); "
            f"the key's nonce is {self.rpc.nonce(self.cfg.publisher)}")
        for r in rc:
            say(f"  {r['step']}: {r['hash']} block {r['block']:,} gas {r['gasUsed']:,}")
        return {"transactions": len(rc), "gas": gas, "eth": eth}

    def status(self):
        self.check_chain()
        st = self.registry_state()
        out = {k: (sorted(v) if isinstance(v, set) else v) for k, v in st.items()}
        base = int(self.rpc.block()["baseFeePerGas"], 16)
        g = self.remaining_gas(st)
        out.update({"release": self.N, "planRecords": self.plan["recordCount"], "batches": len(self.plan["batches"]),
                    "remainingGas": g, "baseFeeGwei": base / GWEI,
                    "remainingEthAtBaseFee": g * (base + int(self.cfg.tip_gwei * GWEI)) / 1e18,
                    "publisherBalanceEth": self.rpc.balance(self.cfg.publisher) / 1e18,
                    "publisherNonce": self.rpc.nonce(self.cfg.publisher)})
        print(json.dumps(out, indent=1))
        return out


def preflight(run: NextRun, plan_sha256: str | None = None):
    run.check_chain()
    if plan_sha256:
        run.check_plan_sha(plan_sha256)
        say(f"plan.json sha256 {run.plan_sha}, the one --plan-sha256 names")
    run.check_files()
    st = run.registry_state()
    say(f"registry, owner, publisher, registrations and releases 1 to {run.N - 1} check out; release {run.N} "
        f"{'sealed' if st['sealed'] else 'open' if st['opened'] else 'not opened'}; {len(st['done'])} records on the "
        f"registry, {len(st['todo'])} to send")
    if not st["opened"]:
        est = run.rpc.estimate(run.cfg.publisher, run.reg, run.plan["openRelease"])
        run.gas_for("openRelease", est, 0)
        say(f"openRelease simulated from the publisher (eth_estimateGas): {est:,} gas")
    run.check_budget(st)
    base = int(run.rpc.block()["baseFeePerGas"], 16)
    g = run.remaining_gas(st)
    tip = int(run.cfg.tip_gwei * GWEI)
    say(f"remaining work about {g:,} gas: {g * (base + tip) / 1e18:.6f} ETH at the current base fee "
        f"{base / GWEI:.3f} gwei and tip {tip / GWEI} gwei; the key holds "
        f"{run.rpc.balance(run.cfg.publisher) / 1e18:.5f} ETH")


def verify(cfg: NextConfig, rpc: Rpc, local: bool, gateways: str | None, release: int | None, files: bool,
           block: str | None) -> int:
    """The pinned toolkit's examples/verify-release.mjs, unmodified, at the finalized block (or --block). With
    --local-gateway, gateway_mainnet.mjs serves this release's bytes from local files, before any other gateway."""
    toolkit_check(cfg)
    env = {**os.environ, "CHAIN_ID": str(cfg.chain_id), "RPC_URL": cfg.rpc, "REGISTRY": cfg.registry}
    if release:
        env["RELEASE"] = str(release)
    if block:
        env["BLOCK"] = block
    else:
        p = cfg.work / "logs" / "receipts.jsonl"
        seal = [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if '"sealRelease"' in x] \
            if p.exists() else []
        seal = [r["block"] for r in seal if r["event"] == "receipt" and r["status"] == 1]
        last, t0 = 0.0, time.time()
        while seal and int(rpc("eth_getBlockByNumber", "finalized", False)["number"], 16) < seal[-1]:
            need(time.time() - t0 < FINALITY_WAIT, f"the finalized block has not reached the seal's block {seal[-1]:,} "
                                                   f"in {FINALITY_WAIT // 3600} hours; run verify again later")
            if time.time() - last > 120:
                say(f"waiting for the finalized block to reach the seal in block {seal[-1]:,}")
                last = time.time()
            time.sleep(30)
    gw, urls = None, []
    if local:
        need(cfg.files_build and (cfg.files_build / "files.json").is_file(),
             "--local-gateway needs next.json's filesBuild, with its files.json")
        port = 8598
        with socket.socket() as so:
            need(so.connect_ex(("127.0.0.1", port)) != 0, f"port {port} is in use")
        gw = subprocess.Popen(["node", str(HERE / "gateway_mainnet.mjs"), str(port), str(cfg.work), str(cfg.toolkit),
                               str(cfg.files_build)] + ([cfg.museum_repo] if cfg.museum_repo else []),
                              stdout=subprocess.PIPE, text=True)
        urls.append(f"http://127.0.0.1:{port}")
    if gateways:
        urls += gateways.split(",")
    if urls:
        env["IPFS_GATEWAYS"] = ",".join(urls)
    try:
        if gw:
            # the gateway's first line says it listens (review fix, release 2 on mainnet): without it, verify would
            # only report fetch failures. A stop or a Ctrl-C while it starts still ends node, in finally.
            ready = gw.stdout.readline().strip()
            need(bool(ready) and gw.poll() is None,
                 f"the local gateway did not start (exit {gw.poll()}); node's error output, if any, is above")
            print(ready, flush=True)
        v = subprocess.run(["node", str(cfg.toolkit / "examples" / "verify-release.mjs")] + (["--files"] if files else []),
                           env=env, capture_output=True, text=True, cwd=str(cfg.toolkit))
    finally:
        if gw:
            gw.terminate()
    (cfg.work / "logs").mkdir(parents=True, exist_ok=True)
    name = f"verify-release{'-' + str(release) if release else ''}{'-files' if files else ''}.log"
    (cfg.work / "logs" / name).write_text(v.stdout + v.stderr, encoding="utf8")
    print(v.stdout.strip()[-3000:])
    if v.stderr.strip():
        print(v.stderr.strip()[-1500:])
    return v.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--rpc", help="override next.json's endpoint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("preflight")
    pf.add_argument("--plan-sha256", help="the reviewed plan.json's SHA-256; the preflight stops if it differs")
    sub.add_parser("status")
    r = sub.add_parser("run")
    r.add_argument("--keystore", required=True, help="the publisher's encrypted keystore file")
    r.add_argument("--plan-sha256", help="the reviewed plan.json's SHA-256: required on chain 1; the run stops "
                                         "before the password if plan.json differs")
    r.add_argument("--password-stdin", action="store_true", help=argparse.SUPPRESS)
    v = sub.add_parser("verify")
    v.add_argument("--local-gateway", action="store_true")
    v.add_argument("--gateway", help="comma-separated gateway URLs, tried after the local one")
    v.add_argument("--release", type=int, help="one release; default every sealed release")
    v.add_argument("--files", action="store_true")
    v.add_argument("--block")
    a = ap.parse_args()
    cfg = NextConfig(a.config)
    if a.rpc:
        cfg.rpc = a.rpc
    rpc = Rpc(cfg.rpc)
    if a.cmd == "verify":
        sys.exit(verify(cfg, rpc, a.local_gateway, a.gateway, a.release, a.files, a.block))
    run = NextRun(cfg, rpc)
    if a.cmd == "preflight":
        preflight(run, a.plan_sha256)
    elif a.cmd == "status":
        run.status()
    else:
        ks = pathlib.Path(a.keystore)
        need(ks.is_file(), f"no keystore file at {ks}")
        run.run(ks, a.password_stdin, plan_sha256=a.plan_sha256)
        say(f"next: python publish_next.py --config {a.config} verify --release {cfg.release} --files")


if __name__ == "__main__":
    main()
