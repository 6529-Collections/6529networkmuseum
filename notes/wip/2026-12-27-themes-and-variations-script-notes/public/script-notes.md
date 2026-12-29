# Reading the *Themes and Variations* script: table indexing, PRNG seeding, and token #210

The *Themes and Variations* project script is stored on Ethereum mainnet contract `0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d` (Sotheby’s Gen Art, `GenArt721CoreV3_Engine_Flex`, project `0`) in eleven segments. Concatenating the eleven archived files in `evidence/vera-molnar-210-technical/derived/scripts/00.js.txt` through `10.js.txt` yields `251,163` UTF-8 bytes with SHA-256 `d7799751c1017efe9de352cd73c969893fd7757fc9e58d468ebe9c2b1a9f3f42`, matching `project.aggregate_script_sha256` in `evidence/vera-molnar-210-technical/derived/observation.json`.

The notes below record what that archived script does at runtime, checked statically against the source and verified empirically by executing the unmodified concatenated script in Node.js with a mock 2D canvas and `OffscreenCanvas` instrumentation.

## 1. `tokenData.hash` is never read; outputs are indexed by `tokenId % 500`

The identifier `tokenData` appears once in the entire 251,163-character script, at byte offset 250,402:

```js
function FA(A){const g=parseInt(tokenData.tokenId)%500,i=cA(H[g]);KA(A,i)}
```

`tokenData.hash` does not appear anywhere in the script. The only occurrence of the word `hash` in the entire script is `this.hash=g.substr(2,64)` inside the PRNG class `Y`, where `g` is the 64-character hex string taken from row `H[g][0]`, not from `tokenData`.

To verify this empirically, the unmodified 251,163-byte script was executed in Node.js while logging every main-canvas and `OffscreenCanvas` property write and method call, as well as any call to `Math.random()`:

| Input `tokenData` | Canvas operations | `OffscreenCanvas` count | `Math.random()` calls | SHA-256 of serialized operation log |
|---|---:|---:|---:|---|
| `tokenId: "210"`, on-chain hash `0xd0a3...a318` | 48,511 | 4 | 0 | `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958` |
| `tokenId: "210"`, hash `0xffff...ffff` | 48,511 | 4 | 0 | `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958` |
| `tokenId: "210"`, hash `0x0000...0000` | 48,511 | 4 | 0 | `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958` |
| `tokenId: "210"`, `hash` property omitted | 48,511 | 4 | 0 | `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958` |
| `tokenId: "710"`, hash `0xffff...ffff` (`710 % 500 = 210`) | 48,511 | 4 | 0 | `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958` |
| `tokenId: "211"`, on-chain hash `0xd0a3...a318` | 96 | 2 | 0 | `0b160163eb12fbe082e15946856ebf65ef6aaeb4dd5aded31f1964f1ec0612e7` |

All five token #210 / modulo-210 runs produce bit-for-bit identical drawing sequences with zero calls to `Math.random()`. Changing `tokenId` to `"211"` while keeping token #210’s on-chain hash produces a completely different drawing sequence.

The Ethereum contract does store an on-chain token hash for token #210 (`0xd0a3be9aa1a3e101a12ec038ceb71a18846dbc62eac3e91fb425232e7820a318`), recorded in `evidence/vera-molnar-210-technical/derived/observation.json` and `evidence/vera-molnar-210-sources/raw/token-metadata.json`. That on-chain hash remains part of the ERC-721 token record, but the generator script does not read it.

## 2. Embedded lookup tables and pre-deployment shuffle

At startup, `hA()` decompresses LZ-encoded JSON payloads embedded inside the script into lookup tables:

- `H`: 500 rows, one per edition slot (`0` through `499`), each with a distinct 64-character hex seed (`500` unique seeds). Grid sizes across the 500 rows are: `1x1` (132), `2x2` (55), `3x3` (48), `4x4` (42), `5x5` (47), `6x6` (43), `7x7` (37), `8x8` (39), `9x9` (55), and `10x10` (2).
- `T`: 121 hex colour strings.
- `d`: 345 algorithm-name strings (including `d[2] = "K"` as a sentinel for cells without a named pattern or layout algorithm).
- `P`: Vera Molnár SVG path data for the three letters `N`, `F`, and `T`, with 15 paths stored per letter.
- `m` and `tA`: 277 pattern definitions (`m`) and 85 layout functions (`tA`).

