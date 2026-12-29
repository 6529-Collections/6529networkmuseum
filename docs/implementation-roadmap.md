# Repository implementation roadmap

Record ID: `6529NM-OPS-001`
Status: active working plan
Last updated: 2026-08-01 UTC

This roadmap is the durable handoff for the build. A new constructor or reviewer should be able to resume work from this file and `INDEX.md` without relying on chat history.

## Fixed institutional facts

- The repository is the transitional public system of record before governed records are committed to decentralized storage and an on-chain registry.
- The first Casey Reas group has been donated. Its seven object records and accession dossier must therefore document an actual donation, while individual accession gates remain evidence-based.
- Keys and Gates has completed selection but the selected works have not been minted. The minting architecture remains a controlled decision between a dedicated 6529Stream instance and a subcollection on the main Stream deployment.
- A Keys and Gates `WINNER` is not evidence of minting, transfer, acquisition, accession, cataloguing, preservation completion, or display readiness.
- Externally minted works are never reminted or wrapped merely to enter the Museum record. Their existing token identity is cited by a registry record.
- OpenSea rarity metrics are prohibited as Museum evidence. If a generative collection requires trait analysis, the Museum publishes the input snapshot, exact NextGen-compatible algorithm, configuration, software version, output, and hash.

## Publication sequence

| Phase | Pull request scope | Completion gate |
|---|---|---|
| 1 | Mission, policies, governance decision ledger, and approved donation collections | Every policy effect traces to a Wave proposal or founding source; non-adopted proposals remain visibly non-adopted |
| 2 | Keys and Gates program and sixteen selected-work records | Every work remains `selected_unminted` unless later primary evidence proves otherwise; mint architecture decision is unresolved |
| 3 | Accession and donation operating standards, templates, schemas, constructor/reviewer controls, validation, and CI | Invalid status transitions, broken identifiers, role conflicts, and non-deterministic manifests fail CI |
| 4 | Casey Reas accession lot `6529NM.2026.001` | Donation, token identity, custody, provenance, rights, technical dependencies, condition, preservation, and interpretation are recorded with explicit evidence grades |
| 4A | Museum-native data architecture and public education | Eleven standards have pinned authorities and versions, public explanations, machine constraints, Casey implementation states, and tests; Stream remains a later interoperability mapping |
| 5 | Transparent generative trait analysis | NextGen compatibility is demonstrated by conformance fixtures; every result is reproducible and explicitly not an aesthetic judgment |
| 6 | On-chain migration specification | Implementable interface, canonical payload rules, authority model, correction semantics, privacy boundary, deployment gates, and Stream bilateral compatibility are complete |
| 7 | Independent review and release | Curatorial, registrar, technical, provenance, rights, security, and governance checks pass; releases are deterministically manifested |

## Constructor and reviewer rule

No governed record is complete solely because one person or agent authored it.

- A **constructor** assembles the record and its evidence packet.
- A **reviewer** independently checks scope, sources, state claims, internal consistency, and required gates.
- A constructor may not be the sole reviewer of the same record revision.
- Review is recorded against an immutable revision hash, not just a mutable filename.
- Factual corrections use an amendment or supersession record. They do not erase the earlier assertion from the evidence trail.

CI enforces structural separation. Governance determines who is authorized to fill each role; repository tooling does not grant institutional authority.

## Controlled unresolved decisions

| Decision | Current state | Required evidence/authority |
|---|---|---|
| Keys and Gates mint topology | `undecided` | Compare dedicated Stream instance with main-Stream subcollection; record governance/deployment authority |
| Keys and Gates token identifiers | `not_assigned` | Successful mint receipts and contract event verification |
| On-chain registry deployment | `not_deployed` | Reviewed specification, implementation, tests, audit, governance approval, and deployment record |
| Public versus restricted Casey donor instruments | `partition_required` | Publish safe summaries and cryptographic references only; keep private instruments outside this repository |

## Resume procedure

1. Read `INDEX.md`, this roadmap, and the most recent entry in `notes/wip/orchestration-ledger.md`.
2. Check the active branch and open pull requests before editing.
3. Reverify live claims with primary sources; record observation times.
4. Work on the earliest incomplete phase whose prerequisites are met.
5. Save research to `notes/research/` or `notes/wip/` before it can be lost to task compaction.
6. Update the index, run validation, obtain independent review, and publish through a pull request.

## 2026-08-01 — PR #2 remediation checkpoint

The V1 on-chain migration specification remains a non-deployment working
standard. Its current remediation completes the full-width
`MUSEUM_BATCH_VECTOR_V1` ID and dependent commitment, strict executable URI
grammar vectors, an offline HTTPS expiry/renewal/history lifecycle check, and
a detached content-addressed TargetRelease signature-bundle fixture with
schema, retrieval reference, and public-key recovery validation. The branch
contains `origin/main` at `9700e842d0c991280b476cc67849d966221a742a` through
merge commit `4329953d66360037122691023b1d0d4da42e9ecd`.

Required next gates are the complete local validation/manifest suite, exact
head CI, independent protocol/security review, governance approval, a real
release-evidence retrieval rehearsal, and a separately reviewed implementation
and audit. No test URI, fixture signer, signature, TargetRelease, or vector
authorizes deployment, admission, custody, accession, or a network write.

## 2026-08-01 — PR #2 post-PR #15 integration checkpoint

PR #15 merged as `bf70ba3fd888d2d1b8add90fe56e913102f8aa68`, preserving the
Casey acquisition construction commit while adding the reachable public
`published_source_commit` `9700e842d0c991280b476cc67849d966221a742a` for
fresh-clone verification. PR #2 merges that new mainline before exact-head
review. Because its governed control-plane test is one of the Casey package's
closed external inventory inputs, the package manifest and its pointer are
regenerated without changing raw observations, snapshots, descriptor results,
or accession/curatorial status.

This integration does not alter the V1 boundary: the Museum wrapper/registry,
TargetRelease signature bundle, URI lifecycle, batch vectors, and Stream
bilateral ontology requirements remain design and conformance material only.
They are not a deployed contract, published TargetRelease, migration, Stream
owner-record write, accession assertion, or network-write authorization.

## 2026-08-01 — historical offline conformance-checker checkpoint (superseded)

The design now has an offline checker for the active one-record release vector
and canonical ABI/authorization transcript, and it explicitly binds state-only
HTTPS reconstruction to the stored assertion row rather than a mutable current
pointer. The checker is test-only and does not query a network, admit a target,
deploy a contract, migrate data, or create accession authority.

At this historical checkpoint the candidate remained draft and unpushed while
independent protocol review resolved two potential design contradictions:
whether the mandated
worst-case batch benchmark corpus is rejected by the pre-write gas formula,
and whether the shared immutable-target opcode policy forbids storage/calls a
usable authority provider or successor registry needs. Resolve those claims
from exact review evidence before final validation or publication. The
consolidated remediation below supersedes this status.

## 2026-08-01 - PR #2 consolidated protocol remediation

The confirmed batch contradiction is closed in the design: the explicit
eligibility formula accepts the 64-record/262,144-byte worst corpus at
base `requiredGas` `12,124,304`; adding the `50,000` caller reserve equals
`12,174,304`, under the `13,000,000` caller gate. The separate measured
deployment threshold remains `9,000,000`, or `9,050,000` with that reserve.
This is a testable eligibility envelope, not a measured-gas claim.

Canonicalizer purity is now a separate policy from target non-upgradeability.
The target policy permits state and declared bounded static dependencies for a
stateful successor or immutable authority provider, while a separately bound
direct governance-executor account (for example, the Museum Safe) remains
outside the TargetRelease/dependency runtime policy; the policy still rejects proxy,
delegatecall/callcode, creation, self-destruct, and recognized upgrade paths.
Target-release evidence binds the exact address, policy document hash,
dependency commitment, source/build evidence, and an acyclic globally unique
release ID. The complete synthetic fixture and its detached bundle are
schema-valid but expressly non-deployment material. V1 designates a successor;
record import is intentionally deferred to a required V2 interface revision.

Head `8a2e26a` was subsequently pushed and PR #2 marked ready for exact-head
review. Later exact-head review identified three final control improvements:
one canonical `NONE` content commitment, a measurable per-URI assertion
capacity gate, and executable binding of gas-corpus constants/formula to the
specification. A subsequent independent review also required provider-
independent emergency freeze/successor authorization, atomic authority/executor
cross-binding refresh in both rotation directions, a genuinely exact-threshold
2-of-3 release bundle, right-aligned SHA-1 tree-OID encoding, and removal of a
forbidden executor-grant reference. Those controls are part of the current
remediation and require fresh exact-head CI/reviewer disposition after
regeneration. Nothing in these
vectors, fixtures, policies, or tests is deployment, accession, custody, or
network-write evidence.

