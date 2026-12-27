# Sources and Chronology

Terraforms parcels for the 6529 Network Museum, program 6529NM-AP-03. The evidence package covers the original capture of 11 December 2026 and the readings of 12 December, with SHA-256 digests of the raw responses. The entries for 16 to 27 December document the follow-up separately.

## The work

| Field | Value | Source |
| --- | --- | --- |
| Artist | Mathcastles, the artist name of the studio; co-founders 0x113 and Xaltgeist, as SonOfLasG records | Terraforms contract source (class A); founders as recorded by SonOfLasG (class B) |
| Structure | Twenty levels; the contract's `structureData(uint timestamp)` (`Terraforms.sol`, line 308) loops `for (uint i; i < 20; i++)` | Terraforms contract source (class A) |
| Hypercastle geometry | Twenty levels of 4, 8, 8, 16, 16, 24, 24, 24, 16, 32, 32, 16, 48, 48, 24, 24, 16, 8, 8 and 4 cells square, which total 11,104 places, the contract's `MAX_SUPPLY`; heights from three-dimensional Perlin noise; levels oscillate on a 3,650-day cycle | Renderer source, `levelDimensions` and `zOscillation` (class A; sum class C) |
| Modes | Terrain, Daydream, Terraformed, Origin Daydream, Origin Terraformed. `enterDream` is described in the source as permanently setting a token to dreaming; `commitDreamToCanvas` records a drawing and advances the status by one | Terraforms contract source, `TerraformsDreaming.sol` (class A) |
| Dreaming parcels | 1,914 at the capture block, across all dreaming modes | `dreamers()` at block 26,606,736 (class A) |
| Modes at the capture block | Terrain 7,997; Daydream 1,304; Terraformed 443; Origin Daydream 156; Origin Terraformed 11 | `tokenToStatus` for all 9,911 parcels at block 26,606,736 (class A; tallies class C) |
| Dreamer clock | `dreamers` is a public counter, raised by one in `redeemMintpass` and by `enterDream` on a Terrain parcel, and never lowered. The contract's `_yearsOfDecay` begins decay at `REVEAL_TIMESTAMP` (24 December 2021, 13:58:09 UTC) plus ten years per dreamer and never starts at 500 or more; the 1.0 and 2.0 renderers use one year per dreamer and a threshold of 1,111. At 1,914 dreamers decay is zero under both rules | Contract source and Sourcify helper source (class A); the zero result is the contributor's computation (class C) |
| Work | *Terraforms*, 9,911 parcels | `totalSupply()` at the capture block (class A) |
| Contract | `0x4e1f…0e56`, ERC-721, created 17 December 2021 | Ethereum (class A) |
| Renderers | Index 0 `0xa5af…4ff2`, a plain contract whose drawing code is fixed, though its owner can change its metadata animation address; index 1 `0xb51a…5ba5` and index 2 `0x8af8…05c2`, upgradeable proxies owned by `0x9f40…2cfa`, unlocked at the capture block. At capture, index 1 (version 1.0) scheduled its automatic lock for 24 December 2026 at 00:12:11 UTC, 1,096 days after deployment. The upgrade of 16 December supersedes that date. Index 2 (version 2.0) and the Beacon had no automatic lock at capture | `tokenURIAddresses`, EIP-1967 slots, `owner()`, `isLocked()` (class A) |
| Antenna | `turnAntennaOn` is open to non-Terrain parcels; for an odd status the still image is a radial height map shifted by `((seed / kairoDrive) + 1) * (block.timestamp / chronoDrive)` places modulo nine, with `kairoDrive` 3300 and `chronoDrive` 12 at the capture block (both changeable by the owner through `setDrive`); no broadcast and no augmentation was registered at the capture block | Beacon 2.0 and token-URI 2.0 source, read from Sourcify; registry reads at block 26,606,736 (class A) |
| Capture block | 26,606,736, 11 December 2026, 11:41:11 UTC, finalized when read; hash `0x2c69d054…8306` | Two RPC endpoints agreed (class A) |
| Museum wallet | `0xbECf…178c` (networkmuseum.6529.eth) | Museum's published record (class B) |

## Chronology

