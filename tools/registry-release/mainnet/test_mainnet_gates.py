"""Tests for the gates of the mainnet release tools, on small synthetic inputs. Each case that must stop does, and a
build that stops leaves the last good build in place. Nothing reads a chain or the real toolkit: a stand-in toolkit
holds an RFC 8785 serializer for ASCII JSON and a profile checker that accepts every record, and the Museum source
records are a small git repository made for the test.

    python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"

Needs the tools' own packages (eth_abi, eth_account, pycryptodome) and git."""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
import pathlib
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_mainnet as bm  # noqa: E402
import common as cm  # noqa: E402
import publish_mainnet as pm  # noqa: E402

RECORDS_REGISTRY = "eip155:11155111:0xee91c45a1893fbb45ce8eea170ef05d8d85bb850"
COMMIT = "ab" * 20
JCS_HEX = cm.hx(cm.JCS_ID)
TOOLKIT_JCS = ('import json\n\n\ndef dumps(v):\n'
               '    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf8")\n')
TOOLKIT_CHECK = ('import types\nROOT = None\n\n\ndef check_record(record, profile, root):\n'
                 '    return types.SimpleNamespace(errors=[])\n')
# The stand-in toolkit's profile: its record types and V1.3 schemas, each ID the keccak256 of its literal.
PROFILE = {"recordTypes": [{"literal": x, "id": cm.hx(cm.k256(x.encode()))} for x in ("PRV_ENTITY", "PRV_REGISTRY")],
           "schemas": [{"literal": x, "id": cm.hx(cm.k256(x.encode()))}
                       for x in ("PRV_ENTITY_V1.3", "PRV_REGISTRY_V1.3")]}
PNPM_LOCK = b"lockfileVersion: '9.0'\n"
REGISTRATIONS_DIGEST = "0x" + "c6" * 32


def jcs(v) -> bytes:
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf8")


def remove(path: pathlib.Path):
    """Removes a test folder, git's read-only object files included."""
    def writable(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onexc=writable)


