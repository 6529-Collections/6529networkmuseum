# Chromie Squiggle #6529: sources and chronology

Accession `6529NM.2026.006`, object `6529NM.2026.006.01`. Times are UTC. Work date, mint, vote, payment, receipt, observation and accession are separate events and keep separate dates.

## Object identity

| Field | Value | Source |
|---|---|---|
| Artist | Snowfro (Erick Calderon) | contract `projectDetails(0)` (A) |
| Work | *Chromie Squiggle #6529* | token metadata (B) |
| Project | *Chromie Squiggle*, Art Blocks project 0; 10,000 of 10,000 outputs minted; minting paused; script locked | contract `projectTokenInfo(0)` and `projectScriptInfo(0)` (A) |
| Contract and token | `0x059edd72cd353df5106d2b9cc5ab83a52287ac3a`, token `6529`, ERC-721, the original Art Blocks contract | contract (A) |
| CAIP-19 | `eip155:1/erc721:0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529` | |
| Token hash | `0xa26445775f4debf15cab60ab2ef32ddb926e21464e72e8360555e801a24bcaf3` | contract `showTokenHashes(6529)` (A); equals the metadata's `token_hash` (B) |
| Script | one p5.js script of 5,519 characters, settings `{"type":"p5js","version":"1.0.0","aspectRatio":"1.5","interactive":"true"}` | contract `projectScriptByIndex(0,0)` and `projectScriptInfo(0)` (A) |
| Licence | NFT License (contract and metadata); the Chromie Squiggles NFT License published by the Squiggle Foundation | contract (A); licence page (B) |
| Platform features | Ribbed; Height 3; Segments 19; Spectrum Normal; Start Color 75; End Color 190; Color Spread 33; Steps Between 200; Color Direction Forward | token metadata (B) |

Chain readings are at block 26,521,123 (29 November 2026, 13:10:47 UTC) and are retained in `evidence/chromie-squiggle-6529-technical/`. Feature names are the platform's classifications of values the script reads from the hash.

## Chronology

