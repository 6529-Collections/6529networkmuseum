"""Rehearses the whole mainnet run on a local Anvil fork of Ethereum mainnet (Osaka rules): a Safe, the deployment,
the owner's Safe transaction from the Transaction Builder file, every publish batch, the seal and the toolkit's
verify-release with --files. Nothing leaves the fork: the publisher is a throwaway keystore made for the run, and
the Safe is a new 1-of-1 Safe 1.4.1 on the fork owned by one of Anvil's unlocked test accounts, or (--safe) the
owner Safe as the fork holds it, its first owner impersonated on the fork (its threshold set to 1 there if it is not).

    python rehearse_fork.py --config rehearsal.json --fork-url URL [--safe 0x...] [--interrupt-after N] [--port 8575]

rehearsal.json is a mainnet.json whose owner, publisher and rpc this script fills in. --interrupt-after N stops the
publisher after its Nth publish receipt and starts it again, to show that a run resumes from the chain's state; while
it is stopped, the script checks that the registry refuses the first batch sent again by its expected version, with
release 1 still open (VersionMismatch). After the seal it checks that the registry refuses that batch again (PUB-5).
The rehearsal's output folder, work, must be a folder of its own: the script empties it only if an earlier rehearsal
made it (its .rehearsal-work file), and stops if it is the config's folder or holds an input.

Writes <work>/rehearsal-report.json: every transaction with its gas, the totals, the cost at the live mainnet base
fee read from --fork-url when the report is written, the commit of these tools with a clean-tree flag, the toolkit
pin and plan.json's SHA-256. The report and Anvil's log name the fork endpoint by scheme and host only, since a
provider URL can hold a key (Anvil's command line carries the whole URL while it runs). The throwaway password goes
to cast in the environment (CAST_PASSWORD), not on the command line. At the end, whether or not the run ended well,
the script reads every file under <work> but the keystore, and rehearsal.json, for the throwaway key, its password,
the fork URL and each of its path segments and query values of 8 characters or more, and stops if it finds one."""
from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.parse

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (MULTI_SEND_BY_VERSION, Config, Rpc, RpcError, call_data, checksum, explain_revert, hx, k256, load_json, need,  # noqa: E402
                    sel, unhex, write_json)
from eth_abi import decode, encode  # noqa: E402
from prepare_mainnet import multisend_data, safe_tx_hash  # noqa: E402

SAFE_FACTORY = "0x4e1DCf7AD4e460CfD30791CCC4F9c8a4f820ec67"     # SafeProxyFactory 1.4.1
SAFE_SINGLETON = "0x41675C099F32341bf84BFc5382aF534df5C7461a"   # Safe 1.4.1
FALLBACK = "0xfd0732Dc9E303f09fCEf3a7388Ad10A83459Ec99"         # CompatibilityFallbackHandler 1.4.1
ZERO = "0x" + "00" * 20
EXEC_SIG = "execTransaction(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,bytes)"
EXEC_SUCCESS = hx(k256(b"ExecutionSuccess(bytes32,uint256)"))


def say(msg):
    print(f"[rehearsal {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S}] {msg}", flush=True)


def send_unlocked(rpc: Rpc, frm: str, to: str, data: str, gas: int = 16_000_000) -> dict:
    h = rpc("eth_sendTransaction", {"from": frm, "to": to, "data": data, "gas": hex(gas)})
    for _ in range(100):
        rc = rpc.receipt(h)
        if rc:
            return rc
        time.sleep(0.2)
    raise RuntimeError(f"no receipt for {h}")


def endpoint_host(url: str) -> str:
    """The scheme and host of an endpoint URL, without its path, query or credentials."""
    u = urllib.parse.urlsplit(url)
    return f"{u.scheme}://{u.hostname}" + (f":{u.port}" if u.port else "")