def git(repo: pathlib.Path, *a) -> str:
    r = subprocess.run(["git", "-C", str(repo), "-c", "user.name=test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", "-c", "core.autocrlf=false", *a],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def new_repo(path: pathlib.Path, files: dict[str, bytes]) -> str:
    path.mkdir(parents=True)
    git(path, "init", "-q")
    for name, b in files.items():
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_bytes(b)
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", "test")
    return git(path, "rev-parse", "HEAD")


def source_file(subject: str, record_type: str, record_id: str, *, extra=None, digest=None, algorithm=1,
                canonicalization=JCS_HEX) -> tuple[bytes, str]:
    """A Museum source record file {envelope, payload}, and the keccak256 of its payload's RFC 8785 bytes."""
    payload = {"record_id": record_id, "title": f"Source {record_id}", **(extra or {})}
    real = cm.hx(cm.k256(jcs(payload)))
    env = {"contentHash": {"algorithm": algorithm, "canonicalizationId": canonicalization, "digest": digest or real},
           "effectiveAt": "2026-01-01T00:00:00Z", "recordType": record_type, "schemaId": "0x" + "01" * 32,
           "signatureHash": "0x" + "00" * 32, "subjectId": subject}
    return json.dumps({"envelope": env, "payload": payload}, indent=2).encode() + b"\n", real


def subj(n: int) -> str:
    return "0x" + f"{n:02x}" * 32


# The Museum repository at the restated commit: one good source record and the awkward cases.
GOOD, GOOD_DIGEST = source_file(subj(1), "PUBLIC_ENTITY", "SRC-1")
NESTED_REAL = "0x" + "77" * 32
NESTED, _ = source_file(subj(2), "PUBLIC_ENTITY", "SRC-2", digest="0x" + "66" * 32,
                        extra={"links": {"inner": {"contentHash": {"digest": NESTED_REAL}}}})
BADHASH, _ = source_file(subj(3), "PUBLIC_ENTITY", "SRC-3", digest="0x" + "55" * 32)
ALGO, ALGO_DIGEST = source_file(subj(4), "PUBLIC_ENTITY", "SRC-4", algorithm=2)
CANON, CANON_DIGEST = source_file(subj(5), "PUBLIC_ENTITY", "SRC-5", canonicalization="0x" + "44" * 32)
DUP_A, DUP_DIGEST = source_file(subj(6), "PUBLIC_ENTITY", "SRC-6")
DUP_B, _ = source_file(subj(6), "PUBLIC_ENTITY", "SRC-6B")
SOURCES = {"records/good.json": GOOD, "records/nested.json": NESTED, "records/badhash.json": BADHASH,
           "records/algo.json": ALGO, "records/canon.json": CANON, "records/dup_a.json": DUP_A,
           "records/dup_b.json": DUP_B, "records/notes.json": b"not json\n"}

TEXT = b"The text of a document.\n"
TEXT_SHA = "0x" + hashlib.sha256(TEXT).hexdigest()
TEXT_CID = cm.cid_text(cm.raw_cid(TEXT))


def source_ev(subject=subj(1), digest=None, label="PUBLIC_ENTITY SRC-1", supports="source_record"):
    return {"class": "B", "label": label, "supports": supports,
            "ref": {"digest": "keccak256:" + (digest or GOOD_DIGEST), "registry": RECORDS_REGISTRY,
                    "subject": subject, "version": 1}}


def content_ev(digest=TEXT_SHA):
    return {"class": "A", "label": "Document text", "supports": "content",
            "ref": {"digest": "sha256:" + digest, "registry": RECORDS_REGISTRY, "subject": subj(9), "version": 1}}


def entity(lid: str, evidence: list, **extra) -> dict:
    p = {"body": {"name": {"en": f"Entity {lid}"}}, "effective_at": "2026-01-01T00:00:00Z", "kind": "record",
         "profile": "PRV_PROFILE_V1.2", "record_type": "PRV_ENTITY", "revision": {"reason": "initial"},
         "subject": {"local_id": lid, "record_type": "PRV_ENTITY"}, **extra}
    if evidence:
        p["evidence"] = evidence
    return p


DECLARATION = {
    "about": [{"ref": cm.SEPOLIA_REGISTRY, "role": "primary"}],
    "body": {"name": {"en": "6529 Network Museum catalog registry (Sepolia test)"}, "ns": "6529networkmuseum",
             "predecessor": "eip155:11155111:0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03",
             "profile_version": "PRV_PROFILE_V1.2", "registry": cm.SEPOLIA_REGISTRY},
    "effective_at": "2026-12-04T00:00:00Z", "kind": "declaration", "profile": "PRV_PROFILE_V1.2",
    "record_type": "PRV_REGISTRY", "revision": {"reason": "initial", "summary": "Declares it on Sepolia."},
    "subject": {"local_id": "declaration", "record_type": "PRV_REGISTRY"}}


def base_subjects() -> dict:
    """local_id -> (payload or its raw bytes, label)."""
    doc = entity("T-ENT-2", [content_ev()])
    doc["body"]["content"] = {"bytes": len(TEXT), "canonicalization": "RAW_BYTES", "cid": TEXT_CID,
                              "media_type": "text/plain", "sha256": TEXT_SHA}
    return {"declaration": (copy.deepcopy(DECLARATION), "Registry declaration"),
            "T-ENT-1": (entity("T-ENT-1", [source_ev(), {"class": "C", "label": "Elsewhere", "supports": "context",
                                                         "ref": "ipfs://" + TEXT_CID}]), "PRV_ENTITY T-ENT-1"),
            "T-ENT-2": (doc, "PRV_ENTITY T-ENT-2")}


class Fixture:
    """A folder with a stand-in toolkit (a git checkout at a tag, with dist/ and node_modules/ ignored), the Museum
    source records and a mainnet.json; write_state puts a Sepolia state with its payloads beside them. While it lives,
    common.TOOLKIT_PIN pins the stand-in toolkit."""

    def __init__(self):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="mainnet-gates-"))
        tk = self.dir / "toolkit"
        self.toolkit_commit = new_repo(tk, {".gitignore": b"dist/\nnode_modules/\n",
                                            "profile/tools/rfc8785.py": TOOLKIT_JCS.encode(),
                                            "profile/tools/check.py": TOOLKIT_CHECK.encode(),
                                            "profile/profile.json": json.dumps(PROFILE).encode(),
                                            "pnpm-lock.yaml": PNPM_LOCK})
        git(tk, "tag", "v9.9.9")
        (tk / "dist").mkdir()
        (tk / "dist" / "index.js").write_bytes(b"export {};\n")
        (tk / "node_modules" / ".pnpm").mkdir(parents=True)
        (tk / "node_modules" / ".pnpm" / "lock.yaml").write_bytes(PNPM_LOCK)
        self.pin = mock.patch.dict(cm.TOOLKIT_PIN, {"tag": "v9.9.9", "commit": self.toolkit_commit,
                                                    "distSha256": cm.toolkit_info(tk)["distSha256"],
                                                    "registrationsDigest": REGISTRATIONS_DIGEST}, clear=True)
        self.pin.start()
        self.museum_commit = new_repo(self.dir / "museum", SOURCES)
        self.cfg_path = self.dir / "mainnet.json"
        self.raw = {"chainId": 1, "rpc": "http://127.0.0.1:9", "owner": "0x" + "11" * 20,
                    "publisher": "0x" + "22" * 20, "salt": "0x" + "00" * 32, "registry": "0x" + "33" * 20,
                    "deployDay": "2026-12-11", "lineage": "fresh", "work": "work", "toolkit": "toolkit",
                    "toolkitTag": "v9.9.9", "toolkitDistSha256": cm.toolkit_info(tk)["distSha256"],
                    "provenanceRepo": ".", "sepoliaState": "state.json", "fileIndex": "index.json",
                    "museumRepo": "museum", "runtimeCodeHash": "0x" + "aa" * 32, "creationCodeHash": "0x" + "bb" * 32}
        self.write_config()
        (self.dir / "index.json").write_bytes(json.dumps({"catalog": f"6529NM-PUBCAT-{COMMIT}", "files": {}}).encode())

    def write_config(self, **change):
        cm.write_json(self.cfg_path, {**self.raw, **change}, indent=2)

    def write_state(self, subjects: dict):
        pdir = self.dir / "sepolia-payloads"
        if pdir.exists():
            shutil.rmtree(pdir)
        pdir.mkdir()
        out = {}
        for seq, (lid, (p, label)) in enumerate(subjects.items(), 1):
            b = p if isinstance(p, bytes) else jcs(p)
            rt = json.loads(b)["record_type"]
            (pdir / f"{lid}.json").write_bytes(b)
            eff = int(bm.unix(json.loads(b)["effective_at"]))
            v = {"version": 1, "releaseId": 1, "sequence": seq, "digest": cm.hx(cm.k256(b)),
                 "cid": cm.hx(cm.raw_cid(b)), "label": label, "effectiveAt": eff, "payload": str(pdir / f"{lid}.json")}
            out[lid] = {"subjectId": cm.subject_id(bm.NS, rt, lid), "version": 1, "digest": v["digest"], "versions": [v]}
        cm.write_json(self.dir / "state.json", {
            "registry": cm.SEPOLIA_REGISTRY.rsplit(":", 1)[1], "block": 1, "failures": [], "subjects": out,
            "overview": {"releaseCount": 1}, "releaseBuilds": [{"commit": COMMIT}]})

    def build(self) -> tuple[int, str]:
        """build_mainnet.main on this fixture, with the test repository's commit as the restated one."""
        out = io.StringIO()
        with mock.patch.object(bm, "RESTATED_COMMIT", self.museum_commit), \
                mock.patch.object(sys, "argv", ["build_mainnet.py", "--config", str(self.cfg_path)]), \
                contextlib.redirect_stdout(out):
            try:
                bm.main()
                return 0, out.getvalue()
            except SystemExit as e:
                return (1 if e.code else 0), out.getvalue() + str(e.code)

    def close(self):
        self.pin.stop()
        remove(self.dir)


