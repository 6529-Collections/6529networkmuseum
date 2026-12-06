"""Packs release 6 of the beta.3 registry into Safe batches and builds each Safe transaction. Any registrations
(registrations.json, toolkit v0.5.5; usually none) go first; the release batches follow at the next nonces.

  python batches_r6.py pack                 writes batches.json from plan.json and sim.json
  python batches_r6.py simulate             simulates every release batch on Sepolia from the Safe, after the
                                            registrations and (for a later batch) openRelease; writes batch-sim.json
  python batches_r6.py safetxs              every Safe transaction in order with its to, operation and data, into
                                            safetxs.json
  python batches_r6.py hash N               the Safe transaction hash of Safe transaction N (0-based) at the Safe's
                                            current nonce (run_r6.ps1 signs it when N is next)
  python batches_r6.py hashes               every Safe transaction's hash, the first at the Safe's current nonce read
                                            from the chain and each next one at the nonce after; writes
                                            safetx-hashes.json
  python batches_r6.py exec N SIGS          writes exec-N.hex, the Safe execTransaction calldata
  python batches_r6.py next                 the next Safe transaction to send, from the registry's state; -1 when
                                            release 6 is sealed
"""
import json, os, sys, time, urllib.error, urllib.request
from Crypto.Hash import keccak
from eth_abi import encode

RPC = os.environ.get("MUSEUM_RPC", "https://ethereum-sepolia-rpc.publicnode.com")
SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68"
REGISTRY = "0xD21b24aE64D82685B0752db11Fe6af473999A55C"
MULTI_SEND = "0x9641d764fc13c8B624c04430C7356C1C7C8102e2"     # MultiSendCallOnly 1.4.1, as release 1 used
BUDGET = 38_000_000
JCS_ID = bytes.fromhex("886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044")
HASHREF = "(uint16,bytes32,bytes32)"
RECORD = f"(bytes32,bytes32,bytes32,{HASHREF},uint64,bytes,bytes32,string,uint32)"
ZERO = "0x" + "00" * 20
RELEASE = 6
BASE_SEQUENCE = 4478       # the records of releases 1 to 5


def k(b):
    h = keccak.new(digest_bits=256); h.update(b); return h.digest()


def sel(sig):
    return k(sig.encode())[:4]


def rpc(method, params):
    for _ in range(8):
        req = urllib.request.Request(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
                                     {"content-type": "application/json", "user-agent": "6529-provenance-museum"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300))
        except urllib.error.HTTPError as e:      # a public endpoint's rate limit: wait and read again
            if e.code not in (429, 502, 503, 504):
                raise
            time.sleep(10 + 10 * _)
            continue
        if "error" not in r or "intrinsic gas" not in r["error"]["message"]:
            return r
    return r


def b32(h):
    return bytes.fromhex(h[2:])


def record_tuple(r):
    return (b32(r["subjectId"]), k(r["recordType"].encode()), b32(r["schemaId"]), (1, b32(r["digest"]), JCS_ID),
            r["effectiveAt"], bytes.fromhex(r["cid"][2:]), b"\x00" * 32, r["label"], r["expectedVersion"])


def publish_call(records):
    return "0x" + (sel(f"publish(uint32,{RECORD}[])") + encode(["uint32", RECORD + "[]"], [RELEASE, [record_tuple(r) for r in records]])).hex()


def seal_call(n):
    return "0x" + (sel("sealRelease(uint32,uint32)") + encode(["uint32", "uint32"], [RELEASE, n])).hex()


def multisend(calls):
    packed = b""
    for d in calls:
        data = bytes.fromhex(d[2:])
        packed += b"\x00" + bytes.fromhex(REGISTRY[2:]) + (0).to_bytes(32, "big") + len(data).to_bytes(32, "big") + data
    return "0x" + (sel("multiSend(bytes)") + encode(["bytes"], [packed])).hex()


