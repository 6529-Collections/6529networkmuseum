# The Assembly Collection lot shell, 29 November 2026

Lot `6529NM.2026.007`, 160 tokens, Gift of punk6529. Wave proposal 1623969 (drop
`0092c0c3-8e89-467d-b890-5995423b5aac`), decided 6 November 2026 at 11:21:57 UTC. Tokens received 29 November 2026,
09:00:35 to 11:10:35 UTC.

## Evidence runs

- `scripts/acquire_assembly_collection_evidence.py` read the drop and the Wave configuration from the public API and
  read the chain from `https://rpc1.6529.io`, all through `safe_fetch`.
- `evidence/assembly-collection-wave`: a public-safe projection of the drop with every decision field and the exact
  text of all five parts, the Wave configuration projection, and the five parts as raw files. The full API response
  is identified by SHA-256 and size and not retained: it also carries rater, reaction and viewer profiles the record
  does not need. Readback at 13:24:43 UTC: `WINNER`, place 1, 160,881,473 TDH, 45 raters.
- `evidence/assembly-collection-custody`: the delivery logs were found by three bounded `eth_getLogs` reads (ERC-721
  `Transfer`, ERC-1155 `TransferSingle`, `TransferBatch`) over blocks 26,519,876 to 26,520,524, filtered to the donor
  and the Museum. Each of 48 receipts and its block were read. `ownerOf` and `getApproved` for 106 ERC-721 tokens and
  `balanceOf` for the Museum and the donor for 54 ERC-1155 tokens were read at finalized block 26,521,091, hash
  `0xe2cb37443f0dd688941f607fb19cd622d547010bc176e428ae83b303df5dd7b7`. Result: 160 of 160 scheduled tokens delivered
  once, one unit each; none outside the schedule; every ERC-721 owned by the Museum with no token-level approval;
  every ERC-1155 at Museum balance 1 and donor balance 0. 37 contracts.

## Record choices

- **Object numbers follow the gift schedule.** `6529NM.2026.007.NNN` is schedule item NNN of part 5 of the proposal,
  three digits. Work entity `6529NM-W-(0099+NNN)`.
- **Proposed-gift record** `6529NM-PG-2026-004`, after the Salgado draft's `6529NM-PG-2026-003`. It holds the Wave
  status observation, the resolution page, the receipt amendment and the five parts as published. It has no
  `proposal.json`: the `PROPOSED_GIFT` schema admits ERC-721 objects only and needs per-object media fixity that
  belongs to the object records. It is therefore not a row in `records/proposed-gifts/register.json`.
- **Prior Wave state.** The schema needs a `PARTICIPATORY` prior observation. The Museum did not read the drop while
  it was open; the record uses the publication state at the API's creation time, and the status amendment says so.
- **No accession certificate yet.** An `ACCESSION` record requires an executed title binding for every object. Title
  instrument `6529NM.2026.007.TITLE-01` is pending the owner's execution, so `accession-certificate.json` is not
  written. The GAA and the lot statement carry `received_onchain`, `not_complete`, and the blockers.
- **Validator changes.** `validate_gift_acceptance_authorization` now identifies a receipt log by transaction and log
  index when a gift arrives in several transactions: log indices repeat across blocks (eleven do here). The Wave
  observation is added to the exact-readback inventory. The register schema admits a decimal-string `token_id`,
  because ERC-1155 token IDs on the OpenSea shared storefront exceed the JavaScript safe-integer range.
- **No CA or ACC-ENT entity yet.** A Curated Acquisition and an Accession entity join the public graph through the
  identity inventory, the relation inventory and `migrate_public_entities.py`, and a Curated Acquisition brings
  together Works that do not exist yet. They belong with the object work. Reserved: `6529NM-CA-2026-007` (if still
  the next free number) and the next free `ACC-ENT` after #71 and #74; relation block `REL-2700` to `REL-2799`.

## Open gates

1. Title instrument `6529NM.2026.007.TITLE-01`: owner execution, then the certificate `6529NM-ACC-2026-007` with one
   executed binding per object.
2. Object, technical and rights records for 160 works.
3. Display derivatives and the presentation manifest for every work.
4. Independent review of the lot and its records.
5. The catalogue PDF is linked, not retained.
6. RAW DAO formation is one participant's account (HugoFaz, serials 1624720 and 1624833); test it against the token
   histories.

## Layout for the work that follows

| Record | Path | IDs |
|---|---|---|
| Object record | `records/accessions/6529NM.2026.007/objects/6529NM.2026.007.NNN.json` | `6529NM.2026.007.NNN` |
| Technical record | `records/accessions/6529NM.2026.007/technical/6529NM.2026.007.NNN.json` | |
| Rights record | `records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.NNN.json` | `6529NM.2026.007.RIGHTS.NNN` |
| Object entry | `records/accessions/6529NM.2026.007/public/6529NM.2026.007.NNN.md` | |
| Artist practice study | `records/accessions/6529NM.2026.007/public/artists/<slug>-artist-practice.md` | ART/AGT 0100–0199 by batch |
| Work entity | `records/entities/6529NM-W-0100.json` to `6529NM-W-0259.json` | `W-(0099+NNN)` |
| Display media | `media/accessions/6529NM.2026.007/<work>/` | MED blocks in the integrator's ID map |

The GAA `assets` and the register's `receipt_events` already carry each object's CAIP-19, contract, token ID,
delivery transaction and log; object records must match them. Two schedule items share the title *WHO WE ARE #29*
(`.067` and `.090`); they are different tokens.
