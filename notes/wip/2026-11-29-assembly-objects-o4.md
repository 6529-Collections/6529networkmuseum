# Assembly objects, batch O4 (29 November 2026)

Forty works of lot `6529NM.2026.007` on the twenty-six contracts outside the platform groups: schedule numbers
.004–.010, .025–.027, .060–.066, .071–.082, .093–.097, .103–.107 and .160. Works `6529NM-W-0103` … `6529NM-W-0259`
(`W-(0099+n)`).

## What the batch holds

- Per work: object record `objects/6529NM.2026.007.NNN.json`, technical and condition record
  `technical/6529NM.2026.007.NNN.json` (`6529NM.2026.007.COND.NNN`), rights record
  `rights/6529NM.2026.007.RIGHTS.NNN.json`, object entry `public/6529NM.2026.007.NNN.md` (tombstone, label, alt
  text, record links, rights line, token metadata and media with digest).
- Builder: `scripts/assembly_objects_o4.py` (records and entries, `--check`; `--inventories` appends this batch's
  identity, alias, typed-reference and relation rows as text). Catalogue text: `scripts/assembly_objects_o4_catalogue.py`.
- Source observation: `evidence/assembly-collection-objects-o4/` from `scripts/acquire_assembly_objects_o4_evidence.py`,
  which reads the 29 November harvest, re-hashes every file, decodes every image in full, reads MP4 boxes, and
  records the browser playback of the two videos and the gateway check for *The Endings 431*. Metadata and media bytes
  are not in the repository; the digests fix them.
- Public entities: forty Works, accessioned into `6529NM-C-0001`, with `ARTIST_CREATES_WORK` (REL 2250–2289),
  `ACCESSION_ADMITS_WORK` (2290–2329) and `COLLECTION_CONTAINS_WORK` (2330–2369). The module creates
  `6529NM-ACC-ENT-0006` or adds its Works to it, and extends the Collection, the same way as batches O2 and O3.
  Lifecycle observations `6529NM-W-OBS-(0099+n)`, key `<W>:accessioned`. Series and the Curated Acquisition come from
  the curatorial module; display media from the media module (MED 1100–1139 and 1160–1162, REL 2440–2492).
- `scripts/migrate_public_entities.py` replays the committed review state without the review-pending records of any
  `claude-task:assembly-` constructor, so the Assembly batches can land beside the reviewed graph.

## Findings

- .096 Guy Bourdin, *Guy Bourdin Archives*: the harvested JPEG is 15,253,504 bytes and stops short; the metadata
  declares 18,120,825 bytes. A second read of the Arweave transaction at 13:57 UTC returned the full file with the
  declared SHA-256 `9eb08cd8…3e98`. Derivatives must come from the full file (the media stream holds it too).
- .104 Caitlin Cronenberg, *The Endings 431*: the token URI, the HTML page and all 635 files it loads name the
  dedicated gateway `theendings.mypinata.cloud`, which answered HTTP 403 ("Account has been disabled") at 14:25 UTC.
  The book does not open from its own URLs. The harvest read the same CIDs through another gateway, and every file is
  held with its digest. Condition: dependencies, rendering and behaviour red.
- .107 Amanda Lopez, *Pasado, Presente, Futuro*: the Arweave data behind the token URI returns 404; the record uses
  OpenSea's cached metadata and stored original as secondary sources. Metadata red.
- .080 Yatreda, *Sadéos #36/75*: image and video are served by Nifty Gateway's media host; the video is
  byte-identical to the IPFS file named in `image_hash`.
- Eleven works sit on EIP-1967 proxies, ten of them on implementation `0xe4e4…9e5a`. Batch O3 read that
  implementation and found no upgrade path, with owner functions that can reset token URIs. The O4 records state
  only that each contract is an EIP-1967 proxy and leave upgradeability as untested.

## Open

- `ARTIST_CREATES_WORK` needs the ARTIST entities from batches B01–B07, B09 and B10 on `main`.
- .010 and .060 name no photographer in the token. Batch B10 attributes .010 to Ahmet Sel (ART-0193) and .060 to
  Eman Ali (ART-0195) from Foundation records; the object records carry those attributions as `attribution`, class D.
- Undated works keep `not_established` dates; dates came only from metadata, the artist's own sources or
  collection records.
- Independent review of every record in the batch.
