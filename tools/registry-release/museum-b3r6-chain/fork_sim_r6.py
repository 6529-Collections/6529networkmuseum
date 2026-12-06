"""Release 4 on a local Anvil fork of Sepolia (chain ID 11155111), seal included, then checked with toolkit v0.5.5's
own examples/verify-release.mjs. Sends nothing to Sepolia; nothing is pinned or signed.

1. The fork holds the beta.3 registry as Sepolia does: the code hash, owner the Safe, releases 1 to 5 sealed with
   4,478 records, release 6 not open; the Safe's nonce is read from the fork.
2. Every Safe transaction of safetxs.json (any registrations, then the release batches) through the real Safe
   v1.4.1 and MultiSendCallOnly: two of the Safe's three owners, impersonated, approve the SafeTx hash with
   approveHash, and the impersonated deployer calls execTransaction with their approved-hash signatures. Each must
   emit ExecutionSuccess.
3. The registry afterwards: release 6 sealed with every record from sequence 4,479, opened and sealed by the Safe,
   its header naming plan.json's manifest digest, label and commit; the counters; each record's subject at the
   planned version and digest.
4. verify_release.py: toolkit v0.5.5's verify-release.mjs --files for release 6, and without --files for releases 5, 4, 3, 2 and 1,
   at the fork's head, with gateway.mjs serving the builds' bytes by CID.

Anvil runs Osaka, not Sepolia's rules, so its gas is not Sepolia's: sim_r6.py, batches_r6.py simulate and
full_sim_r6.py give Sepolia's. Writes fork-sim.json. Stops Anvil and the gateway on exit.
  python fork_sim_r6.py [--port 8572] [--gateway-port 8592]"""
import json, os, subprocess, sys, time, urllib.request
from Crypto.Hash import keccak
from eth_abi import decode, encode

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
UPSTREAM = os.environ.get("MUSEUM_RPC", "https://ethereum-sepolia-rpc.publicnode.com")
SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68"
OWNERS = ["0x56ec02E81f5Cd36E49cA5382A5f55a00A4906F94", "0xe98BA252eA2f4cF9a4F16De84930b9E7Ec205553"]
DEPLOYER = "0x26A3f4505145b5E6164260cc868e50ddd9863697"
RUNTIME_HASH = "0x8db79d74b0818f766048928187d7d186a7688f0e1c3494bc6db122830207b958"
ZERO = "0x" + "00" * 20
PORT = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8572
GPORT = int(sys.argv[sys.argv.index("--gateway-port") + 1]) if "--gateway-port" in sys.argv else 8592
URL = f"http://127.0.0.1:{PORT}"


def k(b):
    h = keccak.new(digest_bits=256); h.update(b); return h.digest()


def sel(sig):
    return k(sig.encode())[:4]


