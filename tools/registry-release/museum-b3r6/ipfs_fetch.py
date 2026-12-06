"""Reads, from public IPFS gateways, the bytes of each IPFS reference the SHA-256 check could not resolve from
the build (third-party token metadata inside an artist's or platform's IPFS folder), and records only their
SHA-256 in ipfs-cache/sha256.json, which sha_check.Resolver consults. Keeps no bytes; uploads nothing.
Eight reads at a time, 25 s each, the cache saved as it goes.

    python ipfs_fetch.py SHA_CHECK_JSON"""
import hashlib
import json
import os
import pathlib
import sys
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sha_check  # noqa: E402

CACHE = HERE / "ipfs-cache" / "sha256.json"
# README: MUSEUM_IPFS_GATEWAYS, comma-separated, tried in order
GATEWAYS = os.environ.get("MUSEUM_IPFS_GATEWAYS", "https://ipfs.io/ipfs/,https://dweb.link/ipfs/,"
                          "https://gateway.pinata.cloud/ipfs/,https://media.6529.io/ipfs/").split(",")

rows = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))
CACHE.parent.mkdir(exist_ok=True)
cache = json.loads(CACHE.read_text(encoding="utf8")) if CACHE.exists() else {}
want = sorted({(c[0] + ("/" + c[1] if c[1] else "")) for r in rows if r["result"] == "unresolved"
               for c in [sha_check.cid_in(r["ref"])] if c} - set(cache))
lock = threading.Lock()
failed = []


def one(key):
    last = ""
    for gw in GATEWAYS:
        try:
            req = urllib.request.Request(gw + key, headers={"user-agent": "provenance-sha-check"})
            with urllib.request.urlopen(req, timeout=240) as resp:
                b = resp.read(64 << 20)
            with lock:
                cache[key] = hashlib.sha256(b).hexdigest()
                CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf8")
            return
        except Exception as e:
            last = f"{gw}: {e}"
    with lock:
        failed.append((key, last))


with ThreadPoolExecutor(8) as ex:
    list(ex.map(one, want))
print(f"{len(want)} IPFS references to read; {len(cache)} in the cache; {len(failed)} failed")
for k, e in failed[:20]:
    print("  ", k, e[:140])