def pack():
    plan = json.load(open("plan.json"))
    if not plan["records"]:
        sys.exit("plan.json holds no record: nothing to pack")
    sim = {o["label"]: o["gasUsed"] for o in json.load(open("sim.json"))["calls"]}
    recs = plan["records"]
    groups, cur, used = [], [], sim["openRelease"]
    for r in recs:
        g = sim[r["path"]]
        if cur and used + g > BUDGET:
            groups.append(cur); cur, used = [], 0
        cur.append(r); used += g
    groups.append(cur)
    batches = []
    for i, grp in enumerate(groups):
        calls = ([plan["openRelease"]] if i == 0 else []) + [publish_call(grp)] + ([seal_call(len(recs))] if i == len(groups) - 1 else [])
        batches.append({"label": f"6529 Network Museum catalog, release {RELEASE}, part {i + 1} of {len(groups)}: {len(grp)} records",
                        "calls": calls, "records": len(grp), "first": grp[0]["path"], "last": grp[-1]["path"]})
    json.dump(batches, open("batches.json", "w"), indent=1)
    sizes = [(len(multisend(b["calls"])) - 2) // 2 for b in batches]
    print(f"{len(batches)} release batches of {min(b['records'] for b in batches)} to {max(b['records'] for b in batches)} "
          f"records, {min(sizes):,} to {max(sizes):,} calldata bytes; the first opens release {RELEASE}, the last seals it")


def prefix_blocks(with_open):
    regs = json.load(open("registrations.json"))
    plan = json.load(open("plan.json"))
    blocks = [{"calls": [{"from": SAFE, "to": REGISTRY, "data": x["data"], "gas": hex(10_000_000)} for x in regs["calls"]]}] if regs["calls"] else []
    if with_open:
        blocks.append({"calls": [{"from": SAFE, "to": REGISTRY, "data": plan["openRelease"], "gas": hex(5_000_000)}]})
    return blocks


def simulate():
    """Each release batch on Sepolia with eth_simulateV1, from the Safe, after the registrations; a later batch
    after openRelease too (the earlier batches' records are left out: a publish does not depend on them). The last
    batch's sealRelease needs every record published: it is left out here and run by full_sim_r6.py and
    fork_sim_r6.py."""
    batches = json.load(open("batches.json"))
    seal = seal_call(sum(b["records"] for b in batches))
    head = int(rpc("eth_blockNumber", [])["result"], 16)
    out = []
    for i, b in enumerate(batches):
        blk = {"calls": [{"from": SAFE, "to": REGISTRY, "data": d, "gas": hex(40_000_000)} for d in b["calls"] if d != seal]}
        blocks = prefix_blocks(i > 0) + [blk]
        for attempt in range(15):
            if attempt:
                time.sleep(10)
            try:
                r = rpc("eth_simulateV1", [{"blockStateCalls": blocks}, hex(head)])
            except Exception as e:
                r = {"error": {"message": str(e)}}
            if "error" not in r:
                break
        else:
            sys.exit(f"batch {i}: simulation error: " + r["error"]["message"][:200])
        pre_ok = all(c["status"] == "0x1" for blk_ in r["result"][:-1] for c in blk_["calls"])
        calls = r["result"][-1]["calls"]
        st = [c["status"] for c in calls]
        gas = sum(int(c["gasUsed"], 16) for c in calls)
        ok = pre_ok and all(x == "0x1" for x in st)
        out.append({"batch": i, "label": b["label"], "calls": len(st), "allSucceed": ok, "gasUsed": gas,
                    "sealLeftOut": seal in b["calls"]})
        print(i, b["label"], "| gas", f"{gas:,}", "| ok" if ok else "| FAILED", flush=True)
    json.dump({"simulatedAtBlock": head, "batches": out}, open("batch-sim.json", "w"), indent=1)
    good = all(o["allSucceed"] for o in out)
    print("at block", head, "| batches", len(out), "| all succeed", good,
          "| total gas", f"{sum(o['gasUsed'] for o in out):,}", "| largest", f"{max(o['gasUsed'] for o in out):,}")
    sys.exit(0 if good else 1)


def safetxs():
    """Every Safe transaction in order: any registration SafeTxs, then one MultiSendCallOnly batch per release part."""
    regs = json.load(open("registrations.json"))
    out = [{"label": f"registrations, part {i + 1} of {len(regs['safeTxs'])}: {len(t['calls'])} calls", "to": t["to"],
            "operation": t["operation"], "data": t["data"]} for i, t in enumerate(regs["safeTxs"])]
    for b in json.load(open("batches.json")):
        out.append({"label": b["label"], "to": MULTI_SEND, "operation": 1, "data": multisend(b["calls"])})
    json.dump(out, open("safetxs.json", "w"), indent=1)
    return out


def safe_nonce():
    # a lagging load-balanced node can return the nonce before the last Safe transaction; take the highest read
    return max(int(rpc("eth_call", [{"to": SAFE, "data": "0xaffed0e0"}, "latest"])["result"], 16) for _ in range(5))


def safe_hash(n, file="safetxs.json"):
    t = json.load(open(file))[n]
    call = "0x" + (sel("getTransactionHash(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,uint256)") + encode(
        ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "uint256"],
        [t["to"], 0, bytes.fromhex(t["data"][2:]), t["operation"], 0, 0, 0, ZERO, ZERO, safe_nonce()])).hex()
    return rpc("eth_call", [{"to": SAFE, "data": call}, "latest"])["result"]