## 2026-08-02 - Stream owner-record evidence correction

The pinned Stream design document publishes a draft owner-record ABI and
EIP-712 signature envelope; the pinned source tree does not contain the
corresponding implementation or deployment and does not establish the stored
record-hash/readback behavior. The Museum V1 design now reproduces the five
draft selectors, two typehashes, and a synthetic signing vector while keeping
the deployment-convergence gate closed. Source-backed implementation,
deployed-runtime verification, exact stored-hash semantics, read surfaces,
nonce tests, and direct/relayed write-read rehearsals remain prerequisites.

The owner-record conformance vector additionally derives its token subject from
the pinned `STREAM_SUBJECT_TOKEN_V1`, chain ID, synthetic Stream Core, and token
ID. A free-form subject is invalid even when the ABI and EIP-712 digest are
otherwise internally coherent.

Later exact-head review closed the Museum mirror side as well. Interface
admission now binds exact Stream Core and adapter addresses, both runtime code
hashes, and the owner-record hash domain/vector. Link creation accepts only a
Museum subject, token ID, and expected-hash guard; it reads back the adapter's
core, collection, derived subject, owner-record hash, domain, and vector and
independently reads the Core's token-collection identity under bounded
exact-length calls. It also requires the Museum subject to be the registered
CAIP-19 identity for the exact chain/Core/token tuple. A retained offline
checker rejects swapped Museum subjects and nonzero collection substitutions
as well as each other substituted value. This remains a conformance design until a source-backed Stream adapter
and deployment satisfy the convergence gate.

## 2026-08-02 - Final custody, title, compliance, and schema-closure pass

The completed Casey accession now has a separate post-accession diligence
record and content-addressed evidence package. It brackets nineteen retained
JSON-RPC responses inside one stable Ethereum finalized block, verifies ENS
and all seven `ownerOf` results against the Museum address, and records all
seven token-specific `getApproved` results as the zero address. A dated OFAC
Sanctions List Service exact-address screen includes a known listed positive
control and eight no-match observations, while expressly excluding identity,
fuzzy-name, 50 Percent Rule, transaction-exposure, and legal-opinion claims.
The title review confirms the executed public institutional title instrument
for the authorized full-gift mode and explains that the unused optional
restricted-annex stub is not an uncompleted title gate.

This pass also removes stale intake-stage Casey instructions from the migration
specification, indexes and supersedes the omitted historical control-plane WIP
note, and closes the live ACCESSION_LOT and WORK_DESCRIPTION nested schemas
against undeclared fields. Focused mutation tests make those controls fail
closed. The final release commitments and exact reviewed head are recorded only
after independent review, CI, and merge; values written earlier in this roadmap
remain historical checkpoints, not release authority.

## 2026-08-04 - Casey generative-system dossier construction

The Museum now has a working generative-system analysis standard and a reusable
documentation template. The method joins exact source/seed reconstruction,
algorithmic score, time and interaction semantics, collection topology,
exact-object close reading, causal counterfactuals, and conservation. It keeps
the existing NextGen-compatible population descriptor separate from rarity,
quality, value, and curatorial significance.

The standard has been applied in constructed research to all five Casey Reas
projects represented by the seven works in accession `6529NM.2026.001`:
*CENTURY*, *Pre-Process*, *Phototaxis*, *923 EMPTY ROOMS*, and *Ex Nihilo
(Cosmos)*. A comparative study treats the image respectively as mutable
adjacency, a surface over behavior, accumulated path history, a displacement
instrument, and temporal memory. Project dossiers contain source locks,
reconstructible algorithms, formal edition topology where available,
token-specific analysis, claim registers, causal-atlas specifications, and
display/preservation requirements.

The package is not a governed accession amendment or a public-release claim.
Required next gates are independent technical replay, independent curatorial
review, source/trace retention where rights permit, rights and accessibility
review for every analytical artifact, cross-environment behavior tests, and
explicit disposition of the published open questions. No current generator
response bytes or derived images were added by this research construction.

User editorial review rejected the initial apparatus-first presentation as
unreadable for an art audience. The working standard, template, package index,
comparative study, and all five dossiers now lead with artistic proposition
and close-looking stakes. Record status, rights limitations, preservation
caveats, method vocabulary, and review controls remain intact but appear in a
research apparatus at the end. This art-first order is now a standard
requirement rather than a Casey-only copy edit.

## 2026-08-04 - Generative-system frontend experience direction

The recommended public architecture makes the project, not the acquisition,
the permanent owner of generative-system analysis. A project hub links to an
art-first **Inside the System** study; each collection object receives a compact
token-specific position and deep link; a gift page explains only why its
particular works entered together. Later acquisitions from the same project
therefore enrich one continuing study without rewriting an earlier gift.

The defining digital feature is a typed possibility-space visualizer that can
represent exhaustive lattices, finite combinatorial fields, explicitly sampled
edition fields, or dynamic state spaces. Museum-held works are an overlay on
that field, never the definition of it, and non-held outputs remain research
subjects rather than collection objects. The first recommended production
pilot is *Pre-Process* because its exact `8 × 3 × 5` topology provides a finite
and reviewable field; the three-work *CENTURY* comparison follows as the first
demonstration of a project study enriched by multiple Museum holdings.

The full route, page, responsive, accessibility, publication-model, and Casey
rollout recommendation is retained in
`notes/wip/2026-08-04-generative-system-frontend-experience.md`. This is
experience direction, not a frontend implementation or public-release claim.

## 2026-08-04 - Inside the System frontend implementation candidate

The complete five-project experience is now implemented for local review on
branch `codex/museum-inside-system`, based on `origin/main` commit
`aa77ddf836c3c83cc680054e40247f7e4a78a18d`. Every relevant project page now
opens an art-first **Inside the System** study; object pages locate their exact
accession in that study; and the Casey gift and Stories pages expose the five
projects as a continuing research series.

The implementation provides four reusable visualizer types across the five
Casey projects: the exact 120-position *Pre-Process* lattice, finite
combinatorial structure for *923 EMPTY ROOMS* and *Ex Nihilo (Cosmos)*, an
explicitly observed edition field for *CENTURY*, and a causal dynamic-state
view for *Phototaxis*. Each view has a semantic table alternative, keyboard and
reduced-motion treatment, non-color Museum markers, exact-position selection,
and shareable object-to-study links. The typed study definition belongs to the
project, so a later accession can add a held position without rewriting the
earlier gift.

Changed-file formatting, strict typecheck, lint, 23 focused tests, React Doctor
100/100, desktop browser inspection, keyboard navigation, horizontal-overflow
inspection, and the Next.js production build pass. The branch is not committed,
pushed, merged, deployed, or adopted as a governed publication. Its study data
is a source-neutral frontend research bundle; later promotion into the remote
Museum publication should use optional atomic study groups rather than adding
unavailable study files to the adapter's current all-or-nothing required path
set. The existing exact-seven Casey publication overlay must also become
acquisition-extensible before a later accession is published through it.

## 2026-08-04 - Keys and Gates media delivery design

Live inspection of `/museum/network/programs/6529NM-AP-01` and frontend remote
`main` `11c91ab0576dd69ee3bc4dec671702dbc0d0bf69` established that the selected
work files are already on CloudFront, but the frontend bypasses optimization
and sends full camera originals into small cards. The sixteen sources total
233,601,493 bytes; the first nine observed card loads alone total 148,516,331
bytes. Current outcome records correctly identify only an observed upstream
URL, with no retained binary or SHA-256.

The recommended build separates upstream submission evidence, a rights-gated
Museum-retained master, and deterministic responsive/IIIF derivatives. It uses
a private versioned S3 origin behind CloudFront OAC, immutable digest-addressed
paths, pre-generated AVIF/WebP/JPEG variants and deep-zoom tiles, a separate
`MEDIA_RESOURCE` inventory, and an atomic publication-catalog projection.
High-resolution access belongs on the outcome detail page behind explicit user
activation, file-size/rights disclosure, and reviewed public-use authority; the
grid never requests a master. The full design, rollout, budgets, and unresolved
rights/CDN/IIIF choices are retained in
`notes/wip/2026-08-04-keys-and-gates-media-delivery.md`. No infrastructure,
media, record, or frontend change is claimed by this checkpoint.

## 2026-08-04 - Inside the System comparison instrument

