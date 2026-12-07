# Chromie Squiggle viewer

`media/exhibitions/chromie-squiggle/viewer/` runs Chromie Squiggle by Snowfro, Art Blocks project 0, from copies the Museum keeps on IPFS. The
6529.io exhibition frames it on token pages and in the room "Kept on Ethereum and IPFS".

Pinned on 6529 IPFS on 6 December 2026 as the folder
`bafybeiffnn46qaminwytrocqgec653jcousbnqbab6fspolm6ctqjfx57a`
(CIDv1, raw leaves, 1 MiB chunks). Every file was read back from `media.6529.io` and matched byte for byte.

| File | Bytes | SHA-256 | What it is |
| --- | --- | --- | --- |
| `index.html` | 477 | `aed0a9c1…1093` | Loads the three scripts in order, as Art Blocks' own pages do |
| `token.js` | 855 | `1da75341…1109` | Sets `tokenData` from the address: `index.html#token=6529&hash=0x…` |
| `squiggle.js` | 5,519 | `d6e475f3…0390` | The project 0 script, `projectScriptByIndex(0, 0)` on `0x059edd72…ac3a`, byte for byte |
| `p5.min.js` | 623,012 | `74ba48f4…17a0` | p5.js 1.0.0 as Art Blocks' DependencyRegistry `0x37861f95…DdAF` stores it ("p5@1.0.0", 10 chunks of base64 gzip), unzipped |
| `NOTICE.txt` | 1,452 | `fa0aa899…5097` | Where each file comes from and under what terms |
| `p5.js-LICENSE.txt` | 24,480 | `eb2f25f8…6cb6` | The GNU Lesser General Public License, version 2.1, under which p5.js is published, from the npm package p5@1.0.0 |
| `ethereum/chromie-squiggle-6529.html` | 229,398 | `c3497515…936a` | The page Art Blocks' on-chain generator `0x953D2887…c718` returns for #6529, `getTokenHtml(0x059edd72…ac3a, 6529)` |

`node tools/chromie-squiggle-viewer/check_viewer.mjs` checks the script against the token set's evidence and
prints every file's SHA-256 against this table.

p5.js is free software under the GNU Lesser General Public License 2.1; its licence travels with it in the folder, and
`NOTICE.txt` says where its source is published. The project 0 script is Snowfro's, under the Chromie Squiggles NFT
License the contract names; the Museum, which holds #6529, runs it to display the work unaltered.
