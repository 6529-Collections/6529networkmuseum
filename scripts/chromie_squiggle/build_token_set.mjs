// Builds the Chromie Squiggle token set the 6529.io exhibition reads from IPFS:
// media/exhibitions/chromie-squiggle/chromie-squiggle-tokens.json (published on IPFS through the
// release's file index; the inputs stay in evidence/chromie-squiggle-token-set/).
//
// Inputs, all inside the evidence package:
//   derived/token-set.json         every token's hash and mint, from the chain reads
//                                  (evidence_block, pause_transaction, tokens[].mint)
//   derived/project-0-script.js.txt  the project 0 script as the contract stores it
//   derived/day-zero.json          27 November 2020 on the contract: projects added, mints
//
// The traits come from running the on-chain script's own code over each hash in a
// sandbox with the few p5.js functions its setup needs (map, createCanvas, colorMode,
// strokeWeight), then reading the values it assigns. Art Blocks' nine feature labels
// are derived from those values with the rules that reproduce its metadata (whole
// segments and spread rounded down; spectrum from whole segments × steps ÷ whole
// spread, on lines of 200 steps); `--check-artblocks <dir>` compares them with saved Art Blocks token
// metadata, one <token>.json per token.
//
// Usage: node scripts/chromie_squiggle/build_token_set.mjs [--check-artblocks <dir>]

import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const PACKAGE = path.join(ROOT, "evidence", "chromie-squiggle-token-set");
const DERIVED = path.join(PACKAGE, "derived");
const OUT = path.join(ROOT, "media", "exhibitions", "chromie-squiggle", "chromie-squiggle-tokens.json");
const CONTRACT = "0x059edd72cd353df5106d2b9cc5ab83a52287ac3a";

const read = (name) => JSON.parse(readFileSync(path.join(DERIVED, name), "utf8"));
const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");

const tokenSet = read("token-set.json");
const scriptBytes = readFileSync(path.join(DERIVED, "project-0-script.js.txt"));
const script = scriptBytes.toString("utf8");
if (scriptBytes.length !== 5519) throw new Error(`script is ${scriptBytes.length} bytes, not 5,519`);

// The values the script assigns at the top level and in setup(), read back in the
// same scope after setup() runs. Nothing in the script is changed.
const probe = new vm.Script(
  `${script}\n;setup();\n__out = { startColor, reverse, slinky, pipe, bold, segmented, fuzzy, segments, ht, spread, rib: decPairs[25] };`,
  { filename: "project-0-script.js" }
);

function runScript(hash) {
  const context = {
    tokenData: { tokenId: "", hashes: [hash] },
    windowWidth: 1200,
    windowHeight: 800,
    width: 0,
    height: 0,
    HSB: "hsb",
    UP_ARROW: 38,
    DOWN_ARROW: 40,
    SHIFT: 16,
    document: { getElementsByTagName: () => [{ addEventListener() {} }] },
    // p5.js 1.0.0's map(), unbounded.
    map: (n, a, b, c, d) => ((n - a) / (b - a)) * (d - c) + c,
    createCanvas(w, h) {
      this.width = w;
      this.height = h;
    },
    colorMode() {},
    strokeWeight() {},
    parseInt,
    Math,
    __out: null,
  };
  context.createCanvas = context.createCanvas.bind(context);
  vm.createContext(context);
  probe.runInContext(context);
  return context.__out;
}

function officialTraits(v) {
  const type = v.fuzzy
    ? "Fuzzy"
    : v.slinky && v.pipe
      ? "Pipe"
      : v.slinky
        ? "Slinky"
        : v.bold
          ? "Bold"
          : v.segmented
            ? "Ribbed"
            : "Normal";
  const steps = v.slinky ? 50 : v.fuzzy ? 1000 : 200;
  const segments = Math.floor(v.segments);
  const spread = v.spread === 0.5 ? 0.5 : Math.floor(v.spread);
  const range = (segments * steps) / spread;
  const distance = Math.abs(range - 255);
  const spectrum =
    v.spread === 0.5
      ? "HyperRainbow"
      : steps !== 200
        ? "Normal"
        : distance < 1
          ? "Perfect Spectrum"
          : distance < 5
            ? "Full Spectrum"
            : "Normal";
  return {
    Type: type,
    Height: Math.floor(v.ht),
    Segments: segments,
    Spectrum: spectrum,
    "Start Color": v.startColor,
    "End Color": Math.floor((v.startColor + range) % 255),
    "Color Spread": spread,
    "Steps Between": steps,
    "Color Direction": v.reverse ? "Reverse" : "Forward",
  };
}

const FEATURES = ["Type", "Height", "Segments", "Spectrum", "Start Color", "End Color", "Color Spread", "Steps Between", "Color Direction"];

const rows = tokenSet.tokens;
if (rows.length !== 10_000) throw new Error(`expected 10,000 tokens, found ${rows.length}`);
const pause = tokenSet.pause_transaction;
const traits = [];
for (const [index, row] of rows.entries()) {
  if (row.token_id !== index) throw new Error(`row ${index} is token ${row.token_id}`);
  const values = runScript(row.hash);
  const features = officialTraits(values);
  traits.push([index, ...FEATURES.map((name) => features[name]), values.rib]);
}

