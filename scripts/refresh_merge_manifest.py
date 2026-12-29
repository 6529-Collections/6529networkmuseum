"""Rebuild the release manifest during a merge of trusted main into a reviewed PR."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from generate_manifest import OUTPUT, REPO_ROOT, make_manifest, write_pretty

MANIFEST = OUTPUT.relative_to(REPO_ROOT)


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args])


def check_conflicts(entries: bytes) -> None:
    expected = [(b"100644", stage, MANIFEST.as_posix().encode()) for stage in (b"1", b"2", b"3")]
    actual = []
    for entry in entries.split(b"\0"):
        if entry:
            metadata, path = entry.split(b"\t", 1)
            mode, _, stage = metadata.split()
            actual.append((mode, stage, path))
    if actual != expected:
        raise ValueError("Expected a single modify/modify conflict in the release manifest.")


def refresh(root: Path) -> None:
    if root == REPO_ROOT or git(root, "rev-parse", "--show-prefix").strip():
        raise ValueError("Supply the root of a separate PR worktree.")
    if git(root, "rev-parse", "--verify", "MERGE_HEAD") != git(REPO_ROOT, "rev-parse", "HEAD"):
        raise ValueError("Merge the exact commit from the trusted checkout.")
    check_conflicts(git(root, "ls-files", "--unmerged", "-z"))
    if (git(root, "diff-files", "--name-only", "-z", "--", ".", f":(exclude){MANIFEST.as_posix()}")
            or git(root, "ls-files", "--others", "--exclude-standard", "-z")):
        raise ValueError("Use a fresh merge worktree without unrelated local files or edits.")
    if git(root, "diff", "--cached", "--name-only", "MERGE_HEAD", "--",
           "scripts/generate_manifest.py", "scripts/canonical.py", "requirements-dev.txt"):
        raise ValueError("Review changes to the manifest generator or its dependencies separately.")
    target = root / MANIFEST
    if target.resolve(strict=True) != target or not target.is_file():
        raise ValueError("The manifest must be a regular file under the PR worktree.")
    manifest = make_manifest(root)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        draft = Path(directory) / target.name
        write_pretty(draft, manifest)
        os.replace(draft, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("worktree", type=Path)
    args = parser.parse_args()
    try:
        refresh(args.worktree.resolve(strict=True))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print("Review the rebuilt manifest, stage it and finish the merge. Run validation on the new head.")
