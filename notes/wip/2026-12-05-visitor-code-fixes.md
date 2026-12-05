# Codes left in visitor text after release 2 (5 December 2026)

The review of 6529.io's Museum pages read from release 2 of the beta.3 registry found two kinds of
internal code that the site prints as written. Base: `main` at `4c7ea4f7`.

## Record titles

The Keys and Gates acquisition page lists its texts by title. Two titles carried outcome codes:

- `accessibility-amendment-2026-08-08-004.md`, "Keys and Gates — OUT-011 media-enforcement
  amendment", now "Keys and Gates: *Sina Beizavi in Brazil* limited to 640 pixels";
- `accessibility-amendment-2026-08-08-006.md`, "Keys and Gates — OUT-004 media-enforcement
  amendment", now "Keys and Gates: *No Key, Only Light* limited to 640 pixels".

A search of every public text's title found two more internal codes of the same kind, work-package
codes:

- `records/programs/6529NM-AP-01/public/schema-dependencies.md`, "WP-1 schema and vocabulary
  dependencies", now "Keys and Gates: record formats and vocabularies";
- `records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/sources/source-register.md`, "WP-3
  source register", now "*Conflict at Its Edges*: source register".

Only the titles change. The bodies of these four registrar records, and the registers and amendments
that cite outcome codes, keep their identifiers.

## Rights text of the Assembly works

The rights records of lot `6529NM.2026.007` printed the display rule's identifier in their prose:
"The Museum displays every work it holds (6529NM-COLLECTION-DISPLAY-01)." and four variants. Every
prose `basis` in the 160 rights records and in the rights blocks of the 108 object records that
printed it now names the rule in words, "under its display policy". The identifier stays in each grant's `evidence_ref`,
in the evidence references' labels and in the lot's presentation manifest.

- O1 (52 works), O2 (31) and O4 (40) are written by `scripts/build_assembly_objects_o1.py`,
  `build_assembly_objects_o2.py` and `assembly_objects_o4.py`; their wording changed and they
  were rerun, and each `--check` passes.
- O3 (37 works) has no builder in the repository. Its 74 object and rights records were rewritten
  with the same wording and resealed (`payload_sha256` and the envelope's content hash), after
  checking that resealing an unchanged record reproduced its committed bytes.
- The object records' digests appear in the work entities and relations, which
  `migrate_public_entities.py` regenerated.

`tests/test_visitor_text_codes.py` rejects OUT, WP and hyphenated 6529NM codes in public text
titles and in the prose bases of rights and object records.

## Date notes and the title basis of the two Bourdin works

6529.io now prints each work's creation-date evidence note ("About the date") and, where a work has
one, its title note ("About the title"). The O4 catalogue (`scripts/assembly_objects_o4_catalogue.py`)
held five date notes that named metadata fields ("Year attribute", "Year trait", "Date attribute");
they now say "the token's metadata gives the year as …" with the same facts. The object records'
`documented_fact` repeats the note and was rebuilt with it.

`6529NM-W-0194` (*Ad Campaign, 1975*) and `6529NM-W-0195` (*Guy Bourdin Archives*) are titled by
their tokens' own names, as the Guy Bourdin artist study says ("the titles the release gave them"),
while Louise Alexander Gallery's list of *Portfolio #1, 2022* titles tokens 47 and 46 "Ad Campaign,
Charles Jourdan, Spring 1975" and "Charles Jourdan, Spring Summer 1974". Each Work now carries
`profile.title_basis`, an object with `evidence_refs` in the shape of `creation_date`: the token
metadata, with a note, and the gallery's artwork page and list. The work schema
(`schemas/public-entity.schema.json`) allows the optional field. No other work gets one: no other
source in the repository says a title is the token's own name against a differing title.
