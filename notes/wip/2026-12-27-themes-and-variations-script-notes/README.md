# *Themes and Variations* #210: archived script notes and token-hash correction

Status: community contribution for review. maxand98 submits this note on 27 December 2026 after inspecting and executing the eleven-segment on-chain script archived in [`evidence/vera-molnar-210-technical/derived/scripts/`](../../../evidence/vera-molnar-210-technical/derived/scripts/).

- [Script notes and runtime verification](public/script-notes.md)

## What this contribution does

1. Documents how the archived *Themes and Variations* script actually selects and generates each output: it reads only `tokenData.tokenId` (`parseInt(tokenData.tokenId) % 500`), indexes into an embedded 500-entry lookup table `H`, and seeds its pseudorandom generator from that row’s 64-character hex string without ever reading `tokenData.hash`.
2. Records the empirical Node.js verification for token #210 (`6529NM.2026.003.01`), including its exact row `H[210]`, 6x6 grid tiling of 11 square blocks, palette `["#00188d", "#f3f0e9"]`, PRNG seed behaviour, and identical 48,511-operation canvas trace across differing or omitted `tokenData.hash` values.
3. Applies surgical factual corrections to the three living accession public pages in lot `6529NM.2026.003` that previously stated the token hash determines the output:
   - [`records/accessions/6529NM.2026.003/public/6529NM.2026.003.01.md`](../../../records/accessions/6529NM.2026.003/public/6529NM.2026.003.01.md)
   - [`records/accessions/6529NM.2026.003/public/themes-and-variations-project.md`](../../../records/accessions/6529NM.2026.003/public/themes-and-variations-project.md)
   - [`records/accessions/6529NM.2026.003/public/vera-molnar-artist-practice.md`](../../../records/accessions/6529NM.2026.003/public/vera-molnar-artist-practice.md)

## Historical governance records left untouched

Under [`docs/proposed-gift-wave-standard.md`](../../../docs/proposed-gift-wave-standard.md), proposed-gift packages retain their historical role in their original decision context once accessioned. Accordingly, [`records/proposed-gifts/6529NM-PG-2026-002/public/voter-dossier.md`](../../../records/proposed-gifts/6529NM-PG-2026-002/public/voter-dossier.md), its wave-storm posts, and its August 2026 intake scholarship files are left unchanged, and the discrepancy in their earlier "token-hash-driven" phrasing is noted in [`public/script-notes.md`](public/script-notes.md).
