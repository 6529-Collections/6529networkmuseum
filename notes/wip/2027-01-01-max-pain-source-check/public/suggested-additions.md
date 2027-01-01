# Suggested additions

Each item quotes the current text of the Museum page, gives the source, and suggests wording. The Museum may use it, change it or leave it. The sources are set out in [Sources and chronology](source-and-chronology.md).

The only change suggested is a dated note on a burn that happened after the research cutoff of 18 October 2026. No page states a wrong fact for its own date.

## 1. Object entry: the burn of edition 2740

Page: [`6529NM.2026.004.01.md`](../../../../records/accessions/6529NM.2026.004/public/6529NM.2026.004.01.md), version 2, 6 December 2026, research cutoff 18 October 2026.

**Current text**, paragraph 3:

> *MAX PAIN* is the open edition of *MAX PAIN AND FRENS*, released on Nifty Gateway beside three variant editions of unique works; see [*MAX PAIN AND FRENS*](../../../../records/accessions/6529NM.2026.004/public/max-pain-and-frens-project.md). Nifty Gateway minted the 7,394 tokens on 24 March 2022, in 21 transactions between 23:38 and 23:43 UTC. Collectors burned 2,545 of them to redeem XCOPY's *DAMAGE CONTROL* works between 11 December 2023 and 31 December 2024, and a third-party contract burned two more in February and September 2026. At block 26,218,159 on 18 October 2026, 4,847 existed.

**Source.** Transaction `0xd92b9f19c69e6f98fcd7866db73be3256fceddb291c2f776fe1802e7fdcbf8ce`, block 26,433,535, 17 November 2026, 08:21:11 UTC. The receipt shows token 171000102740, edition 2740, moving from the TokenWorks strategy contract `0xdfc3af477979912ec90b138d3e5552d5304c5663` to MaxPainFeeHandler `0x7aca5424c570c2ad530ee3d4dbfd731a9aebacff`, then to the zero address. The burn logs of the contract show 2,548 burns in all, so 4,846 tokens exist. This is the same path as the burns of editions 5741 and 3265.

**Suggested wording**, a new sentence at the end of the paragraph:

> On 17 November 2026 the same contract burned edition 2740, leaving 4,846.

## 2. Project page: the same burn

Page: [`max-pain-and-frens-project.md`](../../../../records/accessions/6529NM.2026.004/public/max-pain-and-frens-project.md), version 1, 18 October 2026.

**Current text**, section "After the redemptions":

> It burned edition 5741 on 1 February 2026 after paying 0.6675 ETH, and edition 3265 on 1 September 2026 after paying 0.6061 ETH. At block 26,218,159 on 18 October 2026, 4,847 tokens existed; XCOPY's work page shows 4,849, the count when *DAMAGE CONTROL* closed.

**Source.** As in item 1. The event in the receipt records 428301235374491413 wei (0.428301235374491413 ETH).

**Suggested wording**, a new sentence after the one quoted:

> It burned edition 2740 on 17 November 2026 after paying 0.4283 ETH, leaving 4,846.

## 3. Sources and chronology: a new row

Page: [`source-and-chronology.md`](../../../../records/accessions/6529NM.2026.004/public/source-and-chronology.md), version 1, revised 6 December 2026.

**Suggested row**, after the row of 1 September 2026, 04:04:11:

| Date | Date role | Event | Class | Source |
|---|---|---|---|---|
| 17 November 2026, 08:21:11 | Edition change | MaxPainFeeHandler buys edition 2740 from the TokenWorks strategy contract and burns it, block 26,433,535. 4,846 tokens exist. | A | tx `0xd92b9f19c69e6f98fcd7866db73be3256fceddb291c2f776fe1802e7fdcbf8ce` |

## Points noted without a suggested change

- The current view, the community-funded acquisition page and the certificate give the count of 4,847 with the date 18 October 2026, or give no count. They need no change unless the Museum wants every page to carry the later count.
- XCOPY's work page still shows 4,849 on 1 January 2027.