| Date | Event | Source and class |
|---|---|---|
| 27 November 2020 | Art Blocks opens with *Chromie Squiggle* as project 0 | [Art Blocks project page](https://www.artblocks.io/collection/chromie-squiggle-by-snowfro) (B) |
| 15 January 2021, 09:50:07 | #6529 minted for 0.035 ETH by the address that held it until 2026; transaction `0x321dd57f1ac6f1ba32c997fe153bbc05523cc41b6f019f41fefe7ef33c850853`, block 11,658,972, log 178 | custody package (A) |
| 2 June 2026 | punk6529 in the Museum Wave: "if someone wants to get together with others and buy a squiggle or whatever … they know that we are happy to have a squiggle" | Museum Wave serials 1053383 and 1053385 (B) |
| 6 September 2026, 15:29 | RegularDad submits "Chromie Squiggle Museum Acquisition" to the Main Stage: "All ETH for 6529 Museum acquisition. See image for details (Art TBD)". The image states the terms: all ETH to the Museum to buy a Chromie Squiggle; 19 cards to the winning artist and one to the coordinator; any remainder for future Museum purposes; the placeholder art replaced by a later vote; the network to vote on the Squiggle, with the coordinator choosing if consensus cannot be reached | Main Stage drop `21864547-9df2-46f0-9ef9-c6bf13814b5c`, serial 1400081, and its retained text (B) |
| 11 September 2026 | lapislight asks whether a Meme Card is the right way to fund a Museum purchase; RegularDad replies that he submitted it this way "to separate the idea from the art" | Main Stage serials 1424463 and 1424560 (B) |
| 15 September 2026 | SquiggleDAO offers to help choose, crediting a DAO member, cheezebiz, with pointing the card out | Main Stage serial 1437286 (B) |
| 16 September 2026, 16:00 | The submission wins the Main Stage: WINNER, place 1, rating 60,979,208 TDH from 81 raters | Wave API readback of 29 November 2026 (B) |
| 17 September 2026 | RegularDad opens the Wave "Chromie Squiggle Purchase for Network Museum" and the Wave "Art for Meme Card #550" | Wave records (B) |
| 18 September 2026, 12:19 | Meme Card #550 minted; mint price 0.06529 ETH | 6529 API card record (B) |
| 21 September 2026, 08:56:23 | The card's artist proceeds, 2.513665 ETH, reach the Museum Safe from the wallet the 6529 profile system names 6529Deployer; transaction `0x96ea2e6b04e26b6a86f87039405ca6f75434b3364cec01451e7b919ca6e42e3a`, block 26,024,837. The amount is half the mint price of 77 editions | funding package (A) |
| 21 September 2026 | RegularDad: "Our budget is 2.513 ETH" | purchase Wave serial 1455346 (B) |
| 22 to 27 September 2026 | Purchase Wave vote; the winning drop, posted by RegularDad, reads "@Regulardad and @[SquiggleDAO] Collaborate to find best option/price for the museum purchase." Decision time 27 September, 03:59 | purchase Wave decision (B) |
| 24 to 29 September 2026 | Candidates within budget sell before a choice is made and the floor rises above the budget; RegularDad refers to the card's term that lets him choose | purchase Wave serials 1464352, 1464688, 1475383 (B) |
| 8 October 2026 | RegularDad: getting the ETH back from the Museum is taking some time | purchase Wave serial 1501004 (B) |
| 14 October 2026, 15:25:23 | The Museum Safe sends 2.513665 ETH to RegularDad's purchase wallet, which held nothing and had sent nothing before; Safe transaction `0x618d011c16eb54937dbfe568aa6185b95f904f976f0ebfd9904623e94cdfcea1`, block 26,191,622 | funding package (A) |
| 15 October 2026 | SquiggleDAO proposes #6529: "Imagine the 6529 Museum gets the 6529 Squiggle." MadaCollects offers 0.5 ETH. Asked whether the Museum can sell the work, MadaCollects, Shelby and RegularDad answer that it never will | purchase Wave serials 1528982, 1528994, 1528997, 1528999, 1529001, 1529002, 1529003 (B) |
| 16 October 2026 | The art Wave closes; ricardotakamura's *THE VAULT* replaces the card's placeholder | art Wave decision (B) |
| 16 October 2026, 14:00 | SquiggleDAO: the holder accepted 3.01 ETH; the holder will not sign documents and the DAO will act as intermediary | purchase Wave serials 1531957 and 1531966 (B) |
| 16 October 2026 | RegularDad proposes that the holder send the token directly to the Museum and be paid by him, to keep the provenance free of an intermediate transfer; SquiggleDAO agrees | purchase Wave serials 1533814, 1533846, 1533870 (B) |
| 16 October 2026, 19:25:47 | 0.5 ETH reaches the purchase wallet, block 26,207,180; MadaCollects had offered this amount. The paying address is not recorded | funding package, balance checkpoints (A); purchase Wave serials 1528994 and 1533907 (B) |
| 17 October 2026 | SquiggleDAO: the holder may be credited in the provenance as "Anonymous Collector" | purchase Wave serial 1539756 (B) |
| 19 October 2026, 13:54:11 | The holder sends #6529 to the Museum Safe, `networkmuseum.6529.eth`, before payment; transaction `0xcafeb32bd326e9e466e88eaafba67f20e968ffd53eb667ee957c503415d4abe6`, block 26,227,049, log 394 | custody package (A) |
| 19 October 2026, 13:55 to 14:53 | SquiggleDAO reports the transfer and gives the payment address | purchase Wave serials 1548463, 1548464, 1548804 (B) |
| 19 October 2026, 15:03:59 | The purchase wallet pays 3.01 ETH to that address, 1 hour 9 minutes 48 seconds after the receipt; transaction `0x8895c9e85bd2e38f1527d95ddd384a5734ac925631a0a66750909c0159ebb59e`, block 26,227,396. The address received exactly 3.01 ETH in that block | funding package (A) |
| 20 to 21 October 2026 | RegularDad opens GitHub PR #75 with his manuscript; SquiggleDAO offers context on the project's history | purchase Wave serials 1555905, 1561884, 1561887 (B) |
| 24 October 2026 | punk6529 describes the purchase on X (see below) | X (D) |
| 5 and 6 November 2026 | sonoflasg opens PR #76, a contributor essay, object entry and chronology; RegularDad corrects "Derek Edws" to "Derek Edwards" | GitHub (B) |
| 29 November 2026, 13:10:47 | Finalized owner of token 6529 is the Museum Safe; block 26,521,123. A census of the token's Transfer events from block 11,658,000 to that block, in 7,432 windows, finds the mint and the Museum receipt and nothing else | custody package (A) |
| 29 November 2026, 14:00 | The Museum accepts and accessions the token as `6529NM.2026.006.01` | Acquisition Authorization `6529NM.2026.006.AQA-01`; Accession Certificate `6529NM-ACC-2026-006` |

## punk6529's account of 24 October 2026

On 24 October 2026 punk6529 posted a ten-part thread on X, ["On Squiggle #6529"](https://x.com/punk6529/status/2113955384381583678). It states that RegularDad proposed the card; that 81 profiles voted with TDH and that 77 paid editions raised 2.51 ETH; that cheesebiz and bankons helped scout and connected SquiggleDAO, which suggested #6529; that the price was 3.01 ETH and MadaCollects added 0.5 ETH; that the seller wanted to stay anonymous, to keep the provenance free of intermediary transfers and to keep the vault secure, and sent the Squiggle to the Museum before payment; and that a second TDH vote chose ricardotakamura's *THE VAULT*, a long-exposure light painting made at Casa NUA in Brazil, for the card. It describes the Museum as a Safe vault "organized by TDH, owned by the network", and states that punk6529 took no part in any step.

The Museum checked these statements against the chain and the Waves. The 81 voters, the 3.01 ETH price, the 0.5 ETH, the direct transfer before payment and the art vote match the records above. The 2.51 ETH matches the card payout of 2.513665 ETH, which equals half the mint price of 77 editions; the count of paid editions itself comes from the organizer and from this thread. The purchase Wave records scouting by cheesebiz, reno99, gpebbles and others; it does not record bankons by that name.

## Evidence

| Package | Contents |
|---|---|
| `evidence/chromie-squiggle-6529-custody/` | chain ID, finalized block, owner at the finalized block, the mint and the Museum receipt (transaction, receipt and block), and the Transfer census with its response digest |
| `evidence/chromie-squiggle-6529-funding/` | the card payout, the Safe transfer and the payment (transaction, receipt and block), and balance and nonce checkpoints of the Safe, the purchase wallet and the payment address; selected fields of the 6529 API records for Meme Card #550 and the payout sender |
| `evidence/chromie-squiggle-6529-technical/` | the contract's runtime code hash, project and token calls, the decoded project script, the Art Blocks metadata and the official still |
| `evidence/chromie-squiggle-6529-sources/` | a transcript of the Chromie Squiggles NFT License page and the digest of the page as fetched |
| `evidence/waves/chromie-squiggle-6529-procurement/` | public-safe projections of the Main Stage submission, its replies, the purchase and art Waves and their decisions, and every Wave message cited above; profile objects and payment addresses are not retained |

The purchase wallet's history in the funding package shows it receiving the 2.513665 ETH and the 0.5 ETH and making one transaction, the payment. After the payment and gas, 0.003656 ETH of card proceeds remained in it on 19 October 2026; this record does not accept, restrict or designate that balance.

## Research boundary

The holder's identity, the holder's reasons for selling, and any terms between the holder and SquiggleDAO beyond those posted in the Wave are unknown to the Museum. No bill of sale exists; the holder declined to sign documents. The Museum's title rests on the holder's own transfer of the token to the Museum against the agreed price, paid in full, and on its purchase title declaration. The API reports the Main Stage drop as signed; the Museum did not verify the signature.

## Selected sources

- Erick Calderon, interviewed by Dhyandra Lawson, ["Erick Calderon's Chromie Squiggle 9,999"](https://unframed.lacma.org/2024/08/21/erick-calderon%E2%80%99s-chromie-squiggle-9999), LACMA *Unframed*, 21 August 2024.
- Malte Rauch interviews Snowfro, ["100 Untitled Spaces by Snowfro"](https://www.brightmoments.io/quarterly/snowfro), *Bright Moments Quarterly*, November 2022.
- Derek Edwards and Malte Rauch, ["The Rainbow Soul of Generative Art"](https://www.glitchmarfa.com/e30dgallery/the-chromie-squiggle/), Glitch Marfa, September 2023.
- Derek Edwards, ["On Chromie Squiggle"](https://www.artblocks.io/articles/on-chromie-squiggle), Art Blocks, 8 August 2025 (byline: Derek Edws).
- Art Blocks, [token metadata](https://token.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529), [live generator](https://generator.artblocks.io/1/0x059edd72cd353df5106d2b9cc5ab83a52287ac3a/6529), [storage documentation](https://docs.artblocks.io/protocol/on-chain-storage/).
- Squiggle Foundation, [Chromie Squiggles NFT License](https://www.squigglefoundation.org/squigglelicense).
- RegularDad, manuscript in [PR #75](https://github.com/6529-Collections/6529networkmuseum/pull/75), 21 October 2026; sonoflasg, contributor package in [PR #76](https://github.com/6529-Collections/6529networkmuseum/pull/76), 6 November 2026.

## Publication details

Published by the 6529 Network Museum, version 1, 29 November 2026. Research cutoff: 29 November 2026. The chronology extends sonoflasg's chronology in PR #76 with the Main Stage thread, the purchase and art Waves, the funding transactions and the Transfer census.
