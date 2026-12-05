# Keys and Gates: the payment for *Checkpoint*

On 16 September 2026 the Museum Safe paid 0.5 ETH for each of the sixteen Keys and Gates places, 8 ETH in all, in three transactions. Place 10, Minalisa's *Checkpoint*, was paid by a transfer of 0.5 ETH in the third transaction, and the Museum records it as paid. The other fifteen places are paid as the [funding record of 29 November 2026](funding-and-artist-payment-amendment-2026-11-29.md) lists them; HugoFaz received one transfer of 1 ETH for places 2 and 11.

The address that received the payment for *Checkpoint* is on no selected artist's 6529 profile, and the Museum cannot tie it to a wallet on Minalisa's profile. The Museum Safe sent the program's price for the place, and who holds that address does not change the payment.

## Record

| Place | Work | Artist | Paid to | Amount | Transaction | Block | Time (UTC) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | *Checkpoint*, `6529NM-W-0017` | Minalisa | `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2` | 0.5 ETH | C: `0xfee8e9c06a9751dd7ddae23fc00e1105283291ebd8f1f348684f4205f693de2b` | 25,993,478 | 16 September 2026, 23:59:23 |

### Statements this amendment supersedes

The funding record keeps its wording. In the current view the statements below read as given here.

| Record | Passage | Recorded | Now |
| --- | --- | --- | --- |
| Funding record | Opening sentence | Fifteen of the sixteen Keys and Gates photographs are paid for, and none is yet minted. | All sixteen Keys and Gates places are paid for, and none of the photographs is yet minted. |
| Funding record | Payments to the artists, last sentence | punk6529 told the Museum on 29 November 2026 that all sixteen artists were paid; the Museum cannot tie this transfer to Minalisa and does not record *Checkpoint* as paid. | punk6529 told the Museum on 29 November 2026 that all sixteen artists were paid. The Museum cannot tie this transfer to Minalisa; it is the payment for place 10, *Checkpoint*. |
| Funding record | Table, place 10 | Paid to: no transfer tied to the artist. Wallet on the artist's profile: none. Transaction: none. | Paid to: `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2`. Wallet on the artist's profile: none. Transaction: C. |
| Funding record | Table, last row | Place: none. Work: none matched. Artist: not identified. Paid to: `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2`. Wallet on the artist's profile: none. Transaction: C. | The row is place 10, above. |

The [evidence summary](../../../../evidence/keys-and-gates-artist-payments/summary.json) keeps its wallet checks, which stay true: place 10 is listed under `outcome_places_without_profile_wallet_match`, and its transfer under `unmatched_transfers` (transaction C, 0.5 ETH, to `0x8a84f739366d00762d04668ae5c82d5e7dfd22a2`). In the current view that transfer is the payment for place 10, outcome `6529NM-AP-01-OUT-010`.

The public graph's Keys and Gates acquisition, `6529NM-CA-2026-002`, is regenerated: its payment fact records the sixteen payments and cites this amendment.

### Pages corrected

Each row gives a corrected page, its earlier wording and its current wording.

| Page | Earlier wording | Current wording |
| --- | --- | --- |
| [`records/programs/6529NM-AP-01/public/curated-acquisition.md`](curated-acquisition.md) | On 16 September 2026 the Museum Safe sent 0.5 ETH for each of the sixteen. For fifteen of them the payment reached a wallet listed on the artist's 6529 profile; the payment for *Checkpoint* went to an address the Museum cannot tie to Minalisa, so *Checkpoint* is not recorded as paid. | On 16 September 2026 the Museum Safe paid 0.5 ETH for each of the sixteen, 8 ETH in all. For fifteen the payment went to a wallet listed on the artist's 6529 profile; the payment for *Checkpoint* went to an address the Museum cannot tie to a wallet on Minalisa's profile. |
| [`records/programs/6529NM-AP-01/public/curated-acquisition.md`](curated-acquisition.md) | The payments of 16 September 2026 and the checks on each payee are in Keys and Gates: funding and payments to the artists. | The payments of 16 September 2026 and the checks on each payee are in Keys and Gates: funding and payments to the artists and the payment for *Checkpoint*. |
| [`records/programs/6529NM-AP-01/public/README.md`](README.md) | Fifteen are paid for: on 16 September 2026 the Museum Safe sent 0.5 ETH for each of the sixteen, and fifteen payments reached the artist's own wallet. The payment for *Checkpoint* went to an address the Museum cannot tie to the artist. | All sixteen are paid for: on 16 September 2026 the Museum Safe sent 0.5 ETH for each, 8 ETH in all. For fifteen the payment went to a wallet on the artist's 6529 profile; the payment for *Checkpoint* went to an address the Museum cannot tie to a wallet on Minalisa's profile. |
| [`records/programs/6529NM-AP-01/public/works/checkpoint.md`](works/checkpoint.md) | The Museum takes the 0.5 ETH the Museum Safe sent for this place on 16 September 2026 as meeting the condition; the funding record of 29 November 2026 could not tie the receiving address to a wallet on the artist's profile. | The Museum's payment of 16 September 2026 met the condition. The payment went to an address the Museum cannot tie to a wallet on the artist's profile. |
| [`docs/programs/keys-and-gates.md`](../../../../docs/programs/keys-and-gates.md) | On 16 September 2026 the Museum Safe sent 0.5 ETH for each place. Fifteen payments reached the artist's own wallet; the payment for *Checkpoint* went to an address the Museum cannot tie to the artist. | On 16 September 2026 the Museum Safe paid 0.5 ETH for each of the sixteen places, 8 ETH in all. The payment for *Checkpoint* went to an address the Museum cannot tie to a wallet on the artist's profile; the other fifteen went to wallets on the artists' profiles. |
| [`docs/programs/keys-and-gates.md`](../../../../docs/programs/keys-and-gates.md) | (no entry) | A link to this amendment, in the list of records, after the funding record. |
| [`records/programs/README.md`](../../README.md) | Fifteen were paid for on 16 September 2026; the payment for *Checkpoint* cannot be tied to the artist. | All sixteen were paid for on 16 September 2026, 0.5 ETH each. |

Record ID `6529NM-AP-01-PAYMENT-PLACE-10-2026-12-04-001`, issued 4 December 2026. It amends the [funding record](funding-and-artist-payment-amendment-2026-11-29.md) of 29 November 2026 (Record ID `6529NM-AP-01-FUNDING-PAYMENT-2026-11-29-001`); the [outcome records](../outcomes/) keep the selection. Transactions and wallet checks: the [evidence summary](../../../../evidence/keys-and-gates-artist-payments/summary.json), read at Ethereum block 26,521,155 (29 November 2026, 13:17:11 UTC).
