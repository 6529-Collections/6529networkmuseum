"""Prepares everything the owner signs and the publisher sends, from mainnet.json. Sends nothing, pins nothing, signs
nothing, and reads no key.

    python prepare_mainnet.py --config mainnet.json [--rpc URL] [--not-today]

1. The registry build: the provenance checkout named in mainnet.json is at the tag (provenanceTag), its build's
   creation and runtime code hashes equal mainnet.json's and the tag's test/snapshots/ProvenanceRegistry.code.json.
2. The registry address: CREATE2 through the canonical deployer, from the owner Safe, the salt and the creation code.
   mainnet.json's "registry" is set to it.
3. build_mainnet.py and plan_mainnet.py.
4. The owner's one Safe transaction, as a Safe{Wallet} Transaction Builder file (safe-tx-builder.json): the 21
   registrations of profile V1.3 (3 canonicalizations, 9 record types, 9 schemas by hash and CID), which the
   toolkit's profile/tools/bootstrap.py prints, then setPublisher(publisher, true). Safe{Wallet} sends a batch as one
   Safe transaction through MultiSendCallOnly. With an RPC endpoint, it also prints the Safe transaction hash at the
   Safe's current nonce, which Safe{Wallet} shows before signing.

The registrations go to the registry's address, which holds code only after the deployment. A call to an address
without code succeeds and does nothing, so the Safe transaction is signed after the deployment, when
publish_mainnet.py asks for it.

The registry declaration takes effect at 00:00 UTC on mainnet.json's deployDay, and the manifest names its digest,
so the build is made on the day of the deployment: the script refuses a deployDay other than today's date in UTC.
--not-today allows one, for a preview; prepare.json then says so, and publish_mainnet.py refuses to send a preview
anywhere but an Anvil fork.

The toolkit is pinned in common.TOOLKIT_PIN, which mainnet.json's toolkitTag and toolkitDistSha256 must name: its
checkout is at the pinned commit with a clean tree, its dist/ has the pinned hash, and its node_modules was installed
from its pnpm lock file (--show-toolkit prints what the checkout holds). The 21 registration calls (keccak256 of
their call data, in order) must give the pin's registrationsDigest, which is the same on the fork and on mainnet; the
setPublisher call differs, since the rehearsal's publisher is a throwaway key. prepare.json records the toolkit, the
digest, and the versions of Python, Node and the Python packages that ran.

Before writing, it stops unless:
- build/records.json and plan/plan.json are for mainnet.json's registry, lineage and deployDay, made with the
  pinned toolkit; this holds with --skip-build too;
- the owner Safe's singleton (storage slot 0) is a canonical Safe or SafeL2 singleton of its VERSION(), with that
  singleton's code hash, and MultiSendCallOnly of that version holds its code;
- the chain is 1, or the node is Anvil;
- what release 1 writes itself names no Sepolia (lineage fresh) and not the Museum repository on GitHub: every
  payload and label, the manifest, plan.json, the file index's own text and the Safe batch (common.scan_published,
  written to <work>/published-scan.json).

published-scan.json also reports, and stops on nothing, which files the file index lists name Sepolia or the
repository on GitHub (common.scan_under_root): those are the Museum's own files at their commits, published under
release 1's root as they are.

It reads the chain before it writes the Safe file, and it removes an earlier prepare.json before it writes anything,
so a run that stops leaves no prepare.json beside files it did not check. Writes <work>/safe-tx-builder.json,
<work>/published-scan.json and, last, <work>/prepare.json (every value the owner and a second person check)."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys
import time

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402
from common import (MULTI_SEND_BY_VERSION, SAFE_SINGLETONS, Config, Rpc, build_problems, call_data,  # noqa: E402
                    checksum, hx, k256, load_json, need, predict, published_problem, scan_published,
                    scan_summary, scan_under_root, sel, toolkit_check, toolkit_info, unhex, write_json)
from eth_abi import decode, encode  # noqa: E402

SAFE_TX_TYPEHASH = k256(b"SafeTx(address to,uint256 value,bytes data,uint8 operation,uint256 safeTxGas,uint256 baseGas,"
                        b"uint256 gasPrice,address gasToken,address refundReceiver,uint256 nonce)")
DOMAIN_TYPEHASH = k256(b"EIP712Domain(uint256 chainId,address verifyingContract)")


def tx_builder_checksum(batch: dict) -> str:
    """The checksum Safe{Wallet}'s Transaction Builder stores in meta.checksum: keccak256 of its own serialization of
    the file with meta.name set to null and no checksum (safe-react-apps, tx-builder src/lib/checksum.ts)."""
    def ser(v) -> str:
        if isinstance(v, list):
            return "[" + ",".join(ser(x) for x in v) + "]"
        if isinstance(v, dict):
            keys = sorted(v)
            return "{" + json.dumps(keys, separators=(",", ":"), ensure_ascii=False) + "".join(ser(v[k]) + "," for k in keys) + "}"
        return json.dumps(v, separators=(",", ":"), ensure_ascii=False)
    b = {**batch, "meta": {**{k: x for k, x in batch["meta"].items() if k != "checksum"}, "name": None}}
    return hx(k256(ser(b).encode()))


def multisend_data(calls: list[dict]) -> str:
    packed = b"".join(b"\x00" + unhex(c["to"]) + int(c["value"]).to_bytes(32, "big") + len(unhex(c["data"])).to_bytes(32, "big")
                      + unhex(c["data"]) for c in calls)
    return hx(sel("multiSend(bytes)") + encode(["bytes"], [packed]))


def safe_tx_hash(chain_id: int, safe: str, to: str, data: str, operation: int, nonce: int) -> str:
    st = k256(SAFE_TX_TYPEHASH + encode(["address", "uint256", "bytes32", "uint8", "uint256", "uint256", "uint256",
                                         "address", "address", "uint256"],
                                        [to, 0, k256(unhex(data)), operation, 0, 0, 0, "0x" + "00" * 20,
                                         "0x" + "00" * 20, nonce]))
    dom = k256(DOMAIN_TYPEHASH + encode(["uint256", "address"], [chain_id, safe]))
    return hx(k256(b"\x19\x01" + dom + st))


def registry_build(cfg: Config) -> dict:
    repo = cfg.provenance
    tag = cfg.raw.get("provenanceTag", "v1.0.0")
    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    tagc = subprocess.run(["git", "-C", str(repo), "rev-parse", f"{tag}^{{commit}}"], capture_output=True, text=True).stdout.strip()
    need(head and head == tagc, f"{repo} is at {head or 'no commit'}, not at {tag} ({tagc or 'tag not found'})")
    art = load_json(repo / "out" / "ProvenanceRegistry.sol" / "ProvenanceRegistry.json")
    creation = unhex(art["bytecode"]["object"])
    runtime = unhex(art["deployedBytecode"]["object"])
    snap = load_json(repo / "test" / "snapshots" / "ProvenanceRegistry.code.json")
    need(hx(k256(creation)) == cfg.creation_hash == snap["creationCodeHash"],
         f"the build's creation code hash {hx(k256(creation))} is not mainnet.json's and the snapshot's")
    need(hx(k256(runtime)) == cfg.runtime_hash == snap["runtimeCodeHash"],
         f"the build's runtime code hash {hx(k256(runtime))} is not mainnet.json's and the snapshot's")
    return {"tag": tag, "commit": head, "creation": creation, "runtimeBytes": len(runtime)}


def registration_calls(cfg: Config) -> list[dict]:
    r = subprocess.run([sys.executable, "-I", str(cfg.toolkit / "profile" / "tools" / "bootstrap.py"), "--schema-version", "1.3"],
                       capture_output=True, text=True)
    need(r.returncode == 0, f"bootstrap.py failed: {r.stderr.strip()[-500:]}")
    calls = json.loads(r.stdout)
    kinds = [c["call"].split("(")[0] for c in calls]
    need(kinds.count("registerCanonicalization") == 3 and kinds.count("registerRecordType") == 9
         and kinds.count("registerSchema") == 9 and len(calls) == 21, "bootstrap.py did not print 3 + 9 + 9 calls")
    need(all(c["literal"].endswith("_V1.3") for c in calls if c["call"].startswith("registerSchema")),
         "a schema call is not V1.3")
    return calls


def runtime_versions() -> dict:
    """The Python, Node and Python package versions this run used: the toolkit pin does not cover them."""
    import importlib.metadata as md
    import platform
    out = {"python": platform.python_version()}
    for name in ("eth-abi", "eth-account", "pycryptodome", "rfc8785"):
        try:
            out[name] = md.version(name)
        except md.PackageNotFoundError:
            out[name] = None
    try:
        out["node"] = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip() or None
    except OSError:
        out["node"] = None
    return out


def safe_on_chain(cfg: Config, rpc: Rpc, ms: str) -> dict:
    """The owner Safe as the chain holds it: its version decides the MultiSendCallOnly that Safe{Wallet} batches
    through, and so the Safe transaction hash the owner checks before signing."""
    need(rpc.chain_id() == cfg.chain_id, f"the endpoint is not chain {cfg.chain_id}")
    need(cfg.chain_id == 1 or rpc.is_anvil(), f"chainId {cfg.chain_id}: release 1 goes to Ethereum mainnet, chain 1")
    need(rpc.code(cfg.owner), f"the owner {cfg.owner} holds no code on chain {cfg.chain_id}: not a Safe")
    version = decode(["string"], rpc.call(cfg.owner, hx(sel("VERSION()"))))[0]
    need(version in MULTI_SEND_BY_VERSION, f"the owner Safe is version {version}, which this script does not know")
    singleton = checksum(hx(rpc.storage(cfg.owner, 0)[12:]))
    need(singleton in SAFE_SINGLETONS[version] and hx(k256(rpc.code(singleton))) == SAFE_SINGLETONS[version][singleton],
         f"the owner Safe's singleton {singleton} is not a canonical Safe {version} singleton with its code")
    ms_addr, ms_codehash = MULTI_SEND_BY_VERSION[version]
    need(hx(k256(rpc.code(ms_addr))) == ms_codehash,
         f"MultiSendCallOnly {version} at {ms_addr} does not hold the code safe-deployments names")
    nonce = decode(["uint256"], rpc.call(cfg.owner, hx(sel("nonce()"))))[0]
    threshold = decode(["uint256"], rpc.call(cfg.owner, hx(sel("getThreshold()"))))[0]
    return {"version": version, "singleton": singleton, "nonce": nonce, "threshold": threshold,
            "multiSendCallOnly": ms_addr, "safeTxHash": safe_tx_hash(cfg.chain_id, cfg.owner, ms_addr, ms, 1, nonce)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--rpc", help="read the Safe's version and nonce here (default: mainnet.json's rpc)")
    ap.add_argument("--skip-build", action="store_true", help="only the address and the Safe file")
    ap.add_argument("--not-today", action="store_true", help="a preview: allow a deployDay other than today (UTC)")
    ap.add_argument("--show-toolkit", action="store_true", help="print the toolkit's commit, tags and dist hash, and stop")
    a = ap.parse_args()
    cfg = Config(a.config)
    if a.show_toolkit:
        print(json.dumps(toolkit_info(cfg.toolkit), indent=1))
        return
    # An earlier prepare.json goes before the first check, and a new one is written last: a run that stops, at any
    # check, leaves none.
    (cfg.work / "prepare.json").unlink(missing_ok=True)
    toolkit = toolkit_check(cfg)
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    preview = cfg.deploy_day != today
    need(not preview or a.not_today, f"deployDay {cfg.deploy_day} is not today's date in UTC, {today}: set deployDay to "
                                     f"{today}, or pass --not-today for a preview that is never sent to mainnet")
    rb = registry_build(cfg)
    address, init_hash = predict(cfg.owner, cfg.salt, rb["creation"])
    if cfg.raw.get("registry") != address:
        cfg.raw["registry"] = address
        write_json(cfg.path, cfg.raw, indent=2)
        cfg = Config(a.config)
    print(f"registry {address}: owner {cfg.owner}, salt {cfg.salt}, init code hash {hx(init_hash)}, "
          f"{rb['tag']} at {rb['commit'][:12]}")
    cfg.work.mkdir(parents=True, exist_ok=True)
    if not a.skip_build:
        for step in ("build_mainnet.py", "plan_mainnet.py"):
            r = subprocess.run([sys.executable, "-X", "utf8", str(HERE / step), "--config", str(cfg.path)])
            need(r.returncode == 0, f"{step} stopped")
    # With or without a new build, the build and the plan must be the ones mainnet.json and this toolkit make.
    problems = build_problems(cfg, cfg.work)
    plan = load_json(cfg.work / "plan" / "plan.json")
    if {k: plan.get("toolkit", {}).get(k) for k in ("commit", "distSha256")} != {k: toolkit[k] for k in ("commit", "distSha256")}:
        problems.append("plan/plan.json was made with another toolkit than the pinned one")
    if plan.get("address") != address:
        problems.append(f"plan/plan.json is for {plan.get('address')}, not {address}")
    need(not problems, "; ".join(problems) + ": run without --skip-build")
    regs = registration_calls(cfg)
    registrations = hx(k256(b"".join(unhex(c["data"]) for c in regs)))
    need(registrations == common.TOOLKIT_PIN["registrationsDigest"],
         f"the 21 registrations give {registrations}, not the pinned {common.TOOLKIT_PIN['registrationsDigest']}")
    set_pub = call_data("setPublisher(address,bool)", ["address", "bool"], [cfg.publisher, True])
    calls = [{"to": address, "value": "0", "data": c["data"]} for c in regs] + [{"to": address, "value": "0", "data": set_pub}]
    batch = {
        "version": "1.0", "chainId": str(cfg.chain_id), "createdAt": int(time.time() * 1000),
        "meta": {"name": "6529 Network Museum registry: register profile V1.3 and authorize the publisher",
                 "description": f"22 calls to the registry {address}: 3 canonicalizations, 9 record types, 9 profile "
                                f"V1.3 schemas by hash and CID, then setPublisher({cfg.publisher}, true).",
                 "txBuilderVersion": "1.18.0", "createdFromSafeAddress": cfg.owner, "createdFromOwnerAddress": ""},
        "transactions": [{"to": c["to"], "value": "0", "data": c["data"], "contractMethod": None,
                          "contractInputsValues": None} for c in calls],
    }
    batch["meta"]["checksum"] = tx_builder_checksum(batch)
    sb = json.dumps(batch, indent=2).encode()
    why = published_problem(sb.decode("utf8"), cfg.lineage == "fresh")
    need(not why, f"the Safe batch {why}")
    ms = multisend_data(calls)
    safe = safe_on_chain(cfg, Rpc(a.rpc or cfg.rpc), ms)
    (cfg.work / "safe-tx-builder.json").write_bytes(sb)
    # The last gate: what the release writes itself, read back from the files written. Then a report, which stops
    # nothing, on the Museum's own files under the release's root.
    scan = scan_published(cfg.work, cfg.lineage == "fresh")
    scan["underRoot"] = scan_under_root(cfg)
    write_json(cfg.work / "published-scan.json", scan)
    need(not scan["hits"] and not scan["missing"], f"published-scan.json: {scan['hits'][:3]} {scan['missing']}")
    under = scan["underRoot"]
    info = {"registry": address, "owner": cfg.owner, "publisher": cfg.publisher, "salt": cfg.salt,
            "lineage": cfg.lineage, "deployDay": cfg.deploy_day, "preparedOn": today, "preview": preview,
            "toolkit": toolkit, "registrationsDigest": registrations,
            "planSha256": hashlib.sha256((cfg.work / "plan" / "plan.json").read_bytes()).hexdigest(),
            "publishedScan": {"items": scan["items"], "hits": 0},
            "underRoot": {"files": under["files"], "read": under["read"], "unread": len(under["unread"]),
                          "namingSepolia": [x["path"] for x in under["sepolia"]], "namingGithub": len(under["github"])},
            "runtime": runtime_versions(),
            "initCodeHash": hx(init_hash), "creationCodeHash": cfg.creation_hash, "runtimeCodeHash": cfg.runtime_hash,
            "provenanceTag": rb["tag"], "provenanceCommit": rb["commit"], "chainId": cfg.chain_id,
            "safeTxBuilderFile": str(cfg.work / "safe-tx-builder.json"),
            "safeTxBuilderSha256": hashlib.sha256(sb).hexdigest(),
            "calls": [{"call": c["call"], "literal": c["literal"], "id": c["id"]} for c in regs]
                     + [{"call": "setPublisher(address,bool)", "publisher": cfg.publisher, "authorized": True}],
            "multiSendDataKeccak": hx(k256(unhex(ms))), "safe": safe}
    write_json(cfg.work / "prepare.json", info)
    print(f"toolkit {toolkit['tag']} at {toolkit['commit'][:12]}, dist sha256 {toolkit['distSha256']}; the 21 "
          f"registrations digest {registrations} (the same on the fork and on mainnet)")
    print(f"published-scan.json: {scan['items']:,} items ({scan['payloads']:,} payloads, {scan['labels']:,} labels, the "
          f"manifest, plan.json, the file index and the Safe batch), {scan_summary(cfg.lineage == 'fresh')}")
    print(f"under the root (report only): {under['read']:,} of {under['files']:,} listed files read; "
          f"{len(under['sepolia'])} name Sepolia ({', '.join(x['path'] for x in under['sepolia'][:12]) or 'none'}"
          f"{', …' if len(under['sepolia']) > 12 else ''}), {len(under['github']):,} name the repository on GitHub")
    print(f"Safe Transaction Builder file {cfg.work / 'safe-tx-builder.json'} (sha256 {info['safeTxBuilderSha256']}): "
          f"22 calls to {address}, the last setPublisher({cfg.publisher}, true)")
    s = info["safe"]
    print(f"Safe {cfg.owner} v{s['version']}, threshold {s['threshold']}, nonce {s['nonce']}: Safe{{Wallet}} should show "
          f"the Safe transaction hash {s['safeTxHash']} (MultiSendCallOnly {s['multiSendCallOnly']}, delegate call). "
          f"Another Safe transaction first changes the nonce and the hash: run this again to see the new one.")


if __name__ == "__main__":
    main()
