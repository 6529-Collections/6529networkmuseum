# Assembly Collection artists, batch B05: research and construction notes

Status: constructed, review-pending
Opened: 2026-11-29
Branch: `assembly-artists-b05` from `origin/main` `3926d78`
Constructor: `claude-code-task:assembly-artists-b05-2026-11-29`
Construction time: `2026-11-29T14:20:00Z`; web research window closed `2026-11-29T14:15:00Z`

## Scope

Accession lot `6529NM.2026.007` (The Assembly Collection, gift of punk6529, Museum Wave decision 1623969).
Batch B05, documentary, place and history: one AGENT entity, one ARTIST entity and one artist-practice study for
each of seven artists. Work entities and `ARTIST_CREATES_WORK` relations come from the object records for the lot;
the validator does not require a Work relation on an ARTIST, so this batch adds none.

| Artist | AGENT | ARTIST | Works (gift no. / reserved Work ID) | Authority | Wikidata | ULAN |
|---|---|---|---|---|---|---|
| Cristina de Middel | 6529NM-AGT-0140 | 6529NM-ART-0140 | 55–59 / W-0154–W-0158 | established | Q16215220 | none found |
| Poulomi Basu | 6529NM-AGT-0141 | 6529NM-ART-0141 | 136 / W-0235 | established | Q107526649 | none found |
| Kris Graves | 6529NM-AGT-0142 | 6529NM-ART-0142 | 41, 155–157 / W-0140, W-0254–W-0256 | established | Q85104376 | none found |
| Michael Christopher Brown | 6529NM-AGT-0143 | 6529NM-ART-0143 | 149–151 / W-0248–W-0250 | established | Q28828792 | none found |
| Kiliii Yuyan | 6529NM-AGT-0144 | 6529NM-ART-0144 | 33 / W-0132 | established | none found | none found |
| Joey L | 6529NM-AGT-0145 | 6529NM-ART-0145 | 39 / W-0138 | established | Q6214445 | none found |
| Pietro Paolini | 6529NM-AGT-0146 | 6529NM-ART-0146 | 4 / W-0103 | established | Q133622471 | none found |

Each Wikidata match is confirmed by a second fact recorded in the evidence note on the ARTIST and AGENT authority.
Getty ULAN 500005439 and Wikidata Q774078 are the seventeenth-century painter Pietro Paolini, not the photographer.

## Construction

- `scripts/assembly_artists_b05.py` holds the data and builds the fourteen records; `scripts/migrate_public_entities.py`
  calls it at the end of `build_records`. The records stay review-pending until a review of this exact addition
  (`--reviewed --review-assembly-b05`); the replay (`--check --check-existing-review-state`) skips them while they are
  pending, so the earlier graph keeps its 2026-08-23 review binding. This follows the Salgado branch (#71) pattern.
- Identity bindings use source keys `6529NM.2026.007:artist:<slug>`, as the other Assembly batches do; the seven ARTIST slugs are in `public_slug_inventory`.
- Regenerated: entity graph (384 records), publication inventory, visitor bundle, release manifest. Test counts and
  `docs/control-plane.md` totals moved from 136/370 to 150/384 entities/records.

## Research decisions

- Studies share one structure: thesis-first opening, Formation and method, Bodies of work, In the Collection, Sources (four
  fixed groups), Publication details, numbered notes.
- Michael Christopher Brown: the three tokens (35 "Party", 12 "Straits of Florida", 19 "El Morro") belong to a
  numbered Cuba series released from michaelchristopherbrown.eth in late 2021. The study places them in *Ondas* by
  the match of numbering, place and subject with his shop's *Ondas* page; the OpenSea collection page (`lasondas`)
  and the Assembly catalogue PDF were not read.
- Pietro Paolini: attribution confirmed by TerraProject's *Bolivianas* page (same caption, link to the Foundation
  collection `bbblv`) and the contract name. The work was released on Foundation (February 2022), not by Assembly.
- Cristina de Middel: the Deutsche Börse Photography Foundation lists *HAMBA*, *JAMBO*, *YINQABA*, *BAILE* and *DESFILE*;
  the study states the Spanish meanings and does not assert that the English token titles are the same prints.
- Kiliii Yuyan: the Amon Carter Museum holds *Joy Mask, IK* (P2021.41) per the Denver Art Museum caption; the Carter's
  own artist page lists no works, so it is named in the study and left out of the collections file.
- Joey L: joeyl.com (expired certificate) and quantum.art (connection refused) could not be read; the study rests on
  his agency, CreativeLive, TIME (2010), Rudaw (2015), Wikidata and the token.

## Public collections (class-D practice evidence on the ARTIST records, notes "Public collection holding")

Tate and the Deutsche Börse Photography Foundation (de Middel); Victoria and Albert Museum and Autograph (Basu); Cleveland
Museum of Art (Graves). None found on an institution's own page for Brown, Yuyan, Joey L or Paolini.

## Open

- Independent review of the fourteen records and seven studies.
- The Assembly catalogue PDF was not retrieved; it may confirm the Brown series title.
- At merge: merge `main` after #78 and the `6529NM.2026.007` lot shell, regenerate, and reconcile the shared
  counts and hook code with the other batches.

## Language pass (29 Nov, after the coordinator's merge rule)

The language judge's grade on #85 set the rules applied here before #92 is graded: each study opens on its
thesis; release and token facts take one sentence; footnotes for close looking read "The work in the Collection";
practice summaries name works, places and dates in place of theme lists; holding labels read "Institution, City:
Title" (city only where the name lacks it), sorted by institution, with the holder's number and the kind of page
in the evidence note.
