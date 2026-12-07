"""The Wave vote tallies of 6 December 2026: the manifest hashes every file, and the tallies derive again from the
retained API answers alone, byte for byte."""

import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "evidence" / "wave-vote-tallies-2026-12-06"
SCRIPT = ROOT / "scripts" / "acquire_wave_vote_tallies.py"


def load_script():
    sys.path.insert(0, str(SCRIPT.parent))
    try:
        spec = importlib.util.spec_from_file_location("acquire_wave_vote_tallies", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(SCRIPT.parent))


class WaveVoteTallies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((PACKAGE / "manifest.json").read_text(encoding="utf-8"))
        cls.tallies = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (PACKAGE / "tallies").glob("*.json")}

    def test_manifest_hashes_every_file(self):
        listed = {e["path"]: e for e in self.manifest["entries"]}
        on_disk = {p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob("*") if p.is_file()} - {
            "manifest.json", "README.md", "review.json"}
        self.assertEqual(set(listed), on_disk)
        for rel, e in listed.items():
            data = (PACKAGE / rel).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), e["sha256"], rel)
            self.assertEqual(len(data), e["size"], rel)
            if rel.startswith("raw/"):
                self.assertTrue(e["url"].startswith("https://api.6529.io/api/"), rel)
                self.assertEqual(e["status"], 200, rel)

    def test_one_tally_per_wave_vote_decision(self):
        script = load_script()
        decisions = {d["decision"] for d in script.decisions(ROOT)}
        self.assertEqual(len(decisions), 36)
        self.assertEqual(set(self.tallies), decisions)

    def test_tallies_derive_again_from_raw(self):
        script = load_script()
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / PACKAGE.name
            shutil.copytree(PACKAGE / "raw", copy / "raw")
            shutil.copy(PACKAGE / "manifest.json", copy / "manifest.json")
            script.write(copy, script.decisions(ROOT), {})
            for name in [p.name for p in (PACKAGE / "tallies").glob("*.json")]:
                self.assertEqual((copy / "tallies" / name).read_bytes(), (PACKAGE / "tallies" / name).read_bytes(),
                                 name)
            self.assertEqual((copy / "summary.json").read_bytes(), (PACKAGE / "summary.json").read_bytes())
            self.assertEqual((copy / "manifest.json").read_bytes(), (PACKAGE / "manifest.json").read_bytes())

    def test_totals_are_the_sums_of_the_list(self):
        for name, t in self.tallies.items():
            r = t["result"]
            self.assertEqual(r["for"], sum(v["counted"] for v in r["voters"] if v["direction"] == "for"), name)
            self.assertEqual(r["against"], sum(v["counted"] for v in r["voters"] if v["direction"] == "against"),
                             name)
            self.assertEqual(r["voters_listed"], len(r["voters"]), name)
            for v in r["voters"]:
                self.assertIn(v["direction"], ("for", "against", "withdrawn"), name)
                if v["direction"] == "withdrawn":
                    self.assertEqual((v["counted"], v["cast"]), (0, 0), name)
            self.assertEqual(r["voter_count"], sum(1 for v in r["voters"] if v["counted"]), name)
            if "decision_time" in r:
                self.assertEqual(r["recompute"]["matching"], r["recompute"]["checked"], name)
                self.assertEqual(r["recompute"]["checked"], len(r["voters"]), name)

    def test_max_pain(self):
        r = self.tallies["6529NM-GOV-1336667"]["result"]
        self.assertEqual((r["decision_time"], r["voters_listed"], r["for"], r["against"], r["vote_total"]),
                         ("2026-08-27T18:30:18.491Z", 25, 97_358_432, 0, 97_358_417))
        late = next(v for v in r["voters"] if v["handle"] == "SunRunner")
        self.assertEqual((late["cast"], late["counted"]), (4_195_555, 526_707))

    def test_undecided_vote_has_no_decision_time(self):
        r = self.tallies["6529NM-GOV-1052714"]["result"]
        self.assertEqual(r["drop_type"], "ACTIVE")
        self.assertNotIn("decision_time", r)
        self.assertTrue(r["voting_open"])


if __name__ == "__main__":
    unittest.main()
