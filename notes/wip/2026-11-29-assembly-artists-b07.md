# Assembly artist batch B07, 29 November 2026

Lot `6529NM.2026.007`, artist batch B07 (moving image, sound and process): one AGENT, one ARTIST and one
artist-practice study for each of seven artists. Work records and `ARTIST_CREATES_WORK` relations come from
the lot's object records and are not part of this batch.

## Records

| Artist | ARTIST | AGENT | Kind | Authority | Study |
|---|---|---|---|---|---|
| Yatreda | `6529NM-ART-0160` | `6529NM-AGT-0160` | COLLECTIVE | established | `yatreda-artist-practice.md` |
| Diana Sinclair | `6529NM-ART-0161` | `6529NM-AGT-0161` | PERSON | established | `diana-sinclair-artist-practice.md` |
| Misha de Ridder | `6529NM-ART-0162` | `6529NM-AGT-0162` | PERSON | provisional | `misha-de-ridder-artist-practice.md` |
| Devendra Banhart | `6529NM-ART-0163` | `6529NM-AGT-0163` | PERSON | provisional | `devendra-banhart-artist-practice.md` |
| Reuben Wu | `6529NM-ART-0164` | `6529NM-AGT-0164` | PERSON | established | `reuben-wu-artist-practice.md` |
| Akosua Viktoria Adu-Sanyah (Ava Silvery) | `6529NM-ART-0165` | `6529NM-AGT-0165` | PERSON | established | `akosua-viktoria-adu-sanyah-artist-practice.md` |
| Ella Barnes | `6529NM-ART-0166` | `6529NM-AGT-0166` | PERSON | established | `ella-barnes-artist-practice.md` |

Studies are in `records/accessions/6529NM.2026.007/public/artists/`. Each has the same structure: an opening
that states the thesis, a section on method and a section on the bodies of work (each named for its content),
In the Assembly Collection, Sources (artist and primary; critical, press and institutional; Ethereum records),
Publication details, and notes numbered in order of first use. `tests/test_assembly_artists_b07.py` holds that
structure. The language review on PR #86 (head `57351ae`) was applied; its two verification markers were
resolved by narrowing the text (the token text of *water makes us wet* does not name de Ridder; *Moonflower* and
*Surya* stay attributed to the minting account).

## Generation

`scripts/assembly_artists_b07.py` appends the fourteen records as their own review scope. The generator lists
it in `SCOPED_EXTENSIONS`; `--check-existing-review-state` replays each scope's committed review state
separately, and the new write mode `--preserve-existing-review-state` regenerates without changing any reviewed
record (it refuses if one would change). Identity bindings use the source key
`6529NM.2026.007:artist:<key>`.

## Identity decisions

- Yatreda is recorded as a COLLECTIVE: the collective's own biography names it a family-based collective of
  Ethiopian artists led by its founder Kiya Tadele.
- The artist credited as "Akosua Viktoria A. // Ava Silvery" publishes as Akosua Viktoria Adu-Sanyah on her own
  site and as "Ava Silvery / Akosua Viktoria Adu-Sanyah" on the *Behold The Ocean* site. Preferred label
  Akosua Viktoria Adu-Sanyah; Ava Silvery is a pseudonym variant; the token credit is the source label.
- Misha de Ridder (provisional): the minting wallet reverse-resolves to `feralmimesis.eth`; "feral mimesis"
  is one of four keywords on his CV, and he is on the participant list of the One Minutes series the token
  text names. `mishaderidder.eth` resolves to a different wallet. The wallet minted only this work on
  Foundation.
- Devendra Banhart (provisional): no token field names him. The minting wallet also minted *Moonflower*
  (1 March 2021) and *Surya* (8 March 2021), each described as an animated oil painting with an original
  score. `devendrabanhart.eth` resolves to a different wallet. The study attributes the two earlier works to
  the wallet only.
- Authority files: Wikidata Q1815698 (de Ridder), Q223443 (Banhart), Q11301458 (Wu), Q132238695
  (Adu-Sanyah), each matched by a second fact; no ULAN record found for any of the seven; no Wikidata record
  for Yatreda, Sinclair or Barnes.

## Public collections

Only one holding was confirmed on an institution's own collection page: SFMOMA, Devendra Banhart, *Banded
King Snake and Thunder Maiden* (2007), 2007.181. Holdings the artists list (Wu, Yatreda, de Ridder,
Adu-Sanyah) could not be confirmed: the collection sites answered with bot challenges, need JavaScript, or
returned no record. The Toledo Museum of Art's 2024 acquisition of Yatreda's *Abyssinian Queen* is cited in the
study through The Art Newspaper.

## Open

- Confirm the artist-listed holdings when the collection sites can be read.
- The studies cite the decision record; after the lot shell is on `main`, they can also link the gift
  schedule.
- Independent review of the fourteen records and seven studies.
