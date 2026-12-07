# Chromie Squiggle exhibition: data for 6529.io (6–7 December 2026)

Status: in progress. The 6529.io exhibition centred on `/museum/network/series/chromie-squiggle` reads the files
named here from IPFS.

## What the site reads

| File | Path | On IPFS |
| --- | --- | --- |
| Token set: every token's hash, mint, phase and Art Blocks' nine features, with Day 0 on the contract | `evidence/chromie-squiggle-token-set/derived/chromie-squiggle-tokens.json` | pinned on 6529 IPFS; the site takes the CID from the release's file index once a release lists it |
| Viewer: the project 0 script's exact bytes, p5.js 1.0.0 as Art Blocks' DependencyRegistry stores it, a page that runs them for a token, and the page Art Blocks' on-chain generator returns for #6529 | built by `tools/chromie-squiggle-viewer/` | folder `bafybeiau6l6mr2hjgiqnbkglwue7esybdlu7ucnrwszkj6a23ilnxbmhui` |

## Findings

- **Day 0 (27 November 2020), from the chain.** Snowfro added Chromie Squiggle as project 0 at 06:20:58 UTC
  (block 11,338,904), Genesis by DCA as project 1 at 06:58:05 and Construction Token by Jeff Davis as project 2 at
  07:19:10. The first mint on the contract was Construction Token #0 at 15:58:01 (block 11,341,469), then Genesis
  #0 at 16:10:41 and Chromie Squiggle #0 at 16:12:02 (block 11,341,538), minted by the artist address
  `0xf3860788…dc26`. Construction Token sold out (500) at 18:26:48 and Genesis (512) at 20:30:05. 542 Squiggles,
  #0 to #541, were minted that day at 0.035 ETH each, to 72 addresses. Package:
  `evidence/chromie-squiggle-launch-day/`.
- **The transcription.** The site draws its explorer pictures with a TypeScript transcription of the script. On
  573 sampled tokens covering every type and spectrum, the transcription made exactly the canvas calls the
  on-chain script makes with p5.js 1.0.0 (jsdom with a recording 2D context). The viewer page on IPFS, with the
  on-chain p5 copy, made the same calls for #6529.
- **Art Blocks' features.** Art Blocks rounds the script's segments and spread down and names the spectrum from
  whole segments × steps ÷ whole spread: within 1 of 255 Perfect, within 5 Full; spread 0.5 is HyperRainbow.
  End Color is ⌊(start + that range) mod 255⌋. This matched every feature of 1,681 tokens checked so far
  against Art Blocks' token metadata.
- **p5.js on Ethereum.** Art Blocks' DependencyRegistry (`0x37861f95…DdAF`) stores p5.js 1.0.0 as "p5@1.0.0", in
  10 chunks of base64 gzip. Unzipped, it is the npm `p5.min.js` 1.0.0 with the banner `v1.0.0` (the npm file's
  banner says `v0.10.2`); SHA-256 `74ba48f4…1093`. The on-chain generator (`0x953D2887…c718`) returns a 229,398-byte
  page for #6529 with p5 inlined.

## Open

- The token set's chain reads and the trait build (`scripts/chromie_squiggle/build_token_set.mjs`).
- The on-chain dependency reads as an evidence package, and the viewer build checked against the pinned CID.
- Release 10 or 11 to list the token set in its file index.
