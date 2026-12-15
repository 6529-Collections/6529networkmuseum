"""Tests for where plan_mainnet.py, prepare_mainnet.py, publish_mainnet.py and pins_mainnet.py call the gates. Each
check below, removed from its script, fails a test here:

- plan: the build's deploy day and toolkit, and the scan of the label, manifest, plan.json and file index; and that a
  plan that stops leaves the earlier manifest;
- prepare: the tie between mainnet.json and a build it did not make (--skip-build), the manifest and file index
  against plan.json, the plan's toolkit and address, the registrations digest, the Safe batch scan, the last scan,
  the endpoint's chain and chain 1, and on the chain the owner's code, its Safe version, its singleton and
  MultiSendCallOnly's code; and that it reads the chain before it writes the Safe file, and leaves no prepare.json
  when it stops, at its first check too;
- publish: the endpoint's chain and chain 1, the CREATE2 deployer's code, the owner's code, the init code hash
  against prepare.json, the manifest and file index against plan.json, a preview, every batch against plan.json's call
  data, the scan before the password, and the deploy day before the password, for the deployment and for
  openRelease, again after the password, for openRelease again after the wait for the Safe transaction, and before
  each signature after the wait for fees; the row logged before each broadcast, which settle finds; the password
  prompt without a terminal; and verify's toolkit pin;
- pins: the toolkit pin, each payload against plan.json, the registration documents no pin record covers, and cited
  folders.

The local gateway's cases run gateway_mainnet.mjs with Node and a stand-in toolkit; the rehearsal's cover its output
folder and how it ends its processes.

The chain is a stub (StubRpc) that answers the reads these scripts make. The provenance build, the toolkit's
bootstrap.py and its token index are stand-ins, and the stand-in toolkit is test_mainnet_gates.Fixture's.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
"""
from __future__ import annotations

import contextlib
import datetime
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import types
import unittest
from collections.abc import Callable
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as cm  # noqa: E402
import plan_mainnet as plm  # noqa: E402
import prepare_mainnet as prm  # noqa: E402
import publish_mainnet as pm  # noqa: E402
import test_mainnet_gates as g  # noqa: E402
from eth_abi import encode  # noqa: E402

TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
LATER = "2099-01-01"
CREATION = bytes.fromhex("600a600c600039600a6000f3") + b"\x00" * 10   # stands in for the registry's creation code
RUNTIME = bytes.fromhex("60006000fd")
SINGLETON = cm.checksum("0x" + "5a" * 20)
MULTISEND = cm.checksum("0x" + "5b" * 20)
CODE = {SINGLETON.lower(): b"singleton code", MULTISEND.lower(): b"multisend code",
        cm.CREATE2_DEPLOYER.lower(): b"deployer code"}


def reg_calls(text: str = "") -> list[dict]:
    """21 stand-ins for the toolkit's registration calls; text goes ABI-encoded into the last one's data."""
    out = []
    for i in range(21):
        args = encode(["bytes32", "string"], [bytes([i]) * 32, text if i == 20 else f"literal {i}"])
        out.append({"call": "registerSchema(bytes32,string)", "literal": f"L{i}_V1.3", "id": cm.hx(bytes([i]) * 32),
                    "data": cm.hx(cm.sel("registerSchema(bytes32,string)") + args)})
    return out


def digest(calls: list[dict]) -> str:
    return cm.hx(cm.k256(b"".join(cm.unhex(c["data"]) for c in calls)))


