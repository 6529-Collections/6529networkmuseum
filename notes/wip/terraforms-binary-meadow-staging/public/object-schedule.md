# Object schedule

> Historical capture. The [December 29 review](../README.md) supersedes the renderer dates below.

Terraforms parcels for the 6529 Network Museum, program 6529NM-AP-03. State and render digests at block 26,606,736 (11 December 2026, 11:41:11 UTC). Object numbers are left for the Museum to assign. Each parcel's CAIP-19 identifier is `eip155:1/erc721:0x4e1f41613c9084fdb9e34e11fae9412427480e56/` followed by its token number.

## Identity and state

| Parcel | Role in the lot | Name | Mode | Zone | Biome | Biome characters | Chroma | Antenna | Renderer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| #8910 | Binary | Level 13 at {8, 1} | Terrain | Arc | 58 | 0 0 0 . . 1 1 1 1 | Pulse | – | 0 |
| #5760 | Binary | Level 4 at {11, 3} | Terrain | Kairo | 54 | U+1F571 U+1F571 0 0 1 1 0 0 U+1F5B3 | Pulse | – | 0 |
| #1627 | Binary | Level 9 at {7, 3} | Terrain | Dhampir | 89 | 0 . . . - ^ . . / | Flow | – | 0 |
| #8519 | Meadow | Level 14 at {33, 3} | Terrain | Riso | 42 | U+26C6 ༽ ༼ ༼ ༼ ༼ ༼ ༽ U+26C6 | Flow | – | 0 |
| #9184 | Meadow | Level 17 at {2, 5} | Terrain | Alto | 60 | ⎛ ⎛ ░ ░ ░ ░ ░ ⎞ ⎞ | Pulse | – | 0 |
| #4287 | Meadow (biome 65), in place of the shortlisted #2740 | Level 13 at {37, 20} | Terrain | Arc | 65 | ༼ ༼ ༼ ༽ ༽ ༽ ༽ ༽ ༽ | Hyper | – | 0 |
| #5013 | Lot member, Antenna-on parcel bought on the open market from surplus | Level 11 at {28, 12} | Daydream | [DARK] | 48 | U+2691 ⋰ ⋰ ⋰ ⋰ ⋰ ⋰ ⋰ U+1F3D4 | Flow | On | 2 (upgradeable) |
| #3006 | Lot member, Antenna-on parcel bought on the open market from surplus | Level 6 at {12, 19} | Origin Daydream | Toad | 46 | U+2740 . . ⫯ ⫯ . . ⫯ U+2740 | Flow | On | 2 (upgradeable) |
| #2740 | Not in the lot: originally shortlisted for Meadow (biome 65), superseded by #4287; held at `0x3833…e1f6` | Level 8 at {0, 12} | Terrain | Calyx | 65 | ༼ ༼ ༼ ༽ ༽ ༽ ༽ ༽ ༽ | Pulse | – | 0 |

Characters written as code points: U+1F571 BLACK SKULL AND CROSSBONES, U+1F5B3 OLD PERSONAL COMPUTER, U+26C6 RAIN, U+2691 BLACK FLAG, U+1F3D4 SNOW CAPPED MOUNTAIN, U+2740 WHITE FLORETTE. Other characters in the table: ༼ U+0F3C TIBETAN MARK ANG KHANG GYON, ༽ U+0F3D TIBETAN MARK ANG KHANG GYAS, ⎛ U+239B LEFT PARENTHESIS UPPER HOOK, ⎞ U+239E RIGHT PARENTHESIS UPPER HOOK, ░ U+2591 LIGHT SHADE, ⋰ U+22F0 UP RIGHT DIAGONAL ELLIPSIS, ⫯ U+2AEF VERTICAL LINE WITH CIRCLE ABOVE. Their names are from the Unicode Character Database.

Mode at capture: status 0 is Terrain, 1 is Daydream and 3 is Origin Daydream, from `tokenToStatus` (class A). #5013 has dreamed since block 18,993,519 (12 January 2024); #3006 since block 13,824,329, its mint. Neither dreaming parcel has a dreamer, an authorized dreamer or a painted canvas (class A). At the capture block, `getApproved` returned the zero address for each of the eight parcels, and `isApprovedForAll` from the Museum's wallet (`0xbECf…178c`) returned false for Seaport 1.1, 1.4, 1.5 and 1.6, the OpenSea conduit `0x1E00…3c71`, the Blur marketplace and Blur Blend; `tokenToDreamer` and `tokenToAuthorizedDreamer` returned the zero address for all eight. The same reads at the finalized block 26,615,836 (12 December 2026, 18:05:11 UTC) returned the same results (class A).

## Custody

