"""Reads, from public IPFS gateways, the bytes of each IPFS reference the SHA-256 check could not resolve from
the build (third-party token metadata inside an artist's or platform's IPFS folder), and records only their
SHA-256 in ipfs-cache/sha256.json, which sha_check.Resolver consults as a last resort. Keeps no bytes; uploads
nothing. Eight reads at a time, 240 s each; a body is read in 1 MiB chunks into a running SHA-256, at most
174 MiB, and must match its Content-Length when the gateway sends one. For a raw sha2-256 CID, a body whose hash
is not the CID's is refused and the next gateway tried; cache entries that fail that test are dropped on load.
An entry is cached only after a complete read, and the cache is saved as it goes.

    python ipfs_fetch.py SHA_CHECK_JSON     exit 1 if any read failed, save for a CID in reviewed-external-cids.json"""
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
CHUNK, MAX = 1 << 20, 174 << 20     # 174 MiB: the largest file a single UnixFS root addresses


def raw_digest(key):
    """The SHA-256 the bytes must have when the key's CID is raw (codec 0x55) sha2-256, else None."""
    d = sha_check.decode_cid(key.split("/", 1)[0])
    return d[1] if d and d[0] == 0x55 else None


rows = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))
reviewed = json.loads((HERE / "reviewed-external-cids.json").read_text(encoding="utf8"))
CACHE.parent.mkdir(exist_ok=True)
cache = json.loads(CACHE.read_text(encoding="utf8")) if CACHE.exists() else {}
dropped = [k for k, v in cache.items() if raw_digest(k) and v != raw_digest(k)]
for k in dropped:
    del cache[k]
if dropped:
    CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf8")
want = sorted({(c[0] + ("/" + c[1] if c[1] else "")) for r in rows if r["result"] == "unresolved"
               for c in [sha_check.cid_in(r["ref"])] if c} - set(cache))
lock = threading.Lock()
failed = []


def one(key):
    errs = []
    expect = raw_digest(key)
    for gw in GATEWAYS:
        try:
            req = urllib.request.Request(gw + key, headers={"user-agent": "provenance-sha-check"})
            h, n = hashlib.sha256(), 0
            with urllib.request.urlopen(req, timeout=240) as resp:
                length = resp.headers.get("Content-Length")
                enc = resp.headers.get("Content-Encoding", "identity").strip().lower()
                if enc not in ("", "identity"):
                    raise ValueError(f"Content-Encoding {enc}")
                while True:
                    b = resp.read(CHUNK)
                    if not b:
                        break
                    n += len(b)
                    if n > MAX:
                        raise ValueError(f"body past {MAX >> 20} MiB")
                    h.update(b)
            if length is not None and int(length) != n:
                raise ValueError(f"read {n} bytes, Content-Length {length}")
            got = h.hexdigest()
            if expect and got != expect:
                raise ValueError(f"SHA-256 {got}, the raw CID's is {expect}")
            with lock:
                cache[key] = got
                CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf8")
            return
        except Exception as e:
            errs.append(f"{gw}: {e}")
    with lock:
        failed.append((key, "; ".join(errs)))


with ThreadPoolExecutor(8) as ex:
    list(ex.map(one, want))
counted = [(k, e) for k, e in failed if k.split("/", 1)[0] not in reviewed]
print(f"{len(want)} IPFS references to read; {len(cache)} in the cache; {len(failed)} failed "
      f"({len(failed) - len(counted)} of them CIDs in reviewed-external-cids.json); "
      f"{len(dropped)} cache entries dropped (raw CID, wrong hash)")
for k, e in failed[:20]:
    print("  ", k, "(reviewed)" if (k, e) not in counted else "", e[:400])
sys.exit(1 if counted else 0)
