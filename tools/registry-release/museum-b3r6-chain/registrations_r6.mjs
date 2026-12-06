// What release 6 needs registered on the beta.3 registry before it opens: the RFC8785_JCS canonicalization, and
// each record type and V1.2 schema its records use. Reads the registry's registrations with toolkit v0.5.5 at the
// block beta3-state.json was read at, and checks each one against profile.json of toolkit v0.5.5 (ID, and for a
// schema its document hash and CID). Anything missing becomes a governance SafeTx built with toolkit v0.5.5's
// buildGovernanceSafeTxs for the registry's pin, from the given Safe nonce. Writes registrations.json (safeTxs is
// empty when nothing is missing). Sends nothing, signs nothing.
//   node registrations_r6.mjs SAFE_NONCE [RPC]
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const HERE = new URL(".", import.meta.url).pathname.replace(/^\/([A-Z]:)/, "$1");
const S = join(HERE, "..");
const TK = join(S, "toolkit-0.5.5-r2");
const { makeClient, readOverview, readRegistrations, buildGovernanceSafeTxs, findPin, encodeAction, literalId } = await import(
  `file:///${TK}/dist/index.js`
);
const prof = JSON.parse(readFileSync(join(TK, "profile", "profile.json"), "utf8"));
const plan = JSON.parse(readFileSync(join(HERE, "plan.json"), "utf8"));
const state = JSON.parse(readFileSync(join(HERE, "beta3-state.json"), "utf8"));
const nonce = BigInt(process.argv[2] ?? state.safeNonce);
const RPC = process.argv[3] ?? process.env.MUSEUM_RPC ?? "https://ethereum-sepolia-rpc.publicnode.com";
const pin = findPin(11155111, plan.address);
if (!pin) throw new Error("toolkit 0.5.5 has no pin for the beta.3 registry");

const client = makeClient(11155111, RPC);
const blockNumber = BigInt(state.block);
const overview = await readOverview(client, plan.address, { chainId: 11155111, blockNumber });
const regs = await readRegistrations(client, plan.address, overview, blockNumber);
const has = (list, id) => list.find((x) => x.id.toLowerCase() === id.toLowerCase());
const actions = [];
const checked = [];
const jcs = prof.canonicalizations.find((c) => c.literal === "RFC8785_JCS");
if (!has(regs.canonicalizations, jcs.id)) actions.push({ kind: "registerCanonicalization", literal: jcs.literal, specCid: jcs.specCidHex });
else checked.push(`canonicalization ${jcs.literal}`);
for (const t of [...new Set(plan.records.map((r) => r.recordType))].sort()) {
  const want = prof.recordTypes.find((x) => x.literal === t);
  if (!want || want.id !== literalId(t)) throw new Error(`record type ${t}: not in profile.json`);
  if (!has(regs.recordTypes, want.id)) actions.push({ kind: "registerRecordType", literal: t });
  else checked.push(`record type ${t}`);
}
const problems = [];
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
writeFileSync(join(HERE, "registrations.json"), JSON.stringify(out, null, 1));
console.log(`registry at block ${blockNumber}: ${regs.canonicalizations.length} canonicalizations, ${regs.recordTypes.length} record types, ` +
  `${regs.schemas.length} schemas registered; release 6 uses ${checked.length} of them, all registered as profile.json gives` +
  (problems.length ? `, except: ${problems.join("; ")}` : ""));
console.log(actions.length ? `${actions.length} registrations needed, in ${txs.length} SafeTxs from nonce ${nonce}` : "registrations needed: none");
process.exit(problems.length ? 1 : 0);
