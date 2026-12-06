# 6529 Network Museum accession standard

Status: working standard for repository records; not yet an adopted governance policy.

The standard is museum-rigorous, chain-native, and reproducible by a third party decades later. It must answer:

1. What exactly did the Museum accession?
2. How did it obtain legal title and on-chain control?
3. Why does the work belong in the collection?
4. How can it be authenticated, rendered, displayed, and preserved?

## Standards base

The controlling profile is [How the Museum knows and cares for
art](data-architecture.md). It assigns a distinct role to Spectrum 5.1, CIDOC
CRM 7.1.3, LIDO 1.1, PREMIS 3.0, PROV-O, Getty AAT/ULAN, IIIF Presentation 3,
C2PA 2.4, BagIt, OCFL 1.1, and CAIP-19. ICOM Object ID and time-based/software-
art conservation practice continue to inform minimum identification, behavior,
dependencies, environment, and artist intent.

6529Stream is a downstream on-chain interoperability target. Its exact envelope
and hash semantics apply when a Museum record is exported to Stream-compatible
infrastructure. Stream does not control the Museum's collections semantics,
implementation states, or local ontology extensions.

## Three linked records

### 1. Accession statement

The short, permanent institutional act: the Museum accepted identified objects from an identified source, on a date, under an authority, with stated rights, conditions, and reasons. Corrections are dated amendments, never silent rewriting.

### 2. Individual object record

The living evidentiary record for one artwork: identity, chain facts, title/custody, technical constitution, condition, rendering, preservation, display, rights, provenance, and scholarship. Every object receives its own record even when acquired in a multi-object lot.

### 3. Collection-level curatorial statement

The revisable explanation of why a group belongs together. It does not substitute for individual object records or alter the legal accession act.

## Limited gift authorization before accession completion

A Museum may record a dated **Gift Acceptance and Accession Authorization**
when it formally accepts an identified gift through an adopted collection and
donation pathway. This is a limited administrative record, not a
`STREAM_ACCESSION_V1` certificate. It must bind the exact object schedule,
receipt, donor credit, consideration, governing decisions, and a public
statement of the authority evidence and its limitations. It must also state
permanent-collection intent without implying a right to reproduce, license, or
transfer the work.

Formal gift acceptance does not alone prove legal title, execute a
`TITLE_BINDING`, complete condition or preservation work, or move an object
lifecycle state to `accessioned`. Until the executable
control-plane accession certificate is evidence-backed, the lot and its
objects remain `received_onchain` / `not_complete`; the record must name the
specific completion blockers and retain independent reviewer fields as pending.

## Purchase acquisition authorization

A purchase is recorded by an **Acquisition Authorization**
(`ACQUISITION_AUTHORIZATION`, identifier `6529NM.<year>.<sequence>.AQA-<NN>`).
It is the purchase counterpart of the gift authorization above: a dated,
Museum-local administrative record of a formally accepted purchase. The
`ACCESSION` certificate remains the completion record. The authorization binds
the exact object schedule, the governing decisions, and these purchase facts:

- **Governing basis and token selection.** The record cites the adopted Wave
  decision with its live API status and observation time, and any policy that
  governs acceptance. A Wave `WINNER` status records that the Wave adopted the
  proposal; it never selects a token. The record states separately how the
  exact token was chosen (`token_selection`): named in the authorizing
  proposal, or chosen by the executing agent within the authorization. Each
  matter the authorization leaves open, such as the exact token, a price cap,
  the treatment of excess funds, rights requirements, or failure conditions, is
  listed in `program_authorization_limitations`.
- **Executing agent.** The address that paid the seller and first received the
  token, its role, the governing record it acted under, and its retained
  interest. The agent holds the token only to deliver it to Museum custody.
  Its public role is purchasing agent; the record never credits it as a donor.
- **Seller.** The seller's role (for example `earlier_private_holder`) and
  the accession lot whose provenance schedule records the seller's address.
  The authorization itself carries no seller address. A private seller's
  address appears only in that schedule and in the retained raw chain
  evidence, and names and contact details of private sellers stay out of the
  public record.
- **Consideration.** The paid asset as a CAIP-19 asset type, the amount as a
  decimal string in the asset's smallest unit (an integer above 2^53 is not
  exact in I-JSON), and the payment transaction with its token transfer logs,
  each running from the seller (by role) to the agent. The amount is a payment
  fact. The record makes no valuation, tax, or accounting claim.
- **Funding basis.** How the purchase was funded, with the fixed statement that
  contributors hold no individual or fractional ownership interest. Chain
  balances show aggregate inflows only, so a per-contributor payment is stated
  only with its source and attribution.
