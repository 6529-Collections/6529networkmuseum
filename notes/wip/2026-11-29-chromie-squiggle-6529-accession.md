# 2026-11-29 — Chromie Squiggle #6529 accession (6529NM.2026.006)

Working ledger for the accession of Snowfro (Erick Calderon), *Chromie Squiggle #6529*, as lot
`6529NM.2026.006`, object `6529NM.2026.006.01`, a purchase under The Memes Main Stage decision
`6529NM-GOV-1400081` (Meme Card #550). PR #82. Builds on RegularDad's manuscript (PR #75) and sonoflasg's
contributor package (PR #76), with RegularDad's correction "Derek Edws" → "Derek Edwards".

## Evidence

| Package | Produced by | Contents |
|---|---|---|
| `evidence/chromie-squiggle-6529-custody/` | `scripts/acquire_chromie_squiggle_6529_evidence.py --package custody` | Mint and Museum receipt (transaction, receipt, block); owner at finalized block 26,521,123; Transfer census over blocks 11,658,000–26,521,123 in 7,432 windows on `rpc1.6529.io`: two events |
| `evidence/chromie-squiggle-6529-funding/` | `--package funding` | Card payout 2.513665 ETH into the Museum Safe (21 Sep); Safe `execTransaction` to the purchase wallet (14 Oct); payment 3.01 ETH to the seller's payee (19 Oct); balance and nonce checkpoints from `eth.drpc.org` (archive state; `rpc1.6529.io` keeps about 10,000 blocks of state) |
| `evidence/chromie-squiggle-6529-technical/` | `--package technical` | Contract runtime-code hash; project 0 details, script settings, locked and paused state; the 5,519-character project script; token hash; Art Blocks metadata and official still |
| `evidence/chromie-squiggle-6529-sources/` | `--package sources` | Transcript of the Chromie Squiggles NFT License page |
| `evidence/waves/chromie-squiggle-6529-procurement/` | `--package procurement` | Public-safe projections of the Main Stage drop, its thread, the purchase and card-art Waves with their decisions, and 43 cited messages |

`scripts/build_chromie_squiggle_6529_accession.py` builds and seals the six records from these summaries;
`scripts/generate_chromie_squiggle_6529_media.py` makes the three WebP surrogates of the still and the
presentation manifest. Both have `--check`.

## Decisions

- Accession is the owner's institutional decision of 29 November 2026 (the lot allocation by arrival order and
  the direction to bring the Squiggle into the record), recorded with the same semantics as accession
  `6529NM.2026.004`; merging the PR confirms it. It is not inferred from custody or from the Main Stage `WINNER`.
- The holder sent the token straight to the Museum before payment, so the purchase does not fit the
  agent-buys-then-delivers path of `ACQUISITION_AUTHORIZATION`. The schema and validator gain
  `delivery_path: seller_direct_delivery`: the custody receipt comes from the seller, the payment moves no token
  and may follow the receipt, and the token never passes through the agent.
- The 0.5 ETH contribution is derived from balance arithmetic, and no paying address is recorded.
  Later on 29 November MadaCollects signed a Statement of Gift from the sending address; amendment
  `6529NM.2026.006.STMT-AMD-01` records that address and the transaction, and the AQA stays as written.
- The 0.003656 ETH of card proceeds left in the purchase wallet after payment and gas is outside the accession.
- Rights: the artist holds the intellectual property (Chromie Squiggles NFT License); the Museum, as owner,
  shows the still and the live generator, uncropped and unaltered.
- Identifiers from the 29 November blocks: ART/W/PRJ-0060, MED-0070 (still) and MED-0071 (live generator),
  ACC-ENT-0007, CA-2026-008, CA-OBS-0008, W-OBS-0060, REL-0400–0407.

## Open

- Independent review of the records (second-person gate).
- Rendering from on-chain sources (script, hash, p5.js 1.0.0) in a second environment, compared with the
  platform generator.
- Close #75 and #76 with a pointer once PR #82 merges.
