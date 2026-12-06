// Runs toolkit v0.5.5's four exporters (Linked Art, IIIF, LIDO, PREMIS) over the beta.3 registry's catalog after
// release 6: every subject's current version (build/current-after.json from build_rel6.py: the current payloads of
// releases 1 to 5 for the subjects release 6 leaves alone, release 6's for the rest). Reads only local files. Writes every Linked Art
// document and IIIF resource to build/exports/release-6/ for the official schemas (scripts/standards-schemas.mjs).
//   node exports_rel6.mjs [BUILD_DIR] [TOOLKIT_DIST]      default build/ and ../toolkit-0.5.5-r2/dist
import { readFileSync, existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";
import { execFileSync } from "node:child_process";

const HERE = new URL(".", import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1");
const APP = process.argv[3] ?? join(HERE, "..", "toolkit-0.5.5-r2", "dist");
const { exportLinkedArt } = await import(`file:///${APP}/linkedArt/index.js`);
const { buildIiif, iiifImageNeeds } = await import(`file:///${APP}/iiif.js`);
const { imageSize } = await import(`file:///${APP}/imageSize.js`);
const { toLido } = await import(`file:///${APP}/lido.js`);
const { toPremis } = await import(`file:///${APP}/premis.js`);
const { keccak256 } = await import(`file:///${join(APP, "..", "node_modules", "viem", "_esm", "index.js")}`);

const S = join(HERE, "..");
// the IPFS gateway the exports name for content (README: MUSEUM_IPFS_GATEWAY)
const GATEWAY = process.env.MUSEUM_IPFS_GATEWAY ?? "https://media.6529.io/ipfs/";
const BUILD = process.argv[2] ?? join(HERE, "build");
const REGISTRY = "eip155:11155111:0xd21b24ae64d82685b0752db11fe6af473999a55c";
const SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68";
const meta = JSON.parse(readFileSync(join(BUILD, "records.json"), "utf8"));
const after = JSON.parse(readFileSync(join(BUILD, "current-after.json"), "utf8"));
if (meta.registry !== REGISTRY || meta.release !== 6) throw new Error("build/records.json is not release 6 of the beta.3 registry");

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

const records = [];
for (const [lid, a] of Object.entries(after)) {
  const bytes = readFileSync(join(S, a.payload));
  const digest = keccak256(bytes);
  if (digest !== a.digest) throw new Error(`${lid}: bytes differ from current-after.json`);
  const subjectId = a.subjectId;
  records.push({
    registry: REGISTRY, subjectId, version: a.version, payload: JSON.parse(bytes.toString("utf8")),
    contentHash: { algorithm: 1, digest }, digest, digestAlgorithm: 1, cid: rawCid(bytes), size: bytes.length,
    publisher: SAFE, deleted: false,
    // as the earlier releases' exports did: the version's effectiveAt stands in for its block time (not published)
    publishedAt: Math.floor(Date.parse(JSON.parse(bytes.toString("utf8")).effective_at) / 1000),
  });
}

// image sizes for IIIF, from the bytes the file index names (the Museum tree, or release 2's catalog files)
const files = JSON.parse(readFileSync(join(BUILD, "files.json"), "utf8"));
const bySha = new Map(Object.entries(files).map(([p, e]) => ["0x" + e.sha256, [p, e]]));
const sizes = new Map();
for (const n of iiifImageNeeds(records)) {
  const hit = bySha.get(n.sha256.toLowerCase());
  let b;
  if (hit) b = execFileSync("git", ["-C", meta.museumRepo, "show", `${hit[1].commit ?? meta.museumCommit}:${hit[1].repo_path ?? hit[0]}`], { maxBuffer: 1 << 30 });
  else if (existsSync(join(S, "pin-catalog", "files", n.cid))) b = readFileSync(join(S, "pin-catalog", "files", n.cid));
  if (!b) continue;
  const s = imageSize(new Uint8Array(b));
  if (s) sizes.set(n.cid, s);
}

const la = exportLinkedArt(records, { baseUri: "https://example.org/la/", contentUrl: (c) => `${GATEWAY}${c}` });
const byType = {};
for (const d of la.documents) byType[d.type] = (byType[d.type] ?? 0) + 1;
const iiif = buildIiif(records, { baseUri: "https://example.org/iiif/", registry: REGISTRY, imageSizes: sizes, gateway: GATEWAY });
const lido = toLido(records, { registry: REGISTRY, gateway: GATEWAY });
const premis = toPremis(records, { registry: REGISTRY, owner: SAFE, release: { id: 6 } });
const out = {
  records: records.length,
  linkedArt: { documents: la.documents.length, byType, skipped: la.skipped.length, omitted: la.omitted?.length, notes: la.notes.length },
  iiif: { manifests: iiif.manifests?.length, collections: iiif.collections?.length, images: sizes.size, skipped: iiif.skipped?.length, omitted: iiif.omitted?.length },
  lido: { records: lido.subjects.length, bytes: Buffer.byteLength(lido.xml), omitted: lido.omitted?.length },
  premis: { objects: premis.objects, events: premis.events, agents: premis.agents, rights: premis.rightsStatements, omitted: premis.omitted?.length },
  aatInLinkedArt: (JSON.stringify(la.documents).match(/vocab\.getty\.edu\/aat\//g) ?? []).length,
};
// IIIF Manifests that carry `rights`, by the URI
const manifestRights = {};
let withRights = 0;
for (const m of iiif.manifests ?? []) {
  if (m.json.rights) { withRights++; manifestRights[m.json.rights] = (manifestRights[m.json.rights] ?? 0) + 1; }
}
out.iiif.manifestsWithRights = withRights;
out.iiif.rightsByUri = manifestRights;
console.log("== the beta.3 registry after release 6");
console.log(JSON.stringify(out, null, 1));
const dir = join(BUILD, "exports", "release-6");
rmSync(dir, { recursive: true, force: true });
mkdirSync(join(dir, "linked-art"), { recursive: true });
mkdirSync(join(dir, "iiif"), { recursive: true });
la.documents.forEach((d, i) => writeFileSync(join(dir, "linked-art", `${String(i).padStart(5, "0")}.json`), JSON.stringify(d)));
for (const f of [...(iiif.manifests ?? []), ...(iiif.collections ?? [])]) {
  const name = f.path.replace(/[^A-Za-z0-9._-]+/g, "_");
  writeFileSync(join(dir, "iiif", name.endsWith(".json") ? name : name + ".json"), JSON.stringify(f.json));
}
writeFileSync(join(dir, "lido.xml"), lido.xml);
writeFileSync(join(dir, "premis.xml"), premis.xml);
const skippedReasons = {};
for (const s of la.skipped) skippedReasons[s.reason ?? JSON.stringify(s).slice(0, 80)] = (skippedReasons[s.reason ?? JSON.stringify(s).slice(0, 80)] ?? 0) + 1;
console.log("Linked Art skipped, by reason:", JSON.stringify(skippedReasons, null, 1));
