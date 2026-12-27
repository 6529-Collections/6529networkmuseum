"""Copies the release 17 builder into a pair of folders of its own, so that a build of the catalog for a later mainnet
release leaves release 17's build folders as they are. Runs nothing on any network and builds nothing.

    python copy_builder.py --from S/museum-b3r17 --name museum-m2

The scripts and their inputs come from this checkout: ../museum-b3r17/ and ../museum-b3r17-chain/, with the fixes
made after mainnet release 2 (../README.md, Fixes after mainnet release 2). From the release 17 build folder beside
the earlier releases' folders (S), --from, the copy takes only the IPFS cache and src/, as a bare clone that shares
its objects. Code left in --from is never copied, so a builder folder without those fixes cannot be the template.
The copy is S/<name>/ and S/<name>-chain/. Build output and logs are not copied. Four scripts name the chain folder
and one names the build folder; each such name moves to the copy, and every other line stays as this checkout
holds it. The script stops if either folder exists, or if a text it replaces is not there as often as it expects.
A copy that stops partway is removed.

Then, from S/<name>/ in Git Bash:

    ./build_r17.sh <commit> [<local repository holding the commit>]

builds the catalog at the commit into S/<name>/build/ against the Sepolia registry's state, as release 17's build
did; nothing is sent to Sepolia. build_next.py reads that build."""
from __future__ import annotations

import argparse
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
CODE, CODE_CHAIN = HERE.parent / "museum-b3r17", HERE.parent / "museum-b3r17-chain"   # the copy's scripts and inputs
# The files build_r17.sh runs or reads, as ../museum-b3r17/ and ../museum-b3r17-chain/ publish them.
BUILD_FILES = ["aat_terms.json", "blocktimes.json", "build_b3.py", "build_r17.sh", "build_r4.py", "build_rel17.py",
               "build_v12.py", "chainfacts.json", "check055.py", "current.py", "fileindex.mjs", "ipfs_fetch.py",
               "needed_commits.py", "rel17_checks.py", "review_checks.py", "reviewed-external-cids.json",
               "sha_check.py", "unixfs.py"]
CHAIN_FILES = ["beta3_state.mjs", "chain_state.mjs", "plan_r17.py", "registrations_r17.mjs"]


def edits(name: str) -> dict[str, list[tuple[str, str, int]]]:
    """For each file of the copy, the texts that name release 17's own folders, what they become, and how often each
    occurs."""
    chain = f"{name}-chain"
    return {
        "build_r17.sh": [('CHAIN="$HERE/../museum-b3r17-chain"', f'CHAIN="$HERE/../{chain}"', 1)],
        "build_rel17.py": [('STATE = S / "museum-b3r17-chain" / "beta3-state.json"',
                            f'STATE = S / "{chain}" / "beta3-state.json"', 1),
                           ("../museum-b3r17-chain/beta3_state.mjs", f"../{chain}/beta3_state.mjs", 1)],
        "current.py": [('(S / "museum-b3r17-chain" / "chain-state.json")', f'(S / "{chain}" / "chain-state.json")', 1)],
        "rel17_checks.py": [('CHAIN = S / "museum-b3r17-chain"', f'CHAIN = S / "{chain}"', 1),
                            ("(build/, ../museum-b3r17-chain)", f"(build/, ../{chain})", 1)],
        "plan_r17.py": [('BUILD = S / "museum-b3r17" / "build"', f'BUILD = S / "{name}" / "build"', 1),
                        ('sys.path.insert(0, str(S / "museum-b3r17"))', f'sys.path.insert(0, str(S / "{name}"))', 1),
                        ("Reads museum-b3r17/build (", f"Reads {name}/build (", 1)],
    }


def copy_into(A: pathlib.Path, B: pathlib.Path, BC: pathlib.Path, todo: dict) -> str:
    """The copy itself, into the empty folders B and BC: the scripts and inputs from this checkout, the IPFS cache and
    src/ from A. Returns src's origin. Stops (SystemExit) if a file of the copy still names release 17's folders."""
    for f in BUILD_FILES:
        shutil.copy2(CODE / f, B / f)
    for f in CHAIN_FILES:
        shutil.copy2(CODE_CHAIN / f, BC / f)
    for path, s in todo.items():
        path.write_bytes(s.encode("utf8"))
    shutil.copytree(A / "ipfs-cache", B / "ipfs-cache")
    origin = subprocess.run(["git", "-C", str(A / "src"), "remote", "get-url", "origin"], capture_output=True,
                            text=True, check=True).stdout.strip()
    subprocess.run(["git", "clone", "-q", "--bare", "--shared", str(A / "src"), str(B / "src")], check=True)
    subprocess.run(["git", "-C", str(B / "src"), "remote", "set-url", "origin", origin], check=True)
    left = [f"{p.parent.name}/{p.name}" for p in list(B.glob("*.py")) + list(B.glob("*.mjs")) + list(B.glob("*.sh"))
            + list(BC.glob("*")) if p.is_file() and "museum-b3r17" in p.read_bytes().decode("utf8", "replace")]
    if left:
        sys.exit(f"STOP: the copy still names release 17's folders in {left}")
    return origin


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--from", dest="src", required=True,
                    help="the release 17 build folder, S/museum-b3r17, for its IPFS cache and src/")
    ap.add_argument("--name", required=True, help="the copy's folder name, such as museum-m2")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.name) or a.name.endswith("-chain"):
        sys.exit(f"STOP: {a.name}: a folder name of lower-case letters, digits and hyphens, not ending in -chain")
    A = pathlib.Path(a.src).resolve()
    B, BC = A.with_name(a.name), A.with_name(a.name + "-chain")
    for p in [CODE / f for f in BUILD_FILES] + [CODE_CHAIN / f for f in CHAIN_FILES]:
        if not p.is_file():
            sys.exit(f"STOP: {p} is missing: this checkout holds no release 17 builder")
    for p in (A / "src", A / "ipfs-cache"):
        if not p.is_dir():
            sys.exit(f"STOP: {p} is missing: --from names no release 17 build folder")
    if B.exists() or BC.exists():
        sys.exit(f"STOP: {B} or {BC} exists already")
    # Every text is checked before anything is written.
    todo = {}
    for fname, reps in edits(a.name).items():
        folder = BC if fname in CHAIN_FILES else B
        src = (CODE_CHAIN if folder == BC else CODE) / fname
        s = src.read_bytes().decode("utf8")
        for old, new, n in reps:
            if s.count(old) != n:
                sys.exit(f"STOP: {src.name} holds {s.count(old)} of {old!r}, not {n}")
            s = s.replace(old, new)
        todo[folder / fname] = s
    made = []
    try:
        for folder in (B, BC):
            folder.mkdir()          # FileExistsError if another run made it since the check above
            made.append(folder)
        origin = copy_into(A, B, BC, todo)
    except BaseException:
        # a copy that stopped partway is removed, so that the next run is not stopped by its folders; only the
        # folders this run made (review fix, release 2 on mainnet: another run's are left as they are)
        for folder in made:
            shutil.rmtree(folder, ignore_errors=True)
        raise
    print(f"{B.name}/ and {BC.name}/: {len(BUILD_FILES)} and {len(CHAIN_FILES)} files from {CODE.parent}, the IPFS "
          f"cache, and src/ sharing {A.name}/src's objects (origin {origin})")
    print(f"next, from {B} in Git Bash: ./build_r17.sh <commit> [<local repository holding it>]")


if __name__ == "__main__":
    main()
