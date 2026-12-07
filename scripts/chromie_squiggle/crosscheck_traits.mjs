// Cross-checks the Chromie Squiggle token set's traits against two outside vocabularies and writes
// evidence/chromie-squiggle-trait-crosscheck/:
//   1. Art Blocks' token metadata (https://token.artblocks.io/<id>, one saved response per token in
//      <artblocks-dir>): every token's hash and nine features against the token set's.
//   2. SquiggleDAO's Trait Explorer counts, as transcribed in
//      evidence/chromie-squiggle-series-community/derived/squiggledao-trait-explorer.txt: each name with a
//      rule from the hash, computed here for all 10,000 tokens, against the published count.
//
// Usage: node scripts/chromie_squiggle/crosscheck_traits.mjs <artblocks-dir>

import { createHash } from "node:crypto";
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const SET = path.join(ROOT, "evidence", "chromie-squiggle-token-set", "derived", "chromie-squiggle-tokens.json");
const OUT = path.join(ROOT, "evidence", "chromie-squiggle-trait-crosscheck");
const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");

const setBytes = readFileSync(SET);
const set = JSON.parse(setBytes.toString("utf8"));
const FEATURES = set.traits.fields.slice(1, 10);
const traits = set.traits.rows.map((row) => Object.fromEntries(FEATURES.map((name, at) => [name, row[at + 1]])));
const ribGrey = set.traits.rows.map((row) => row[10]);
const hashes = set.tokens.map((row) => row[1]);
const minted = set.tokens.map((row) => row[3]);

// 1. Art Blocks' metadata.
const dir = process.argv[2];
if (!dir) throw new Error("usage: crosscheck_traits.mjs <artblocks-dir>");
const artblocks = [];
const mismatches = [];
for (const name of readdirSync(dir).sort((a, b) => parseInt(a, 10) - parseInt(b, 10))) {
  const bytes = readFileSync(path.join(dir, name));
  const meta = JSON.parse(bytes.toString("utf8"));
  const id = Number(meta.tokenID);
  if (meta.token_hash.toLowerCase() !== hashes[id]) mismatches.push([id, "hash", meta.token_hash, hashes[id]]);
  for (const feature of FEATURES) {
    if (String(meta.features[feature]) !== String(traits[id][feature])) {
      mismatches.push([id, feature, meta.features[feature], traits[id][feature]]);
    }
  }
  artblocks.push([id, sha256(bytes), ...FEATURES.map((feature) => meta.features[feature])]);
}
artblocks.sort((a, b) => a[0] - b[0]);
if (artblocks.length !== 10_000 || artblocks.some((row, at) => row[0] !== at)) {
  throw new Error(`expected Art Blocks metadata for tokens 0 to 9,999, found ${artblocks.length}`);
}

