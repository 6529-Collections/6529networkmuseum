// Reads the beta.3 registry 0xD21b24aE64D82685B0752db11Fe6af473999A55C read-only with toolkit v0.5.5 at one block
// (default: the finalized block) and checks that it holds exactly releases 1 to 5 as built and sent: the overview,
// both release headers against the manifests and roots sent, and every version of every subject against the
// release's records.json and payload bytes (S/museum-b3/build, S/museum-b3r2/build, S/museum-b3r3/build, S/museum-b3r4/build and S/museum-b3r5/build for releases 1 to 5).
// Writes beta3-state.json: each subject's current version (its newest, none is deleted) with the local payload
// that holds it, and every version's number, release and effective time, the state build_rel6.py builds release 6 on.
// Sends nothing.
//   node beta3_state.mjs [RPC] [BLOCK]        exit 1 on any difference
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const HERE = new URL(".", import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1");
const S = join(HERE, "..");
const TK = join(S, "toolkit-0.5.5-r2", "dist");
const { makeClient, readOverview, readAllVersions, provenanceRegistryAbi, cidToString } = await import(`file:///${TK}/index.js`);
const { keccak256 } = await import(`file:///${join(S, "toolkit-0.5.5-r2", "node_modules", "viem", "_esm", "index.js")}`);

const RPC = process.argv[2] ?? process.env.MUSEUM_RPC ?? "https://ethereum-sepolia-rpc.publicnode.com";
const REGISTRY = "0xD21b24aE64D82685B0752db11Fe6af473999A55C";
const SAFE = "0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68";
// the releases the registry holds, as built and sent (read only)
const RELEASES = [
  { id: 1, build: join(S, "museum-b3", "build"), manifest: join(S, "museum-b3-chain", "manifest.json"),
    manifestCid: "bafkreibkdkrqpa5xx75jsecbeaxfilqqlmqzsfgpbcdqobmjhzw75g3foe",
    rootCid: "bafybeicob66bgwvu4hnaked6mr7qik267egvmpnkolpqbxgv74yypu4feq",
    commit: "fd33769fcba051c42bc8bbd54112de08b257f08b", records: 3467 },
  { id: 2, build: join(S, "museum-b3r2", "build"), manifest: join(S, "museum-b3r2-chain", "manifest.json"),
    manifestCid: "bafkreicd3e5ywelhvh335aygxr3rguk7hhy54dhoigbqxbgzl53vw36yra",
    rootCid: "bafybeidqefxeoixewppz52btkazub5nb3yu4ddmvjqit5oqpr2hupt2uye",
    commit: "4c7ea4f7d952db8f30aa3419003f029aef22844a", records: 206 },
  { id: 3, build: join(S, "museum-b3r3", "build"), manifest: join(S, "museum-b3r3-chain", "manifest.json"),
    manifestCid: "bafkreiespbxejp3cavzy57f7xxsfoczurxmqzxkz7ls7axk7ifehlvnp5m",
    rootCid: "bafybeiaztpseatzsfhnxjlul4wm7xn64bqmzv6j46aippilquj3effwakq",
    commit: "b00e91d83c6ccd78259ff5bcf909799c999c5347", records: 728 },
  { id: 4, build: join(S, "museum-b3r4", "build"), manifest: join(S, "museum-b3r4-chain", "manifest.json"),
    manifestCid: "bafkreiap36w64wvbuxg32lwos3a4ayecj6w5iuxew4chb5fqytm7fvoptu",
    rootCid: "bafybeidhotmrmjxexgvpsgzm26mkqnt6e65twtvwnwsbm7m6fss2h7lq7i",
    commit: "d5123a495eb28e9b8d9221ad5e929e32cd557181", records: 13 },
  { id: 5, build: join(S, "museum-b3r5", "build"), manifest: join(S, "museum-b3r5-chain", "manifest.json"),
    manifestCid: "bafkreihjyxjxeh5bqsuzxst62ifilif2dodome7ozbrb7u4z4wzxytkore",
    rootCid: "bafybeiholcetlt3rf6fs64t3czteouagnbzniagazkl7fs4yzv2nzollr4",
    commit: "100bed74c3adcfca4893ee8a7cab07a2c6166970", records: 64 },
];

const keccak = (bytes) => keccak256(new Uint8Array(bytes));
const rawCid = (bytes) =>
  "0x" + Buffer.concat([Buffer.from([0x01, 0x55, 0x12, 0x20]), createHash("sha256").update(bytes).digest()]).toString("hex");

const client = makeClient(11155111, RPC);
const blockNumber = process.argv[3] ? BigInt(process.argv[3]) : (await client.getBlock({ blockTag: "finalized" })).number;
const block = await client.getBlock({ blockNumber });
const overview = await readOverview(client, REGISTRY, { chainId: 11155111, blockNumber });
const fails = [];
const fail = (m) => fails.push(m);

if (overview.owner.toLowerCase() !== SAFE.toLowerCase()) fail(`owner ${overview.owner}`);
if (overview.pendingOwner !== "0x0000000000000000000000000000000000000000") fail(`pendingOwner ${overview.pendingOwner}`);
if (overview.frozen) fail("the registry is frozen");
if (overview.openReleaseId !== 0) fail(`release ${overview.openReleaseId} is open`);
if (overview.releaseCount !== RELEASES.length) fail(`releaseCount ${overview.releaseCount}: release 6 is built on releases 1 to 5`);
if (overview.deletionCount !== 0) fail(`deletionCount ${overview.deletionCount}`);

// each release's header against what was sent, and its rows by subject ID
const rowsBySeq = new Map();
let firstSeq = 1;
const releases = [];
for (const R of RELEASES) {
  const r = await client.readContract({ address: REGISTRY, abi: provenanceRegistryAbi, functionName: "getRelease", args: [R.id], blockNumber });
  releases.push({ releaseId: r.releaseId, isSealed: r.isSealed, sealedAt: r.sealedAt, firstSequence: r.firstSequence,
    recordCount: r.recordCount, openedBy: r.openedBy, sealedBy: r.sealedBy, manifestCid: r.manifestCid,
    manifestDigest: r.manifestHash.digest, rootCid: r.rootCid, sourceCommit: r.sourceCommit, label: r.label });
  const meta = JSON.parse(readFileSync(join(R.build, "records.json"), "utf8"));
  const mbytes = readFileSync(R.manifest);
  if (!r.isSealed) fail(`release ${R.id} is not sealed`);
  if (r.recordCount !== R.records || r.recordCount !== meta.records.length || r.firstSequence !== firstSeq)
    fail(`release ${R.id}: ${r.recordCount} records from ${r.firstSequence}, built ${meta.records.length} from ${firstSeq}`);
  if (cidToString(r.manifestCid) !== R.manifestCid || rawCid(mbytes) !== r.manifestCid.toLowerCase() || keccak(mbytes) !== r.manifestHash.digest.toLowerCase())
    fail(`release ${R.id}: manifest ${cidToString(r.manifestCid)} is not the one sent`);
  if (cidToString(r.rootCid) !== R.rootCid) fail(`release ${R.id}: root ${cidToString(r.rootCid)}`);
  if (r.sourceCommit.toLowerCase() !== "0x" + R.commit || meta.museumCommit !== R.commit) fail(`release ${R.id}: source commit ${r.sourceCommit}`);
  for (const who of [r.openedBy, r.sealedBy]) if (who.toLowerCase() !== SAFE.toLowerCase()) fail(`release ${R.id} opened or sealed by ${who}`);
  // the manifest lists the release's rows in sequence order
  const manifest = JSON.parse(mbytes.toString("utf8"));
  const byLid = new Map(meta.records.map((x) => [x.local_id, x]));
  manifest.records.forEach((row, i) => rowsBySeq.set(firstSeq + i, { release: R, row: byLid.get(row.local_id) }));
  firstSeq += r.recordCount;
}

const versions = await readAllVersions(client, REGISTRY, overview.subjectCount, undefined, blockNumber);
if (versions.length !== overview.sequenceCount || overview.sequenceCount !== firstSeq - 1)
  fail(`${versions.length} versions, sequenceCount ${overview.sequenceCount}, the releases hold ${firstSeq - 1}`);
const subjects = {};
let bytesChecked = 0;
for (const v of versions) {
  const hit = rowsBySeq.get(v.sequence);
  if (!hit || !hit.row) { fail(`sequence ${v.sequence}: no release row`); continue; }
  const { release: R, row: r } = hit;
  if (r.subjectId.toLowerCase() !== v.subjectId.toLowerCase()) { fail(`sequence ${v.sequence}: subject ${v.subjectId}, the manifest's ${r.subjectId}`); continue; }
  const want = { version: r.version, releaseId: R.id, digest: r.contentHash.toLowerCase(), cid: r.rawCid.toLowerCase(), label: r.label,
    effectiveAt: r.effectiveAt, schemaId: keccak(Buffer.from(r.schema)), recordType: keccak(Buffer.from(r.record_type)), deleted: false };
  const got = { version: v.version, releaseId: v.releaseId, digest: v.contentHash.digest.toLowerCase(), cid: v.cid.toLowerCase(), label: v.label,
    effectiveAt: Number(v.effectiveAt), schemaId: v.schemaId.toLowerCase(), recordType: v.recordType.toLowerCase(), deleted: v.deleted };
  for (const k of Object.keys(want)) if (want[k] !== got[k]) fail(`${r.local_id} v${v.version}: ${k} on chain ${got[k]}, release ${R.id} ${want[k]}`);
  const b = readFileSync(join(R.build, r.payload));
  if (keccak(b) !== want.digest || rawCid(b) !== want.cid) fail(`${r.local_id} v${v.version}: local payload bytes differ from the chain`);
  else bytesChecked++;
  const s = (subjects[r.local_id] ??= { subjectId: v.subjectId, versions: [] });
  s.versions.push({ version: v.version, releaseId: v.releaseId, sequence: v.sequence, digest: want.digest, cid: want.cid,
    label: v.label, effectiveAt: Number(v.effectiveAt), payload: join(R.build, r.payload).replace(/\\/g, "/") });
}
for (const s of Object.values(subjects)) {
  s.versions.sort((a, b) => a.version - b.version);
  s.versions.forEach((x, i) => { if (x.version !== i + 1) fail(`${s.subjectId}: versions ${s.versions.map((y) => y.version)}`); });
  const cur = s.versions.at(-1);
  Object.assign(s, { version: cur.version, releaseId: cur.releaseId, digest: cur.digest, cid: cur.cid, label: cur.label,
    effectiveAt: cur.effectiveAt, payload: cur.payload });
}
if (Object.keys(subjects).length !== overview.subjectCount) fail(`${Object.keys(subjects).length} subjects, subjectCount ${overview.subjectCount}`);
const safeNonce = await client.readContract({ address: SAFE, abi: [{ type: "function", name: "nonce", stateMutability: "view", inputs: [], outputs: [{ type: "uint256" }] }], functionName: "nonce", blockNumber });
writeFileSync(join(HERE, "beta3-state.json"), JSON.stringify({
  rpc: RPC, registry: REGISTRY, block: Number(blockNumber), blockHash: block.hash, blockTime: Number(block.timestamp),
  safeNonce: Number(safeNonce), overview, releases, releaseBuilds: RELEASES, subjects, failures: fails,
}, (k, v) => (typeof v === "bigint" ? Number(v) : v), 1));
const byVersion = {};
for (const s of Object.values(subjects)) byVersion[s.version] = (byVersion[s.version] ?? 0) + 1;
console.log(`beta.3 at block ${blockNumber}: releaseCount ${overview.releaseCount}, ${overview.subjectCount} subjects, ${versions.length} versions, ` +
  `sequenceCount ${overview.sequenceCount}, openReleaseId ${overview.openReleaseId}, frozen ${overview.frozen}; Safe nonce ${safeNonce}`);
for (const r of releases)
  console.log(`release ${r.releaseId}: sealed ${r.isSealed}, ${r.recordCount} records from ${r.firstSequence}, manifest ${cidToString(r.manifestCid)}, ` +
    `root ${cidToString(r.rootCid)}, commit ${r.sourceCommit}`);
console.log(`current versions: ${JSON.stringify(byVersion)}; ${bytesChecked} of ${versions.length} versions match their local payload byte for byte; ` +
  `${fails.length} differences`);
for (const f of fails.slice(0, 20)) console.log("  FAIL", f);
process.exit(fails.length ? 1 : 0);
