# Public entity and relation ontology

Status: working Museum source standard for the public entity publication layer. This document defines the constructed, review-pending Stream-shaped projection contract; it does not itself adopt governance, acquire an artwork, mint a token, establish custody, grant rights, or create an exhibition.

## Boundary and identity

`PUBLIC_ENTITY` and `PUBLIC_RELATION` use the existing `{envelope,payload}` CollectionRecord topology. Their Museum-native schema commitments are `keccak256("PUBLIC_ENTITY_V1")` and `keccak256("PUBLIC_RELATION_V1")`. A record's `record_id` is its stable Museum identifier; the envelope subject remains the domain-separated hash of the record type and identifier. Names, artists, collections, chains, and wallets never enter stable identifiers.

The public layer is a typed projection over authoritative source records. It does not replace accession, title, custody, rights, condition, preservation, governance, program, or Wave records. A relation can explain a connection; it cannot manufacture the event or status that the source record does not establish.

Reserved Curated Acquisition identifiers are:

| ID | Label | Source boundary |
|---|---|---|
| `6529NM-CA-2026-001` | The System in Seven States | Casey seven-work accession and publication records; separate from accession `6529NM.2026.001` |
| `6529NM-CA-2026-002` | Keys and Gates | Acquisition Program `6529NM-AP-ENT-0002` (source alias `6529NM-AP-01`); selected, unminted, and not accessioned |
| `6529NM-CA-2026-003` | Conflict at Its Edges | Proposed gift `6529NM-PG-2026-001` with an append-only signed-drop API `WINNER` status observation (`is_signed:true` as reported by the API); selected by Museum Wave and undergoing accession processing, with no Collection effect until accession is complete |

The same Curated Acquisition identity advances by append-only correction. Rejection closes it as `closed_without_selection`; it is not deleted or silently rewritten.

## Closed entity profiles

Every `PUBLIC_ENTITY` has one `entity_type` and one closed `profile`. The required profile fields are deliberately substantive:

| Entity type | Required source-contract facts |
|---|---|
| `INSTITUTION` | mission, public authority, collection relation, name evidence |
| `COLLECTION` | owning institution, accession-only membership rule, admitted works |
| `AGENT` | closed `agent_kind`, authority status, name variants with source evidence, role contexts |
| `ARTIST` | authority status, practice summary, name variants with source evidence |
| `ORGANIZATION` | history, roles, authority status, name variants with source evidence |
| `WORK` | creator entity set, title, optional title basis (`title_basis`: evidence notes on where the title comes from), creation date (including explicit not-established state), medium, lifecycle status, current Museum relation, collection membership, component/manifestation references, optional platform project (`platform_project`) |
| `PROJECT_OR_SERIES` | scope, agent set, work set, ownership boundary, source records, optional platform project (`platform_project`) |
| `CURATED_ACQUISITION` | title, thesis, method, lifecycle, program relation, work set or source work set, collection effect, independent acquisition facts, collection entry (`collection_entry`) |
| `ACQUISITION_PROGRAM` | authority records, rules, program status, selected outcome records, produced acquisitions |
| `ACCESSION` | accession number, accession status, admitted works, source accession record |
| `RESEARCH_PUBLICATION` | publication type/date/version, authors, subjects, document URI |
| `MEDIA_REFERENCE` | closed media role, locator, MIME/type, dimensions where visual, subject, credit, rights state, source observation, fixity state, and UI affordance policy |
| `EXHIBITION` | reserved vocabulary only; no instance is published by this work |

`AGENT` is not an untyped catch-all. It is allowed only with a closed subtype such as `PERSON`, `COLLECTIVE`, or `PUBLISHER`; `ARTIST` and `ORGANIZATION` remain explicit profiles when those roles are asserted. A name variant is an object with value, role, source kind, and evidence references, never an unqualified string list.

An `ARTIST` record's practice evidence names the museums and public collections that hold the artist's work. Each holding is one class-D evidence reference whose source is the institution's own collection page for the artist or object, or its published acquisition announcement. The label is the line a visitor reads: the institution's name in its own published form, the city where the name does not give it, and the title of the work the source shows, as in `Centre Pompidou, Musée national d'art moderne, Paris: Process 8`. The note opens with `Public collection holding` and carries the holder's object number, the kind of page and any count, which belong to the Record layer. Each list is in alphabetical order of institution. Exhibitions, loans, sales and press do not establish a holding. `scripts/artist_public_collections.py` holds these references for artists whose records were published before 29 November 2026.

