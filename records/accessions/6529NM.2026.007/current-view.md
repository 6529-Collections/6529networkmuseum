# Current view: The Assembly Collection

The Assembly Collection is accession `6529NM.2026.007`: 160 photographic works, Gift of punk6529, objects `6529NM.2026.007.001` to `6529NM.2026.007.160` in the order of the gift schedule in Museum Wave proposal 1623969.

- Proposal: `6529NM-PG-2026-004`, drop `0092c0c3-8e89-467d-b890-5995423b5aac`, serial `1623969`, decided 6 November 2026 at 11:21:57 UTC
- Wave status observation: `6529NM-WAVE-OBS-2026-11-29-004`, `WINNER`, read 29 November 2026 at 13:24:43 UTC
- Gift acceptance: `6529NM.2026.007.GAA-01`, formally accepted 29 November 2026 at 13:30:00 UTC
- Receipt: 48 transactions, blocks `26,519,876` to `26,520,524`, 29 November 2026, 09:00:35 to 11:10:35 UTC
- Custody: finalized block `26,521,091`, hash `0xe2cb37443f0dd688941f607fb19cd622d547010bc176e428ae83b303df5dd7b7`; 106 ERC-721 tokens owned by the Museum and one unit of each of 54 ERC-1155 tokens held, across 37 contracts
- Title instrument: `6529NM.2026.007.TITLE-01`, the Deed of Gift `6529NM-DEED-2026-11-29-01` signed by punk6529 from `0x6daa633c23615a29471deafae351727867e7dad1` on 29 November 2026; signature verified at 14:01:59 UTC; message SHA-256 `0f65a5914ab1bbf19fdc4a355bcbb7e45d14fe3b9309dd0b34aec2617c435038`; evidence `evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`
- Accession certificate: `6529NM-ACC-2026-007`, issued 29 November 2026 at 14:15:00 UTC, with 160 executed title bindings, one per delivery transfer
- Decision record: `6529NM-GOV-1623969`
- Independent review: pending

## Register states

| State | Status |
|---|---|
| `acquired` | Yes: the Wave selected the gift and the Museum formally accepted it. |
| `received_onchain` | Yes: all 160 tokens verified at the Museum address at one finalized block. |
| `accessioned` | Yes: the Deed of Gift is bound to every delivery transfer in certificate `6529NM-ACC-2026-007`. |
| `catalogued` | No: the object records are not yet written. |
| `technically_verified` | No. |
| `preservation_complete` | No. |
| `display_ready` | No: display derivatives are not yet made. |

## Records in this lot

| Record | Path |
|---|---|
| Accession lot statement | `accession-statement.json` |
| Gift acceptance authorization | `gift-acceptance-authorization.json` |
| Accession certificate | `accession-certificate.json` |
| Object record, one per work | `objects/6529NM.2026.007.NNN.json` |
| Technical record, one per work | `technical/6529NM.2026.007.NNN.json` |
| Rights record, one per work | `rights/6529NM.2026.007.RIGHTS.NNN.json` |
| Object entry, one per work | `public/6529NM.2026.007.NNN.md` |
| Artist practice study, one per artist | `public/artists/<slug>-artist-practice.md` |
| Collection statement | `public/assembly-collection.md` |
| Gift and acquisition | `public/gift-and-acquisition.md` |
| Gift schedule bound to the transfers | `public/gift-schedule.md` |
| Source and chronology | `public/source-and-chronology.md` |
| Accession certificate page | `public/accession-certificate.md` |
| Gift acceptance page | `public/gift-acceptance-authorization.md` |
| Presentation manifest, citing `6529NM-COLLECTION-DISPLAY-01` | `public/presentation-manifest.json` |
| Display media | `media/accessions/6529NM.2026.007/<work>/` |

`NNN` is the three-digit schedule number, `001` to `160`. Work entity `6529NM-W-0100` is schedule item 1 and `6529NM-W-0259` is item 160.

The Wave observation, gift acceptance, lot statement, accession certificate, register row and list of works are built from the retained evidence by `scripts/build_assembly_lot_shell.py`; `--check` confirms they are current. The Wave and custody evidence comes from `scripts/acquire_assembly_collection_evidence.py`; the deed is the shared instrument in `evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`; the list of works reads `evidence/assembly-collection-catalogue/list-of-works.json`.

The completion gate stays open: the object, technical and rights records, display derivatives for every work, and the independent review.
