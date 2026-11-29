# Keys and Gates — funding and artist payment amendment

**Record ID:** `6529NM-AP-01-FUNDING-PAYMENT-2026-11-29-001`  
**Issued:** 29 November 2026  
**Chain observation:** finalized block 26,521,155, 29 November 2026, 13:17:11 UTC  
**Amends:** the current program status in [`program.json`](../program.json), recorded on 1 August 2026 as `selection_complete_acquisition_and_accession_unverified`  
**Evidence:** [funding and payment evidence package](../../../../evidence/keys-and-gates-artist-payments/summary.json)

## Status

Selection and payment are complete. Minting is pending.

The sixteen outcomes remain `selected_unminted`. No contract, token, CAIP-19 identifier, title binding, custody receipt or accession number exists for any selected work.

## Funding authority

Main Stage is the 6529 Wave where holders vote on Meme Card submissions, weighted by TDH, the voting weight that holding 6529 NFTs earns. The program is funded by the Main Stage card *Keys and Gates* by 6529er, drop serial 943899 ([drop](https://6529.io/waves/b6128077-ea78-4dd9-b381-52c4eadb2077?drop=50a07ae1-6b8c-4e4a-b835-5489428a1595); governance record [`6529NM-GOV-943899`](../../../governance/6529NM-GOV-943899.json)). The card was decided on 6 May 2026 at 16:00 UTC, with 132,542,952 TDH from 132 voters, and minted as The Memes #493 on 8 May 2026: 328 cards at 0.06529 ETH. Its text names it "a 6529 Network Museum Benefit Work Edition and Accession Program #1", with a budget based on mints and custody at `networkmuseum.6529.eth`.

On 9 May 2026 at 07:50:59 UTC the Museum Safe, `0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c`, received 8.128605 ETH from `0x4b76837f8d8ad0a28590d06e53dcd44b6b7d4554` in transaction `0xb5a147056b6a34ef396a918e21b0f9a6d5b2ef1e7698f655513a74994e47b348` (block 25,056,142). The Museum records this receipt as the card's artist proceeds because it arrived the day after the mint. The transfer does not state its purpose. The card's metadata names 6529er's address as the payment address and no designated payee; the proceeds reached the Museum Safe.

## Selection

The selection contest is the program Wave [Keys and Gates](https://6529.io/waves/4ff022b3-aa17-4a0a-ba78-58f64ff1d427), a TDH vote from 9 May 2026 19:45 UTC to 9 July 2026 12:00 UTC. It returned sixteen `WINNER` submissions, places 1 to 16. The 1 August 2026 observation in `program.json` and the [outcome records](../outcomes/) remain the selection record. This amendment does not change them.

## Artist payments

On 16 September 2026, between 23:54 and 23:59 UTC, the Museum Safe executed three transactions that paid 0.5 ETH for each of the sixteen selected works: 8 ETH in fifteen transfers. HugoFaz received one transfer of 1 ETH for places 2 and 11. The program terms set the purchase price at 0.5 ETH per acquired work.

| Transaction | Hash | Block | Time (UTC) |
| --- | --- | --- | --- |
| A | `0xf56ed6ffeec3d8e47dd377405b633248f7acae98f33b2fa893079e70a32674b2` | 25,993,455 | 23:54:47 |
| B | `0x180ab94f5c554da9e755f4c5c5c1c8282ba684ef8b8901dfe7a6255ea7799181` | 25,993,471 | 23:57:59 |
| C | `0xfee8e9c06a9751dd7ddae23fc00e1105283291ebd8f1f348684f4205f693de2b` | 25,993,478 | 23:59:23 |

Each transaction is a Safe execution through MultiSendCallOnly, submitted by `0x2d52ac4c7cd1cef8b62e9d31c36b291642970c3d`, an owner of the Safe. Each payee was checked against the wallets that the artist's 6529 profile lists.

| Place | Work | Artist | Payee | Profile link | Tx |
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
| 10 | *Checkpoint* | Minalisa | not identified | none | none |
| 11 | *Sina Beizavi in Brazil* | HugoFaz | `0x47d539d4dd9b6f21ccabc5c96bbbf7071290938e` | primary wallet | A |
| 12 | *Rusted* | Teyhu | `0x1093d72da7e6553c5a423b81ab584903b9c30d12` | primary wallet | C |
| 13 | *Nowhere To Esc.* | arsonic | `0x9f6ae0370d74f0e591c64cec4a8ae0d627817014` | primary wallet | C |
| 14 | *Morning Glory* | Zoku | `0x9c31993be9e616139a4f07092a3e1ff523a85f3c` | primary wallet | C |
| 15 | *Fight for Freedom* | shamspranto | `0x975b06fb0b1aa8d300f68aabfe42972ff98a23ec` | primary wallet | C |
| 16 | *No Access* | Veerendra | `0xc9ceeabc1ac7b96fc45a1c94edaa3b10197cedfa` | primary wallet | A |

Fifteen places are verified: the payment reached a wallet linked to the artist's profile. Transaction C also paid 0.5 ETH to `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2`, an address linked to no selected artist's profile. Place 10 is the only place without a matching transfer. The Museum has not confirmed that this transfer is the payment for *Checkpoint*; the owner states that all sixteen artists were paid.

Of the 8.128605 ETH received, 0.128605 ETH was not paid out and remains in the Museum Safe.

## Record effect

- Funding: received and recorded above.
- Selection: complete, unchanged.
- Payment of the purchase price: made for sixteen places, with the payee verified for fifteen.
- Mint: pending. The works wait for the 6529Stream contract; the choice between a dedicated instance and a subcollection on the main deployment remains open.
- Title, custody and accession: not started. Payment does not pass title. Each work still needs its mint, title binding, custody receipt, rights, technical and preservation records, an accession record and second-person review.

The registrar-gate item "purchase and mint transaction evidence" is now met for the purchase and open for the mint. `program.json` and the outcome records are not rewritten; this amendment carries the current status.