def start_anvil(fork_url: str, port: int, log: pathlib.Path) -> subprocess.Popen:
    with socket.socket() as so:
        need(so.connect_ex(("127.0.0.1", port)) != 0, f"port {port} is in use: stop what listens there first")
    p = subprocess.Popen(["anvil", "--fork-url", fork_url, "--hardfork", "osaka", "--port", str(port),
                          "--no-rate-limit", "--timeout", "120000", "--retries", "10"],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf8", errors="replace")
    host = endpoint_host(fork_url)

    def copy_log():
        with open(log, "w", encoding="utf8") as out:
            for line in p.stdout:
                out.write(line.replace(fork_url, host).replace(fork_url.rstrip("/"), host))
                out.flush()

    threading.Thread(target=copy_log, daemon=True).start()
    rpc = Rpc(f"http://127.0.0.1:{port}")
    for _ in range(120):
        try:
            rpc.chain_id()
            return p
        except Exception:
            time.sleep(1)
    p.kill()
    sys.exit("STOP: Anvil did not start")


def tools_commit() -> dict:
    """The commit these tools ran from, and whether its checkout had changes."""
    def git(*a):
        return subprocess.run(["git", "-C", str(HERE), *a], capture_output=True, text=True).stdout.strip()
    return {"commit": git("rev-parse", "HEAD"), "clean": git("status", "--porcelain") == ""}


def url_secrets(url: str) -> list[str]:
    """The parts of an endpoint URL that can hold a key: the URL itself (unless it is only a scheme and host), each
    path segment and query value of 8 characters or more, and a password in it."""
    u = urllib.parse.urlsplit(url)
    out = [url, url.rstrip("/")] if url.rstrip("/") != endpoint_host(url) else []
    out += [x for x in u.path.split("/") if len(x) >= 8]
    out += [v for _, v in urllib.parse.parse_qsl(u.query) if len(v) >= 8]
    return out + ([u.password] if u.password else [])


def leak_check(paths: list[pathlib.Path], secret_values: list[str]) -> list[str]:
    """The files among paths that hold any of secret_values."""
    needles = [x.encode() for x in secret_values if x]
    return [str(f) for f in paths if f.is_file() and any(n in f.read_bytes() for n in needles)]


def leaks_after(work: pathlib.Path, cfg_path: pathlib.Path, kdir: pathlib.Path, pw: str, fork_url: str) -> tuple:
    """The files the run wrote that hold the throwaway key, its password or a key-bearing part of the fork URL, and
    how many were read. Runs whether or not the rehearsal ended well."""
    from eth_account import Account
    key = ""
    ks = kdir / "rehearsal-publisher"
    if pw and ks.is_file():
        key = Account.decrypt(json.loads(ks.read_text(encoding="utf8")), pw).hex().removeprefix("0x")
    files = [f for f in work.rglob("*") if "keystore" not in f.relative_to(work).parts] + [cfg_path]
    return leak_check(files, [key, pw] + url_secrets(fork_url)), len(files)


def new_safe(rpc: Rpc, owner: str) -> str:
    setup = call_data("setup(address[],uint256,address,bytes,address,address,uint256,address)",
                      ["address[]", "uint256", "address", "bytes", "address", "address", "uint256", "address"],
                      [[owner], 1, ZERO, b"", FALLBACK, ZERO, 0, ZERO])
    data = call_data("createProxyWithNonce(address,bytes,uint256)", ["address", "bytes", "uint256"],
                     [SAFE_SINGLETON, unhex(setup), int.from_bytes(secrets.token_bytes(8), "big")])
    rc = send_unlocked(rpc, owner, SAFE_FACTORY, data)
    need(int(rc["status"], 16) == 1, "the Safe was not created")
    topic = hx(k256(b"ProxyCreation(address,address)"))
    safe = [checksum("0x" + lg["topics"][1][-40:]) for lg in rc["logs"] if lg["topics"][0] == topic][0]
    return safe


def exec_batch(rpc: Rpc, safe: str, owner: str, batch_file: pathlib.Path, chain_id: int) -> dict:
    """The Transaction Builder file as Safe{Wallet} sends it: one Safe transaction, a delegate call to the
    MultiSendCallOnly of the Safe's version with every call of the file, signed by the owner (an approved-by-sender
    signature). The Safe's own getTransactionHash must equal prepare.json's safeTxHash."""
    version = decode(["string"], rpc.call(safe, hx(sel("VERSION()"))))[0]
    MULTI_SEND = MULTI_SEND_BY_VERSION[version][0]
    batch = json.loads(batch_file.read_text(encoding="utf8"))
    calls = [{"to": t["to"], "value": t["value"], "data": t["data"]} for t in batch["transactions"]]
    ms = multisend_data(calls)
    nonce = decode(["uint256"], rpc.call(safe, hx(sel("nonce()"))))[0]
    h = safe_tx_hash(chain_id, safe, MULTI_SEND, ms, 1, nonce)
    got = hx(decode(["bytes32"], rpc.call(safe, call_data(
        "getTransactionHash(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,uint256)",
        ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "uint256"],
        [MULTI_SEND, 0, unhex(ms), 1, 0, 0, 0, ZERO, ZERO, nonce])))[0])
    need(got == h, f"the Safe computes the hash {got}, this script {h}")
    sig = encode(["uint256", "uint256"], [int(owner, 16), 0]) + b"\x01"
    data = call_data(EXEC_SIG, ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address",
                                "address", "bytes"], [MULTI_SEND, 0, unhex(ms), 1, 0, 0, 0, ZERO, ZERO, sig])
    rc = send_unlocked(rpc, owner, safe, data)
    ok = any(lg["topics"][0] == EXEC_SUCCESS for lg in rc["logs"])
    need(int(rc["status"], 16) == 1 and ok, "the Safe transaction did not emit ExecutionSuccess")
    return {"safeVersion": version, "multiSendCallOnly": MULTI_SEND, "safeTxHash": h, "nonce": nonce, "hash": rc["transactionHash"], "gasUsed": int(rc["gasUsed"], 16),
            "calls": len(calls), "block": int(rc["blockNumber"], 16)}