- **Custody receipts.** The agent-to-Museum transfer for every object.
- **Public credit.** A purchase credit line, for example "Purchase organized by
  Shelby, with funds raised from members of the 6529 Network, 2026".
  The validator rejects gift or donation wording.

`scripts/validate.py` requires the payment and the Museum receipt to be
separate transactions, the receipt to be no earlier than the payment, every
transfer log to run from the seller to the agent, every Museum receipt to run
from the agent, the native payment value to equal the recorded amount, and the
agent's authority to resolve to a governing record. It then joins the
authorization to its accession lot's provenance schedule: for every asset the
schedule must record the purchase transfer, at the payment transaction and log,
from a seller address distinct from the agent, the zero address, and Museum
custody to the agent, followed by the Museum receipt from the agent to Museum
custody.

Title passes by an `institutional_purchase_title_declaration`: a canonical
declaration, hashed and named in the `ACCESSION` title-passage event, that the
Museum takes the executing agent's entire transferable interest in the exact
token, acquired under the governing decision. The `TITLE_BINDING` binds that
declaration to the agent-to-Museum transfer, which is also the object record's
`acquisition_transaction`. The earlier seller-to-agent transaction is
provenance; machine fields describe it as the agent's purchase. A purchase
title declaration is valid only for `acquisition_method: purchase`, and a gift
title declaration only for a donation.

Custody alone does not complete a purchase accession. The agent's custody, the
Museum's receipt, and the Wave decision are each evidence of one event. Formal
acceptance, an executed title binding, rights, condition, preservation, and
independent review remain separate gates, as they are for a gift. The accession
register records a purchase lot with `acquisition_method`, `acquisition_status`,
the authorization record, `public_credit`, a funding summary, and a
consideration summary; it carries no donation fields.

A purchase proposed to the Wave is a **proposed acquisition**
(`6529NM-PA-<year>-<NNN>`) recorded under
[`records/proposed-acquisitions/`](../records/proposed-acquisitions/README.md).
It is never filed as a proposed gift.

## Accession statement minimum

- Museum and governing-entity reference;
- stable accession number and object schedule;
- receipt, acceptance, acquisition, title-passage, custody-receipt, and
  accession events as separate dated, authority-bound, evidence-backed events;
- acquisition method: donation, purchase, bequest, exchange, or transfer;
- governing approval and collecting-policy pathway;
- canonical chain identity for every token;
- source/donor reference, prior wallet, receiving wallet, consideration if any;
- `TITLE_BINDING` between the legal instrument and one specific on-chain transfer;
- title, authority, encumbrance, sanctions, contract, and provenance diligence;
- rights, conditions, restrictions, required credit line, and curatorial-independence review;
- concise accession rationale and explicit non-claims;
- preparer, technical verifier, curator, registrar, approver, dates, version, and amendments;
- final payload checksum and duplicate archival locations.

The executable `ACCESSION` record keeps these events distinct and requires an
off-chain title instrument plus an explicit custody path. A template or
Markdown completion statement cannot satisfy the accession gate.

