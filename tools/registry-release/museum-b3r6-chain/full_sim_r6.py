"""Release 2 on Sepolia in one eth_simulateV1 request, seal included, with Sepolia's own rules: every Safe
transaction's calls from the Safe (any registrations, then each release batch), one simulated block per Safe
transaction, then the registry's counters and release 6's header read in a last block. A public endpoint may cap
one request's gas; this tries the given RPC and reports what it answers. Sends nothing. Writes full-sim.json.
  python full_sim_r6.py [RPC]"""
import json, os, sys, time, urllib.request
from Crypto.Hash import keccak
RPC = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MUSEUM_RPC", "https://ethereum-sepolia-rpc.publicnode.com")
SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68"
regs = json.load(open("registrations.json"))
batches = json.load(open("batches.json"))
plan = json.load(open("plan.json"))
REGISTRY = plan["address"]


def sel(sig):
    h = keccak.new(digest_bits=256); h.update(sig.encode()); return "0x" + h.digest()[:4].hex()


reg_calls = [[c["data"] for c in regs["calls"]][sum(len(t["calls"]) for t in regs["safeTxs"][:i]):][:len(t["calls"])]
             for i, t in enumerate(regs["safeTxs"])]
blocks = [{"calls": [{"from": SAFE, "to": REGISTRY, "data": d, "gas": hex(10_000_000)} for d in g]} for g in reg_calls]
blocks += [{"calls": [{"from": SAFE, "to": REGISTRY, "data": d, "gas": hex(40_000_000)} for d in b["calls"]]} for b in batches]
reads = ["releaseCount()", "openReleaseId()", "sequenceCount()", "subjectCount()"]
blocks.append({"calls": [{"to": REGISTRY, "data": sel(x)} for x in reads]})
names = [f"registrations {i + 1}" for i in range(len(reg_calls))] + [b["label"] for b in batches] + ["reads"]


def rpc(m, p):
    req = urllib.request.Request(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode(),
                                 {"content-type": "application/json", "user-agent": "6529-provenance-museum-sim"})
    return json.load(urllib.request.urlopen(req, timeout=900))


for attempt in range(6):          # a load-balanced public node answers some requests with a spurious error
    try:
        head = int(rpc("eth_blockNumber", [])["result"], 16)
        r = rpc("eth_simulateV1", [{"blockStateCalls": blocks}, hex(head)])
    except Exception as e:
        r = {"error": str(e)}
    if "error" not in r:
        break
    print("retry:", str(r["error"])[:200], flush=True)
    time.sleep(15)
else:
    json.dump({"rpc": RPC, "error": str(r["error"])[:2000]}, open("full-sim.json", "w"), indent=1)
    sys.exit(f"{RPC}: {str(r['error'])[:300]}")
out = []
for i, blk in enumerate(r["result"][:-1]):
    for j, c in enumerate(blk["calls"]):
        out.append({"block": i, "name": names[i], "call": j, "status": c["status"], "gasUsed": int(c["gasUsed"], 16),
                    "error": (c.get("error") or {}).get("message", "")})
after = {x: int(c["returnData"], 16) for x, c in zip(reads, r["result"][-1]["calls"])}
seal = out[-1]
n = len(plan["records"])
ok = (all(c["status"] == "0x1" for c in out) and after["releaseCount()"] == plan["release"] and after["openReleaseId()"] == 0
      and after["sequenceCount()"] == plan["firstSequence"] - 1 + n)
json.dump({"rpc": RPC, "block": head, "calls": out, "after": after, "ok": ok}, open("full-sim.json", "w"), indent=1)
per = [sum(c["gasUsed"] for c in out if c["block"] == i) for i in range(len(blocks) - 1)]
print(f"{RPC} at block {head}: {len(out)} calls in {len(blocks) - 1} blocks, {sum(c['status'] != '0x1' for c in out)} failed; "
      f"total gas {sum(per):,}, largest Safe transaction {max(per):,}; sealRelease status {seal['status']} gas "
      f"{seal['gasUsed']:,}; after: {after}; ok {ok}")
sys.exit(0 if ok else 1)
