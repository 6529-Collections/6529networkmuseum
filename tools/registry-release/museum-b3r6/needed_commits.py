"""Lists every Museum commit the file lists of releases 3 (beta.1) and 1 to 5 (beta.3) name, and whether a clone has it;
puts each one it has on a refs/keep/ ref.
    python needed_commits.py REPO      exit 1 if any is missing"""
import json, pathlib, re, subprocess, sys
S = pathlib.Path(__file__).resolve().parent.parent
commits = {"92966f2836ebf2af06edfe0fe2cff25041307c92", "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3",
           "fd33769fcba051c42bc8bbd54112de08b257f08b"}
for f in ["museum-r3/build/files.json", "museum-r3/build/folders.json", "museum-b3/build/files.json", "museum-b3/build/folders.json",
          "museum-b3r2/build/files.json", "museum-b3r2/build/folders.json",
          "museum-b3r3/build/files.json", "museum-b3r3/build/folders.json",
          "museum-b3r4/build/files.json", "museum-b3r4/build/folders.json",
          "museum-b3r5/build/files.json", "museum-b3r5/build/folders.json"]:
    s = (S / f).read_text(encoding="utf8")
    commits |= set(re.findall(r'"commit": "([0-9a-f]{40})"', s)) | set(re.findall(r'at/([0-9a-f]{40})/', s))
missing = []
for c in sorted(commits):
    r = subprocess.run(["git", "-C", sys.argv[1], "cat-file", "-t", c], capture_output=True, text=True)
    print(c, r.stdout.strip() or "MISSING")
    if r.stdout.strip() != "commit":
        missing.append(c)
    else:
        # The builder looks for cited files only on refs (git log --all): keep every needed commit on a ref,
        # so a fresh clone that lacks a deleted branch still finds the files that branch held.
        subprocess.run(["git", "-C", sys.argv[1], "update-ref", f"refs/keep/{c}", c], check=True)
sys.exit(1 if missing else 0)
