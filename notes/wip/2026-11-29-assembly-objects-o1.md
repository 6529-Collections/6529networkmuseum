# Assembly Collection objects, batch O1: the OpenSea Shared Storefront works, 29 November 2026

Lot `6529NM.2026.007`, schedule items 108 to 159: 52 ERC-1155 tokens on the OpenSea Shared Storefront
(`0x495f947276749ce646f68ac8c248420045cb7b5e`). Works `6529NM-W-0207` to `6529NM-W-0258`.

## Evidence

`scripts/acquire_assembly_opensea_storefront_evidence.py` wrote `evidence/assembly-collection-opensea-storefront/`.
At the lot's finalized custody block 26,521,091 (`0xe2cb…d7b7`) it read:

- the contract: its own runtime code, 17,141 bytes, Keccak-256 `0xc12268b5…4918`; the EIP-1967 implementation slot is
  zero, so it is no proxy; `owner()` `0xc669b5f25f03be2ac0323037cb57f49eb543657a`; `templateURI()`
  `https://api.opensea.io/api/v1/metadata/0x495f947276749Ce646f68AC8c248420045cb7b5e/0x{id}`;
- for each token: `uri(id)` returns that template, so no token-specific URI is set; `totalSupply(id)` is 1; the token
  ID's low 40 bits give a maximum supply of 1 and its high 160 bits the minting account.

It then fetched the metadata at the contract's URI for all 52 (14:11–14:14 UTC). Every response is byte-identical to
the harvest's capture from OpenSea's v2 endpoint (13:18 UTC); both captures are kept. The image URLs point to
OpenSea's CDN (`raw2.seadn.io`) and the metadata names no content-addressed copy. The Museum's copy of each original
was decoded in full and matched to the harvest's SHA-256 and size: 41 files carry an Adobe RGB (1998) profile and
11 sRGB. The 25 Cartagena files are RGBA PNGs: the print is cut out along its edge and 2–27 % of the pixels around it
are fully transparent, which the display derivatives must composite on a ground.

## Records

`scripts/build_assembly_objects_o1.py` (`--check` verifies) writes, per work, the object record, the technical record
and condition check (`CONDITION_REPORT`, `6529NM.2026.007.COND.NNN`), the rights record and the object entry, from the
lot shell, the evidence and the catalogue text in `scripts/assembly_objects_o1_catalogue.py`.

- Objects are `accessioned`: offered 4 November (proposal), authorized at the Wave readback, acquired and received at
  formal acceptance (13:30 UTC), accessioned under `6529NM-ACC-2026-007` (14:15 UTC). The title binding is the
  certificate's.
- Condition: token green; metadata amber (OpenSea serves it and can change it); dependencies amber (image on OpenSea's
  CDN; the Museum keeps a copy); rendering green; documentation green where date, maker and context are sourced, amber
  otherwise.
- Rights: copyright stays with the artist; the token states no licence. Exhibition, publication, reproduction,
  accessibility and preservation are granted under the collection display rule `6529NM-COLLECTION-DISPLAY-01`; print,
  derivative use and AI training are denied for want of a licence.
- Dates come only from sources: token metadata (2008, 2019, 2021, 2003 or 2010–2011), Photoworks (Centralia
  2010–2020), F-Stop (A Southern Horror 2020), the inscription on .128 (1-14-37) and the archive's title
  (20th century). The rest are `n.d.`.

## Public entities

`scripts/assembly_objects_o1_entities.py`, called from `build_records`, adds the 52 Works and, per Work,
`ACCESSION_ADMITS_WORK` (REL 1500–1551), `ARTIST_CREATES_WORK` (REL 1552–1603) and `COLLECTION_CONTAINS_WORK`
(REL 1604–1655). It creates `6529NM-ACC-ENT-0006` or adds its Works to it, and adds them to `6529NM-C-0001`, as the
O2–O4 modules do. Series and the Curated Acquisition are left to the curatorial module. ERC-1155 Works carry no
manifestation reference: the typed registry admits ERC-721 token manifestations only.

## Open

- The ARTIST entities linked by the Works come from the artist PRs; the PR merges after they reach `main`.
- `ERC1155_TOKEN_MANIFESTATION` in the typed reference registry would let these Works carry their token as a
  manifestation.
- Michael Christopher Brown's three photographs (35, 12, 19): their series and dates are not established.
