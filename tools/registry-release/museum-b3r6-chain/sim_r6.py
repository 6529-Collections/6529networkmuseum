"""Simulates release 6 on Sepolia with eth_simulateV1, on today's Sepolia state and rules: any registrations
(registrations.json, usually none), openRelease 6, then each record's publish from the owner Safe with its expected
prior version. Records each call's gas in sim.json, which batches_r6.py packs from. Sends nothing.

A public endpoint refuses one request with thousands of calls, so the publishes go in requests of at most CHUNK
calls; each request registers and opens the release first. A publish's gas does not depend on the other publishes.
sealRelease needs every record published: full_sim_r6.py and fork_sim_r6.py run it."""
import json, os, time, urllib.request
RPC = os.environ.get("MUSEUM_RPC", "https://ethereum-sepolia-rpc.publicnode.com")
SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68"
CHUNK = int(os.environ.get("CHUNK", "480"))


def rpc(method, params):
    req = urllib.request.Request(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
                                 {"content-type": "application/json", "user-agent": "6529-provenance-museum-sim"})
    return json.load(urllib.request.urlopen(req, timeout=300))


regs = json.load(open("registrations.json"))
plan = json.load(open("plan.json"))
REGISTRY = plan["address"]


def c(data, gas, frm=SAFE, to=None):
    return {"from": frm, "to": to or REGISTRY, "data": data, "gas": hex(gas)}


prefix = ([[c(x["data"], 10_000_000) for x in regs["calls"]]] if regs["calls"] else []) + [[c(plan["openRelease"], 5_000_000)]]
prefix_labels = ([[f"{x['kind']} {x['literal']}" for x in regs["calls"]]] if regs["calls"] else []) + [["openRelease"]]
recs = plan["records"]
out = []
head = int(rpc("eth_blockNumber", [])["result"], 16)
for start in range(0, len(recs), CHUNK):
    part = recs[start:start + CHUNK]
    blocks, labels = [list(b) for b in prefix], [list(x) for x in prefix_labels]
    for i in range(0, len(part), 120):
        chunk = part[i:i + 120]
        blocks.append([c(r["publishOne"], 3_000_000) for r in chunk]); labels.append([r["path"] for r in chunk])
    for attempt in range(15):
        if attempt:
            time.sleep(10)            # a load-balanced public node: another try usually reaches a healthy one
        try:
            r = rpc("eth_simulateV1", [{"blockStateCalls": [{"calls": b} for b in blocks]}, hex(head)])
        except Exception as e:          # a 503 from the endpoint: try again
            r = {"error": {"message": str(e)}}
        if "error" not in r:
            break
        print("retry:", r["error"]["message"][:120])
    else:
        raise SystemExit("simulation failed fifteen times")
    for bi, block in enumerate(r["result"]):
        for ci, call in enumerate(block["calls"]):
            if bi < len(prefix) and start:
                continue
            out.append({"label": labels[bi][ci], "status": call["status"], "gasUsed": int(call["gasUsed"], 16),
                        "error": (call.get("error") or {}).get("message", "")})
    print(f"calls {start + 1}-{start + len(part)} simulated", flush=True)
json.dump({"simulatedAtBlock": head, "rpc": RPC, "calls": out}, open("sim.json", "w"), indent=1)
bad = [o for o in out if o["status"] != "0x1"]
nreg = len(regs["calls"])
print(f"at block {head}: {len(out)} calls simulated, {len(bad)} failed")
for o in bad[:10]: print("  FAILED", o["label"], o["error"][:160])
print(f"registrations {sum(o['gasUsed'] for o in out[:nreg]):,} ({nreg} calls) | openRelease {out[nreg]['gasUsed']:,} | "
      f"records {sum(o['gasUsed'] for o in out[nreg + 1:]):,} ({len(recs)}) | total without the seal {sum(o['gasUsed'] for o in out):,}")
raise SystemExit(1 if bad else 0)
