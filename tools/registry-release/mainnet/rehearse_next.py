"""Rehearses a later release (N > 1) on a local Anvil fork of Ethereum mainnet (Osaka rules), from the build to the
toolkit's verify-release with --files. Nothing leaves the fork: the publisher is a throwaway keystore made for the
run, which the owner Safe, as the fork holds it, authorizes there with setPublisher (its first owner impersonated,
its threshold set to 1 on the fork if it is not). The registry, its releases 1 to N-1 and its registrations are the
fork's copy of mainnet's.

    python rehearse_next.py --config rehearsal.json --fork-url URL [--port 8576] [--interrupt]

--fork-url must serve archive state. Verify reads every version the registry holds through the fork, and that takes
longer than an endpoint without archive state keeps the fork block's state. Once the endpoint drops it, the fork
cannot read the registry's storage and verify stops.

rehearsal.json is a next.json whose publisher and rpc this script fills in. It runs build_next.py, plan_next.py,
publish_next.py preflight, run (with --interrupt, stopped after openRelease and started again, which goes on from
the chain), status, and verify for release N with --files and a local gateway. After the seal it checks that the
registry refuses the first batch sent again, and it compares the call data of openRelease, every batch and the seal
with --compare-plan, the real plan.json, when given: only the publisher differs between the two plans.

The output folder, work, must be a folder of its own, as for rehearse_fork.py. Writes
<work>/rehearsal-report.json: each transaction's gas, the total, the cost at the live mainnet base fee read from
--fork-url when the report is written, the commit of these tools with a clean-tree flag, the toolkit pin and
plan.json's SHA-256. At the end, whether or not the run ended well, every file under <work> but the keystore, and
rehearsal.json, is read for the throwaway key, its password and the key-bearing parts of the fork URL."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import secrets
import shutil
import subprocess
import sys
import time

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import Config, Rpc, RpcError, call_data, checksum, explain_revert, hx, k256, load_json, need, sel, unhex, write_json  # noqa: E402
from eth_abi import decode, encode  # noqa: E402
from rehearse_fork import (EXEC_SIG, EXEC_SUCCESS, ZERO, endpoint_host, leaks_after, send_unlocked, start_anvil,  # noqa: E402
                           stop_process, tools_commit)
from prepare_mainnet import safe_tx_hash  # noqa: E402

WORK_MARK = ".rehearsal-work"
INPUTS = ("toolkit", "provenanceRepo", "sepoliaState", "fileIndex", "filesBuild", "overlayBuild", "museumRepo",
          "reasons")


def say(msg):
    print(f"[rehearsal {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S}] {msg}", flush=True)


def reset_work(cfg_path: pathlib.Path, raw: dict) -> pathlib.Path:
    """The output folder, made empty: not the config's folder, holding neither the config nor an input it names (the
    previous releases' work folders included), and, if it exists, made by an earlier rehearsal (its mark file)."""
    base = cfg_path.parent
    work = (base / raw["work"]).resolve()
    inputs = [cfg_path] + [(base / raw[k]).resolve() for k in INPUTS if raw.get(k)] \
        + [(base / p).resolve() for p in raw.get("previous") or []]
    held = [str(x) for x in inputs if x == work or work in x.parents]
    need(not held, f"work {work} holds {held[0] if held else ''}: name a folder of its own for the rehearsal's output")
    if work.exists():
        need((work / WORK_MARK).is_file(), f"{work} exists and has no {WORK_MARK} file, so no rehearsal made it: "
                                           f"remove it or name another folder")
        shutil.rmtree(work)
    (work / "logs").mkdir(parents=True)
    (work / WORK_MARK).write_text("made by rehearse_next.py; the next rehearsal empties this folder\n", encoding="utf8")
    return work


def authorize_on_fork(rpc: Rpc, safe: str, registry: str, publisher: str) -> dict:
    """setPublisher(publisher, true) from the owner Safe on the fork: one Safe transaction, a call, signed by its first
    owner (impersonated) with an approved-by-sender signature, the threshold set to 1 on the fork if it is not."""
    owners = decode(["address[]"], rpc.call(safe, hx(sel("getOwners()"))))[0]
    signer = checksum(owners[0])
    threshold = decode(["uint256"], rpc.call(safe, hx(sel("getThreshold()"))))[0]
    if threshold != 1:
        rpc("anvil_setStorageAt", safe, hx((4).to_bytes(32, "big")), hx((1).to_bytes(32, "big")))   # slot 4
        need(decode(["uint256"], rpc.call(safe, hx(sel("getThreshold()"))))[0] == 1, "threshold not set")
    rpc("anvil_impersonateAccount", signer)
    rpc("anvil_setBalance", signer, hex(10**18))
    data = call_data("setPublisher(address,bool)", ["address", "bool"], [publisher, True])
    nonce = decode(["uint256"], rpc.call(safe, hx(sel("nonce()"))))[0]
    h = safe_tx_hash(1, safe, registry, data, 0, nonce)
    got = hx(decode(["bytes32"], rpc.call(safe, call_data(
        "getTransactionHash(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,uint256)",
        ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "uint256"],
        [registry, 0, unhex(data), 0, 0, 0, 0, ZERO, ZERO, nonce])))[0])
    need(got == h, f"the Safe computes the hash {got}, this script {h}")
    sig = encode(["uint256", "uint256"], [int(signer, 16), 0]) + b"\x01"
    tx = call_data(EXEC_SIG, ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address",
                              "address", "bytes"], [registry, 0, unhex(data), 0, 0, 0, 0, ZERO, ZERO, sig])
    rc = send_unlocked(rpc, signer, safe, tx, 500_000)
    need(int(rc["status"], 16) == 1 and any(lg["topics"][0] == EXEC_SUCCESS for lg in rc["logs"]),
         "the Safe transaction did not emit ExecutionSuccess")
    return {"signer": signer, "threshold": threshold, "safeTxHash": h, "gasUsed": int(rc["gasUsed"], 16)}


