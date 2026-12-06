"""Runs toolkit v0.5.5's own examples/verify-release.mjs, unmodified, from S/toolkit-0.5.5-r2 (tag v0.5.5,
1a74934), with IPFS_GATEWAYS pointed at gateway.mjs, a local stand-in that serves the given builds' bytes by CID
(nothing is pinned yet in a dry run). Every byte is still checked against the chain and the CIDs. Sends nothing.

  python verify_release.py --rpc URL --release N [--block B] [--files] [--port 8591] BUILD CHAIN [BUILD CHAIN ...]

Exits with verify-release's exit code; prints its output."""
import argparse, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
TK = S / "toolkit-0.5.5-r2"
ap = argparse.ArgumentParser()
ap.add_argument("--rpc", required=True)
ap.add_argument("--release", required=True)
ap.add_argument("--block")
ap.add_argument("--files", action="store_true")
ap.add_argument("--port", type=int, default=8591)
ap.add_argument("--registry", default="0xD21b24aE64D82685B0752db11Fe6af473999A55C")
ap.add_argument("dirs", nargs="+")
a = ap.parse_args()
import socket  # noqa: E402
with socket.socket() as so:            # a gateway left by an earlier run would serve in place of this one
    if so.connect_ex(("127.0.0.1", a.port)) == 0:
        sys.exit(f"port {a.port} is in use: stop what listens there first")
gw = subprocess.Popen(["node", str(HERE / "gateway.mjs"), str(a.port), *a.dirs], stdout=subprocess.PIPE, text=True)
try:
    print(gw.stdout.readline().strip(), flush=True)
    env = {**os.environ, "CHAIN_ID": "11155111", "RPC_URL": a.rpc, "REGISTRY": a.registry, "RELEASE": str(a.release),
           "IPFS_GATEWAYS": f"http://127.0.0.1:{a.port}"}
    if a.block:
        env["BLOCK"] = str(a.block)
    else:
        env.pop("BLOCK", None)
    v = subprocess.run(["node", str(TK / "examples" / "verify-release.mjs"), *(["--files"] if a.files else [])], env=env,
                       capture_output=True, text=True, cwd=str(TK))
    print(v.stdout.strip(), flush=True)
    if v.stderr.strip():
        print(v.stderr.strip()[-1500:], flush=True)
    code = v.returncode
finally:
    gw.terminate()
    try:
        gw.wait(10)
    except subprocess.TimeoutExpired:
        gw.kill()
sys.exit(code)
