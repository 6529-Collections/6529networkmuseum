"""The current catalog before release 4: every subject's versions from the published payloads of releases 1
to 3 (museum-v11, museum-v12, museum-r3/build), checked byte for byte against their content hashes, and
compared with the registry read at a finalized block (chain-state.json in the chain folder beside this one, which
chain_state.mjs writes with toolkit v0.7.2).
Writes current.json: for each subject its newest version, the release that holds it, the payload file, and
every earlier version's effective_at, only when the local payloads and the chain agree (a failed run leaves
current.json as it was). Reads only local files.

    python current.py"""
import json
import os
import pathlib
import sys
from collections import Counter

from Crypto.Hash import keccak

if not __debug__:
    sys.exit("run without -O")

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
RELEASES = [(1, S / "museum-v11"), (2, S / "museum-v12"), (3, S / "museum-r3" / "build")]


def k(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return "0x" + h.digest().hex()


subjects = {}
for rel, d in RELEASES:
    meta = json.loads((d / "records.json").read_text(encoding="utf8"))
    for r in meta["records"]:
        b = (d / r["payload"]).read_bytes()
        if k(b) != r["contentHash"]:
            sys.exit(f"release {rel} {r['local_id']}: the payload's Keccak-256 is not its contentHash {r['contentHash']}")
        p = json.loads(b)
        version = r.get("version") or 1
        s = subjects.setdefault(r["subjectId"], {"local_id": r["local_id"], "record_type": r["record_type"], "versions": {}})
        if s["local_id"] != r["local_id"]:
            sys.exit(f"subject {r['subjectId']}: local_id {r['local_id']} in release {rel}, {s['local_id']} before")
        s["versions"][version] = {"release": rel, "digest": r["contentHash"], "effectiveAt": r["effectiveAt"],
                                  "effective_at": p["effective_at"], "payload": str((d / r["payload"]).relative_to(S)),
                                  "status": p.get("status"), "label": r["label"]}

chain = json.loads((S / "museum-b3r17-chain" / "chain-state.json").read_text(encoding="utf8"))
on_chain = {}
for v in chain["versions"]:
    on_chain.setdefault(v["subjectId"].lower(), {})[v["version"]] = v
problems = []
for sid, s in subjects.items():
    cv = on_chain.get(sid.lower(), {})
    if sorted(cv) != sorted(s["versions"]):
        problems.append(f"{s['local_id']}: local versions {sorted(s['versions'])}, chain {sorted(cv)}")
        continue
    for n, v in s["versions"].items():
        c = cv[n]
        if c["digest"].lower() != v["digest"].lower() or c["releaseId"] != v["release"] or c["deleted"] \
                or c["effectiveAt"] != v["effectiveAt"] or c["label"] != v["label"]:
            problems.append(f"{s['local_id']} v{n}: chain {c['digest'][:12]} r{c['releaseId']} deleted={c['deleted']} "
                            f"eff={c['effectiveAt']} label={c['label']!r}; local {v['digest'][:12]} r{v['release']} "
                            f"eff={v['effectiveAt']} label={v['label']!r}")
extra = set(on_chain) - {sid.lower() for sid in subjects}
problems += [f"subject {x} is on chain only" for x in sorted(extra)]

out = {}
for sid, s in subjects.items():
    newest = max(s["versions"])
    v = s["versions"][newest]
    out[s["local_id"]] = {"subjectId": sid, "record_type": s["record_type"], "version": newest, "release": v["release"],
                          "digest": v["digest"], "payload": v["payload"], "status": v["status"], "label": v["label"],
                          "effective_at": v["effective_at"],
                          "earlier_effective_at": {str(n): x["effective_at"] for n, x in sorted(s["versions"].items())}}
newest_in = Counter(v["release"] for v in out.values())
print(f"{len(out)} subjects, {sum(len(s['versions']) for s in subjects.values())} versions; newest version by release: "
      f"{dict(sorted(newest_in.items()))}; status {dict(Counter(v['status'] for v in out.values()))}")
print(f"chain at finalized block {chain['block']} ({chain['rpc']}): {len(on_chain)} subjects, "
      f"{sum(len(v) for v in on_chain.values())} versions; {len(problems)} differences from the local payloads")
for p in problems[:20]:
    print("  ", p)
if problems:
    sys.exit("current.json not written")
tmp = HERE / "current.json.tmp"
tmp.write_text(json.dumps({"chainBlock": chain["block"], "chainRpc": chain["rpc"],
                           "overview": chain["overview"], "subjects": out}, indent=1), encoding="utf8")
os.replace(tmp, HERE / "current.json")