| Parcel | Minted | Mint transaction | Received by the Museum | Receipt transaction | Owner at capture |
| --- | --- | --- | --- | --- | --- |
| #8910 | 18 December 2021, block 13,827,412 | `0x5c4aa7…fde1` | 7 December 2026 | `0xb56d99…06d4` | Museum (`0xbECf…178c`) |
| #5760 | 17 December 2021, block 13,824,862 | `0x27a8e7…8289` | 7 December 2026 | `0xb56d99…06d4` | Museum (`0xbECf…178c`) |
| #1627 | 17 December 2021, block 13,824,162 | `0xd717d0…23a4` | 7 December 2026 | `0xb56d99…06d4` | Museum (`0xbECf…178c`) |
| #8519 | 18 December 2021, block 13,827,391 | `0x7b6f77…2bc8` | 7 December 2026 | `0xb56d99…06d4` | Museum (`0xbECf…178c`) |
| #9184 | 18 December 2021, block 13,827,418 | `0xfe564d…0542` | 4 December 2026 | `0xc87ab4…d87f` | Museum (`0xbECf…178c`) |
| #4287 | 17 December 2021, block 13,824,433 | `0x74b46d…2eea` | 7 December 2026 | `0xb56d99…06d4` | Museum (`0xbECf…178c`) |
| #5013 | 17 December 2021, block 13,824,595 | `0x7e73cb…a3ea` | 7 December 2026 | `0xbf273e…09ee` | Museum (`0xbECf…178c`) |
| #3006 | 17 December 2021, block 13,824,329 | `0x0b38da…6c13` | 10 December 2026 | `0xaaaff8…3d39` | Museum (`0xbECf…178c`) |
| #2740 | 17 December 2021, block 13,824,293 | `0xcda216…5b91` | – | – | `0x3833…e1f6` |

Mints and receipts are confirmed from transaction receipts (class A). #2740 and #4287 were read again at block 26,613,524 on 12 December 2026: #2740 is still at `0x3833…e1f6` and #4287 is still in the Museum's wallet (class A). Full hashes are in `evidence/derived/object_schedule.csv`.

## Render digests

SHA-256 of the UTF-8 strings each call returned at block 26,606,736. The files are in `evidence/raw/payloads/` (class A).

| Parcel | `tokenURI` | `tokenSVG` | `tokenHTML` | Distinct `tokenSVG` images in the census |
| --- | --- | --- | --- | --- |
| #8910 | `b017091175a1495b…` | `d3f0c2832355ea18…` | `0b1b40e9d5e4a9e7…` | 1 |
| #5760 | `9a78736a7bc90fab…` | `11d7e2097472b41e…` | `023e0979d8ec2ff3…` | 1 |
| #1627 | `015284a60394c429…` | `b212bce3dfc08c3a…` | `2bd595de4edc8570…` | 1 |
| #8519 | `54983dcafea312ce…` | `ab75fa2831802fde…` | `b9de107caeaf40a1…` | 1 |
| #9184 | `79aa854f20d961c0…` | `3286d79916fa56bd…` | `a61d3a4d1a3077a7…` | 1 |
| #4287 | `018e8ba7416c2e12…` | `1b755714f0504101…` | `d2f3788e512e6129…` | 1 |
| #5013 | `e1a02a3b329ca2bf…` | `616e9f15c91e4782…` | `2c85bd6ece66f098…` | 3 |
| #3006 | `18adcd28a6525810…` | `bb15c4b385d63b5b…` | `c1ea27fd47095fb3…` | 9 |
| #2740 | `7a6fb1b6e42454a8…` | `ff4691a406325e51…` | `0d19f47c03a37a18…` | not sampled |

For #5013 and #3006 the `tokenSVG` digest is one frame of a loop, and `tokenHTML` carries the block time, so both change from block to block. The frame census lists every frame with the block that produced it (`evidence/derived/frame_census.json`, class C). For the Terrain parcels the digests held across the census window around the capture block 26,606,736 (class C). The Terrain SVG carries a direction value that changes over time, so these digests fix the capture block only.

## Rights status

| Parcel | Status |
| --- | --- |
| #8910 | Licence held while the Museum owns the parcel; see the rights note |
| #5760 | Licence held while the Museum owns the parcel; see the rights note |
| #1627 | Licence held while the Museum owns the parcel; see the rights note |
| #8519 | Licence held while the Museum owns the parcel; see the rights note |
| #9184 | Licence held while the Museum owns the parcel; see the rights note |
| #4287 | Licence held while the Museum owns the parcel; see the rights note |
| #5013 | Licence held while the Museum owns the parcel; see the rights note |
| #3006 | Licence held while the Museum owns the parcel; see the rights note |
| #2740 | Not held; no rights record |

## Display note

Colour runs through each Terrain parcel's bands on timings set by its chroma: the renderer's source sets base durations of 300 ms for Hyper, 800 ms for Pulse and 8,000 ms for Flow (class A). #4287, the only Hyper parcel, therefore changes colour fastest, at a base rate above three changes a second, and needs a flash measurement against the Museum's display rules before it is shown large. The Daydream stills change once a block. No flash measurement has been made yet (pending, class C).
