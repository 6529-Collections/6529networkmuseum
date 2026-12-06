"""Checks every SHA-256 a payload gives beside a file reference against the bytes that reference names.

Pairs checked, in any object of a payload:
- a `sha256` key with a sibling `cid`, `uri`, `url`, `href`, `ref` or `path`;
- a `<x>_sha256` key with a sibling `<x>_cid`, `<x>_uri`, `<x>_url` or `<x>_path` (or `<x>_raw_path`);
- a `<x>_sha256` key with a sibling `path` or `uri` whose repository path names <x> (descriptor_sha256 beside
  path evidence/.../descriptors/century.json);
- a media record's `<p>fixity` (`algorithm` sha256, `digest`) with its sibling `<p>locator` or `<p>source_locator`
  (`uri`, `repository_path`): `fixity` with `source_locator`, `token_source_fixity` with `token_source_locator`.

What a reference names:
- a raw CIDv1 (`bafkrei…`, `ipfs://bafkrei…`, a gateway URL `/ipfs/<cid>`): its multihash is the SHA-256 of
  the bytes;
- a dag-pb CID: the file the build indexed under that CID (files.json of releases 3 and 4), or the bytes the
  release-1/2 pin kept under it (pin-catalog/files);
- `ipfs://<folder CID>/<path>`: that file in the folder the build pinned;
- `ni:///sha-256;…`: the hash it carries;
- a repository path: the bytes at the record's source commit, else at another commit given.

Anything else (an https URL outside IPFS, Arweave) names no bytes the build holds and is counted as external,
not checked. `python sha_check.py` runs the check over the current catalog (current.json) alone."""
from __future__ import annotations

import base64
import hashlib
import json
import pathlib
import re
import subprocess
from collections import Counter

HEX = re.compile(r"^(?:sha256:|0x)?([0-9a-fA-F]{64})$")
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
REF_KEYS = ("cid", "uri", "ipfs_uri", "url", "href", "ref", "path")


def norm_sha(v) -> str | None:
    m = HEX.match(v) if isinstance(v, str) else None
    return m.group(1).lower() if m else None


def decode_cid(cid: str):
    """(codec, sha256 hex or None) of a CIDv1 in base32 or a CIDv0; None if it is not one."""
    try:
        if cid.startswith("b") and re.fullmatch(r"b[a-z2-7]{20,}", cid):
            raw = base64.b32decode(cid[1:].upper() + "=" * (-len(cid[1:]) % 8))
            if raw[0] != 1:
                return None
            codec = raw[1]
            mh = raw[2:]
        elif re.fullmatch(r"Qm[1-9A-HJ-NP-Za-km-z]{44}", cid):
            n = 0
            for ch in cid:
                n = n * 58 + B58.index(ch)
            mh = n.to_bytes(34, "big")
            codec = 0x70
        else:
            return None
        if mh[0] != 0x12 or mh[1] != 0x20:
            return (codec, None)
        return (codec, mh[2:34].hex())
    except Exception:
        return None


def cid_in(ref: str) -> tuple[str, str] | None:
    """(cid, path inside it) of an IPFS reference."""
    m = re.match(r"^ipfs://([A-Za-z0-9]+)(/[^?#]*)?", ref) or \
        re.match(r"^https?://[^/]+/ipfs/([A-Za-z0-9]+)(/[^?#]*)?", ref) or \
        re.match(r"^https?://([a-z2-7]{50,})\.ipfs\.[^/]+(/[^?#]*)?", ref)
    if m:
        return m.group(1), (m.group(2) or "").strip("/")
    if decode_cid(ref):
        return ref, ""
    return None


