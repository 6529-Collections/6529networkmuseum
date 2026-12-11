"""Deploys the Museum's mainnet registry and publishes release 1 with the publisher key, after one password prompt.

    python publish_mainnet.py --config mainnet.json preflight
    python publish_mainnet.py --config mainnet.json run --keystore PATH
    python publish_mainnet.py --config mainnet.json status
    python publish_mainnet.py --config mainnet.json verify [--gateway URL | --local-gateway]

`preflight` and `status` read the chain and hold no key. `run` reads the keystore file, asks for its password once
in the terminal, and keeps the key in this process's memory only: it is never printed, logged, written or passed
on. The key signs every transaction of the run, and nothing else signs anything:

1. the deployment through the CREATE2 deployer, when the registry's address holds no code. The script first checks
   the chain, the deployer's code, the owner Safe's code and that the build's init code gives the address in
   mainnet.json; after it, that the address holds the build's runtime code and the registry's owner is the Safe;
2. a wait for the owner's Safe transaction (prepare_mainnet.py's safe-tx-builder.json), until the registry holds
   the 21 profile V1.3 registrations and the key is an authorized publisher. The script prints what to sign;
3. openRelease with plan.json's header, every publish batch, and sealRelease with plan.json's record count.

Every step is read from the chain before it is taken, so a run that stops for any reason starts again where the
chain stands: a record already on the registry is not sent again, and the registry refuses a record sent twice
(PUB-5, expectedVersion 0). Each batch is estimated on the chain (eth_estimateGas, the per-batch simulation) just
before it is sent, and one estimated over targetGas is split in two. Each transaction waits for its receipt before
the next is sent, so one nonce is in flight at a time; one not mined in three minutes is sent again at the same
nonce with fees raised by a quarter, within maxFeeGwei. The script waits while the base fee is above maxFeeGwei,
and while the key's balance is below what the remaining work needs at the current fees.

Every transaction goes to <work>/logs/receipts.jsonl once signed, before it is broadcast, and again once sent, and
every receipt goes there too. A run first looks for the receipt of each transaction an earlier run signed and did not
see mined, and logs it. On a local Anvil fork only, --password-stdin
reads the password from standard input, for the rehearsal; the script refuses it on any other node.

Every subcommand first checks that build/records.json, plan.json, prepare.json, safe-tx-builder.json, mainnet.json
and the pinned toolkit agree (common.build_problems, common.toolkit_check). Off an Anvil fork, `run` refuses a
prepare.json that is a preview or has no "preview" field, and a lineage other than fresh, and it deploys and opens
release 1 only on deployDay in UTC: it checks the day before each, and refuses a run that has either still to do on
another day before it asks for the password. Before the password it also checks that every batch's records
encode to plan.json's call data, and reads again what release 1 writes itself (common.scan_published)."""
from __future__ import annotations

import argparse
import datetime
import getpass
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import time
import warnings
from collections.abc import Callable

if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import (CREATE2_DEPLOYER, CREATE2_DEPLOYER_CODEHASH, TX_GAS_CAP, Config, Rpc, RpcError,  # noqa: E402
                    build_problems, call_data, checksum, explain_revert, hx, k256, load_json, need, predict,
                    r_is_publisher, r_listed, r_owner, r_release, r_subjects, r_uint, scan_published, sel,
                    scan_summary, toolkit_check, unhex)
from eth_abi import encode  # noqa: E402

GWEI = 10**9
WAIT_RECEIPT = 180
DEPLOY_GAS_GUESS, OPEN_GAS_GUESS, SEAL_GAS_GUESS = 5_300_000, 300_000, 100_000


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def say(msg: str):
    print(f"[{now()}] {msg}", flush=True)