class BuildGates(unittest.TestCase):
    """The build stops, and the last good build stays, when a citation, a payload or a label is wrong."""

    def setUp(self):
        self.f = Fixture()
        self.f.write_state(base_subjects())
        code, out = self.f.build()
        self.assertEqual(code, 0, out)
        self.good = (self.f.dir / "work" / "build" / "records.json").read_bytes()

    def tearDown(self):
        self.f.close()

    def stops(self, subjects: dict, *expect: str):
        self.f.write_state(subjects)
        code, out = self.f.build()
        self.assertEqual(code, 1, out)
        for e in expect:
            self.assertIn(e, out)
        self.assertEqual((self.f.dir / "work" / "build" / "records.json").read_bytes(), self.good,
                         "a stopped build replaced the last good build")
        self.assertTrue((self.f.dir / "work" / "build-gates.failed.json").exists())
        return out

    def with_evidence(self, *evidence, lid="T-ENT-1") -> dict:
        s = base_subjects()
        s[lid] = (entity(lid, list(evidence)), f"PRV_ENTITY {lid}")
        return s

    def test_good_build_cites_by_cid(self):
        recs = json.loads(self.good)
        self.assertEqual(recs["citedByCid"]["source_record"], 1)
        self.assertEqual(recs["citedByCid"]["content"], 1)
        self.assertEqual((recs["lineage"], recs["deployDay"]), ("fresh", "2026-12-11"))
        self.assertEqual(recs["toolkit"]["commit"], self.f.toolkit_commit)
        p = json.loads((self.f.dir / "work" / "build" / "payloads" / "T-ENT-1.json").read_bytes())
        e = p["evidence"][0]
        self.assertEqual(e["ref"], "ipfs://" + cm.cid_text(cm.raw_cid(GOOD)))
        self.assertEqual(e["content"]["sha256"], "0x" + hashlib.sha256(GOOD).hexdigest())
        self.assertEqual({k: e[k] for k in ("class", "label", "supports")},
                         {"class": "B", "label": "PUBLIC_ENTITY SRC-1", "supports": "source_record"})
        self.assertEqual(p["evidence"][1]["ref"], "ipfs://" + TEXT_CID)
        d = json.loads((self.f.dir / "work" / "build" / "payloads" / "T-ENT-2.json").read_bytes())
        self.assertEqual(d["evidence"][0]["ref"], "ipfs://" + TEXT_CID)
        for f in (self.f.dir / "work" / "build" / "payloads").iterdir():
            self.assertIsNone(cm.published_problem(f.read_text(encoding="utf8")), f.name)

    def test_wrong_digest(self):
        self.stops(self.with_evidence(source_ev(digest="0x" + "12" * 32)), "envelope.contentHash")

    def test_digest_only_in_a_nested_content_hash(self):
        self.stops(self.with_evidence(source_ev(subj(2), NESTED_REAL, "PUBLIC_ENTITY SRC-2")), "envelope.contentHash")

    def test_envelope_digest_that_the_payload_does_not_hash_to(self):
        self.stops(self.with_evidence(source_ev(subj(3), "0x" + "55" * 32, "PUBLIC_ENTITY SRC-3")),
                   "keccak256 over the RFC 8785 bytes")

    def test_another_algorithm_or_canonicalization(self):
        self.stops(self.with_evidence(source_ev(subj(4), ALGO_DIGEST, "PUBLIC_ENTITY SRC-4")), "envelope.contentHash")
        self.stops(self.with_evidence(source_ev(subj(5), CANON_DIGEST, "PUBLIC_ENTITY SRC-5")), "envelope.contentHash")

    def test_missing_subject(self):
        self.stops(self.with_evidence(source_ev(subj(8))), "0 source records")

    def test_ambiguous_subject(self):
        self.stops(self.with_evidence(source_ev(subj(6), DUP_DIGEST, "PUBLIC_ENTITY SRC-6")), "2 source records")

    def test_label_names_another_record(self):
        self.stops(self.with_evidence(source_ev(label="PUBLIC_ENTITY SRC-9")), "holds PUBLIC_ENTITY SRC-1")

    def test_supports_neither_source_record_nor_content(self):
        self.stops(self.with_evidence(source_ev(supports="context")), "neither source_record nor content")

    def test_content_sha256_differs(self):
        s = base_subjects()
        p, label = s["T-ENT-2"]
        p["evidence"] = [content_ev("0x" + "34" * 32)]
        self.stops(s, "is not the sha256 of the record's body.content")

    def test_content_cid_is_not_of_its_sha256(self):
        s = base_subjects()
        p, label = s["T-ENT-2"]
        p["body"]["content"]["cid"] = cm.cid_text(cm.raw_cid(b"other bytes"))
        self.stops(s, "is not the raw CID of its sha256")

    def test_sepolia_in_a_nested_field_a_key_upper_case_and_escaped(self):
        for extra in ({"ext": {"note": {"deep": ["seen on sepolia"]}}}, {"ext": {"sepolia_ref": 1}},
                      {"ext": {"note": "SEPOLIA"}}, {"ext": {"chain": "eip155:11155111"}},
                      {"ext": {"chain": "0xaa36a7"}}, {"ext": {"safe": "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68"}}):
            s = base_subjects()
            s["T-ENT-3"] = (entity("T-ENT-3", [], **extra), "PRV_ENTITY T-ENT-3")
            self.stops(s, "T-ENT-3: its payload names Sepolia")
        s = base_subjects()
        raw = jcs(entity("T-ENT-3", [], ext={"note": "SEPOLIA_MARK"})).replace(b"SEPOLIA_MARK", b"on \\u0053epolia")
        self.assertNotIn(b"Sepolia", raw)
        s["T-ENT-3"] = (raw, "PRV_ENTITY T-ENT-3")
        self.stops(s, "T-ENT-3: its payload names Sepolia (Sepolia)")

    def test_label_names_sepolia(self):
        s = base_subjects()
        s["T-ENT-3"] = (entity("T-ENT-3", []), "PRV_ENTITY T-ENT-3 (Sepolia copy)")
        self.stops(s, "T-ENT-3: its label names Sepolia")

    def test_github_address_of_the_museum(self):
        s = base_subjects()
        s["T-ENT-3"] = (entity("T-ENT-3", [], ext={"src": "https://github.com/6529-Collections/6529networkmuseum/x"}),
                        "PRV_ENTITY T-ENT-3")
        self.stops(s, "names the Museum repository on GitHub")