def clock_at(today: Callable[[], str]) -> types.SimpleNamespace:
    """A stand-in for a script's datetime module whose now() is noon UTC on the day today() gives."""
    class Clock(datetime.datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.datetime.fromisoformat(today() + "T12:00:00+00:00")
    return types.SimpleNamespace(datetime=Clock, timezone=datetime.timezone)


class StubRpc:
    """The chain as prepare and publish read it."""

    def __init__(self, owner: str, chain: int = 1, anvil: bool = False, singleton: str = SINGLETON,
                 version: str = "1.5.0"):
        self.chain, self.anvil, self.owner, self.singleton = chain, anvil, owner.lower(), singleton
        self.version = version
        self.codes = {**CODE, self.owner: b"proxy code"}
        self.sent, self.receipts, self.on_send = [], {}, None   # what publish broadcasts, and the receipts it finds

    def chain_id(self) -> int:
        return self.chain

    def is_anvil(self) -> bool:
        return self.anvil

    def client_version(self) -> str:
        return "anvil/v1.7.1" if self.anvil else "Geth/v1.16"

    def code(self, addr: str, block="latest") -> bytes:
        return self.codes.get(addr.lower(), b"")

    def storage(self, addr: str, slot: int, block="latest") -> bytes:
        return bytes(12) + cm.unhex(self.singleton) if addr.lower() == self.owner and slot == 0 else bytes(32)

    def call(self, to: str, data: str, frm: str | None = None, block="latest") -> bytes:
        s = data[:10]
        if s == cm.hx(cm.sel("VERSION()")):
            return encode(["string"], [self.version])
        if s == cm.hx(cm.sel("nonce()")):
            return encode(["uint256"], [0])
        if s == cm.hx(cm.sel("getThreshold()")):
            return encode(["uint256"], [1])
        raise AssertionError(f"the stub chain has no answer for {s} to {to}")

    def nonce(self, addr: str, tag: str = "latest") -> int:
        return 0

    def block(self, tag: str = "latest") -> dict:
        return {"number": "0x1", "baseFeePerGas": hex(10**9)}

    def receipt(self, h: str) -> dict | None:
        return self.receipts.get(h)

    def __call__(self, method: str, *params):
        if method == "eth_sendRawTransaction":
            self.sent.append(params[0])
            if self.on_send:
                self.on_send(params[0])
            return "0x"
        raise AssertionError(f"the stub chain has no answer for {method}")


class Pipeline:
    """A build, a plan and a prepare.json for the stand-in registry, made the way the scripts make them."""

    def __init__(self):
        self.f = g.Fixture()
        self.f.write_state(g.base_subjects())
        cfg = cm.Config(str(self.f.cfg_path))
        self.f.raw.update(registry=cm.predict(cfg.owner, cfg.salt, CREATION)[0], deployDay=TODAY,
                          creationCodeHash=cm.hx(cm.k256(CREATION)), runtimeCodeHash=cm.hx(cm.k256(RUNTIME)))
        self.f.write_config()
        self.work = self.f.dir / "work"
        self.regs = reg_calls()
        cm.TOOLKIT_PIN["registrationsDigest"] = digest(self.regs)   # Fixture's pin, restored by close()
        self.rpc = StubRpc(cfg.owner)

    def cfg(self) -> cm.Config:
        return cm.Config(str(self.f.cfg_path))

    def make(self):
        code, out = self.f.build()
        assert code == 0, out
        code, out = self.plan()
        assert code == 0, out
        code, out = self.prepare()
        assert code == 0, out
        return self

    @staticmethod
    def call(fn, argv: list[str], *patches) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.ExitStack() as st:
            for p in patches:
                st.enter_context(p)
            st.enter_context(mock.patch.object(sys, "argv", argv))
            st.enter_context(contextlib.redirect_stdout(out))
            try:
                fn()
                return 0, out.getvalue()
            except SystemExit as e:
                return (1 if e.code else 0), out.getvalue() + str(e.code)

    def plan(self, tokens: str = "{}") -> tuple[int, str]:
        real = subprocess.run

        def run(cmd, *a, **k):   # the toolkit's token index: an empty map unless tokens says otherwise
            if cmd[0] == "node":
                pathlib.Path(cmd[-1]).write_text(tokens, encoding="utf8")
                return subprocess.CompletedProcess(cmd, 0, "tokens: stand-in", "")
            return real(cmd, *a, **k)
        return self.call(plm.main, ["plan_mainnet.py", "--config", str(self.f.cfg_path)],
                         mock.patch.object(plm.subprocess, "run", run))

    def prepare(self, *args: str, rpc: StubRpc | None = None) -> tuple[int, str]:
        rb = {"tag": "v1.0.0", "commit": "c0" * 20, "creation": CREATION, "runtimeBytes": len(RUNTIME)}
        return self.call(prm.main, ["prepare_mainnet.py", "--config", str(self.f.cfg_path), "--skip-build", *args],
                         mock.patch.object(prm, "registry_build", lambda cfg: rb),
                         mock.patch.object(prm, "registration_calls", lambda cfg: self.regs),
                         mock.patch.object(prm, "Rpc", lambda url: rpc or self.rpc),
                         # TODAY, however long the tests run
                         mock.patch.object(prm, "datetime", clock_at(lambda: TODAY)),
                         mock.patch.object(prm, "SAFE_SINGLETONS",
                                           {"1.5.0": {SINGLETON: cm.hx(cm.k256(CODE[SINGLETON.lower()]))}}),
                         mock.patch.object(prm, "MULTI_SEND_BY_VERSION",
                                           {"1.5.0": (MULTISEND, cm.hx(cm.k256(CODE[MULTISEND.lower()])))}))

    def close(self):
        self.f.close()


def stops(test: unittest.TestCase, result: tuple[int, str], *expect: str):
    code, out = result
    test.assertEqual(code, 1, out)
    for e in expect:
        test.assertIn(e, out)


class Plan(unittest.TestCase):
    def setUp(self):
        self.p = Pipeline()
        code, out = self.p.f.build()
        self.assertEqual(code, 0, out)

    def tearDown(self):
        self.p.close()

    def test_a_good_plan(self):
        code, out = self.p.plan()
        self.assertEqual(code, 0, out)
        plan = cm.load_json(self.p.work / "plan" / "plan.json")
        self.assertEqual((plan["deployDay"], plan["lineage"], plan["toolkit"]["clean"]), (TODAY, "fresh", True))

    def test_a_build_for_another_day(self):
        self.p.f.write_config(deployDay=LATER)
        stops(self, self.p.plan(), f"the build is for deployDay {TODAY}, not mainnet.json's {LATER}")

    def test_a_build_from_another_toolkit(self):
        # The toolkit as pinned, so the plan gets past the pin to the build's own toolkit.
        dist = self.p.f.dir / "toolkit" / "dist" / "index.js"
        dist.write_bytes(b"export const other = 1;\n")
        new = cm.toolkit_info(self.p.f.dir / "toolkit")["distSha256"]
        cm.TOOLKIT_PIN["distSha256"] = new   # the Fixture's pin, restored by close()
        self.p.f.write_config(toolkitDistSha256=new)
        stops(self, self.p.plan(), "the build was made with another toolkit")

    def test_the_toolkit_pin_before_any_toolkit_code(self):
        self.p.f.write_config(toolkitTag="v0.0.0")
        stops(self, self.p.plan(), "the pin committed in common.TOOLKIT_PIN")
        self.assertFalse((self.p.work / "plan" / "tokens.json").exists(), "the token builder ran before the pin")

    def test_a_plan_that_stops_leaves_the_earlier_manifest(self):
        self.assertEqual(self.p.plan()[0], 0)
        manifest = (self.p.work / "plan" / "manifest.json").read_bytes()
        idx = self.p.work / "build" / "file-index.local.json"
        idx.write_bytes(idx.read_bytes().replace(b'"files"', b'"note":"from Sepolia","files"'))
        stops(self, self.p.plan(), "the file index names Sepolia")
        self.assertEqual((self.p.work / "plan" / "manifest.json").read_bytes(), manifest)

    def test_a_manifest_that_names_sepolia(self):
        # Only the manifest holds the token map: the label, plan.json and the file index do not name Sepolia here.
        stops(self, self.p.plan(tokens='{"note": "from Sepolia"}'), "manifest.json names Sepolia")
        self.assertFalse((self.p.work / "plan" / "plan.json").exists())

    def test_a_file_index_that_names_sepolia(self):
        idx = self.p.work / "build" / "file-index.local.json"
        idx.write_bytes(idx.read_bytes().replace(b'"files"', b'"note":"from Sepolia","files"'))
        stops(self, self.p.plan(), "the file index names Sepolia")
        self.assertFalse((self.p.work / "plan" / "plan.json").exists())


class Prepare(unittest.TestCase):
    def setUp(self):
        self.p = Pipeline().make()
        self.prep = cm.load_json(self.p.work / "prepare.json")
        self.safe_file = (self.p.work / "safe-tx-builder.json").read_bytes()

    def tearDown(self):
        self.p.close()

    def stops_and_leaves(self, result, *expect: str):
        """The run stopped with expect, left no prepare.json and did not write the Safe file."""
        stops(self, result, *expect)
        self.assertFalse((self.p.work / "prepare.json").exists(), "a stopped prepare left a prepare.json")
        self.assertEqual((self.p.work / "safe-tx-builder.json").read_bytes(), self.safe_file)

    def test_a_good_prepare(self):
        self.assertEqual(self.prep["registrationsDigest"], digest(self.p.regs))
        self.assertEqual(self.prep["safe"]["singleton"], SINGLETON)
        self.assertEqual((self.prep["preview"], self.prep["deployDay"]), (False, TODAY))
        self.assertEqual(self.prep["underRoot"]["read"], 0)
        self.assertIn("python", self.prep["runtime"])
        scan = cm.load_json(self.p.work / "published-scan.json")
        self.assertEqual((scan["hits"], scan["missing"]), ([], []))
        self.assertIn("no file was read", scan["underRoot"]["note"])

    def test_a_stop_at_the_first_checks_leaves_no_prepare_json(self):
        self.p.f.write_config(deployDay=LATER)
        stops(self, self.p.prepare(), f"deployDay {LATER} is not today's date in UTC")
        self.assertFalse((self.p.work / "prepare.json").exists(), "a stopped prepare left the earlier prepare.json")

    def test_the_fixture_s_prepare_keeps_its_day_past_midnight(self):
        with mock.patch.object(prm, "datetime", clock_at(lambda: LATER)):   # the machine's clock passed midnight UTC
            code, out = self.p.prepare()
        self.assertEqual(code, 0, out)

    def test_the_scan_summary_of_a_migration(self):
        self.p.f.raw["lineage"] = "migration"
        self.p.f.write_config()
        self.assertEqual(self.p.f.build()[0], 0)
        self.assertEqual(self.p.plan()[0], 0)
        code, out = self.p.prepare()
        self.assertEqual(code, 0, out)
        self.assertIn("none names the repository on GitHub (lineage migration: the scan does not look for Sepolia)",
                      out)
        self.assertNotIn("none names Sepolia", out)

    def test_skip_build_with_another_deploy_day(self):
        self.p.f.write_config(deployDay=LATER)
        self.stops_and_leaves(self.p.prepare("--not-today"), "mainnet.json gives", ": run without --skip-build")

    def test_a_plan_from_a_toolkit_other_than_the_pinned_one(self):
        dist = self.p.f.dir / "toolkit" / "dist" / "index.js"
        dist.write_bytes(b"export const other = 1;\n")
        new = cm.toolkit_info(self.p.f.dir / "toolkit")["distSha256"]
        cm.TOOLKIT_PIN["distSha256"] = new
        self.p.f.write_config(toolkitDistSha256=new)
        self.stops_and_leaves(self.p.prepare(), "plan/plan.json was made with another toolkit than the pinned one")

    def test_a_plan_for_another_address(self):
        pp = self.p.work / "plan" / "plan.json"
        plan = json.loads(pp.read_bytes())
        plan["address"] = cm.checksum("0x" + "44" * 20)
        pp.write_bytes(json.dumps(plan, indent=1).encode())
        self.stops_and_leaves(self.p.prepare(), f"plan/plan.json is for {plan['address']}")

    def test_registrations_other_than_the_pinned_ones(self):
        self.p.regs = reg_calls("another literal")
        self.stops_and_leaves(self.p.prepare(), "the 21 registrations give")

    def test_a_manifest_or_file_index_that_is_not_plan_json_s(self):
        # With --skip-build, prepare reads a manifest and a file index that it did not make.
        for rel, key in (("plan/manifest.json", "manifestSha256"), ("build/file-index.local.json", "rootSha256")):
            f = self.p.work / rel
            old = f.read_bytes()
            f.write_bytes(json.dumps({"other": "valid JSON"}).encode())
            self.stops_and_leaves(self.p.prepare(), f"{rel} is not the file plan/plan.json names ({key})")
            f.write_bytes(old)

    def test_a_safe_batch_that_names_sepolia(self):
        self.p.regs = reg_calls("registered on Sepolia")
        cm.TOOLKIT_PIN["registrationsDigest"] = digest(self.p.regs)
        self.stops_and_leaves(self.p.prepare(), "the Safe batch names Sepolia")

    def test_a_payload_changed_after_the_plan(self):
        p = self.p.work / "build" / "payloads" / "T-ENT-1.json"
        p.write_bytes(p.read_bytes() + b" ")   # still JSON, and it names nothing a scan looks for
        self.stops_and_leaves(self.p.prepare(),
                              "T-ENT-1: build/payloads/T-ENT-1.json is not the payload plan/plan.json names")

    def test_the_last_scan(self):
        p = self.p.work / "build" / "payloads" / "T-ENT-1.json"
        p.write_bytes(p.read_bytes().replace(b"Entity T-ENT-1", b"Entity T-ENT-1 (Sepolia)"))
        # The payload check of build_problems stops this first (test_a_payload_changed_after_the_plan): here, the
        # scan on its own.
        with mock.patch.object(prm, "build_problems", lambda *a, **k: []):
            code, out = self.p.prepare()
        self.assertEqual(code, 1, out)
        self.assertIn("'item': 'payload T-ENT-1', 'problem': 'names Sepolia (Sepolia)'", out)
        self.assertFalse((self.p.work / "prepare.json").exists())

    def test_a_singleton_that_is_not_canonical(self):
        other = cm.checksum("0x" + "66" * 20)
        rpc = StubRpc(self.p.cfg().owner, singleton=other)
        rpc.codes[other.lower()] = CODE[SINGLETON.lower()]
        self.stops_and_leaves(self.p.prepare(rpc=rpc), f"singleton {other} is not a canonical Safe 1.5.0 singleton")
        rpc = StubRpc(self.p.cfg().owner)
        rpc.codes[SINGLETON.lower()] = b"other code"
        self.stops_and_leaves(self.p.prepare(rpc=rpc), "is not a canonical Safe 1.5.0 singleton with its code")

    def test_a_multisend_without_its_code(self):
        # MultiSendCallOnly is the delegatecall target of the transaction the owner signs.
        rpc = StubRpc(self.p.cfg().owner)
        rpc.codes[MULTISEND.lower()] = b"other code"
        self.stops_and_leaves(self.p.prepare(rpc=rpc),
                              f"MultiSendCallOnly 1.5.0 at {MULTISEND} does not hold the code safe-deployments names")

    def test_an_owner_without_code(self):
        owner = self.p.cfg().owner
        rpc = StubRpc(owner)
        rpc.codes[owner.lower()] = b""
        self.stops_and_leaves(self.p.prepare(rpc=rpc), f"the owner {owner} holds no code on chain 1: not a Safe")

    def test_a_safe_version_the_script_does_not_know(self):
        self.stops_and_leaves(self.p.prepare(rpc=StubRpc(self.p.cfg().owner, version="1.3.0")),
                              "the owner Safe is version 1.3.0, which this script does not know")

    def test_an_endpoint_on_another_chain(self):
        self.stops_and_leaves(self.p.prepare(rpc=StubRpc(self.p.cfg().owner, chain=5)), "the endpoint is not chain 1")

    def test_a_chain_other_than_mainnet(self):
        self.p.f.write_config(chainId=5)
        self.p.f.raw["chainId"] = 5
        self.assertEqual(self.p.f.build()[0], 0)
        self.assertEqual(self.p.plan()[0], 0)
        stops(self, self.p.prepare(rpc=StubRpc(self.p.cfg().owner, chain=5)),
              "chainId 5: release 1 goes to Ethereum mainnet, chain 1")
        self.assertFalse((self.p.work / "prepare.json").exists())
        code, out = self.p.prepare(rpc=StubRpc(self.p.cfg().owner, chain=5, anvil=True))
        self.assertEqual(code, 0, out)


# A stand-in for the unlocked key: its "signed transaction" is the nonce and the max fee.
SIGNER = types.SimpleNamespace(sign_transaction=lambda tx: types.SimpleNamespace(
    raw_transaction=bytes([tx["nonce"]]) + tx["maxFeePerGas"].to_bytes(8, "big")))


class Unlocked(Exception):
    """Raised where publish would ask for the password: every check before the key passed."""


class Signed(Exception):
    """Raised where publish would sign a transaction."""


class PasswordUsed(Exception):
    """Raised where publish would open the keystore with the password it read."""


class Publish(unittest.TestCase):
    def setUp(self):
        self.p = Pipeline().make()
        self.clock = {"today": TODAY}
        self.patches = [mock.patch.object(pm, "datetime", clock_at(lambda: self.clock["today"])),
                        mock.patch.object(pm, "CREATE2_DEPLOYER_CODEHASH", cm.hx(cm.k256(CODE[cm.CREATE2_DEPLOYER.lower()]))),
                        mock.patch.object(pm.Run, "creation_code", lambda self: CREATION),
                        mock.patch.object(pm.Run, "wait_funds", lambda self, st: None)]
        for x in self.patches:
            x.start()
        self.unlock = mock.Mock(side_effect=Unlocked)
        mock.patch.object(pm.Run, "unlock", self.unlock).start()
        self.addCleanup(mock.patch.stopall)

    def tearDown(self):
        self.p.close()

    def run_with(self, state: dict, rpc: StubRpc | None = None, today: str | None = None, chain: int | None = None,
                 prep: dict | None = None):
        run = pm.Run(self.p.cfg(), rpc or self.p.rpc)
        if chain:
            run.cfg.chain_id = chain   # after the checks of the build, which name chain 1
        run.prep.update(prep or {})   # after the checks of prepare.json against the build and plan
        with mock.patch.object(pm.Run, "registry_state", lambda self: dict(state)), \
                contextlib.redirect_stdout(io.StringIO()):
            run.run(pathlib.Path("unused-keystore"), False, today)

    def stops_before_the_password(self, expect: str, **kw):
        with self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": False}, **kw)
        self.assertIn(expect, str(e.exception.code))
        self.unlock.assert_not_called()

    def test_a_good_run_reaches_the_password(self):
        with self.assertRaises(Unlocked):
            self.run_with({"deployed": False})

    def test_no_deployment_on_another_day_and_no_password(self):
        with self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": False}, today=LATER)
        self.assertIn(f"the deployment: the build is for deployDay {TODAY}", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_no_open_release_on_another_day_and_no_password(self):
        with self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": True, "releaseCount": 0}, today=LATER)
        self.assertIn("openRelease: the build is for deployDay", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_a_run_after_open_release_goes_on_another_day(self):
        with self.assertRaises(Unlocked):
            self.run_with({"deployed": True, "releaseCount": 1, "sealed": False}, today=LATER)

    def test_open_release_checks_the_day_again_after_the_safe_wait(self):
        self.unlock.side_effect = None   # the password is given on the deploy day
        states = iter([{"deployed": True, "registrationsComplete": False, "publisher": False, "registered": 0,
                        "releaseCount": 0},
                       {"deployed": True, "registrationsComplete": True, "publisher": True, "registered": 21,
                        "releaseCount": 0}])

        def state(run):
            st = next(states)
            if st["registrationsComplete"]:
                self.clock["today"] = LATER   # the owner signed the Safe transaction after midnight
            return st
        estimate = mock.Mock()
        run = pm.Run(self.p.cfg(), self.p.rpc)
        with mock.patch.object(pm.Run, "registry_state", state), mock.patch.object(pm.Run, "estimate", estimate), \
                mock.patch.object(pm.time, "sleep", lambda s: None), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit) as e:
            run.run(pathlib.Path("unused-keystore"), False)
        self.assertIn(f"openRelease: the build is for deployDay {TODAY} and today in UTC is {LATER}",
                      str(e.exception.code))
        self.unlock.assert_called_once()
        estimate.assert_not_called()
        self.assertRaises(StopIteration, next, states)   # the wait read the chain until the Safe transaction was in

    def test_open_release_checks_the_day_again_after_the_password(self):
        def unlock(keystore, from_stdin):
            self.clock["today"] = LATER   # the password prompt stayed open past midnight
        self.unlock.side_effect = unlock
        estimate = mock.Mock()
        with mock.patch.object(pm.Run, "estimate", estimate), self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": True, "registrationsComplete": True, "publisher": True, "releaseCount": 0})
        self.assertIn(f"openRelease: the build is for deployDay {TODAY} and today in UTC is {LATER}",
                      str(e.exception.code))
        estimate.assert_not_called()

    def test_the_deployment_checks_the_day_again_after_the_password(self):
        def unlock(keystore, from_stdin):
            self.clock["today"] = LATER   # the password prompt stayed open past midnight
        self.unlock.side_effect = unlock
        estimate = mock.Mock()
        with mock.patch.object(pm.Run, "estimate", estimate), self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": False})
        self.assertIn(f"the deployment: the build is for deployDay {TODAY} and today in UTC is {LATER}",
                      str(e.exception.code))
        estimate.assert_not_called()

    def test_the_day_again_after_the_wait_for_fees(self):
        def unlock(run, keystore, from_stdin):   # the password is given on the deploy day
            run.acct = types.SimpleNamespace(sign_transaction=mock.Mock(side_effect=Signed))

        def fees(run):
            self.clock["today"] = LATER   # the base fee stayed above maxFeeGwei past midnight
            return 10**9, 2 * 10**9, 10**8
        for step, state in (("the deployment", {"deployed": False}),
                            ("openRelease", {"deployed": True, "registrationsComplete": True, "publisher": True,
                                             "releaseCount": 0})):
            self.clock["today"] = TODAY
            with mock.patch.object(pm.Run, "unlock", unlock), \
                    mock.patch.object(pm.Run, "estimate", lambda run, to, data: 100_000), \
                    mock.patch.object(pm.Run, "fees", fees), self.assertRaises(SystemExit) as e:
                try:
                    self.run_with(state)
                except Signed:
                    self.fail(f"{step} was signed after midnight")
            self.assertIn(f"{step}: the build is for deployDay {TODAY} and today in UTC is {LATER}",
                          str(e.exception.code))
            self.assertIn("nothing was sent", str(e.exception.code))
        self.assertEqual(self.p.rpc.sent, [])

    def test_no_second_broadcast_of_open_release_after_midnight(self):
        self.unlock.side_effect = None
        run = pm.Run(self.p.cfg(), self.p.rpc)
        run.acct = types.SimpleNamespace(sign_transaction=lambda tx: types.SimpleNamespace(
            raw_transaction=bytes([tx["nonce"]]) + tx["maxFeePerGas"].to_bytes(8, "big")))

        def on_send(raw):
            self.clock["today"] = LATER   # not mined before midnight
            if len(self.p.rpc.sent) > 1:
                raise AssertionError("openRelease was sent again at a higher fee after midnight")
        self.p.rpc.on_send = on_send
        state = {"deployed": True, "registrationsComplete": True, "publisher": True, "releaseCount": 0}
        with mock.patch.object(pm.Run, "registry_state", lambda run: dict(state)), \
                mock.patch.object(pm.Run, "estimate", lambda run, to, data: 100_000), \
                mock.patch.object(pm, "WAIT_RECEIPT", 0), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit) as e:
            run.run(pathlib.Path("unused-keystore"), False)
        self.assertIn(f"openRelease: the build is for deployDay {TODAY} and today in UTC is {LATER}",
                      str(e.exception.code))
        self.assertIn("openRelease was sent at nonce 0", str(e.exception.code))
        self.assertEqual(len(self.p.rpc.sent), 1)

    def test_a_transaction_is_logged_before_its_broadcast(self):
        run = pm.Run(self.p.cfg(), self.p.rpc)
        run.acct = SIGNER

        def on_send(raw):
            raise ConnectionError("the endpoint went away during the broadcast")
        self.p.rpc.on_send = on_send
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(ConnectionError):
            run.send("sealRelease", run.reg, "0x", 100_000)
        rows = run.rows()
        self.assertEqual([(r["event"], r["nonce"]) for r in rows], [("signed", 0)])
        self.assertEqual(rows[0]["hash"], cm.hx(cm.k256(cm.unhex(self.p.rpc.sent[0]))))

    def test_settle_finds_a_transaction_logged_only_as_signed(self):
        run = pm.Run(self.p.cfg(), self.p.rpc)
        h = "0x" + "ab" * 32
        run.log({"step": "publish 1 of 2", "event": "signed", "nonce": 0, "hash": h, "gas": 100_000,
                 "maxFeeGwei": 2.0, "tipGwei": 0.1, "records": 3})
        self.p.rpc.receipts[h] = {"blockNumber": "0x5", "status": "0x1", "gasUsed": hex(90_000),
                                  "effectiveGasPrice": hex(10**9)}
        with contextlib.redirect_stdout(io.StringIO()):
            run.settle()
        rc = [r for r in run.rows() if r["event"] == "receipt"]
        self.assertEqual([(r["nonce"], r["hash"], r["recovered"], r["records"]) for r in rc], [(0, h, True, 3)])

    def test_the_scan_summary_of_a_migration_on_a_fork(self):
        out = io.StringIO()
        run = pm.Run(self.p.cfg(), StubRpc(self.p.cfg().owner, anvil=True))
        run.prep["lineage"] = "migration"   # after the checks of prepare.json against the build
        with mock.patch.object(pm.Run, "registry_state", lambda run: {"deployed": False}), \
                contextlib.redirect_stdout(out), self.assertRaises(Unlocked):
            run.run(pathlib.Path("unused-keystore"), False)
        self.assertIn("none names the repository on GitHub (lineage migration", out.getvalue())
        self.assertNotIn("none names Sepolia", out.getvalue())

    def test_a_preview_off_a_fork(self):
        pp = self.p.work / "prepare.json"
        prep = cm.load_json(pp)
        cm.write_json(pp, {**prep, "preview": True})
        for state in ({"deployed": False}, {"deployed": True, "releaseCount": 1, "sealed": False}):
            with self.assertRaises(SystemExit) as e:
                self.run_with(state)
            self.assertIn("prepare.json is a preview", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_a_batch_that_is_not_plan_json_s_call_data(self):
        pp = self.p.work / "plan" / "plan.json"
        plan = json.loads(pp.read_bytes())
        plan["batches"][0]["data"] = plan["batches"][0]["data"][:-2] + "ff"
        pp.write_bytes(json.dumps(plan, indent=1).encode())
        prep = cm.load_json(self.p.work / "prepare.json")
        cm.write_json(self.p.work / "prepare.json", {**prep, "planSha256": hashlib.sha256(pp.read_bytes()).hexdigest()})
        with self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": False})
        self.assertIn("batch 1: its records do not encode to plan.json's call data", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_one_read_of_plan_json(self):
        # The run's read of plan.json is the plan prepare.json names. Right after that read, the file becomes a plan
        # that build_problems and the scan would each stop: another lineage, and a note that names Sepolia. The run
        # reaches the password only if nothing reads the file again, by any means.
        pp = self.p.work / "plan" / "plan.json"
        plan = json.loads(pp.read_bytes())
        later = json.dumps({**plan, "lineage": "migration", "note": "Sepolia"}, indent=1).encode()
        real, reads = pathlib.Path.read_bytes, []

        def read_bytes(p):
            b = real(p)
            if p.name == "plan.json":
                reads.append(p)
                p.write_bytes(later)
            return b
        with mock.patch.object(pathlib.Path, "read_bytes", read_bytes), self.assertRaises(Unlocked):
            self.run_with({"deployed": False})
        self.assertEqual(len(reads), 1)
        self.assertEqual(pp.read_bytes(), later)

    def test_a_manifest_or_file_index_that_is_not_plan_json_s(self):
        for rel, key in (("plan/manifest.json", "manifestSha256"), ("build/file-index.local.json", "rootSha256")):
            f = self.p.work / rel
            old = f.read_bytes()
            f.write_bytes(json.dumps({"other": "valid JSON"}).encode())
            with self.assertRaises(SystemExit) as e:
                pm.Run(self.p.cfg(), self.p.rpc)
            self.assertIn(f"{rel} is not the file plan/plan.json names ({key})", str(e.exception.code))
            f.write_bytes(old)

    def test_a_payload_changed_after_the_plan(self):
        p = self.p.work / "build" / "payloads" / "T-ENT-1.json"
        p.write_bytes(p.read_bytes() + b" ")   # still JSON, and it names nothing a scan looks for
        self.stops_before_the_password("T-ENT-1: build/payloads/T-ENT-1.json is not the payload plan/plan.json names")

    def test_the_scan_before_the_password(self):
        p = self.p.work / "build" / "payloads" / "T-ENT-1.json"
        p.write_bytes(p.read_bytes().replace(b"Entity T-ENT-1", b"Entity T-ENT-1 (Sepolia)"))
        # The payload check of build_problems stops this first (test_a_payload_changed_after_the_plan): here, the
        # scan on its own.
        with mock.patch.object(pm, "build_problems", lambda *a, **k: []):
            with self.assertRaises(SystemExit) as e:
                self.run_with({"deployed": False})
        self.assertIn("the published files", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_an_endpoint_on_another_chain(self):
        self.stops_before_the_password("the endpoint serves chain 5, not 1",
                                       rpc=StubRpc(self.p.cfg().owner, chain=5))

    def test_a_create2_deployer_with_other_code(self):
        rpc = StubRpc(self.p.cfg().owner)
        rpc.codes[cm.CREATE2_DEPLOYER.lower()] = b"other code"
        self.stops_before_the_password("the CREATE2 deployer's code is not the canonical one", rpc=rpc)

    def test_an_owner_without_code(self):
        owner = self.p.cfg().owner
        rpc = StubRpc(owner)
        rpc.codes[owner.lower()] = b""
        self.stops_before_the_password(f"the owner {owner} has no code: not a deployed Safe", rpc=rpc)

    def test_an_init_code_hash_other_than_prepare_json_s(self):
        self.stops_before_the_password("the init code hash is not prepare.json's",
                                       prep={"initCodeHash": "0x" + "00" * 32})

    def test_chain_1_or_anvil(self):
        owner = self.p.cfg().owner
        with self.assertRaises(SystemExit) as e:
            self.run_with({"deployed": False}, rpc=StubRpc(owner, chain=5), chain=5)
        self.assertIn("chain 5: release 1 goes to Ethereum mainnet, chain 1", str(e.exception.code))
        self.unlock.assert_not_called()
        with self.assertRaises(Unlocked):
            self.run_with({"deployed": False}, rpc=StubRpc(owner, chain=5, anvil=True), chain=5)


class Unlock(unittest.TestCase):
    def test_no_password_prompt_without_a_terminal(self):
        import getpass
        import warnings

        def no_terminal(prompt="", stream=None):   # as getpass does when it cannot turn the echo off
            warnings.warn("Can not control echo on the terminal.", getpass.GetPassWarning, stacklevel=2)
            return "an echoed password"
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ks = pathlib.Path(tmp.name) / "keystore.json"
        ks.write_text("{}", encoding="utf8")
        from eth_account import Account
        with mock.patch.object(pm.getpass, "getpass", no_terminal), \
                mock.patch.object(Account, "decrypt", mock.Mock(side_effect=PasswordUsed)) as decrypt, \
                self.assertRaises(SystemExit) as e:
            try:
                pm.Run.unlock(types.SimpleNamespace(), ks, False)
            except PasswordUsed:
                self.fail("the echoed password was used")
        self.assertIn("run this in an interactive terminal", str(e.exception.code))
        decrypt.assert_not_called()


class Verify(unittest.TestCase):
    def setUp(self):
        self.p = Pipeline().make()

    def tearDown(self):
        self.p.close()

    def test_verify_runs_from_the_pinned_toolkit_only(self):
        (self.p.f.dir / "toolkit" / "dist" / "index.js").write_bytes(b"export const other = 1;\n")
        real, node = subprocess.run, []

        def run(cmd, *a, **k):   # verify-release.mjs and the gateway: recorded, not run
            if cmd[0] == "node":
                node.append(cmd)
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return real(cmd, *a, **k)
        with mock.patch.object(pm.subprocess, "run", run), contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit) as e:
            pm.verify(self.p.cfg(), self.p.rpc, None, False, "1")
        self.assertIn("the toolkit's dist/ hashes to", str(e.exception.code))
        self.assertEqual(node, [])


class Gateway(unittest.TestCase):
    """gateway_mainnet.mjs with a stand-in toolkit whose CIDs are SHA-256 hashes spelled in letters: raw ones for
    1 MiB or less, dag ones above, as the toolkit's rawCidV1 and unixfsFileCidV1 lay files out."""

    TOOLKIT = """import { createHash } from "node:crypto";
const letters = (b) => createHash("sha256").update(b).digest("hex")
  .replace(/[0-9a-f]/g, (c) => "abcdefghijklmnop"[parseInt(c, 16)]);
export const rawCidV1 = (b) => "raw" + letters(b);
export const unixfsFileCidV1 = (b) => "dag" + letters(b);
export const cidToString = (c) => c;
"""

    @staticmethod
    def cid(b: bytes) -> str:
        h = hashlib.sha256(b).hexdigest()
        return ("raw" if len(b) <= 1 << 20 else "dag") + "".join("abcdefghijklmnop"[int(c, 16)] for c in h)

    def setUp(self):
        import shutil
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = d = pathlib.Path(tmp.name)
        (d / "toolkit" / "dist").mkdir(parents=True)
        (d / "toolkit" / "dist" / "index.js").write_text(self.TOOLKIT, encoding="utf8")
        for sub in ("work/build/payloads", "work/plan", "files/extra"):
            (d / sub).mkdir(parents=True)
        self.payload = b'{"record": 1}'
        (d / "work" / "build" / "payloads" / "P-1.json").write_bytes(self.payload)
        manifest = b'{"manifest": 1}'
        (d / "work" / "plan" / "manifest.json").write_bytes(manifest)
        self.files = {}

    def add_file(self, path: str, b: bytes, cid: str | None = None):
        (self.dir / "files" / "extra" / path).write_bytes(b)
        self.files[path] = {"cid": cid or self.cid(b), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

    def start(self) -> str:
        """Starts the gateway on a free port; its URL."""
        import socket
        d = self.dir
        index = json.dumps({"files": self.files}).encode()
        (d / "work" / "build" / "file-index.local.json").write_bytes(index)
        manifest = (d / "work" / "plan" / "manifest.json").read_bytes()
        cm.write_json(d / "work" / "plan" / "plan.json", {"manifestCid": self.cid(manifest), "rootCid": self.cid(index),
                                                       "rootSha256": hashlib.sha256(index).hexdigest()})
        cm.write_json(d / "files" / "files.json", {p: {"origin": "extra"} for p in self.files})
        cm.write_json(d / "files" / "records.json", {"museumRepo": "", "museumCommit": ""})
        with socket.socket() as so:
            so.bind(("127.0.0.1", 0))
            port = so.getsockname()[1]
        gw = subprocess.Popen(["node", str(HERE / "gateway_mainnet.mjs"), str(port), str(d / "work"),
                               str(d / "toolkit"), str(d / "files")],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(gw.stderr.close)
        self.addCleanup(gw.stdout.close)
        self.addCleanup(gw.wait)
        self.addCleanup(gw.kill)
        line = gw.stdout.readline()
        self.assertIn("gateway on", line, gw.stderr.read() if not line else line)
        return f"http://127.0.0.1:{port}"

    @staticmethod
    def get(url: str) -> tuple[int, bytes]:
        import urllib.error
        import urllib.request
        try:
            with urllib.request.urlopen(url, timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, b""

    def test_a_payload_is_served_as_it_was_checked(self):
        url = self.start()
        # changed after the gateway started
        (self.dir / "work" / "build" / "payloads" / "P-1.json").write_bytes(b'{"record": 2}')
        self.assertEqual(self.get(f"{url}/ipfs/{self.cid(self.payload)}"), (200, self.payload))

    def test_a_listed_file_over_1_mib_is_served_only_under_its_own_cid(self):
        big = bytes(range(256)) * 4096 + b"x"   # 1 MiB and 1 byte
        other = big[:-1] + b"y"
        self.add_file("good.bin", big)
        self.add_file("bad.bin", other, cid=self.cid(big[:-1] + b"z"))   # size and SHA-256 right, CID not its own
        url = self.start()
        self.assertEqual(self.get(f"{url}/ipfs/{self.cid(big)}"), (200, big))
        self.assertEqual(self.get(f"{url}/ipfs/{self.files['bad.bin']['cid']}")[0], 404)


class Pins(unittest.TestCase):
    """pins_mainnet.py's inventory of what release 1 needs pinned."""

    def setUp(self):
        self.p = Pipeline()
        self.addCleanup(self.p.close)
        self.assertEqual(self.p.f.build()[0], 0)
        self.assertEqual(self.p.plan()[0], 0)
        self.build = self.p.work / "build"
        self.recs = cm.load_json(self.build / "records.json")["records"]
        self.plan = cm.load_json(self.p.work / "plan" / "plan.json")

    def toolkit_documents(self):
        """The stand-in toolkit's profile with its V1.3 schemas' files and one canonicalization page."""
        import unixfs
        tk = self.p.f.dir / "toolkit"
        prof = json.loads((tk / "profile" / "profile.json").read_bytes())
        (tk / "profile" / "schemas").mkdir(exist_ok=True)
        (tk / "profile" / "docs").mkdir(exist_ok=True)
        for s in prof["schemas"]:
            schema = {"title": s["literal"], "type": "object"}
            (tk / "profile" / "schemas" / f"{s['literal']}.json").write_text(json.dumps(schema, indent=2),
                                                                             encoding="utf8")
            s.update(file=f"schemas/{s['literal']}.json", documentCid=unixfs.cid_text(unixfs.raw_cid(g.jcs(schema))))
        (tk / "profile" / "docs" / "jcs.md").write_bytes(b"# JCS" + bytes([10]))
        prof["canonicalizations"] = [{"literal": "RFC8785_JCS", "spec": "docs/jcs.md",
                                      "specCid": unixfs.cid_text(unixfs.raw_cid(b"# JCS" + bytes([10])))}]
        (tk / "profile" / "profile.json").write_text(json.dumps(prof), encoding="utf8")
        # committed and tagged as the pin, so the toolkit is still the pinned one
        g.git(tk, "add", "-A")
        g.git(tk, "commit", "-q", "-m", "documents")
        g.git(tk, "tag", "-f", "v9.9.9")
        cm.TOOLKIT_PIN["commit"] = g.git(tk, "rev-parse", "HEAD")   # the Fixture's pin, restored by close()
        return prof

    def run_pins(self) -> tuple[int, str]:
        """pins_mainnet.py on the fixture, with an empty files build and the pin records under S."""
        import pins_mainnet as pins
        fb = self.p.f.dir / "files-build"
        fb.mkdir(exist_ok=True)
        cm.write_json(fb / "files.json", {})
        self.p.f.write_config(**{**self.p.f.raw, "filesBuild": "files-build"})
        (self.p.f.dir / "S").mkdir(exist_ok=True)
        return self.p.call(pins.main, ["pins_mainnet.py", "--config", str(self.p.f.cfg_path),
                                       "--sepolia-folder", str(self.p.f.dir / "S")])

    def pins(self) -> dict:
        """run_pins, which must end well; its pin list."""
        code, out = self.run_pins()
        self.assertEqual(code, 0, out)
        return cm.load_json(self.p.work / "pins" / "pin-list.json")

    def test_registration_documents_no_pin_covers_are_counted(self):
        prof = self.toolkit_documents()
        n = len(self.recs) + 2   # the payloads, the manifest and the file index
        docs = self.pins()
        self.assertEqual(docs["toPin"]["items"], n + 3)   # 2 V1.3 schemas and 1 canonicalization page
        jcs = next(d for d in docs["registrationDocuments"] if d["literal"] == "PRV_ENTITY_V1.3")
        self.assertEqual(pathlib.Path(jcs["file"]).read_bytes(),
                         g.jcs({"title": "PRV_ENTITY_V1.3", "type": "object"}))   # the RFC 8785 bytes, not the file's
        (self.p.f.dir / "S" / "pin-catalog").mkdir(parents=True)
        cm.write_json(self.p.f.dir / "S" / "pin-catalog" / "pinned.json",
                      {"jcs": prof["canonicalizations"][0]["specCid"]})
        self.assertEqual(self.pins()["toPin"]["items"], n + 2)

    def test_a_registration_document_whose_bytes_do_not_give_its_cid(self):
        import pins_mainnet as pins
        prof = self.toolkit_documents()
        prof["canonicalizations"][0]["specCid"] = prof["schemas"][0]["documentCid"]
        with self.assertRaises(SystemExit) as e:
            pins.registration_documents(self.p.f.dir / "toolkit", prof, set(), g.jcs,
                                        self.p.work / "pins" / "registration")
        self.assertIn("RFC8785_JCS: the toolkit's bytes do not give", str(e.exception.code))

    def test_a_pin_list_from_a_toolkit_other_than_the_pinned_one(self):
        self.toolkit_documents()
        (self.p.f.dir / "toolkit" / "dist" / "index.js").write_bytes(b"export const other = 1;" + bytes([10]))
        code, out = self.run_pins()
        self.assertEqual(code, 1, out)
        self.assertIn("the toolkit's dist/ hashes to", out)
        self.assertFalse((self.p.work / "pins" / "pin-list.json").exists())

    def test_cited_folders_are_not_listed_as_uncovered(self):
        self.toolkit_documents()
        self.assertIn(g.TEXT_CID, [x["cid"] for x in self.pins()["evidence"]["items"]])   # T-ENT-1 cites it
        folders = self.p.f.dir / "files-build" / "folders.json"
        cm.write_json(folders, {"text": {"cid": g.TEXT_CID, "commit": "c0" * 20, "path": "text"}})
        self.assertNotIn(g.TEXT_CID, [x["cid"] for x in self.pins()["evidence"]["items"]])   # a folder of the release
        folders.unlink()
        (self.p.f.dir / "S" / "museum-b3-chain").mkdir(parents=True)
        cm.write_json(self.p.f.dir / "S" / "museum-b3-chain" / "pinned.json", {"folder:" + g.TEXT_CID: "pinned"})
        self.assertNotIn(g.TEXT_CID, [x["cid"] for x in self.pins()["evidence"]["items"]])   # a folder pinned before

    def test_the_payloads_are_the_plan_s(self):
        import pins_mainnet as pins
        items = pins.payload_items(self.build, self.recs, self.plan, set())
        self.assertEqual([x["local_id"] for x in items], [r["local_id"] for r in self.recs])
        p = self.build / self.recs[0]["payload"]
        p.write_bytes(p.read_bytes() + b" ")   # changed after the plan
        with self.assertRaises(SystemExit) as e:
            pins.payload_items(self.build, self.recs, self.plan, set())
        self.assertIn(f"{self.recs[0]['local_id']}: the payload is not the one plan.json names", str(e.exception.code))


class RehearsalStop(unittest.TestCase):
    """The rehearsal ends the publisher and Anvil, and waits for them, before it reads the files they write."""

    def test_a_process_is_waited_for_after_a_kill(self):
        import rehearse_fork as rf
        proc = mock.Mock()
        proc.poll.return_value = None
        proc.wait.side_effect = [subprocess.TimeoutExpired("publisher", 20), 0]
        rf.stop_process(proc)
        proc.terminate.assert_called_once()
        proc.kill.assert_called_once()
        self.assertEqual(proc.wait.call_count, 2)

    def test_a_running_process_has_ended_on_return(self):
        import rehearse_fork as rf
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(proc.kill)
        rf.stop_process(proc, wait=10)
        self.assertIsNotNone(proc.poll())
        ended = mock.Mock()
        ended.poll.return_value = 0
        rf.stop_process(ended)
        rf.stop_process(None)
        ended.terminate.assert_not_called()


class LeakCheck(unittest.TestCase):
    def test_url_secrets(self):
        import rehearse_fork as rf
        self.assertEqual(rf.url_secrets("https://eth.example.org"), [])
        s = rf.url_secrets("https://user:pw-1234567@eth.example.org/v2/KEY0123456789?apikey=QUERYKEY99&x=1")
        for part in ("KEY0123456789", "QUERYKEY99", "pw-1234567"):
            self.assertIn(part, s)
        self.assertNotIn("v2", s)


class RehearsalWork(unittest.TestCase):
    """rehearse_fork.py empties only an output folder of its own that an earlier rehearsal made."""

    def setUp(self):
        import rehearse_fork as rf
        self.rf = rf
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.cfg = self.dir / "rehearsal.json"
        self.cfg.write_text("{}", encoding="utf8")
        (self.dir / "inputs" / "toolkit").mkdir(parents=True)

    def reset(self, work: str) -> pathlib.Path:
        return self.rf.reset_work(self.cfg, {"work": work, "toolkit": "inputs/toolkit"})

    def test_the_config_s_folder_or_one_that_holds_an_input(self):
        for work in (".", "inputs"):
            with self.assertRaises(SystemExit) as e:
                self.reset(work)
            self.assertIn("name a folder of its own", str(e.exception.code))
        self.assertTrue(self.cfg.is_file())
        self.assertTrue((self.dir / "inputs" / "toolkit").is_dir())

    def test_a_folder_no_rehearsal_made(self):
        other = self.dir / "out"
        other.mkdir()
        (other / "keep.txt").write_text("kept", encoding="utf8")
        with self.assertRaises(SystemExit) as e:
            self.reset("out")
        self.assertIn("has no .rehearsal-work file", str(e.exception.code))
        self.assertEqual((other / "keep.txt").read_text(encoding="utf8"), "kept")

    def test_a_folder_an_earlier_rehearsal_made_is_emptied(self):
        work = self.reset("out")
        (work / "logs" / "old.log").write_text("old", encoding="utf8")
        self.assertEqual(self.reset("out"), work)
        self.assertEqual(sorted(p.name for p in work.iterdir()), [".rehearsal-work", "logs"])
        self.assertEqual(list((work / "logs").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
