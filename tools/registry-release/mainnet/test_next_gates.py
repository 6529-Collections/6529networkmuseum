"""Tests for build_next.py's comparison and gates and for plan_next.py's publish records, on small synthetic inputs.
Release 1 is built with build_mainnet.py on test_mainnet_gates.py's fixture (a stand-in toolkit and a small Museum
repository); the catalog at a later commit is built the same way, and build_next.py compares the two. Nothing reads
a chain.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_mainnet as bm  # noqa: E402
import build_next as bn  # noqa: E402
import copy_builder as cb  # noqa: E402
import common as cm  # noqa: E402
import plan_next as pn  # noqa: E402
import test_mainnet_gates as tg  # noqa: E402

T1 = "2026-12-01T10:00:00Z"     # the commit release 1 was built from
T2 = "2026-12-14T12:00:00Z"     # the commit of the later catalog
STAMP = f"ext.{bn.NS}.commit"


def commit_at(repo: pathlib.Path, when: str, name: str) -> str:
    """A new commit in the test repository with this committer time."""
    (repo / "notes" / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / "notes" / name).write_bytes(name.encode() + b"\n")
    env = {**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
    git = ["git", "-C", str(repo), "-c", "user.name=test", "-c", "user.email=test@example.invalid",
           "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
    subprocess.run(git + ["add", "-A"], check=True, env=env)
    subprocess.run(git + ["commit", "-q", "-m", name], check=True, env=env)
    return tg.git(repo, "rev-parse", "HEAD")


def stamped(lid: str, commit: str, when: str, name: str | None = None) -> dict:
    """An entity the builder dated at a commit: effective_at is the commit's time, and ext names the commit."""
    p = tg.entity(lid, [], ext={bn.NS: {"commit": commit}})
    p["effective_at"] = when
    if name:
        p["body"]["name"]["en"] = name
    return p


class NextFixture:
    """Release 1 of the test registry built and planned in work/, and a second commit for the later catalog."""

    def __init__(self):
        self.f = tg.Fixture()
        repo = self.f.dir / "museum"
        self.c1 = commit_at(repo, T1, "one")
        self.c2 = commit_at(repo, T2, "two")
        self.subjects1 = {
            "declaration": tg.base_subjects()["declaration"],
            "T-ENT-1": (tg.entity("T-ENT-1", []), "PRV_ENTITY T-ENT-1"),
            "T-ENT-2": (stamped("T-ENT-2", self.c1, T1), "PRV_ENTITY T-ENT-2"),
        }
        self.state(self.subjects1, [self.c1])
        code, out = self.f.build()
        assert code == 0, out
        self.reg = f"eip155:1:{'0x' + '33' * 20}"
        work = self.f.dir / "work"
        recs = cm.load_json(work / "build" / "records.json")
        rows = [{"local_id": r["local_id"], "subject_id": r["subjectId"], "version": r["version"],
                 "digest": r["contentHash"]} for r in recs["records"]]
        mb = tg.jcs({"kind": "6529-provenance release manifest v1", "records": rows})
        (work / "plan").mkdir()
        (work / "plan" / "manifest.json").write_bytes(mb)
        cm.write_json(work / "plan" / "plan.json", {"release": 1, "registry": self.reg, "recordCount": len(rows),
                                                    "manifestDigest": cm.hx(cm.k256(mb)), "label": "release 1"})
        self.r1 = {r["local_id"]: r for r in recs["records"]}
        self.next_path = self.f.dir / "next.json"
        self.reasons_path = self.f.dir / "reasons.json"
        self.write_next()

    def state(self, subjects: dict, commits: list[str]):
        self.f.write_state(subjects)
        s = cm.load_json(self.f.dir / "state.json")
        s["releaseBuilds"] = [{"id": i, "commit": c} for i, c in enumerate(commits, 1)]
        s["overview"]["releaseCount"] = len(commits)
        cm.write_json(self.f.dir / "state.json", s)
        (self.f.dir / "index.json").write_bytes(json.dumps({"catalog": f"6529NM-PUBCAT-{commits[-1]}",
                                                            "files": {}}).encode())

    def write_next(self, **change):
        cm.write_json(self.next_path, {**self.f.raw, "work": "work2", "release": 2, "previous": ["work"],
                                       "reasons": "reasons.json", **change}, indent=2)

    def catalog(self, subjects: dict) -> tuple[int, str]:
        """The catalog at the second commit, as version 1 of every subject, in work2/catalog/build."""
        self.state(subjects, [self.c1, self.c2])
        self.f.write_config(work="work2/catalog")
        try:
            return self.f.build()
        finally:
            self.f.write_config()

    def build(self, subjects: dict, reasons: dict | None = None) -> tuple[int, str]:
        code, out = self.catalog(subjects)
        assert code == 0, out
        cm.write_json(self.reasons_path, reasons or {})
        return self.run(["build_next.py", "--config", str(self.next_path), "--skip-catalog"], bn.main)

    def run(self, argv: list[str], fn) -> tuple[int, str]:
        out = io.StringIO()
        with mock.patch.object(bm, "RESTATED_COMMIT", self.f.museum_commit), \
                mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
            try:
                fn()
                return 0, out.getvalue()
            except SystemExit as e:
                return (1 if e.code else 0), out.getvalue() + str(e.code)

    def built(self) -> dict:
        return cm.load_json(self.f.dir / "work2" / "build" / "records.json")

    def payload(self, lid: str) -> dict:
        return json.loads((self.f.dir / "work2" / "build" / "payloads" / f"{lid}.json").read_bytes())

    def failed(self) -> dict:
        return cm.load_json(self.f.dir / "work2" / "build-gates.failed.json")

    def close(self):
        self.f.close()


