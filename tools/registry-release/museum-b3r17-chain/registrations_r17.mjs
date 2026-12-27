// What release 17 needs registered on the beta.3 registry before it opens: the RFC8785_JCS canonicalization, and
// each record type and V1.2 schema its records use. Reads the registry's registrations with toolkit v0.7.2 at the
// block beta3-state.json was read at, and checks each one against profile.json of toolkit v0.7.2 (ID; for the
// canonicalization its literal and spec CID; for a schema its document hash and CID). Anything missing becomes a
// governance SafeTx built with toolkit v0.7.2's buildGovernanceSafeTxs for the registry's pin, from the given Safe
// nonce. Writes registrations.json (safeTxs is empty when nothing is missing) only when no check finds a problem;
// otherwise it prints the problems, removes any earlier registrations.json and exits 1. Sends nothing, signs nothing.
//   node registrations_r17.mjs SAFE_NONCE [RPC]
import { readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

// the folder as a file-system path, decoded (review fix, release 2 on mainnet: a path with a space or a %)
const HERE = fileURLToPath(new URL(".", import.meta.url));
// an earlier registrations.json goes before the toolkit loads and before any read, so that it never stands for this
// state (review fix, release 2 on mainnet: a load or read that fails would otherwise leave it in place)
rmSync(join(HERE, "registrations.json"), { force: true });
const S = join(HERE, "..");
const TK = join(S, "toolkit-0.7.2");
const { makeClient, readOverview, readRegistrations, buildGovernanceSafeTxs, findPin, encodeAction, literalId } = await import(
  pathToFileURL(join(TK, "dist", "index.js")).href
);
const prof = JSON.parse(readFileSync(join(TK, "profile", "profile.json"), "utf8"));
const plan = JSON.parse(readFileSync(join(HERE, "plan.json"), "utf8"));
const state = JSON.parse(readFileSync(join(HERE, "beta3-state.json"), "utf8"));
const nonce = BigInt(process.argv[2] ?? state.safeNonce);
const RPC = process.argv[3] ?? process.env.MUSEUM_RPC ?? "https://ethereum-sepolia-rpc.publicnode.com";
const pin = findPin(11155111, plan.address);
if (!pin) throw new Error("toolkit 0.7.2 has no pin for the beta.3 registry");

const client = makeClient(11155111, RPC);
const blockNumber = BigInt(state.block);
const overview = await readOverview(client, plan.address, { chainId: 11155111, blockNumber });
const regs = await readRegistrations(client, plan.address, overview, blockNumber);
const has = (list, id) => list.find((x) => x.id.toLowerCase() === id.toLowerCase());
const actions = [];
const checked = [];
const problems = [];
const jcs = prof.canonicalizations.find((c) => c.literal === "RFC8785_JCS");
const gotJcs = has(regs.canonicalizations, jcs.id);
if (!gotJcs) actions.push({ kind: "registerCanonicalization", literal: jcs.literal, specCid: jcs.specCidHex });
else {
  if (gotJcs.literal !== jcs.literal || gotJcs.specCid.toLowerCase() !== jcs.specCidHex.toLowerCase())
    problems.push(`canonicalization ${jcs.literal}: registered as ${gotJcs.literal} with spec CID ${gotJcs.specCid}, profile.json gives ${jcs.literal} with ${jcs.specCidHex}`);
  checked.push(`canonicalization ${jcs.literal}`);
}
for (const t of [...new Set(plan.records.map((r) => r.recordType))].sort()) {
  const want = prof.recordTypes.find((x) => x.literal === t);
  if (!want || want.id !== literalId(t)) throw new Error(`record type ${t}: not in profile.json`);
  if (!has(regs.recordTypes, want.id)) actions.push({ kind: "registerRecordType", literal: t });
  else checked.push(`record type ${t}`);
}
for (const id of [...new Set(plan.records.map((r) => r.schemaId))].sort()) {
  const s = prof.schemas.find((x) => x.id.toLowerCase() === id.toLowerCase());
  if (!s || !s.literal.endsWith("_V1.2")) throw new Error(`schema ${id}: not a V1.2 schema of profile.json`);
  const got = has(regs.schemas, id);
  if (!got) {
    actions.push({ kind: "registerSchema", literal: s.literal, cid: s.documentCidHex, document: "0x",
      documentHash: { algorithm: s.documentHash.algorithm, digest: s.documentHash.digest, canonicalizationId: s.documentHash.canonicalizationId } });
    continue;
  }
  if (got.documentHash.digest.toLowerCase() !== s.documentHash.digest.toLowerCase() || got.cid.toLowerCase() !== s.documentCidHex.toLowerCase())
    problems.push(`schema ${s.literal}: registered with another document hash or CID`);
  checked.push(`schema ${s.literal}`);
}
const txs = actions.length ? buildGovernanceSafeTxs(pin, actions, nonce) : [];
const out = {
  pin: { chainId: pin.chainId, registry: pin.registry, safe: pin.safe, name: pin.name },
  atBlock: Number(blockNumber), registered: { canonicalizations: regs.canonicalizations.length, recordTypes: regs.recordTypes.length, schemas: regs.schemas.length },
  alreadyRegistered: checked,
  calls: actions.map((a) => ({ kind: a.kind, literal: a.literal, data: encodeAction(a) })),
  safeTxs: txs.map((t) => ({ to: t.tx.to, value: "0", data: t.tx.data, operation: t.tx.operation, nonce: Number(t.tx.nonce),
    hash: t.hash, risk: t.risk, calls: t.actions.map((a) => `${a.kind} ${a.literal}`) })),
  problems,
};
if (problems.length) {
  // an earlier registrations.json must not stand in for this state
  rmSync(join(HERE, "registrations.json"), { force: true });
  console.error(`registry at block ${blockNumber}: registrations.json not written; ${problems.length} problem(s):\n  ${problems.join("\n  ")}`);
  process.exit(1);
}
writeFileSync(join(HERE, "registrations.json"), JSON.stringify(out, null, 1));
console.log(`registry at block ${blockNumber}: ${regs.canonicalizations.length} canonicalizations, ${regs.recordTypes.length} record types, ` +
  `${regs.schemas.length} schemas registered; release 17 uses ${checked.length} of them, all registered as profile.json gives`);
console.log(actions.length ? `${actions.length} registrations needed, in ${txs.length} SafeTxs from nonce ${nonce}` : "registrations needed: none");
process.exit(0);
