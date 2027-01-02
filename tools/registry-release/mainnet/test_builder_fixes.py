"""Tests for the fixes to the release 17 builder (../museum-b3r17/ and ../museum-b3r17-chain/) that later mainnet
releases build with. Each case is one rule of the builder on small synthetic inputs. The builder's modules are
loaded from a stand-in folder with a stub of the toolkit's profile tools and empty earlier document ID lists; nothing
reads a chain or a gateway. The review check tests create their own small git repository.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
"""
from __future__ import annotations

import hashlib
import importlib
import json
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

    def test_a_relation_the_build_only_carries_forward(self):
        D = {"REL-1": {"origin": "build", "carried": True, "payload": {"status": "active"}}}
        self.assertTrue(B.retire_applies("REL-1", D, self.cur_rows, self.cur))

    # A source left unchanged emits no version: D holds release 2's payload or a carried one, and retire_applies would
    # retire the relation. The tombstone and the source contradict each other, and the build stops on it.
    SOURCE = {"REL-1": {"path": "records/relations/REL-1.json"}}
    STOP = "REL-1: on the Museum's tombstone list, yet records/relations/REL-1.json at ccccccc still makes it"

    def test_a_source_that_still_makes_it_beside_release_2s_payload(self):
        D = {"REL-1": {"origin": "release 2", "payload": {"status": "active"}}}
        self.assertTrue(B.retire_applies("REL-1", D, self.cur_rows, self.cur))
        self.assertEqual(B.tombstone_conflict("REL-1", self.SOURCE, "c" * 40), self.STOP)
        self.assertIsNone(B.tombstone_conflict("REL-2", self.SOURCE, "c" * 40))

    def test_a_source_that_still_makes_it_beside_a_carried_version(self):
        D = {"REL-1": {"origin": "build", "carried": True, "payload": {"status": "active"}}}
        self.assertTrue(B.retire_applies("REL-1", D, self.cur_rows, self.cur))
        self.assertEqual(B.tombstone_conflict("REL-1", self.SOURCE, "c" * 40), self.STOP)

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
    """A title basis leaf that names the Museum repository on GitHub must carry the value the build's own rewrite gave
    that leaf: an IPFS address with any #fragment, or a ni: hash. A GitHub address there, or no build value, differs.
    Every other leaf is compared as it stands."""

    GH = "https://github.com/6529-Collections/6529networkmuseum/blob/"
    # stand-ins: the rule reads no repository; each case names the URI form it covers
    C1, C2, C3 = "1" * 40, "2" * 40, "3" * 40

    def differs(self, uri, got, built):
        tb = lambda u: None if u is None else {"sources": [{"uri": u, "note": "n"}]}
        return R.title_basis_differs(tb(uri), tb(got), tb(built))

    def test_a_file_at_the_build_commit(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/b.md", "ipfs://bafyB", "ipfs://bafyB"), [])

    def test_a_ref_of_main(self):
        self.assertEqual(self.differs(self.GH + "main/b.md", "ipfs://bafyB", "ipfs://bafyB"), [])

    def test_a_path_gone_at_its_commit(self):
        self.assertEqual(self.differs(self.GH + f"{self.C3}/a.md", "ipfs://bafyA", "ipfs://bafyA"), [])

    def test_a_fragment(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/b.md#part", "ipfs://bafyB#part", "ipfs://bafyB#part"), [])

    def test_a_file_in_no_commit_named_by_its_hash(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/c.md", "ni:///sha-256;AAAA", "ni:///sha-256;AAAA"), [])

    def test_a_current_value_that_is_not_the_builds(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/b.md", "ipfs://bafyX", "ipfs://bafyB"), ["sources[0].uri"])

    def test_a_build_value_that_still_names_github(self):
        uri = self.GH + f"{self.C2}/b.md"
        self.assertEqual(self.differs(uri, uri, uri), ["sources[0].uri"])

    def test_no_build_value(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/b.md", "ipfs://bafyB", None), ["sources[0].uri"])

    def test_a_leaf_that_names_no_github_address(self):
        self.assertEqual(R.title_basis_differs({"basis": "x"}, {"basis": "x"}, None), [])
        self.assertEqual(R.title_basis_differs({"basis": "x"}, {"basis": "y"}, {"basis": "x"}), ["basis"])

    def test_no_title_basis_in_the_current_payload(self):
        self.assertEqual(self.differs(self.GH + f"{self.C2}/b.md", None, "ipfs://bafyB"),
                         ["sources[0].note", "sources[0].uri"])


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
    """Some fixes live in helpers that the classes above test. These cases check that the builder calls each helper
    where the old rule stood, so that a return to the old call fails here."""

    def test_title_bases_compare_with_the_build_payload(self):
        s = method(BUILDER / "build_rel17.py", "def main(")
        self.assertIn('built_tb = {lid: title_basis_of(x["payload"]) for lid, x in build.items()}', s)
        self.assertLess(s.index("built_tb = "), s.index("refiled_now = {}"))       # before changes 27 and 28
        block = s[s.index('get("title_basis")'):s.index("title_basis[lid] = ")]
        self.assertIn("diff = title_basis_differs(tb, got, built_tb.get(lid))", block)
        self.assertNotIn("ipfs_of_github", block)

    def test_a_tombstone_with_a_source_stops_the_build(self):
        s = method(BUILDER / "build_r4.py", "    def desired(")
        self.assertIn("conflict = tombstone_conflict(rid, b.src, b.t.commit)", s)
        self.assertIn("self.fail(conflict)", s)
        self.assertLess(s.index("tombstone_conflict("), s.index("retire_applies("))

    def test_carried_relations_are_marked_as_carried(self):
        for head in ("    def remap_relations(", "    def rewrite_all("):
            self.assertEqual(method(BUILDER / "build_r4.py", head).count("carried=True"), 1, head)
        self.assertIn('"carried": carried}', method(BUILDER / "build_r4.py", "    def emit("))
        self.assertIn('"origin": "build", "carried": r.get("carried", False)}',
                      method(BUILDER / "build_r4.py", "    def desired("))

    def test_a_gone_path_reads_only_the_cited_commits_history(self):
        s = method(BUILDER / "build_r4.py", "    def ipfs_for(")
        self.assertEqual(s.count("self.holder("), 1)
        self.assertIn("prev = self.holder(path, rev, history_only=True)", s)

    def test_the_deed_reads_the_notes_copy_only_when_it_is_there(self):
        s = method(BUILDER / "build_r4.py", "    def deed_of_gift(")
        self.assertIn('notes_sig = json.loads((NOTES / sig_name).read_text(encoding="utf8")) '
                      'if (NOTES / sig_name).exists() else None', s)
        self.assertIn("sig, sig_problems = deed_signature(notes_sig, rs, msg)", s)


class GitHubGate(unittest.TestCase):
    """build_r17.sh's gate, as the script defines it: a path grep cannot read stops the build, as a GitHub address
    does; a clean scan goes on."""

    @classmethod
    def setUpClass(cls):
        cls.bash = shutil.which("bash")
        if not cls.bash:
            raise unittest.SkipTest("no bash")
        s = (BUILDER / "build_r17.sh").read_text(encoding="utf8")
        cls.gate = s[s.index("GH='"):s.index("\n}\n", s.index("gate() {")) + 3]

    def scan(self, *paths):
        d = pathlib.Path(tempfile.mkdtemp(prefix="gate-", dir=STAGE))
        (d / "clean").mkdir()
        (d / "clean" / "a.json").write_text('{"uri": "ipfs://bafy"}', encoding="utf8")
        (d / "dirty").mkdir()
        (d / "dirty" / "a.json").write_text('{"uri": "https://github.com/6529-Collections/6529networkmuseum/blob/'
                                            'main/a.md"}', encoding="utf8")
        script = self.gate + 'gate "$@"\necho "after the gate"\n'
        return subprocess.run([self.bash, "-s", "--", *paths], input=script.encode(), cwd=d, capture_output=True)

    def test_a_path_it_cannot_read(self):
        r = self.scan("clean", "missing")
        self.assertEqual(r.returncode, 1)
        self.assertIn(b"GATE: grep could not scan clean missing (exit 2)", r.stdout)
        self.assertNotIn(b"after the gate", r.stdout)

    def test_a_github_address(self):
        r = self.scan("clean", "dirty")
        self.assertEqual(r.returncode, 1)
        self.assertIn(b"GATE: GitHub addresses in clean dirty", r.stdout)

    def test_a_clean_scan(self):
        r = self.scan("clean")
        self.assertEqual(r.returncode, 0)
        self.assertIn(b"gate: no GitHub address in clean\nafter the gate", r.stdout.replace(b"\r", b""))


class RegistrationsScript(unittest.TestCase):
    """registrations_r17.mjs in a folder whose path holds a space and a %, with a stand-in toolkit whose findPin finds
    no pin, so that the script stops before it reads a chain."""

    @classmethod
    def setUpClass(cls):
        cls.node = shutil.which("node")
        if not cls.node:
            raise unittest.SkipTest("no node")

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="registrations-", dir=STAGE)) / "a b%c"
        self.here = self.root / "museum-b3r17-chain"
        self.here.mkdir(parents=True)
        shutil.copy(CHAIN / "registrations_r17.mjs", self.here)
        self.tk = self.root / "toolkit-0.7.2"
        (self.tk / "dist").mkdir(parents=True)
        (self.tk / "package.json").write_text('{"type": "module"}', encoding="utf8")
        stub = "".join(f"export function {n}() {{ throw new Error('reads no chain'); }}\n" for n in
                       ("makeClient", "readOverview", "readRegistrations", "buildGovernanceSafeTxs", "encodeAction",
                        "literalId"))
        (self.tk / "dist" / "index.js").write_text(stub + "export function findPin() { return null; }\n",
                                                   encoding="utf8")
        (self.here / "registrations.json").write_text('{"from": "an earlier run"}', encoding="utf8")

    def run_script(self):
        return subprocess.run([self.node, str(self.here / "registrations_r17.mjs")], cwd=self.here,
                              capture_output=True, text=True, timeout=120)

    def test_an_earlier_output_goes_when_a_read_fails(self):
        r = self.run_script()                       # profile.json is missing
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("profile.json", r.stderr)
        self.assertFalse((self.here / "registrations.json").exists())

    def test_its_inputs_are_read_from_that_folder(self):
        (self.tk / "profile").mkdir()
        (self.tk / "profile" / "profile.json").write_text("{}", encoding="utf8")
        (self.here / "plan.json").write_text('{"address": "0x' + "11" * 20 + '"}', encoding="utf8")
        (self.here / "beta3-state.json").write_text('{"safeNonce": 0, "block": 1}', encoding="utf8")
        r = self.run_script()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("toolkit 0.7.2 has no pin for the beta.3 registry", r.stderr)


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


class WaveDecisionAuthority(unittest.TestCase):
    """Museum issue 198: a general reference does not identify the policy or mandate a Wave decision rests on."""

    def build(self, lid, payload=None, entry=None):
        emitted = []

        class Builder:
            live_wave = {}
            register_snapshot = "2026-06-06T00:00:00Z"
            gov_about = {}
            entities = {}
            src = {}
            adopts = {}
            policy_docs = {}

            def __init__(self):
                self.decision_titles = {}
                self.t = self

            def blob_url(self, path):
                return "https://example.org/" + path

            def read(self, path):
                return b"{}"

            def content_ref(self, path, data, media_type):
                return None

            def convert_evidence(self, evidence):
                return [], False

            def gap(self, *args, **kwargs):
                pass

            def check_decision_time(self, *args):
                pass

            def gov_kind(self, src, lid=None):
                return "governance"

            def core(self, family, kind, lid, effective_at, body, evidence, **kwargs):
                return {"record_type": family, "kind": kind, "body": body, "ext": kwargs.get("ext"),
                        "about": kwargs.get("about")}

            def emit(self, p, label, **kwargs):
                emitted.append(p)

        b = Builder()
        if entry is None:
            B.Build.wave_decision(b, lid, {"payload": payload, "path": f"records/governance/{lid}.json"})
        else:
            B.Build.wave_decision(b, lid, entry=entry)
        decisions = [p for p in emitted if p["record_type"] == "PRV_DECISION"]
        self.assertEqual(len(decisions), 1)
        return decisions[0]

    def decision(self, references=None):
        p = {"decision_status": "adopted", "title": "A Wave decision",
             "authority_effect": "The Network adopted this decision.",
             "effective_at": "2026-06-04T11:50:19Z", "observed_at": "2026-06-04T12:00:00Z",
             "source": {"wave_serial": "1052437", "drop_id": "example", "status": "WINNER",
                        "uri": "https://6529.io/waves/example"}}
        if references is not None:
            p["references"] = references
        return p

    def test_later_policy_is_kept_as_a_reference_not_as_authority(self):
        refs = ["6529NM-GOV-1052604", "6529NM-GOV-1052812", "6529NM.2026.002"]
        source = self.decision(list(refs))
        for order in (refs, list(reversed(refs))):
            source["references"] = list(order)
            with self.subTest(order=order):
                d = self.build("6529NM-GOV-1052437", source)
                self.assertNotIn("authority", d["body"])
                self.assertEqual(d["ext"]["references"], order)
                self.assertEqual(source["references"], order)
                self.assertEqual(d["body"]["outcome"], "adopted")
                self.assertEqual(d["body"]["text"], B.lang("The Network adopted this decision."))

    def test_two_policies_referring_to_each_other_do_not_form_an_authority_loop(self):
        a = self.build("6529NM-GOV-1052604", self.decision(["6529NM-GOV-1052812"]))
        b = self.build("6529NM-GOV-1052812", self.decision(["6529NM-GOV-1052604"]))
        self.assertNotIn("authority", a["body"])
        self.assertNotIn("authority", b["body"])
        self.assertEqual(a["ext"]["references"], ["6529NM-GOV-1052812"])
        self.assertEqual(b["ext"]["references"], ["6529NM-GOV-1052604"])

    def test_decision_without_references_has_no_authority(self):
        d = self.build("6529NM-GOV-1052437", self.decision())
        self.assertNotIn("authority", d["body"])
        self.assertNotIn("references", d["ext"])

    def test_register_fallback_does_not_infer_authority(self):
        entry = {"serial_no": 1052437, "title": "A register entry", "governance_effect": "adopted",
                 "created_at": "2026-06-02T14:13:36Z", "observed_wave_status": "WINNER",
                 "references": ["6529NM-GOV-1052604"]}
        d = self.build("6529NM-GOV-1052437", entry=entry)
        self.assertNotIn("authority", d["body"])
        self.assertEqual(d["ext"]["references"], ["6529NM-GOV-1052604"])


class WaveDecisionAuthorityReview(unittest.TestCase):
    """The review check accepts the removal of an inferred authority only while the references remain."""

    def check(self, change=None):
        import copy
        with tempfile.TemporaryDirectory(prefix="authority-review-") as tmp:
            s = pathlib.Path(tmp)
            b, repo, out = s / "b", s / "repo", s / "build"
            for d in (b, repo / "records/governance", out):
                d.mkdir(parents=True)
            lid = "6529NM-GOV-1052437"
            path = "records/governance/6529NM-GOV-1052437-ADOPTION.json"
            refs = ["6529NM-GOV-1052604", "6529NM-GOV-1052812"]

            def write(p, value):
                p.write_text(json.dumps(value), encoding="utf8")

            def git(*args):
                return subprocess.run(
                    ["git", "-C", str(repo), "-c", "user.name=maxand98",
                     "-c", "user.email=252098185+maxand98@users.noreply.github.com", "-c", "commit.gpgsign=false",
                     *args], check=True, capture_output=True, text=True).stdout.strip()

            write(repo / path, {"payload": {"record_type": "GOVERNANCE_DECISION", "decision_id": lid,
                                            "references": refs}})
            git("init", "-q")
            git("add", ".")
            git("commit", "-q", "-m", "Source")
            commit = git("rev-parse", "HEAD")
            before = {"record_type": "PRV_DECISION", "status": "active", "effective_at": "2026-06-04T11:50:19Z",
                      "body": {"authority": {"record_type": "PRV_DECISION", "local_id": refs[0]},
                               "outcome": "adopted"},
                      "ext": {"6529networkmuseum": {"references": refs, "wave_serial": "1052437",
                                                    "source_path": path}}}
            after = copy.deepcopy(before)
            del after["body"]["authority"]
            row = {"local_id": lid, "payload": "after.json", "priorVersion": 1, "sources": [path], "record_type": "PRV_DECISION"}
            if change:
                change(before, after, row)
            lid = row["local_id"]
            write(s / "before.json", before)
            write(out / "after.json", after)
            write(out / "records.json", {"museumRepo": str(repo), "museumCommit": commit, "records": [row]})
            write(b / "current.json", {"subjects": {lid: {
                "earlier_effective_at": {"1": before["effective_at"]}, "payload": "before.json",
                "record_type": before["record_type"]}}})
            write(out / "current-after.json", {lid: {"payload": "build/after.json", "status": after["status"]}})
            write(out / "sha-check.json", [])
            write(out / "file-index.local.json", {"files": {}})
            write(out / "folders.json", {})
            write(out / "files.json", {})
            script = (BUILDER / "review_checks.py").read_text(encoding="utf8")
            marker = 'R3_COMMIT = "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3"'
            self.assertIn(marker, script)
            (b / "review_checks.py").write_text(script.replace(marker, f'R3_COMMIT = "{commit}"'), encoding="utf8")
            run = subprocess.run([sys.executable, str(b / "review_checks.py"), str(out)],
                                 capture_output=True, text=True)
            self.assertTrue((out / "review-checks.json").exists(), run.stdout + run.stderr)
            report = json.loads((out / "review-checks.json").read_text(encoding="utf8"))
            return run.returncode, report

    def test_inferred_authority_can_be_removed_with_references_kept(self):
        code, report = self.check()
        self.assertEqual(code, 0, report)
        self.assertEqual(report["dropped_leaves"],
                         {"6529NM-GOV-1052437": ["body.authority.local_id", "body.authority.record_type"]})

    def test_other_dropped_fields_still_fail(self):
        def authority(before, after, row):
            before["body"]["authority"]["local_id"] = "6529NM-GOV-1052812"

        def references(before, after, row):
            del after["ext"]["6529networkmuseum"]["references"]

        def outcome(before, after, row):
            after["body"].pop("outcome")

        def different_record(before, after, row):
            before["record_type"] = after["record_type"] = "PRV_DOCUMENT"

        def no_source(before, after, row):
            row["sources"] = []

        expected = {
            "authority": ["body.authority.local_id", "body.authority.record_type"],
            "references": ["body.authority.local_id", "body.authority.record_type"],
            "outcome": ["body.outcome"],
            "different record": ["body.authority.local_id", "body.authority.record_type"],
            "no source": ["body.authority.local_id", "body.authority.record_type"],
        }
        for name, fn in (("authority", authority), ("references", references), ("outcome", outcome),
                         ("different record", different_record), ("no source", no_source)):
            with self.subTest(name=name):
                code, report = self.check(fn)
                self.assertEqual(code, 1, report)
                self.assertEqual([x[1] for x in report["dropped_without_source_change"]], expected[name])


if __name__ == "__main__":
    unittest.main()
