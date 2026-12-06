# *MAX PAIN* and *Chromie Squiggle #6529* stills on display; the Art Blocks vote and lot .001 (6 December 2026)

Base: branch `claude/gift-vote-wording-r5` at `22773dd4`.

## 1. *MAX PAIN* #4188/7394: the posters show, the animation waits on its flash review

Work `6529NM-W-0036` (lot `6529NM.2026.004`) had no image on 6529.io. Its presentation manifest
lists three still posters of the GIF's first frame, 640, 1,280 and 2,400 pixels wide (media
reference `6529NM-MED-0061`), and a reference to the animated GIF (`6529NM-MED-0060`) with the
animation's display rules. One delivery status covers the posters, and it said
`prepared_for_contextual_museum_display_pending_review`. The site shows a manifest's images only when
that status is an approved one. The one step that approved it, `generate_max_pain_media.py
--promote-reviewed`, also recorded the independent flash review of the animation's 512-pixel limit,
so the flash review held back the posters as well.

The manifest now says `approved_for_contextual_museum_display` under the lot's active display record
`6529NM.2026.004.DISPLAY-01`, as lot `.005`'s has since 4 December, and keeps
`record_status: constructed` with no review. The animation's display rules are unchanged: its size
limit stays `provisional_pending_flash_review` until an independent flash review confirms it as
`confirmed_by_flash_review`. That review checks visitor safety, not rights. The posters wait on no
review ([RIGHTS.md](../../RIGHTS.md#display-of-the-collection)).

`scripts/generate_max_pain_media.py` writes the approved status. Its `--check` now fails a manifest
whose posters are not approved, a constructed manifest that carries a review, and a reviewed one
whose reviewer is its constructor or whose review does not follow construction. `--promote-reviewed`
records the flash review alone: it changes the animation's size-limit status and basis text, records
the reviewer, and leaves the delivery status as it is.

`scripts/accession_publication_units.py` no longer holds the lot's presentation for a review
promotion; its six direct records stay review-bound. The publication catalog lets a reviewed B change
only the records it promotes, the presentations still held for review, and the generated inventory,
bundle and record manifest, so the flash review lands in a change of its own. `scripts/publication_catalog.py` still requires the lot's generators to be
identical in candidate A and reviewed B, because the manifest is published.

## 2. *Chromie Squiggle #6529*: the official still shows

Lot `6529NM.2026.006`'s manifest lists the WebP copies of the official Art Blocks still, 640, 1,280
and 2,400 pixels wide (media reference `6529NM-MED-0070`), and nothing else. Its delivery status was
pending review, so the work page showed the live generator without the still. The manifest now says
`approved_for_contextual_museum_display` under `6529NM.2026.006.DISPLAY-01`, with
`record_status: constructed` and no review; the copies wait on no other check.
`scripts/generate_chromie_squiggle_6529_media.py` builds and checks that state, and
`accession_publication_units.py` no longer holds the presentation for a review promotion. The lot's
six direct records stay review-bound.

The manifest says nothing about the live view. The live generator is the `generator_uri` of the
object record and of the accession statement's preservation manifest, and the media reference
`6529NM-MED-0071`. None of them changed.

## 3. Lot .001 and the vote of 5 June 2026: a builder change

The Network's vote of 5 June 2026, `6529NM-GOV-1052156` ("Preapproval of gifts from Art Blocks
collections", `records/governance/6529NM-GOV-1052156-ADOPTION.json`), brought Art Blocks collections
within the Collection's scope. Lot `.001`'s gift acceptance names it first in its `governing_basis`,
and the acquisition `6529NM-CA-2026-001` cites it. The builder gives the vote no acquisition in its
`about`, so the site does not count lot `.001`'s gift as voted.

The release builder (`build_r4.py`, method `wave_decision`) makes a decision's `about` from three
sources:

1. `primary`: the Wave drop's address, the record's `source.uri`.
2. `acquisition` or `program`: each entry of `gov_about` for the decision. `plan_decision_links` fills
   it from the gift and acquisition authorizations whose `governing_basis` names the decision (as the
   lot's curated acquisition), from curated acquisitions and acquisition programs that mention it,
   and from accession programs. Decisions of kind `governance` or `policy_adoption` skip this source.
3. `adopts`: each policy text the decision adopts.

`gov_kind` gives this vote the kind `governance`, because `records/collections/approved-collections.json`
names it. Its `gov_about` entry already holds `6529NM-CA-2026-001`, from lot `.001`'s gift acceptance,
and the builder drops it. No line of the builder writes the role `authority`. No change to the
Museum's records can make it write that entry, so the vote record is unchanged here.

The builder change: in `wave_decision`, after the loop over `gov_about`, add

```python
if kind == "governance":
    for ref in self.gov_about.get(lid, []):
        if self.entities.get(ref, {}).get("entity_type") == "CURATED_ACQUISITION":
            about.append({"role": "authority", "ref": sref(ref)})
```

Read against `22773dd4`, and not yet run, it adds one entry to `6529NM-GOV-1052156`: role
`authority`, reference `6529NM-CA-2026-001`. It changes no other decision: of the six decisions the
approved-collections register names, no other is cited by an authorization or a curated acquisition.
The vote's text, kind, outcome and `decision_status` stay as they are; the new version changes only
`about`.

## Open

- The independent flash review of the *MAX PAIN* animation, recorded by
  `generate_max_pain_media.py --promote-reviewed` in its own change.
- The builder change in section 3, then a new version of `6529NM-GOV-1052156` in the next release.
- Independent review of lots `.004` and `.006`'s records.