class EvidenceGate(unittest.TestCase):
    """evidence_gate refuses any change but a Sepolia ref cited by CID."""

    def setUp(self):
        self.old = [source_ev(), {"class": "C", "label": "Elsewhere", "supports": "context", "ref": "ipfs://x"}]
        cid = cm.cid_text(cm.raw_cid(GOOD))
        self.new = [{**{k: v for k, v in self.old[0].items() if k != "ref"}, "ref": "ipfs://" + cid,
                     "content": {"bytes": len(GOOD), "canonicalization": "RAW_BYTES", "cid": cid,
                                 "media_type": "application/json", "sha256": "0x" + hashlib.sha256(GOOD).hexdigest()}},
                    dict(self.old[1])]

    def changed(self, i: int, **change):
        new = copy.deepcopy(self.new)
        new[i].update(change)
        return bm.evidence_gate(self.old, new)

    def test_the_cited_form_passes(self):
        self.assertIsNone(bm.evidence_gate(self.old, self.new))

    def test_class_label_or_supports_changed(self):
        for k, v in (("class", "A"), ("label", "PUBLIC_ENTITY SRC-X"), ("supports", "content")):
            self.assertIn("changed beyond", self.changed(0, **{k: v}), k)

    def test_a_key_added(self):
        self.assertIn("changed beyond", self.changed(0, note="x"))

    def test_an_entry_dropped_or_added(self):
        self.assertIn("from 2 entries to 1", bm.evidence_gate(self.old, self.new[:1]))
        self.assertIn("from 2 entries to 3", bm.evidence_gate(self.old, self.new + [self.new[1]]))

    def test_an_entry_without_a_sepolia_ref_changed(self):
        self.assertIn("names no Sepolia record", self.changed(1, label="Other"))

    def test_ref_or_cid_not_of_the_content(self):
        self.assertIn("raw CID of content.sha256", self.changed(0, ref="ipfs://" + TEXT_CID))
        c = dict(self.new[0]["content"], sha256=TEXT_SHA)
        self.assertIn("raw CID of content.sha256", self.changed(0, content=c))


