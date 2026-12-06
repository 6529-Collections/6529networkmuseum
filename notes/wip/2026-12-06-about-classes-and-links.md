# About classes and the statement's links

Changes for the next release on the beta.3 registry, from the Museum visual gate's first round on the About
and Essays pages.

## About classes

`records/publication/about-classes.json` (schema `schemas/about-classes.schema.json`) gives each of the 23
texts the Museum files under About its class. The release builder copies each into the text's document record
as `ext.6529networkmuseum.document_class`, so the About page can group them:

- `adopted_standard`: the 11 outside standards the Museum adopts, each explained in its own page under
  `docs/data-architecture/`: BagIt, C2PA, CAIP-19, CIDOC CRM, the Getty AAT and ULAN, IIIF, LIDO, OCFL,
  PREMIS, PROV-O and Spectrum. They were `museum_standard`.
- `museum_standard`: the 7 standards the Museum wrote for its own work, such as the data-architecture overview
  and the curatorial publication standard. Unchanged.
- `report`: *The Casey Reas gift in the Museum's records*, an account of how one gift was recorded. It was
  `museum_standard`. Its document kind stays `report`; a subject's kind does not change.
- `institutional_statement` (3) and `founding_note` (1): unchanged.

`tests/test_about_classes.py` checks that every path is a text in the tree, that each class is from the list,
and that every page under `docs/data-architecture/` has a class.

## The statement's links

`docs/the-museum-of-the-network.md` links each action under "Take part" to a 6529.io page: TDH, the Museum's
acquisitions page for proposing a Meme Card and for open calls, the Museum Wave for offering a work, and the
Collection. "The rights guides" link to the Essays page's guides. "Check it yourself" adds one sentence: the
Verify button on the Museum's home page re-checks every record against the chain in the reader's browser.
Every link is an absolute 6529.io address, since other readers of the registry show the same record; none
goes to GitHub. The words are unchanged.

## A plain summary for a correction

`records/publication/record-summaries.json` (schema `schemas/record-summaries.schema.json`) gives a one-line
plain summary for a record whose own text is written for the record keeper, keyed by `record_id`. The release
builder copies it into the record's registry version as `ext.6529networkmuseum.summary`. Its first entry is the
correction `6529NM.2026.001.FIELD-AMD-01`, whose text speaks of "a field named sha256": in ten places across
eight records of the lot, the hash given for the release manifest was the one the manifest states for its own
body, not the hash of the file. `tests/test_record_summaries.py` checks that each key is a record in the tree.