A Work minted on an Art Blocks contract, and the series it belongs to, carry `platform_project`. Its chain values are class-A evidence: the contract as a lower-case CAIP-10 account ID, such as `eip155:1:0x059edd72cd353df5106d2b9cc5ab83a52287ac3a`, the contract's `name()` as the contract returns it, and the project ID. Its `art_blocks` object is class-B evidence: Art Blocks' own fields for the project, copied unchanged from Art Blocks' GraphQL API. They are `vertical_name`, `vertical_display_name`, `vertical_category_name`, `curation_status`, `heritage_curation_status`, which is null where Art Blocks gives none, and `ab500`, true when the project carries Art Blocks' `ab500` tag. The fact has the status, `as_of` time, evidence references and notes of an independent fact. `scripts/art_blocks_project_facts.py` holds it for nine Works and seven series. Their chain values were read at finalized Ethereum block 26574371 and Art Blocks' fields on 6 December 2026; the responses are in `evidence/artblocks-project-facts/`.

A Curated Acquisition's title names what was acquired: a single work's own title, such as `Chromie Squiggle #6529`, or a group's curatorial name, such as `The Assembly Collection`. The method appears in the label and the credit line.

Every Curated Acquisition carries `collection_entry`. When the Museum holds the works, `status` is `entered`. `entered_on` is then the UTC date of the block of the last custody receipt in the lot's authorization record, the day the Museum held every work of the lot. When it holds none yet, `status` is `not_entered`, `entered_on` is null, and `decided_on` is the UTC date of the decision that selected or authorized the works. `as_of` is the exact block time or decision time, and the date is its UTC date. A held lot's evidence is its authorization record and, where it has one, its finalized custody package read from Ethereum. `scripts/acquisition_titles_and_entry_dates.py` derives the field from those records for all eight Curated Acquisitions. `entered_on` is the date for an acquisition that is In the Collection, and `decided_on`, labelled as the decision date, is the date for one that is Coming.

## Curated Acquisition lifecycle

The public lifecycle is intentionally independent from transaction and stewardship facts:

1. `proposed_in_museum_wave`
2. `selected_by_museum_wave_acquisition_review_in_progress`
3. `selected_through_acquisition_program_acquisition_pending`
4. `acquisition_complete_accession_review_in_progress`
5. `accessioned_into_permanent_collection`
6. `closed_without_selection`
7. `withdrawn`

The layer records mint, payment, title, custody, rights, technical, preservation, and display as typed independent facts with their own evidence and observation times. None is inferred from a lifecycle label, wallet custody, a transfer, a `WINNER` label, or a selected outcome. The Keys and Gates projection therefore retains `selected_through_acquisition_program_acquisition_pending`, selected outcome references, and null/unverified downstream facts. The Magnum projection preserves the earlier `PARTICIPATORY` and `WINNER` observations, then appends formal acceptance and accession `6529NM.2026.002`; its five Works enter the permanent Collection through the accession relations. The Casey projection records its completed accession boundary without claiming that software preservation is complete.

## Relations and direction

Relations are closed, directed assertions. The validator checks endpoint existence and type, allowed cardinality, required/allowed qualifiers, duplicate active assertions, self-links, and lifecycle-sensitive restrictions.

The initial relation vocabulary includes:

`INSTITUTION_HOLDS_COLLECTION`, `ARTIST_CREATES_WORK`, `AGENT_PLAYS_ROLE`, `PROJECT_CONTEXTUALIZES_WORK`, `ORGANIZATION_ORIGINATES_PROJECT`, `ORGANIZATION_PUBLISHES_PROJECT`, `ACQUISITION_PROGRAM_PRODUCES_ACQUISITION`, `CURATED_ACQUISITION_BRINGS_TOGETHER_WORK`, `PROGRAM_SELECTS_WORK`, `ACCESSION_ADMITS_WORK`, `COLLECTION_CONTAINS_WORK`, `WORK_CONSTITUTED_BY_COMPONENT`, `WORK_HAS_MANIFESTATION`, `PUBLICATION_INTERPRETS_ENTITY`, `INSTITUTION_PUBLISHES_PUBLICATION`, and `ENTITY_HAS_MEDIA`.

The reserved `EXHIBITION_PRESENTS_WORK` relation is not instantiated. It may validate only when an actual reviewed Exhibition entity exists. A rights-use class, display-ready state, image manifest, or prose mention is not an exhibition.