class PublishedText(unittest.TestCase):
    """common.TESTNET and published_problem, and the scan of what release 1 writes itself."""

    def test_testnet_matches(self):
        for text in ("Sepolia", "on SEPOLIA", "eip155:11155111:0x01", '{"sepolia":1}', "chain 0xaa36a7",
                     "0xEE91C45A1893FBB45CE8EEA170EF05D8D85BB850", "0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03",
                     "0xd21b24ae64d82685b0752db11fe6af473999a55c", "0x87bd1be4fbdef9251c318b4870542217aa2adb68"):
            self.assertIsNotNone(cm.published_problem(text), text)

    def test_full_width_zero_width_and_percent_encoded(self):
        for text in ("\uff33\uff45\uff50\uff4f\uff4c\uff49\uff41", "Sep\u200bolia", "Se\u00adpolia",
                     "%53epolia", "eip155:%31%31%31%35%35%31%31%31:0x01",
                     "github.com/6529-Collections/6529network\u200dmuseum"):
            self.assertIsNotNone(cm.published_problem(text), repr(text))
        self.assertIsNone(cm.published_problem("100% of the 6529 records, 50%25 off"))

    def test_isolates_joiners_marks_and_variation_selectors(self):
        # Code points by number: a literal invisible character in this file would be invisible in review too.
        for cp in (0x2066, 0x2067, 0x2068, 0x2069, 0x034F, 0x061C, 0xFE00, 0xFE0F, 0xE0100, 0xE01EF):
            self.assertIsNotNone(cm.published_problem("Sep" + chr(cp) + "olia"), hex(cp))
        # a full-width S, percent-encoded as UTF-8: decoded, then folded
        self.assertIsNotNone(cm.published_problem("%EF%BC%B3epolia"))

    def test_hex_of_utf_8_text(self):
        # A zero-width space or a full-width S inside, in UTF-8 hex: read as Latin-1 only, neither is folded.
        for word in ("Sep" + chr(0x200B) + "olia", chr(0xFF33) + "epolia"):
            self.assertIsNotNone(cm.published_problem("0x" + word.encode().hex()), repr(word))

    def test_hex_with_the_chain_id_inside_is_not_a_match(self):
        for text in ("0x" + "ab" * 10 + "11155111" + "cd" * 10, "0x00aa36a7ff", "a11155111"):
            self.assertIsNone(cm.TESTNET.search(text), text)

    def test_escaped_and_abi_encoded_text(self):
        self.assertIsNotNone(cm.published_problem('{"note": "\\u0053epolia"}'))
        from eth_abi import encode
        data = cm.hx(cm.sel("f(string)") + encode(["string"], ["release from Sepolia"]))
        self.assertNotIn("epolia", data)
        self.assertEqual(cm.published_problem(json.dumps({"data": data})), "names Sepolia (Sepolia)")

    def test_migration_allows_sepolia_but_not_github(self):
        self.assertIsNone(cm.published_problem("Sepolia", fresh=False))
        self.assertIsNotNone(cm.published_problem("raw.githubusercontent.com/6529-Collections/6529networkmuseum/x",
                                                  fresh=False))

    def test_scan_published(self):
        work = pathlib.Path(tempfile.mkdtemp(prefix="mainnet-scan-"))
        try:
            (work / "build" / "payloads").mkdir(parents=True)
            (work / "plan").mkdir()
            (work / "build" / "payloads" / "a.json").write_bytes(b'{"tests":"a test"}')
            recs = [{"local_id": "a", "payload": "payloads/a.json", "label": "PRV_ENTITY a"}]
            cm.write_json(work / "build" / "records.json", {"records": recs})
            for name in ("plan/manifest.json", "plan/plan.json", "build/file-index.local.json", "safe-tx-builder.json"):
                (work / name).write_bytes(b"{}")
            scan = cm.scan_published(work)
            self.assertEqual((scan["items"], scan["hits"], scan["missing"]), (6, [], []))
            self.assertEqual(scan["testWords"], {"tests": 1, "test": 1})
            recs[0]["label"] = "PRV_ENTITY a, from Sepolia"
            cm.write_json(work / "build" / "records.json", {"records": recs})
            (work / "safe-tx-builder.json").unlink()
            scan = cm.scan_published(work)
            self.assertEqual(scan["hits"], [{"item": "label of a", "problem": "names Sepolia (Sepolia)"}])
            self.assertEqual(scan["missing"], ["safe-tx-builder.json"])
        finally:
            remove(work)


