# Chronology

| Date | Event |
|---|---|
| 2021–2022 | According to HugoFaz, who took part in the curation, RAW DAO acquires most of the works in these years. |
| Before 4 November 2026 | Assembly holds the collection. punk6529 buys all 160 tokens from Assembly. |
| 4 November 2026, 22:01 UTC | *Proposed gift: The Assembly Collection* appears in the Museum Wave in five parts, with the gift schedule in the fifth (serial `1623969`). |
| 4 November 2026, 22:07 UTC | punk6529 writes in the Wave that the collection was bought whole to be given to the Museum and kept together (serial `1623999`). |
| 5 November 2026, 01:19–01:54 UTC | HugoFaz writes that most of the collection was acquired by RAW DAO and that the catalogue corresponds to the RAW DAO collection (serials `1624720` and `1624833`). punk6529 writes that the catalogue was supplied by Assembly (serial `1624735`). |
| 6 November 2026, 11:21 UTC | The Museum Wave selects the gift: 160,881,473 TDH from 45 voters. |
| 29 November 2026, 09:00–11:10 UTC | The 160 tokens move from `0x6DAA633C23615a29471dEaFae351727867E7dAD1` to the Museum's address `0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c` in 48 transactions, Ethereum blocks `26,519,876` to `26,520,524`. |
| 29 November 2026, 13:04 UTC | At Ethereum block `26,521,091` the Museum owns all 106 ERC-721 tokens and holds one unit of each of the 54 ERC-1155 tokens. |
| 29 November 2026, 13:30 UTC | The Museum accepts the gift. |
| 29 November 2026 | punk6529 signs a Deed of Gift from `0x6DAA633C23615a29471dEaFae351727867E7dAD1`, personally and as authorized signatory of 6529 Holdings LLC and its subsidiaries, covering this gift and four earlier ones, and publishes the signature on [Etherscan](https://etherscan.io/verifySig/343925). |
| 29 November 2026, 14:08 UTC | The Museum confirms from the signature that the donor's address signed the deed. |
| 29 November 2026, 14:15 UTC | The Museum accessions the collection; the certificate ties the deed to each of the 160 transfers. |

# Sources and notes

The proposal is kept as published, in five parts, in the proposed-gift record [`6529NM-PG-2026-004`](../../../proposed-gifts/6529NM-PG-2026-004/public/wave-resolution.md) and byte for byte in `evidence/assembly-collection-wave/parts`. The SHA-256 digests of the five parts combine into the content digest `4309e5dee75be9e9d8f3bd417f0e84dd67606360cd7fae7108efe152e33c0a8a`. The Museum read the decision from the public Wave record on 29 November 2026 at 13:24 UTC; `evidence/assembly-collection-wave/summary.json` keeps the decision time, the TDH total and the number of voters.

The transfer evidence at `evidence/assembly-collection-custody` keeps the log searches that found every delivery, the 48 transaction receipts, the blocks that carried them, and the ownership reads for all 160 tokens at one finalized block. Every scheduled token arrived exactly once, one unit each, and nothing arrived outside the schedule.

The deed evidence at `evidence/deed-of-gift-2026-11-29` keeps the exact signed message, its SHA-256 `0f65a5914ab1bbf19fdc4a355bcbb7e45d14fe3b9309dd0b34aec2617c435038`, the signature, and the `ecrecover` call at Ethereum block `26,521,315` that returns the donor's address.

The illustrated catalogue that accompanied the proposal is a PDF supplied by Assembly and linked from the proposal: [The Assembly Collection](https://drive.google.com/file/d/1dn2OBf3CJjbLHjRy1QqTFVmIi3cSE2Y_/view).

The Wave messages cited above are in the 6529 Network Museum Wave, `5f207393-5418-4a75-8738-e40edb44a94d`, under the serials given. Statements by the donor and by HugoFaz are their own accounts.
