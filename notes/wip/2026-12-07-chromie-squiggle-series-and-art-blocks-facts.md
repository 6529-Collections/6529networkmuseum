# Chromie Squiggle series essay and Art Blocks project facts (7 December 2026)

Status: active change note for branch `claude/artblocks-project-facts`.

## What this change does

- **Series essay.** `records/accessions/6529NM.2026.006/public/projects/chromie-squiggle.md`, *Chromie Squiggle: The
  Line That Opened Art Blocks*, is the series page's reading text, as CENTURY's `projects/century.md` is. It covers
  the launch, the script, the two minting phases, the two vocabularies of traits, the Squiggle as emblem, and #6529.
  The study `chromie-squiggle-project.md` stays on the acquisition page and links to the essay.
- **#6529 object entry (version 3).** The entry separates the public mint (to 16 January 2021, 9,037 minted) from
  the 963 later mints through the project's artist address (to 21 August 2024). It names the three launch
  projects and places the work among the Collection's Art Blocks works: five AB500 projects, *Ex Nihilo (Cosmos)*
  on an Art Blocks Studio contract, and *Themes and Variations* on Sotheby's Art Blocks Engine contract.
  Version 3 assumes PR #131's version 2 merges first.
- **Snowfro.** The practice page and the artist record's summary name *Genesis* (project 1) and *Construction
  Token* (project 2) beside the Squiggle on 27 November 2020. They add ICA Miami and MoMA to the public
  collections.
- **Corrections.**
  - The space bar steps through eleven greys, not twenty: in the entry, the study and the alt text.
  - The official type name is Pipe, not Slinky Pipe.
  - The type-precedence rule is now stated in note 3 of the entry and of the study.
- **Chronology.**
  - The project row and the launch row are revised, and a new 16 January 2021 pause row is added.
  - The old PR #75/#76 links are now plain words, under the rule that the Museum's site carries no GitHub links.
- **New field `platform_project`** on WORK and PROJECT_OR_SERIES profiles (schema in
  `schemas/public-entity-common.schema.json`, table in `scripts/art_blocks_project_facts.py`). It gives:
  - the platform;
  - the CAIP-10 contract and its `name()`;
  - the project id;
  - Art Blocks' own `vertical_*`, `curation_status` and `heritage_curation_status` values;
  - the `ab500` tag.

  It is set for the nine Art Blocks works and seven series, and the release builder carries it into
  `ext.6529networkmuseum.profile`. The divergence from Stream is in `docs/stream-interoperability.md`.

## Evidence

Five new evidence folders:
- `evidence/artblocks-project-facts/`: chain reads at finalized block 26,574,371 and Art Blocks GraphQL. Covers the
  launch, the pause, the 963 reserved mints, and the project facts of the nine works.
- `evidence/chromie-squiggle-series-sources/`: Art Blocks, the artist, museums and press.
- `evidence/chromie-squiggle-series-community/`: SquiggleDAO and community sources.
- `evidence/processing-foundation-history/`.

Third-party prose is kept as short excerpts only, quoted exactly, with each page's response hash.

## Dependencies

The essay rests on the Chromie Squiggle exhibition's data branch (`claude/squiggle-exhibition-data`) for four
figures:
- the sell-out times;
- the 72 launch-day addresses;
- the trait cross-check: 90,000 feature values and 37 SquiggleDAO counts;
- the token set.

The essay names that evidence in plain words. **Do not publish the essay until that branch is on main and these
figures are checked against it.**

## Reviews

- An independent fact review checked about 105 claims; its findings are applied.
- The Museum language judge passed the essay at 9 and the other texts at 8.

## Open

- An interactive explainer of #6529's hash belongs to the exhibition session, not to this change.
- The 6529.io pages that show `platform_project` come in a separate frontend change.