Relation qualifiers are closed per relation profile. Examples include ordered acquisition membership, selection status, role, accession object ID, collection membership status, and media context. A broad `qualifier` object may not introduce arbitrary graph predicates.

## Component, manifestation, and media boundaries

Work identity, component, manifestation, token-linked source media, documentation, and preservation objects remain distinct. A `component_references` or `manifestation_references` field points to an existing authoritative record or a typed public media/reference entity; it does not turn a screenshot, derivative, or metadata response into the artwork or a token.

Media is never represented by a generic `image_url`. Each `MEDIA_REFERENCE` target of an `ENTITY_HAS_MEDIA` assertion carries:

- one role: `museum_retained_preservation_object`, `museum_generated_public_derivative`, `museum_authored_public_graphic`, `token_linked_source_media`, or `historical_wave_proposal_presentation`;
- a source URI and/or repository path, MIME type, and visual dimensions when applicable;
- the Work or other public entity subject and a credit line;
- a rights statement/status independent of title and custody;
- source observation/status and evidence references;
- a fixity object only when the bytes were actually retrieved and hashed, otherwise an explicit closed `unverified_not_retrieved` status;
- an allow-list of UI affordances. Visual media that shows a work the Museum holds carries the standard set: `view`, `thumbnail`, `hero`, `alt_text`, `zoom`, `fullscreen`, `open_token_source` where the token has its own media, and `copy_citation`. A rights status never removes these; `download` is added only where the license grants reuse. The Museum displays every work it holds ([rights map](../RIGHTS.md#display-of-the-collection)).

Mutable external media is represented with `source_status: mutable_external`, an observed-at timestamp, and no fabricated permanence. The five Magnum works, accessioned as `6529NM.2026.002`, are displayed through the Museum display derivatives in the lot's presentation manifest. In the entity graph those derivatives become `museum_generated_public_derivative` media with the standard affordances at the next reviewed publication. Their Wave upload images are a separate record of what the proposal showed: `historical_wave_proposal_presentation` media with `publication_boundary: historical_wave_proposal_context`, a `wave_proposal_context` object, and explicit `publication_context_entity_ids: ["6529NM-CA-2026-003"]`. The retained signed-drop API publication observation binds all seven public parts, their exact UTF-8 source bytes and hashes, the five actual CloudFront presentation URLs, credits, rights labels, and the separate Arweave token/source locators. This is an observation of an API response reporting `is_signed:true`, not an independently verified cryptographic signature or a copyright license. A historical proposal image opens its proposal through `open_wave_proposal_context`; zoom, full-screen viewing, and the token's source belong to the Work's display derivative. `ENTITY_HAS_MEDIA` for a historical proposal image carries the same CA-003 context. Accessibility metadata can require `non_identifying_child_subject` plus a structural `identity_inference_prohibition` object; the validator also forbids identifying language in the alt text. Museum-generated derivatives retain their transform/source relationship and are not preservation masters. The Conflict at Its Edges cover is an independently authored `museum_authored_public_graphic` with `publication_boundary: public_graphic`, CC0-1.0 rights, no source-photograph derivation, and no hero affordance. A retained preservation object is not the tokenized work.

## Interoperability

The public records convert deterministically to Stream's `CollectionRecord`
shape without claiming that the Museum-native payload is already an admitted
Stream on-chain schema. `ARTIST_CREATES_WORK` has a proposed LIDO creation-actor
correspondence; `ORGANIZATION_PUBLISHES_PROJECT` carries Art Blocks'
source-documented publishing/platform context, while
`ORGANIZATION_ORIGINATES_PROJECT` is reserved for an evidenced project
originator such as Magnum Photos. A platform that issued a Work outside a
series is named in the Work's mint fact, as Nifty Gateway is for *MAX PAIN*
#4188/7394 and Foundation is for seven Assembly works. No relation names a
platform as a role-player in a Work, because an exporter reads a role on a
Work as a share in making it. `INSTITUTION_HOLDS_COLLECTION`,
acquisition/accession relations, and `ENTITY_HAS_MEDIA` have proposed LIDO
views. Media fixity, derivation, source, and preservation roles have proposed
PREMIS Object/Event/Rights mappings. The source records remain authoritative
for event detail; future PREMIS/LIDO adapters must preserve identity, evidence,
rights, and custody boundaries and prove that preservation with round-trip
fixtures.