def changed(fx: NextFixture, **names) -> dict:
    s = copy.deepcopy(fx.subjects1)
    for lid, name in names.items():
        p, label = s[lid]
        p["body"]["name"]["en"] = name
    return s


FIX = "Fixes the entity's name."


class NextBuild(unittest.TestCase):
    def setUp(self):
        self.x = NextFixture()

    def tearDown(self):
        self.x.close()

    def test_correction_pins_the_current_version(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "correction", "summary": FIX}})
        self.assertEqual(code, 0, out)
        recs = self.x.built()
        self.assertEqual([r["local_id"] for r in recs["records"]], ["T-ENT-1"])
        r, r1 = recs["records"][0], self.x.r1["T-ENT-1"]
        self.assertEqual((r["version"], r["priorVersion"], r["priorDigest"]), (2, 1, r1["contentHash"].lower()))
        self.assertEqual(recs["release"], 2)
        self.assertEqual(recs["museumCommit"], self.x.c2)
        rev = self.x.payload("T-ENT-1")["revision"]
        self.assertEqual(rev, {"reason": "correction", "summary": FIX,
                               "corrects": {"digest": "keccak256:" + r1["contentHash"].lower(), "registry": self.x.reg,
                                            "subject": r1["subjectId"].lower(), "version": 1}})
        self.assertEqual(r["contentHash"], cm.hx(cm.k256(
            (self.x.f.dir / "work2" / "build" / "payloads" / "T-ENT-1.json").read_bytes())))

    def test_update_carries_no_pin(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names the entity."}})
        self.assertEqual(code, 0, out)
        self.assertEqual(self.x.payload("T-ENT-1")["revision"], {"reason": "update", "summary": "Names the entity."})

    def test_the_same_catalog_releases_nothing(self):
        code, out = self.x.build(copy.deepcopy(self.x.subjects1))
        self.assertEqual(code, 1, out)
        self.assertIn("there is nothing to release", out)

    def test_the_commit_stamp_alone_is_no_change(self):
        s = copy.deepcopy(self.x.subjects1)
        s["T-ENT-2"] = (stamped("T-ENT-2", self.x.c2, T2), "PRV_ENTITY T-ENT-2")
        code, out = self.x.build(s)
        self.assertEqual(code, 1, out)
        self.assertIn("there is nothing to release", out)
        self.assertEqual(self.x.failed()["stampOnlyFields"], {"effective_at": 1, STAMP: 1})

    def test_a_stamp_with_another_change_is_a_new_version(self):
        s = copy.deepcopy(self.x.subjects1)
        s["T-ENT-2"] = (stamped("T-ENT-2", self.x.c2, T2, name="Entity two"), "PRV_ENTITY T-ENT-2")
        code, out = self.x.build(s, {"T-ENT-2": {"reason": "update", "summary": "Names the entity."}})
        self.assertEqual(code, 0, out)
        p = self.x.payload("T-ENT-2")
        self.assertEqual((p["effective_at"], p["ext"][bn.NS]["commit"]), (T2, self.x.c2))

    def test_a_changed_subject_needs_a_reason(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}))
        self.assertEqual(code, 1, out)
        self.assertIn("T-ENT-1: changed", out)
        self.assertIn("with no entry in --reasons", out)

    def test_a_reason_for_a_subject_that_did_not_change(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names it."},
                                  "T-ENT-2": {"reason": "update", "summary": "Nothing."}})
        self.assertEqual(code, 1, out)
        self.assertIn("--reasons names T-ENT-2, which is not a subject this release changes", out)

    def test_reason_shapes(self):
        for bad in ({"reason": "initial", "summary": "x"}, {"reason": "update", "summary": " "},
                    {"reason": "update", "summary": "x" * 1001}, {"reason": "update", "summary": "x", "corrects": {}},
                    {"reason": "update"}):
            with self.subTest(bad=bad):
                code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}), {"T-ENT-1": bad})
                self.assertEqual(code, 1, out)
                self.assertIn("--reasons T-ENT-1: needs reason update or correction", out)

    def test_reasons_that_are_not_objects(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 [{"T-ENT-1": {"reason": "update", "summary": "Names it."}}])
        self.assertEqual(code, 1, out)
        self.assertIn("needs a JSON object of local_id -> {reason, summary}", out)
        for bad in ("update", ["update", "Names it."], None):
            with self.subTest(bad=bad):
                code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}), {"T-ENT-1": bad})
                self.assertEqual(code, 1, out)
                self.assertIn("--reasons T-ENT-1: needs reason update or correction", out)

    def test_a_summary_that_names_sepolia(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "correction", "summary": "It was on Sepolia."}})
        self.assertEqual(code, 1, out)
        self.assertIn("T-ENT-1: its payload", out)

    def test_a_new_subject_is_version_1(self):
        s = copy.deepcopy(self.x.subjects1)
        s["T-ENT-3"] = (tg.entity("T-ENT-3", []), "PRV_ENTITY T-ENT-3")
        code, out = self.x.build(s)
        self.assertEqual(code, 0, out)
        r = self.x.built()["records"][0]
        self.assertEqual((r["local_id"], r["version"], r["priorVersion"], r["priorDigest"], r["reason"]),
                         ("T-ENT-3", 1, 0, None, "initial"))
        code, out = self.x.build(s, {"T-ENT-3": {"reason": "update", "summary": "New."}})
        self.assertEqual(code, 1, out)
        self.assertIn("a new subject is version 1, reason initial", out)

    def test_an_earlier_date_alone_keeps_the_current_version(self):
        s = copy.deepcopy(self.x.subjects1)
        s["T-ENT-1"][0]["effective_at"] = "2025-06-01T00:00:00Z"
        code, out = self.x.build(s)
        self.assertEqual(code, 1, out)
        self.assertIn("there is nothing to release", out)
        self.assertEqual(self.x.failed()["dateKept"], ["T-ENT-1"])

    def test_an_earlier_date_with_a_change_moves_to_the_commit(self):
        s = changed(self.x, **{"T-ENT-1": "Entity one"})
        s["T-ENT-1"][0]["effective_at"] = "2025-06-01T00:00:00Z"
        code, out = self.x.build(s, {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 0, out)
        self.assertEqual(self.x.payload("T-ENT-1")["effective_at"], T2)
        self.assertEqual(cm.load_json(self.x.f.dir / "work2" / "build" / "changes.json")["T-ENT-1"]
                         ["effectiveAtRaised"], ["2025-06-01T00:00:00Z", T2])

    def test_a_subject_the_catalog_drops(self):
        s = copy.deepcopy(self.x.subjects1)
        del s["T-ENT-2"]
        s = {**s, **{"T-ENT-1": changed(self.x, **{"T-ENT-1": "Entity one"})["T-ENT-1"]}}
        code, out = self.x.build(s, {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 1, out)
        self.assertIn("T-ENT-2: the registry holds it", out)

    def test_a_pin_of_this_registry_outside_corrects(self):
        s = changed(self.x, **{"T-ENT-1": "Entity one"})
        s["T-ENT-1"][0]["evidence"] = [{"class": "C", "label": "Itself", "supports": "context",
                                        "ref": {"digest": "keccak256:0x" + "12" * 32, "registry": self.x.reg,
                                                "subject": "0x" + "34" * 32, "version": 1}}]
        code, out = self.x.build(s, {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 1, out)
        self.assertIn("pins a version of this registry at evidence[0].ref", out)

    def test_a_previous_payload_that_is_not_the_published_one(self):
        p = self.x.f.dir / "work" / "build" / "payloads" / "T-ENT-1.json"
        p.write_bytes(p.read_bytes().replace(b"Entity T-ENT-1", b"Entity T-ENT-X"))
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 1, out)
        self.assertIn("T-ENT-1's payload is not the one its manifest row names", out)

    def test_previous_must_name_every_earlier_release(self):
        self.x.write_next(previous=[])
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 1, out)
        self.assertIn("previous names 0 work folders; release 2 follows 1", out)

    def test_a_stopped_build_keeps_the_last_good_one(self):
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}),
                                 {"T-ENT-1": {"reason": "update", "summary": "Names it."}})
        self.assertEqual(code, 0, out)
        good = (self.x.f.dir / "work2" / "build" / "records.json").read_bytes()
        code, out = self.x.build(changed(self.x, **{"T-ENT-1": "Entity one"}))
        self.assertEqual(code, 1, out)
        self.assertEqual((self.x.f.dir / "work2" / "build" / "records.json").read_bytes(), good)


