# Record fixes for the Museum pages read from the beta.3 registry (4 December 2026)

A visual and language review of 6529.io's Museum pages, read from release 1 of the beta.3 Sepolia
registry `0xD21b24aE64D82685B0752db11Fe6af473999A55C` (built from `fd33769f`), found problems
that start in this repository's records or in how a release build reads them. This note says what
each one is and what this change does. Base: `main` at `fd33769f`. Release 2 of that registry is
to be built from the commit that merges this change.

## 1. Internal codes in visitor text

The pages printed record codes as prose: "Source alias: OUT-001" on the Keys and Gates work pages,
`pass_with_conditions` and "[E]" on the seven Casey Reas object pages, and program and acquisition
IDs in the Keys and Gates overview and its corpus introduction.

- The sixteen Keys and Gates work pages drop the Source alias line. Each outcome code is the place
  in the vote, which the Selection line already gives; the media link's anchor (`media-joins.md#out-001`)
  keeps the join. `tests/test_keys_gates_public_corpus.py` now keys each page by that anchor and
  checks that no visitor text (README, overview, essay, artist and work pages) carries an outcome
  code, a program or acquisition ID, "Source alias" or "WP-1".
- `curated-acquisition.md`: the Record paragraph names the program in words.
- `public/README.md`: the opening, the sources line, the list of works (now numbered by place in
  the vote) and the media paragraph name things in words.
- The Casey Reas object pages are built from `notes/wip/casey-curatorial-drafts/objects/` by
  `scripts/promote_casey_publications.py`. The drafts and the generated record section say the
  status, interpretation and condition in words; each page is version 1.7.0.
  `scripts/validate_casey_dossier.py` and `tests/test_casey_dossier_controls.py` check the new
  wording and reject the old codes.

The registers and dated amendments of Keys and Gates keep their identifiers: the institutional
record, media joins, rights and consent, sources and bibliography, context register, schema
dependencies, publication integration, and the accessibility, publication-authority, media, title,
funding and CC0 amendments. Identifiers are how those records cite each other, and the amendments
are append-only.

## 2. Rights on the Casey Reas object pages

The pages said "Retained object metadata reports CC BY-NC 4.0", while the rights records
(`6529NM.2026.001.RIGHTS.01` to `.07`) state the license, ground nine grants on it, and the rights
registry assigns `cc-by-nc-4.0`; the site's Record row says "Licensed under CC BY-NC 4.0". The
Rights line now states what each rights record states: CC BY-NC 4.0, the license in the token's Art
Blocks metadata (each retained metadata file has `license: CC BY-NC 4.0`), with copyright staying
with Casey Reas or the work's licensor (the rights record's "Casey REAS and/or the applicable
licensor"). "Rights and condition" no longer heads two lines: condition has its own line in the
Museum record section, linked to the object's condition record. The status line uses the status
word "In the Collection", and the condition line says the review passed the work with conditions,
among them the generator that the Museum has not yet kept as a self-contained package.

## 3. The founding note read as an open call

`policies/founding-and-operating-principles.md` transcribes the founding note, whose program table
says "Status: Open Call". The transcription is unchanged. The Museum's preface says the note's
program facts and the Safe's signers and 3-of-5 quorum are as the note gave them on 1 August
2026, and that the Safe itself shows its current signers and quorum. The table's lead-in says it shows the program while the call was
open, and a dated note under the table gives the state on 4 December 2026 with a link to the Keys
and Gates overview: voting closed on 9 July 2026 with sixteen photographs chosen, the Museum Safe
sent 0.5 ETH for each on 16 September 2026, and none is minted.

## 4. The six Salgado photographs had no image on the site

The six works `6529NM-W-0030` to `0035` (lot `6529NM.2026.005`) have eighteen WebP derivatives in
`media/accessions/6529NM.2026.005/`, listed in the lot's presentation manifest. Release 1 of the
beta.3 registry indexes all eighteen; two were fetched from `media.6529.io` on 4 December and
matched their recorded SHA-256. The site shows a manifest's images only when its delivery status
is an approved one, and this manifest said `prepared_for_contextual_museum_display_pending_review`.

