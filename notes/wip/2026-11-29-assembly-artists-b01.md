# Assembly artist batch B01: construction note

- **Date:** 29 November 2026
- **Lot:** `6529NM.2026.007`, The Assembly Collection
- **Batch:** B01, constructed and staged photography
- **Records:** AGENT and ARTIST `0100` to `0106`, constructed review-pending in their own review scope
- **Data module:** `scripts/assembly_artists_b01.py`, registered in `SCOPED_EXTENSIONS` of
  `scripts/migrate_public_entities.py`; regenerated with `--preserve-existing-review-state`, so no earlier
  reviewed record changes

## Artists and records

| Artist | ARTIST | AGENT | Authority | Getty ULAN | Wikidata | Works in the lot |
|---|---|---|---|---|---|---|
| Gregory Crewdson | `6529NM-ART-0100` | `6529NM-AGT-0100` | established | 500128025 | Q1347062 | .045–.049 |
| Julie Blackmon | `6529NM-ART-0101` | `6529NM-AGT-0101` | established | 500372987 | Q4764098 | .037, .038 |
| Daniel Gordon | `6529NM-ART-0102` | `6529NM-AGT-0102` | established | 500293806 | Q5217313 | .158, .159 |
| Ben Zank | `6529NM-ART-0103` | `6529NM-AGT-0103` | established | none | Q108764522 | .097, .110 |
| Matthew Porter | `6529NM-ART-0104` | `6529NM-AGT-0104` | established | 500524788 | Q133617292 | .108 |
| Summer Wagner | `6529NM-ART-0105` | `6529NM-AGT-0105` | provisional | none | none | .013, .014 |
| Maria Lax | `6529NM-ART-0106` | `6529NM-AGT-0106` | provisional | none | none | .103 |

The studies are under `records/accessions/6529NM.2026.007/public/artists/`, one per artist, with the same
structure: an opening that states the argument and looks at a work in the Collection, two sections named for the
artist's practice and its bodies of work, "In the Assembly Collection", sources, and numbered notes.

## Authority rule

An artist is `established` when an artist, gallery or publisher source names the person and Getty ULAN or
Wikidata describes the same person by a second fact. The second facts used:

- Crewdson: ULAN gives an American photographer born in Brooklyn in 1962; Wikidata gives 26 September 1962 and
  links the ULAN record. The Wikidata English and French labels read "thomas" and "youtubeur" on 29 November
  2026; the statements are correct.
- Blackmon: ULAN gives an American photographer born in 1966; Wikidata gives 1966, Springfield, and the ULAN
  record.
- Gordon: ULAN gives an American photographer and collagist born in Boston in 1980; Wikidata and the New York
  Public Library's Photographers' Identities Catalog give 1980 and link the same ULAN record.
- Zank: Wikidata's Instagram handle `benzank` matches the handle *Colossal* links for him. No ULAN record.
- Porter: ULAN gives an American photographer born in State College in 1975, and the Metropolitan Museum's
  record of *110 Junction* links that ULAN record; Wikidata gives 1975, State College.

## Attribution

The token metadata names Crewdson, Blackmon, Gordon and Zank. *The Heights #21*, the *Druid's Prayer* works and
*Heavenly Fire #11* carry no artist field. Porter's attribution rests on Verse's series page "The Heights by
Matthew Porter" (same contract, release 4 October 2021) and the proposal text of decision 1623969. Wagner's
rests on the proposal text. Lax's rests on the proposal text and on the token description, which is her
published artist statement for *Some Kind of Heavenly Fire*. No wallet is tied to a person in the records.

## Public collections

Each holding below is one class-D practice evidence reference in the ARTIST record, in the form
`docs/public-entity-ontology.md` sets: the label names the institution, the city where the name does not give it, and
the work; the note opens with "Public collection holding" and carries the object number. Each was read on the
institution's own collection page on 29 November 2026.