class PublishRecords(unittest.TestCase):
    """plan_next.py's publish call carries each record's expected prior version."""

    def test_expected_version_is_the_last_field(self):
        from eth_abi import decode
        r = {"subjectId": "0x" + "ab" * 32, "recordType": "PRV_ENTITY", "schemaId": "0x" + "cd" * 32,
             "digest": "0x" + "ef" * 32, "effectiveAt": 1_765_000_000, "cid": "0x01551220" + "aa" * 32,
             "label": "PRV_ENTITY T-ENT-1", "expectedVersion": 1}
        data = pn.publish_data(2, [r, {**r, "subjectId": "0x" + "ac" * 32, "expectedVersion": 0}])
        self.assertEqual(data[:10], "0x" + cm.k256(f"publish(uint32,{cm.RECORD}[])".encode())[:4].hex())
        release, recs = decode(["uint32", cm.RECORD + "[]"], bytes.fromhex(data[10:]))
        self.assertEqual(release, 2)
        self.assertEqual([x[-1] for x in recs], [1, 0])
        self.assertEqual(recs[0][7], "PRV_ENTITY T-ENT-1")

    def test_seal_and_label(self):
        from eth_abi import decode
        d = pn.seal_data(2, 5)
        self.assertEqual(decode(["uint32", "uint32"], bytes.fromhex(d[10:])), (2, 5))
        self.assertEqual(pn.release_label("ab" * 20, 2),
                         "6529 Network Museum catalog 6529NM-PUBCAT-abababa, profile V1.3, release 2")