| Date | Event | Source |
| --- | --- | --- |
| 17 and 18 December 2021 | The parcels now in the Museum are minted; #3006 is minted through `redeemMintpass` and is dreaming from its mint | Mint receipts, object schedule (class A) |
| 20 December 2021 | 0x113d posts on X that a date thousands of years ahead, entered into the contract, shows the castle "collapse flatten and collapse on itself", and that the idea was inspired by Issey Miyake garment designs | https://x.com/0x113d/status/1472787919517667332, read 12 December 2026 (class B) |
| 20 December 2021 | 0x113d posts on X: "It is built out of 3d perlin onchain" | https://x.com/0x113d/status/1472850267670552579, read 12 December 2026 (class B) |
| About 22 December 2021 | astrostl's community FAQ, whose collapse slide says there are already 481 dreamers, a count reached on 22 December 2021, whose slide "A note on collapse" states that each dreamer forestalls collapse by ten years and that 500 prevent it for good | The Terraforms Journal lists the guide (https://terraforms.art/journal, read 12 December 2026, class B) |
| 24 December 2021 | Reveal timestamp, 13:58:09 UTC: 493 parcels have dreamed, 162 of them Origin parcels | `REVEAL_TIMESTAMP`; first `Daydreaming` event per parcel (class A; tallies class C) |
| 25 December 2021 | The 500th dreamer enters at 16:45 UTC (#7727); the contract's rule can no longer start decay | `Daydreaming` events; the Terraforms Glossary gives the same date (class A; class B) |
| 30 November 2022 | 0x113d posts on X: "indeed the hypercastle 3D form is sampled from the same space as the parcels and is droste esque" | https://x.com/0x113d/status/1597828435992539136, read 12 December 2026 (class B) |
| 21 May 2023 | 0x113d posts on X: "Terraforms is a runtime object artwork for the medium of World Computer." | https://x.com/0x113d/status/1660376496060416006, read 12 December 2026 (class B) |
| 24 December 2023, 18:56:35 UTC | #3006's Antenna is turned on | Beacon and renderer records (class A) |
| 8 to 12 January 2024 | 598 parcels first enter a dreaming mode; the 1,000th dreamer enters on 8 January and the 1,111th (#7886) on 9 January at 10:42 UTC, which ends decay under the renderers' rule | `Daydreaming` events; the Terraforms Glossary gives 9 January 2024 (class A; tallies class C; class B) |
| 12 January 2024 | #5013 enters Daydream as the 1,560th dreamer, and its Antenna goes on at 21:33:11 UTC | `Daydreaming` event, block 18,993,519 (class A) |
| 11 to 13 July 2024 | 113 gives the talk "After NFTs: Network Art and the Third Era" at Modular Summit 3.0 in Brussels; Celestia published the recording on 17 July 2024: "it represents a runtime object artwork sometimes I tried to call it and by that I mean it's a program that's just always running". An excerpt of the talk is the opening audio of SonOfLasG's exhibition presentation of the Hypercastle | https://www.youtube.com/watch?v=ltU-j6FlMvo, automatic captions read 12 December 2026 (class B) |
| 20 December 2025 | SonOfLasG publishes "Runtime Art on an Always On Computer", an essay on *Terraforms* as runtime art, at https://sonoflasg.com/writing/runtime-art-on-an-always-on-computer, also readable at https://paragraph.com/@sonoflasg/runtime-art-on-an-always-on-computer. Its closing question is "What does an artwork do when it never finishes?" 0x113d posts on X use "runtime art" (9 April 2022), "always-on global public runtime" (23 January 2024) and "the first always-on global computer" (27 February 2024) | The essay (class E, the author's reading; class B for the publication and for SonOfLasG's record) |
| 12 November 2026 | SonOfLasG posts the proposal in the Museum Wave | Drop serial 1661405 (class B) |
| 16 November 2026 | The Museum Wave adopts it: 72,534,451 TDH, 17 voters | Museum record 6529NM-GOV-1661405 (class B) |
| 30 November 2026 | *Character Set* wins the Main Stage: 69,739,862 TDH, 59 voters | Main Stage drop serial 1680030 (class B) |
| 2 December 2026 | *Character Set* is minted as The Memes #582, supply 310; 20 creator editions are minted in one transaction: 17 to SonOfLasG as the artist's allocation, and one each to TerraformsOTC, `0x113d…f596` and `0x3406…bc89` (xaltgeist.eth). SonOfLasG records the last two as 0x113 and Xaltgeist, co-founders of Mathcastles, who received them as founders of *Terraforms*. Of the 16 editions SonOfLasG holds, one remains reserved for Jörg Piringer if he ever chooses to claim it | Mint receipt of transaction `0xc7aa7b…55fa`, block 26,542,870 (class A for the transfers; class B for the names and the reason) |
| 4 December 2026, 10:53 UTC | The card's artist proceeds, 3.2645 ETH, reach sonoflasg.eth | Transaction `0xb038be…6b2f`, block 26,556,318 (class A) |
| 4 December 2026, 11:35 UTC | SonOfLasG posts a fixed price of 1.37 ETH for five parcels offered by TerraformsOTC; the 72-hour window opens | Hypercastle wave, drop serial 1738021 (class B) |
| 4 December 2026, 13:13 UTC | Artibian sends #9184 to the Museum's wallet | Transaction `0xc87ab4…d87f`, block 26,557,015 (class A) |
| 4 December 2026, 13:20 UTC | SonOfLasG sends one edition of The Memes #582 to the payment address given for #9184 | Transaction `0xc2276f…7adf`, block 26,557,048 (class A) |
| 4 December 2026, 13:21 UTC | SonOfLasG pays 0.22 ETH for #9184 | Transaction `0xfb627b…83c3`, block 26,557,056 (class A) |
| 7 December 2026, 11:35 UTC | SonOfLasG pays TerraformsOTC 1.37 ETH as the window closes | Transaction `0xd6d6f6…8aa0`, block 26,578,076 (class A) |
| 7 December 2026, 11:39 UTC | TerraformsOTC sends #8910, #5760, #1627, #8519 and #4287 to the Museum's wallet; #4287, biome 65 with Hyper chroma, takes the Meadow place of the shortlisted #2740, which the price post had named | Transaction `0xb56d99…06d4`, block 26,578,094 (class A) |
| 7 December 2026, 12:33 UTC | SonOfLasG buys #5013 on OpenSea for 0.2198 ETH | Transaction `0x200e5e…7b27`, block 26,578,364 (class A) |
| 7 December 2026, 12:34 UTC | SonOfLasG sends #5013 to the Museum's wallet | Transaction `0xbf273e…09ee`, block 26,578,371 (class A) |
| 10 December 2026, 09:54 UTC | SonOfLasG buys #3006 on OpenSea for 0.875 ETH | Transaction `0x172a43…75e3`, block 26,599,029 (class A) |
| 10 December 2026, 09:56 UTC | SonOfLasG sends #3006 to the Museum's wallet | Transaction `0xaaaff8…3d39`, block 26,599,042 (class A) |
| 11 December 2026, 11:41 UTC | At the capture block the Museum's wallet holds all eight parcels; #2740 is still at `0x3833…e1f6` | `ownerOf` at block 26,606,736 (class A) |
| 12 December 2026, 10:02 UTC | SonOfLasG sends the remaining 0.579477584865626376 ETH of the card's proceeds to the Museum's wallet as unrestricted funding; the balance closes at zero | Transaction `0x3c9705…ff7a`, block 26,613,428 (class A) |
| 12 December 2026, 10:22 UTC | #2740 is read again and is still at `0x3833…e1f6`; #4287 is held by the Museum's wallet | `ownerOf` at block 26,613,524 (class A) |
| 12 December 2026, 10:25 UTC | SonOfLasG posts in the Hypercastle wave that further parcel purchases have ended and the surplus of 0.579477584865626376 ETH has been sent to the Museum, with the receipt; no replies | Hypercastle wave, drop serial 1760189 (class B) |
| 12 December 2026, 10:26 UTC | SonOfLasG posts the same account in the Museum Wave and says the writeup will be submitted on GitHub | Museum Wave, drop serial 1760191 (class B) |
| 12 December 2026, 10:30 UTC | punk6529 replies to that post: "great work!" The thread continues with thanks; no change to the acquisition is requested | Museum Wave, reply serials 1760200, 1760205, 1760214, 1760215 and 1760216 (class B) |
| 12 December 2026, 10:42 UTC | SonOfLasG holds 16 editions of The Memes #582 | `balanceOf` at block 26,613,626 (class A) |
| 12 December 2026 | The Mathcastles GitHub organisation shows no public repositories, so the contract source on Blockscout and Sourcify is the primary documentation; the Terraforms Glossary and Journal are read as community references | https://github.com/mathcastles; https://terraforms.art/glossary (class B) |
| 16 December 2026, 19:07:59 UTC | The owner `0x9f40…2cfa` upgrades the token-URI proxy `0xfca6…2604` from v2.0 to v2.1. The automatic change to embedded animation moves to 17 December 2071. The data renderer `0x8af8…05c2` uses the same implementation at capture and on 27 December. | [Upgrade](https://etherscan.io/tx/0x0038f7c83a5862dddbfcf92321a4a8ca17d65623c012cdfab2a88f0b9735d9f7), block 26,644,877. [Earlier source](https://sourcify.dev/server/v2/contract/1/0x0ce833ee4d97cedc22bbf3b85c04b1fd9ac5abdd?fields=compilation,sources) and [new implementation](https://sourcify.dev/server/v2/contract/1/0x14e77bbe02176101dfbfac0c449c52a694d66181?fields=compilation,sources), proxy slots at blocks 26,606,736 and 26,721,272 (class A) |
| 16 December 2026, 19:16:23 UTC | The same owner upgrades renderer 1, `0xb51a…5ba5`. Its new automatic lock threshold is 17 December 2031, 16:58:09 UTC. | [Upgrade](https://etherscan.io/tx/0x7f7f99f9e7bc607ac28ec6b5e075fed6b1f9f342e94868a10c06b2c5c7d576f6), block 26,644,919. Implementation `0x5b5a…3144`, timestamp 1,955,293,089 in the deployed code (class A) |
| 17 December 2026, 19:03:59 and 19:04:11 UTC | Immediately before and after the former threshold, the animation URLs for #3006 and #5013 point to their respective pages on `tokens.mathcastles.xyz`. | Historical `tokenURI` calls at blocks 26,652,033 and 26,652,034 through Tenderly, read on 27 December (class A) |
| 25 December 2026, 23:37:59 UTC | david-6529 independently checks all eight parcels at revision `b9416cf1`. Both dreaming parcels return external animation URLs. The contract also returns HTML and SVG directly for each. | [Technical review](https://github.com/6529-Collections/6529networkmuseum/pull/149#issuecomment-8079479935), block 26,710,697 (class B) |
| 27 December 2026, 11:09:11 UTC | The two animation URLs still point to `https://tokens.mathcastles.xyz/terraforms/token-html/3006` and `https://tokens.mathcastles.xyz/terraforms/token-html/5013`. | `tokenURI` at block 26,721,272 through Tenderly, PublicNode and 6529 (class A) |

The price notice window of 4 to 7 December is recorded from the price post, which named #8910, #5760, #1627, #8519 and #2740. The Hypercastle wave was read again through the public API on 12 December 2026. Since the window closed on 7 December it has three drops, all by SonOfLasG, on 7 December at 12:06 UTC (the placement of the two sets), 7 December at 12:53 UTC (#5013) and 10 December at 10:02 UTC (#3006). No objection appears, and no post mentions #2740 or #4287 by number. TerraformsOTC posted on X on 7 December 2026 at 11:50 UTC that the five parcels, "along with #9184 from @artibian", form complete binary and meadow biome sets (https://x.com/TerraformsOTC/status/2129906377749361092), and the price post said "a same-biome Terrain replacement can be priced the same way" (class B). That reading was made before SonOfLasG's closing post of 12 December, drop serial 1760189, which had no replies when read.

## Money

All amounts in ETH, to the wei. Gas is the fee each transaction paid, from its receipt. The running balance is an accounting of the card's proceeds; it describes no separate wallet, since the proceeds were received into SonOfLasG's wallet.

| Item | Amount | Gas | Balance after | Source |
| --- | --- | --- | --- | --- |
| Card proceeds received | 3.2645 | | 3.2645 | `0xb038bef1…6b2f` |
| #9184, one edition of The Memes #582, 4 December, 13:20 UTC | – | 0.000032208021668992 | 3.264467791978331008 | `0xc2276f…7adf` |
| #9184, payment, 4 December, 13:21 UTC | 0.22 | 0.000009113557223015 | 3.044458678421107993 | `0xfb627b…83c3` |
| Five parcels from TerraformsOTC, 7 December, 11:35 UTC | 1.37 | 0.000006388404519 | 1.674452290016588993 | `0xd6d6f6…8aa0` |
| #5013, purchase | 0.2198 | 0.000067397280263694 | 1.454584892736325299 | `0x200e5e…7b27` |
| #5013, transfer to the Museum | – | 0.000039704056600383 | 1.454545188679724916 | `0xbf273e…09ee` |
| #3006, purchase | 0.875 | 0.000041663578988203 | 0.579503525100736713 | `0x172a43…75e3` |
| #3006, transfer to the Museum | – | 0.000025940235110337 | 0.579477584865626376 | `0xaaaff8…3d39` |
| Surplus sent to the Museum's wallet, 12 December | 0.579477584865626376 | 0.000005479263768495, paid outside the proceeds | 0 | `0x3c9705…ff7a` |

Remaining from the card's proceeds after the last parcel transfer: **0.579477584865626376 ETH**. The plan offers any surplus to the Museum as unrestricted funding, and on 12 December 2026 SonOfLasG sent exactly that amount, 579,477,584,865,626,376 wei, to the Museum's wallet. The receipt shows a successful transaction in block 26,613,428 with one log emitted by the Museum's wallet that records the sender and the same value. The card's proceeds now stand at **0 ETH**.

Gas paid outside these proceeds: SonOfLasG paid 0.000005479263768495 ETH on the surplus transfer, 27,329 gas at 0.200492655 gwei, so the whole balance reached the Museum. Gas paid by others: TerraformsOTC paid 0.000242601385016536 ETH on its transfer of 7 December, and Artibian paid 0.00027091086237916 ETH on the transfer of 4 December.

## Prices in Provenance form

Version 1.3 of the 6529 Provenance record format stores a price as a decimal string with a CAIP-19 currency; ether is `eip155:1/slip44:60`.

| Event | Amount | Currency | Basis |
| --- | --- | --- | --- |
| Five parcels from TerraformsOTC, one sale | 1.37 | `eip155:1/slip44:60` | Payment receipt (class A) |
| #9184 | 0.22 and one edition of The Memes #582, `eip155:1/erc1155:0x33fd426905f149f8376e227d0c9d3340aad17af1/582` | `eip155:1/slip44:60` | Payment and transfer receipts (class A) |
| #5013 | 0.2198 (0.217602 to the seller, 0.002198 to OpenSea) | `eip155:1/slip44:60` | Seaport consideration (class A) |
| #3006 | 0.875 (0.86625 to the seller, 0.00875 to OpenSea) | `eip155:1/slip44:60` | Seaport consideration (class A) |
| Per-parcel share of the 1.37 ETH sale | 0.274 each, an equal split | `eip155:1/slip44:60` | **Estimate**, the contributor's allocation (class E); the sale named five parcels at one price, and #4287 was delivered in place of the named #2740 |

## Market context for the Antenna-on parcels

| Parcel | Reference | Figure | Source |
| --- | --- | --- | --- |
| #5013 | Collection floor, 7 December 2026 | 0.2198 ETH | OpenSea collection statistics (class D) |
| #3006 | Sales of 5 and 7 December 2026 | 0.636 WETH each | OpenSea event history, read 7 December 2026 (class D) |
| #3006 | Listing by the seller, 7 December 2026 | 0.99 ETH | OpenSea listing, read 7 December 2026 (class D) |
| #3006 | Best trait offer for Origin Daydream, 7 December 2026 | 0.54 WETH | OpenSea offers, read 7 December 2026 (class D) |

## Full transaction hashes


- proceeds in: `0xb038bef14c2399be86144d6cffea7f2f5c42a96426879fa6b1c7a19f25bf6b2f`, block 26,556,318
- t9184 transfer: `0xc87ab4560e43c15f3a2fdb3f390cab20cbc74188168d4e45f638d1f9a441d87f`, block 26,557,015
- t9184 edition582: `0xc2276f6c800ab9d6a86be81e310a9e06829ed78f4ed473a5566cd70e88bc7adf`, block 26,557,048
- t9184 payment: `0xfb627bc62c0f78066c7f10fdde90b80934342bb19ddabf1d679b2ede6b7e83c3`, block 26,557,056
- otc payment: `0xd6d6f6208228f08bc3363c7cbfafa13bd7b477afdc49ba89536f6a4775178aa0`, block 26,578,076
- otc transfer: `0xb56d9921dd3fda6f2bf3d8b98b1de528e2834a53610e3dfad13202ffe2a906d4`, block 26,578,094
- t5013 purchase: `0x200e5ecc6c6f85e996e217a785533742513e29cd530ac13c479389cd3eff7b27`, block 26,578,364
- t5013 transfer: `0xbf273ec414a652c308ff33e544eec2111fb31a99e2f81a5ce9bfac91a48e09ee`, block 26,578,371
- t3006 purchase: `0x172a43572010ddaf1d23da80861c6b4904f89aabd8fe87c982ac5776f26475e3`, block 26,599,029
- t3006 transfer: `0xaaaff82744ddc3b0da43726d9cc7a5521de01a24d0f3571ad084e0bf362c3d39`, block 26,599,042
- card #582 creator editions minted: `0xc7aa7b3adf016041228707c4077855d48990f5d216b5aff0029ce9e5edc355fa`, block 26,542,870
- surplus to the Museum: `0x3c970565ef0c4e1579dc0b4cbd162f8639256fa7d9744ecf1dbb120da067ff7a`, block 26,613,428

## Publication details

By SonOfLasG, from the evidence package of 11 December 2026 with the readings of 12 December 2026 and a separate follow-up on 27 December 2026. Version and date to be set by the Museum.
