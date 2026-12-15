// The release manifest's `tokens` member (profile docs/token-index.md), built with the toolkit's own
// buildTokenIndex over every payload of the build, then checked with tokenIndexProblems against a manifest
// draft of the build's rows.
//   node tokens_mainnet.mjs BUILD_DIR TOOLKIT_DIR OUT_JSON
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [build, toolkit, out] = process.argv.slice(2);
const { buildTokenIndex, tokenIndexProblems } = await import(pathToFileURL(join(toolkit, "dist", "index.js")).href);
const records = JSON.parse(readFileSync(join(build, "records.json"), "utf8")).records;
const versions = records.map((r) => ({
  subjectId: r.subjectId,
  payload: JSON.parse(readFileSync(join(build, r.payload), "utf8")),
}));
const tokens = buildTokenIndex(versions);
const draft = {
  kind: "6529-provenance release manifest v1",
  records: records.map((r) => ({ subject_id: r.subjectId, version: r.version, digest: r.contentHash })),
  tokens,
};
const problems = tokenIndexProblems(draft, versions);
if (problems.length) {
  console.error(problems.slice(0, 20).join("\n"));
  process.exit(1);
}
writeFileSync(out, JSON.stringify(tokens));
const n = Object.values(tokens).reduce((s, l) => s + l.length, 0);
console.log(`tokens: ${Object.keys(tokens).length} tokens, ${n} subject entries; tokenIndexProblems: none`);
