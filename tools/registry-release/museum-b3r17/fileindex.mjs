// Builds release 4's file index locally and checks it with the toolkit's own verifier, before any pin.
// For each file in build/files.json it reads the bytes (the Museum tree at the build's commit, or
// build/extra), computes the CID IPFS gives them (raw CIDv1 up to 1 MiB, the UnixFS dag-pb root above,
// with the toolkit's unixfsFileCidV1), writes build/file-index.local.json under RFC 8785, and runs
// verifyFileIndex on those bytes against their raw CID. pin_r3.py later checks each pinned CID against it.
//   node fileindex.mjs [BUILD_DIR] [TOOLKIT_DIST]   default build/ and ../toolkit-0.7.2/dist (v0.7.2, bec0b1d)
// (release 10 copy: toolkit v0.7.2 replaces v0.5.5; the dist and the profile tools both come from TOOLKIT_DIST's toolkit)
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { join } from "node:path";

const HERE = new URL(".", import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1");
const APP = process.argv[3] ?? join(HERE, "..", "toolkit-0.7.2", "dist");
const { unixfsFileCidV1, rawCidV1, cidToString, verifyFileIndex, jcsOfValue } = await import(`file:///${APP}/index.js`);
const BUILD = process.argv[2] ?? join(HERE, "build");
const meta = JSON.parse(readFileSync(join(BUILD, "records.json"), "utf8"));
const files = JSON.parse(readFileSync(join(BUILD, "files.json"), "utf8"));

function bytesOf(path, e) {
  if (e.git_blob) return execFileSync("git", ["-C", meta.museumRepo, "cat-file", "blob", e.git_blob], { maxBuffer: 1 << 30 });
  if (e.origin === "museum" || e.origin === "museum-media") {
    let b = execFileSync("git", ["-C", meta.museumRepo, "show", `${e.commit ?? meta.museumCommit}:${e.repo_path ?? path}`], { maxBuffer: 1 << 30 });
    if (path.endsWith(".md")) b = Buffer.from(b.toString("binary").replace(/\r\n/g, "\n"), "binary");
    return b;
  }
  return readFileSync(join(BUILD, "extra", path));
}

const out = {};
let chunked = 0;
for (const path of Object.keys(files).sort()) {
  const e = files[path];
  const b = bytesOf(path, e);
  const sha = createHash("sha256").update(b).digest("hex");
  if (sha !== e.sha256) throw new Error(`${path}: bytes differ from files.json`);
  const cid = cidToString(unixfsFileCidV1(new Uint8Array(b)));
  if (e.cid && e.cid !== cid) throw new Error(`${path}: the build named ${e.cid}, the bytes give ${cid}`);
  if (b.length > 1 << 20) chunked++;
  out[path] = { sha256: sha, bytes: b.length, cid };
}
const index = { kind: "6529-provenance file index v1", catalog: meta.catalogId, files: out };
// RFC 8785 by the toolkit, compared with the profile tools' bytes, which pin_r3.py writes
const jcs = Buffer.from(jcsOfValue(index));
const py = execFileSync("python", ["-c",
  "import sys,json; sys.path.insert(0, sys.argv[1]); import rfc8785; " +
  "sys.stdout.buffer.write(rfc8785.dumps(json.load(sys.stdin)))", join(APP, "..", "profile", "tools")],
  { input: JSON.stringify(index), maxBuffer: 1 << 30 });
writeFileSync(join(BUILD, "file-index.local.json"), jcs);
// profile/docs/file-index.md: one raw block up to 1 MiB, else the dag-pb root of raw leaves and 1 MiB chunks
const root = jcs.length <= 1 << 20 ? rawCidV1(new Uint8Array(jcs)) : unixfsFileCidV1(new Uint8Array(jcs));
const r = verifyFileIndex(new Uint8Array(jcs), root);
console.log(`${Object.keys(out).length} files (${chunked} over 1 MiB, CID by UnixFS layout); index ${jcs.length} bytes, root ${cidToString(root)}`);
console.log(`verifyFileIndex: ${r.status}${r.problems.length ? " " + JSON.stringify(r.problems) : ""}`);
if (!py.equals(jcs)) throw new Error("the toolkit's RFC 8785 bytes differ from the profile tools'");
process.exit(r.status === "verified" ? 0 : 1);
