"""Pins release 6 of the beta.3 Museum registry on 6529 IPFS (the add endpoint the website and Desktop use) and
writes the file index. A copy of release 5's pin_r5.py for museum-b3r6/build. Sends no transaction. Only `dryrun`
runs in the dry run; it uploads nothing and writes nothing.

  python pin_r6.py dryrun     reads every file, folder and release-6 payload, checks each CID against its bytes,
                              and says what the pins of releases 1 to 5 (../museum-b3-chain, ../museum-b3r2-chain, ../museum-b3r3-chain, ../museum-b3r4-chain, ../museum-b3r5-chain) do not cover yet
  python pin_r6.py files      every file the catalog names, plus the Museum's display media (files.json); a file
                              whose CID releases 1 to 3 (beta.1) or releases 1 to 5 (beta.3) pinned is not sent again;
                              writes ../museum-b3r6/build/file-index.json (RFC 8785), which must equal
                              file-index.local.json
  python pin_r6.py folders    every folder a payload names (folders.json), as a UnixFS directory, CID checked
  python pin_r6.py index      pins file-index.json; its CID must be plan.json's rootCid
  python pin_r6.py payloads   every release-6 payload
  python pin_r6.py manifest   pins manifest.json; its raw CID must be plan.json's manifestCid
  python pin_r6.py check      fetches back from media.6529.io, byte for byte: every release-6 payload, the index,
                              the manifest, the folders, and every file whose CID release 5's index does not hold
  python pin_r6.py check-all  the same, with every file of the index

Batches stay under 3 MB, one request per 15 s. A file up to 1 MiB must come back as the raw CID of its bytes; a
larger one as its UnixFS CID (unixfs.py). Pinned items are keyed by SHA-256 in pinned.json (this folder), so a
rerun on a new build uploads only bytes not pinned before."""
import concurrent.futures, hashlib, http.client, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
BUILD = S / "museum-b3r6" / "build"
R1_PINNED = S / "museum-b3-chain" / "pinned.json"             # release 1 of beta.3 (read only)
R2_PINNED = S / "museum-b3r2-chain" / "pinned.json"           # release 2 of beta.3, as pinned (read only)
R3_PINNED = S / "museum-b3r3-chain" / "pinned.json"           # release 3 of beta.3, as pinned (read only)
R4_PINNED = S / "museum-b3r4-chain" / "pinned.json"           # release 4 of beta.3, as pinned (read only)
R5_PINNED = S / "museum-b3r5-chain" / "pinned.json"           # release 5 of beta.3, as pinned (read only)
R1_INDEX = S / "museum-b3r5" / "build" / "file-index.json"    # release 5's pinned index, the newest (read only)
sys.path.insert(0, str(S / "museum-v11"))
from pin_payloads import post, raw_cid, LIMIT  # noqa: E402
sys.path.insert(0, str(S / "toolkit-0.5.5-r2" / "profile" / "tools"))  # toolkit v0.5.5 (1a74934)
import rfc8785  # noqa: E402
sys.path.insert(0, str(S / "museum-b3r6"))
import unixfs  # noqa: E402
sys.path.insert(0, str(S / "museum-r3-chain"))
import pin_folder  # noqa: E402

PINNED = HERE / "pinned.json"
GATEWAY = os.environ.get("MUSEUM_IPFS_GATEWAY", "https://media.6529.io/ipfs/")   # read-back gateway (README)


def load_pinned():
    return json.loads(PINNED.read_text()) if PINNED.exists() else {}


def save_pinned(done):
    PINNED.write_text(json.dumps(done, indent=1, sort_keys=True))


def repo_of(meta):
    r = pathlib.Path(meta["museumRepo"])
    return str(r if r.is_absolute() else (BUILD.parent / r).resolve())


