# Chronology

| Date | Event |
|---|---|
| 2021–2022 | According to HugoFaz, who took part in the curation, most of the works are acquired by RAW DAO in these years. The account is provisional; the token histories in the object records are the test of it. |
| Before 4 November 2026 | The collection is held by Assembly. punk6529 buys all 160 tokens from Assembly. |
| 4 November 2026, 22:01:14 UTC | punk6529bot publishes *Proposed gift: The Assembly Collection* in the Museum Wave: drop `0092c0c3-8e89-467d-b890-5995423b5aac`, serial `1623969`, five parts, with the gift schedule in the fifth. |
| 4 November 2026, 22:07:55 UTC | punk6529 writes in the Wave that the collection was bought whole to be given to the Museum and kept together (serial `1623999`). |
| 5 November 2026, 01:19–01:54 UTC | HugoFaz writes that most of the collection was acquired by RAW DAO and that the catalogue corresponds to the RAW DAO collection (serials `1624720` and `1624833`). punk6529 writes that the catalogue PDF was supplied by Assembly (serial `1624735`). |
| 6 November 2026, 11:21:57 UTC | The Museum Wave decides the proposal: place 1, 160,881,473 TDH from 45 raters. |
| 29 November 2026, 09:00:35–11:10:35 UTC | The 160 tokens move from `0x6DAA633C23615a29471dEaFae351727867E7dAD1` to the Museum address `0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c` in 48 transactions, blocks `26,519,876` to `26,520,524`. |
| 29 November 2026, 13:04:23 UTC | Finalized block `26,521,091`, hash `0xe2cb37443f0dd688941f607fb19cd622d547010bc176e428ae83b303df5dd7b7`, the state at which the Museum read custody: the Museum is the owner of all 106 ERC-721 tokens and holds one unit of each of the 54 ERC-1155 tokens. |
| 29 November 2026, 13:24:43 UTC | The Museum reads the drop back from the public Wave API. It reports `WINNER`. |
| 29 November 2026, 13:30:00 UTC | The Museum formally accepts the gift: Gift Acceptance Authorization `6529NM.2026.007.GAA-01`. |
| 29 November 2026 | punk6529 signs a Deed of Gift from `0x6DAA633C23615a29471dEaFae351727867E7dAD1`, personally and as authorized signatory of 6529 Holdings LLC and its subsidiaries, covering this gift and four earlier ones, and publishes the signature on [Etherscan](https://etherscan.io/verifySig/343925). |
| 29 November 2026, 14:08:11 UTC | The Museum recovers the signer of the deed: the donor address. The deed becomes title instrument `6529NM.2026.007.TITLE-01`. |
| 29 November 2026, 14:15:00 UTC | Accession certificate `6529NM-ACC-2026-007` binds the deed to each of the 160 delivery transfers. The lot is accessioned. |

# Sources and notes

The proposal is retained as published. Its five parts are kept byte for byte in `evidence/assembly-collection-wave/parts`, and the same text is in the proposed-gift record at [`records/proposed-gifts/6529NM-PG-2026-004`](../../../proposed-gifts/6529NM-PG-2026-004/public/wave-resolution.md). The content of each part is fixed by its SHA-256; the five digests together give the content-bundle digest `4309e5dee75be9e9d8f3bd417f0e84dd67606360cd7fae7108efe152e33c0a8a`. The Wave readback in `evidence/assembly-collection-wave/summary.json` records the decision fields: status, decision time, rating and raters.

The custody package at `evidence/assembly-collection-custody` retains the three log reads that found every delivery, the 48 transaction receipts, the blocks that carried them, and the `ownerOf` and `balanceOf` reads for all 160 tokens at one finalized block hash. It found every scheduled token delivered exactly once, one unit each, and no delivery outside the schedule.

The deed package at `evidence/deed-of-gift-2026-11-29` retains the exact signed message, its SHA-256 `0f65a5914ab1bbf19fdc4a355bcbb7e45d14fe3b9309dd0b34aec2617c435038`, the signature, and the `ecrecover` call at finalized block `26,521,315` that returns the donor address.

The illustrated catalogue that accompanied the proposal is a PDF supplied by Assembly and linked from the proposal: [The Assembly Collection](https://drive.google.com/file/d/1dn2OBf3CJjbLHjRy1QqTFVmIi3cSE2Y_/view). The Museum has not yet retained a copy.

The Wave messages cited above are in the 6529 Network Museum Wave, `5f207393-5418-4a75-8738-e40edb44a94d`, under the serials given. Statements by the donor and by HugoFaz are their own accounts. The token histories before the donor are recorded in the object records.