// Day 0: the three projects added on 27 November 2020 and the first mints.
const LAUNCH_DAY = path.join(ROOT, "evidence", "chromie-squiggle-launch-day", "derived", "day-zero.json");
const dayZero = existsSync(LAUNCH_DAY) ? JSON.parse(readFileSync(LAUNCH_DAY, "utf8")) : null;
let launch = null;
if (dayZero !== null) {
  const start = Date.UTC(2020, 10, 27) / 1000;
  const end = start + 86_400;
  const mints = dayZero.mints.slice().sort((a, b) => a.block - b.block || a.log_index - b.log_index);
  const mintRow = (m) => ({
    project_id: m.project_id,
    token_id: m.token_id,
    block: m.block,
    transaction_index: m.transaction_index,
    log_index: m.log_index,
    unix: m.unix,
    transaction: m.transaction,
    recipient: m.recipient,
    value_wei: m.value_wei,
  });
  launch = {
    day_start_unix: start,
    day_end_unix: end,
    projects: dayZero.projects.map((project) => {
      const own = mints.filter((m) => m.project_id === project.project_id && m.unix >= start && m.unix < end);
      return {
        project_id: project.project_id,
        name: project.name,
        artist: project.artist,
        added: project.added,
        max_invocations: project.max_invocations,
        minted_on_day: own.length,
        first_mint: mintRow(own[0]),
        last_mint_on_day: mintRow(own[own.length - 1]),
      };
    }),
    first_mints: mints.slice(0, 12).map(mintRow),
    source: dayZero.source,
  };
}

const output = {
  schema: "6529NM_CHROMIE_SQUIGGLE_TOKEN_SET_V1",
  title: "Chromie Squiggle by Snowfro: every token's hash, mint and traits",
  contract: CONTRACT,
  caip2: "eip155:1",
  project_id: 0,
  evidence_block: tokenSet.evidence_block.number,
  evidence_unix: tokenSet.evidence_block.unix,
  script: {
    sha256: sha256(scriptBytes),
    characters: script.length,
    source: "projectScriptByIndex(0, 0) on the contract at the evidence block",
    p5js: "1.0.0",
  },
  pause: {
    transaction: pause.transaction,
    block: pause.block,
    transaction_index: pause.transaction_index,
    unix: pause.unix,
    sender: pause.from,
  },
  phase_rule:
    "public: the Mint event is ordered before the pause transaction (block, then transaction index); reserved: after it",
  fields: ["token_id", "hash", "block", "unix", "transaction", "transaction_index", "log_index", "recipient", "sender", "method", "value_wei", "phase"],
  tokens: rows.map((row) => [
    row.token_id,
    row.hash,
    row.mint.block,
    row.mint.unix,
    row.mint.transaction,
    row.mint.transaction_index,
    row.mint.log_index,
    row.mint.recipient,
    row.mint.sender,
    row.mint.method,
    row.mint.value_wei,
    row.phase,
  ]),
  traits: {
    method:
      "The project 0 script run over each hash; Art Blocks' feature labels derived from the values it assigns (segments and colour spread rounded down; spectrum from whole segments × steps ÷ whole spread, for lines of 200 steps only: within 1 of 255 Perfect, within 5 Full; spread 0.5 HyperRainbow). rib_grey is decPairs[25].",
    fields: ["token_id", ...FEATURES, "rib_grey"],
    rows: traits,
  },
  launch,
};

const text = `${JSON.stringify(output)}\n`;
writeFileSync(OUT, text);
console.log(`wrote ${path.relative(ROOT, OUT)}: ${Buffer.byteLength(text)} bytes, sha256 ${sha256(Buffer.from(text))}`);

const counts = {};
for (const row of traits) {
  counts[`Type: ${row[1]}`] = (counts[`Type: ${row[1]}`] ?? 0) + 1;
  counts[`Spectrum: ${row[4]}`] = (counts[`Spectrum: ${row[4]}`] ?? 0) + 1;
}
console.log(JSON.stringify(counts));

const checkAt = process.argv.indexOf("--check-artblocks");
if (checkAt !== -1) {
  const dir = process.argv[checkAt + 1];
  let compared = 0;
  const mismatches = [];
  for (const name of readdirSync(dir)) {
    const meta = JSON.parse(readFileSync(path.join(dir, name), "utf8"));
    const id = Number(meta.tokenID);
    const ours = traits[id];
    if (meta.token_hash.toLowerCase() !== rows[id].hash) mismatches.push([id, "hash"]);
    FEATURES.forEach((feature, at) => {
      if (String(meta.features[feature]) !== String(ours[at + 1])) mismatches.push([id, feature, meta.features[feature], ours[at + 1]]);
    });
    compared += 1;
  }
  console.log(JSON.stringify({ artblocks_compared: compared, mismatches: mismatches.length, first: mismatches.slice(0, 10) }));
}
