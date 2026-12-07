// Checks the Chromie Squiggle viewer folder against the README's digests, and its
// squiggle.js against the script the token-set evidence read from the contract.
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..");
const EXPECTED = {
  "index.html": "aed0a9c1369d3890bd53c06dfc6e50b238132bdcbe9584fefaf6f964786d1093",
  "token.js": "1da753419f43284d1922e394af74ca59c2da55fe089303ed713f8ad12fc51109",
  "squiggle.js": "d6e475f342854bcc8424867a97965e1bca31b79971c71a21456d8c1a9b230390",
  "p5.min.js": "74ba48f46284804fff0b4d602adbb7154891d02a879c82ca39e757f8f66c17a0",
  "NOTICE.txt": "fa0aa899c0dbfad954b3a93b92b069c87a3806d27198f937032ebabc54405097",
  "p5.js-LICENSE.txt": "eb2f25f8f165d5f20682c1ce7e99ce69144ecfd80fbed8c17dfd327ecd8b6cb6",
  "ethereum/chromie-squiggle-6529.html": "c3497515673550c31e2bcde210b0d4151a4a60c2561c9fc08517897c1722936a",
};
const sha256 = (bytes) => createHash("sha256").update(bytes).digest("hex");
let failed = false;
for (const [name, want] of Object.entries(EXPECTED)) {
  const got = sha256(readFileSync(path.join(ROOT, "media", "exhibitions", "chromie-squiggle", "viewer", name)));
  console.log(`${got === want ? "ok  " : "FAIL"} ${name} ${got}`);
  failed ||= got !== want;
}
const evidence = path.join(ROOT, "evidence", "chromie-squiggle-token-set", "derived", "project-0-script.js.txt");
if (existsSync(evidence)) {
  const same = sha256(readFileSync(evidence)) === EXPECTED["squiggle.js"];
  console.log(`${same ? "ok  " : "FAIL"} squiggle.js equals the script read from the contract`);
  failed ||= !same;
}
process.exitCode = failed ? 1 : 0;