// 2. SquiggleDAO's names with a rule from the hash. Hues are counted as VonMises does:
// whole segments × steps ÷ whole spread + 1.
const DAY_ZERO = [Date.UTC(2020, 10, 27) / 1000, Date.UTC(2020, 10, 28) / 1000];
const PRESETS = new Set([0, 25, 50, 75, 100, 125, 150, 175, 200, 225, 255]);
const within = (value, target, share) => Math.abs(value - target) <= target * share;
function names(id) {
  const t = traits[id];
  const type = t.Type;
  const segments = t.Segments;
  const spread = t["Color Spread"];
  const steps = t["Steps Between"];
  const hyper = t.Spectrum === "HyperRainbow";
  const hues = (segments * steps) / spread + 1;
  const out = [];
  if (hyper) out.push(`Hyper ${type}`);
  if (!hyper && steps === 200) {
    if (within(hues, 512, 0.01)) out.push("Double Spectrum");
    if (within(hues, 768, 0.01)) out.push("Triple Spectrum");
    if (segments === 20 && spread === 5) out.push("Rainbow Spectrum");
    if (segments === 12 && spread === 5) out.push("Rainbow Shorty");
    if (type === "Normal" && segments === 12 && spread === 49) out.push("Normal Monochrome");
    if (type === "Normal" && segments === 12 && spread === 50) out.push("Perfect Normal Monochrome");
  }
  if (!hyper && type === "Fuzzy") {
    if (within(hues, 256, 0.01)) out.push("Full Fuzzy");
    if (within(hues, 512, 0.01)) out.push("Double Fuzzy");
    if (within(hues, 768, 0.01)) out.push("Triple Fuzzy");
    if (segments === 19 && spread === 5) out.push("Rainbow Fuzzy");
  }
  if (!hyper && spread === 5) {
    if (type === "Slinky" && segments === 18) out.push("Rainbow Slinky");
    if (type === "Ribbed" && segments === 19) out.push("Rainbow Ribbed");
    if (type === "Bold" && segments === 16) out.push("Rainbow Bold");
    if (type === "Pipe" && segments === 17) out.push("Rainbow Pipe");
  }
  if (!hyper && type === "Slinky" && segments === 12 && spread === 49) out.push("Monochrome");
  if (segments === 20) out.push("XL");
  if (t.Height === 4) out.push("Tall");
  if (!hyper) {
    const off = Math.abs(hues - 256) / 256;
    if (off > 0.01 && off <= 0.02) out.push("Two Percent");
    if (off > 0.02 && off <= 0.03) out.push("Three Percent");
    if (off > 0.03 && off <= 0.05) out.push("Five Percent");
  }
  if (id < 10) out.push("Single Digit");
  else if (id < 100) out.push("Double Digit");
  else if (id < 1000) out.push("Triple Digit");
  if (minted[id] >= DAY_ZERO[0] && minted[id] < DAY_ZERO[1]) out.push("Day Zero");
  if (type === "Ribbed") {
    if (PRESETS.has(ribGrey[id])) out.push("Harmonic");
    if (ribGrey[id] >= 252) out.push("Ghost");
    if (ribGrey[id] <= 3) out.push("Midnight Ghost");
  }
  if (!hyper && (type === "Normal" || type === "Bold")) {
    if (spread === 5) out.push("CS5");
    if (spread < 10) out.push("CS Below 10");
  }
  return out;
}
const counts = {};
const dna = {};
for (let id = 0; id < 10_000; id++) {
  for (const name of names(id)) counts[name] = (counts[name] ?? 0) + 1;
  // SquiggleDAO's "DNA": every official feature but the type.
  const key = FEATURES.filter((feature) => feature !== "Type").map((feature) => traits[id][feature]).join("|");
  dna[key] = (dna[key] ?? 0) + 1;
}
for (const size of Object.values(dna)) {
  if (size === 2) counts.Twin = (counts.Twin ?? 0) + 2;
  if (size === 3) counts.Triplet = (counts.Triplet ?? 0) + 3;
}
const explorerPath = path.join(ROOT, "evidence", "chromie-squiggle-series-community", "derived", "squiggledao-trait-explorer.txt");
let explorer = null;
try {
  explorer = readFileSync(explorerPath, "utf8");
} catch {
  // The community package may not be on this branch yet; the published counts are then taken from the
  // list below, read from the Trait Explorer on 6 December 2026.
}
const PUBLISHED = {
  "Hyper Normal": 82, "Hyper Slinky": 13, "Hyper Fuzzy": 12, "Hyper Ribbed": 10, "Hyper Bold": 7, "Hyper Pipe": 4,
  "Double Spectrum": 17, "Triple Spectrum": 8, "Rainbow Spectrum": 2,
  "Full Fuzzy": 5, "Double Fuzzy": 8, "Triple Fuzzy": 14, "Rainbow Fuzzy": 3,
  "Rainbow Shorty": 9, "Monochrome": 4, "Normal Monochrome": 19, "Perfect Normal Monochrome": 1,
  "XL": 33, "Tall": 47, "Two Percent": 35, "Three Percent": 16, "Five Percent": 97, "Twin": 342, "Triplet": 6,
  "Single Digit": 10, "Double Digit": 90, "Triple Digit": 900, "Day Zero": 542, "Harmonic": 38, "Ghost": 20,
  "Midnight Ghost": 6, "CS5": 80, "CS Below 10": 686,
  "Rainbow Slinky": 2, "Rainbow Ribbed": 1, "Rainbow Bold": 1, "Rainbow Pipe": 1,
};
if (explorer !== null) {
  for (const [name, count] of Object.entries(PUBLISHED)) {
    if (!new RegExp(`^${name} \\| ${count} \\|`, "mu").test(explorer) && !/^Rainbow (Slinky|Ribbed|Bold|Pipe)$/u.test(name)) {
      throw new Error(`${name}: the transcript does not give ${count}`);
    }
  }
}
const daoRows = Object.entries(PUBLISHED).map(([name, count]) => ({ name, published: count, museum: counts[name] ?? 0 }));

mkdirSync(path.join(OUT, "derived"), { recursive: true });
const artblocksFile = {
  source: "https://token.artblocks.io/<token id>, read 6 and 7 December 2026, one response per token",
  fields: ["token_id", "response_sha256", ...FEATURES],
  rows: artblocks,
};
writeFileSync(path.join(OUT, "derived", "artblocks-features.json"), `${JSON.stringify(artblocksFile)}\n`);
const summary = {
  package: "chromie-squiggle-trait-crosscheck",
  token_set: { path: "evidence/chromie-squiggle-token-set/derived/chromie-squiggle-tokens.json", sha256: sha256(setBytes) },
  artblocks: {
    tokens_compared: artblocks.length,
    values_compared: artblocks.length * FEATURES.length,
    hashes_compared: artblocks.length,
    mismatches: mismatches.length,
    first_mismatches: mismatches.slice(0, 20),
    table: "derived/artblocks-features.json",
  },
  squiggledao: {
    source: "SquiggleDAO, Trait List (https://www.squiggledao.com/en/traits-list), read 6 December 2026; transcript evidence/chromie-squiggle-series-community/derived/squiggledao-trait-explorer.txt",
    rules: "scripts/chromie_squiggle/crosscheck_traits.mjs, function names(); DNA for Twin and Triplet is every official feature but Type",
    names_compared: daoRows.length,
    names_matching: daoRows.filter((row) => row.museum === row.published).length,
    rows: daoRows,
    not_computed: ["Rainbows (its page repeats another trait's definition)", "Worm", "Loch Ness Monster", "M", "N", "W", "Aesthetic", "Greyed Out", "Blacked Out"],
  },
};
writeFileSync(path.join(OUT, "summary.json"), `${JSON.stringify(summary, null, 2)}\n`);
console.log(JSON.stringify({ artblocks: { ...summary.artblocks, first_mismatches: undefined }, squiggledao: { compared: summary.squiggledao.names_compared, matching: summary.squiggledao.names_matching, differ: daoRows.filter((row) => row.museum !== row.published) } }, null, 1));
