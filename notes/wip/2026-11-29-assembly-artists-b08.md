# The Assembly Collection, artist batch B08 (29 November 2026)

Batch B08 covers seven photographers who made portraits for Obscura's WHO WE
ARE project and whose works are in lot `6529NM.2026.007`: Josip Artuković,
Grayson Lauffenburger, Mike Palmowski, Mehdi Nazeri, Wim Van Cappellen, Mia
Forrest and Livia Elektra. Each has an AGENT record, an ARTIST record and an
artist-practice study in
`records/accessions/6529NM.2026.007/public/artists/`, with the same sections
for all seven: Career, Series, In the Assembly Collection, Sources, Record (how
each work was issued, its stated terms, the authority record) and Publication
details. Each study opens on its thesis. AGENT `role_contexts` is
`["photographer"]`; the ARTIST summary names the artist and the work the Museum
holds.

## Records

| Artist | ARTIST | AGENT | Authority | ULAN | Wikidata | Works in the gift (reserved Work IDs) |
|---|---|---|---|---|---|---|
| Josip Artuković | `ART-0170` | `AGT-0170` | provisional | none | none | #50 *Tea Soaked Madeleines #6* (`W-0149`), #67 *WHO WE ARE #29* on WHO WE ARE 200 (`W-0166`), #91 *WHO WE ARE #10* (`W-0190`) |
| Grayson Lauffenburger | `ART-0171` | `AGT-0171` | provisional | none | none | #68 *WHO WE ARE #95* (`W-0167`), #89 *WHO WE ARE #34* (`W-0188`), #137 *SK876_02* (`W-0236`) |
| Mike Palmowski | `ART-0172` | `AGT-0172` | provisional | none | none | #69 *WHO WE ARE #108* (`W-0168`) |
| Mehdi Nazeri | `ART-0173` | `AGT-0173` | established | none | Q33060537 | #70 *WHO WE ARE #179* (`W-0169`) |
| Wim Van Cappellen | `ART-0174` | `AGT-0174` | established | none | Q97000389 | #87 *WHO WE ARE #49* (`W-0186`) |
| Mia Forrest | `ART-0175` | `AGT-0175` | provisional | none | none | #88 *WHO WE ARE #41* (`W-0187`) |
| Livia Elektra | `ART-0176` | `AGT-0176` | established | none | Q111838327 | #90 *WHO WE ARE #29* (`W-0189`) |

ART and AGT `0177`–`0179` and REL `1350`–`1399` are unused. No
`ARTIST_CREATES_WORK` relation is written: the validator does not require one,
and the Work records and their relations come from the object batches.

The authority rule is the one batch B04 states: `established` when an artist
source names the person and an external authority file describes the same
person by a second fact. Nazeri's Wikidata item gives his X handle
`mehdi_nazeri88`, the handle linked in the token, and his 1988 Bandar Abbas
birth, which his own site states. Livia Elektra's item gives Brazilian
nationality, the occupations photographer and musician, and the official
website `elektraoficial.com`, matching the `@elektraoficial` handle in the
token. Van Cappellen's item gives Belgian nationality and the occupation
photographer, both stated by his own site; its 1961 birth year, from the NYPL
Photographers' Identities Catalog, is not confirmed by an artist source and is
not used. No ULAN record exists for any of the seven.

## Review scope

The generator finalizes every Assembly artist batch record (new AGENT and
ARTIST records and amendments, identified by the batch constructor) in its own
review scope, as #85 does for the public-collection amendments. The fourteen
B08 records are review-pending; every earlier record keeps the review binding
it has on `main`. `scripts/migrate_public_entities.py --check
--check-existing-review-state` replays the earlier, public-collection and
Assembly scopes separately, and `tests/test_artist_public_collections.py`
leaves the Assembly scope out of its single-binding check. To regenerate,
pass the earlier binding with `--reviewed` and its five arguments.

## Catalogue cautions

- Two contracts carry the same token names. *WHO WE ARE #29* is Till Janz by
  Artuković on WHO WE ARE 200 (token 190) and Myllena Dalla by Livia Elektra
  on WHO WE ARE (token 29). Mia Forrest's *WHO WE ARE #41* on WHO WE ARE
  (token 41, sitter URTH) differs from her *WHO WE ARE #41* on WHO WE ARE 200
  (token 178, Poppi Kuropatoff). Cite contract and token ID.
- WHO WE ARE 200 (`0x8f79…d839`) is the first chapter, created on Foundation
  on 14 December 2021. WHO WE ARE (`0xc293…9118`) came in January 2022 with
  the fifty Los Angeles billboard portraits and continued as the project's
  ongoing collection. The billboard exhibition captions confirm Van
  Cappellen's #49 and Livia Elektra's #29 among the fifty.
- *SK876_02* is attributed through its creator wallet `graysonlauffenburger.eth`,
  the external link to `graysonlauffenburger.com/sk876` in an indexer's cached
  copy of its metadata, and the same image as `sk876_02.jpeg` on the artist's
  series page.

## Left out on purpose

- A legal name in Lauffenburger's German legal notice and an alias that looks
  like a legal name in Livia Elektra's Wikidata item. Neither is recorded.
- Self-reported awards and exhibitions without an institution or organiser
  page (Van Cappellen's Fuji Awards are given as his own account; Nazeri's
  2015 Px3 bronze, IPA 2016 and FIAP title are not used).
- Mia Forrest's works in corporate and private collections (IBM, Arab Bank
  Switzerland, RF.C, Spalter Digital) are not public collections; the study
  names the Spalter acquisition as a private collection.

## Public collections

No museum or public collection page was found for any of the seven
(`assembly/collections-B08.json`). The shared web-search budget ran out during
research, so this rests on direct reads of known pages and authority records.