The manifest now says `approved_for_contextual_museum_display` under the lot's active display
record `6529NM.2026.005.DISPLAY-01`, as lot `.002`'s manifest does, and keeps
`record_status: constructed` with no review. The Museum displays every work it holds
([RIGHTS.md](../../RIGHTS.md#display-of-the-collection)), so display waits on no review.
`scripts/generate_salgado_media.py` builds and checks that state, and
`scripts/accession_publication_units.py` no longer holds the lot's presentation for a review
promotion; its records stay review-bound. `scripts/publication_catalog.py` compares the
generators of every unit whose presentation manifest is published between candidate A and
reviewed B, review-bound or not, so `generate_salgado_media.py` and `salgado_public_entities.py`
stay bound.

## 5. The payment for *Checkpoint*

The funding record of 29 November 2026 did not record place 10, *Checkpoint*, as paid, because
the 0.5 ETH transfer for it in transaction C (`0xfee8e9c0…de2b`, block 25,993,478) went to
`0x8a84f739…22a2`, an address on no selected artist's 6529 profile. The CC0 amendment of
4 December takes that transfer as the payment for the place. The site read the funding record and
showed "15 payments of 0.5 ETH" and "No payment is recorded for Checkpoint".

Decided on 4 December: the payee question does not matter, and all sixteen places were paid.
`place-10-payment-amendment-2026-12-04.md` (`6529NM-AP-01-PAYMENT-PLACE-10-2026-12-04-001`) records
the current view: 8 ETH for the sixteen places, place 10 paid by the transfer in transaction C. The
funding record keeps its wording, and the evidence summary keeps its wallet checks: place 10 stays
under `outcome_places_without_profile_wallet_match` and its transfer under `unmatched_transfers`.
The amendment lists the funding record's superseded statements and quotes the earlier wording of
the corrected pages: the overview, the corpus introduction, the *Checkpoint* work page,
`docs/programs/keys-and-gates.md` and `records/programs/README.md`. `6529NM-CA-2026-002`'s payment
fact is now `verified` and cites the amendment and the evidence summary.

The release build makes a payment event from each transfer in `matched_outcomes` of the evidence
summary, so it makes fifteen. For release 2 it needs to read the amendment and make the
sixteenth from the transfer under `unmatched_transfers`.

## 6. *Guy Bourdin Archives*, 1974: no change

`6529NM-W-0195` (`.096`) keeps its title and date; the sources support both. The token metadata
read on 29 November (2,117 bytes, SHA-256 `4d5a8335…`, fetched again on 4 December with the same
digest) has `name: "Guy Bourdin Archives"` and no date, and Louise Alexander Gallery's artwork page
for token 46 uses the same title. The gallery's list for *Portfolio #1, 2022*, read again on
4 December, titles token 46 "Charles Jourdan, Spring Summer 1974". The J. Paul Getty Museum dates
its print of the photograph 1978; the label and the artist study already give both dates.

## 7. Decisions titled by their identifier: no change

The seven decisions the site lists by identifier (1052148, 1052156, 1052401, 1052437, 1052714,
1069256, 1310268) each have a `title` in `records/governance/`, for example "Preapproval of gifts
of Autoglyphs". The release build copies that title into `ext.6529networkmuseum.title` and labels
the version "Wave decision <serial>"; the site reads neither. The fix is in the build or the site.

## 8. Photograph classification and doubled years: no change

No record in this repository holds an AAT classification. The release build gives a work the term
"photographs" only when its `medium` starts with `photograph` or `Photograph; digital image (`,
which the 21 Keys and Gates and Magnum works do. None of the 160 Assembly works matches: their
photographs' media start "Colour photograph", "Black-and-white photograph", "Digital photograph",
"Photograph; JPEG" and other accurate wordings, and the six Salgado works start "Black-and-white
photograph". The medium strings are right, so the fix is in the build's rule.

The captions "Ad Campaign, 1975, 1975" come from a title that ends in a year and a separate
date. `W-0194`'s title is its token's name, "Ad Campaign, 1975", and its date is 1975. Six other
works have a year in their title: `W-0125`, `W-0126`, `W-0160` to `W-0162` and `W-0192`. The data
is right, and the fix is in the caption.

## Open

- `6529NM-W-0036`, *MAX PAIN* #4188/7394 (lot `.004`), also shows a blank panel: its manifest is
  pending the flash review of the animation's display rules, which also gates the still poster.
- Lot `.006`'s still derivatives are pending review; its work shows a live generator instead.
- The build's decision labels and photograph terms (sections 7 and 8), and the sixteenth
  payment event (section 5).