The frontend review candidate now implements the scalable comparison contract
proposed for any generative project: a fixed Museum accession at left and, at
right, any minted output by invocation/token ID, random or trait-filtered
minted selection, or an explicitly labeled project-specific counterfactual or
session manifestation. All five Casey projects now use distinct SVG-native
visual grammars rather than one generic chart.

Compact indexes generated from the pinned complete project snapshots support
3,299 minted works across the five projects. Deterministic suggested
comparisons expose structural neighbors, complements, and uncommon published
trait combinations without marketplace rarity. This remains a local,
uncommitted review candidate. Before public release, the project-study content
and indexes must move into optional atomic governed publication groups.

## 2026-08-04 - Inside the System release-boundary amendment

This checkpoint supersedes only the public-release gate in the preceding
**Inside the System comparison instrument** checkpoint. Version 1 may ship the
study definitions and compact indexes as a versioned frontend display package.
The canonical research evidence remains the pinned snapshots, reviewed
descriptors, and project dossiers in this repository; the frontend package is
a derived interpretive access layer, not a new accession record or source of
record.

The release package contains 3,300 indexed edition records across the five
projects, including *923 EMPTY ROOMS* invocation 0. Official artwork leads each
study. Every synthetic view is persistently labeled **Museum model**. Minted
lookup and filtering use the pinned complete snapshots, and **less often seen**
uses the reviewed NextGen-compatible edition descriptor rather than marketplace
data or an in-browser rarity calculation.

Project-owned atomic publication groups remain the target for a future remote
record profile, especially before acquisitions extend beyond the present gift.
That promotion is no longer a blocker for this derived display release. This
amendment does not claim artist approval, governance adoption, completed
accession QA, or any change to the underlying Museum records.
## 2026-08-04 — Keys and Gates media delivery

The sixteen selected submission sources were re-read from their existing public
CloudFront objects and fixity-checked before conversion. They total 233,601,493
bytes. The constructed delivery manifest now binds each source URL, SHA-256,
byte size, MIME type, oriented dimensions, colour-profile treatment, recorded
rights status, visual description, and three deterministic uncropped WebP
presentation derivatives. Forty-eight derivatives total 16,093,924 bytes and
use new source-digest and transform-version paths with one-year immutable cache
headers. Submitted high-resolution sources remain separately available.

This closes the immediate browser-delivery gap without changing program state.
All sixteen works remain `selected_unminted`; no contract, token, purchase,
title, custody, accession, preservation master, or effective CC0 claim has been
added. Independent review of the constructed media manifest and accessibility
descriptions remains open. The frontend publication, pull-request review,
staging validation, and production validation are the next release gates.

## 2026-08-05 - Inside the System production release