class Resolver:
    def __init__(self, repo: str, file_maps: list[dict], folder_maps: list[dict], pin_dir: pathlib.Path | None):
        self.repo = repo
        self.by_cid: dict[str, str] = {}
        for fm in file_maps:
            for p, e in fm.items():
                if e.get("cid"):
                    self.by_cid.setdefault(e["cid"], e["sha256"])
        self.folders = {}
        for fm in folder_maps:
            for _, f in fm.items():
                self.folders[f["cid"]] = f
        self.pin_dir = pin_dir
        self._blob: dict[tuple, str | None] = {}
        self._history: dict[str, list] = {}

    def git_sha(self, commit: str, path: str) -> str | None:
        key = (commit, path)
        if key not in self._blob:
            r = subprocess.run(["git", "-C", self.repo, "show", f"{commit}:{path}"], capture_output=True)
            if r.returncode:
                self._blob[key] = None
            else:
                b = r.stdout
                if path.endswith(".md"):
                    b = b.replace(b"\r\n", b"\n")
                self._blob[key] = hashlib.sha256(b).hexdigest()
        return self._blob[key]

    def history_match(self, path: str, want: str) -> str | None:
        """The newest commit on any ref whose bytes at `path` hash to `want`."""
        if path not in self._history:
            out = subprocess.run(["git", "-C", self.repo, "log", "--all", "--format=%H", "--", path],
                                 capture_output=True, text=True).stdout.split()
            self._history[path] = out
        for c in self._history[path]:
            if self.git_sha(c, path) == want:
                return c
        return None

    def cid_sha(self, cid: str, sub: str = "", commits=()) -> tuple[str | None, str]:
        got = getattr(self, "fetched", {}).get(cid + ("/" + sub if sub else ""))
        if got:
            return got, "bytes read from an IPFS gateway (ipfs-cache)"
        d = decode_cid(cid)
        if d is None:
            return None, "not a CID"
        codec, digest = d
        if sub:
            f = self.folders.get(cid)
            if not f:
                return None, "a path inside a CID the build did not pin as a folder"
            return self.git_sha(f["commit"], f["path"] + "/" + sub), f"folder {cid} at {f['commit'][:7]}"
        if codec == 0x55 and digest:
            return digest, "raw CID"
        if cid in self.by_cid:
            return self.by_cid[cid], "dag-pb CID of an indexed file"
        if cid in self.folders:
            return None, "a folder CID"
        if self.pin_dir and (self.pin_dir / cid).is_file():
            return hashlib.sha256((self.pin_dir / cid).read_bytes()).hexdigest(), "dag-pb CID kept by the release-1/2 pin"
        return None, "a dag-pb CID the build does not hold"