def rpc(method, params):
    req = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
                                 {"content-type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=600))
    if "error" in r:
        raise RuntimeError(f"{method}: {r['error']}")
    return r["result"]


def call(to, data, block="latest"):
    return rpc("eth_call", [{"to": to, "data": data}, block])


def u(sig, block="latest", to=None):
    return int(call(to or ADDRESS, "0x" + sel(sig).hex(), block), 16)


def send(frm, to, data, gas=60_000_000):
    tx = rpc("eth_sendTransaction", [{"from": frm, "to": to, "data": data, "gas": hex(gas)}])
    for _ in range(1200):
        rc = rpc("eth_getTransactionReceipt", [tx])
        if rc:
            return rc
        time.sleep(0.5)
    raise SystemExit(f"no receipt for {tx}")


plan = json.load(open(os.path.join(HERE, "plan.json")))
safetxs = json.load(open(os.path.join(HERE, "safetxs.json")))
ADDRESS = plan["address"]
RELEASE = plan["release"]
n = len(plan["records"])
report = {"upstream": UPSTREAM}
# a node already on either port (a fork left by an earlier run) would answer in place of this run's fork
import socket  # noqa: E402
for p_ in (PORT, GPORT):
    with socket.socket() as so:
        if so.connect_ex(("127.0.0.1", p_)) == 0:
            sys.exit(f"port {p_} is in use: stop what listens there before the fork run")
anvil = subprocess.Popen(["anvil", "--fork-url", UPSTREAM, "--port", str(PORT), "--chain-id", "11155111",
                          "--gas-limit", "100000000", "--silent"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(120):
        try:
            rpc("eth_chainId", []); break
        except Exception:
            time.sleep(1)
    report["forkBlock"] = int(rpc("eth_blockNumber", []), 16)
    # 1. the registry as Sepolia holds it
    code = rpc("eth_getCode", [ADDRESS, "latest"])
    before = {x: u(x + "()") for x in ("releaseCount", "openReleaseId", "sequenceCount", "subjectCount", "schemaCount",
                                        "recordTypeCount", "canonicalizationCount")}
    before["frozen"] = u("frozen()") == 1
    before["owner"] = "0x" + call(ADDRESS, "0x" + sel("owner()").hex())[-40:]
    before["codeHash"] = "0x" + k(bytes.fromhex(code[2:])).hex()
    before["safeNonce"] = u("nonce()", to=SAFE)
    report["before"] = before
    assert before["codeHash"] == RUNTIME_HASH and before["owner"].lower() == SAFE.lower() and not before["frozen"], before
    assert before["releaseCount"] == RELEASE - 1 and before["openReleaseId"] == 0 and before["sequenceCount"] == plan["firstSequence"] - 1, before
    print(f"fork of {UPSTREAM} at block {report['forkBlock']}: {before}", flush=True)
    for a in [DEPLOYER, *OWNERS]:
        rpc("anvil_impersonateAccount", [a])
        rpc("anvil_setBalance", [a, hex(10**21)])

    # 2. every Safe transaction through the Safe, signed by approveHash of two owners
    exec_sig = sel("execTransaction(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,bytes)")
    ok_topic = "0x" + k(b"ExecutionSuccess(bytes32,uint256)").hex()

    def exec_safe(i, t):
        data = bytes.fromhex(t["data"][2:])
        nonce = u("nonce()", to=SAFE)
        h = call(SAFE, "0x" + (sel("getTransactionHash(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,uint256)") + encode(
            ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "uint256"],
            [t["to"], 0, data, t["operation"], 0, 0, 0, ZERO, ZERO, nonce])).hex())
        for o in OWNERS:
            r = send(o, SAFE, "0x" + (sel("approveHash(bytes32)") + bytes.fromhex(h[2:])).hex(), 200_000)
            assert r["status"] == "0x1"
        sigs = b"".join(bytes.fromhex(o[2:].lower()).rjust(32, b"\0") + b"\0" * 32 + b"\x01"
                        for o in sorted(OWNERS, key=lambda x: int(x, 16)))
        ex = "0x" + (exec_sig + encode(["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "bytes"],
                                       [t["to"], 0, data, t["operation"], 0, 0, 0, ZERO, ZERO, sigs])).hex()
        r = send(DEPLOYER, SAFE, ex)
        success = r["status"] == "0x1" and any(lg["topics"][0] == ok_topic and lg["address"].lower() == SAFE.lower() for lg in r["logs"])
        print(f"{i} {t['label']}: nonce {nonce}, SafeTx {h}, {'ExecutionSuccess' if success else 'FAILED'}, "
              f"{int(r['gasUsed'], 16):,} gas (Osaka)", flush=True)
        if not success:
            raise SystemExit(f"Safe transaction {i} failed: {r['transactionHash']}")
        return {"safeTx": i, "label": t["label"], "nonce": nonce, "safeTxHash": h, "tx": r["transactionHash"],
                "gasUsedOsaka": int(r["gasUsed"], 16), "success": success}

    report["safeTxs"] = [exec_safe(i, t) for i, t in enumerate(safetxs)]

    # 3. the registry afterwards
    raw = call(ADDRESS, "0x" + (sel("getRelease(uint32)") + RELEASE.to_bytes(32, "big")).hex())
    (rel,) = decode(["(uint32,bool,uint40,uint40,uint32,uint32,address,address,bytes,(uint16,bytes32,bytes32),bytes,bytes32,bytes20,string)"],
                    bytes.fromhex(raw[2:]))
    report["release"] = {"id": RELEASE, "isSealed": rel[1], "firstSequence": rel[4], "recordCount": rel[5], "openedBy": rel[6],
                         "sealedBy": rel[7], "manifestCid": "0x" + rel[8].hex(), "manifestDigest": "0x" + rel[9][1].hex(),
                         "rootCid": "0x" + rel[10].hex(), "sourceCommit": "0x" + rel[12].hex(), "label": rel[13]}
    after = {x: u(x + "()") for x in ("releaseCount", "openReleaseId", "sequenceCount", "subjectCount", "schemaCount",
                                       "recordTypeCount", "canonicalizationCount")}
    after["frozen"] = u("frozen()") == 1
    after["safeNonce"] = u("nonce()", to=SAFE)
    report["after"] = after
    new_subjects = sum(1 for r in plan["records"] if r["expectedVersion"] == 0)
    regs = json.load(open(os.path.join(HERE, "registrations.json")))
    nreg = {"registerCanonicalization": 0, "registerRecordType": 0, "registerSchema": 0}
    for c in regs["calls"]:
        nreg[c["kind"]] += 1
    # each record's subject at the planned version and digest
    cur_sig = sel("current(bytes32)")
    wrong = []
    VERSION = "(uint32,uint32,uint32,bytes32,(uint16,bytes32,bytes32),uint64,uint40,address,bool,uint32,bytes,bytes32,string)"
    for r in plan["records"]:
        out = call(ADDRESS, "0x" + (cur_sig + bytes.fromhex(r["subjectId"][2:])).hex())
        (v,) = decode([VERSION], bytes.fromhex(out[2:]))
        if (v[0] != r["version"] or v[2] != RELEASE or "0x" + v[4][1].hex() != r["digest"] or v[5] != r["effectiveAt"]
                or "0x" + v[10].hex() != r["cid"] or v[12] != r["label"] or v[7].lower() != SAFE.lower() or v[8]):
            wrong.append(r["path"])
    report["recordsAtPlannedVersion"] = n - len(wrong)
    ok = (after["releaseCount"] == RELEASE and after["openReleaseId"] == 0
          and after["sequenceCount"] == before["sequenceCount"] + n
          and after["subjectCount"] == before["subjectCount"] + new_subjects
          and after["schemaCount"] == before["schemaCount"] + nreg["registerSchema"]
          and after["recordTypeCount"] == before["recordTypeCount"] + nreg["registerRecordType"]
          and after["canonicalizationCount"] == before["canonicalizationCount"] + nreg["registerCanonicalization"]
          and not after["frozen"] and after["safeNonce"] == before["safeNonce"] + len(safetxs)
          and rel[1] and rel[4] == plan["firstSequence"] and rel[5] == n
          and rel[6].lower() == SAFE.lower() and rel[7].lower() == SAFE.lower()
          and "0x" + rel[9][1].hex() == plan["manifestDigest"] and rel[13] == plan["label"]
          and rel[12].hex() == plan["museumCommit"] and not wrong)
    report["ok"] = ok
    print(f"after: {after}; release {RELEASE}: {report['release']}; {n} records in {len(safetxs)} Safe transactions; "
          f"subjects at the planned version {n - len(wrong)} of {n}; ok {ok}", flush=True)

    # 4. toolkit v0.5.5's verify-release.mjs, unmodified, through the local stand-in gateway
    block = int(rpc("eth_blockNumber", []), 16)
    report["verify"] = {}
    b1 = [os.path.join(S, "museum-b3", "build"), os.path.join(S, "museum-b3-chain")]
    b2 = [os.path.join(S, "museum-b3r2", "build"), os.path.join(S, "museum-b3r2-chain")]
    b3 = [os.path.join(S, "museum-b3r3", "build"), os.path.join(S, "museum-b3r3-chain")]
    b4 = [os.path.join(S, "museum-b3r4", "build"), os.path.join(S, "museum-b3r4-chain")]
    b5 = [os.path.join(S, "museum-b3r5", "build"), os.path.join(S, "museum-b3r5-chain")]
    b6 = [os.path.join(S, "museum-b3r6", "build"), HERE]
    for name, rel_, files, dirs in (("release 6 --files", RELEASE, True, b6), ("release 5", 5, False, b5),
                                    ("release 4", 4, False, b4), ("release 3", 3, False, b3), ("release 2", 2, False, b2),
                                    ("release 1", 1, False, b1)):
        # The fork reads state it has not seen from the upstream endpoint, which can refuse a read after tens
        # of thousands of them (5 Dec: getRelease(1) failed once after release 2's verification). A read error
        # is tried again; a verification that runs and prints NOT OK is not.
        for attempt in range(3):
            v = subprocess.run([sys.executable, "-X", "utf8", os.path.join(HERE, "verify_release.py"), "--rpc", URL,
                                "--release", str(rel_), "--block", str(block), "--port", str(GPORT),
                                *(["--files"] if files else []), *dirs], capture_output=True, text=True)
            ran = v.stdout.strip().endswith(("OK", "NOT OK"))
            print(f"== toolkit v0.5.5 verify-release, {name}, fork block {block}: exit {v.returncode}"
                  + ("" if ran or attempt == 2 else ", a read failed; trying again in 60 s"), flush=True)
            if ran or attempt == 2:
                break
            err = [l for l in v.stdout.splitlines() + v.stderr.splitlines() if "Error" in l or "Details" in l or "details" in l]
            print("   ", " | ".join(err[:4])[:600], flush=True)
            time.sleep(60)
        report["verify"][name] = {"exit": v.returncode, "attempts": attempt + 1, "output": v.stdout.splitlines()[-12:],
                                  "stderr": v.stderr[-800:]}
        print(v.stdout.strip()[-3000:], flush=True)
        if v.stderr.strip() and v.returncode:
            print(v.stderr.strip()[-800:], flush=True)
    good = ok and all(x["exit"] == 0 for x in report["verify"].values())
    json.dump(report, open(os.path.join(HERE, "fork-sim.json"), "w"), indent=1)
    print("fork simulation", "OK" if good else "NOT OK")
    sys.exit(0 if good else 1)
finally:
    anvil.terminate()
    try:
        anvil.wait(20)
    except subprocess.TimeoutExpired:
        anvil.kill()
