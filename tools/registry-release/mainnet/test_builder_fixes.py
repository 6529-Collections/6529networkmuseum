"""Tests for the fixes to the release 17 builder (../museum-b3r17/ and ../museum-b3r17-chain/) that later mainnet
releases build with. Each case is one rule of the builder on small synthetic inputs. The builder's modules are
loaded from a stand-in folder with a stub of the toolkit's profile tools and empty earlier document ID lists; nothing
reads a chain, a gateway or the Museum repository.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
"""
from __future__ import annotations

import hashlib
import importlib
import os
import pathlib
import stat
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
BUILDER = HERE.parent / "museum-b3r17"
CHAIN = HERE.parent / "museum-b3r17-chain"
OWN = ("rfc8785", "check", "unixfs", "build_v12", "build_r4", "build_rel17", "sha_check")
B = V = R = None
STAGE: pathlib.Path | None = None


def setUpModule():
    """The builder's modules from a stand-in scratch folder, without disturbing the modules other tests load under
    the same names (unixfs, for one)."""
    global STAGE
    STAGE = pathlib.Path(tempfile.mkdtemp(prefix="builder-fixes-"))
    try:
        load_builder(STAGE / "S")
    except BaseException:
        remove(STAGE)
        raise


def load_builder(s: pathlib.Path):
    global B, V, R
    (s / "b").mkdir(parents=True)
    for f in ("build_r4.py", "build_v12.py", "build_rel17.py", "unixfs.py", "sha_check.py", "aat_terms.json"):
        shutil.copy2(BUILDER / f, s / "b" / f)
    tools = s / "toolkit-0.7.2" / "profile" / "tools"
    tools.mkdir(parents=True)
    (tools / "rfc8785.py").write_text(
        "import json\n\n\ndef dumps(o):\n"
        "    return json.dumps(o, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()\n",
        encoding="utf8")
    (tools / "check.py").write_text("", encoding="utf8")
    for d in ("museum-v12", "museum-r3/build", "museum-b3r16/r4"):
        (s / d).mkdir(parents=True, exist_ok=True)
    (s / "museum-r3" / "build" / "doc-ids.json").write_text("{}", encoding="utf8")
    (s / "museum-b3r16" / "r4" / "doc-ids.json").write_text("{}", encoding="utf8")
    saved_mods = {n: sys.modules.pop(n) for n in OWN if n in sys.modules}
    saved_path = list(sys.path)
    try:
        sys.path.insert(0, str(s / "b"))
        R = importlib.import_module("build_rel17")
        B, V = sys.modules["build_r4"], sys.modules["build_v12"]
    finally:
        for n in OWN:
            sys.modules.pop(n, None)
        sys.modules.update(saved_mods)
        sys.path[:] = saved_path