class CopyBuilder(unittest.TestCase):
    """copy_builder.py takes the scripts from this checkout and only the IPFS cache and src/ from --from, and removes
    a copy that stops partway."""

    def setUp(self):
        self.d = pathlib.Path(tempfile.mkdtemp(prefix="copy-builder-"))
        self.addCleanup(shutil.rmtree, self.d, onexc=lambda fn, p, _e: (os.chmod(p, 0o600), fn(p)))
        a = self.d / "museum-b3r17"
        (a / "ipfs-cache").mkdir(parents=True)
        (a / "ipfs-cache" / "bafy-cached").write_bytes(b"cached")
        (a / "build_r4.py").write_text("# the release 17 code, before the fixes\n", encoding="utf8")
        (a / "src").mkdir()      # not a repository yet: the copy stops at git remote get-url

    def test_the_code_comes_from_this_checkout(self):
        src = self.d / "museum-b3r17" / "src"
        shutil.rmtree(src)
        work = self.d / "work"
        g = ["git", "-C", str(work), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "init", "-q", str(work)], check=True)
        subprocess.run(g + ["commit", "-q", "--allow-empty", "-m", "a commit"], check=True)
        subprocess.run(["git", "clone", "-q", "--bare", str(work), str(src)], check=True)
        subprocess.run(["git", "-C", str(src), "remote", "set-url", "origin", "https://example.org/museum.git"], check=True)
        argv = ["copy_builder.py", "--from", str(self.d / "museum-b3r17"), "--name", "museum-m9"]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()):
            cb.main()
        b, bc = self.d / "museum-m9", self.d / "museum-m9-chain"
        here = HERE.parent / "museum-b3r17"
        self.assertEqual((b / "build_r4.py").read_bytes(), (here / "build_r4.py").read_bytes())
        self.assertIn(b"def amendment_for", (b / "build_r4.py").read_bytes())
        self.assertEqual((b / "ipfs-cache" / "bafy-cached").read_bytes(), b"cached")
        self.assertIn('CHAIN="$HERE/../museum-m9-chain"', (b / "build_r17.sh").read_text(encoding="utf8"))
        self.assertEqual(sorted(x.name for x in bc.iterdir()), sorted(cb.CHAIN_FILES))
        self.assertEqual(subprocess.run(["git", "-C", str(b / "src"), "remote", "get-url", "origin"], capture_output=True,
                                        text=True, check=True).stdout.strip(), "https://example.org/museum.git")

    def test_a_copy_that_stops_partway_is_removed(self):
        argv = ["copy_builder.py", "--from", str(self.d / "museum-b3r17"), "--name", "museum-m9"]
        with mock.patch.object(sys, "argv", argv), self.assertRaises(subprocess.CalledProcessError), \
                mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.d)}):
            cb.main()
        self.assertFalse((self.d / "museum-m9").exists())
        self.assertFalse((self.d / "museum-m9-chain").exists())
        self.assertEqual(sorted(x.name for x in self.d.iterdir()), ["museum-b3r17"])

    def test_no_folder_is_left_when_the_second_cannot_be_made(self):
        argv = ["copy_builder.py", "--from", str(self.d / "museum-b3r17"), "--name", "museum-m9"]
        make = pathlib.Path.mkdir

        def mkdir(p, *a, **k):
            if p.name == "museum-m9-chain":
                raise PermissionError(13, "denied", str(p))
            return make(p, *a, **k)
        with mock.patch.object(sys, "argv", argv), mock.patch.object(pathlib.Path, "mkdir", mkdir), \
                self.assertRaises(PermissionError):
            cb.main()
        self.assertEqual(sorted(x.name for x in self.d.iterdir()), ["museum-b3r17"])

    def test_a_folder_another_run_made_stays(self):
        # another run with the same name makes the first folder between the check and this run's mkdir
        argv = ["copy_builder.py", "--from", str(self.d / "museum-b3r17"), "--name", "museum-m9"]
        make = pathlib.Path.mkdir

        def mkdir(p, *a, **k):
            if p.name == "museum-m9" and not p.exists():
                make(p)
                (p / "theirs.txt").write_text("another run", encoding="utf8")
            return make(p, *a, **k)
        with mock.patch.object(sys, "argv", argv), mock.patch.object(pathlib.Path, "mkdir", mkdir), \
                self.assertRaises(FileExistsError):
            cb.main()
        self.assertTrue((self.d / "museum-m9" / "theirs.txt").is_file())
        self.assertFalse((self.d / "museum-m9-chain").exists())


if __name__ == "__main__":
    unittest.main()
