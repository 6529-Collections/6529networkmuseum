# *MAX PAIN* #4188/7394: check of the public record against its sources

Status: contribution for review. The Museum has not reviewed it. maxand98 submits it on 1 January 2027 as the contributor exercise in pull request #162: check one public object record against its cited sources, and show what the evidence supports. It changes no Museum record.

The check covers the public record of XCOPY, *MAX PAIN* #4188/7394, accession `6529NM.2026.004`, object `6529NM.2026.004.01`, at commit `5615a9c4`.

- [Sources and chronology](public/source-and-chronology.md)
- [Suggested additions](public/suggested-additions.md)

## What it offers

The check lists the factual claims on the accession's public pages and compares each with its cited source and with primary sources opened on 1 January 2027: Ethereum through the Etherscan API, the token metadata and GIF on IPFS and on Nifty Gateway's server, XCOPY's site, the Nifty Gateway drop data and announcement, the 6529 API, and Shelby's signed statement on Etherscan.

The pages checked are:

1. [`current-view.md`](../../../records/accessions/6529NM.2026.004/current-view.md)
2. [`6529NM.2026.004.01.md`](../../../records/accessions/6529NM.2026.004/public/6529NM.2026.004.01.md), the object entry, version 2, 6 December 2026
3. [`max-pain-and-frens-project.md`](../../../records/accessions/6529NM.2026.004/public/max-pain-and-frens-project.md), version 1, 18 October 2026
4. [`xcopy-artist-practice.md`](../../../records/accessions/6529NM.2026.004/public/xcopy-artist-practice.md), version 1, 18 October 2026
5. [`source-and-chronology.md`](../../../records/accessions/6529NM.2026.004/public/source-and-chronology.md), version 1, 18 October 2026, revised 29 November and 6 December 2026
6. [`community-funded-acquisition.md`](../../../records/accessions/6529NM.2026.004/public/community-funded-acquisition.md), version 1, 18 October 2026
7. [`accession-certificate.md`](../../../records/accessions/6529NM.2026.004/public/accession-certificate.md) and [`acquisition-authorization.md`](../../../records/accessions/6529NM.2026.004/public/acquisition-authorization.md)

## Result

No wrong statement was found. Every dated on-chain claim checked matches the chain: the contract and token, the mint, the six later transfers and their prices, the Museum's custody, the burns up to 18 October 2026, the supply of 4,847 and the 3,225 holding addresses at block 26,218,159. The cited statements of XCOPY, Nifty Gateway, the press, the Wave and the purchasing agent match the sources as quoted.

One event falls after the record's research cutoff of 18 October 2026. On 17 November 2026 the third-party burn contract burned edition 2740, the third burn by that contract. 4,846 tokens now exist. The pages date their count of 4,847 to 18 October 2026, so they remain correct for that date. The suggested additions propose a dated note.

Two small points are noted without a suggested change: the token page on XCOPY's site shows the label "Conviction" beside the Museum's address, and the Museum's statement that the site's count of 4,849 excludes the two burns of 2026 is marked by the Museum itself as inference.

## Method

An AI agent did the check and maxand98 reviewed it. Each claim was traced to the source the page cites. Where the source could be opened, it was read directly. On-chain claims were read from transaction receipts, event logs, blocks and contract calls. Claims that rest on the Museum's own technical readings, such as the palette and flash figures, were checked only where the file itself could be checked: the GIF's size, frame count, frame delay and loop count. The palette and flash figures were not recomputed.

## For the Museum to decide

1. Whether to add a dated note on the burn of edition 2740 on 17 November 2026.
2. Whether later burns by the same contract should be tracked on a schedule, since the contract can keep burning tokens that are offered for sale.