Token ownership, legal title, copyright, and preservation rights are separate assertions. The Museum displays every work it holds; see [Display of the collection](../RIGHTS.md#display-of-the-collection).

### Title instruments signed after accession

A title instrument signed after the certificate, such as a donor's deed of
gift, does not change the certificate. It is recorded in the lot folder as a
`TITLE_BINDING_AMENDMENT` that names the certificate in `supersedes`. The
amendment:

- restates every executed binding with its transfer, binding time and original
  instrument hash unchanged, and adds the new instrument's hash;
- quotes each title-basis statement it replaces, in the certificate and in each
  object record, beside its current wording;
- quotes earlier statements in records that the new instrument postdates,
  such as a record that no donor-signed deed existed, and keeps them as
  written;
- corrects each visitor page that the new instrument makes untrue, so that
  the page reads correctly today, and quotes the page's earlier wording;
- cites the instrument's exact bytes retained under `evidence/`.

For a signed message, validation recovers the signer from the retained bytes
and requires it to equal the address each work was transferred from.
Validation also fails if any quoted statement is changed in its record, or
if a corrected visitor page no longer carries its current wording.

### Statements signed by funders after accession

A person who sent funds toward a purchase may later sign a statement about
them, such as a statement that the funds were a gift. The statement does not
change the acquisition authorization. It is recorded in the lot folder as a
`SIGNED_STATEMENT_AMENDMENT` that names the acquisition authorization in
`supersedes`. The amendment:

- cites the statement's exact bytes, the signature, and the transaction,
  receipt and block of the payment it describes, all retained under
  `evidence/` and listed in one evidence manifest;
- quotes each statement of the acquisition authorization it replaces beside
  its current wording; a statement of gift replaces the funding statement;
- lists each visitor page corrected so that it reads true today, with the
  page's earlier wording.

Validation recovers the signer from the retained bytes and requires it to be
the address that sent the payment. The retained transaction and receipt must
show that the payment succeeded and reached the purchasing wallet the
acquisition authorization names, with the amount, block and time the amendment
records. The signed text must name that wallet and block. Validation also
fails if any quoted statement is changed in its record, or if a corrected
visitor page no longer carries its current wording.

### Statements signed by purchasing agents after accession

The executing agent of an acquisition authorization bought the work with the
funds raised, or paid a seller who sent it to the Museum. The agent may later
sign a statement of how the purchase was carried out. It is recorded as a
`SIGNED_STATEMENT_AMENDMENT` of kind `purchasing_agent_statement` that names
the acquisition authorization in `supersedes` and replaces its statement about
the executing agent. Each transaction the statement names is bound, in
`agent_events`, to the event the Museum already records for it in the
acquisition authorization or an evidence summary. It is also bound to that
event's retained transaction and receipt; no second copy is kept. A transfer
of funds to the agent that the statement names, such as the Museum Safe's
transfer of the proceeds, is bound as an `agent_funding` event with the amount
the agent received in `credited_wei`.

Validation recovers the signer from the retained bytes and requires it to be
the executing agent the acquisition authorization names, or a wallet the
agent's 6529 profile lists. In the second case `signer_link` names the
executing agent's address, which the signed text must also name. A retained
reading of the profile, listed in the statement's own evidence manifest, must
give the profile's wallets under the signatory's handle, and the signer must be
among them. Each event must match its retained transaction and receipt and the
recorded event, whose pointer must reach the event itself with every compared
field. The signed text must name each event's transaction, and every
transaction hash in the signed text must be bound by an event. The executing
agent sends every event except two. The custody receipt of a token the seller
sent to the Museum directly (`seller_direct_delivery`) runs from the seller. An
`agent_funding` event must credit `credited_wei` to the agent, as a plain
transfer or as a Safe's successful inner call with no data. The purchase and
every custody receipt of the authorization must be among the events. Each
custody receipt, and a purchase that delivers the token to the agent, must move
the recorded token by the log the authorization records. Where the statement
rounds an amount, `stated_amount` quotes it and must round from the exact
`value_wei`, or from `credited_wei` for a funding event. The certificate's
title binding is unchanged: the agent's statement confirms that the agent kept
no interest in the work.

Where the evidence fixes the day of signing, the statement records it in
`signed_on`. Where it fixes only a window, `signed_between` gives the earliest
and latest moments, such as the posting of the text to sign and the publication
of the signature. `published_on` gives the UTC day of the latest.

### Fields corrected after accession

A machine field can give the wrong value for a file that a record names, for
example the hash a manifest states for its canonical body, in a field named
`sha256` beside the manifest's address. The field is corrected by a
`FIELD_CORRECTION_AMENDMENT` in the lot folder that names the lot's accession
statement in `supersedes`. The amendment:

- names the file by its commit and path, with its byte size, the SHA-256 of
  its bytes, its IPFS address and the hash the file states for itself;
- lists each object in the lot's records that names the file, by record, path
  and JSON pointer, with the value it holds and the values that apply now;
- leaves the records it amends unchanged.

Validation fails if an amended record no longer holds the value the amendment
quotes or if a current value is not the file's. It also fails if an object in
the lot names the file with another `sha256` and is not listed. For lot `6529NM.2026.001`
the Casey validator also reads the file at its commit and recomputes its size,
SHA-256, IPFS address and canonical-body hash. An amendment in another lot is
refused until a check of that kind covers the lot.

## Individual object record minimum

### Museum and art-historical identity

- accession/object number, object name, classification, record status, curator, creator/reviewer, revision history;
- preferred artist name and authority identifiers;
- project, token title, series, date, mint/release dates, platform, edition/project size, medium;
- title, creator, creation date/range, medium/format, dimensions/duration, edition statement, and credit line suitable for the Museum profile and a later LIDO 1.1 public exchange record.

The medium describes the work, not merely its token. For example: “On-chain generative software; JavaScript; deterministic token-hash output; ERC-721 token on Ethereum.”

### Canonical chain identity

- blockchain, network, numeric chain ID, token standard;
- contract address, token ID, project/collection ID, token hash or seed where applicable;
- mint and acquisition transactions, blocks, timestamps, previous owner, custody wallet;
- last custody-verification date/block;
- CAIP-19-shaped citation and any typed record-state qualifier.

### Technical constitution

- script location/version/hash, language, dependencies and exact versions;
- generator/rendering mechanism and metadata snapshot;
- mutability and administrative controls;
- owner/artist/platform parameters;
- runtime, browser, hardware, network, audio, timing, state, and interaction requirements;
- randomness model and known rendering variance.

### Traits and description

Separate authoritative traits, derived analytical traits, and market rarity metrics. Record source, retrieval date, method, and mutability for each. Rarity is dated third-party analysis, never intrinsic identity.

Describe visual structure, palette, movement, density, space, temporal behavior, interaction, and the relationship between the live work and documentation surrogates.

### Condition and integrity

Assess token, metadata, script, dependencies, rendering, behavior, and documentation separately:

- `green`: independently retrievable and verified;
- `amber`: functional but dependent on vulnerable infrastructure;
- `red`: a material component is unavailable or behavior cannot be reproduced;
- `not_assessed`: no claim has yet been made.

Condition reports must use `STREAM_CONDITION_REPORT_V1` where applicable and include reproducible protocol state, fixity coverage, render-verification method/outcome, recovery lineage, narrative, and optional hash-committed captures.

Visual documentation that does not meet the condition-report or preservation-package standard must use the local `VISUAL_OBSERVATION` profile. Record exact source URLs from retained metadata, byte fixity and size, viewport/canvas geometry, observation-completion timing semantics, commanded minimum waits, changed/unchanged outcome, and render-environment gaps. If capture bytes are not retained, say so and explain why. Never convert a post-save file timestamp into HTTP server timing, a post-hash completion time into a frame timestamp, or a minimum commanded wait into exact elapsed duration.

### Display and preservation

Record live/static/video manifestation status, aspect/orientation/resolution, hardware, light/sound/interaction, duration, restart/network behavior, fallback, credit, and interpretation. A still is a documentation surrogate unless the artist/project authorizes it as a manifestation.

The preservation package should retain metadata, project data, seed/hash, script or retrieval path, dependencies, generated output where appropriate, reference still/video, transfer evidence, interfaces, artist/project statements, display instructions, fixity, render environment/date, and risk assessment.

PREMIS object roles distinguish source capture, source/edit/print masters, display derivatives, token metadata, scripts, IIIF/C2PA manifests, archive packages, and accessibility material. Preservation does not claim a retained copy is itself the tokenized artwork.

### Provenance, rights, and curatorial record

Keep on-chain transfer history, legal-title history, and marketplace history separate. Record rights under `STREAM_RIGHTS_V1`, including basis and an explicit grant status for reproduction, publication, exhibition, print, derivative use, and AI training. Unknown rights are recorded as `unspecified`, not omitted. These statuses describe the artist's grants and reuse by others. They do not govern the Museum's display of a work it holds.

The controlled lifecycle state `acquired` records an approved administrative acquisition decision. It never, by itself, establishes legal title; `title_binding` requires its own evidence and may remain `pending` after custody receipt and formal gift acceptance.

The curatorial section carries significance, selection rationale, collection relationships, context, bibliography, exhibition/publication history, research notes, authorship, and dates.

## Evidence classes

Every factual claim carries evidence class A, B, C, D, or E as defined in `docs/record-model.md`, plus source, observation date, and where possible a content hash. Conflicting claims coexist with attribution until a reviewed correction supersedes one.

## Public and restricted layers

Public records include object identity, chain facts, acquisition method, agreed donor credit, public transaction evidence, provenance, curatorial context, technical description, display imagery, and preservation/display summary.

Restricted registrar material includes private donor contacts, legal instruments, internal minutes, tax/appraisal material, security architecture, signer/hardware details, private storage locations, and sensitive risk analysis. Public payloads refer to restricted instruments by hash and non-sensitive custodian reference only.

## Completion gate

An accession is complete only when:

- the object is controlled by the designated Museum custody address;
- title documentation is executed and bound to the transfer;
- chain identity and transfer are independently verified;
- the work is viewed and condition-checked;
- metadata, code, dependencies, and mutability are assessed as applicable;
- display derivatives, a public page, and preservation records exist;
- rights are explicitly documented;
- object and curatorial records are complete;
- an identified reviewer who is not the constructor, a person or a named AI reviewer, has reviewed the
  record, and the record carries the reviewer's ID ([record model](record-model.md#constructor-and-reviewer)).

The register reports `acquired`, `received_onchain`, `accessioned`, `catalogued`, `technically_verified`, `preservation_complete`, and `display_ready` independently.
