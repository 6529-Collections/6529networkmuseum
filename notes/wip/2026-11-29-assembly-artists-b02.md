# Assembly Collection artists, batch B02 (29 November 2026)

Lot `6529NM.2026.007`, gift of punk6529, selected by Museum Wave decision `6529NM-GOV-1623969`.
Batch B02 covers seven photographers grouped as "Street, city and colour".

## Records

| Artist | ARTIST | AGENT | Objects (Work IDs reserved for the object streams) | Study |
|---|---|---|---|---|
| Joel Meyerowitz | `6529NM-ART-0110` | `6529NM-AGT-0110` | `.026`, `.027` (W-0125, W-0126) | `joel-meyerowitz-artist-practice.md` |
| Bruce Gilden | `6529NM-ART-0111` | `6529NM-AGT-0111` | `.093` (W-0192) | `bruce-gilden-artist-practice.md` |
| Alec Soth | `6529NM-ART-0112` | `6529NM-AGT-0112` | `.075`–`.078` (W-0174–W-0177) | `alec-soth-artist-practice.md` |
| Richard Renaldi | `6529NM-ART-0113` | `6529NM-AGT-0113` | `.036` (W-0135) | `richard-renaldi-artist-practice.md` |
| Sally Davies | `6529NM-ART-0114` | `6529NM-AGT-0114` | `.040` (W-0139) | `sally-davies-artist-practice.md` |
| Laurent Chevalier | `6529NM-ART-0115` | `6529NM-AGT-0115` | `.029` (W-0128) | `laurent-chevalier-artist-practice.md` |
| Pelle Cass | `6529NM-ART-0116` | `6529NM-AGT-0116` | `.081` (W-0180) | `pelle-cass-artist-practice.md` |

Studies live in `records/accessions/6529NM.2026.007/public/artists/`. Each has the same sections: lead,
Formation, Bodies of work, Reception and collections, Works in the Collection, Sources, Publication details,
and numbered notes.

The records are built by `scripts/assembly_artists_b02.py`, called from `build_records` in
`scripts/migrate_public_entities.py`. They form their own review scope, as the Salgado records do in #71: the
`--check-existing-review-state` replay infers the B02 scope (constructor `claude-task:assembly-artists-b02-2026-11-29`)
separately from the earlier records, so the B02 records are review-pending while every earlier record keeps its
review binding. Regenerate with the earlier scope's binding (`--reviewed` and the reviewer fields of any earlier
record on `main`) so that only the B02 files change. Identity comes from the governed inventory: source keys
`6529NM.2026.007:artist:<slug>` for both AGENT and ARTIST. Every ARTIST names its AGENT as its authority record and
its study as practice evidence. No relations are emitted: Work records and `ARTIST_CREATES_WORK` come from the
object streams, and the validator does not require a Work relation on an ARTIST. The records cite the decision
`6529NM-GOV-1623969`; the lot statement and gift acceptance (`6529NM.2026.007`, `6529NM.2026.007.GAA-01`) join
`REFERENCES` once the lot records are on `main`.

## Authority matches

The Getty ULAN SPARQL endpoint answered "Service temporarily degraded" on 29 November, so ULAN IDs were read from
Wikidata and confirmed on the Getty ULAN full-display page, with a second fact each time.

| Artist | ULAN | Wikidata | Confirming facts |
|---|---|---|---|
| Joel Meyerowitz | 500017876 | Q322577 | ULAN: American photographer, born 1938; artist site: born New York 1938 |
| Bruce Gilden | 500344149 | Q991646 | ULAN: American photographer, born 1946, New York; artist site: born Brooklyn 1946 |
| Alec Soth | 500122638 | Q979236 | ULAN: born 1969, Minneapolis; artist site: born and based in Minneapolis, b. 1969 |
| Richard Renaldi | none found | Q30323553 | Wikidata: born 1968, Chicago, NYU; Eastman Museum: b. 1968; Guardian: grew up in Chicago, NYU BFA |
| Sally Davies | none found | Q3945647 | Wikidata official website is sallydaviesphoto.com; the site confirms painter and photographer from Canada |
| Laurent Chevalier | none found | none found | Wikidata namesakes are a physicist, an engineer, and a politician. Identity rests on the artist's site (`laurentbchevalier.com`, which carries the *Enough* text verbatim) and the Met's Watson Library page (Laurent B. Chevalier, *Enough*, 2020) |
| Pelle Cass | 500081266 | Q133628903 | ULAN: American photographer, born 1954; artist CV: born 1954, Brooklyn |

## Public collections

Each holding is a class-D practice evidence entry on the ARTIST record, in the format that #85 set in
`docs/public-entity-ontology.md` and `scripts/artist_public_collections.py` (whose `holding`, `holding_evidence`
and `sort_key` the B02 module reuses): 27 holdings, 12 for Joel Meyerowitz, 5 for Bruce Gilden, 8 for Alec Soth, 1
for Laurent Chevalier and 1 for Pelle Cass. The studies name the major ones. Each is an institution's own page, found the
same way for every artist: the Art Institute of Chicago, Cleveland Museum of Art, Minneapolis Institute of Art,
Victoria and Albert Museum, and Smithsonian open APIs; the MoMA and Whitney open-access datasets on GitHub; the
Getty collection search API; the Harvard Art Museums and SFMOMA collection pages; and the Walker Art Center artist
pages. Brooklyn Museum and Centre Pompidou object pages were opened directly.

Not verified, so not listed: institutions behind bot checks (Museum of the City of New York, Museum of Fine Arts,
Boston and Houston, George Eastman Museum collection, UMMA, 9/11 Memorial Museum), the Met's object API (HTTP 410),
and holdings that only an artist CV states. No institution page was found for Richard Renaldi or Sally Davies.

## Open

- Three review scopes now replay separately under `--check-existing-review-state`: the #85 public-collection
  amendments, the B02 records, and every earlier record.
- Where a collection page sits behind a bot check now (MoMA, the Art Institute of Chicago), the holding keeps the title
  observed at 14:00 and records the page kind instead of an object number.
- Add the lot and gift-acceptance references and regenerate once the lot records (#84) are on `main`.
- The test counts in `tests/test_public_entity_layer.py` and the totals in `docs/control-plane.md` will conflict
  with every parallel lot or batch; recompute them from the generator after each merge of `main`.
- `inventory_version` in the identity inventory is unchanged; bump it when merging with the other batches.
- Bruce Gilden's release platform is not stated in the token metadata or any source found; the study names only the
  release, *Bruce Gilden New York*.
