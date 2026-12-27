"""Lists every Museum commit the file lists of releases 3 (beta.1) and 1 to 16 (beta.3) name (every 40-hex string under a
"commit" key, and every at/<sha>/ path), and whether a clone has it; puts each one it has on a refs/keep/ ref.
    python needed_commits.py REPO      exit 1 if any is missing"""
import json, pathlib, re, subprocess, sys
S = pathlib.Path(__file__).resolve().parent.parent


def under_commit(o, inside=False):
    """Every 40-hex string at or below a "commit" key."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from under_commit(v, inside or k == "commit")
    elif isinstance(o, list):
        for v in o:
            yield from under_commit(v, inside)
    elif inside and isinstance(o, str) and re.fullmatch(r"[0-9a-fA-F]{40}", o):
        yield o.lower()


commits = {"92966f2836ebf2af06edfe0fe2cff25041307c92", "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3",
           "fd33769fcba051c42bc8bbd54112de08b257f08b"}
for f in ["museum-r3/build/files.json", "museum-r3/build/folders.json", "museum-b3/build/files.json", "museum-b3/build/folders.json",
          "museum-b3r2/build/files.json", "museum-b3r2/build/folders.json",
          "museum-b3r3/build/files.json", "museum-b3r3/build/folders.json",
          "museum-b3r4/build/files.json", "museum-b3r4/build/folders.json",
          "museum-b3r5/build/files.json", "museum-b3r5/build/folders.json",
          "museum-b3r6/build/files.json", "museum-b3r6/build/folders.json",
          "museum-b3r7/build/files.json", "museum-b3r7/build/folders.json",
          "museum-b3r8/build/files.json", "museum-b3r8/build/folders.json",
          "museum-b3r9/build/files.json", "museum-b3r9/build/folders.json",
          "museum-b3r10/build/files.json", "museum-b3r10/build/folders.json",
          "museum-b3r11/build/files.json", "museum-b3r11/build/folders.json",
          "museum-b3r12/build/files.json", "museum-b3r12/build/folders.json",
          "museum-b3r13/build/files.json", "museum-b3r13/build/folders.json",
          "museum-b3r14/build/files.json", "museum-b3r14/build/folders.json",
          "museum-b3r15/build/files.json", "museum-b3r15/build/folders.json",
          "museum-b3r16/build/files.json", "museum-b3r16/build/folders.json"]:
    s = (S / f).read_text(encoding="utf8")
    commits |= set(under_commit(json.loads(s))) | set(re.findall(r'at/([0-9a-f]{40})/', s))
missing = []
for c in sorted(commits):
    r = subprocess.run(["git", "-C", sys.argv[1], "cat-file", "-t", c], capture_output=True, text=True)
    print(c, r.stdout.strip() or "MISSING")
    if r.stdout.strip() != "commit":
        missing.append(c)
    else:
        # sha_check.history_match looks for cited files only in the history of the release's commit and of
        # refs/keep/ (git log <tip> --glob=refs/keep): keep every needed commit on a ref, so a fresh clone that
        # lacks a deleted branch still finds the files that branch held.
        subprocess.run(["git", "-C", sys.argv[1], "update-ref", f"refs/keep/{c}", c], check=True)
sys.exit(1 if missing else 0)