class DayLineageToolkit(unittest.TestCase):
    """build_problems, the toolkit pin and publish's checks of lineage, deploy day and preview."""

    def setUp(self):
        self.f = Fixture()
        self.f.write_state(base_subjects())
        self.assertEqual(self.f.build()[0], 0)
        self.cfg = cm.Config(str(self.f.cfg_path))
        self.work = self.f.dir / "work"
        recs = cm.load_json(self.work / "build" / "records.json")
        (self.work / "plan").mkdir()
        (self.work / "plan" / "manifest.json").write_bytes(b"{}")
        index = (self.work / "build" / "file-index.local.json").read_bytes()
        self.plan = {"address": self.cfg.registry, "owner": self.cfg.owner, "publisher": self.cfg.publisher,
                     "registry": self.cfg.caip_registry, "lineage": "fresh", "deployDay": "2026-12-11",
                     "declarationAt": "2026-12-11T00:00:00Z", "toolkit": recs["toolkit"],
                     "records": [{"path": r["local_id"], "cid": r["rawCid"]} for r in recs["records"]],
                     "manifestSha256": hashlib.sha256(b"{}").hexdigest(),
                     "rootSha256": hashlib.sha256(index).hexdigest()}
        self.write_plan()
        (self.work / "safe-tx-builder.json").write_bytes(b"{}")
        self.prep = {"registry": self.cfg.registry, "lineage": "fresh", "deployDay": "2026-12-11", "preview": False,
                     "toolkit": cm.toolkit_check(self.cfg), "planSha256": self.plan_sha,
                     "safeTxBuilderSha256": hashlib.sha256(b"{}").hexdigest()}
        cm.write_json(self.work / "prepare.json", self.prep)

    def tearDown(self):
        self.f.close()

    def write_plan(self, **change):
        b = json.dumps({**self.plan, **change}, indent=1).encode()
        (self.work / "plan" / "plan.json").write_bytes(b)
        self.plan_sha = hashlib.sha256(b).hexdigest()

    def problems(self, **change):
        self.f.write_config(**change)
        return cm.build_problems(cm.Config(str(self.f.cfg_path)), self.work, self.prep)

    def test_everything_agrees(self):
        self.assertEqual(self.problems(), [])
        pm.Run(self.cfg, None)

    def test_another_lineage(self):
        out = self.problems(lineage="migration")
        self.assertTrue(any("lineage 'fresh'; mainnet.json gives 'migration'" in x for x in out), out)
        self.assertTrue(any(x.startswith("prepare.json has lineage") for x in out), out)
        with self.assertRaises(SystemExit):
            pm.Run(cm.Config(str(self.f.cfg_path)), None)

    def test_another_deploy_day(self):
        out = self.problems(deployDay="2026-12-12")
        self.assertTrue(any("declarationAt '2026-12-11T00:00:00Z'" in x for x in out), out)
        self.assertTrue(any(x.startswith("prepare.json has deployDay") for x in out), out)

    def test_plan_from_another_day_or_toolkit_or_not_prepared(self):
        self.write_plan(deployDay="2026-12-10", declarationAt="2026-12-10T00:00:00Z")
        out = self.problems()
        self.assertTrue(any(x.startswith("plan/plan.json has declarationAt") for x in out), out)
        self.assertIn("plan/plan.json is not the plan prepare.json was made from", out)
        self.write_plan(toolkit={"commit": "0" * 40, "distSha256": "0" * 64})
        self.assertTrue(any("another toolkit" in x for x in self.problems()))

    def test_toolkit_pin(self):
        self.assertEqual(cm.toolkit_check(self.cfg)["commit"], self.f.toolkit_commit)
        (self.f.dir / "toolkit" / "dist" / "index.js").write_bytes(b"export const changed = 1;\n")
        with self.assertRaises(SystemExit) as e:
            cm.toolkit_check(self.cfg)
        self.assertIn("dist/ hashes to", str(e.exception.code))
        with self.assertRaises(SystemExit):
            pm.Run(self.cfg, None)
        (self.f.dir / "toolkit" / "dist" / "index.js").write_bytes(b"export {};\n")
        (self.f.dir / "toolkit" / "node_modules" / ".pnpm" / "lock.yaml").write_bytes(b"lockfileVersion: '6.0'\n")
        with self.assertRaises(SystemExit) as e:
            cm.toolkit_check(self.cfg)
        self.assertIn("not installed from its pnpm-lock.yaml", str(e.exception.code))
        (self.f.dir / "toolkit" / "node_modules" / ".pnpm" / "lock.yaml").write_bytes(PNPM_LOCK)
        cm.toolkit_check(self.cfg)
        (self.f.dir / "toolkit" / "profile" / "tools" / "check.py").write_bytes(b"ROOT = 1\n")
        with self.assertRaises(SystemExit) as e:
            cm.toolkit_check(self.cfg)
        self.assertIn("has changes", str(e.exception.code))

    def test_a_failing_git_status_is_not_a_clean_tree(self):
        real = subprocess.run

        def run(cmd, *a, **k):
            if cmd[:1] == ["git"] and "status" in cmd:
                return subprocess.CompletedProcess(cmd, 128, "", "fatal: a stand-in failure")
            return real(cmd, *a, **k)
        with mock.patch.object(cm.subprocess, "run", run):
            self.assertFalse(cm.toolkit_info(self.f.dir / "toolkit")["clean"])
            with self.assertRaises(SystemExit) as e:
                cm.toolkit_check(self.cfg)
        self.assertIn("has changes", str(e.exception.code))

    def test_the_committed_pin(self):
        with mock.patch.dict(cm.TOOLKIT_PIN, {"commit": "0" * 40}):
            with self.assertRaises(SystemExit) as e:
                cm.toolkit_check(self.cfg)
            self.assertIn("the pin is " + "0" * 40, str(e.exception.code))
        self.f.write_config(toolkitDistSha256="0" * 64)
        with self.assertRaises(SystemExit) as e:
            cm.toolkit_check(cm.Config(str(self.f.cfg_path)))
        self.assertIn("the pin committed in common.TOOLKIT_PIN", str(e.exception.code))

    def test_a_build_from_a_toolkit_other_than_the_pinned_one(self):
        recs = (self.work / "build" / "records.json").read_bytes()
        (self.f.dir / "toolkit" / "dist" / "index.js").write_bytes(b"export const other = 1;" + bytes([10]))
        code, out = self.f.build()
        self.assertEqual(code, 1, out)
        self.assertIn("the toolkit's dist/ hashes to", out)
        self.assertEqual((self.work / "build" / "records.json").read_bytes(), recs)

    def test_a_toolkit_with_changes_in_the_build_or_plan(self):
        recs = cm.load_json(self.work / "build" / "records.json")
        recs["toolkit"]["clean"] = False
        cm.write_json(self.work / "build" / "records.json", recs)
        self.write_plan(toolkit={**self.plan["toolkit"], "clean": False})
        self.prep["planSha256"] = self.plan_sha
        out = self.problems()
        self.assertIn("build/records.json was made from a toolkit checkout with changes", out)
        self.assertIn("plan/plan.json was made from a toolkit checkout with changes", out)

    def test_a_payload_changed_after_the_plan(self):
        rec = cm.load_json(self.work / "build" / "records.json")["records"][0]
        f = self.work / "build" / rec["payload"]
        f.write_bytes(f.read_bytes() + b" ")   # still JSON, and it names nothing a scan looks for
        self.assertIn(f"{rec['local_id']}: build/{rec['payload']} is not the payload plan/plan.json names",
                      self.problems())
        with self.assertRaises(SystemExit):
            pm.Run(self.cfg, None)

    def test_the_plan_the_run_sends_is_the_plan_it_checks(self):
        # prepare.json names a newer plan. The run's read of plan.json gets the older one, and any later read the
        # newer: the run stops on the bytes it read.
        old = (self.work / "plan" / "plan.json").read_bytes()
        self.write_plan(note="a newer plan")
        self.prep["planSha256"] = self.plan_sha
        cm.write_json(self.work / "prepare.json", self.prep)
        new = (self.work / "plan" / "plan.json").read_bytes()
        real, reads = pathlib.Path.read_bytes, []

        def read_bytes(p):
            if p.name == "plan.json":
                reads.append(p)
                return old if len(reads) == 1 else new
            return real(p)
        with mock.patch.object(pathlib.Path, "read_bytes", read_bytes):
            with self.assertRaises(SystemExit) as e:
                pm.Run(self.cfg, None)
        self.assertIn("is not the plan prepare.json was made from", str(e.exception.code))
        pm.Run(self.cfg, None)

    def test_a_receipts_log_with_an_unfinished_last_line(self):
        run = pm.Run(self.cfg, None)
        log = run.logs / "receipts.jsonl"
        rows = [{"step": "deploy", "event": e, "nonce": 0, "hash": "0x" + "11" * 32} for e in ("signed", "sent")]
        torn = '{"time": "2026-12-11 10:00:00 UTC", "step": "deploy", "ev'
        log.write_text("".join(json.dumps(r) + "\n" for r in rows) + torn, encoding="utf8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(run.rows(), rows)
        self.assertIn("the last line, 3, is an unfinished append and is set aside", out.getvalue())
        with contextlib.redirect_stdout(io.StringIO()) as out:
            run.log({"step": "deploy", "event": "receipt", "nonce": 0, "hash": "0x" + "11" * 32, "status": 1})
        self.assertIn("moved to receipts-torn.txt", out.getvalue())
        self.assertEqual([r["event"] for r in run.rows()], ["signed", "sent", "receipt"])
        self.assertEqual((run.logs / "receipts-torn.txt").read_text(encoding="utf8"), torn + "\n")
        # A last line that is whole but lacks its newline keeps its row.
        log.write_text("".join(json.dumps(r) + "\n" for r in rows).rstrip("\n"), encoding="utf8")
        run.log({"step": "deploy", "event": "receipt", "nonce": 0, "hash": "0x" + "11" * 32, "status": 1})
        self.assertEqual([r["event"] for r in run.rows()], ["signed", "sent", "receipt"])
        # A line that is not JSON before the last stops the run.
        log.write_text(json.dumps(rows[0]) + "\nnot JSON\n" + json.dumps(rows[1]) + "\n", encoding="utf8")
        with self.assertRaises(SystemExit) as e:
            run.rows()
        self.assertIn("receipts.jsonl line 2 is not JSON and is not the last line", str(e.exception.code))

    def test_safe_file_that_prepare_did_not_name(self):
        (self.work / "safe-tx-builder.json").write_bytes(b'{"changed": 1}')
        with self.assertRaises(SystemExit) as e:
            pm.Run(self.cfg, None)
        self.assertIn("safe-tx-builder.json is not the file prepare.json names", str(e.exception.code))

    def test_publish_day_gate(self):
        run = pm.Run(self.cfg, None)
        self.assertFalse(run.day_gate(False, "2026-12-11"))
        self.assertTrue(run.day_gate(False, "2026-12-12"))
        self.assertFalse(run.day_gate(True, "2026-12-12"))
        for change in ({"preview": True}, {"preview": None}, {"lineage": "migration"}):
            run.prep = {**self.prep, **change}
            if change.get("preview") is None:
                run.prep.pop("preview")
            with self.assertRaises(SystemExit, msg=str(change)):
                run.day_gate(False, "2026-12-11")
            self.assertFalse(run.day_gate(True, "2026-12-11"))

    def test_salt_of_another_length(self):
        self.f.write_config(salt="0x" + "00" * 31)
        with self.assertRaises(SystemExit):
            cm.Config(str(self.f.cfg_path))


class UnderRoot(unittest.TestCase):
    """scan_under_root reports, and stops on nothing, which files the index lists name Sepolia or the repository."""

    def test_report(self):
        f = Fixture()
        try:
            fb = f.dir / "files-build"
            (fb / "extra" / "media").mkdir(parents=True)
            files = {"README.md": b"On a test registry on Sepolia.\r\n", "docs/a.md": b"Plain text.\n",
                     "links.json": b'{"src": "https://github.com/6529-Collections/6529networkmuseum/blob/x"}'}
            commit = new_repo(f.dir / "catalog", files)
            png = b"\x89PNG\r\n\x1a\n" + bytes(range(256)) + b"0xaa36a7"
            (fb / "extra" / "media" / "a.png").write_bytes(png)
            lf = {k: v.replace(b"\r\n", b"\n") for k, v in files.items()}
            entry = {k: {"bytes": len(v), "cid": cm.cid_text(cm.raw_cid(v)), "sha256": hashlib.sha256(v).hexdigest()}
                     for k, v in {**lf, "media/a.png": png, "gone.md": b"x"}.items()}
            entry["docs/a.md"]["sha256"] = "0" * 64         # bytes that are not the index entry's: not read
            meta = {k: {"origin": "museum", "commit": commit} for k in files} | {
                "media/a.png": {"origin": "release-3"}, "gone.md": {"origin": "museum", "commit": "ff" * 20}}
            cm.write_json(fb / "files.json", meta)
            cm.write_json(fb / "records.json", {"museumRepo": str(f.dir / "catalog"), "museumCommit": commit})
            (f.dir / "work" / "build").mkdir(parents=True)
            cm.write_json(f.dir / "work" / "build" / "file-index.local.json", {"files": entry})
            f.write_config(filesBuild="files-build", museumRepo="catalog")
            out = cm.scan_under_root(cm.Config(str(f.cfg_path)))
            self.assertEqual((out["files"], out["read"]), (5, 3))
            self.assertEqual(out["unread"], ["docs/a.md", "gone.md"])
            self.assertEqual([(x["path"], x["match"]) for x in out["sepolia"]],
                             [("README.md", "Sepolia"), ("media/a.png", "0xaa36a7")])
            self.assertEqual(out["github"], ["links.json"])
            f.write_config(filesBuild=None, overlayBuild=None)
            out = cm.scan_under_root(cm.Config(str(f.cfg_path)))
            self.assertEqual((out["read"], len(out["unread"])), (0, 5))
        finally:
            f.close()


class Cid(unittest.TestCase):
    def test_raw_cid_names(self):
        self.assertTrue(cm.raw_cid_names(TEXT_CID, TEXT_SHA))
        self.assertFalse(cm.raw_cid_names(TEXT_CID, "0x" + "00" * 32))
        self.assertFalse(cm.raw_cid_names("QmNotBase32", TEXT_SHA))


if __name__ == "__main__":
    unittest.main()