A trailing block comment at the end of segment `10.js.txt` records that the table was shuffled prior to on-chain deployment at `2023-07-25T00:26:26.100Z` using `1e8` random pairwise swaps. In the deployed `H` array, adjacent token numbers share at least one palette colour in 100 of the 499 consecutive pairs; token #210’s palette (`["#00188d", "#f3f0e9"]`) shares no colour with either `H[209]` (`["#111111", "#005175", "#bfcfd1"]`) or `H[211]` (`["#121c1e", "#eb4229", "#fbf5e7"]`).

## 3. PRNG algorithm and 64-character seed slicing

Class `Y` constructs two 128-bit `sfc32` pseudorandom generators (`prngA` and `prngB`), warms them up with `for (let B = 0; B < 1e6; B += 2) this.prngA(), this.prngB();` (500,000 calls each, 1,000,000 total), and alternates between them on each `random()` call. Child seeds for individual sub-blocks are generated deterministically via `Y.prototype.seededHash()`, which draws 64 hex digits from `this.random()`.

`Y` slices its seed argument `g` as `g.substr(2, 32)` for `prngA` and `g.substr(34, 32)` for `prngB`, assuming a 66-character `0x`-prefixed hex string. However, all 500 seeds stored in `H` are 64-character unprefixed hex strings (none starts with `0x`). Consequently, `prngA` skips the first two hex characters and receives 32 hex characters (128 bits), while `prngB` receives only the remaining 30 hex characters (120 bits), so its fourth 32-bit state word parses 6 hex digits rather than 8. For token #210, `H[210][0]` is `e7347ae6c33a17b4f84df8199d3f332a52679fc8f97e157044e6e5bf9a2bf644`, so `prngA` receives `347ae6c33a17b4f84df8199d3f332a52` (32 chars) and `prngB` receives `679fc8f97e157044e6e5bf9a2bf644` (30 chars).

## 4. Decoded specification of token #210 (`H[210]`)

The raw table entry `H[210]` is:

```json
[
  "e7347ae6c33a17b4f84df8199d3f332a52679fc8f97e157044e6e5bf9a2bf644",
  [6, 11, 1, 1, 2, 1, 1, 2, 2, 1, 1, 3, 3],
  [49, 50],
  [213, 2, 2, 162, 58, 273, 2, 2, 2, 99, 2]
]
```

- **Canvas dimensions:** `j = 2520`, creating a `2,520 × 2,520` pixel canvas (`2,520` is the least common multiple of integers `1` through `10`, so every grid size from `1x1` to `10x10` divides the canvas into exact integer cell sizes). On token #210’s `6x6` grid, each cell is `420 × 420` pixels.
- **Grid flow:** `invertFlowVertical: true`, `invertFlowHorizontal: true`.
- **Palette:** `[T[49], T[50]] = ["#00188d", "#f3f0e9"]`, matching the published Art Blocks feature `Palette: b #00188D, b #F3F0E9`.
- **Tiling:** 11 square blocks with cell side lengths `[1, 1, 2, 1, 1, 2, 2, 1, 1, 3, 3]`. Their areas sum to `1 + 1 + 4 + 1 + 1 + 4 + 4 + 1 + 1 + 9 + 9 = 36 = 6 × 6`, tiling the grid completely.

Executing `cA(H[210])` and placing the blocks via `new V(2520, 2520, cfg)` yields:

