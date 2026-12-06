# The MAX PAIN flash review, and the Squiggle page as it is

Changes for the next release on the beta.3 registry.

## The *MAX PAIN* flash review: the cap is 448 CSS pixels

An independent reviewer, not the constructor of the flash analysis, re-measured the retained GIF of *MAX PAIN*
#4188/7394 (lot `6529NM.2026.004`) under WCAG 2.2 success criterion 2.3.1. The reviewer is an AI reviewer
session, as the record model allows. It reran the retained method in `evidence/xcopy-max-pain-4188-display/`
and reproduced every retained figure byte for byte. It then modelled the image as a browser shrinks it, with four
resampling filters, and applied the test to the resampled pixels. At 1,024 pixels, the size a 512-pixel animation
reaches at 200 percent browser zoom, the stricter reading covers 25.3 to 26.2 percent of a 10-degree field: over
the 25 percent limit. At 960 pixels, the size of a 480-pixel animation at 200 percent zoom, it covers at most 24.95
percent, and 23.5 percent on the retained method. The reviewer recommended 480 CSS pixels.

The review also measured a sensitivity reading that counts transitions spanning two frame steps, a stricter
reading of WCAG's "adjacent peaks and valleys". On it, 960 pixels reaches 27.1 percent with a browser's resampling
modelled, and 896 pixels, the size of a 448-pixel animation at 200 percent zoom, stays at or below 24.9 percent on
every reading and filter. A review comment raised that reading against the 480-pixel cap. The Museum set the cap
at 448 CSS pixels, the largest tested width under the limit on every reading, and records the reviewer's 480
alongside it.

The reviewer's scripts, outputs and verdict are in `evidence/xcopy-max-pain-4188-flash-review/`, with a hash
manifest: `review.json` gives the verdict and the figures, built from the output files. The review is a
computational one under the WCAG definitions, not a certified photosensitive-epilepsy test.

`scripts/generate_max_pain_media.py` now pins 448 pixels (`min(448px, 100%)`), and the lot's display record
`6529NM.2026.004.DISPLAY-01`, the object page, the alt text and the current view say so. The display record adds
the review's figures and a dated revision. The accession certificate and statement keep the 512-pixel limit in
force when the lot was accessioned, and the display record says so. The review is recorded on the presentation
manifest with `generate_max_pain_media.py --promote-reviewed`, naming `d84a3b65`, the commit the reviewer read.
`flash-review-2026-12-06.json` is the review as the release builder publishes it: the reviewer's verdict and the
Museum's decision.

## *Chromie Squiggle #6529*: the page runs the live work first

The work page runs the live Art Blocks generator first, with full screen at the visitor's choice, and shows the
official still below it, as 6529.io does for every generator work. Two texts of lot `6529NM.2026.006` said the
opposite, and now say what the page does:

- `public/6529NM.2026.006.01.md`: the object page runs the live work first; the still sits below it.
- `public/web-presentation-authority.md` (`6529NM.2026.006.DISPLAY-01`): the opening paragraph puts the live work
  first, and the motion rule shows the live work under a reduced-motion preference too, since it moves only on a
  click and does not flash. The record names this as a work-specific exception to §7.4 of the public museum experience
  standard, which asks for a still first and for the live work to load only after the visitor activates it.
  The Museum approved the change on 6 December 2026; the lot's records are still pending independent review. A dated revision says what changed.

The lot's presentation manifest gains `items[].live_view`: the generator's address, its media reference
`6529NM-MED-0071`, and `instructions`, the text that tells a visitor how to use the live work. The schema
`accession-media-presentation-v2` allows the field, and `generate_chromie_squiggle_6529_media.py` writes and checks
it.