| Artist | Institution | Record |
|---|---|---|
| Gregory Crewdson | Whitney Museum of American Art | [19 works, 1993 to 2021-22, among them Jim's House of Shoes (Eveningside, 2021-22, 2023.64)](https://whitney.org/artists/4138) |
| Gregory Crewdson | The Metropolitan Museum of Art | [Untitled, 1988, chromogenic print, 1991.1173, gift of the artist, 1991](https://www.metmuseum.org/art/collection/search/266458) |
| Gregory Crewdson | Nelson-Atkins Museum of Art | [Untitled (Twilight), 2001, printed 2012, 2022.36](https://art.nelson-atkins.org/objects/73902/untitled) |
| Gregory Crewdson | Saint Louis Art Museum | [Untitled (Natural Wonder), 1993, printed 2011, 31:1994](https://www.slam.org/collection/objects/55269/) |
| Gregory Crewdson | Princeton University Art Museum | [Untitled (Natural Wonder), 1994, 1995-122](https://artmuseum.princeton.edu/art/collections/objects/5886) |
| Gregory Crewdson | Yale University Art Gallery | [Untitled, from the series Hover, gelatin silver print, 2008.105.3](https://artgallery.yale.edu/collections/objects/126784) |
| Gregory Crewdson | Montreal Museum of Fine Arts | [Untitled (Birds around Home), 1997, 2001.3](https://mbam.qc.ca/en/works/35174) |
| Gregory Crewdson | TBA21 (Thyssen-Bornemisza Art Contemporary) | [Dream House, 2002, twelve digital C-prints, 73.7 x 111.8 cm each](https://tba21.org/dream-house-2002) |
| Julie Blackmon | Cleveland Museum of Art | [Before the Storm, from the series Domestic Vacations, 2007, inkjet print, 2008.46](https://www.clevelandart.org/art/2008.46) |
| Julie Blackmon | Nelson-Atkins Museum of Art | [Birds at Home, 2007, 2008.13.2, gift of the Hall Family Foundation](https://art.nelson-atkins.org/objects/54432/birds-at-home) |
| Julie Blackmon | Nelson-Atkins Museum of Art | [Cherry, 2006, 2018.69.4, gift of Susan Steinhauser and Daniel Greenberg](https://art.nelson-atkins.org/objects/71354/cherry) |
| Daniel Gordon | Hood Museum of Art, Dartmouth | [Still Life with Shadows and Pears, 2012, chromogenic color print, 2018.37.128, gift of Ninah and Michael Lynne](https://hoodmuseum.dartmouth.edu/objects/2018.37.128) |
| Matthew Porter | The Metropolitan Museum of Art | [110 Junction, 2010, printed 2012, inkjet print, 2012.274](https://www.metmuseum.org/art/collection/search/302427) |

Holdings claimed by galleries or artists whose institution pages could not be read are not entered: MoMA,
the Guggenheim and others for Crewdson and Gordon, the National Gallery of Art and the Museum of Fine Arts,
Houston, for Blackmon, and artist-reported holdings for Porter and Wagner.

## Open items

- Crewdson: the *Dream House* shoot date (summer 2001 per VTDigger; August and September 2002 per *Seven Days*)
  and the number of pictures printed in *The New York Times Magazine* (eight per *Seven Days*, twelve in the
  portfolio). TBA21's record places the house in Maine; Crewdson's own account places it in Rutland.
- Blackmon: the year of *Domestic Vacations* (2008 or 2009 on Radius Books' pages). The NGA and MFAH records
  returned HTTP 403.
- Gordon: no published account of *Portrait Studio* #1 and #28 as images.
- Porter: no date or book appearance found for *The Heights #21*.
- Wagner: the *Druid's Prayer* works are placed within *The In-Between* by date, count and description formula;
  no published list names them. Birth year 1996 rests on one source.
- Lax: the gallery print titled *Heavenly Fire #11* is 3:2; the token image is square.
- Work records and `ARTIST_CREATES_WORK` relations come with the object batches.
