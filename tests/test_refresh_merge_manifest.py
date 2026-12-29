"""Check manifest conflict handling before the full validation suite runs."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import refresh_merge_manifest as repair  # noqa: E402


class RefreshManifestTests(unittest.TestCase):
    def test_rejects_missing_extra_deleted_and_link_conflicts(self):
        entries = b"".join(
            b"100644 abc " + stage + b"\t" + repair.MANIFEST.as_posix().encode() + b"\0"
            for stage in (b"1", b"2", b"3")
        )
        repair.check_conflicts(entries)
        for invalid in (
            b"",
            entries + b"100644 abc 2\tother.md\0",
            entries.split(b"\0", 1)[1],
            entries.replace(b"100644", b"120000"),
        ):
            with self.subTest(entries=invalid), self.assertRaises(ValueError):
                repair.check_conflicts(invalid)

    def test_rebuild_requires_matching_merge_and_leaves_index_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / "pr"
            trusted = root.parent / "trusted"
            target = root / repair.MANIFEST
            target.parent.mkdir(parents=True)

            def git(*args):
                return repair.git(root, "-c", "user.name=Test", "-c", "user.email=test@example.org", *args)

            git("init", "-q")

            def commit(text):
                target.write_text(text, encoding="utf-8")
                git("add", "--", repair.MANIFEST.as_posix())
                git("-c", "commit.gpgsign=false", "commit", "-qm", text)

            commit("original")
            git("checkout", "-qb", "incoming-main")
            commit("incoming")
            git("clone", "-q", "--no-local", ".", str(trusted))
            git("checkout", "-qb", "contribution", "HEAD^")
            commit("contribution")
            with self.assertRaises(subprocess.CalledProcessError):
                git("merge", "incoming-main")
            before = git("ls-files", "--unmerged")
            with patch.object(repair, "make_manifest", return_value={"merged": True}) as build:
                with patch.object(repair, "REPO_ROOT", root):
                    with self.assertRaises(ValueError):
                        repair.refresh(root)
                repair.git(trusted, "checkout", "-q", "HEAD^")
                with patch.object(repair, "REPO_ROOT", trusted):
                    with self.assertRaises(ValueError):
                        repair.refresh(root)
                    build.assert_not_called()
                    repair.git(trusted, "checkout", "-q", "incoming-main")
                    extra = root / "requirements-dev.txt"
                    extra.write_text("local file", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "unrelated local"):
                        repair.refresh(root)
                    git("add", "requirements-dev.txt")
                    with self.assertRaisesRegex(ValueError, "generator"):
                        repair.refresh(root)
                    build.assert_not_called()
                    git("rm", "--cached", "-q", "requirements-dev.txt")
                    extra.unlink()
                    repair.refresh(root)
            self.assertIn('"merged": true', target.read_text(encoding="utf-8"))
            self.assertTrue(before)
            self.assertEqual(before, git("ls-files", "--unmerged"))