The five Casey project studies and the reusable held-work comparison
instrument are live in production. Frontend PR
[`#3594`](https://github.com/6529-Collections/6529seize-frontend/pull/3594)
merged the experience; exact shell-diagnostic stabilization followed in PR
[`#3602`](https://github.com/6529-Collections/6529seize-frontend/pull/3602).
Production serves revision
`a36a5a437e68d03c886471caefe0bf01afc3827c`.

The release passed three independent adversarial reviews for natural editorial
voice, museum-design quality, and collector interest. Exact staging and
production gates passed the complete selected read-only suites: 14 staging
packs and 13 production packs, with 70 institutional-practice tests and 8
Inside the System desktop/mobile tests in each environment. Production deploy
and E2E evidence are retained in GitHub Actions runs
[`30978958753`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30978958753)
and
[`30979315540`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30979315540).

Future acquisitions from a represented project extend its held-position
overlay and receive their own object reading. They do not alter the historical
Casey gift. Optional atomic remote project-study records remain the next data-
interoperability improvement; they are not required for the live derived
display package.

## 2026-08-08 — Keys and Gates accessibility and publication review

The independent corpus review is dispositioned in the WP-4 source layer. All
sixteen presentation derivatives were visually audited for construction; OUT-002
names the central performer in the white tub/boat, OUT-011 names the visible
booklet or document and records that its text is not legible at the approved
public derivative scale, and OUT-016 includes the gate warning sign and
person-like silhouette. The historical amendments retain the prior reviewed
assertions, while the current accessibility JSON and typed media manifest use
`constructed_visual_description_pending_independent_review` until a fresh
independent reviewer approves the final sixteen descriptions. OUT-008 now
describes the ordered palm plantation/residential boundary, and OUT-011 is
limited to its 640 surrogate.

The rights disposition is image-specific: OUT-004, OUT-006, OUT-010, OUT-011,
and OUT-015 distinguish editorial display of the submitted artwork from
depicted-person, dignity, document, venue, poster, and high-resolution review.
No blanket guardian/model-release rule is asserted, and every outcome retains
its recorded unverified `rights_effective_status`. The publication now carries
edition metadata, research cutoff, claim-level notes, citation, and revision
history; the public README and Work pages keep registrar/schema/integration
material out of default visitor navigation.

Focused media/corpus tests, media fixity, public link/anchor, strict UTF-8 and
rights checks pass. The branch has rebased onto canonical main
`4821ea52e4cb8e0f0915824fbc2946ec0f6313b8`, and the release manifest is being
regenerated for the post-rebase validation run. WP-1 typed entity admission
remains a later integration rebase.

## 2026-08-08 — Keys and Gates bounded follow-up disposition

The follow-up keeps the public acquisition gateway art-led and the Research
Publication comparative. All sixteen Work pages now carry the exact visitor
status line “Selected; not yet minted or accessioned; not in the permanent
Collection.” The public README and gateway link all 16 Works and 15 Artists;
each Artist links to its selected Work page(s), and each Work links back to its
Artist, Curated Acquisition, and adjacent curatorial-order routes. The sequence
is order for reading, not rank or chronology; final acquired quantity may be
fewer than sixteen.

The current media control is governed by accessibility amendment 003. It
returns constructor-only accessibility status to pending independent review,
projects one exact canonical alt string to accessibility JSON, typed manifest,
media joins, and every Work image, corrects OUT-008, and publishes OUT-011 at
640 only. The withdrawn OUT-011 1280/2400 local hashes and byte sizes remain in
the amendment for lineage. The media generator and schema now support
per-item public widths; the public source/high-resolution files remain
unexposed.

The ethics disposition is image-specific. OUT-004 follows the program term
excluding identifiable minors: its distant silhouettes carry no public identity
or age assertion, while represented consent coverage remains an acquisition
gate. OUT-006 remains an artist-described self-portrait without a blanket
model-release doctrine. OUT-010, OUT-011, and OUT-015 retain content notices,
source-size/document limits, sensitive-biography suppression, and concrete
subject, venue, and collage questions. The presentation authority boundary
does not claim effective CC0 or unrestricted reuse; CDN authorization remains
unresolved for registrar disposition.

The source audit removed stale dead citations without inventing replacements,
added the omitted EatMy.News source for Rakesh, and replaced Veerendra’s vague
search-results sentence with an explicit lack of reliable biography/identity
bridge. The selected Bangla title is represented with its exact UTF-8 source
text; no unsupported mojibake correction narrative is claimed. The historical
program sentence placing the ant inside Esc remains retained source text; the
current 640 visual projection records the ant beside/below Esc. The canonical
program Wave UUID typo was corrected and covered by a focused regression test.

## 2026-08-09 — Keys and Gates reviewed candidate status

The post-rebase candidate now has a complete deterministic release manifest,
passes the full schema and semantic validator, and passes the portable Ubuntu
and Windows publication checks. Its public graph contains the Curated
Acquisition, sixteen Works, fifteen Artists, and Research Publication
*Access, Control, and Exit*. Permanent Collection membership remains limited to
the seven accessioned Casey Reas works.

The current Keys and Gates publication presents all sixteen selected works
through 44 Museum-hosted responsive WebP derivatives under the append-only
authority `6529NM-AP-01-MEDIA-DISPLAY-2026-08-11-009`. Fourteen works have 640,
1280, and 2400 pixel presentations; OUT-004 and OUT-011 have 640 pixel
presentations only. These are contextual presentation copies, not source
originals, preservation masters, downloads, rights grants, acquisition
evidence, or Collection membership. A later edition may add authority-bound
media only through another append-only record.

The remaining release gates are exact-head bot and human review, governed merge
to canonical main, and later catalog activation through the reviewed
publication sequence. No catalog, active pointer, mint, acquisition, accession,
or new Collection membership is created by this candidate.

## 2026-08-11 — Keys and Gates visual-review closure

An independent reviewer compared all sixteen 640-pixel presentation copies with
the accessibility and media records. Four descriptions were corrected for
objective wording or visible text; all sixteen then passed. The current state is
`constructed_visual_description_reviewed`. Fourteen Works retain 640, 1280,
and 2400 pixel presentations; OUT-004 and OUT-011 remain 640 pixels only.

The image review is part of the Museum's accession work. Rights and technical
review are complete for the current public evidence with explicit conditions;
source originals, future token manifestations, effective CC0 instruments,
purchase, title, and custody remain independent facts. The public catalogue now
has the images, captions, artist and Work scholarship, content notes, credits,
rights labels, and exact display boundaries needed for a finished visitor
edition while the selected acquisition remains unminted and outside the
permanent Collection.

## 2026-08-09 — Casey Reas art-first media correction

The public graph correction restores one official Art Blocks still and one
sandboxed official live generator to each of the seven accessioned Casey Reas
Works. Governed IDs and order are fixed: stills `6529NM-MED-0045` through
`0051` are primary/order 1; existing generators `6529NM-MED-0010` through
`0016` are visual interactive/order 2; new relations `6529NM-REL-0212` through
`0218` bind the stills. The preservation manifest and token metadata remain
nonvisual JSON. Magnum and Keys and Gates media state is unchanged.

The still digests bind only the exact observed mutable-host PNG responses at
the amendment observation. They do not bind the live generators or future URL
responses, and no observed response is represented as a Museum preservation
master. Pre-Process `2400 × 1349` is explicitly the PNG response geometry;
its live canvas remains separately recorded as `1280 × 720` CSS pixels.

Candidate A has completed deterministic inventory, visitor-bundle, and
manifest regeneration plus local schema, semantic, replay, and complete-suite
qualification. It must now receive exact-head independent review, hosted PR
gates, and merge. A direct reviewed child B and immutable catalog activation C
must follow before frontend PR #3695 is rebound. No catalog activation is
inferred here.

## 2026-11-05 — Salgado normal accession pages

The narrow local integration follows the Magnum acquisition/work pattern and reuses the completed six-work accession. See [implementation and review record](../notes/wip/2026-11-05-salgado-normal-pages.md) for exact bases, historical source lineage, scope and pending checks. No new research or archive project is included.

### Salgado local review completion — 5 November 2026

The ordinary acquisition and six work pages are implemented and captured at three widths, with concise labels and the normal collection/artist/project links. Source, focused frontend and deterministic checks pass; the broader unrelated mutation suite remains incomplete. Specific CDN upload approval and ordinary publication integration remain outstanding. See the [dated review record](../notes/wip/2026-11-05-salgado-normal-pages.md#local-review-completed--5-november-2026).

### Salgado display delivery — 5 November 2026

Explicit approval for the eighteen approved display WebPs is recorded. All eighteen files are uploaded and verified through the existing Museum CDN. See the [activation amendment](../notes/wip/2026-11-05-salgado-normal-pages.md#display-delivery-activated--5-november-2026). Source/publication integration and website release remain pending.

5 November 2026: Salgado visitor-copy cleanup approved and staging/production requested. No deployment yet; the existing catalogue protocol requires additional metadata renewal, which automatic approval review rejected pending explicit approval. Current status: notes/wip/2026-11-05-salgado-normal-pages.md.

### Salgado lot number and open items — 29 November 2026

The lot is 6529NM.2026.005, in order of custody receipt; MAX PAIN #4188/7394 is
6529NM.2026.004. Custody was re-observed at finalized block 26521123 and the
Wave decision time (30 August 2026) read back. Title rests on the 13 September
determination and now also on the donor's deed of gift of 29 November 2026.
Open: second-person review. The eighteen display files need copying to
the `6529NM.2026.005` CDN keys before the website reads this edition. See the
[renumbering record](../notes/wip/2026-11-29-salgado-lot-renumbering.md).

## 2026-10-18 — Museum gifts, acquisition programs, and funding assets policy

A public drops-API readback at `2026-10-18T08:28:48.748Z` reported Museum Wave
proposal serial `1282091` as `WINNER`, with decision time
`2026-08-10T09:55:07.644Z`. The repository had recorded it only as a
`PARTICIPATORY` proposal from 8 August. This change adds the exact policy text
as `policies/museum-gifts-acquisition-programs-and-funding-assets.md`
(`6529NM-POL-004`), the review-pending decision record
`records/governance/6529NM-GOV-1282091.json`, and the public-safe evidence
package `evidence/waves/museum-wave-governance-2026-10-18/`. The part-content
SHA-256 matches the publication receipt. Withdrawn proposals `1281404` and
`1282040` returned HTTP 404.

The policy now governs gifts of art, acquisition programs, funding gifts,
non-approved assets, and unsolicited transfers. It amends the Donation
Acceptance Policy only where necessary, applies prospectively, and does not
reopen the Casey Reas accession. Open follow-ups: an append-only amendment to
the approved-collections register, an update to the proposed-gift Wave
standard, the decision record's independent review, and visitor publication
through reviewed B and catalog C.
The ledger is `notes/wip/2026-10-18-museum-gifts-funding-policy-adoption.md`.

## 2026-10-18 — Funding assets policy release checkpoint

An independent reviewer approved candidate A
`9dd1c3e9ae7c0d8c77071b0b109a2cdc9bb7095f` at `2026-10-18T09:39:49Z`.
Reviewed B `17bb167cc948666e527feb2ffb7287de980cbb42` and catalog C
`7f3a0af033b9fa1f82800e44cf809c6999422523` follow it on branch
`museum-funding-assets-policy`. C activates catalog
`6529NM-PUBCAT-17bb167cc948666e527feb2ffb7287de980cbb42`, which includes the
policy text. The decision record `6529NM-GOV-1282091` carries the same review
binding. Merge, frontend binding, and deployment remain open. The other
follow-ups listed in the previous entry are unchanged.

## 2026-10-18 — MAX PAIN #4188/7394, a community-funded purchase

Museum Wave proposal serial `1336667` ("Proposal: MAX PAIN by XCOPY") is
`WINNER` with decision time `2026-08-27T18:30:18.491Z`. It authorized one
original *MAX PAIN* bought with equal shares from the affirmative voters. The
organizer's acquisition wallet bought edition 4188/7394 through Seaport 1.6 on
2 September 2026 and transferred it to `networkmuseum.6529.eth` 28 minutes
later. At the owner's direction the Museum accepted the token on 18 October
2026 as object `6529NM.2026.004.01` in accession `6529NM.2026.004`, the first
purchase accession.

The repository now models purchases: `ACQUISITION_AUTHORIZATION`
(`6529NM.<year>.<seq>.AQA-<NN>`), the `institutional_purchase_title_declaration`
title instrument, purchase register lots, the proposed-acquisition family
(`6529NM-PA-<year>-<NNN>`), and a seller recorded by role, with its address
only in the lot's provenance schedule. Media schema v3 admits an animated GIF
source with first-frame WebP posters and a token-linked animation reference
whose machine-readable display constraints rest on a retained flash analysis
of all eight loop steps: poster first, no autoplay, play on request after a
flashing warning, a visible keyboard-operable stop, only the poster (no play
control) under reduced motion, only SHA-256-verified bytes, at most
`min(512px, 100%)` so that 200 percent zoom stays within 1,024 pixels, and
never enlarged or full screen. The accession publication table replaces
per-accession path literals in the inventory and catalog.

Open decisions and follow-ups: independent review of candidate A and the
reviewed B and catalog C sequence after the governance policy PR's own B and C;
the independent flash review; the organizer's and contributor's review of the
revised essay; and the organizer's answer on the 0.068496911687069084 ETH
residual. The Museum has received the funds but has not accepted them
(`notes/wip/2026-10-18-max-pain-residual-funding.md`). Also open: re-reading
the cited X posts on x.com; the upload of the three posters to the Museum
CDN; and review of `6529NM-GOV-1336667` after the catalog. The ledger is
`notes/wip/2026-10-18-max-pain-4188-accession-and-release.md`.
## 2026-11-29 — Museum Wave decisions after the 1 August register

A public drops-API readback at `2026-11-29T12:52:58.143Z` reported Museum Wave
proposal serials `1282949`, `1310268`, and `1069256` as `WINNER`. The
governance register records proposals present at its 1 August snapshot only.
This change adds the exact policy text of serial `1282949` as
`policies/temporary-exclusion-of-6529-origin-collections.md` (`6529NM-POL-005`),
the review-pending decision records `6529NM-GOV-1282949` and
`6529NM-GOV-1310268`, and the public-safe evidence package
`evidence/waves/museum-wave-governance-2026-11-29/`. Serial `1069256` remains
recorded in the register as `PARTICIPATORY` at snapshot, and Grifters by XCOPY
and the original Lost Robbies are not entered in the approved collections
register; `notes/wip/2026-11-29-museum-governance-decisions.md` records why.
Independent review and the register revision remain open.

## 2026-11-29 — Acquisition and program decisions, accession numbers, and identifier blocks

Public drops-API readbacks on 29 November reported seven acquisition and
program decisions as `WINNER`. Four come from the Museum Wave and three from
The Memes Main Stage, where a winning card can fund a Museum program or
acquisition. The governance register holds the proposals in its 1 August
Museum Wave snapshot and nothing else, so each decision is recorded as its own
review-pending `GOVERNANCE_DECISION` record, the form pull request #73 uses for
the funding-assets policy decision `6529NM-GOV-1282091`. A Main Stage decision uses the same
record type: `source.uri` names the Main Stage Wave, and `authority_effect`
states what the card commits to the Museum. The evidence comes from
`scripts/acquire_wave_governance_evidence.py`, which now takes `--wave-id` for
the Main Stage and `--multipart` for proposals written across several parts.
Neither option changes a default run.

| Record | Wave | Decision | Decision time (UTC) |
|---|---|---|---|
| `6529NM-GOV-943899` | Main Stage | Keys and Gates card (The Memes #493) funds program `6529NM-AP-01` | 2026-05-06 16:00:00 |
| `6529NM-GOV-1336667` | Museum Wave | Community purchase of one MAX PAIN by XCOPY | 2026-08-27 18:30:18 |
| `6529NM-GOV-1344468` | Museum Wave | Gift selection: Sebastião Salgado, *Amazônia*, six tokens | 2026-08-30 14:50:07 |
| `6529NM-GOV-1400081` | Main Stage | Chromie Squiggle Museum Acquisition card (The Memes #550, THE VAULT) | 2026-09-16 16:00:00 |
| `6529NM-GOV-1430698` | Main Stage | Permanent Pepe card (The Memes #551) funds original Rare Pepe acquisitions | 2026-09-18 16:00:00 |
| `6529NM-GOV-1623969` | Museum Wave | Gift selection: The Assembly Collection, 160 tokens | 2026-11-06 11:21:57 |
| `6529NM-GOV-1661405` | Museum Wave | Meme Card funded acquisition of Terraforms parcels | 2026-11-16 17:44:57 |

The evidence packages are
`evidence/waves/museum-wave-governance-2026-11-29-acquisitions/` and
`evidence/waves/main-stage-governance-2026-11-29/`.

### Accession numbers

Lot numbers follow arrival in Museum custody, as lots `.001` to `.003` did.
The owner confirmed the order on 29 November.

| Lot | Work | In custody | Decision |
|---|---|---|---|
| `6529NM.2026.004` | XCOPY, MAX PAIN #4188/7394, community purchase | 2 September 2026 | `6529NM-GOV-1336667` |
| `6529NM.2026.005` | Sebastião Salgado, *Amazônia*, six photographs, gift of punk6529 | 13 September 2026 | `6529NM-GOV-1344468` |
| `6529NM.2026.006` | Chromie Squiggle #6529, purchase funded through The Memes #550 | 19 October 2026 | `6529NM-GOV-1400081` |
| `6529NM.2026.007` | The Assembly Collection, 160 works, gift of punk6529 | 29 November 2026 | `6529NM-GOV-1623969` |

Draft #74 uses `.005` for MAX PAIN, draft #71 uses `.004` for Salgado, and
draft #75 uses `.004.01` for the Squiggle. Each lot's own pull request takes
the number above. Each lot records its own custody evidence.

### Identifier blocks

Public entity and relation identifiers are stable and do not follow lot order:
`6529NM-ACC-ENT-0004` is the Salgado lot and `6529NM-ACC-ENT-0005` is MAX PAIN.
Drafts #71 and #74 keep the identifiers they already use; none collide. Each
workstream takes new identifiers only from its block. The Assembly artist and
object batches split the Assembly blocks further.

| Prefix | `main` | MAX PAIN `.004` (#74) | Salgado `.005` (#71) | Squiggle `.006` | Programs and Terraforms | Assembly `.007` |
|---|---|---|---|---|---|---|
| `AGT`, `ART` | 0001–0023 | `ART-0025`; new from 0040–0049 | `ART-0024`; new from 0050–0059 | 0060–0079 | 0080–0099 | 0100–0199 |
| `W` | 0001–0029 | 0036; new from 0040–0049 | 0030–0035; new from 0050–0059 | 0060–0079 | 0080–0099 | 0100–0259 |
| `PRJ` | 0001–0007 | 0009; new from 0040–0049 | 0008; new from 0050–0059 | 0060–0079 | 0080–0099 | 0100–0219 |
| `ORG` | 0001–0002 | new from 0040–0049 | new from 0050–0059 | 0060–0079 | 0080–0099 | 0100–0129 |
| `RP` | 0001–0003 | new from 0040–0049 | new from 0050–0059 | 0060–0079 | 0080–0099 | 0100–0149 |
| `MED` | 0001–0053 | 0060–0061; new from 0062–0065 | 0054–0059; new from 0066–0069 | 0070–0079 | 0080–0099 | 0400–1299 |
| `REL` | 0001–0239 | 0280–0287; new from 0288–0299 | 0240–0279; new from 0300–0349 | 0400–0499 | 0500–0599 | 1000–2799 |
| `ACC-ENT` | 0001–0003 | 0005 | 0004 | 0007 | none | 0006 |
| `CA` | 2026-001–004 | 2026-006 | 2026-005 | 2026-008 | 2026-010–019 | 2026-007 |
| `CA-OBS` | 0001–0005 | 0007 | 0006 | 0008–0009 | 0010–0019 | 0020–0039 |
| `PG` | 2026-001–002 | none | 2026-003 | none | none | 2026-004 |
| `AP`, `AP-ENT` | `AP-01`; 0001–0002 | none | none | none | `AP-02` and `AP-ENT-0003` for Permanent Pepe; `AP-03` and `AP-ENT-0004` for Terraforms if it is recorded as a program | none |

Where an Assembly artist or organization already has a record on `main`, that
record is reused: Lorenzo Meloni is `ART-0021` and `AGT-0022`, and Magnum Photos is
`ORG-0002`. Keys and Gates keeps `6529NM-AP-01` and its existing identifiers.
The Assembly curatorial module also uses REL `2800–2944` (reserving up to `2999`), above every
allocated block; `notes/wip/2026-11-29-assembly-curatorial.md` lists its allocation.
The lot records, the independent review of the seven decision records, and
visitor publication remain open; the orchestration ledger tracks them.

## 2026-11-29 — Every held work is displayed

The Museum displays every work in its collection: public display derivatives,
a public page, zoom, full-screen viewing and the token's own media. The rule is
in [`RIGHTS.md`](../RIGHTS.md#display-of-the-collection) and `AGENTS.md`; the
standards, templates, rights registry readings, validators and media
generators follow it. New accession lots cite `6529NM-COLLECTION-DISPLAY-01`
in their presentation manifests and need no lot display record.

Next: give the five Magnum Works (`6529NM.2026.002`) `museum_generated_public_derivative`
media references from the lot's presentation manifest with the standard
affordances, and add zoom and full-screen viewing to the Vera Molnár still.
These change reviewed entity records and go through the publication review
flow.

## 2026-11-29 — Donor Deed of Gift for the earlier gifts

On 29 November 2026 punk6529 signed a Deed of Gift for himself and as
authorized signatory of 6529 Holdings LLC and its subsidiaries, covering lots
`6529NM.2026.001`, `.002`, `.003`, `.005` and `.007`. The signed bytes and the
signature are kept once, as `6529NM-DEED-2026-11-29-01`, in
[`evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`](../evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/manifest.json).

Lots `.001`, `.002` and `.003` were accessioned earlier on an institutional
title basis. Each now has a `TITLE_BINDING_AMENDMENT` that supersedes its
certificate's title-basis wording and adds the deed to every executed binding.
The certificates and object records are unchanged. The rule is in the
[accession standard](accession-standard.md#title-instruments-signed-after-accession).
The three amendments await independent review. The records for lots `.005`
and `.007` are to cite the same package rather than keep a second copy.
## 2026-11-29 — Catalogue model

[`docs/catalogue-model.md`](catalogue-model.md) sets the ten kinds of public thing (Decision, Policy,
Collection, Acquisition, Series, Exhibition, Work, Artist, Essay, Tool), one home for each text, the decision,
acquisition and work state tracks with their evidence, the mapping to 6529 Provenance families for release 3,
and the website's navigation, page addresses, structured data and language gate. Order: bring the record
current, publish release 3 from the mapping, rebuild the site on the ten kinds within the 6529.io release
windows, then enforce the state model in the validator.

## 2026-11-29 — Program records: Keys and Gates payment, Permanent Pepe, Terraforms

Keys and Gates (`6529NM-AP-01`): selection is complete, fifteen of the sixteen
payments are tied to the artists, and minting is pending. An append-only amendment records the funding card (The Memes #493),
the 8.128605 ETH receipt of 9 May 2026, and the sixteen 0.5 ETH payments the
Museum Safe made on 16 September 2026. Fifteen payees match the artists' 6529
profile wallets. The place 10 payee is on no artist's profile, has no ENS name
or 6529 profile, and is not named in the Wave; the Museum cannot tie it to
Minalisa and does not record *Checkpoint* as paid. The outcomes stay
`selected_unminted` until the 6529Stream mint.

Permanent Pepe (`6529NM-AP-02`) and Terraforms (`6529NM-AP-03`) are new
review-pending `ACCESSION_PROGRAM` envelope records. Permanent Pepe received
7.63893 ETH on 23 September; twenty-one Rare Pepe vaults were bought from 2 to
28 November and are held at a purchasing address, not the Museum Safe.
Terraforms is authorized by decision 1661405 with five named parcels; its
funding card has not been decided.

Open: second-person review of both new records; public entities AP-ENT-0003
and AP-ENT-0004 (reserved in the identifier blocks) for the visitor site; the
transfer of the Rare Pepe vaults to the Museum Safe; a selection authority for
each Rare Pepe card; confirmation of the Keys and Gates place 10 payee.

## 2026-11-29 - The Assembly Collection accession

Lot `6529NM.2026.007` holds 160 tokens, received, formally accepted and accessioned on 29 November 2026. Title passes
by the donor's Deed of Gift (`6529NM.2026.007.TITLE-01`), signed from the delivering address and bound to each of the
160 transfers in certificate `6529NM-ACC-2026-007`; the deed is the shared instrument `6529NM-DEED-2026-11-29-01` in
`evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`. Open gates, in order: object, technical and rights records for
each work; display derivatives for every work; independent review. The record layout and reserved IDs are in
`notes/wip/2026-11-29-assembly-collection-lot-shell.md`.

## 2026-11-29 — Assembly artist batch B01

The artist records for the B01 batch of lot `6529NM.2026.007` are constructed
review-pending in their own review scope: seven new AGENT and ARTIST pairs
(`0100` to `0106`) and seven artist-practice studies. Work records and `ARTIST_CREATES_WORK` relations come
with the object batches. The construction note is
`notes/wip/2026-11-29-assembly-artists-b01.md`.

## 2026-11-29 — Assembly artist batch B04

The artist records for the B04 batch of lot `6529NM.2026.007` are constructed
review-pending: six new AGENT and ARTIST pairs (`0130` to `0133`, `0135`,
`0136`), the amendment of Lorenzo Meloni's `ART-0021` and `AGT-0022`, and seven
artist-practice studies. Work records and `ARTIST_CREATES_WORK` relations come
with the object batches. The construction note is
`notes/wip/2026-11-29-assembly-artists-b04.md`.

## 2026-11-29 — Assembly artist batch B09

The artist records for the B09 batch of lot `6529NM.2026.007` are constructed
review-pending in their own review scope: seven new AGENT and ARTIST pairs
(`0180` to `0186`) and seven artist-practice studies. Work records and
`ARTIST_CREATES_WORK` relations come with the object batches. The construction
note is `notes/wip/2026-11-29-assembly-artists-b09.md`.

## 2026-11-29 — Assembly artist batch B10

Batch B10 of the Assembly Collection (`6529NM.2026.007`) adds AGENT and ARTIST
records and artist-practice studies for Robin Friend, Shane Lavalette, Chadwick
Tyler, Ahmet Sel, Eman Ali and Yener Torun (`6529NM-AGT/ART-0190` to `0196`;
`0194` unused). It settles the lot's open attributions: schedule item .010 is
Ahmet Sel, .060 is Eman Ali, .109 is Yener Torun, and .011, .012 and .017 are
Amy Woodward, recorded with batch B09. The records stay pending independent
review. Work records and creator relations follow with the object records.
Evidence and open items: `notes/wip/2026-11-29-assembly-artists-b10.md`.

## 2026-11-29 — Catalogue model

[`docs/catalogue-model.md`](catalogue-model.md) sets the ten kinds of public thing (Decision, Policy,
Collection, Acquisition, Series, Exhibition, Work, Artist, Essay, Tool), one home for each text, the decision,
acquisition and work state tracks with their evidence, the mapping to 6529 Provenance families for release 3,
and the website's navigation, page addresses, structured data and language gate. Order: bring the record
current, publish release 3 from the mapping, rebuild the site on the ten kinds within the 6529.io release
windows, then enforce the state model in the validator.
Object batch O3 (37 objects: Obscura, Dream House, The Afronauts, WHO WE ARE, Carousel Curated and Magnum Photos 75)
has its object, technical and rights records, object entries and evidence package
(`evidence/assembly-collection-objects-o3`), and 37 Works in the public graph. The three Carousel Curated slides
with unknown photographers (.083, .084, .086) are credited to a shared Unidentified photographer, `6529NM-ART-0157`.
160 transfers in certificate `6529NM-ACC-2026-007`; the verification is in `evidence/deed-of-gift-2026-11-29`, which
covers lots `.001`, `.002`, `.003`, `.005` and `.007`. Open gates, in order: object, technical and rights records for
each work; display derivatives for every work; independent review. The record layout and reserved IDs are in
`notes/wip/2026-11-29-assembly-collection-lot-shell.md`.

## 2026-11-29 - Assembly objects, batch O4

Forty works of lot `6529NM.2026.007` now have object, technical and condition, and rights records and an object
entry each: the works on the twenty-six contracts outside the platform groups, among them Alec Soth's four *Dog Days,
Bogotá* photographs, Joel Meyerowitz's two 1976 Cape Cod photographs, Robin Friend's four *Apiary* works and
Caitlin Cronenberg's *The Endings 431*. Their Works are accessioned into the Collection under
`6529NM-ACC-ENT-0006`. The condition check found the harvested copy of .096 incomplete (the source is intact), the
gateway named by every URL of .104 disabled, and the Arweave data of .107 lost. Details and open items:
`notes/wip/2026-11-29-assembly-objects-o4.md`.

## 2026-11-29 — Lost Robbies adoption and the selection decisions for lots .002 and .003

A keyless public drops-API readback completed at `2026-11-29T15:17:06.523Z`
reported three more Museum Wave proposals as `WINNER`. Each now has a
review-pending `GOVERNANCE_DECISION` record in the form of the 29 November
acquisition decisions.

| Record | Proposal | Decision time (UTC) |
|---|---|---|
| `6529NM-GOV-1069256-ADOPTION` | Original Lost Robbies, collection preapproval | 2026-08-10 03:30:07 |
| `6529NM-GOV-1276093` | *Conflict at Its Edges*, five Magnum Photos 75 photographs (candidate `6529NM-PG-2026-001`, lot `6529NM.2026.002`) | 2026-08-08 09:51:10 |
| `6529NM-GOV-1296797` | Vera Molnár and Martin Grasser, *Themes and Variations* #210 (candidate `6529NM-PG-2026-002`, lot `6529NM.2026.003`) | 2026-08-15 09:40:04 |

The governance register embeds `6529NM-GOV-1069256` as `PARTICIPATORY`, its
status at the 1 August snapshot, and a second record under that ID fails
validation as a duplicate. The adoption therefore has its own record ID. Its
`decision_id` is the register row, its `source.status` is the live `WINNER`
with the observation time, and the snapshot stays as it was observed. The
proposal-content digest equals the one the register holds. The approved
collections register still lists the original Lost Robbies under
`not_approved_at_snapshot`; amending it remains open.

Lots `.002` and `.003` held the Wave selection only as `WAVE_STATUS_OBSERVATION`
records from 8 and 23 August, with no decision time. The new records give each
selection its decision time and an authority effect. The live ratings and rater
counts equal those observations. The lot records are unchanged. The evidence
package is `evidence/waves/museum-wave-governance-2026-11-29-august-decisions/`.

Like `6529NM-GOV-1282949` and `6529NM-GOV-1310268`, the three records carry a
`title`, so a Decisions page is headed by the decision's subject. Their
`authority_effect` opens on the date and the vote, as the page text. The
6529.io frontend still reads decisions from `decisions.json` only, so it shows
the Lost Robbies row as it stood at the 1 August snapshot until that register
and the approved collections entry are amended or the site reads these records.

## 2026-11-29 — Chromie Squiggle #6529 accession (6529NM.2026.006)

Snowfro, *Chromie Squiggle #6529*, is accessioned as `6529NM.2026.006.01`, a purchase under The Memes Main
Stage decision `6529NM-GOV-1400081`. The artist proceeds of Meme Card #550 (2.513665 ETH) reached the Museum
Safe on 21 September 2026 and were sent to the coordinator's purchase wallet on 14 October; a further 0.5 ETH
reached that wallet on 16 October. The holder since the 2021 mint sent the token directly to the Museum on
19 October 2026 and was paid 3.01 ETH 70 minutes later. A Transfer census finds no other movement of the token.

`ACQUISITION_AUTHORIZATION` gains `delivery_path: seller_direct_delivery` for this case: the custody receipt
comes from the seller, the payment moves no token and may follow the receipt, and the token never passes
through the executing agent. Entities use the 29 November blocks (W/ART/PRJ-0060, MED-0070/0071,
ACC-ENT-0007, CA-2026-008, REL-0400–0407). Independent review and a rendering from on-chain sources in a second
environment remain open. The ledger is `notes/wip/2026-11-29-chromie-squiggle-6529-accession.md`.

## 2026-11-29 — Live decision times for the June decisions

The governance register records the seven June proposals as they stood at its
1 August snapshot, with their creation times on 2 June and no decision time.
A keyless public drops-API readback completed at `2026-11-29T17:57:51.849Z`
gives each one its live status. Six are `WINNER`, decided on 4 and 5 June, and
each now has a review-pending `6529NM-GOV-<serial>-ADOPTION` record effective at
its decision time. The Complaint Cards (not) by 6529 (`1052714`) is still
`PARTICIPATORY`; `6529NM-GOV-1052714-STATUS` records it as not adopted at the
observation time. Each record's `decision_id` is the register row, so the
snapshot stays unchanged, and each proposal-text digest equals the register's
`proposal_content_hash`.

| Record | Decision time (UTC) |
|---|---|
| `6529NM-GOV-1052437-ADOPTION`, original CryptoPunks | 2026-06-04 11:50:19 |
| `6529NM-GOV-1052401-ADOPTION`, original Rare Pepes | 2026-06-04 15:44:15 |
| `6529NM-GOV-1052148-ADOPTION`, Autoglyphs | 2026-06-05 02:10:15 |
| `6529NM-GOV-1052604-ADOPTION`, General NFT Collecting Scope | 2026-06-05 02:46:14 |
| `6529NM-GOV-1052812-ADOPTION`, Donation Acceptance Policy | 2026-06-05 03:56:15 |
| `6529NM-GOV-1052156-ADOPTION`, Art Blocks | 2026-06-05 05:25:15 |
| `6529NM-GOV-1052714-STATUS`, The Complaint Cards (not) by 6529 | not adopted; observed 2026-11-29 17:57 |

The evidence package is
`evidence/waves/museum-wave-governance-2026-11-29-june-decisions/`. Release 3
can date the six adoptions from these records instead of the creation times.

## 2026-11-29 — Signed statements from funders and purchasing agents

The Museum asked the people who acted for the Network on *MAX PAIN* #4188 and
*Chromie Squiggle #6529* to sign short statements from the wallets that moved
the work or the money. MadaCollects signed a Statement of Gift on 29 November
2026 from `0x89900edbf6b88e99ad849ea34d6e3df969631380` (madacollects.eth), the
address that sent the 0.5 ETH to the Squiggle purchase wallet in transaction
`0x4deea1ed758fb4f81b534d06d4962bbcd6625b634823388f1ff2a7464193b409`, block
26,207,180. The signed bytes, the signature and the transaction, receipt and
block are kept in
[`evidence/signed-statements/madacollects-statement-of-gift-2026-11-29/`](../evidence/signed-statements/madacollects-statement-of-gift-2026-11-29/manifest.json).

Lot `.006` gains a `SIGNED_STATEMENT_AMENDMENT` that supersedes the funding
statement of `6529NM.2026.006.AQA-01`, which recorded no paying address. The
purchase essay credits MadaCollects as donor of the 0.5 ETH and the chronology
gives the transaction and the signed text. The rule is in the
[accession standard](accession-standard.md#statements-signed-by-funders-after-accession).
The amendment awaits independent review.

Open: Shelby answered the request for lot `.004` with a link to Etherscan
signature 343926. Etherscan answered a plain request with a browser check and
the Museum Wave holds only the link, so the exact text and signature were not
read and nothing is recorded for Shelby. RegularDad has not signed the
statement for lot `.006`.

## 2026-11-29 — Shelby's statement as purchasing agent (6529NM.2026.004)

Shelby signed the Statement of Purchasing Agent for *MAX PAIN* #4188/7394 on
29 November 2026 from `0xe84576bd68882e037d8e4df484ad9a15e2b855bc`, the
acquisition wallet that `6529NM.2026.004.AQA-01` names as executing agent. The
owner cleared Etherscan's browser check for signature 343926 in his own
browser, the page's fields were read there, and the 842-byte text recovers the
signer. The signed bytes and signature are kept in
[`evidence/signed-statements/shelby-purchasing-agent-statement-2026-11-29/`](../evidence/signed-statements/shelby-purchasing-agent-statement-2026-11-29/manifest.json).

Lot `.004` gains a `SIGNED_STATEMENT_AMENDMENT` of kind
`purchasing_agent_statement`. It supersedes the authorization's statement about
the executing agent and binds the three transactions the statement names to
the events already recorded: the purchase and the custody receipt in the
authorization and the residual transfer in the custody summary. The statement's
"0.0685 ETH" is recorded beside the exact 68,496,911,687,069,084 wei. The
deed's `TITLE_BINDING_AMENDMENT` was not used: it records a donor's deed that
is added to the title binding, and Shelby's statement is the executing agent's
account of the purchase. The title binding stays as recorded. The rule is in
the [accession standard](accession-standard.md#statements-signed-by-purchasing-agents-after-accession).
The amendment awaits independent review. RegularDad has not signed the
statement for lot `.006`.

## 2026-12-03: Record corrections for release 4

Four corrections to records that release 3 published
([note](../notes/wip/2026-12-03-release-4-record-corrections.md)):

- The seven `AGENT_PLAYS_ROLE` relations that named Foundation as `platform`
  on works it only issued (`6529NM-REL-2937` to `2943`) are retired with
  tombstones that keep their payload and content hashes. Each Work names
  Foundation in its medium and mint fact.
- Lot `.001` gains `6529NM.2026.001.FIELD-AMD-01`, a
  `FIELD_CORRECTION_AMENDMENT`: in ten places the `sha256` beside the
  published release manifest gave its canonical-body hash. The current view
  gives the file's byte hash and keeps the body hash as `manifest_sha256`. The
  reviewed records are unchanged. The rule is in the
  [accession standard](accession-standard.md#fields-corrected-after-accession).
- The rights registry assigns a term to every rights record: In Copyright,
  `http://rightsstatements.org/vocab/InC/1.0/`, for the 171 works in copyright
  with no public licence, and CC0 1.0 for *MAX PAIN*. Its RightsStatements.org
  URIs now use the http form.
- `MED-1160`, the W-0179 video, cites the token metadata's own `image_hash`,
  `ipfs://QmS51RB8myoXbPjUfhLyXBqmitWphs3Ne6bPfQ7kNQR2No`, instead of the
  Nifty Gateway CDN address; size and SHA-256 are unchanged. 6529's IPFS node
  refused the file itself with HTTP 413, and raising that limit is separate
  operations work.

The amendment and the assignments await independent review.

## 2026-12-04: Keys and Gates CC0 in effect

The artist of each of the sixteen Keys and Gates photographs declared CC0 on
the terms of the call. The 6529 Network selected the photographs in the vote
that closed on 9 July 2026, and the Museum Safe paid for them on 16 September
2026; selection and payment met the condition of the call. Sixteen rights records, `6529NM-AP-01.RIGHTS.001` to `.016`, record
CC0 1.0 for the Works `6529NM-W-0008` to `0023`, each effective at the payment
transaction for its place, and the rights registry assigns each one CC0. The
[CC0 amendment](../records/programs/6529NM-AP-01/public/cc0-effectiveness-amendment-2026-12-04.md)
supersedes the program and outcome records' CC0 statements without changing
them and quotes the earlier wording of each corrected page. The rights records
await independent review.

## 2026-12-04: CC0 record for the Conflict at Its Edges cover

`6529NM-MED-0004`, the Museum's cover for the *Conflict at Its Edges* Wave
proposal, gains the rights record `6529NM-PG-2026-001.RIGHTS.01`: CC0 1.0. The
Wave drop that published the cover with the label CC0-1.0 was made on
6 August 2026 at 13:19:28 UTC, and the record takes effect then. The rights registry assigns it CC0. The
record awaits independent review.

## 2026-12-04: Keys and Gates place 10 paid

The [payment amendment](../records/programs/6529NM-AP-01/public/place-10-payment-amendment-2026-12-04.md)
records all sixteen Keys and Gates places as paid on 16 September 2026, 8 ETH
in all. Place 10, *Checkpoint*, was paid by the 0.5 ETH transfer in transaction
C to an address the Museum cannot tie to a wallet on Minalisa's profile. The
funding record of 29 November 2026 and its evidence summary keep their wording
and wallet checks; the amendment states the current view and quotes the
earlier wording of each corrected page. The acquisition `6529NM-CA-2026-002`
records the payment as verified. The amendment awaits independent review.

## 2026-12-05: RegularDad's statement as purchasing agent (6529NM.2026.006)

RegularDad signed the Statement of Purchasing Agent for Chromie Squiggle #6529
from `0x7b5af6790381f932abae790e8b0d0ff50e287f8e` (regulardad.eth), a wallet his
6529 profile lists, and posted the Etherscan link in the Museum Wave on
5 December 2026. The 899 signed bytes are the text the Museum posted for him on
4 December and recover the signer. The text names
`0x4616575b0fb13c2ea80b24d9236b9031fd8af8c2` as the wallet that received the
card proceeds and paid the seller; that wallet is not on his profile. His
signature of 29 November over the earlier text was not used: that text said
he paid "from this address" and was signed from the profile wallet. The signed
bytes and signature are kept in
[`evidence/signed-statements/regulardad-purchasing-agent-statement-2026-12-05/`](../evidence/signed-statements/regulardad-purchasing-agent-statement-2026-12-05/manifest.json).

Lot `.006` gains `6529NM.2026.006.STMT-AMD-02`, a `SIGNED_STATEMENT_AMENDMENT`
of kind `purchasing_agent_statement`. It supersedes the authorization's
statement about the executing agent and binds the three transactions the
text names. The first is the Museum Safe's transfer of 2.513665 ETH of the
proceeds to the purchase wallet, an `agent_funding` event read from the Safe's
inner call. The others are the seller's transfer of the token to the Museum and
the payment. The seller
sent the token straight to the Museum, so that event comes from the seller and
the payment moves no token. `signer_link` records the purchase wallet the text
names and the profile reading, which keeps the profile's three wallets with the
signer among them; the validator requires both when the signer is not the
executing agent. The evidence fixes only a window for the signing, so the
statement records `signed_between` (the Museum's post of the text to
RegularDad's post of the link) and `published_on`, not `signed_on`. The rule is
in the
[accession standard](accession-standard.md#statements-signed-by-purchasing-agents-after-accession).
The title binding stays as recorded. The amendment awaits independent review.

## 2026-12-06: *MAX PAIN* and Squiggle stills on display

The *MAX PAIN* posters (lot `6529NM.2026.004`) and the official still of
*Chromie Squiggle #6529* (lot `6529NM.2026.006`) are approved for display under
each lot's display record, and their records stay review-bound. The independent
flash review now gates only the *MAX PAIN* animation, whose size limit stays
provisional until the review confirms it; the review is recorded in its own
change, outside a reviewed B. The
[note](../notes/wip/2026-12-06-max-pain-and-squiggle-stills.md) also gives the
release-builder change that would name lot `.001`'s acquisition in the `about`
of the Art Blocks vote `6529NM-GOV-1052156`.

## 2026-12-09: RAW DAO and the provenance of The Assembly Collection

RAW DAO held 130 of the 160 Assembly works before they reached Assembly. The
Museum keeps Hugo Faz's record of RAW byte for byte in
[`evidence/assembly-collection-raw-dao-record/`](../evidence/assembly-collection-raw-dao-record/README.md),
with its own check of the record against the chain and Snapshot. The
[account of the gift](../records/accessions/6529NM.2026.007/public/gift-and-acquisition.md)
gains RAW DAO's history as its version 2, an update, and each object entry's
provenance line is derived from the package by `scripts/assembly_provenance.py`.
The chain documents each unmarked step; a decision route from RAW's own posts,
which the Museum did not check, says so, and an inferred one says inferred.
`bootstrap_validate.py` now rejects a drive path in public text and evidence,
with JSON read as its decoded strings.

## 2026-12-11: The corrected record of RAW DAO and Fingerprints DAO's treasury

The record of RAW DAO was corrected on 10 December 2026, at commit `32b9f324…`,
in the places where the Museum's verification found its essay differed from the
chain or Snapshot. One sentence of its summary still gives the earlier count of
contributors. The [package](../evidence/assembly-collection-raw-dao-record/README.md)
keeps that commit byte for byte beside `843ff9b9…`, and the
[verification](../evidence/assembly-collection-raw-dao-record/verification/verification.md#the-corrected-record-of-10-december-2026)
checks each new figure against the chain and Snapshot, and the sources that tie
`0xbC49de68…` to Fingerprints DAO's treasury. The
[account of the gift](../records/accessions/6529NM.2026.007/public/gift-and-acquisition.md)
gains its version 3. It names the treasury, its 1,250,000 $RAW at RAW's
founding and its 189.23 of the 446.28 ETH paid out. It adds the chain's facts of
14 and 15 October 2021 to the open point on the 253 ETH. The object entries do not
change: the register is the same at both commits.

## 16 December 2026 • Registry publication

Prepare a single second release against the first sealed catalogue. See the [publication ledger](../notes/wip/orchestration-ledger.md#16-december-2026--combined-second-release) for its scope and remaining checks.

## 29 December 2026. Release manifest conflicts

The [merge procedure](../INDEX.md#refresh-a-conflicted-release-manifest) uses the trusted main generator when the manifest is the sole conflict. CI checks the digest before it validates records. Each new head still needs full validation.

## 29 December 2026 • Archive recovery and record verification

The adjacent practice study now covers recovery of the AB5D reader and index. The record model distinguishes review on GitHub from publication through 6529 Provenance. Check the revised essay in the next publication review.

## 29 December 2026 • Community research

The Museum checked the script for *Themes and Variations* against the archived segments and added a dated count of addresses holding Squiggles. The working notes retain contributions from SonOfLasG and maxand98 on Terraforms, Chromie Squiggle, Summer Wagner and the Mneme gift. The Terraforms acquisition still needs reconciliation. The [standalone artwork motion](../notes/wip/2026-12-29-standalone-artwork-motion.md) offers an alternative to [proposal #1782477](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=e611f2fd-ebf0-4d68-bd7e-63695d362c3c). Existing gift rules remain in force.

## 29 December 2026 • Token ranks in *923 Empty Rooms*

The [trait analysis](generative-trait-analysis.md#how-token-scores-tie) documents the rounding effect reported in #178. Both statistical fields reproduce the published scores and ranks for all 924 tokens under the pinned method. The descriptor remains unchanged.

## 29 December 2026 • HEAD response lengths

The [HTTPS fetcher](../scripts/safe_fetch.py) accepts an empty HEAD response when Content-Length gives the size of the corresponding GET, as [RFC 9110 section 8.6](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.6) specifies. The fetcher caps both declared and received sizes. The [tests](../tests/test_control_plane.py) cover issue #179.

## 29 December 2026 • Manuscript checks and context links

The [Magnum text check](../scripts/magnum/check_public_utf8.py) detects a damaged character even when the surrounding text contains valid accents or punctuation (#180). The [link check](../scripts/check_public_links.py) now preserves the spaces around punctuation when constructing GitHub heading links. Eight links across six *Keys and Gates* texts now point to the intended [context register](../records/programs/6529NM-AP-01/public/contexts/index.md) sections (#181).

## 29 December 2026 • Purchases delivered in several transactions

The [purchase guide](purchase-deliveries.md) explains how to record several deliveries against one payment (#182). Each token has its own transfer evidence. A log index can recur in a later block. The register, title bindings and provenance schedule must identify the same delivery for each object. Existing purchases retain their single receipt.
