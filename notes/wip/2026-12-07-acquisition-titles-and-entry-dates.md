# Acquisition titles and entry dates

Branch `claude/acquisition-titles-dates` from `main` `0ab659fc`.

## Rules

- An acquisition's title names what was acquired: a single work's own title, or a group's curatorial
  name. The method appears only in the label (Gift, Community purchase, Meme Card purchase, Open call)
  and in the credit line ([catalogue model](../../docs/catalogue-model.md#words)).
- An acquisition that is In the Collection shows the day its works entered the Museum's custody. One
  that is Coming shows its decision date, labelled as the decision date.

## Titles

The records are revised in place, as a new record version, not by a correction: the earlier titles were
not wrong, only inconsistent with the rule. `scripts/acquisition_titles_and_entry_dates.py` restamps
each changed entity record (new constructor, minor version bump, effective time 7 December 2026), and
the release builder publishes each as a new version of the same subject.

| Record | Field | Earlier | Now |
| --- | --- | --- | --- |
| `6529NM-CA-2026-004` | `preferred_label`, `profile.title`, identity inventory | A Gift of Themes and Variations #210 | Themes and Variations #210 |
| `6529NM-CA-2026-006` | same | A Community-Funded Acquisition of MAX PAIN #4188/7394 | MAX PAIN #4188/7394 |
| `6529NM-CA-2026-008` | same | The purchase of Chromie Squiggle #6529 | Chromie Squiggle #6529 |
| `6529NM-ACC-ENT-0004` | `preferred_label` | Gift of six photographs by Sebastião Salgado, 2026 | Amazônia: Forest, Water, and Community |
| `records/accessions/register.json`, lot `.001` | `preferred_title` | Casey Reas donation from punk6529 | The System in Seven States, seven works by Casey Reas |

The headings of six acquisition texts name what was acquired; each publication line records the
earlier title.

| Text | Earlier heading | Now |
| --- | --- | --- |
| `6529NM-PG-2026-001/.../essays/acquisition-narrative.md` | Acquisition narrative: *Conflict at Its Edges* | *Conflict at Its Edges*: five photographs from Magnum Photos 75 |
| `6529NM.2026.003/public/gift-and-acquisition.md` | A Gift of *Themes and Variations* #210 | Vera Molnár and Martin Grasser, *Themes and Variations* #210 |
| `6529NM.2026.004/public/community-funded-acquisition.md` | *MAX PAIN* #4188/7394: A Community-Funded Acquisition | XCOPY, *MAX PAIN* #4188/7394 |
| `6529NM.2026.005/public/acquisition-narrative.md` | A gift of six *Amazônia* photographs | *Amazônia: Forest, Water, and Community*: six photographs by Sebastião Salgado |
| `6529NM.2026.006/public/community-funded-acquisition.md` | The purchase of Chromie Squiggle #6529 | Snowfro, Chromie Squiggle #6529 |
| `6529NM.2026.007/public/gift-and-acquisition.md` | A Gift of the Assembly Collection | The Assembly Collection: 160 photographic works |

A single work's text takes the form "Artist, Work" and a group's "Name: what it holds", so that no text
shares its heading with the work's catalogue entry or the group's essay.

Left unchanged:

- The System in Seven States, Keys and Gates, Conflict at Its Edges, Amazônia: Forest, Water, and
  Community and The Assembly Collection already follow the rule.
- The other six accession records name an artist, a work or a group and an accession number, not a
  method.
- `6529NM-AP-ENT-0001`, Gift Acquisitions, names the program, and the program is the gift pathway; it is
  not an acquisition.
- Decision records (`records/governance/`) and proposals (`records/proposed-gifts/*/proposal.json`, the
  Wave storms) quote the proposal as it was put to the vote, such as "Gift of Themes and Variations #210
  by Vera Molnár and Martin Grasser". A decision's title names what was decided, the acceptance of a
  gift, and the record keeps the words voted on. The authorization records' `governing_basis` titles
  quote the same proposals.
- Evidence labels such as "The 6529 Network's vote of 6 November 2026 for the gift of The Assembly
  Collection" describe the source, not the acquisition.
- `6529NM.2026.001/public/gift-into-public-trust.md`, titled "Gift into Public Trust", names an idea,
  not the acquisition, and is not one of the texts the site shows as an acquisition story.
- Public slugs and routes keep their earlier words, such as `a-gift-of-themes-and-variations-210`: the
  identity inventory makes identity independent of title and route key, and a changed route would break
  published links.

## Essays page

`records/publication/essay-sections.json` (revision 2) no longer files the five acquisition stories under
the Essays page: the PG-2026-001 narrative, the lot `.004` and `.006` community-funded acquisitions, the
lot `.005` narrative and the lot `.007` gift and acquisition. The collection section keeps the four essays
about the works.

## Entry dates

Every `CURATED_ACQUISITION` profile carries `collection_entry`
([ontology](../../docs/public-entity-ontology.md#closed-entity-profiles)). No earlier field meant the
day the works entered custody: the accession certificate's `receipt` event dates the delivery for most
lots but the finalized observation for lot `.002`, and its `custody_receipt` event dates the Museum's
registration.

| Acquisition | Lot | `entered_on` | Accessioned | Evidence |
| --- | --- | --- | --- | --- |
| The System in Seven States | `.001` | 2026-08-01 (13:25:47 UTC) | 2026-08-02 | GAA-01 custody receipt, tx `0xbdde33b3…`, block 25660311; accession certificate receipt event |
| Conflict at Its Edges | `.002` | 2026-08-12 (last of five, 21:51:23 UTC) | 2026-08-12 | GAA-01 custody receipts; `evidence/magnum-75-custody/summary.json` |
| Themes and Variations #210 | `.003` | 2026-08-23 (09:27:59 UTC) | 2026-08-23 | GAA-01; `evidence/vera-molnar-210-custody/summary.json` |
| MAX PAIN #4188/7394 | `.004` | 2026-09-02 (13:45:23 UTC) | 2026-10-18 | AQA-01; `evidence/xcopy-max-pain-4188-custody/summary.json` |
| Amazônia | `.005` | 2026-09-13 (20:15:35 UTC) | 2026-09-13 | GAA-01; `evidence/salgado-amazonia-custody/summary.json` |
| Chromie Squiggle #6529 | `.006` | 2026-10-19 (13:54:11 UTC) | 2026-11-29 | AQA-01; `evidence/chromie-squiggle-6529-custody/summary.json` |
| The Assembly Collection | `.007` | 2026-11-29 (last of 48, 11:10:35 UTC) | 2026-11-29 | GAA-01; `evidence/assembly-collection-custody/summary.json` |
| Keys and Gates | AP-01 | null; `decided_on` 2026-07-09 | none | `records/programs/6529NM-AP-01/selected-works.json` (`decision_at`), place 10 payment record of 4 December 2026 (none minted) |

No record field stated a wrong entry day, so no correction record is made. Two visitor pages used
"entered" for the accession day and now separate the two: lot `.004`'s certificate page (entered
2 September, accessioned 18 October) and lot `.001`'s "Gift into Public Trust" (accessioned the
following day).

## The site

6529seize-frontend `main` `c2679780`: `app/museum/network/acquisitions/page.tsx` shows
`acquisition.date`, built in `lib/museum/catalogue/acquisitions.ts` as the accession step's date, else the
latest dated step's. The title is `ext.6529networkmuseum.profile.title` of the Curated Acquisition record,
else its `body.label`. So the Squiggle and the Assembly show 29 November (accession), MAX PAIN 18 October
(accession, after the purchase acceptance), and Keys and Gates 16 September, its latest step, the
payments; its vote closed on 9 July.

The site should read `ext.6529networkmuseum.profile.collection_entry` on the Curated Acquisition's
registry record: `entered_on` when `status` is `entered`, and `decided_on`, labelled as the decision
date, when `status` is `not_entered`.

## Open

- The frontend change that reads `collection_entry`.
- The new records stay review pending until the scope `claude-code-task:acquisition-titles-dates-2026-12-07`
  is reviewed.