def file_bytes(meta, path, ent):
    if ent.get("git_blob"):
        b = subprocess.run(["git", "-C", repo_of(meta), "cat-file", "blob", ent["git_blob"]],
                           capture_output=True, check=True).stdout
    elif ent["origin"] in ("museum", "museum-media"):
        b = subprocess.run(["git", "-C", repo_of(meta), "show",
                            f"{ent.get('commit') or meta['museumCommit']}:{ent.get('repo_path') or path}"],
                           capture_output=True, check=True).stdout
        if path.endswith(".md"):
            b = b.replace(b"\r\n", b"\n")
    else:
        b = (BUILD / "extra" / path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == ent["sha256"], path
    return b


def expected_cid(b):
    return unixfs.cid_text(unixfs.file_node(b)[0])


def known_cids():
    """CIDs pinned and read back by earlier releases: beta.1's releases 1 to 3 and beta.3's releases 1 to 5."""
    known = set(json.loads((S / "pin-catalog" / "pinned.json").read_text()).values())
    known |= set(json.loads((S / "museum-v12" / "pinned.json").read_text()).values())
    known |= set(json.loads((S / "museum-r3-chain" / "pinned.json").read_text()).values())
    r1 = {**json.loads(R1_PINNED.read_text()), **json.loads(R2_PINNED.read_text()), **json.loads(R3_PINNED.read_text()),
          **json.loads(R4_PINNED.read_text()), **json.loads(R5_PINNED.read_text())}
    known |= {v for k, v in r1.items() if not k.startswith("folder:")}
    known |= {e["cid"] for e in json.loads(R1_INDEX.read_text())["files"].values()}
    return known, {k[len("folder:"):] for k in r1 if k.startswith("folder:")}


def pin_all(items, prefix):
    """items: (key, bytes). Uploads what pinned.json does not hold, checks each returned CID against the CID
    its bytes give, and records it under prefix + key."""
    done = load_pinned()
    todo = [(k, b) for k, b in items if prefix + k not in done]
    batches, cur, size = [], [], 0
    for k, b in todo:
        if cur and size + len(b) > LIMIT:
            batches.append(cur); cur, size = [], 0
        cur.append((k, b)); size += len(b)
    if cur:
        batches.append(cur)
    print(f"{len(todo)} of {len(items)} to pin in {len(batches)} batches", flush=True)
    for i, batch in enumerate(batches, 1):
        time.sleep(15)
        names = {f"f{j}": (k, b) for j, (k, b) in enumerate(batch)}
        for attempt in range(3):
            try:
                res = post([(n, v[1]) for n, v in names.items()]); break
            except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as e:
                print(f"batch {i}: {e}, waiting 60 s", flush=True); time.sleep(60)
        else:
            sys.exit(f"batch {i} failed three times")
        for n, (k, b) in names.items():
            cid = res.get(n)
            if cid != expected_cid(b):
                sys.exit(f"{k}: returned {cid}, its bytes give {expected_cid(b)}")
            done[prefix + k] = cid
        save_pinned(done)
        print(f"batch {i}/{len(batches)}: {len(batch)} pinned", flush=True)
    return done


def index_key():
    return "index:file-index.json@" + hashlib.sha256((BUILD / "file-index.json").read_bytes()).hexdigest()


def fetch(cid_path):
    url = GATEWAY + cid_path
    for attempt in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"user-agent": "6529-provenance-pin"}),
                                          timeout=300).read()
        except Exception:
            time.sleep(5 + 5 * attempt)
    return None