def call_digest(plan: dict) -> str:
    """keccak256 over openRelease's, every batch's and the seal's call data, in order: what the release sends."""
    parts = [plan["openRelease"]] + [b["data"] for b in plan["batches"]] + [plan["seal"]]
    return hx(k256(b"".join(unhex(x) for x in parts)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--fork-url", required=True)
    ap.add_argument("--port", type=int, default=8576)
    ap.add_argument("--interrupt", action="store_true")
    ap.add_argument("--compare-plan", help="the real plan.json, whose call data the rehearsal's must equal")
    a = ap.parse_args()
    cfg_path = pathlib.Path(a.config).resolve()
    raw = load_json(cfg_path)
    work = reset_work(cfg_path, raw)
    anvil = start_anvil(a.fork_url, a.port, work / "logs" / "anvil.log")
    rpc = Rpc(f"http://127.0.0.1:{a.port}")
    t_start = time.time()
    kdir, pw, pub = work / "keystore", "", None
    py = [sys.executable, "-X", "utf8"]
    try:
        fork_block = int(rpc.block()["number"], 16)
        need(rpc.chain_id() == 1, "the fork is not of chain 1")
        kdir.mkdir()
        pw = secrets.token_urlsafe(24)
        out = subprocess.run(["cast", "wallet", "new", str(kdir), "rehearsal-publisher"],
                             capture_output=True, text=True, env={**os.environ, "CAST_PASSWORD": pw})
        need(out.returncode == 0, "cast wallet new failed")
        publisher = checksum([x.split()[-1] for x in out.stdout.splitlines() if x.startswith("Address:")][0])
        rpc("anvil_setBalance", publisher, hex(10**18))
        raw.update({"rpc": f"http://127.0.0.1:{a.port}", "publisher": publisher})
        write_json(cfg_path, raw, indent=2)
        cfg = Config(str(cfg_path))
        auth = authorize_on_fork(rpc, cfg.owner, cfg.registry, publisher)
        say(f"throwaway publisher {publisher}, 1 ETH on the fork only, authorized by the owner Safe {cfg.owner} on "
            f"the fork ({auth['gasUsed']:,} gas; Safe threshold {auth['threshold']}"
            f"{', set to 1 on the fork' if auth['threshold'] != 1 else ''})")
        for script in ("build_next.py", "plan_next.py"):
            r = subprocess.run(py + [str(HERE / script), "--config", str(cfg_path)])
            need(r.returncode == 0, f"{script} stopped")
        plan = load_json(work / "plan" / "plan.json")
        compared = None
        if a.compare_plan:
            real = load_json(a.compare_plan)
            same = call_digest(real) == call_digest(plan) and real["manifestDigest"] == plan["manifestDigest"]
            need(same, "the rehearsal's call data or manifest is not the real plan's")
            compared = {"plan": str(a.compare_plan), "callDigest": call_digest(real), "same": True}
            say(f"openRelease, every batch and the seal encode as in {a.compare_plan}")
        plan_sha = hashlib.sha256((work / "plan" / "plan.json").read_bytes()).hexdigest()
        r = subprocess.run(py + [str(HERE / "publish_next.py"), "--config", str(cfg_path), "preflight",
                                 "--plan-sha256", plan_sha])
        need(r.returncode == 0, "preflight stopped")

        def start_publisher(n: int) -> subprocess.Popen:
            log = open(work / "logs" / f"publisher-{n}.log", "w", encoding="utf8")
            p = subprocess.Popen(py + [str(HERE / "publish_next.py"), "--config", str(cfg_path), "run",
                                       "--keystore", str(kdir / "rehearsal-publisher"), "--plan-sha256", plan_sha,
                                       "--password-stdin"],
                                 stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT, text=True)
            p.stdin.write(pw + "\n")
            p.stdin.close()
            return p

        pub = start_publisher(1)
        restarted = False
        receipts = work / "logs" / "receipts.jsonl"
        while True:
            if a.interrupt and not restarted and receipts.exists() and any(
                    json.loads(x).get("event") == "receipt" and json.loads(x).get("step") == "openRelease"
                    for x in receipts.read_text(encoding="utf8").splitlines() if x.strip()):
                pub.kill()
                pub.wait()
                say("publisher stopped after openRelease; starting it again")
                restarted = True
                pub = start_publisher(2)
            if pub.poll() is not None:
                break
            time.sleep(1)
        need(pub.returncode == 0, f"the publisher stopped with exit code {pub.returncode}; see logs/publisher-*.log")
        try:
            rpc.estimate(publisher, cfg.registry, plan["batches"][0]["data"])
            replay = "accepted"
        except RpcError as e:
            replay = explain_revert(e.data) if e.data else str(e)
        need(replay.startswith("ReleaseNotOpen") or replay.startswith("VersionMismatch"),
             f"a replayed batch was not refused as expected: {replay}")
        say(f"after the seal, the first batch sent again is refused: {replay[:90]}")
        st = subprocess.run(py + [str(HERE / "publish_next.py"), "--config", str(cfg_path), "status"],
                            capture_output=True, text=True)
        need(st.returncode == 0, f"status stopped: {st.stdout[-500:]} {st.stderr[-500:]}")
        status = json.loads(st.stdout[st.stdout.index("{"):])
        rpc("anvil_mine", hex(70), "0x0")
        say(f"mined 70 empty blocks; finalized block {int(rpc('eth_getBlockByNumber', 'finalized', False)['number'], 16):,}")
        v = subprocess.run(py + [str(HERE / "publish_next.py"), "--config", str(cfg_path), "verify", "--local-gateway",
                                 "--release", str(plan["release"]), "--files"], capture_output=True, text=True)
        print(v.stdout[-2500:])
        verify_ok = v.returncode == 0
        rows = [json.loads(x) for x in receipts.read_text(encoding="utf8").splitlines() if x.strip()]
        rc = [x for x in rows if x["event"] == "receipt"]
        need(len(rc) == len({x["nonce"] for x in rc}) == 2 + len(plan["batches"]),
             f"receipts.jsonl holds {len(rc)} receipts for {2 + len(plan['batches'])} planned transactions")
        live = Rpc(a.fork_url)
        base = int(live.block()["baseFeePerGas"], 16)
        tip = int(cfg.tip_gwei * 10**9)
        total = sum(x["gasUsed"] for x in rc)
        report = {
            "tools": tools_commit(), "toolkit": plan.get("toolkit"),
            "planSha256": hashlib.sha256((work / "plan" / "plan.json").read_bytes()).hexdigest(),
            "callDigest": call_digest(plan), "comparedWith": compared, "release": plan["release"],
            "museumCommit": plan["museumCommit"], "manifestCid": plan["manifestCid"], "rootCid": plan["rootCid"],
            "forkBlock": fork_block, "forkEndpoint": endpoint_host(a.fork_url), "hardfork": "osaka",
            "registry": cfg.registry, "ownerSafe": cfg.owner, "authorization": auth, "publisher": publisher,
            "records": plan["recordCount"], "transactions": [{k: x[k] for k in ("step", "hash", "gasUsed", "block")}
                                                             | ({"records": x["records"]} if "records" in x else {})
                                                             for x in rc],
            "totalGas": total, "interruptedAndResumed": restarted, "replayRefused": replay, "status": status,
            "verifyRelease": "OK" if verify_ok else "NOT OK", "verifyTail": v.stdout.strip().splitlines()[-3:],
            "mainnetBaseFeeGwei": base / 1e9, "tipGwei": tip / 1e9,
            "costEthAtBaseFee": total * (base + tip) / 1e18, "costEthAt1Gwei": total * 10**9 / 1e18,
            "minutes": round((time.time() - t_start) / 60, 1)}
        write_json(work / "rehearsal-report.json", report)
        say(f"{'GREEN' if verify_ok else 'NOT GREEN'}: release {plan['release']}, {plan['recordCount']} records, "
            f"{len(rc)} transactions, {total:,} gas; {report['costEthAtBaseFee']:.6f} ETH at the live base fee "
            f"{base / 1e9:.3f} gwei + tip {tip / 1e9} gwei, {report['costEthAt1Gwei']:.6f} ETH at 1 gwei; tools "
            f"{report['tools']['commit'][:12]}{'' if report['tools']['clean'] else ' with changes'}")
        need(verify_ok, "verify-release did not end OK")
    finally:
        stop_process(pub)
        stop_process(anvil)
        leaks, nfiles = leaks_after(work, cfg_path, kdir, pw, a.fork_url)
        say(f"{nfiles:,} files read: " + (f"{len(leaks)} hold the throwaway key, its password or part of the fork "
                                          f"URL: {leaks[:5]}" if leaks else "none holds the throwaway key, its "
                                                                            "password or part of the fork URL"))
    need(not leaks, f"{len(leaks)} files hold the throwaway key, its password or part of the fork URL")


if __name__ == "__main__":
    main()