def safe_hashes():
    txs = json.load(open("safetxs.json"))
    n0 = safe_nonce()
    out = []
    for i, t in enumerate(txs):
        call = "0x" + (sel("getTransactionHash(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,uint256)") + encode(
            ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "uint256"],
            [t["to"], 0, bytes.fromhex(t["data"][2:]), t["operation"], 0, 0, 0, ZERO, ZERO, n0 + i])).hex()
        h = rpc("eth_call", [{"to": SAFE, "data": call}, "latest"])["result"]
        out.append({"safeTx": i, "label": t["label"], "to": t["to"], "operation": t["operation"], "nonce": n0 + i,
                    "dataBytes": (len(t["data"]) - 2) // 2, "safeTxHash": h})
        print(f"{i} nonce {n0 + i}: {h} | {t['label']}")
    json.dump({"safe": SAFE, "nonce": n0, "safeTxs": out}, open("safetx-hashes.json", "w"), indent=1)


def exec_data(n, sigs, file="safetxs.json"):
    t = json.load(open(file))[n]
    call = "0x" + (sel("execTransaction(address,uint256,bytes,uint8,uint256,uint256,uint256,address,address,bytes)") + encode(
        ["address", "uint256", "bytes", "uint8", "uint256", "uint256", "uint256", "address", "address", "bytes"],
        [t["to"], 0, bytes.fromhex(t["data"][2:]), t["operation"], 0, 0, 0, ZERO, ZERO, bytes.fromhex(sigs[2:])])).hex()
    open(f"exec-{n}.hex", "w").write(call)
    return len(call) // 2 - 1


def chain_next():
    """Which Safe transaction comes next, from the registry's state: the registration counts for any registration
    SafeTxs, then release 6's records (sequenceCount past releases 1 to 5's 4,478) for the release batches."""
    if rpc("eth_getCode", [REGISTRY, "latest"])["result"] in ("0x", None):
        sys.exit("the registry is not deployed")

    def u(sig):
        return max(int(rpc("eth_call", [{"to": REGISTRY, "data": "0x" + sel(sig).hex()}, "latest"])["result"], 16) for _ in range(5))
    regs = json.load(open("registrations.json"))
    if regs["safeTxs"]:
        before = regs["registered"]["canonicalizations"] + regs["registered"]["recordTypes"] + regs["registered"]["schemas"]
        done_calls = u("canonicalizationCount()") + u("recordTypeCount()") + u("schemaCount()") - before
        total = 0
        for i, t in enumerate(regs["safeTxs"]):
            total += len(t["calls"])
            if done_calls < total:
                return i
    base = len(regs["safeTxs"])
    releases, open_id = u("releaseCount()"), u("openReleaseId()")
    if releases >= RELEASE and open_id == 0:
        return -1
    if releases < RELEASE - 1 or (open_id not in (0, RELEASE)):
        sys.exit(f"the registry is at release {releases}, open {open_id}: not the state release {RELEASE} follows")
    done = u("sequenceCount()") - BASE_SEQUENCE
    batches = json.load(open("batches.json"))
    total = 0
    for i, b in enumerate(batches):
        total += b["records"]
        if done < total:
            return base + i
    return base + len(batches) - 1


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pack": pack()
    elif cmd == "simulate": simulate()
    elif cmd == "safetxs": print(len(safetxs()), "Safe transactions")
    elif cmd == "hash": print(safe_hash(int(sys.argv[2])))
    elif cmd == "hashes": safe_hashes()
    elif cmd == "exec": print(exec_data(int(sys.argv[2]), sys.argv[3]))
    elif cmd == "next": print(chain_next())
