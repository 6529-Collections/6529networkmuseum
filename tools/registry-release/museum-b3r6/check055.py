"""The profile checker of toolkit v0.5.5 (S/toolkit-0.5.5-r2/profile/tools/check.py, tag v0.5.5, 1a74934), in a
process of its own so that no other copy of the profile tools is on its path. Reads a JSON list of
{"envelope": {...}, "payload": "PATH"} from the file given, checks each payload's bytes under its envelope, and
prints a JSON object {"checked": N, "errors": {PATH: [[code, message], ...]}}.

    python check055.py JOBS.json"""
import json, pathlib, sys

S = pathlib.Path(__file__).resolve().parent.parent
PROFILE = S / "toolkit-0.5.5-r2" / "profile"
sys.path[:0] = [str(PROFILE / "tools")]
import check  # noqa: E402

assert pathlib.Path(check.__file__).resolve().parent == (PROFILE / "tools").resolve(), check.__file__
jobs = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))
errors = {}
for j in jobs:
    p = json.loads(pathlib.Path(j["payload"]).read_bytes())
    errs, _ = check.check_example({"envelope": j["envelope"], "payload": p}, PROFILE)
    if errs:
        errors[j["payload"]] = [list(e) for e in errs[:5]]
print(json.dumps({"checked": len(jobs), "checker": str(PROFILE / "tools" / "check.py"), "errors": errors}))