def main():
    cmd = sys.argv[1]
    meta = json.loads((BUILD / "records.json").read_text(encoding="utf8"))
    files = json.loads((BUILD / "files.json").read_text())
    folders = json.loads((BUILD / "folders.json").read_text()) if (BUILD / "folders.json").exists() else {}
    plan = json.loads((HERE / "plan.json").read_text())
    if not meta["records"]:
        sys.exit("release 6 holds no record at this commit: nothing to pin")
    if cmd == "dryrun":
        local = json.loads((BUILD / "file-index.local.json").read_text())["files"]
        known, known_folders = known_cids()
        total, new_files, new_bytes, biggest = 0, 0, 0, 0
        for path, e in sorted(files.items()):
            b = file_bytes(meta, path, e)
            total += len(b)
            assert expected_cid(b) == local[path]["cid"], path
            if local[path]["cid"] not in known:
                new_files += 1; new_bytes += len(b); biggest = max(biggest, len(b))
        pays = 0
        for r in meta["records"]:
            b = (BUILD / r["payload"]).read_bytes()
            assert "0x01551220" + hashlib.sha256(b).hexdigest() == r["rawCid"], r["local_id"]
            pays += len(b)
        new_folders = 0
        for k, f in folders.items():
            got = unixfs.folder_cid(pin_folder.files_at(repo_of(meta), f["commit"], f["path"]))
            assert got == f["cid"], k
            new_folders += got not in known_folders
        ib = (BUILD / "file-index.local.json").read_bytes()
        assert expected_cid(ib) == plan["rootCid"], "the local index does not give plan.json's rootCid"
        mb = (HERE / "manifest.json").read_bytes()
        assert raw_cid(mb) == plan["manifestCid"], "manifest.json does not give plan.json's manifestCid"
        print(f"{len(files)} files ({total:,} bytes, every CID checked; {new_files} not pinned before, {new_bytes:,} bytes, "
              f"largest {biggest:,}), {len(folders)} folders ({new_folders} not pinned before), {len(meta['records'])} "
              f"payloads ({pays:,} bytes), file index {len(ib):,} bytes ({plan['rootCid']}), manifest {len(mb):,} bytes "
              f"({plan['manifestCid']}): ready to pin; nothing uploaded")
    elif cmd == "files":
        known, _ = known_cids()
        done = load_pinned()
        for path, e in files.items():
            if e["cid"] and e["cid"] in known and "sha:" + e["sha256"] not in done:
                done["sha:" + e["sha256"]] = e["cid"]
        local = json.loads((BUILD / "file-index.local.json").read_text())
        for path, e in local["files"].items():
            if e["cid"] in known and "sha:" + e["sha256"] not in done:
                done["sha:" + e["sha256"]] = e["cid"]
        save_pinned(done)
        by_sha = {}
        for path, e in sorted(files.items()):
            if "sha:" + e["sha256"] not in done and e["sha256"] not in by_sha:
                by_sha[e["sha256"]] = file_bytes(meta, path, e)
        done = pin_all(sorted(by_sha.items()), "sha:")
        index = {"kind": "6529-provenance file index v1", "catalog": meta["catalogId"],
                 "files": {p: {"sha256": e["sha256"], "bytes": e["bytes"], "cid": done["sha:" + e["sha256"]]}
                           for p, e in sorted(files.items())}}
        for p, e in index["files"].items():
            assert local["files"][p]["cid"] == e["cid"], f"{p}: pinned as {e['cid']}, the layout gives {local['files'][p]['cid']}"
        b = rfc8785.dumps(index)
        assert b == (BUILD / "file-index.local.json").read_bytes(), "the pinned index differs from the local one"
        (BUILD / "file-index.json").write_bytes(b)
        print("file-index.json:", len(index["files"]), "files,", len(b), "bytes")
    elif cmd == "folders":
        _, known_folders = known_cids()
        done = load_pinned()
        for k, f in sorted(folders.items()):
            if done.get("folder:" + f["cid"]):
                continue
            if f["cid"] in known_folders:
                done["folder:" + f["cid"]] = k
                save_pinned(done)
                continue
            time.sleep(15)
            cid, n, size = pin_folder.pin(repo_of(meta), f["commit"], f["path"])
            assert cid == f["cid"], k
            done["folder:" + cid] = k
            save_pinned(done)
            print(f"{k}: {cid}, {n} files, {size:,} bytes, read back", flush=True)
    elif cmd == "index":
        b = (BUILD / "file-index.json").read_bytes()
        assert expected_cid(b) == plan["rootCid"], "file-index.json does not give plan.json's rootCid"
        done = pin_all([(index_key()[6:], b)], "index:")
        done["index:file-index.json"] = done[index_key()]
        save_pinned(done)
        print("rootCid", done[index_key()], len(b), "bytes")
    elif cmd == "payloads":
        items = [(r["payload"].split("/")[-1] + "@" + r["rawCid"], (BUILD / r["payload"]).read_bytes())
                 for r in meta["records"]]
        pin_all(items, "payload:")
    elif cmd == "manifest":
        b = (HERE / "manifest.json").read_bytes()
        assert raw_cid(b) == plan["manifestCid"], "the manifest's bytes differ from plan.json's"
        done = pin_all([("manifest.json@" + hashlib.sha256(b).hexdigest(), b)], "manifest:")
        assert done["manifest:manifest.json@" + hashlib.sha256(b).hexdigest()] == plan["manifestCid"]
        print("manifest", plan["manifestCid"], len(b), "bytes")
    elif cmd in ("check", "check-all"):
        done = load_pinned()
        r1cids = {e["cid"] for e in json.loads(R1_INDEX.read_text())["files"].values()}
        jobs = []
        for path, e in sorted(files.items()):
            if cmd == "check-all" or e.get("cid") not in r1cids:
                jobs.append((f"file {path}", done.get("sha:" + e["sha256"]), lambda p=path, e=e: file_bytes(meta, p, e)))
        for r in meta["records"]:
            name = r["payload"].split("/")[-1] + "@" + r["rawCid"]
            jobs.append((f"payload {name}", done.get("payload:" + name), lambda r=r: (BUILD / r["payload"]).read_bytes()))
        jobs.append(("index", done.get(index_key()), lambda: (BUILD / "file-index.json").read_bytes()))
        mb = (HERE / "manifest.json").read_bytes()
        jobs.append(("manifest", done.get("manifest:manifest.json@" + hashlib.sha256(mb).hexdigest()), lambda: mb))
        missing = [j[0] for j in jobs if not j[1]]
        if missing:
            sys.exit(f"{len(missing)} not pinned, e.g. {missing[:3]}")

        def one(job):
            label, cid, want = job
            got = fetch(cid)
            return label, got is not None and got == want()
        bad = []
        with concurrent.futures.ThreadPoolExecutor(16) as ex:
            for i, (label, ok) in enumerate(ex.map(one, jobs), 1):
                if not ok:
                    bad.append(label)
                if i % 500 == 0:
                    print(f"{i}/{len(jobs)} read back", flush=True)
        print(f"checked {len(jobs)} pinned items byte for byte; mismatches: {len(bad)}", bad[:5])
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
