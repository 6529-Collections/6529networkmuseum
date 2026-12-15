"""Tests for publish_next.py's checks before the password and before each signature, and for pins_next.py's file
checks, on test_next_gates.py's fixture: release 1 of a stand-in registry and release 2 built and planned from a
later commit with build_next.py and plan_next.py. The chain is a stand-in that answers the registry's read calls
from a small state; nothing reads a real chain, opens a keystore or signs.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

from eth_abi import decode, encode

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as cm  # noqa: E402
import pins_next as pin  # noqa: E402
import plan_next as pn  # noqa: E402
import publish_next as px  # noqa: E402
import test_mainnet_callsites as tc  # noqa: E402
import test_next_gates as tn  # noqa: E402
import unixfs  # noqa: E402
from build_next import NextConfig  # noqa: E402

RUNTIME = b"stand-in registry runtime"


def flip(data: str) -> str:
    """Call data with one hex digit after the selector changed."""
    return data[:10] + ("1" if data[10] != "1" else "2") + data[11:]


class Unlocked(Exception):
    """Raised where the run would ask for the password: every check before the key passed."""


class RegistryChain(tc.StubRpc):
    """Release 1 sealed on the stand-in registry, release 2 not opened, and each subject of the plan at its expected
    prior version. Each test changes the one field it is about."""

    def __init__(self, cfg: NextConfig, plan: dict):
        super().__init__(cfg.owner)
        self.reg = cfg.registry.lower()
        self.codes[self.reg] = RUNTIME
        self.reg_owner, self.frozen = cfg.owner, 0
        self.publishers = {cfg.publisher.lower()}
        self.schemas = sorted({r["schemaId"] for r in plan["records"]})
        self.types = sorted({cm.hx(cm.k256(r["recordType"].encode())) for r in plan["records"]})
        self.canons = [cm.hx(cm.JCS_ID)]
        self.releases = {p["release"]: {"sealed": True, "digest": p["manifestDigest"], "label": p["label"],
                                        "count": p["recordCount"]} for p in plan["previous"]}
        self.open_id = 0
        self.seq = plan["firstSequence"] - 1
        self.subjects = {r["subjectId"]: (r["expectedVersion"], r["priorDigest"]) for r in plan["records"]}
        self.gas = 300_000
        self.estimates = []

    def call(self, to: str, data: str, frm: str | None = None, block="latest") -> bytes:
        s, arg = data[:10], bytes.fromhex(data[10:])

        def is_(sig: str) -> bool:
            return s == cm.hx(cm.sel(sig))
        if to.lower() != self.reg:
            return super().call(to, data, frm, block)
        if is_("owner()"):
            return encode(["address"], [self.reg_owner])
        if is_("frozen()"):
            return encode(["uint256"], [self.frozen])
        if is_("isPublisher(address)"):
            return encode(["bool"], [decode(["address"], arg)[0].lower() in self.publishers])
        for name, items in (("schema", self.schemas), ("recordType", self.types), ("canonicalization", self.canons)):
            if is_(f"{name}Count()"):
                return encode(["uint256"], [len(items)])
            if is_(f"{name}At(uint256)"):
                return encode(["bytes32"], [bytes.fromhex(items[decode(["uint256"], arg)[0]][2:])])
        if is_("releaseCount()"):
            return encode(["uint256"], [len(self.releases)])
        if is_("openReleaseId()"):
            return encode(["uint256"], [self.open_id])
        if is_("sequenceCount()"):
            return encode(["uint256"], [self.seq])
        if is_("getRelease(uint32)"):
            i = decode(["uint32"], arg)[0]
            r = self.releases[i]
            z = b"\x00" * 32
            return encode([cm.RELEASE_T], [(i, r["sealed"], 0, 0, 0, r["count"], "0x" + "00" * 20, "0x" + "00" * 20,
                                            b"", (1, bytes.fromhex(r["digest"][2:]), z), b"", z, b"\x00" * 20,
                                            r["label"])])
        if is_("latest(bytes32)"):
            subj = "0x" + decode(["bytes32"], arg)[0].hex()
            if subj not in self.subjects:
                raise cm.RpcError("eth_call", {"message": "reverted",
                                               "data": cm.hx(cm.k256(b"UnknownSubject(bytes32)")[:4]) + subj[2:]})
            v, d = self.subjects[subj]
            z = b"\x00" * 32
            return encode([px.VERSION_T], [(v, 0, 0, z, (1, bytes.fromhex(d[2:]), z), 0, 0, "0x" + "00" * 20,
                                            False, 0, b"", z, "")])
        raise AssertionError(f"the stand-in registry has no answer for {s}")

    def estimate(self, frm: str, to: str, data: str, block="latest") -> int:
        self.estimates.append(data[:10])
        return self.gas

    def balance(self, addr: str, block="latest") -> int:
        return 10 ** 18


class PlannedRelease:
    """test_next_gates.py's fixture with release 2 built (one subject changed) and planned."""

    def __init__(self):
        self.x = tn.NextFixture()
        code, out = self.x.build(tn.changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        assert code == 0, out
        code, out = self.plan()
        assert code == 0, out
        self.work = self.x.f.dir / "work2"
        self.plan_path = self.work / "plan" / "plan.json"
        self.good = self.plan_path.read_bytes()

    def plan(self) -> tuple[int, str]:
        real = subprocess.run

        def run(cmd, *a, **k):   # the toolkit's token index: an empty map
            if cmd[0] == "node":
                pathlib.Path(cmd[-1]).write_text("{}", encoding="utf8")
                return subprocess.CompletedProcess(cmd, 0, "tokens: stand-in", "")
            return real(cmd, *a, **k)
        with mock.patch.object(pn.subprocess, "run", run):
            return self.x.run(["plan_next.py", "--config", str(self.x.next_path)], pn.main)

    def cfg(self) -> NextConfig:
        return NextConfig(str(self.x.next_path))

    def planned(self) -> dict:
        return json.loads(self.plan_path.read_bytes())

    def change_plan(self, **change):
        p = self.planned()
        p.update(change)
        self.plan_path.write_bytes(json.dumps(p, indent=1).encode())

    def restore(self):
        self.plan_path.write_bytes(self.good)
        self.x.write_next()
        log = self.work / "logs" / "receipts.jsonl"
        if log.exists():
            log.unlink()

    def close(self):
        self.x.close()


class NextPublish(unittest.TestCase):
    """Every stop before the password, and the gas cap before each signature. In each case the password is not read
    and nothing is signed."""

    @classmethod
    def setUpClass(cls):
        cls.p = PlannedRelease()

    @classmethod
    def tearDownClass(cls):
        cls.p.close()

    def setUp(self):
        self.p.restore()
        self.sha = hashlib.sha256(self.p.plan_path.read_bytes()).hexdigest()
        self.unlock = mock.Mock(side_effect=Unlocked)
        self.send = mock.Mock(side_effect=AssertionError("signed"))
        for target, value in (("unlock", self.unlock), ("send", self.send), ("wait_funds", lambda s, st: None)):
            patcher = mock.patch.object(px.NextRun, target, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def tearDown(self):
        self.p.restore()

    def chain(self) -> RegistryChain:
        return RegistryChain(self.p.cfg(), self.p.planned())

    def runner(self, chain: RegistryChain) -> px.NextRun:
        run = px.NextRun(self.p.cfg(), chain)
        run.cfg.runtime_hash = cm.hx(cm.k256(RUNTIME))   # the fixture's next.json names a stand-in hash
        return run

    def run_with(self, chain: RegistryChain | None = None, sha: str | None = "good", **cfg_change):
        chain = chain or self.chain()
        run = self.runner(chain)
        for k, v in cfg_change.items():
            setattr(run.cfg, k, v)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            run.run(pathlib.Path("unused-keystore"), False, plan_sha256=self.sha if sha == "good" else sha)
        return out.getvalue()

    def stops(self, expect: str, chain: RegistryChain | None = None, **kw):
        with self.assertRaises(SystemExit) as e:
            self.run_with(chain, **kw)
        self.assertIn(expect, str(e.exception.code))
        self.unlock.assert_not_called()
        self.send.assert_not_called()

    def stops_at_init(self, expect: str):
        with self.assertRaises(SystemExit) as e:
            self.runner(self.chain())
        self.assertIn(expect, str(e.exception.code))

    # --- reaching the password
    def test_a_good_run_reaches_the_password(self):
        with self.assertRaises(Unlocked):
            self.run_with()
        self.send.assert_not_called()

    def test_on_an_anvil_fork_the_plan_sha_is_optional(self):
        c = self.chain()
        c.anvil = True
        with self.assertRaises(Unlocked):
            self.run_with(c, sha=None)

    # --- the plan
    def test_no_plan_sha_on_mainnet(self):
        self.stops("pass --plan-sha256", sha=None)

    def test_another_plan_sha(self):
        self.stops("not " + "ab" * 32 + " (--plan-sha256)", sha="AB" * 32)

    def test_plan_and_next_name_another_publisher(self):
        self.p.x.write_next(publisher="0x" + "44" * 20)
        self.stops_at_init("plan.json and next.json name another release, registry, owner, publisher or chain")

    def test_a_batch_that_does_not_encode_its_records(self):
        p = self.p.planned()
        p["batches"][0]["data"] = flip(p["batches"][0]["data"])
        self.p.plan_path.write_bytes(json.dumps(p).encode())
        self.stops_at_init("its records do not encode to plan.json's call data")

    def test_an_open_release_call_that_is_not_the_files(self):
        p = self.p.planned()
        p["openRelease"] = flip(p["openRelease"])
        self.p.plan_path.write_bytes(json.dumps(p).encode())
        self.stops_at_init("plan.json's openRelease does not encode")

    def test_a_label_that_is_not_the_release_s(self):
        self.p.change_plan(label="6529 Network Museum catalog, release 9")
        self.stops_at_init("plan.json's label, manifest CID, manifest digest or file index CID is not the files'")

    def test_a_seal_with_another_count(self):
        self.p.change_plan(seal=pn.seal_data(2, 9))
        self.stops_at_init("plan.json's seal is not sealRelease of this release and its record count")

    def test_previous_releases_that_are_not_1_to_n_minus_1(self):
        self.p.change_plan(previous=[])
        self.stops_at_init("plan.json names releases [] before release 2, not 1 to 1")

    # --- the chain and the registry
    def test_an_endpoint_on_another_chain(self):
        c = self.chain()
        c.chain = 5
        self.stops("the endpoint serves chain 5, not 1", c)

    def test_a_chain_other_than_mainnet_that_is_not_anvil(self):
        c = self.chain()
        c.chain = 5
        self.stops("chain 5: the registry is on Ethereum mainnet", c, chain_id=5)

    def test_a_registry_without_the_approved_code(self):
        c = self.chain()
        c.codes[c.reg] = b"other code"
        self.stops("does not hold the approved runtime code", c)

    def test_another_owner(self):
        c = self.chain()
        c.reg_owner = "0x" + "55" * 20
        self.stops("the registry's owner is not", c)

    def test_a_frozen_registry(self):
        c = self.chain()
        c.frozen = 1
        self.stops("the registry is frozen", c)

    def test_a_key_that_is_not_a_publisher(self):
        c = self.chain()
        c.publishers = set()
        self.stops("is not an authorized publisher", c)

    def test_a_missing_registration(self):
        c = self.chain()
        c.schemas = []
        self.stops("the registry lacks registrations the release needs", c)

    def test_another_release_count(self):
        c = self.chain()
        c.releases = {}
        self.stops("the registry holds 0 releases; this is release 2", c)

    def test_release_1_not_sealed(self):
        c = self.chain()
        c.releases[1]["sealed"] = False
        self.stops("release 1 on the registry is not sealed with the manifest, label and record count", c)

    def test_release_1_with_another_manifest_label_or_count(self):
        for field, value in (("digest", "0x" + "99" * 32), ("label", "another"), ("count", 7)):
            with self.subTest(field=field):
                c = self.chain()
                c.releases[1][field] = value
                self.stops("release 1 on the registry is not sealed with the manifest, label and record count", c)

    def test_another_release_open(self):
        c = self.chain()
        c.releases[2] = {"sealed": False, "digest": self.p.planned()["manifestDigest"], "label": "x", "count": 0}
        c.open_id = 3
        self.stops("release 3 is open, not 2", c)

    def test_release_2_open_with_another_manifest(self):
        c = self.chain()
        c.releases[2] = {"sealed": False, "digest": "0x" + "77" * 32, "label": self.p.planned()["label"], "count": 0}
        c.open_id = 2
        self.stops("release 2 on the registry has another manifest or label than plan.json", c)

    def test_release_2_already_sealed_asks_no_password(self):
        plan = self.p.planned()
        c = self.chain()
        c.releases[2] = {"sealed": True, "digest": plan["manifestDigest"], "label": plan["label"],
                         "count": plan["recordCount"]}
        for r in plan["records"]:
            c.subjects[r["subjectId"]] = (r["version"], r["digest"])
        c.seq += plan["recordCount"]
        out = self.run_with(c)
        self.assertIn("release 2 is already sealed; nothing to send", out)
        self.unlock.assert_not_called()
        self.send.assert_not_called()

    def test_a_sequence_gap(self):
        c = self.chain()
        c.seq += 1
        self.stops("the registry's sequence count is", c)

    def test_a_subject_at_an_unexpected_version(self):
        c = self.chain()
        subj = next(iter(c.subjects))
        c.subjects[subj] = (5, "0x" + "66" * 32)
        self.stops("is at (5, '0x" + "66" * 32 + "') on the registry", c)

    def test_records_on_the_registry_while_the_release_is_not_open(self):
        plan = self.p.planned()
        c = self.chain()
        r = plan["records"][0]
        c.subjects[r["subjectId"]] = (r["version"], r["digest"])
        self.stops("records of this release are on the registry, but the release is not open", c)

    # --- gas
    def test_an_open_release_estimate_over_the_cap(self):
        c = self.chain()
        c.gas = cm.TX_GAS_CAP + 1
        self.stops("openRelease: the estimate", c)

    def test_a_publish_estimate_over_the_cap_is_not_signed(self):
        plan = self.p.planned()
        c = self.chain()
        c.releases[2] = {"sealed": False, "digest": plan["manifestDigest"], "label": plan["label"], "count": 0}
        c.open_id = 2
        c.gas = cm.TX_GAS_CAP + 1
        self.unlock.side_effect = None   # past the password: the cap must stop the batch before it is signed
        with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
            self.runner(c).run(pathlib.Path("unused-keystore"), False, plan_sha256=self.sha)
        self.assertIn("publish 1 of 1: the estimate", str(e.exception.code))
        self.send.assert_not_called()

    def test_remaining_work_over_max_total_gas(self):
        cfg = self.p.cfg()
        cfg.raw["maxTotalGas"] = 1000
        c = self.chain()
        run = px.NextRun(cfg, c)
        run.cfg.runtime_hash = cm.hx(cm.k256(RUNTIME))
        with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
            run.run(pathlib.Path("unused-keystore"), False, plan_sha256=self.sha)
        self.assertIn("over next.json's maxTotalGas 1000", str(e.exception.code))
        self.unlock.assert_not_called()

    def test_the_gas_limit_is_never_cut_to_the_cap(self):
        run = self.runner(self.chain())
        self.assertEqual(run.gas_for("x", cm.TX_GAS_CAP - 10, 1000), cm.TX_GAS_CAP)
        with self.assertRaises(SystemExit):
            run.gas_for("x", cm.TX_GAS_CAP + 1, 0)

    def test_preflight_with_another_plan_sha(self):
        with self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()):
            px.preflight(self.runner(self.chain()), "cd" * 32)
        self.assertIn("(--plan-sha256)", str(e.exception.code))


class PinsNext(unittest.TestCase):
    """pins_next.py: a new file must be the index entry's bytes, a carried file must keep its earlier size and
    SHA-256, and mfs.tsv lists every entry as path<TAB>CID in path order."""

    def setUp(self):
        self.p = PlannedRelease()
        self.idx2 = self.p.work / "build" / "file-index.local.json"
        self.idx1 = self.p.x.f.dir / "work" / "build" / "file-index.local.json"
        self.new_b, self.old_b = b"new file\n", b"carried file\n"
        self.write_index(self.idx1, {"carried.md": self.old_b})
        self.write_index(self.idx2, {"carried.md": self.old_b, "new.md": self.new_b})
        code, out = self.p.plan()   # plan.json's rootCid follows the new index
        self.assertEqual(code, 0, out)

    def tearDown(self):
        self.p.close()

    @staticmethod
    def entry(b: bytes) -> dict:
        return {"cid": unixfs.cid_text(unixfs.file_node(b)[0]), "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}

    def write_index(self, path: pathlib.Path, files: dict):
        doc = json.loads(path.read_bytes())
        doc["files"] = {k: self.entry(v) for k, v in files.items()}
        path.write_bytes(json.dumps(doc).encode())

    def pins(self, new_bytes: bytes) -> tuple[int, str]:
        with mock.patch.object(pin, "file_bytes", lambda cfg, paths: {p: new_bytes for p in paths}):
            return self.p.x.run(["pins_next.py", "--config", str(self.p.x.next_path)], pin.main)

    def test_a_good_list_and_its_mfs_listing(self):
        code, out = self.pins(self.new_b)
        self.assertEqual(code, 0, out)
        pl = cm.load_json(self.p.work / "pins" / "pin-list.json")
        self.assertEqual([f["path"] for f in pl["files"]["items"]], ["new.md"])
        self.assertIn("0 paths with a new CID, 1 added, 0 removed", out)
        rows = (self.p.work / "pins" / "mfs.tsv").read_bytes().decode().splitlines()
        paths = [r.split("\t")[0] for r in rows]
        self.assertEqual(paths, sorted(paths))
        self.assertTrue(all(len(r.split("\t")) == 2 for r in rows))
        self.assertEqual(sum(p.startswith("files/") for p in paths), 2)
        self.assertIn("manifest.json", paths)
        self.assertIn("file-index.json", paths)
        self.assertEqual(sum(p.startswith("records/") and p.endswith(".json") for p in paths),
                         pl["payloads"]["count"])

    def test_a_new_file_whose_bytes_are_not_the_index_entry_s(self):
        code, out = self.pins(b"other bytes\n")
        self.assertEqual(code, 1, out)
        self.assertIn("new.md: the bytes are not the index entry's", out)

    def test_a_carried_file_with_another_size_or_sha256(self):
        doc = json.loads(self.idx1.read_bytes())
        doc["files"]["carried.md"]["sha256"] = "00" * 32
        self.idx1.write_bytes(json.dumps(doc).encode())
        code, out = self.pins(self.new_b)
        self.assertEqual(code, 1, out)
        self.assertIn("carried.md: an earlier index gives its CID", out)


class LocalGateway(unittest.TestCase):
    """publish_next.py verify --local-gateway: verify runs only once the gateway says it listens, and node ends
    however the start goes."""

    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix="local-gateway-"))
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        (self.d / "files.json").write_text("{}", encoding="utf8")
        self.cfg = types.SimpleNamespace(chain_id=1, rpc="http://127.0.0.1:1", registry="0x" + "11" * 20,
                                         files_build=self.d, toolkit=self.d / "toolkit", work=self.d / "work",
                                         museum_repo=None)
        self.gw = mock.Mock()
        self.run = mock.Mock(side_effect=AssertionError("verify ran"))
        patcher = mock.patch.object(px, "toolkit_check", lambda cfg: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def verify(self):
        # the port check finds the port free whatever this host runs: no test here starts a gateway
        so = mock.MagicMock()
        so.__enter__.return_value.connect_ex.return_value = 111
        with mock.patch.object(px.socket, "socket", return_value=so) as sock, \
                mock.patch.object(px.subprocess, "Popen", return_value=self.gw), \
                mock.patch.object(px.subprocess, "run", self.run), contextlib.redirect_stdout(io.StringIO()):
            try:
                return px.verify(self.cfg, None, True, None, 2, False, "123")
            finally:
                sock.assert_called_once_with()

    def test_the_port_check_reads_no_host_port(self):
        self.gw.stdout.readline.return_value = ""
        self.gw.poll.return_value = 1
        with mock.patch.object(px.socket.socket, "connect_ex", side_effect=AssertionError("a host port was read")), \
                self.assertRaises(SystemExit):
            self.verify()

    def test_a_gateway_that_does_not_start(self):
        self.gw.stdout.readline.return_value = ""
        self.gw.poll.return_value = 1
        with self.assertRaises(SystemExit) as e:
            self.verify()
        self.assertIn("the local gateway did not start (exit 1)", str(e.exception.code))
        self.run.assert_not_called()
        self.gw.terminate.assert_called_once()

    def test_a_ctrl_c_while_it_starts(self):
        self.gw.stdout.readline.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self.verify()
        self.run.assert_not_called()
        self.gw.terminate.assert_called_once()

    def test_a_gateway_that_starts(self):
        self.gw.stdout.readline.return_value = "gateway on http://127.0.0.1:8598: 3 CIDs\n"
        self.gw.poll.return_value = None
        self.run.side_effect = None
        self.run.return_value = subprocess.CompletedProcess([], 0, "verified", "")
        self.assertEqual(self.verify(), 0)
        self.assertEqual(self.run.call_args.kwargs["env"]["IPFS_GATEWAYS"], "http://127.0.0.1:8598")
        self.gw.terminate.assert_called_once()


if __name__ == "__main__":
    unittest.main()
