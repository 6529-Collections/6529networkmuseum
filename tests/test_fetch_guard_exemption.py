"""The fetch guard's exemption for the registry release pipeline: scripts/safe_fetch.py and tools/registry-release/
are the only exempt paths, and no Python file outside tools/registry-release/ may import from it or load code from
it."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
sys.path.append(str(REPO_ROOT / "scripts"))

import check_fetch_guard as guard  # noqa: E402

NETWORK_SOURCE = "import urllib.request\nurllib.request.urlopen('https://example.test')\n"
REACH_BACK = "tools/registry-release/"
# The pipeline's module names as published for release 6; the guard must know every one.
RELEASE_6_MODULES = (
    "build_r4", "build_b3", "build_rel6", "build_v12", "fieldmap", "check055", "ipfs_fetch", "sha_check", "unixfs",
    "review_checks", "rel6_checks", "current", "needed_commits", "plan_r6", "batches_r6", "sim_r6", "full_sim_r6",
    "fork_sim_r6", "pin_r6", "verify_release",
)

# Each source reaches into tools/registry-release/ from outside it.
REACH_BACK_SOURCES = {
    "sys_path_insert": "import sys\nsys.path.insert(0, 'tools/registry-release/museum-b3r6')\n",
    "sys_path_append_joined": (
        "import sys\nfrom pathlib import Path\nROOT = Path(__file__).resolve().parents[1]\n"
        "PIPELINE = ROOT / 'tools' / 'registry-release'\nsys.path.append(str(PIPELINE / 'museum-b3r6'))\n"
    ),
    "sys_path_extend": "import sys\nsys.path.extend(['tools/registry-release/museum-b3r6-chain'])\n",
    "sys_path_slice": "import sys\nsys.path[:0] = ['tools/registry-release/museum-b3r6']\n",
    "sys_path_augmented": "import sys\nsys.path += ['tools/registry-release']\n",
    "sys_path_imported_name": "from sys import path\npath.insert(0, 'tools/registry-release/museum-b3r6')\n",
    "sys_path_windows_case": "import sys\nsys.path.insert(0, r'Tools\\Registry-Release\\museum-b3r6')\n",
    "sys_path_later_release": "import sys\nsys.path.insert(0, 'tools/registry-release/museum-b3r7')\n",
    "site_dir": "import site\nsite.addsitedir('tools/registry-release/museum-b3r6')\n",
    "import_module": "import importlib\nimportlib.import_module('build_r4')\n",
    "import_module_dotted": "import importlib\nimportlib.import_module('tools.registry_release.museum_b3r6.plan_r6')\n",
    "spec_from_file_location": (
        "import importlib.util\n"
        "spec = importlib.util.spec_from_file_location('b', 'tools/registry-release/museum-b3r6/build_r4.py')\n"
    ),
    "spec_by_module_file_name": "import importlib.util\nspec = importlib.util.spec_from_file_location('s', 'copy/sha_check.py')\n",
    "source_file_loader": (
        "from importlib.machinery import SourceFileLoader\n"
        "SourceFileLoader('u', 'tools/registry-release/museum-b3r6/unixfs.py')\n"
    ),
    "run_path": "import runpy\nrunpy.run_path('tools/registry-release/museum-b3r6/current.py')\n",
    "dunder_import": "__import__('unixfs')\n",
    "exec_file": "exec(open('tools/registry-release/make_rel7.py').read())\n",
    "subprocess": (
        "import subprocess\nimport sys\n"
        "subprocess.run([sys.executable, 'tools/registry-release/museum-b3r6/build_r4.py'], check=True)\n"
    ),
    "pythonpath": "import os\nos.environ['PYTHONPATH'] = 'tools/registry-release/museum-b3r6'\n",
    "pythonpath_setdefault": "import os\nos.environ.setdefault('PYTHONPATH', 'tools/registry-release/museum-b3r6-chain')\n",
    "tools_package": "import tools.registry_release\n",
    "from_tools_package": "from tools import registry_release\n",
    "release_folder_module": "import museum_b3r6.build_r4\n",
}

# Each source names the directory or a similar name without importing from it or loading code from it.
CLEAN_SOURCES = {
    "docstring": '"""Mentions tools/registry-release/ and build_r4.py in prose."""\n',
    "expected_paths": "from pathlib import Path\nEXPECTED = (Path('scripts/safe_fetch.py'), Path('tools/registry-release'))\n",
    "scripts_on_path": (
        "import sys\nfrom pathlib import Path\nSCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'\n"
        "sys.path.append(str(SCRIPTS))\n"
    ),
    "unrelated_process": "import subprocess\nsubprocess.run(['git', 'status', '--short'], check=True)\n",
    "similar_module_names": "import currency\nimport toolsets\nfrom sha_checker import digest\nfrom unixfs_codec import node\n",
}


class FetchGuardExemptionTest(unittest.TestCase):
    def temporary_root(self) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="museum-fetch-guard-exemption-")
        self.addCleanup(temporary.cleanup)
        return Path(temporary.name)

    @staticmethod
    def write(root: Path, relative: str, source: str) -> Path:
        path = root.joinpath(*relative.split("/"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")
        return path

    def test_exactly_two_paths_are_exempt(self) -> None:
        self.assertEqual((Path("scripts/safe_fetch.py"), Path("tools/registry-release")), guard.EXEMPT_PATHS)
        self.assertEqual(Path("scripts/safe_fetch.py"), guard.APPROVED_MODULE)
        self.assertEqual(Path("tools/registry-release"), guard.EXEMPT_DIRECTORY)

    def test_network_calls_pass_only_at_the_exempt_paths(self) -> None:
        cases = {
            "scripts/safe_fetch.py": True,
            "tools/registry-release/build.py": True,
            "tools/registry-release/museum-b3r6-chain/pin_r6.py": True,
            "tools/registry-release/a/b/c.py": True,
            "scripts/safe_fetch_copy.py": False,
            "scripts/sub/safe_fetch.py": False,
            "tools/build.py": False,
            "tools/registry-release-extra/build.py": False,
            "tools/registry-releases/build.py": False,
            "tools/registry_release/build.py": False,
            "tools/Registry-Release/build.py": False,
            "registry-release/build.py": False,
            "other/tools/registry-release/build.py": False,
            "scripts/tools/registry-release/build.py": False,
            "tests/registry-release/build.py": False,
        }
        for relative, exempt in cases.items():
            with self.subTest(relative=relative):
                self.assertEqual(exempt, guard.is_exempt(Path(relative)))
                root = self.temporary_root()
                path = self.write(root, relative, NETWORK_SOURCE)
                violations = guard.scan_file(path, root)
                self.assertEqual(exempt, violations == [], violations)

    def test_tree_scan_reports_every_file_outside_the_exempt_paths(self) -> None:
        root = self.temporary_root()
        exempt = ["scripts/safe_fetch.py", "tools/registry-release/x.py", "tools/registry-release/museum-b3r6/y.py"]
        flagged = ["scripts/x.py", "tools/x.py", "tools/registry-release-extra/x.py", "other/tools/registry-release/x.py"]
        for relative in exempt + flagged:
            self.write(root, relative, NETWORK_SOURCE)
        reported = {violation.split(":", 1)[0].replace("\\", "/") for violation in guard.scan_tree(root)}
        self.assertEqual(set(flagged), reported)

    def test_guard_knows_every_release_6_module(self) -> None:
        self.assertLessEqual(set(RELEASE_6_MODULES) | {"make_rel7"}, guard.PIPELINE_MODULES)

    def test_imports_of_pipeline_modules_fail_outside_the_directory(self) -> None:
        templates = (
            "import {name}\n",
            "import {name} as alias\n",
            "from {name} import something\n",
            "from . import {name}\n",
            "from package import {name}\n",
            "def later():\n    import {name}\n",
        )
        root = self.temporary_root()
        for name in RELEASE_6_MODULES:
            for template in templates:
                source = template.format(name=name)
                with self.subTest(source=source):
                    path = self.write(root, "scripts/reach.py", source)
                    violations = guard.scan_file(path, root)
                    self.assertTrue(any(REACH_BACK in violation for violation in violations), violations)

    def test_code_loading_from_the_directory_fails(self) -> None:
        root = self.temporary_root()
        for name, source in REACH_BACK_SOURCES.items():
            for relative in ("scripts/reach.py", "tests/test_reach.py", "scripts/safe_fetch.py"):
                with self.subTest(name=name, relative=relative):
                    path = self.write(root, relative, source)
                    violations = guard.scan_file(path, root)
                    self.assertTrue(any(REACH_BACK in violation for violation in violations), violations)

    def test_a_later_release_module_is_covered_by_its_file_name(self) -> None:
        root = self.temporary_root()
        self.write(root, "tools/registry-release/museum-b3r7/build_rel7.py", NETWORK_SOURCE)
        self.write(root, "scripts/reach.py", "import build_rel7\n")
        self.assertIn("build_rel7", guard.pipeline_modules(root))
        violations = guard.scan_tree(root)
        self.assertEqual(1, len(violations), violations)
        self.assertIn(REACH_BACK, violations[0])

    def test_naming_the_directory_without_loading_from_it_passes(self) -> None:
        root = self.temporary_root()
        for name, source in CLEAN_SOURCES.items():
            with self.subTest(name=name):
                path = self.write(root, "scripts/clean.py", source)
                self.assertEqual([], guard.scan_file(path, root))

    def test_main_exits_one_on_a_reach_back(self) -> None:
        root = self.temporary_root()
        self.write(root, "scripts/reach.py", "import build_rel6\n")
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(1, guard.main(["--root", str(root)]))
        self.assertIn(REACH_BACK, errors.getvalue())

    def test_repository_has_no_reach_back(self) -> None:
        self.assertEqual([], guard.scan_tree(REPO_ROOT))

    def test_no_repository_module_outside_the_directory_shares_a_pipeline_name(self) -> None:
        modules = guard.pipeline_modules(REPO_ROOT)
        clashes = sorted(
            path.relative_to(REPO_ROOT).as_posix()
            for path in REPO_ROOT.rglob("*.py")
            if path.stem in modules
            and not guard.is_exempt_directory(path.relative_to(REPO_ROOT))
            and not any(part in {".git", "__pycache__", ".venv", "venv"} for part in path.parts)
        )
        self.assertEqual([], clashes)


if __name__ == "__main__":
    unittest.main()