def pairs(o, jpath=""):
    """(json path, sha key, sha value, ref key, ref value) for each SHA-256 beside a file reference."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k.endswith("fixity") and isinstance(v, dict) and str(v.get("algorithm", "")).lower() in ("sha256", "sha2-256")                     and norm_sha(v.get("digest")):
                pre = k[: -len("fixity")]
                for lk in dict.fromkeys((pre + "locator", pre + "source_locator")):
                    loc = o.get(lk)
                    if isinstance(loc, dict):
                        for rk in ("uri", "repository_path"):
                            if isinstance(loc.get(rk), str):
                                yield jpath, f"{k}.digest", norm_sha(v["digest"]), f"{lk}.{rk}", loc[rk]
            sha = norm_sha(v) if (k == "sha256" or k.endswith("_sha256")) else None
            if sha:
                refs = []
                if k == "sha256":
                    refs = [rk for rk in REF_KEYS if isinstance(o.get(rk), str)]
                else:
                    x = k[: -len("_sha256")]
                    refs = [rk for rk in (f"{x}_cid", f"{x}_uri", f"{x}_url", f"{x}_path", f"{x}_raw_path")
                            if isinstance(o.get(rk), str)]
                    if not refs:
                        refs = [rk for rk in ("path", "uri") if isinstance(o.get(rk), str) and rk == "path"
                                and re.search(rf"(^|/){re.escape(x)}s?(/|\.|-|_)", o[rk])]
                        if refs and isinstance(o.get("uri"), str):
                            refs.append("uri")
                for rk in refs:
                    yield jpath, k, sha, rk, o[rk]
            yield from pairs(v, f"{jpath}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from pairs(v, f"{jpath}[{i}]")


def unpaired(o, jpath=""):
    """SHA-256 values with no file reference beside them, for the report (key, sibling keys)."""
    if isinstance(o, dict):
        for k, v in o.items():
            if (k == "sha256" or k.endswith("_sha256")) and norm_sha(v):
                paired = any(pk == k for _, pk, _, _, _ in pairs({k: v, **{kk: vv for kk, vv in o.items() if kk != k}}))
                if not paired:
                    yield k, tuple(sorted(kk for kk, vv in o.items() if isinstance(vv, str) and kk != k
                                          and ("/" in vv or vv.startswith(("ipfs:", "ni:", "bafy", "bafk")))))
            yield from unpaired(v, f"{jpath}.{k}")
    elif isinstance(o, list):
        for v in o:
            yield from unpaired(v, jpath)


def check(lid: str, payload: dict, res: Resolver, commits: list[str]) -> list[dict]:
    out = []
    for jpath, k, sha, rk, ref in pairs(payload):
        row = {"subject": lid, "at": jpath.lstrip("."), "key": k, "sha256": sha, "ref_key": rk, "ref": ref}
        got, how = None, ""
        c = cid_in(ref)
        if ref.startswith("ni:///sha-256;"):
            b = ref.split(";", 1)[1]
            got, how = base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)).hex(), "ni hash"
        elif c:
            got, how = res.cid_sha(c[0], c[1])
        elif rk.endswith("path") and not re.match(r"^[a-z][a-z0-9+.-]*:", ref):
            path = ref.split("#")[0].strip("/")
            for cm in commits:
                got = res.git_sha(cm, path)
                if got is not None:
                    how = f"repository path at {cm[:7]}"
                    break
            if got is not None and got != sha:
                hit = next((cm for cm in commits if res.git_sha(cm, path) == sha), None) or res.history_match(path, sha)
                if hit:
                    got, how = sha, f"repository path at {hit[:7]} (not at the source commit)"
            if got is None:
                hit = res.history_match(path, sha)
                got, how = (sha, f"repository path at {hit[:7]}") if hit else (None, "a path no commit given holds")
        else:
            row["result"] = "external"
            row["why"] = re.sub(r"^(\w+://[^/]+).*$", r"\1", ref)
            out.append(row)
            continue
        if got is None:
            row["result"], row["why"] = "unresolved", how
        elif got == sha:
            row["result"], row["why"] = "match", how
        else:
            row["result"], row["why"], row["actual"] = "mismatch", how, got
        out.append(row)
    return out


def summary(rows: list[dict]) -> str:
    c = Counter(r["result"] for r in rows)
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items()))


if __name__ == "__main__":
    # python sha_check.py            the current catalog (current.json), before release 4
    # python sha_check.py BUILD_DIR  the catalog after release 4 (BUILD_DIR/current-after.json): writes
    #                                BUILD_DIR/sha-check.json and exits 1 on any mismatch
    import sys
    HERE = pathlib.Path(__file__).resolve().parent
    S = HERE.parent
    R1, R3 = "92966f2836ebf2af06edfe0fe2cff25041307c92", "c954f26e4015331a6f4ed6c9f490617f7cf3d8c3"
    r3files = json.loads((S / "museum-r3" / "build" / "files.json").read_text(encoding="utf8"))
    r3folders = json.loads((S / "museum-r3" / "build" / "folders.json").read_text(encoding="utf8"))
    cache = HERE / "ipfs-cache" / "sha256.json"
    fetched = json.loads(cache.read_text(encoding="utf8")) if cache.exists() else {}
    rows = []
    if len(sys.argv) > 1:
        build = pathlib.Path(sys.argv[1])
        meta = json.loads((build / "records.json").read_text(encoding="utf8"))
        res = Resolver(meta["museumRepo"], [json.loads((build / "files.json").read_text(encoding="utf8")), r3files],
                       [json.loads((build / "folders.json").read_text(encoding="utf8")), r3folders], S / "pin-catalog" / "files")
        res.fetched = fetched
        bc = meta["museumCommit"]
        after = json.loads((build / "current-after.json").read_text(encoding="utf8"))
        for lid, a in sorted(after.items()):
            commits = {4: [bc, R3, R1], 3: [R3, bc, R1], 2: [R1, R3, bc]}[a["release"]]
            rows += check(lid, json.loads((S / a["payload"]).read_bytes()), res, commits)
        out, label = build / "sha-check.json", "catalog after release 4"
    else:
        res = Resolver(str(HERE / "src"), [r3files], [r3folders], S / "pin-catalog" / "files")
        res.fetched = fetched
        cur = json.loads((HERE / "current.json").read_text(encoding="utf8"))["subjects"]
        for lid, c in sorted(cur.items()):
            commits = [R3, R1] if c["release"] == 3 else [R1, R3]
            rows += check(lid, json.loads((S / c["payload"]).read_bytes()), res, commits)
        out, label = HERE / "sha-check-current.json", "current catalog (releases 1-3)"
    print(f"{label}:", summary(rows))
    bad = [r for r in rows if r["result"] == "mismatch"]
    for r in bad[:30]:
        print("  MISMATCH", r["subject"], r["at"], r["key"], r["sha256"][:12], r["ref"][:70], "->", r["actual"][:12])
    for r in [r for r in rows if r["result"] == "unresolved"][:10]:
        print("  unresolved", r["subject"], r["ref"][:90], r["why"])
    out.write_text(json.dumps(rows, indent=1), encoding="utf8")
    sys.exit(1 if bad else 0)
