# The Assembly Collection, artist batch B04 (29 November 2026)

Batch B04 covers the five Magnum Photos 75 photographers in lot
`6529NM.2026.007` and two documentary portfolios: Ara Güler, Sabiha Çimen,
Bieke Depoorter, Alessandra Sanguinetti, Lorenzo Meloni, Simon Roberts and
Stephan Gladieu. Each has an AGENT record, an ARTIST record and an
artist-practice study in
`records/accessions/6529NM.2026.007/public/artists/`, with the same four
sections for all seven: practice and development, bodies of work, the work in
this gift, sources.

## Records

| Artist | ARTIST | AGENT | Authority | ULAN | Wikidata | Work in the gift |
|---|---|---|---|---|---|---|
| Ara Güler | `ART-0130` | `AGT-0130` | established | 500115259 | Q623586 | Magnum 75 #29, Istanbul, 1986 (`W-0200` reserved) |
| Sabiha Çimen | `ART-0131` | `AGT-0131` | established | none | Q98214261 | Magnum 75 #55, Istanbul, 2018 (`W-0198`) |
| Bieke Depoorter | `ART-0132` | `AGT-0132` | established | 500698725 | Q26772601 | Magnum 75 #53, Paris, 2017 (`W-0199`) |
| Alessandra Sanguinetti | `ART-0133` | `AGT-0133` | established | 500373005 | Q17184148 | Magnum 75 #27, Abu Dis, 2004 (`W-0201`) |
| Lorenzo Meloni | `ART-0021` (amended to 1.1.0) | `AGT-0022` (amended to 1.1.0) | provisional | none | none | Magnum 75 #67, Paris, 2016 (`W-0197`) |
| Simon Roberts | `ART-0135` | `AGT-0135` | established | none | Q7519664 | Polyarnye Nochi #4 (`W-0204`) |
| Stephan Gladieu | `ART-0136` | `AGT-0136` | established | none | Q109467063 | Pyongyang Sci-Tech Complex I (`W-0259`) |

The reserved `ART-0134` and `AGT-0134` stay unused: Meloni keeps the IDs from
accession `6529NM.2026.002`. The amendment adds the new study, the token
metadata of #67 and the Magnum profile as evidence, rewrites the practice
summary to cover both of his works, adds a source-label name variant and a role
context for this lot, and raises `AGT-0022` from `source_label_only` to
`provisional`, the status `ART-0021` already had.

The authority rule for the batch: `established` when an agency or artist
source names the person and an external authority file describes the same
person by a second fact (birth year and occupation, or an official website
that matches the artist's own). Every ULAN and Wikidata ID above was checked
against such a fact: Güler, Sanguinetti and Depoorter by ULAN and Wikidata
birth years against Magnum and the Ara Güler Museum; Çimen by Wikidata's 1986
Istanbul birth against Magnum; Roberts by Wikidata's official website
(simoncroberts.com) and 1974 birth against his CV; Gladieu by Wikidata's
official website (stephangladieu.fr) and 1969 birth against his biography.
Meloni has neither, so he stays `provisional`.

No `ARTIST_CREATES_WORK` relations are written here. The validator does not
require one for an ARTIST, and the Work records come from the object batches;
the relations belong with them (REL block 1150–1199 is unused).

## Generator

`scripts/assembly_artists/` holds one data module per artist batch
(`b04.py` here) and a loader. `scripts/migrate_public_entities.py` builds the
AGENT and ARTIST records from every batch module and applies amendments to
records already generated. The identity inventory binds
`6529NM.2026.007:artist:<slug>` to each new pair and adds the six artist
slugs. Other batches can add `bNN.py` and the same inventory rows without
touching the generator.

The fourteen B04 records (twelve new, two amended) form their own review scope,
as the public-collection amendment's records do: they are review-pending, and
every earlier record keeps its review binding. The existing-review-state replay
checks the scopes separately. Independent review and catalog activation follow
separately.

## Sources and their limits

- Collection holdings recorded only where the institution's own collection
  page or data confirms them, as class-D practice evidence on the ARTIST
  record in the format of the public entity ontology: Güler at the V&A,
  Sanguinetti at MoMA and SFMOMA, Roberts at the V&A. Roberts's CV lists
  some thirty further public collections (George Eastman Museum,
  Nelson-Atkins, Museum of Contemporary Photography, Parliamentary Art
  Collection and others) not yet checked against the institutions' pages.
- Simon Roberts's token metadata does not name him. The attribution rests on
  the series title, the contract symbol `SRPN` and the image, which is plate
  10 (*Untitled 10, Kola Bay, Russia, January 2005*) of the plate list he
  publishes for *Polyarnye Nochi*; the plate's embedded caption describes the
  truck and ship. The token is titled #4.
- The Agata caption reads "Agata Kay"; Magnum's profile names her the same
  way, and the study uses that form.
- The licence document linked from the Gladieu token
  (`ipfs://bafkreiht5wk…`) could not be retrieved through a public gateway
  (HTTP 403); the study states only that the metadata links one.
- Web fetches for magnumphotos.com, simoncroberts.com and stephangladieu.com
  were rate-limited or failed during research; the facts used come from the
  pages that were read, listed in each study.
