// A local stand-in for an IPFS gateway, for the rehearsal and for a check before anything is pinned: GET /ipfs/<cid>
// answers with the bytes the release would pin under that CID, read from local files. Nothing is pinned or uploaded.
// It serves the build's payloads (WORK/build/payloads, raw CIDs), the manifest (WORK/plan/manifest.json under
// plan.json's manifestCid), the file index (WORK/build/file-index.local.json under plan.json's rootCid) and every
// file the index lists, read from the Museum clone at the commit FILES_BUILD/files.json names, or FILES_BUILD/extra.
// The payloads, the manifest and the index are read once, at the start: the bytes that gave the CID are the bytes
// served.
// Each item is served only when its bytes give the CID it is asked for: the payloads by the toolkit's rawCidV1, and
// the manifest, the index and every listed file by rawCidV1 up to 1 MiB and unixfsFileCidV1 above, as the 6529 IPFS
// add endpoint lays them out. A listed file also needs the index entry's size and SHA-256. The verifier checks every
// byte against the chain and the CIDs anyway.
// MUSEUM_REPO, when given, is the Museum clone to read instead of the one FILES_BUILD/records.json names.
//   node gateway_mainnet.mjs PORT WORK TOOLKIT FILES_BUILD [MUSEUM_REPO]
import { createServer } from "node:http";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [PORT, WORK, TOOLKIT, FILES_BUILD, MUSEUM_REPO] = process.argv.slice(2);
const { rawCidV1, unixfsFileCidV1, cidToString } = await import(pathToFileURL(join(TOOLKIT, "dist", "index.js")).href);
const fileCid = (b) => cidToString(b.length <= 1 << 20 ? rawCidV1(new Uint8Array(b)) : unixfsFileCidV1(new Uint8Array(b)));
const rawCid = (b) => cidToString(rawCidV1(new Uint8Array(b)));
const sha256 = (b) => createHash("sha256").update(b).digest("hex");

const plan = JSON.parse(readFileSync(join(WORK, "plan", "plan.json"), "utf8"));
const byCid = new Map();
for (const f of readdirSync(join(WORK, "build", "payloads"))) {
  const b = readFileSync(join(WORK, "build", "payloads", f));   // kept: what is served is what gave the CID
  byCid.set(rawCid(b), () => b);
}
const manifest = readFileSync(join(WORK, "plan", "manifest.json"));
if (fileCid(manifest) !== plan.manifestCid) throw new Error("manifest.json does not give plan.json's manifestCid");
byCid.set(plan.manifestCid, () => manifest);
const indexBytes = readFileSync(join(WORK, "build", "file-index.local.json"));
if (fileCid(indexBytes) !== plan.rootCid || sha256(indexBytes) !== plan.rootSha256)
  throw new Error("file-index.local.json does not give plan.json's rootCid");
byCid.set(plan.rootCid, () => indexBytes);
const meta = JSON.parse(readFileSync(join(FILES_BUILD, "records.json"), "utf8"));
const museumRepo = MUSEUM_REPO || meta.museumRepo;
const files = JSON.parse(readFileSync(join(FILES_BUILD, "files.json"), "utf8"));
const index = JSON.parse(indexBytes.toString("utf8"));
for (const [path, e] of Object.entries(index.files)) {
  const f = files[path];
  if (!f) throw new Error(`${path}: in the file index, not in ${FILES_BUILD}/files.json`);
  const read = () => {
    if (f.git_blob) return execFileSync("git", ["-C", museumRepo, "cat-file", "blob", f.git_blob], { maxBuffer: 1 << 30 });
    if (f.origin === "museum" || f.origin === "museum-media") {
      let b = execFileSync("git", ["-C", museumRepo, "show", `${f.commit ?? meta.museumCommit}:${f.repo_path ?? path}`], { maxBuffer: 1 << 30 });
      if (path.endsWith(".md")) b = Buffer.from(b.toString("binary").replace(/\r\n/g, "\n"), "binary");
      return b;
    }
    const x = join(FILES_BUILD, "extra", path);
    if (!existsSync(x)) throw new Error(`no bytes for ${path}`);
    return readFileSync(x);
  };
  byCid.set(e.cid, () => {
    const b = read();
    if (b.length !== e.bytes || sha256(b) !== e.sha256 || fileCid(b) !== e.cid)
      throw new Error(`${path}: the bytes are not the index entry's`);
    return b;
  });
}
let served = 0, missing = 0;
const server = createServer((req, res) => {
  const m = /^\/ipfs\/([a-z2-7]+)$/.exec(req.url ?? "");
  const get = m && byCid.get(m[1]);
  if (!get) { missing++; res.writeHead(404); res.end(); return; }
  let b;
  try { b = get(); } catch { missing++; res.writeHead(404); res.end(); return; }
  served++;
  res.writeHead(200, { "content-type": "application/octet-stream", "content-length": b.length });
  res.end(b);
});
// Reading a file blocks the event loop (execFileSync). After a block longer than Node's 5 s keep-alive timeout, the
// server would close the verifier's other sockets as their next requests arrive, and those fetches would fail. With
// no timeout here, only the client closes an idle socket.
server.keepAliveTimeout = 0;
server.listen(Number(PORT), "127.0.0.1", () => console.log(`gateway on http://127.0.0.1:${PORT}: ${byCid.size} CIDs`));
process.on("SIGTERM", () => { console.log(`served ${served}, not found ${missing}`); process.exit(0); });
