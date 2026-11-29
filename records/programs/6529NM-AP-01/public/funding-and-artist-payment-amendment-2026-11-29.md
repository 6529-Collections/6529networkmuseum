# Keys and Gates: funding and payments to the artists

Status: **Coming**

Fifteen of the sixteen Keys and Gates photographs are paid for, and none is yet minted. The 6529 Network chose them in a vote that closed on 9 July 2026, and on 16 September 2026 the Museum Safe sent 0.5 ETH for each of the sixteen places. Fifteen payments reached the artist's own wallet; the sixteenth, for Minalisa's *Checkpoint*, went to an address the Museum cannot tie to the artist. Until the photographs are minted, none has a token, a custody receipt or an accession number.

## Funding

The program is paid for by a Meme Card. On 6 May 2026 the 6529 Network voted on the Main Stage to mint [*Keys and Gates*](https://6529.io/waves/b6128077-ea78-4dd9-b381-52c4eadb2077?drop=50a07ae1-6b8c-4e4a-b835-5489428a1595) by 6529er; 132 voters cast 132,542,952 TDH for it. The Main Stage is the 6529 Wave where holders vote on Meme Card submissions, and TDH is the voting weight that holding 6529 NFTs earns. The card was minted on 8 May 2026 as The Memes #493, 328 cards at 0.06529 ETH each. Its text calls it "a 6529 Network Museum Benefit Work Edition and Accession Program #1", sets the budget by the number minted and names networkmuseum.6529.eth to hold the works.

On 9 May 2026, the day after the mint, the Museum Safe received 8.128605 ETH. The Museum takes this to be the card's artist proceeds from the timing alone. The transfer names no purpose, and the card lists 6529er's own address for payment, with no designated payee.

## Selection

The sixteen photographs were chosen in a vote weighted by TDH on the [Keys and Gates Wave](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427), open from 9 May 2026, 19:45 UTC, to 9 July 2026, 12:00 UTC. The Wave ranked them 1 to 16.

## Payments to the artists

The program terms set the price at 0.5 ETH for each work. On 16 September 2026, between 23:54 and 23:59 UTC, the Museum Safe sent 8 ETH in three transactions and fifteen transfers, 0.5 ETH for each of the sixteen places. HugoFaz received one transfer of 1 ETH for places 2 and 11. Fourteen transfers reached a wallet listed on the artist's 6529 profile. The fifteenth, 0.5 ETH, went to an address that no selected artist lists on a 6529 profile. It has no primary ENS name and no 6529 profile of its own, and it appears in none of Minalisa's ten posts in the Keys and Gates Wave. Minalisa's profile wallet has sent ETH to it five times since December 2025, which does not show who holds it. punk6529 told the Museum on 29 November 2026 that all sixteen artists were paid; the Museum cannot tie this transfer to Minalisa and does not record *Checkpoint* as paid.

One owner of the Museum Safe submitted all three transactions, each a batch of transfers through the Safe's MultiSendCallOnly contract. The Museum checked each payee against the wallets listed on the artist's 6529 profile.

| Place | Work | Artist | Paid to | Wallet on the artist's profile | Transaction |
| --- | --- | --- | --- | --- | --- |
| 01 | *Take the Key!* | GulYildiz | `0xd735db175fb7cc284ed04f220d21d0cafa7ba1ef` | primary wallet | A |
| 02 | *the Artist in the Open Sea* | HugoFaz | `0x47d539d4dd9b6f21ccabc5c96bbbf7071290938e` | primary wallet | A |
| 03 | *Managed Freedom* | nasimghanizadeh | `0x05fb8f9e2e126b73d89d10a9136f491557549893` | primary wallet | A |
| 04 | *No Key, Only Light* | intrepid | `0x19e7a132bd4b42f580f546197f42e19c42cdfe6c` | primary wallet | A |
| 05 | *Residual Barrier* | ikertje | `0x0f1f052a4b1b6d8a157fee7eac4abd53dceb4439` | consolidated wallet | B |
| 06 | *The Hostile Gate* | GIANT | `0x26743b3c24c096e2c99fa42c48104b8a04241457` | primary wallet | B |
| 07 | *the cost of open* | priyanka | `0x862464bbd83d5743f9cf873c6ea3d187d0f909bf` | consolidated wallet | B |
| 08 | *Dichotomy.* | Rakesh | `0xc457fee0564bf3eb972114762f62ab45c0e3590b` | primary wallet | B |
| 09 | *Now Is Our Time* | pandelic | `0xe9b5a2529ad21454cb5e4d172dcb4bc501789463` | primary wallet | B |
| 10 | *Checkpoint* | Minalisa | no transfer tied to the artist | none | none |
| 11 | *Sina Beizavi in Brazil* | HugoFaz | `0x47d539d4dd9b6f21ccabc5c96bbbf7071290938e` | primary wallet | A |
| 12 | *Rusted* | Teyhu | `0x1093d72da7e6553c5a423b81ab584903b9c30d12` | primary wallet | C |
| 13 | *Nowhere To Esc.* | arsonic | `0x9f6ae0370d74f0e591c64cec4a8ae0d627817014` | primary wallet | C |
| 14 | *Morning Glory* | Zoku | `0x9c31993be9e616139a4f07092a3e1ff523a85f3c` | primary wallet | C |
| 15 | *Fight for Freedom* | shamspranto | `0x975b06fb0b1aa8d300f68aabfe42972ff98a23ec` | primary wallet | C |
| 16 | *No Access* | Veerendra | `0xc9ceeabc1ac7b96fc45a1c94edaa3b10197cedfa` | primary wallet | A |
| none | none matched | not identified | `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2` | none | C |

Of the 8.128605 ETH received, 0.128605 ETH was not paid out and remains in the Museum Safe.

## Record

Payment does not pass title. Before a photograph enters the Collection it needs a mint, title documentation, a transfer to the Museum with a custody receipt, rights, technical and preservation records, and an accession record. The mint waits for the 6529Stream contract. The choice between a dedicated instance and a subcollection on the main deployment is still open.

| Event | Time (UTC) | Transaction | Block |
| --- | --- | --- | --- |
| Proceeds received from `0x4b76837f8d8ad0a28590d06e53dcd44b6b7d4554` | 9 May 2026, 07:50:59 | `0xb5a147056b6a34ef396a918e21b0f9a6d5b2ef1e7698f655513a74994e47b348` | 25,056,142 |
| Payments A | 16 September 2026, 23:54:47 | `0xf56ed6ffeec3d8e47dd377405b633248f7acae98f33b2fa893079e70a32674b2` | 25,993,455 |
| Payments B | 16 September 2026, 23:57:59 | `0x180ab94f5c554da9e755f4c5c5c1c8282ba684ef8b8901dfe7a6255ea7799181` | 25,993,471 |
| Payments C | 16 September 2026, 23:59:23 | `0xfee8e9c06a9751dd7ddae23fc00e1105283291ebd8f1f348684f4205f693de2b` | 25,993,478 |

Museum Safe `0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c`; the three payments were submitted by one of its owners, `0x2d52ac4c7cd1cef8b62e9d31c36b291642970c3d`.

Record as of 29 November 2026, Ethereum block 26,521,155 (13:17:11 UTC). Record ID `6529NM-AP-01-FUNDING-PAYMENT-2026-11-29-001`, issued 29 November 2026. It amends the [program record](../program.json) of 1 August 2026; the [outcome records](../outcomes/) keep the selection. Funding card: Main Stage drop 943899, decided 6 May 2026 at 16:00 UTC; decision [`6529NM-GOV-943899`](../../../governance/6529NM-GOV-943899.json). [Transactions and wallet checks](../../../../evidence/keys-and-gates-artist-payments/summary.json); [the place 10 address](../../../../evidence/keys-and-gates-artist-payments/place-10-payee.json), read at Ethereum block 26,521,699 (29 November 2026, 15:05:59 UTC).
