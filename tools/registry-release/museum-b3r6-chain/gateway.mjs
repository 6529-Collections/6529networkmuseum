// A local stand-in for an IPFS gateway, for the dry run only: GET /ipfs/<cid> answers with the bytes a release
// would pin under that CID, read from local files. Nothing is pinned or uploaded. For each release given it serves
// the payloads (BUILD/payloads), the manifest (CHAIN/manifest.json, under its raw CID), the file index
// (BUILD/file-index.local.json, under CHAIN/plan.json's rootCid) and every file the index lists (from the Museum
// clone at the commit files.json names, or BUILD/extra). The verifier checks every byte against the chain and the
// CIDs, so this server is untrusted like any gateway. Toolkit v0.5.5's examples/verify-release.mjs reaches it
// through IPFS_GATEWAYS=http://127.0.0.1:PORT.
//   node gateway.mjs PORT BUILD CHAIN [BUILD CHAIN ...]
import { createServer } from "node:http";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { join } from "node:path";

const PORT = Number(process.argv[2] ?? 8590);
const pairs = [];
for (let i = 3; i + 1 < process.argv.length; i += 2) pairs.push([process.argv[i], process.argv[i + 1]]);

function rawCid(bytes) {
  const mh = Buffer.concat([Buffer.from([0x01, 0x55, 0x12, 0x20]), createHash("sha256").update(bytes).digest()]);
  const alphabet = "abcdefghijklmnopqrstuvwxyz234567";
  let bits = 0, value = 0, out = "b";
  for (const byte of mh) {
    value = (value << 8) | byte; bits += 8;
    while (bits >= 5) { out += alphabet[(value >>> (bits - 5)) & 31]; bits -= 5; }
  }
  if (bits > 0) out += alphabet[(value << (5 - bits)) & 31];
  return out;
}

const byCid = new Map();
for (const [BUILD, CHAIN] of pairs) {
  const meta = JSON.parse(readFileSync(join(BUILD, "records.json"), "utf8"));
  const plan = JSON.parse(readFileSync(join(CHAIN, "plan.json"), "utf8"));
  const files = JSON.parse(readFileSync(join(BUILD, "files.json"), "utf8"));
  const index = JSON.parse(readFileSync(join(BUILD, "file-index.local.json"), "utf8"));
  for (const f of readdirSync(join(BUILD, "payloads"))) {
    const p = join(BUILD, "payloads", f);
    byCid.set(rawCid(readFileSync(p)), () => readFileSync(p));
  }
  const manifest = readFileSync(join(CHAIN, "manifest.json"));
  byCid.set(rawCid(manifest), () => manifest);
  const indexBytes = readFileSync(join(BUILD, "file-index.local.json"));
  byCid.set(plan.rootCid, () => indexBytes);
  for (const [path, e] of Object.entries(index.files)) {
    const f = files[path];
    byCid.set(e.cid, () => {
      if (f.git_blob) return execFileSync("git", ["-C", meta.museumRepo, "cat-file", "blob", f.git_blob], { maxBuffer: 1 << 30 });
      if (f.origin === "museum" || f.origin === "museum-media") {
        let b = execFileSync("git", ["-C", meta.museumRepo, "show", `${f.commit ?? meta.museumCommit}:${f.repo_path ?? path}`], { maxBuffer: 1 << 30 });
        if (path.endsWith(".md")) b = Buffer.from(b.toString("binary").replace(/\r\n/g, "\n"), "binary");
        return b;
      }
      const x = join(BUILD, "extra", path);
      if (!existsSync(x)) throw new Error(`no bytes for ${path}`);
      return readFileSync(x);
    });
  }
}
let served = 0, missing = 0;
createServer((req, res) => {
  const m = /^\/ipfs\/([a-z2-7]+)$/.exec(req.url ?? "");
  const get = m && byCid.get(m[1]);
  if (!get) { missing++; res.writeHead(404); res.end(); return; }
  let b;
  try { b = get(); } catch { missing++; res.writeHead(404); res.end(); return; }
  served++;
  res.writeHead(200, { "content-type": "application/octet-stream", "content-length": b.length });
  res.end(b);
}).listen(PORT, "127.0.0.1", () => console.log(`gateway on http://127.0.0.1:${PORT}: ${byCid.size} CIDs from ${pairs.length} release(s)`));
process.on("SIGTERM", () => { console.log(`served ${served}, not found ${missing}`); process.exit(0); });