WORK_MARK = ".rehearsal-work"
INPUTS = ("toolkit", "provenanceRepo", "sepoliaState", "fileIndex", "filesBuild", "overlayBuild", "museumRepo")


def reset_work(cfg_path: pathlib.Path, raw: dict) -> pathlib.Path:
    """The rehearsal's output folder, made empty. It may not be the config's folder or hold the config or an input
    the config names, and a folder that exists already must carry the mark this function leaves, so the reset
    deletes only a folder an earlier rehearsal made."""
    base = cfg_path.parent
    work = (base / raw["work"]).resolve()
    inputs = [cfg_path] + [(base / raw[k]).resolve() for k in INPUTS if raw.get(k)]
    held = [str(x) for x in inputs if x == work or work in x.parents]
    need(not held, f"work {work} holds {held[0] if held else ''}: name a folder of its own for the rehearsal's output")
    if work.exists():
        need((work / WORK_MARK).is_file(), f"{work} exists and has no {WORK_MARK} file, so no rehearsal made it: "
                                           f"remove it or name another folder")
        shutil.rmtree(work)
    (work / "logs").mkdir(parents=True)
    (work / WORK_MARK).write_text("made by rehearse_fork.py; the next rehearsal empties this folder\n", encoding="utf8")
    return work


def stop_process(proc: subprocess.Popen | None, wait: int = 20):
    """Ends proc if it still runs and waits for it, after a kill too, so that it writes nothing more."""
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(wait)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--fork-url", required=True)
    ap.add_argument("--port", type=int, default=8575)
    ap.add_argument("--safe", help="impersonate this Safe on the fork instead of creating one")
    ap.add_argument("--interrupt-after", type=int, default=0)
    a = ap.parse_args()
    cfg_path = pathlib.Path(a.config).resolve()
    raw = load_json(cfg_path)
    work = reset_work(cfg_path, raw)
    anvil = start_anvil(a.fork_url, a.port, work / "logs" / "anvil.log")
    rpc = Rpc(f"http://127.0.0.1:{a.port}")
    t_start = time.time()
    kdir, pw = work / "keystore", ""
    pub = None
    try:
        fork_block = int(rpc.block()["number"], 16)
        need(rpc.chain_id() == 1, "the fork is not of chain 1")
        for addr in (SAFE_FACTORY, SAFE_SINGLETON, FALLBACK) + tuple(m for m, _ in MULTI_SEND_BY_VERSION.values()):
            need(rpc.code(addr), f"{addr} has no code on the fork")
        acct0 = checksum(rpc("eth_accounts")[0])
        if a.safe:
            safe = checksum(a.safe)
            owners = decode(["address[]"], rpc.call(safe, hx(sel("getOwners()"))))[0]
            signer = checksum(owners[0])
            threshold = decode(["uint256"], rpc.call(safe, hx(sel("getThreshold()"))))[0]
            if threshold != 1:
                rpc("anvil_setStorageAt", safe, hx((4).to_bytes(32, "big")), hx((1).to_bytes(32, "big")))  # slot 4
                need(decode(["uint256"], rpc.call(safe, hx(sel("getThreshold()"))))[0] == 1, "threshold not set")
            rpc("anvil_impersonateAccount", signer)
            rpc("anvil_setBalance", signer, hex(10**18))
            version = decode(["string"], rpc.call(safe, hx(sel("VERSION()"))))[0]
            say(f"the owner Safe {safe} (v{version}) as the fork holds it: threshold {threshold}"
                f"{', set to 1 on the fork' if threshold != 1 else ''}; its owner {signer} impersonated on the fork")
        else:
            signer = acct0
            safe = new_safe(rpc, signer)
            say(f"a new Safe 1.4.1 on the fork: {safe}, 1 of 1, owner {signer} (an Anvil test account)")
        # A throwaway publisher key: a keystore made for this run, with a random password that lives in this process.
        kdir = work / "keystore"
        kdir.mkdir()
        pw = secrets.token_urlsafe(24)
        out = subprocess.run(["cast", "wallet", "new", str(kdir), "rehearsal-publisher"],
                             capture_output=True, text=True, env={**os.environ, "CAST_PASSWORD": pw})
        need(out.returncode == 0, "cast wallet new failed")
        publisher = checksum([x.split()[-1] for x in out.stdout.splitlines() if x.startswith("Address:")][0])
        rpc("anvil_setBalance", publisher, hex(2 * 10**18))
        say(f"throwaway publisher {publisher}, funded with 2 ETH on the fork only")
        raw.update({"rpc": f"http://127.0.0.1:{a.port}", "owner": safe, "publisher": publisher, "registry": "",
                    "deployDay": datetime.datetime.now(datetime.timezone.utc).date().isoformat()})
        write_json(cfg_path, raw, indent=2)
        py = [sys.executable, "-X", "utf8"]
        r = subprocess.run(py + [str(HERE / "prepare_mainnet.py"), "--config", str(cfg_path)])
        need(r.returncode == 0, "prepare_mainnet.py stopped")
        cfg = Config(str(cfg_path))
        r = subprocess.run(py + [str(HERE / "publish_mainnet.py"), "--config", str(cfg_path), "preflight"])
        need(r.returncode == 0, "preflight stopped")

        def start_publisher(n: int) -> subprocess.Popen:
            log = open(work / "logs" / f"publisher-{n}.log", "w", encoding="utf8")
            p = subprocess.Popen(py + [str(HERE / "publish_mainnet.py"), "--config", str(cfg_path), "run",
                                       "--keystore", str(kdir / "rehearsal-publisher"), "--password-stdin"],
                                 stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT, text=True)
            p.stdin.write(pw + "\n")
            p.stdin.close()
            return p

        pub = start_publisher(1)
        safe_done, restarted, exec_info, open_replay = False, False, None, None
        while True:
            if not safe_done and rpc.code(cfg.registry):
                time.sleep(2)
                exec_info = exec_batch(rpc, safe, signer, work / "safe-tx-builder.json", 1)
                prep = load_json(work / "prepare.json")["safe"]
                need(exec_info["safeTxHash"] == prep["safeTxHash"] and exec_info["multiSendCallOnly"] == prep[
                    "multiSendCallOnly"], f"the Safe transaction hash {exec_info['safeTxHash']} is not prepare.json's "
                                          f"{prep['safeTxHash']}")
                safe_done = True
                say(f"Safe transaction executed: {exec_info['calls']} calls, {exec_info['gasUsed']:,} gas, "
                    f"Safe tx hash {exec_info['safeTxHash']}")
            if a.interrupt_after and not restarted:
                rows = [json.loads(x) for x in (work / "logs" / "receipts.jsonl").read_text(encoding="utf8").splitlines()] \
                    if (work / "logs" / "receipts.jsonl").exists() else []
                if sum(1 for x in rows if x["event"] == "receipt" and x["step"].startswith("publish")) >= a.interrupt_after:
                    pub.kill()
                    pub.wait()
                    say(f"publisher stopped after {a.interrupt_after} publish receipts; starting it again")
                    # While release 1 is open, a batch already on the registry is refused by its expected version.
                    first = load_json(work / "plan" / "plan.json")["batches"][0]["data"]
                    try:
                        rpc.estimate(publisher, cfg.registry, first)
                        open_replay = "accepted"
                    except RpcError as e:
                        open_replay = explain_revert(e.data) if e.data else str(e)
                    need(open_replay.startswith("VersionMismatch"),
                         f"the first batch sent again while release 1 is open was not refused by its version: "
                         f"{open_replay}")
                    say(f"the first batch sent again while release 1 is open is refused: {open_replay[:90]}")
                    restarted = True
                    pub = start_publisher(2)
            if pub.poll() is not None:
                break
            time.sleep(1)
        need(pub.returncode == 0, f"the publisher stopped with exit code {pub.returncode}; see logs/publisher-*.log")
        # A batch sent a second time is refused (PUB-5).
        plan = load_json(work / "plan" / "plan.json")
        try:
            rpc.estimate(publisher, cfg.registry, plan["batches"][0]["data"])
            replay = "accepted"
        except RpcError as e:
            replay = explain_revert(e.data) if e.data else str(e)
        need(replay.startswith("ReleaseNotOpen") or replay.startswith("VersionMismatch"),
             f"a replayed batch was not refused as expected: {replay}")
        say(f"after the seal, the first batch sent again is refused: {replay[:90]}")
        st = subprocess.run(py + [str(HERE / "publish_mainnet.py"), "--config", str(cfg_path), "status"],
                            capture_output=True, text=True)
        status = json.loads(st.stdout)
        # verify-release reads at the finalized block, which Anvil puts 64 blocks behind the head: mine past it, as
        # mainnet does in about 13 minutes.
        rpc("anvil_mine", hex(70), "0x0")
        say(f"mined 70 empty blocks; finalized block {int(rpc('eth_getBlockByNumber', 'finalized', False)['number'], 16):,}")
        v = subprocess.run(py + [str(HERE / "publish_mainnet.py"), "--config", str(cfg_path), "verify", "--local-gateway"],
                           capture_output=True, text=True)
        print(v.stdout[-2500:])
        verify_ok = v.returncode == 0
        rows = [json.loads(x) for x in (work / "logs" / "receipts.jsonl").read_text(encoding="utf8").splitlines()]
        rc = [x for x in rows if x["event"] == "receipt"]
        need(len(rc) == status["publisherNonce"] == len({x["nonce"] for x in rc}),
             f"receipts.jsonl holds {len(rc)} receipts; the publisher's nonce is {status['publisherNonce']}")
        live = Rpc(a.fork_url)
        base = int(live.block()["baseFeePerGas"], 16)
        tip = int(cfg.tip_gwei * 10**9)
        pub_gas = sum(x["gasUsed"] for x in rc)
        total = pub_gas + exec_info["gasUsed"]
        by_step = {}
        for x in rc:
            key = "publish" if x["step"].startswith("publish") else x["step"]
            s = by_step.setdefault(key, {"transactions": 0, "gas": 0, "records": 0})
            s["transactions"] += 1
            s["gas"] += x["gasUsed"]
            s["records"] += x.get("records", 0)
        prep = load_json(work / "prepare.json")
        report = {
            "tools": tools_commit(), "toolkit": prep.get("toolkit"), "planSha256": prep.get("planSha256"),
            "lineage": prep.get("lineage"), "deployDay": prep.get("deployDay"),
            "forkBlock": fork_block, "forkEndpoint": endpoint_host(a.fork_url), "hardfork": "osaka", "registry": cfg.registry,
            "safe": safe, "safeMode": "the owner Safe as the fork holds it, its owner impersonated" if a.safe
            else "new 1-of-1 Safe 1.4.1 on the fork",
            "publisher": publisher, "records": plan["recordCount"], "batchesPlanned": len(plan["batches"]),
            "publisherTransactions": len(rc), "publisherGas": pub_gas, "safeTransaction": exec_info,
            "totalGas": total, "byStep": by_step,
            "largestPublishGas": max(x["gasUsed"] for x in rc if x["step"].startswith("publish")),
            "gasPerRecord": round(by_step["publish"]["gas"] / by_step["publish"]["records"]),
            "interruptedAndResumed": restarted, "openReplayRefused": open_replay, "replayRefused": replay,
            "status": status,
            "verifyRelease": "OK" if verify_ok else "NOT OK", "verifyTail": v.stdout.strip().splitlines()[-3:],
            "mainnetBaseFeeGwei": base / 1e9, "tipGwei": tip / 1e9,
            "costEthAtBaseFee": total * (base + tip) / 1e18,
            "costEthAt1Gwei": total * 10**9 / 1e18,
            "minutes": round((time.time() - t_start) / 60, 1),
        }
        write_json(work / "rehearsal-report.json", report)
        say(f"{'GREEN' if verify_ok else 'NOT GREEN'}: {plan['recordCount']} records, {len(rc)} publisher transactions "
            f"+ 1 Safe transaction, {total:,} gas; {report['costEthAtBaseFee']:.4f} ETH at the live base fee "
            f"{base / 1e9:.3f} gwei + tip {tip / 1e9} gwei, {report['costEthAt1Gwei']:.4f} ETH at 1 gwei; tools "
            f"{report['tools']['commit'][:12]}{'' if report['tools']['clean'] else ' with changes'}")
        need(verify_ok, "verify-release did not end OK")
    finally:
        stop_process(pub)
        stop_process(anvil)
        # No file the run wrote holds the throwaway key, its password or a key-bearing part of the fork URL, whether
        # or not the rehearsal ended well.
        leaks, nfiles = leaks_after(work, cfg_path, kdir, pw, a.fork_url)
        say(f"{nfiles:,} files read: " + (f"{len(leaks)} hold the throwaway key, its password or part of the fork "
                                          f"URL: {leaks[:5]}" if leaks else "none holds the throwaway key, its "
                                                                            "password or part of the fork URL"))
    need(not leaks, f"{len(leaks)} files hold the throwaway key, its password or part of the fork URL")


if __name__ == "__main__":
    main()
