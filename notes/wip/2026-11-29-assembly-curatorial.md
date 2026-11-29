# Assembly Collection: series, platforms and the Curated Acquisition (29 Nov 2026)

Lot `6529NM.2026.007`. Module `scripts/assembly_curatorial_007.py`, hooked last in
`migrate_public_entities.build_records`. Essays in `records/accessions/6529NM.2026.007/public/series/`.

## Series decisions

The gift proposal named fifteen groups. A group is a series when an artist or publisher made it together; a group
formed by a platform, a format or the donor is not.

| Group | Decision | Entity |
| --- | --- | --- |
| Crewdson, *Dream House* | series (issued by Fellowship) | `PRJ-0200` |
| Soth, *Dog Days, Bogotá* | series (issued by Assembly) | `PRJ-0201` |
| de Middel, *The Afronauts* | series | `PRJ-0202` |
| *Magnum Photos 75* | series, existing; five Works added by amendment | `PRJ-0006` |
| *WHO WE ARE* and *WHO WE ARE 200* | one Obscura project in two chapters | `PRJ-0204` |
| Cartagena archive | series; title from the artist's text, *The Alejandro Cartagena Archive* (the proposal calls it *20th Century Photographs*) | `PRJ-0205` |
| Carousel Curated | platform grouping | `ORG-0122` |
| Smith, *LOOK* and *EBONY* | series, *Library of Obsolescence* | `PRJ-0207` |
| Wu, *Aeroglyph Variations* | series (Obscura Curated) | `PRJ-0208` |
| Friend, *APIARY* and *Bastard Countryside* | two series | `PRJ-0209`, `PRJ-0215` |
| Tyler, *God's People* | series | `PRJ-0210` |
| Graves, *Southern Horror* and *Privileged Mediocrity* | two series | `PRJ-0211`, `PRJ-0216` |
| Pawlak, *Serce Matki*, *In Translation*, *Impulse* | two series; *Impulse - Self Portrait* is a single work | `PRJ-0212`, `PRJ-0217` |
| Moving image and sound | format grouping; *The Endings* (n 94, 104) is a series | `PRJ-0218` |
| Quantum Art photography | platform grouping | `ORG-0120` |

Reserved and not created: `PRJ-0203`, `0206`, `0213`, `0214`, `0219`.

## Organizations

Quantum Art `ORG-0120`, Obscura `0121`, Carousel Curated `0122`, Foundation `0123`, OpenSea `0124`, Nifty Gateway
`0125`, Assembly `0126`, Fellowship `0127`. Each publishes its series (`ORGANIZATION_PUBLISHES_PROJECT`; Obscura
originates *WHO WE ARE*) and has a `platform` or `publisher` role on its Works outside those series.

## The Curated Acquisition

`6529NM-CA-2026-007`, *The Assembly Collection*, brings together every Assembly Work in the graph and lists all 160
object IDs as source works. Lifecycle observations `CA-OBS-0020`–`0022`: Wave selection, formal acceptance,
accession. The Gift Acquisitions program (`AP-ENT-0001`) produces it. `ACC-ENT-0006` belongs to the object modules.

## Identifiers

REL `2500–2659` acquisition to Work by schedule number; `2660–2741` series to Work; `2742–2768` makers,
originator and publishers; `2769–2820` platform to Work; `2821` program to acquisition. `2500–2699` is the
curatorial block, `2700–2799` the lot shell's block, which it passed to whoever built the acquisition, and
`2800–2821` lies outside every allocated block (no stream claims REL above 2799).

## How the module composes

It binds only the Works the identity inventory already holds, so it is inert on a branch without Assembly Works and
correct at every intermediate merge. `python scripts/assembly_curatorial_007.py --inventories` appends its rows as
text. It sets `project_or_series_entity_ids` and `acquisition_entity_ids` on each Work and refinalizes it; the object
modules leave both empty.

## Open

- Three Carousel Works (n 83, 84, 86) have unknown photographers and no creator entity, so no Work exists for them
  yet; the acquisition takes them when they arrive.
- Independent review of every record.