| Block | Size (cells) | Grid origin `(col, row)` | Pixel box `(x, y, w × h)` | Type | Letter | Algorithm or Vera index | Style | Background | Foreground |
|---:|---|---|---|---|---|---|---|---|---|
| 0 | 1×1 | `(5, 5)` | `(2100, 2100, 420 × 420)` | `pattern` | `T` | `tire_tread_30_40` (`d[213]`) | `rotate(90)` | `#f3f0e9` | `#00188d` |
| 1 | 1×1 | `(4, 5)` | `(1680, 2100, 420 × 420)` | `vera` | `F` | `veraindex = 1` (`P.F[1]`) | `flipH` (not applied to `vera`) | `#00188d` | `#f3f0e9` |
| 2 | 2×2 | `(2, 4)` | `(840, 1680, 840 × 840)` | `blank` | `N` | sentinel `K` (`d[2]`) | `rotate(-90)` | `#00188d` | `#00188d` |
| 3 | 1×1 | `(1, 5)` | `(420, 2100, 420 × 420)` | `pattern` | `T` | `1_3_chunky_t_patter` (`d[162]`) | `rotate(-90)` | `#f3f0e9` | `#00188d` |
| 4 | 1×1 | `(0, 5)` | `(0, 2100, 420 × 420)` | `pattern` | `F` | `single_scale_flip_rotate` (`d[58]`) | `flipV` | `#00188d` | `#f3f0e9` |
| 5 | 2×2 | `(4, 3)` | `(1680, 1260, 840 × 840)` | `layout` | `T` | `hc202__m5letter` (`d[273]`) | `normal` | `#f3f0e9` | `#00188d` |
| 6 | 2×2 | `(0, 3)` | `(0, 1260, 840 × 840)` | `vera` | `T` | `veraindex = 10` (`P.T[10]`) | `rotate(180)` (not applied to `vera`) | `#00188d` | `#f3f0e9` |
| 7 | 1×1 | `(3, 3)` | `(1260, 1260, 420 × 420)` | `blank` | `F` | sentinel `K` (`d[2]`) | `rotate(90)` | `#00188d` | `#00188d` |
| 8 | 1×1 | `(2, 3)` | `(840, 1260, 420 × 420)` | `blank` | `F` | sentinel `K` (`d[2]`) | `flipH` | `#00188d` | `#00188d` |
| 9 | 3×3 | `(3, 0)` | `(1260, 0, 1260 × 1260)` | `pattern` | `N` | `oranic_edge` (`d[99]`) | `flipV` | `#f3f0e9` | `#00188d` |
| 10 | 3×3 | `(0, 0)` | `(0, 0, 1260 × 1260)` | `blank` | `F` | sentinel `K` (`d[2]`) | `rotate(-90)` | `#f3f0e9` | `#f3f0e9` |

Two rendering details in `KA(A, g)` are worth noting for preservation and visual reading:

1. Although `kA()` assigns a `style` (`normal`, `flipH`, `flipV`, or `rotate`) to every shape, `KA()` applies `B.style` only in its `else` branch (for `pattern` and `layout` blocks). Blocks with `B.type == "vera"` render their SVG `Path2D` directly without flipping or rotating.
2. Pattern rendering uses `OffscreenCanvas` (four `OffscreenCanvas` instances are created during token #210’s draw pass), which is a browser runtime dependency relevant to long-term emulation.

## 5. Relation to historical governance records

Earlier August 2026 proposed-gift documents in `records/proposed-gifts/6529NM-PG-2026-002/` (including `public/voter-dossier.md`, `public/wave-storm/02-themes-and-variations-210.md`, `public/scholarship/dossiers/curatorial-accession-review.md`, and `public/scholarship/dossiers/technical-and-condition-review.md`) described the work as token-hash-driven before the archived script was audited at the code level. Under `docs/proposed-gift-wave-standard.md`, completed proposed-gift records remain preserved in their historical decision context and are not retroactively rewritten; the factual corrections apply to the living accession public pages in `records/accessions/6529NM.2026.003/public/`.

## 6. Reproducing the canvas operation digest

The mock-canvas harness is retained as [`reproduce.cjs`](../reproduce.cjs). It was verified with Node.js **v22.23.3** and uses only Node.js built-in modules. From the repository root, run:

```sh
node --version
node notes/wip/2026-12-27-themes-and-variations-script-notes/reproduce.cjs
```

The harness reads the eleven archived script segments relative to its own location, so it can also be run from another directory by giving the path to the harness. It executes the unmodified archived script, followed by an appended statement that exposes internal tables for inspection.

The harness records each canvas context property write and method call, each `OffscreenCanvas` construction, and the main canvas being appended to the document body. The SHA-256 digest is calculated over the UTF-8 bytes of `JSON.stringify(ops)`, with no added whitespace or trailing newline. For token #210, the expected result is 48,511 operations, four `OffscreenCanvas` instances, zero `Math.random()` calls, and SHA-256 `9e9ceb049ff54bdd5306cf4441e193e2a431ffb06446aa7ddc2bccf71321e958`. The harness runs all six input cases listed in the script notes.
