# Salgado lot renumbering and base-level completion

Status: renumbered, title instrument bound, 29 November 2026. Second-person review open.

## Lot number

The six Amazônia photographs were prepared as 6529NM.2026.004 from 13 September
to 5 November 2026 in unmerged drafts. On 29 November 2026 the Museum numbered its
2026 lots in order of custody receipt, before first publication:

| Lot | Group | Custody receipt |
| --- | --- | --- |
| 6529NM.2026.004 | XCOPY, MAX PAIN #4188/7394 | 2 September 2026 |
| 6529NM.2026.005 | Sebastião Salgado, six Amazônia photographs | 13 September 2026 |

Every identifier derived from the lot changed with it: the lot and object
numbers, the gift acceptance authorization, the certificate
(6529NM-ACC-2026-005), rights, condition, display and screening identifiers,
record paths and display-copy paths. Commitments over the changed bytes were
recomputed. Links pinned to commit `4939941a` keep their original paths. The
public entity identifiers (6529NM-ACC-ENT-0004, 6529NM-CA-2026-005,
6529NM-W-0030 to 0035, 6529NM-MED-0054 to 0059, 6529NM-ART-0024,
6529NM-PRJ-0008) are stable and unchanged; their numbers do not follow lot
order.

The records under the earlier number are preserved at commit
`8274713d689d73a705c435ca764f92703d6c22e5` (the 5 November edition) and
`f3bd0d8179679f59523d38885b0350357b57cc23` (the 13 September edition). Both
are ancestors of this branch.

## Evidence added

- `evidence/salgado-amazonia-custody-2026-11-29/`: `ownerOf` for tokens 226,
  1117, 2059, 2216, 2768 and 4697 returns the Museum address at finalized block
  26521123 (hash `0x5ede042b…e933`); ENS `networkmuseum.6529.eth` resolves to
  the same address; the delivery receipt
  `0xd1c9986c1e885a5c29b03eb15ef5194ae890678ebf6d0ab84d607af8affc3808`
  (block 25970845, 13 September 2026 20:15:35 UTC, status 1) carries six
  Transfer logs from `0x6daa633c23615a29471deafae351727867e7dad1` to the
  Museum. The sender called `0x0000000000c2d145a2526bd8c716263bfebe1a72`.
  Requests and responses are retained byte for byte.
- `evidence/salgado-amazonia-decision-2026-11-29/`: the Wave API reports drop
  serial 1344468 as `WINNER`, place 1, decision time 30 August 2026
  14:50:07.040 UTC.

- `evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`: the Deed of
  Gift punk6529 signed on 29 November 2026 from
  `0x6daa633c23615a29471deafae351727867e7dad1`, for himself and as authorized
  signatory of 6529 Holdings LLC and its subsidiaries. It covers lots .001,
  .002, .003, .005 and .007. The exact signed bytes (sha256 `0f65a591…5038`)
  and the EIP-191 signature are retained; `cast wallet verify` recovers the
  donor address, and the signature is published at
  https://etherscan.io/verifySig/343925. Other lots cite this folder.

## Title binding

As for lots .001–.003, the 13 September title determination stands as
recorded: it remains the instrument in the certificate's title passage and in
the six object title bindings. Title now also rests on the deed of gift
(`6529NM-DEED-2026-11-29-01`), which each binding names and the title passage
cites. Entries carry the credit "Gift of punk6529, 2026" and, as for lots
.001–.003, a provenance line "Gift of punk6529, 2026; deed of gift signed
29 November 2026".

## Register

Accession register revision 7 records the new number, the 29 November custody
observation, the deed, and one completion limit: `independent_review`, review
of the record by a second person.

## Presentation manifest

The responsive image manifest was reconstructed under the new number. Its items,
transform and rights statement are unchanged; its review status returns to
constructed until it is reviewed again. The eighteen display WebPs are live on
the Museum CDN under the earlier key prefix
`museum/accessions/6529NM.2026.004/`. The manifest now names
`museum/accessions/6529NM.2026.005/`. The same eighteen files must be copied to
the new keys before the website reads this edition.
