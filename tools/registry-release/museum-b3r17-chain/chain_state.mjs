// Reads the registry's state read-only with toolkit v0.7.2, at one finalized block: the overview, the
// release headers and every version of every subject. Writes chain-state.json, which current.py compares
// with the published payloads of releases 1 to 3. Sends nothing.
//   node chain_state.mjs [RPC]       default: MUSEUM_ARCHIVE_RPC, else the Tenderly public Sepolia gateway (keeps old state)
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

// the folder as a file-system path, decoded (review fix, release 2 on mainnet: a path with a space or a %)
const HERE = fileURLToPath(new URL(".", import.meta.url));
const TK = join(HERE, "..", "toolkit-0.7.2", "dist");   // toolkit v0.7.2 (bec0b1d)
const { makeClient, readOverview, readAllVersions, provenanceRegistryAbi } = await import(pathToFileURL(join(TK, "index.js")).href);

const RPC = process.argv[2] ?? process.env.MUSEUM_ARCHIVE_RPC ?? "https://sepolia.gateway.tenderly.co";
const REGISTRY = "0x10e1c00D13c9281d9aed0c8581C41fEA95C2bc03";
const client = makeClient(11155111, RPC);
const fin = await client.getBlock({ blockTag: "finalized" });
const blockNumber = fin.number;
const overview = await readOverview(client, REGISTRY, { chainId: 11155111, blockNumber });
const releases = [];
for (let i = 1; i <= overview.releaseCount; i++) {
  const r = await client.readContract({ address: REGISTRY, abi: provenanceRegistryAbi, functionName: "getRelease", args: [i], blockNumber });
  releases.push({ releaseId: r.releaseId, isSealed: r.isSealed, recordCount: r.recordCount, firstSequence: r.firstSequence,
    manifestCid: r.manifestCid, rootCid: r.rootCid, sourceCommit: r.sourceCommit, label: r.label, sealedAt: r.sealedAt });
}
let last = 0;
const versions = await readAllVersions(client, REGISTRY, overview.subjectCount, (done, total) => {
  if (done - last >= 500 || done === total) { last = done; process.stderr.write(`subjects ${done}/${total}\n`); }
}, blockNumber);
const out = {
  rpc: RPC, block: Number(blockNumber), blockHash: fin.hash, blockTime: Number(fin.timestamp), overview, releases,
  versions: versions.map((v) => ({ subjectId: v.subjectId, recordType: v.recordType, version: v.version, sequence: v.sequence,
    releaseId: v.releaseId, schemaId: v.schemaId, digest: v.contentHash.digest, algorithm: v.contentHash.algorithm,
    effectiveAt: Number(v.effectiveAt), deleted: v.deleted, cid: v.cid, label: v.label })),
};
writeFileSync(join(HERE, "chain-state.json"), JSON.stringify(out, (k, v) => (typeof v === "bigint" ? Number(v) : v), 1));
console.log(`finalized block ${out.block}: ${overview.subjectCount} subjects, ${versions.length} versions, ` +
  `releaseCount ${overview.releaseCount}, sequenceCount ${overview.sequenceCount}, openReleaseId ${overview.openReleaseId}, ` +
  `schemaCount ${overview.schemaCount}`);
