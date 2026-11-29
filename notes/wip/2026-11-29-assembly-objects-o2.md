# Assembly objects, batch O2: Foundation and Quantum Art (29 Nov 2026)

Lot `6529NM.2026.007`, objects `.011`–`.024` (Foundation, 14) and `.028`–`.044` (Quantum Art, 17): Works
`6529NM-W-0110`–`W-0123` and `W-0127`–`W-0143`. Constructor `claude-task:assembly-objects-o2-2026-11-29`; every
record is review pending.

## What was built and how to rebuild it

| Step | Command | Output |
| --- | --- | --- |
| Evidence | `python scripts/acquire_assembly_objects_o2_evidence.py --harvest <tokens.json> --media-root <originals>` | `evidence/assembly-collection-objects-o2/` |
| Records | `python scripts/build_assembly_objects_o2.py` (`--check`) | objects, technical, rights, object entries |
| Inventories | `python scripts/assembly_objects_o2_public_entities.py --inventories` | identity, alias, typed-reference and relation rows, once each |
| Entities | `python scripts/migrate_public_entities.py --preserve-existing-review-state` | 31 Works, 93 relations, `ACC-ENT-0006`, Collection amendment, in the batch's own review scope |

Catalogue text (titles, dates, media, labels, alt text) lives in `scripts/assembly_objects_o2_catalogue.py`.

## Evidence

- Finalized block 26,521,347 for every chain read. Foundation `0x3b3e…5405` is an EIP-1967 proxy: implementation
  `0xe7c29cba…065c`, admin `0x72de36c8…e099` (owner `0x63badeb1…4b1f`), `upgradeTo` in the proxy code. Quantum Art
  `0x46ac…9bd8` has its own code (23,931 bytes), owner `0xc40a8b5a…3132`, and the `setBaseURI(string)` selector.
- Metadata for all 31 from IPFS through `ipfs.filebase.io` (Pinata, ipfs.io and dweb.link answered 429 on
  29 Nov), byte-identical to the harvest's copies.
- Mints: `ownerOf` bisection on archive state (`eth.drpc.org`; rpc1 keeps recent state only), then the
  `Transfer` log from the zero address in the found block and its header, both kept. Foundation tokens were
  minted to their creators (April–December 2021); Quantum Art tokens to their first buyers (November 2021 –
  January 2022).
- Media: hashed and decoded from the Museum's copies retrieved by the harvest. Every still decodes; the three
  videos' container headers were read directly. Audio decoded in Chromium: `.019`'s track is silent, `.023` and
  `.024` carry sound.
- Foundation's site answers with its closure notice (title "Foundation is offline", dated 27 April 2026);
  recorded by status and digest only.

## Choices

- Catalogue titles: Quantum Art metadata separates `collection_name`, so the title is the part after
  "<collection> - " and the collection is the series. Foundation titles are the token names; `.019` in plain
  letters, as the gift proposal writes it. `.042`'s token text names the work *Eye Shadow*.
- Dates only from a source (metadata, title, artist statement); EXIF capture times are kept in the technical
  records as observations. Undated works show `n.d.` and the mint date.
- Rights: no licence in any token's metadata; copyright stays with the artist; display rests on the collection
  rule (`RIGHTS.md`), and reuse grants (reproduction, print, derivatives, training) are recorded as not passing
  with the token.
- Lifecycle as the lot records and batch O3: offered 4 Nov 22:01:14.933, authorized 29 Nov 13:24:43.051,
  acquired and received 13:30:00, accessioned 14:15:00; title bindings copied from the certificate.
- Entities: the module is a scoped extension (`SCOPED_EXTENSIONS` in `migrate_public_entities.py`, as the artist
  batches use), so the reviewed base graph keeps its review binding and this batch's records, with the Collection
  record it amends, are reviewed as their own scope. `6529NM-ACC-ENT-0006` is created by whichever object batch
  runs first and extended by the others; the Collection's `admitted_work_entity_ids` is extended the same way.
  The first run of a new scope that amends a reviewed record needs that record's committed file out of the way
  so the replay sees one pending scope. W-OBS IDs are `0099+n`. Relations
  1750–1780 (creator), 1790–1820 (accession), 1830–1860 (Collection); the media stream keeps 1940–1999.
- Series, platform organizations and the Curated Acquisition belong to the curatorial module; media
  references to the media module.

## Open

- `ARTIST_CREATES_WORK` needs the ARTIST entities from batches B01, B02, B03, B05, B07, B09 and B10.
- `.011`, `.012`, `.017` are Amy Woodward's (`6529NM-ART-0180`, batch B09): her Foundation profile, archived on
  9 June 2023, names the issuing account `0x269D…55a7`, and her post of 15 October 2021 (archived) quotes it. The
  reserved `6529NM-ART-0194` is not used.
- Subjects for the media stream to weigh when sizing derivatives: children in `.017`, `.018`, `.020`, `.038`;
  adult nudity in `.012`, `.013`, `.014`, `.035`.
- Independent review of every record.