class Run:
    def __init__(self, cfg: Config, rpc: Rpc):
        self.cfg, self.rpc = cfg, rpc
        # plan.json read once: the checks, the scan and the transactions all use this read, and its SHA-256 is the one
        # checked against prepare.json.
        self.plan_bytes = (cfg.work / "plan" / "plan.json").read_bytes()
        self.plan = json.loads(self.plan_bytes.decode("utf8"))
        self.plan_sha = hashlib.sha256(self.plan_bytes).hexdigest()
        self.prep = load_json(cfg.work / "prepare.json")
        need(self.plan_sha == self.prep.get("planSha256"),
             f"plan/plan.json (sha256 {self.plan_sha}) is not the plan prepare.json was made from: run "
             f"prepare_mainnet.py again")
        self.reg = cfg.registry
        self.logs = cfg.work / "logs"
        self.logs.mkdir(parents=True, exist_ok=True)
        self.acct = None
        need(self.plan["address"] == self.reg and self.plan["owner"] == cfg.owner and self.plan["publisher"] == cfg.publisher
             and self.prep["registry"] == self.reg, "plan.json, prepare.json and mainnet.json name different registries "
                                                     "or keys: run prepare_mainnet.py again")
        problems = build_problems(cfg, cfg.work, self.prep, self.plan_bytes)
        need(not problems, "; ".join(problems) + ": run prepare_mainnet.py again")
        sb = cfg.work / "safe-tx-builder.json"
        need(sb.is_file() and hashlib.sha256(sb.read_bytes()).hexdigest() == self.prep.get("safeTxBuilderSha256"),
             "safe-tx-builder.json is not the file prepare.json names: run prepare_mainnet.py again")
        # The toolkit as pinned, and as prepare.json recorded it: it made the registrations and the token index.
        self.toolkit = toolkit_check(cfg)
        need({k: self.toolkit[k] for k in ("commit", "distSha256")}
             == {k: (self.prep.get("toolkit") or {}).get(k) for k in ("commit", "distSha256")},
             "the toolkit is not the one prepare.json was made with: run prepare_mainnet.py again")
        self.by_path = {r["path"]: r for r in self.plan["records"]}

    # --- the checks that need no key
    def creation_code(self) -> bytes:
        art = load_json(self.cfg.provenance / "out" / "ProvenanceRegistry.sol" / "ProvenanceRegistry.json")
        return unhex(art["bytecode"]["object"])

    def check_chain(self):
        cid = self.rpc.chain_id()
        need(cid == self.cfg.chain_id, f"the endpoint serves chain {cid}, not {self.cfg.chain_id}")
        need(cid == 1 or self.rpc.is_anvil(), f"chain {cid}: release 1 goes to Ethereum mainnet, chain 1")
        need(hx(k256(self.rpc.code(CREATE2_DEPLOYER))) == CREATE2_DEPLOYER_CODEHASH,
             "the CREATE2 deployer's code is not the canonical one")
        need(self.rpc.code(self.cfg.owner), f"the owner {self.cfg.owner} has no code: not a deployed Safe")
        creation = self.creation_code()
        need(hx(k256(creation)) == self.cfg.creation_hash, "the build's creation code is not the approved one")
        addr, init_hash = predict(self.cfg.owner, self.cfg.salt, creation)
        need(addr == self.reg, f"owner, salt and build give {addr}, not mainnet.json's registry {self.reg}")
        need(hx(init_hash) == self.prep["initCodeHash"], "the init code hash is not prepare.json's")
        return creation

    def registry_state(self) -> dict:
        code = self.rpc.code(self.reg)
        st = {"deployed": bool(code)}
        if not code:
            return st
        need(hx(k256(code)) == self.cfg.runtime_hash, f"{self.reg} holds code whose hash is not the approved runtime hash")
        need(r_owner(self.rpc, self.reg) == self.cfg.owner, f"the registry's owner is not {self.cfg.owner}")
        need(not r_uint(self.rpc, self.reg, "frozen()"), "the registry is frozen")
        want = [c["id"] for c in self.prep["calls"] if "id" in c]
        have = (r_listed(self.rpc, self.reg, "canonicalizationCount()", "canonicalizationAt(uint256)")
                + r_listed(self.rpc, self.reg, "recordTypeCount()", "recordTypeAt(uint256)")
                + r_listed(self.rpc, self.reg, "schemaCount()", "schemaAt(uint256)"))
        st["registered"] = sum(w in have for w in want)
        st["registrationsComplete"] = all(w in have for w in want)
        st["publisher"] = r_is_publisher(self.rpc, self.reg, self.cfg.publisher)
        st["releaseCount"] = r_uint(self.rpc, self.reg, "releaseCount()")
        st["openReleaseId"] = r_uint(self.rpc, self.reg, "openReleaseId()")
        if st["releaseCount"]:
            rel = r_release(self.rpc, self.reg, 1)
            need(hx(rel[9][1]) == self.plan["manifestDigest"] and rel[13] == self.plan["label"],
                 "release 1 on the registry has another manifest or label than plan.json")
            st["sealed"] = rel[1]
            st["recordCount"] = rel[5]
        st["subjects"] = set(r_subjects(self.rpc, self.reg))
        st["published"] = sum(r["subjectId"] in st["subjects"] for r in self.plan["records"])
        stray = len(st["subjects"]) - st["published"]
        need(stray == 0, f"the registry holds {stray} subjects plan.json does not name")
        return st

    def remaining_gas(self, st: dict) -> int:
        g = 0
        if not st["deployed"]:
            g += DEPLOY_GAS_GUESS
        if not st.get("releaseCount"):
            g += OPEN_GAS_GUESS
        if not st.get("sealed"):
            g += SEAL_GAS_GUESS
        subj = st.get("subjects", set())
        for b in self.plan["batches"]:
            todo = [p for p in b["paths"] if self.by_path[p]["subjectId"] not in subj]
            g += b["modelGas"] * len(todo) // b["records"]
        return g

    def fees(self) -> tuple[int, int, int]:
        """(base fee, max fee, tip) for the next transaction; waits while the base fee is above the cap."""
        cap = int(self.cfg.max_fee_gwei * GWEI)
        tip = int(self.cfg.tip_gwei * GWEI)
        warned = 0.0
        while True:
            base = int(self.rpc.block()["baseFeePerGas"], 16)
            if base + tip <= cap:
                return base, min(cap, 2 * base + tip), tip
            if time.time() - warned > 300:
                say(f"the base fee is {base / GWEI:.3f} gwei, above maxFeeGwei {self.cfg.max_fee_gwei}; waiting")
                warned = time.time()
            time.sleep(24)

    def log(self, row: dict):
        p = self.logs / "receipts.jsonl"
        self.set_aside_torn(p)
        with open(p, "a", encoding="utf8") as f:
            f.write(json.dumps({"time": now(), **row}) + "\n")

    @staticmethod
    def set_aside_torn(p: pathlib.Path):
        """A run stopped while appending to receipts.jsonl can leave a last line that is not JSON. Before the next
        row, that line moves to receipts-torn.txt beside it, so the next row starts a line of its own and the rows
        before it stand. A last line that is whole but lacks its newline gets one."""
        if not p.exists():
            return
        b = p.read_bytes()
        body = b.rstrip()
        if not body:
            return
        cut = body.rfind(b"\n") + 1
        tail = body[cut:]
        try:
            json.loads(tail)
        except ValueError:
            with open(p.with_name("receipts-torn.txt"), "ab") as f:
                f.write(tail + b"\n")
            os.truncate(p, cut)   # cut in place: the rows before it are never rewritten
            say(f"receipts.jsonl: its last line was an unfinished append; moved to receipts-torn.txt: {tail[:80]!r}")
            return
        if not b.endswith(b"\n"):
            with open(p, "ab") as f:
                f.write(b"\n")

    # --- sending
    def estimate(self, to: str, data: str) -> int:
        try:
            return self.rpc.estimate(self.cfg.publisher, to, data)
        except RpcError as e:
            why = e.data
            if not why:
                try:
                    self.rpc.call(to, data, self.cfg.publisher)
                except RpcError as e2:
                    why = e2.data
            sys.exit(f"STOP: the chain refuses the transaction before it is sent: {explain_revert(why)} ({e})")

    def send(self, step: str, to: str, data: str, gas: int, extra: dict | None = None,
             day: Callable[[], str | None] | None = None) -> dict:
        """day, for the deployment and openRelease, gives the reason they cannot go out today, or None. It is asked
        before each signature, after the wait for fees and before each new broadcast at a higher fee."""
        need(gas <= TX_GAS_CAP, f"{step}: gas limit {gas:,} is over the cap")
        me = self.cfg.publisher
        latest, pending = self.rpc.nonce(me, "latest"), self.rpc.nonce(me, "pending")
        need(latest == pending, f"the key has {pending - latest} transactions in flight; wait for them, then run again")
        nonce = latest
        base, max_fee, tip = self.fees()
        hashes = []
        tries = 0
        while True:
            why = day() if day else None
            if why and hashes:
                # A transaction already broadcast can still be mined: nothing replaces it, and the next run looks
                # for it first (settle).
                sys.exit(f"STOP: {why}. {step} was sent at nonce {nonce} ({hashes[-1]}) and is not mined yet; it can "
                         f"still be mined, so no transaction at a higher fee replaces it")
            need(not why, f"{why}; nothing was sent")
            tx = {"type": 2, "chainId": self.cfg.chain_id, "nonce": nonce, "to": to, "value": 0, "data": data,
                  "gas": gas, "maxFeePerGas": max_fee, "maxPriorityFeePerGas": tip}
            signed = self.acct.sign_transaction(tx)
            h = hx(k256(bytes(signed.raw_transaction)))
            # Logged before the broadcast: a run stopped during it leaves the hash, and the next run looks for it.
            self.log({"step": step, "event": "signed", "nonce": nonce, "hash": h, "gas": gas,
                      "maxFeeGwei": max_fee / GWEI, "tipGwei": tip / GWEI, **(extra or {})})
            try:
                self.rpc("eth_sendRawTransaction", hx(bytes(signed.raw_transaction)))
            except RpcError as e:
                msg = str(e).lower()
                if "already known" not in msg and "nonce too low" not in msg:
                    raise
            hashes.append(h)
            self.log({"step": step, "event": "sent", "nonce": nonce, "hash": h, "gas": gas,
                      "maxFeeGwei": max_fee / GWEI, "tipGwei": tip / GWEI, **(extra or {})})
            say(f"{step}: sent {h} (nonce {nonce}, gas limit {gas:,}, max fee {max_fee / GWEI:.3f} gwei)")
            t0 = time.time()
            used_elsewhere = 0
            while time.time() - t0 < WAIT_RECEIPT:
                for hh in hashes:
                    rc = self.rpc.receipt(hh)
                    if rc and rc.get("blockNumber"):
                        return self.received(step, nonce, hh, rc, extra)
                if self.rpc.nonce(me, "latest") > nonce:
                    used_elsewhere += 1  # mined: the receipt shows up on a later read, unless another transaction
                    need(used_elsewhere < 10, f"{step}: nonce {nonce} was used by a transaction this run did not "
                                              f"send; stop every other use of the key, then run again")
                time.sleep(4)
            # Not mined in time: the same transaction again at the same nonce, fees raised by a quarter.
            tries += 1
            cap = int(self.cfg.max_fee_gwei * GWEI)
            new_tip = tip * 5 // 4 + 1
            new_max = max_fee * 5 // 4 + 1
            if new_max > cap:
                say(f"{step}: not mined after {tries * WAIT_RECEIPT // 60} minutes, and raising the fee would pass "
                    f"maxFeeGwei; waiting at the same fee")
                continue
            tip, max_fee = new_tip, new_max

    def received(self, step, nonce, h, rc, extra, strict: bool = True) -> dict:
        status = int(rc["status"], 16)
        used = int(rc["gasUsed"], 16)
        price = int(rc["effectiveGasPrice"], 16)
        row = {"step": step, "event": "receipt", "nonce": nonce, "hash": h, "status": status,
               "block": int(rc["blockNumber"], 16), "gasUsed": used, "effectiveGasPriceGwei": price / GWEI,
               "costEth": used * price / 10**18, **(extra or {})}
        self.log(row)
        say(f"{step}: mined in block {row['block']:,}, status {status}, gas {used:,}, {row['costEth']:.6f} ETH")
        need(status == 1 or not strict, f"{step}: transaction {h} reverted on the chain; nothing more is sent. Read "
                                        f"the receipt, then run again: the script starts from what the chain holds")
        return row

    def rows(self) -> list[dict]:
        """receipts.jsonl's rows. A last line that is not JSON is an append a stopped run did not finish: the rows
        before it stand, and the line is named (log() moves it aside before the next row). A line that is not JSON
        anywhere else stops the run."""
        p = self.logs / "receipts.jsonl"
        if not p.exists():
            return []
        lines = p.read_text(encoding="utf8").splitlines()
        last = max((i for i, x in enumerate(lines) if x.strip()), default=-1)
        out = []
        for i, x in enumerate(lines):
            if not x.strip():
                continue
            try:
                out.append(json.loads(x))
            except ValueError:
                need(i == last, f"receipts.jsonl line {i + 1} is not JSON and is not the last line: read the log, "
                                f"then run again")
                say(f"receipts.jsonl: the last line, {i + 1}, is an unfinished append and is set aside: {x[:80]!r}")
        return out

    def settle(self):
        """Transactions an earlier run signed or sent and did not see mined (it was stopped): wait for each, log its
        receipt. A signed row comes before the broadcast, so a run stopped during the broadcast is found too."""
        rows = self.rows()
        done = {r["nonce"] for r in rows if r["event"] == "receipt"}
        open_ = {}
        for r in rows:
            if r["event"] in ("signed", "sent") and r["nonce"] not in done:
                same = open_.setdefault(r["nonce"], [])
                if r["hash"] not in {x["hash"] for x in same}:
                    same.append(r)
        me = self.cfg.publisher
        for n, sent in sorted(open_.items()):
            say(f"an earlier run signed {sent[0]['step']} at nonce {n} and stopped before its receipt; looking for it")
            t0, misses = time.time(), 0
            while True:
                found = None
                for r in sent:
                    rc = self.rpc.receipt(r["hash"])
                    if rc and rc.get("blockNumber"):
                        found = (r, rc)
                        break
                if found:
                    r, rc = found
                    extra = {k: v for k, v in r.items() if k not in
                             ("time", "step", "event", "nonce", "hash", "gas", "maxFeeGwei", "tipGwei")}
                    self.received(r["step"], n, r["hash"], rc, {**extra, "recovered": True}, strict=False)
                    break
                latest, pending = self.rpc.nonce(me, "latest"), self.rpc.nonce(me, "pending")
                if latest > n or pending == latest:
                    misses += 1  # mined by a transaction not in the log, or dropped: the chain decides what is next
                    if misses >= 10:
                        say(f"nonce {n}: no transaction from the log was mined "
                            f"({'the nonce is used' if latest > n else 'none is pending'}); going on from the chain")
                        break
                elif time.time() - t0 > 3 * WAIT_RECEIPT:
                    sys.exit(f"STOP: the transaction at nonce {n} is still pending after {3 * WAIT_RECEIPT // 60} "
                             f"minutes; run again later")
                time.sleep(4)

    # --- the run
    def unlock(self, keystore: pathlib.Path, from_stdin: bool):
        from eth_account import Account
        ks = json.loads(keystore.read_text(encoding="utf8"))
        if from_stdin:
            need("anvil" in self.rpc.client_version().lower(), "--password-stdin is for the rehearsal on an Anvil fork")
            pw = sys.stdin.readline().rstrip("\r\n")
        else:
            # Without a terminal, getpass warns and reads the password with its echo on: here that is a stop.
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                try:
                    pw = getpass.getpass(f"Password for the publisher key {keystore.name}: ")
                except getpass.GetPassWarning:
                    sys.exit("STOP: the password prompt cannot turn its echo off here: run this in an interactive "
                             "terminal; nothing was sent")
        try:
            acct = Account.from_key(Account.decrypt(ks, pw))
        except ValueError:
            sys.exit("STOP: that password does not open the keystore; nothing was sent")
        finally:
            pw = None  # noqa: F841
        need(checksum(acct.address) == self.cfg.publisher,
             f"the keystore holds {acct.address}, not the publisher {self.cfg.publisher} that the Safe authorizes")
        self.acct = acct
        say(f"key unlocked: {acct.address}")

    def wait_funds(self, st: dict):
        warned = 0.0
        while True:
            base, _, tip = self.fees()
            need_wei = int(self.remaining_gas(st) * (base + tip) * 1.25) + TX_GAS_CAP * (2 * base + tip)
            bal = self.rpc.balance(self.cfg.publisher)
            if bal >= need_wei:
                return
            if time.time() - warned > 120:
                say(f"the key {self.cfg.publisher} holds {bal / 1e18:.4f} ETH; the remaining work needs about "
                    f"{need_wei / 1e18:.4f} ETH at a base fee of {base / GWEI:.3f} gwei. Waiting for more ETH")
                warned = time.time()
            time.sleep(20)

    def day_gate(self, anvil: bool, today: str) -> bool:
        """Off an Anvil fork, stops on a preview (a prepare.json without "preview": false counts as one) and on a
        lineage other than fresh. True when the deployment and openRelease must wait: off a fork, today in UTC is not
        the deploy day the declaration names. A run that resumes after openRelease goes on."""
        if self.prep.get("preview", True):
            need(anvil, f"prepare.json is a preview for deployDay {self.prep.get('deployDay')}, made on "
                        f"{self.prep.get('preparedOn')}: run prepare_mainnet.py again on the day of the deployment")
        need(self.prep.get("lineage") == "fresh" or anvil,
             f"prepare.json has lineage {self.prep.get('lineage')!r}: release 1 is fresh")
        return self.prep.get("deployDay") != today and not anvil

    def run(self, keystore: pathlib.Path, from_stdin: bool, today: str | None = None):
        """today, for a test only, stands in for today's date in UTC."""
        creation = self.check_chain()
        anvil = self.rpc.is_anvil()

        def day() -> str:
            return today or datetime.datetime.now(datetime.timezone.utc).date().isoformat()

        def off_day(step: str) -> str | None:
            if not self.day_gate(anvil, day()):
                return None
            return (f"{step}: the build is for deployDay {self.prep.get('deployDay')} and today in UTC is {day()}: run "
                    f"prepare_mainnet.py again today (the registry's address and the Safe transaction stay the same), "
                    f"then this again")

        def on_day(step: str):
            why = off_day(step)
            need(not why, why)

        self.day_gate(anvil, day())
        say(f"chain {self.cfg.chain_id}; registry {self.reg}; owner Safe {self.cfg.owner}; publisher {self.cfg.publisher}")
        say(f"plan.json sha256 {self.plan_sha}: {self.plan['recordCount']} records in {len(self.plan['batches'])} batches")
        # What is sent is what plan.json holds: every batch encodes to plan.json's call data.
        from plan_mainnet import publish_data
        for b in self.plan["batches"]:
            need(publish_data([self.by_path[p] for p in b["paths"]]) == b["data"],
                 f"batch {b['part']}: its records do not encode to plan.json's call data")
        # The last gate before the key: what the release writes itself names no Sepolia and not the repository on
        # GitHub.
        scan = scan_published(self.cfg.work, self.prep.get("lineage") == "fresh", self.plan_bytes)
        need(not scan["hits"] and not scan["missing"], f"the published files: {scan['hits'][:3]} {scan['missing']}")
        say(f"{scan['items']:,} published items read again: {scan_summary(self.prep.get('lineage') == 'fresh')}")
        self.settle()
        st = self.registry_state()
        if st.get("sealed"):
            say("release 1 is already sealed; nothing to send")
            return self.summary()
        if not st.get("releaseCount"):
            on_day("the deployment" if not st["deployed"] else "openRelease")   # before the password
        self.unlock(keystore, from_stdin)
        self.wait_funds(st)
        if not st["deployed"]:
            on_day("the deployment")
            data = hx(unhex(self.cfg.salt) + creation + encode(["address"], [self.cfg.owner]))
            est = self.estimate(CREATE2_DEPLOYER, data)
            self.send("deploy", CREATE2_DEPLOYER, data, min(TX_GAS_CAP, est + est // 5),
                      day=lambda: off_day("the deployment"))
            st = self.registry_state()
            need(st["deployed"], "the deployment transaction succeeded, but the address holds no code")
            say(f"registry deployed at {self.reg}: runtime code and owner checked")
        if not (st["registrationsComplete"] and st["publisher"]):
            say("NOW SIGN THE SAFE TRANSACTION. In Safe{Wallet}, open the Safe " + self.cfg.owner
                + ", Apps, Transaction Builder, and drop in the file " + str(self.cfg.work / "safe-tx-builder.json")
                + ". It has 22 calls to " + self.reg + ". Before signing, check that Safe{Wallet} shows the Safe "
                + "transaction hash " + self.safe_tx_hash_now() + ". Sign and execute it. This window waits and goes "
                + "on by itself.")
            last = 0.0
            while not (st["registrationsComplete"] and st["publisher"]):
                if st["publisher"] and not st["registrationsComplete"]:
                    sys.exit("STOP: the key is a publisher but the registrations are incomplete: not the planned Safe "
                             "transaction")
                if time.time() - last > 120:
                    say(f"waiting for the Safe transaction: {st['registered']} of 21 registrations, publisher "
                        f"{'yes' if st['publisher'] else 'no'}")
                    last = time.time()
                time.sleep(15)
                st = self.registry_state()
            say("the Safe transaction is in: 21 registrations, and the key is a publisher")
        if not st["releaseCount"]:
            on_day("openRelease")   # again: the wait for the Safe transaction can pass midnight
            est = self.estimate(self.reg, self.plan["openRelease"])
            self.send("openRelease", self.reg, self.plan["openRelease"], min(TX_GAS_CAP, est + est // 5),
                      day=lambda: off_day("openRelease"))
            st = self.registry_state()
        need(st["openReleaseId"] == 1 or st.get("sealed"), f"release 1 is not open (open release {st['openReleaseId']})")
        self.wait_funds(st)
        for b in self.plan["batches"]:
            todo = [self.by_path[p] for p in b["paths"] if self.by_path[p]["subjectId"] not in st["subjects"]]
            if todo:
                self.wait_funds(st)
                self.publish(f"publish {b['part']} of {b['of']}", todo)
                st = self.registry_state()
        need(st["published"] == self.plan["recordCount"], f"{st['published']} of {self.plan['recordCount']} records on "
                                                          f"the registry after every batch")
        est = self.estimate(self.reg, self.plan["seal"])
        self.send("sealRelease", self.reg, self.plan["seal"], min(TX_GAS_CAP, est + est // 2))
        st = self.registry_state()
        need(st.get("sealed") and st["recordCount"] == self.plan["recordCount"], "release 1 is not sealed after the seal")
        say(f"release 1 sealed with {st['recordCount']} records")
        self.summary()

    def safe_tx_hash_now(self) -> str:
        """The hash of the Safe transaction in safe-tx-builder.json at the Safe's nonce now."""
        from prepare_mainnet import multisend_data, safe_tx_hash
        sb = (self.cfg.work / "safe-tx-builder.json").read_bytes()
        need(hashlib.sha256(sb).hexdigest() == self.prep["safeTxBuilderSha256"],
             "safe-tx-builder.json is not the file prepare.json names")
        ms = multisend_data(json.loads(sb)["transactions"])
        need(hx(k256(unhex(ms))) == self.prep["multiSendDataKeccak"], "the Safe batch does not encode as prepare.json's")
        nonce = int.from_bytes(self.rpc.call(self.cfg.owner, hx(sel("nonce()")))[-32:], "big")
        h = safe_tx_hash(self.cfg.chain_id, self.cfg.owner, self.prep["safe"]["multiSendCallOnly"], ms, 1, nonce)
        return f"{h} (Safe nonce {nonce})"

    def publish(self, step: str, recs: list[dict]):
        from plan_mainnet import publish_data
        data = publish_data(recs)
        est = self.estimate(self.reg, data)
        if est > self.cfg.target_gas and len(recs) > 1:
            say(f"{step}: {len(recs)} records estimate {est:,} gas, over {self.cfg.target_gas:,}; split in two")
            half = len(recs) // 2
            self.publish(step + "a", recs[:half])
            self.publish(step + "b", recs[half:])
            return
        self.send(step, self.reg, data, min(TX_GAS_CAP, est + max(est // 20, 100_000)),
                  {"records": len(recs), "first": recs[0]["path"], "last": recs[-1]["path"], "estimate": est})

    def summary(self):
        rc = [r for r in self.rows() if r["event"] == "receipt"]
        gas = sum(r["gasUsed"] for r in rc)
        eth = sum(r["costEth"] for r in rc)
        nonce = self.rpc.nonce(self.cfg.publisher)
        say(f"the publisher's transactions: {len(rc)}, {gas:,} gas, {eth:.6f} ETH (receipts.jsonl); "
            f"the key's nonce is {nonce}" + ("" if nonce == len(rc) else ": the log misses some, or the key sent others"))
        return {"transactions": len(rc), "gas": gas, "eth": eth}

    def status(self):
        self.check_chain()
        st = self.registry_state()
        out = {k: (len(v) if isinstance(v, set) else v) for k, v in st.items()}
        base = int(self.rpc.block()["baseFeePerGas"], 16)
        g = self.remaining_gas(st)
        out.update({"planRecords": self.plan["recordCount"], "batches": len(self.plan["batches"]),
                    "remainingGas": g, "baseFeeGwei": base / GWEI,
                    "remainingEthAtBaseFee": g * (base + int(self.cfg.tip_gwei * GWEI)) / 1e18,
                    "publisherBalanceEth": self.rpc.balance(self.cfg.publisher) / 1e18,
                    "publisherNonce": self.rpc.nonce(self.cfg.publisher)})
        print(json.dumps(out, indent=1))
        return out


def preflight(run: Run):
    run.check_chain()
    st = run.registry_state()
    say(f"chain, deployer, owner Safe and the predicted address check out; registry deployed: {st['deployed']}")
    if not st["deployed"]:
        creation = run.creation_code()
        data = hx(unhex(run.cfg.salt) + creation + encode(["address"], [run.cfg.owner]))
        est = run.rpc.estimate(run.cfg.publisher, CREATE2_DEPLOYER, data)
        say(f"deployment simulated from the publisher (eth_estimateGas): {est:,} gas")
        fs = subprocess.run(["forge", "script", "script/Deploy.s.sol", "--rpc-url", run.cfg.rpc], cwd=run.cfg.provenance,
                            capture_output=True, text=True,
                            env={**__import__("os").environ, "PROVENANCE_OWNER": run.cfg.owner,
                                 "PROVENANCE_SALT": run.cfg.salt, "PROVENANCE_CHAIN_ID": str(run.cfg.chain_id),
                                 "PROVENANCE_EXPECTED_ADDRESS": run.reg,
                                 "PROVENANCE_EXPECTED_RUNTIME_HASH": run.cfg.runtime_hash})
        tail = [x for x in fs.stdout.splitlines() if "predicted address" in x or "Error" in x or "revert" in x.lower()]
        need(fs.returncode == 0 and any(run.reg.lower() in x.lower() for x in tail),
             f"Deploy.s.sol's own checks did not pass: {(fs.stdout + fs.stderr)[-800:]}")
        say(f"Deploy.s.sol (simulation, no key): every approval holds; {tail[-1].strip()}")
    base = int(run.rpc.block()["baseFeePerGas"], 16)
    g = run.remaining_gas(st)
    tip = int(run.cfg.tip_gwei * GWEI)
    say(f"remaining work about {g:,} gas: {g * (base + tip) / 1e18:.4f} ETH at the current base fee "
        f"{base / GWEI:.3f} gwei and tip {tip / GWEI} gwei; the key holds {run.rpc.balance(run.cfg.publisher) / 1e18:.4f} ETH")


def verify(cfg: Config, rpc: Rpc, gateway: str | None, local: bool, block: str | None):
    """The toolkit's own examples/verify-release.mjs, unmodified, for release 1 with --files, from the pinned toolkit
    only."""
    import os
    import socket
    toolkit_check(cfg)
    env = {**os.environ, "CHAIN_ID": str(cfg.chain_id), "RPC_URL": cfg.rpc, "REGISTRY": cfg.registry, "RELEASE": "1"}
    if block:
        env["BLOCK"] = block
    else:
        # verify-release reads at the finalized block: wait until it holds the seal (about 13 minutes on mainnet).
        p = cfg.work / "logs" / "receipts.jsonl"
        seal = [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if '"sealRelease"' in x] \
            if p.exists() else []
        seal = [r["block"] for r in seal if r["event"] == "receipt" and r["status"] == 1]
        last = 0.0
        while seal and int(rpc("eth_getBlockByNumber", "finalized", False)["number"], 16) < seal[-1]:
            if time.time() - last > 120:
                say(f"waiting for the finalized block to reach the seal in block {seal[-1]:,} (about 13 minutes "
                    f"after the seal)")
                last = time.time()
            time.sleep(30)
    gw = None
    if local:
        port = 8597
        with socket.socket() as so:
            need(so.connect_ex(("127.0.0.1", port)) != 0, f"port {port} is in use")
        need(cfg.files_build, "mainnet.json names no filesBuild for the local gateway")
        gw = subprocess.Popen(["node", str(HERE / "gateway_mainnet.mjs"), str(port), str(cfg.work), str(cfg.toolkit),
                               str(cfg.files_build)] + ([cfg.museum_repo] if cfg.museum_repo else []),
                              stdout=subprocess.PIPE, text=True)
        print(gw.stdout.readline().strip(), flush=True)
        env["IPFS_GATEWAYS"] = f"http://127.0.0.1:{port}"
    elif gateway:
        env["IPFS_GATEWAYS"] = gateway
    try:
        v = subprocess.run(["node", str(cfg.toolkit / "examples" / "verify-release.mjs"), "--files"], env=env,
                           capture_output=True, text=True, cwd=str(cfg.toolkit))
    finally:
        if gw:
            gw.terminate()
    (cfg.work / "logs").mkdir(parents=True, exist_ok=True)
    (cfg.work / "logs" / "verify-release.log").write_text(v.stdout + v.stderr, encoding="utf8")
    print(v.stdout.strip()[-3000:])
    if v.stderr.strip():
        print(v.stderr.strip()[-1500:])
    return v.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--rpc", help="override mainnet.json's endpoint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight")
    sub.add_parser("status")
    r = sub.add_parser("run")
    r.add_argument("--keystore", required=True, help="the publisher's encrypted keystore file")
    r.add_argument("--password-stdin", action="store_true", help=argparse.SUPPRESS)
    v = sub.add_parser("verify")
    v.add_argument("--gateway")
    v.add_argument("--local-gateway", action="store_true")
    v.add_argument("--block")
    a = ap.parse_args()
    cfg = Config(a.config)
    if a.rpc:
        cfg.rpc = a.rpc
    rpc = Rpc(cfg.rpc)
    if a.cmd == "verify":
        sys.exit(verify(cfg, rpc, a.gateway, a.local_gateway, a.block))
    run = Run(cfg, rpc)
    if a.cmd == "preflight":
        preflight(run)
    elif a.cmd == "status":
        run.status()
    else:
        ks = pathlib.Path(a.keystore)
        need(ks.is_file(), f"no keystore file at {ks}")
        run.run(ks, a.password_stdin)
        say("next: python publish_mainnet.py --config mainnet.json verify")


if __name__ == "__main__":
    main()
