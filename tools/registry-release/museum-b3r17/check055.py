"""The profile checker of toolkit v0.7.2 (S/toolkit-0.7.2/profile/tools/check.py, tag v0.7.2, bec0b1d), in a
process of its own so that no other copy of the profile tools is on its path. Reads a JSON list of
{"envelope": {...}, "payload": "PATH"} from the file given, checks each payload's bytes under its envelope, and
prints a JSON object {"checked": N, "errors": {PATH: [[code, message], ...]}}. (The name is kept: build_rel10.py
runs check055.py.)

    python check055.py JOBS.json"""
import json, pathlib, sys

if not __debug__:
    sys.exit("run without -O")

S = pathlib.Path(__file__).resolve().parent.parent
PROFILE = S / "toolkit-0.7.2" / "profile"
sys.path[:0] = [str(PROFILE / "tools")]
import check  # noqa: E402

if pathlib.Path(check.__file__).resolve().parent != (PROFILE / "tools").resolve():
    sys.exit(f"the profile checker came from {check.__file__}, not {PROFILE / 'tools'}")
jobs = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))
errors = {}
for j in jobs:
    p = json.loads(pathlib.Path(j["payload"]).read_bytes())
    errs, _ = check.check_example({"envelope": j["envelope"], "payload": p}, PROFILE)
    if errs:
        errors[j["payload"]] = [list(e) for e in errs[:5]]
print(json.dumps({"checked": len(jobs), "checker": str(PROFILE / "tools" / "check.py"), "errors": errors}))