def remove(path: pathlib.Path):
    """Removes a folder that holds git repositories, whose object files Windows keeps read-only."""
    def writable(fn, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        fn(p)
    shutil.rmtree(path, onexc=writable)


def tearDownModule():
    if STAGE and STAGE.exists():
        remove(STAGE)


SIGNER = "0x1111111111111111111111111111111111111111"
OTHER = "0x2222222222222222222222222222222222222222"


def statement(folder: str, sid: str, sha: str, signature: str) -> dict:
    return {"reference": sid, "message_path": f"{folder}/signed-message.txt", "message_sha256": sha,
            "signer_address": SIGNER, "signature": signature}


class SignedStatementAmendment(unittest.TestCase):
    """Finding 1: the amendment that records a statement is the one whose signed_statement names that statement's
    own bytes, not the first one that shares its statement ID."""

    def setUp(self):
        self.a = {"signed_statement": statement("evidence/s/a", "S-01", "sha256:aa", "0xaa")}
        self.b = {"signed_statement": statement("evidence/s/b", "S-01", "sha256:bb", "0xbb")}
        self.sig_b = {"statement_id": "S-01", "message_sha256": "sha256:bb", "signer_address": SIGNER.upper(),
                      "signature": "0xBB"}

    def test_two_folders_with_the_same_statement_id(self):
        got = B.amendment_for(self.sig_b, "evidence/s/b/signed-message.txt", [self.a, self.b], lambda st: True)
        self.assertIs(got, self.b)

    def test_an_amendment_for_another_folder_only(self):
        self.assertIsNone(B.amendment_for(self.sig_b, "evidence/s/b/signed-message.txt", [self.a], lambda st: True))

    def test_the_same_path_with_another_signature(self):
        b2 = {"signed_statement": dict(self.b["signed_statement"], signature="0xcc")}
        self.assertIsNone(B.amendment_for(self.sig_b, "evidence/s/b/signed-message.txt", [b2], lambda st: True))

    def test_an_amendment_whose_bytes_the_tree_does_not_hold(self):
        self.assertIsNone(B.amendment_for(self.sig_b, "evidence/s/b/signed-message.txt", [self.b], lambda st: False))


class FallbackPayment(unittest.TestCase):
    """Finding 2: a payment no event records yet names the wallet the chain says sent it."""

    def test_a_payment_from_another_wallet(self):
        who, frm, said = B.fallback_transfer(SIGNER, OTHER, "signer.eth", "S-02")
        self.assertEqual(who, OTHER)
        self.assertEqual(frm, OTHER)
        self.assertNotIn(SIGNER, frm)
        self.assertEqual(said, f"signed statement S-02 by {SIGNER} (signer.eth)")

    def test_a_payment_from_the_signer_keeps_the_text(self):
        self.assertEqual(B.fallback_transfer(SIGNER, SIGNER.upper().replace("0X", "0x"), "signer.eth", "S-02"),
                         (SIGNER, f"{SIGNER} (signer.eth)", "the sender's signed statement S-02"))


class VoteTallyManifest(unittest.TestCase):
    """Finding 3: a tally and each API answer it cites must be the bytes the reviewed manifest lists."""

    def setUp(self):
        self.files = {"tallies/d1.json": b'{"votes": 3}', "raw/drop.json": b'{"id": 1}'}
        self.entries = {p: hashlib.sha256(b).hexdigest() for p, b in self.files.items()}

    def test_listed_bytes_pass(self):
        self.assertEqual(B.manifest_mismatches(self.entries, self.files.items()), [])

    def test_a_changed_tally(self):
        items = dict(self.files, **{"tallies/d1.json": b'{"votes": 4}'}).items()
        self.assertEqual(B.manifest_mismatches(self.entries, items), ["tallies/d1.json"])

    def test_a_cited_file_the_manifest_does_not_list(self):
        items = list(self.files.items()) + [("raw/voters.json", b"[]")]
        self.assertEqual(B.manifest_mismatches(self.entries, items), ["raw/voters.json"])


class RetiredRelation(unittest.TestCase):
    """Finding 4: a relation on the Museum's tombstone list is retired even when release 2's payloads, which the
    build starts from, still hold it."""

    def setUp(self):
        self.cur_rows = {"REL-1": {}, "REL-2": {}}
        self.cur = {"REL-1": {"status": "active"}, "REL-2": {"status": "withdrawn"}}

    def test_held_only_by_release_2s_payloads(self):
        D = {"REL-1": {"origin": "release 2", "payload": {"status": "active"}}}
        self.assertTrue(B.retire_applies("REL-1", D, self.cur_rows, self.cur))

    def test_not_in_the_build(self):
        self.assertTrue(B.retire_applies("REL-1", {}, self.cur_rows, self.cur))

    def test_a_relation_the_build_makes(self):
        D = {"REL-1": {"origin": "build", "payload": {"status": "active"}}}
        self.assertFalse(B.retire_applies("REL-1", D, self.cur_rows, self.cur))

    def test_already_withdrawn_or_never_published(self):
        self.assertFalse(B.retire_applies("REL-2", {}, self.cur_rows, self.cur))
        self.assertFalse(B.retire_applies("REL-3", {}, self.cur_rows, self.cur))


def work(medium: str) -> dict:
    return {"subject": {"local_id": "W-1"}, "ext": {"6529networkmuseum": {"profile": {"medium": medium}}}}


class PhotographerRole(unittest.TestCase):
    """Finding 5: a lost photographer role comes back only on a photograph whose artist made it."""

    def test_a_found_photograph(self):
        p = work("Photograph, found; gelatin silver print")
        self.assertEqual(V.work_terms(p), V.PHOTOGRAPHS)
        self.assertFalse(B.keeps_role(V.PHOTOGRAPHERS, V.PHOTOGRAPHS, p))

    def test_the_artists_photograph(self):
        p = work("photograph; archival pigment print")
        self.assertTrue(B.keeps_role(V.PHOTOGRAPHERS, V.PHOTOGRAPHS, p))

    def test_other_roles_are_kept(self):
        self.assertTrue(B.keeps_role(V.AAT + "300025103", V.PHOTOGRAPHS, work("Photograph, found; print")))

    def test_photograph_as_a_whole_word(self):
        self.assertEqual(V.work_terms(work("photographic submission")), V.PHOTOGRAPHS)
        self.assertEqual(V.work_terms(work("photographs; three prints")), V.PHOTOGRAPHS)
        self.assertNotEqual(V.work_terms(work("photography magazine, issue 4")), V.PHOTOGRAPHS)


def payload(lid: str, status: str = "active", superseded_by: str | None = None, supersedes: str | None = None) -> dict:
    p = {"subject": {"local_id": lid}, "status": status, "kind": "document"}
    if superseded_by:
        p["superseded_by"] = {"local_id": superseded_by}
    if supersedes:
        p["ext"] = {R.NS: {"supersedes": supersedes}}
    return p


class KeptRefiled(unittest.TestCase):
    """Finding 6: change 28 keeps the current version only for a text an earlier release re-filed, which its
    successor names in supersedes. A merged agent keeps the build's payload, so its change is published."""

    def setUp(self):
        self.prior = {"DOC-1": {"payload": payload("DOC-1", "superseded", "DOC-2")}, "DOC-2": {"payload": {}},
                      "AG-1": {"payload": payload("AG-1", "superseded", "AG-2")}, "AG-2": {"payload": {}}}
        self.D = {"DOC-2": {"payload": payload("DOC-2", supersedes="DOC-1")}, "AG-2": {"payload": payload("AG-2")}}

    def test_a_refiled_text(self):
        p = payload("DOC-1", "superseded", "DOC-2")
        self.assertTrue(R.kept_as_refiled("DOC-1", p, self.prior["DOC-1"]["payload"], self.D, self.prior, {}))

    def test_a_merged_agent_whose_label_changes(self):
        p = dict(payload("AG-1", "superseded", "AG-2"), label="Agent one, renamed")
        self.assertFalse(R.kept_as_refiled("AG-1", p, self.prior["AG-1"]["payload"], self.D, self.prior, {}))

    def test_a_merged_agent_that_did_not_change(self):
        # Change 28 no longer keeps it, so the build's payload goes to the equality gate. At 82a1f2d0 the 21 agents
        # and 3 sets this applies to equal their current versions there, and none comes out as a new version.
        # The rebuild in the README's fixes section names them.
        p = payload("AG-1", "superseded", "AG-2")
        self.assertFalse(R.kept_as_refiled("AG-1", p, self.prior["AG-1"]["payload"], self.D, self.prior, {}))

    def test_refiled_in_this_release(self):
        p = payload("DOC-1", "superseded", "DOC-2")
        self.assertFalse(R.kept_as_refiled("DOC-1", p, self.prior["DOC-1"]["payload"], self.D, self.prior,
                                           {"DOC-1": "DOC-2"}))


class TitleBasisUris(unittest.TestCase):
    """A title basis URI that names the Museum repository on GitHub must be the IPFS address the build gives that
    file, not skipped."""

    @classmethod
    def setUpClass(cls):
        cls.repo = STAGE / "repo"
        cls.repo.mkdir()
        g = ["git", "-C", str(cls.repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        subprocess.run(g[:3] + ["init", "-q"], check=True)
        (cls.repo / "a.md").write_text("a\n", encoding="utf8")
        subprocess.run(g + ["add", "a.md"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "a"], check=True)
        cls.c1 = subprocess.run(g[:3] + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        (cls.repo / "b.md").write_text("b\n", encoding="utf8")
        subprocess.run(g + ["add", "b.md"], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "b"], check=True)
        cls.c2 = subprocess.run(g[:3] + ["rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()

    def test_at_the_build_commit_and_at_another(self):
        files = {"b.md": {"cid": "bafyB"}, f"at/{self.c1}/a.md": {"cid": "bafyA"}}
        gh = "https://github.com/6529-Collections/6529networkmuseum/blob/"
        self.assertEqual(R.ipfs_of_github(gh + f"{self.c2}/b.md", str(self.repo), self.c2, files, {}), "ipfs://bafyB")
        self.assertEqual(R.ipfs_of_github(gh + f"{self.c1}/a.md", str(self.repo), self.c2, files, {}), "ipfs://bafyA")
        raw = "https://raw.githubusercontent.com/6529-Collections/6529networkmuseum/"
        self.assertEqual(R.ipfs_of_github(raw + f"{self.c2}/b.md", str(self.repo), self.c2, files, {}), "ipfs://bafyB")

    def test_a_file_the_build_did_not_register(self):
        gh = f"https://github.com/6529-Collections/6529networkmuseum/blob/{self.c2}/a.md"
        self.assertIsNone(R.ipfs_of_github(gh, str(self.repo), self.c2, {}, {}))

    def test_a_ref_the_clone_does_not_hold(self):
        gh = "https://github.com/6529-Collections/6529networkmuseum/blob/no-such-branch/a.md"
        self.assertIsNone(R.ipfs_of_github(gh, str(self.repo), self.c2, {"a.md": {"cid": "x"}}, {}))


class CitationHolder(unittest.TestCase):
    """A citation of a path that is gone at its commit takes the bytes of the last commit in that commit's own
    history that held the path, never a commit on another branch."""

    @classmethod
    def setUpClass(cls):
        cls.repo = STAGE / "holder"
        cls.repo.mkdir()
        g = ["git", "-C", str(cls.repo), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        head = lambda: subprocess.run(g[:3] + ["rev-parse", "HEAD"], capture_output=True, text=True,  # noqa: E731
                                      check=True).stdout.strip()

        def commit(msg, add=(), rm=()):
            for f in add:
                (cls.repo / f).write_text(msg + "\n", encoding="utf8")
                subprocess.run(g + ["add", f], check=True)
            for f in rm:
                subprocess.run(g + ["rm", "-q", f], check=True)
            subprocess.run(g + ["commit", "-q", "-m", msg], check=True)
            return head()
        subprocess.run(g[:3] + ["init", "-q", "-b", "main"], check=True)
        cls.c0 = commit("root", add=["r.md"])
        cls.c1 = commit("add y", add=["y.md"])
        cls.c2 = commit("remove y", rm=["y.md"])
        subprocess.run(g + ["checkout", "-q", "-b", "side", cls.c0], check=True)
        cls.side = commit("add x on a side branch", add=["x.md"])
        subprocess.run(g + ["checkout", "-q", "main"], check=True)

    def holder(self, path, rev, history_only):
        repo = str(self.repo)

        class T:
            @staticmethod
            def git(*a):
                return subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout

        def rev_files(r):
            out = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", r], capture_output=True,
                                 text=True, check=True).stdout
            return dict.fromkeys(out.split())
        fake = type("FakeBuild", (), {})()
        fake.t, fake.rev_files = T, rev_files
        return B.Build.holder(fake, path, rev, history_only=history_only)

    def test_a_path_removed_in_the_commits_history(self):
        self.assertEqual(self.holder("y.md", self.c2, True), self.c1)

    def test_a_path_only_on_another_branch(self):
        self.assertIsNone(self.holder("x.md", self.c2, True))
        self.assertEqual(self.holder("x.md", self.c2, False), self.side)


class DeedSignature(unittest.TestCase):
    """The Deed of Gift's signature record: the MUSEUM_NOTES_DIR copy is needed only when the tree has no complete
    signature.json beside the signed bytes."""

    def setUp(self):
        self.msg = "I give these works.\n".encode()
        self.rs = {"signature": "0xAB", "signer_address": SIGNER, "message_sha256": "sha256:" + "0" * 64,
                   "signed_on": "2026-11-29", "lots": ["L1"], "published_verification": "https://example.org/v/1"}

    def test_the_tree_alone(self):
        sig, problems = B.deed_signature(None, self.rs, self.msg)
        self.assertEqual(problems, [])
        self.assertEqual(sig, {"message_sha256": self.rs["message_sha256"], "message_utf8": self.msg.decode(),
                               "signed_on": "2026-11-29", "signature": "0xAB", "signer_address": SIGNER,
                               "published": "https://example.org/v/1", "lots": ["L1"]})

    def test_neither_copy(self):
        with self.assertRaises(SystemExit):
            B.deed_signature(None, None, self.msg)
        with self.assertRaises(SystemExit):
            B.deed_signature(None, dict(self.rs, published_verification=""), self.msg)

    def test_the_notes_copy_with_another_signature(self):
        notes = {"signature": "0xCD", "signer_address": SIGNER, "message_sha256": self.rs["message_sha256"],
                 "message_utf8": self.msg.decode(), "signed_on": "2026-11-29", "lots": ["L1"], "published": "p"}
        sig, problems = B.deed_signature(notes, self.rs, self.msg)
        self.assertEqual(len(problems), 1)
        self.assertEqual(sig["signature"], "0xAB")

    def test_the_notes_copy_alone(self):
        notes = {"signature": "0xCD", "signer_address": SIGNER, "message_sha256": "m", "message_utf8": "x",
                 "signed_on": "d", "lots": ["L1"], "published": "p"}
        self.assertEqual(B.deed_signature(notes, None, self.msg), (notes, []))


class PromotionAfterAStop(unittest.TestCase):
    """A run that stopped between put_in_place's two renames left the last good build only in out.old; the next
    run puts it back before it moves anything, so that the last good build is never deleted."""

    def test_the_last_good_build_comes_back(self):
        d = pathlib.Path(tempfile.mkdtemp(dir=STAGE))
        out, stage = d / "build", d / "build.new"
        (d / "build.old").mkdir()
        (d / "build.old" / "good.json").write_text("{}", encoding="utf8")
        stage.mkdir()
        (stage / "new.json").write_text("{}", encoding="utf8")
        R.put_in_place(stage, out)
        self.assertEqual(sorted(x.name for x in d.iterdir()), ["build"])
        self.assertEqual(sorted(x.name for x in out.iterdir()), ["new.json"])

    def test_the_last_good_build_stays_when_the_stage_cannot_move(self):
        d = pathlib.Path(tempfile.mkdtemp(dir=STAGE))
        out = d / "build"
        (d / "build.old").mkdir()
        (d / "build.old" / "good.json").write_text("{}", encoding="utf8")
        with self.assertRaises(OSError):
            R.put_in_place(d / "build.new", out)        # no stage: its rename fails
        self.assertTrue((out / "good.json").is_file())

    def test_the_same_code_in_build_b3(self):
        def body(s):
            i = s.index("def put_in_place")
            return s[i:s.index("\n\n\n", i)]
        self.assertEqual(body((BUILDER / "build_b3.py").read_text(encoding="utf8")),
                         body((BUILDER / "build_rel17.py").read_text(encoding="utf8")))


def method(path: pathlib.Path, head: str) -> str:
    """The text of the function or method that starts with head, up to the next one at its indent."""
    s = path.read_text(encoding="utf8")
    i = s.index(head)
    indent = head[:len(head) - len(head.lstrip())]
    j = s.find("\n" + indent + "def ", i + len(head))
    return s[i:j if j > 0 else len(s)]


class CallSites(unittest.TestCase):
    """Three fixes live in helpers that the classes above test. These cases check that the builder calls each helper
    where the old rule stood, so that a return to the old call fails here."""

    def test_title_bases_compare_github_uris_through_ipfs_of_github(self):
        s = method(BUILDER / "build_rel17.py", "def main(")
        block = s[s.index('get("title_basis")'):s.index("title_basis[lid] = ")]
        self.assertIn("want = ipfs_of_github(a_, repo, commit, b3_files, b3_folders)", block)
        self.assertIn("diff = [k for k in fs.keys() | fg.keys() if leaf_differs(k)]", block)
        self.assertNotIn('and not (k.endswith(".uri")', block)

    def test_a_gone_path_reads_only_the_cited_commits_history(self):
        s = method(BUILDER / "build_r4.py", "    def ipfs_for(")
        self.assertEqual(s.count("self.holder("), 1)
        self.assertIn("prev = self.holder(path, rev, history_only=True)", s)

    def test_the_deed_reads_the_notes_copy_only_when_it_is_there(self):
        s = method(BUILDER / "build_r4.py", "    def deed_of_gift(")
        self.assertIn('notes_sig = json.loads((NOTES / sig_name).read_text(encoding="utf8")) '
                      'if (NOTES / sig_name).exists() else None', s)
        self.assertIn("sig, sig_problems = deed_signature(notes_sig, rs, msg)", s)


class PlanOutputs(unittest.TestCase):
    """plan_r17.py writes manifest.json and plan.json so that an earlier plan never stands beside a new manifest."""

    def test_the_plan_goes_before_the_manifest_is_written(self):
        lines = [x.strip() for x in (CHAIN / "plan_r17.py").read_text(encoding="utf8").splitlines()]
        w = [i for i, x in enumerate(lines) if x.startswith('(HERE / "manifest.json").write_bytes')]
        self.assertEqual(len(w), 1)
        self.assertEqual(lines[w[0] - 1], '(HERE / "plan.json").unlink(missing_ok=True)')
        self.assertTrue(any(x.startswith('(HERE / "plan.json").write_text') for x in lines[w[0] + 1:]))

    def test_with_nothing_to_publish_the_manifest_goes_first(self):
        lines = [x.strip() for x in (CHAIN / "plan_r17.py").read_text(encoding="utf8").splitlines()]
        gone = lines.index('(HERE / "manifest.json").unlink(missing_ok=True)')
        first = next(i for i, x in enumerate(lines) if x.startswith('(HERE / "plan.json").write_text'))
        self.assertLess(gone, first)


if __name__ == "__main__":
    unittest.main()
