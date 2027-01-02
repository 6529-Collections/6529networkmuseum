# Orchestration ledger

This append-oriented log preserves work state across task compaction and agent handoff. It is operational memory, not adopted policy.

## 2027-01-02: Authority of Wave decisions

Contributor maxand98 changes the registry builder so that Wave decisions no longer take their authority from the first general reference. Eighteen of the 20 Wave decisions in mainnet release 1 carry such an authority. Their references remain. See [the correction note](2027-01-02-wave-decision-authority.md). Independent review is pending.

## 2027-01-02: Assembly metadata status

Contributor maxand98 corrects the metadata status of 31 pending Assembly work records to green, matching their condition reports, and adds a check that shared condition statuses agree. See [the correction note](2027-01-02-assembly-metadata-status.md). Quantum Art redirected the metadata of 17 of these works on 19 December 2026; the new files changed only the external link. The accession snapshots remain unchanged. Independent review is pending.

## 2027-01-01: *MAX PAIN* #4188/7394 source check

Contributor maxand98 submits a check of the public record of XCOPY, *MAX PAIN* #4188/7394 (accession `6529NM.2026.004`) against its cited sources, under `notes/wip/2027-01-01-max-pain-source-check/`, as the contributor exercise in pull request #162. No wrong statement was found. On 17 November 2026, after the research cutoff, the third-party burn contract burned edition 2740, leaving 4,846 tokens. The notes suggest a dated note on three pages. No Museum record is changed. Maintainers decide what, if anything, moves into the pages.

## 2026-12-14: Chromie Squiggle script notes and display and custody projects

Contributor maxand98 (ab5d.xyz) submits notes for the Chromie Squiggle study and series essay under `notes/wip/2026-12-14-chromie-squiggle-contribution/`: six script notes checked against the stored script and Art Blocks' features for all 10,000 tokens, SquiggleDAO's Display Station and Artist Box, a sourced chronology and a rights note. No Museum record is changed. Maintainers decide what, if anything, moves into the study or the essay; the comparison token #1739 is held by ab5d.xyz and is not offered to the Museum.

## 2026-12-18: Summer Wagner exhibitions, collections and film title

Contributor maxand98 submits notes for the Summer Wagner artist study under `notes/wip/2026-12-18-summer-wagner-contribution/`: five sourced additions (Paris Photo 2026, the Mneme Foundation gift to LACMA, Arab Bank Switzerland's *Sacred Heart* (2022), the Los Angeles solo print exhibition of 29 August 2024, and the later title *Little Lantern*) and a wording question on her degree at Biola, each tied to the study's current text, with a sourced chronology. No Museum record is changed. Maintainers decide what, if anything, moves into the study.

## 2026-12-27: *Themes and Variations* #210 archived script notes and token-hash correction

Contributor maxand98 submits `notes/wip/2026-12-27-themes-and-variations-script-notes/` documenting static and runtime verification of the 11-segment archived script (`evidence/vera-molnar-210-technical/derived/scripts/`, SHA-256 `d7799751c1017efe9de352cd73c969893fd7757fc9e58d468ebe9c2b1a9f3f42`) and surgical factual corrections to the three living accession public pages in `records/accessions/6529NM.2026.003/public/` that stated the token hash determines the output. Historical proposed-gift records in `records/proposed-gifts/6529NM-PG-2026-002/` are left untouched.

## 2026-12-27: Mneme Foundation gift to LACMA

Contributor maxand98 submits notes on the Mneme Foundation gift to LACMA announced on 30 November 2026 under `notes/wip/2026-12-27-mneme-lacma-gift-contribution/`. The announcement includes *Themes and Variations*, and the image caption on the Foundation's site names #443. It says Casey Reas is represented by works including works from his *CENTURY*, *Network* and *923 Empty Rooms* series, and names no edition numbers. The notes quote the current text of the *Themes and Variations* project page, the Vera Molnár and Martin Grasser artist studies, and the *CENTURY* and *923 EMPTY ROOMS* project essays, and suggest wording with sources. No Museum record is changed. Maintainers decide what, if anything, moves into the pages.

## 2026-12-13 — Terraforms Binary and Meadow acquisition lot contribution

Contributor SonOfLasG submits eight Terraforms parcels for consideration as one acquisition lot under program 6529NM-AP-03, with the essay, object schedule, sources and chronology, and rights note under `notes/wip/terraforms-binary-meadow-staging/`. No accession identifier or completion gate is invented. Maintainers confirm accession placement and promote through the Museum publication pipeline; the substitution of #4287 for #2740, the second Antenna-on purchase and the upgradeable renderer are flagged for the Museum to determine, and the evidence capture is available on request.

## 2026-09-27 — MAX PAIN publication contribution

Contributor reports Shelby's editorial approval and authorizes opening a PR. The approved scribe-pass essay and revised blurb/credits are submitted unchanged under `notes/wip/max-pain-4188-staging/`, with a source chronology and review handoff. No accession identifier or completion gate is invented. Maintainers must confirm accession placement and promote through the Museum publication pipeline; exact media and institutional review remain pending.

## 2026-08-01 — autonomous build opened

### Mandate

Populate the GitHub repository through reviewable pull requests with the Museum mission and governance, adopted decisions, donation and accession policy, approved donation collections, Keys and Gates program/outcomes, the actual seven-work Casey Reas donation accession, transparent NextGen-compatible generative trait analysis, documentation-as-code controls, and the contract specification that will migrate repository records on-chain.

### User-confirmed status

- Keys and Gates works have not been minted.
- Minting may use a separate 6529Stream instance or a subcollection on the main Stream contract; this is TBD.
- The Casey Reas collection has been donated and requires accession documentation.
- The future contract specification must cover migration of the governed GitHub information on-chain.

### Non-negotiable controls

- Do not infer accession from custody or transfer.
- Do not infer acquisition or minting from selection.
- Do not use OpenSea rarity metrics.
- Separate constructor and reviewer roles.
- Preserve primary evidence, observation time, uncertainty, amendments, and deterministic hashes.
- Keep sensitive donor/legal/custody material outside the public repository; publish safe summaries and hashes only.

### Active phase

Phase 1: foundation, governance, decisions, donation policy, and approved-collection register.

### Research tracks launched

Independent parallel tracks cover museum standards, Casey on-chain provenance, Casey art/technical history, NextGen rarity, Keys and Gates evidence, repository/CI architecture, governance evidence, and the external registry. Results are to be written under `notes/research/` and then reviewed before promotion.

The user clarified that Luna work must run as parallel Codex tasks rather than subagents. Seven `gpt-5.6-luna`/`xhigh` worktree tasks were therefore launched:

- Casey token verification: `019fbdd6-6e75-7043-b510-0d6e426b8c2b`
- Casey art/technical research: `019fbdd6-6e75-7043-b510-0d8f523e4493`
- Keys and Gates records: `019fbdd6-8eb7-7663-8f51-2fd0e33e9f6c`
- NextGen rarity tooling: `019fbdd6-9ac1-7e81-b331-310ad99e7c90`
- Documentation control plane: `019fbdd6-ab7a-7470-9c87-5cff139d90a8`
- On-chain migration specification: `019fbdd6-bba5-7470-b827-726e5db08bdb`
- Governance evidence review: `019fbdd6-d7a2-7680-a454-0574d2df96c5`

Terra subagents are reserved for bounded independent review and disjoint sidecar work.

### GitHub control state

- `@6529-Collections/6529seize-maintainers` was granted `maintain` access.
- Repository-wide `CODEOWNERS` and a Museum review template were added.
- Squash-only merges and automatic deletion of merged branches were configured.
- GitHub Free did not expose branch protection/rulesets while this organization repository was private; the initial 403 limitation and intended rules were recorded before visibility changed.

The repository was subsequently made public with owner authorization. Rulesets `20188741`, `20188742`, and `20188743` now enforce maintainer review semantics, no-bypass Museum CI, and Copilot review respectively. The `6529bot` GitHub App installation `140321060` covers all organization repositories; the Museum review profile passed its repository-config and limited-initial readiness validators.

Independent foundation review identified missing schemas, incomplete public-evidence admission scanning, unenforced constructor/reviewer separation, two overstated GitHub-rule claims, and an accession-conflating README heading. The working branch now contains bootstrap schemas, schema-subset validation, direct derivation of all governance facts/hashes from the authenticated proposal snapshot, raw-evidence secret admission checks, record controls, corrected GitHub wording, and a donation/accession-neutral heading. Source-derived validation also caught and corrected the Complaint Cards proposal author from `punk6529` to `blocknoob`.

The first reviewer correctly refused to bind approval because it shared the constructor task identity and found that an anonymous review object could pass. Schemas and CI now require reviewer `actor_id`, `reviewed_at`, role, approved outcome, and canonical payload SHA-256, with a hard constructor/reviewer identity inequality. Binding approval is delegated to a genuinely separate Codex task.

Separate Luna task `019fbdd6-8eb7-7663-8f51-2fd0e33e9f6c` independently approved all three payloads at 2026-08-01T15:42:12.081Z against commit `63eb40c39644559ab435b7fd8a2d75f9a6c30204`. Its payload hashes are now bound in each `record_control`; CI recomputes them and rejects self-review, anonymous review, missing immutable commit, non-approved outcome, or payload drift.

## 2026-08-01 — foundation merged and parallel build checkpoint

PR [#5](https://github.com/6529-Collections/6529networkmuseum/pull/5) merged at 2026-08-01T15:44:14Z as `82e9069f5e8666b84ed14fdc4d04ee64b39b6bc1`. It established the public repository, active GitHub rulesets, no-bypass `Museum validation`, full Museum Wave evidence snapshot, adopted donation policy, independently reviewed governance/approved-collection/Casey-receipt registers, source-derived validation, and durable review controls.

### Active pull requests

| PR | Constructor scope | Review state at checkpoint |
|---|---|---|
| [#1](https://github.com/6529-Collections/6529networkmuseum/pull/1) | Complete governance evidence note and append-only decision format | Bot review found only terminology/versioning consistency fixes; constructor updating from main |
| [#2](https://github.com/6529-Collections/6529networkmuseum/pull/2) | Implementation-grade on-chain migration contract specification | Bot review found hash/signature/inline-payload/vector ambiguities; constructor resolving before merge |
| [#3](https://github.com/6529-Collections/6529networkmuseum/pull/3) | Casey Reas art-historical and technical research | Bot review passed with three factual-consistency clarifications requested |
| [#4](https://github.com/6529-Collections/6529networkmuseum/pull/4) | Transparent NextGen-compatible trait analysis tooling | Bot review requires narrower OpenSea-metric rejection, defensive guards, deterministic boundaries, and additional tests |
| [#6](https://github.com/6529-Collections/6529networkmuseum/pull/6) | Keys and Gates program plus sixteen selected-unminted records | Updating from main; program schemas and constructor controls required by new CI |
| [#7](https://github.com/6529-Collections/6529networkmuseum/pull/7) | Full documentation-as-code control plane, manifests, schemas, tests, and CI | Updating from main while preserving required check name and foundation controls |
| [#8](https://github.com/6529-Collections/6529networkmuseum/pull/8) | Born-digital accession/donation templates and standards crosswalk | Updating from main and aligning with executable review controls |

### Next construction tracks

- The chain-verification Luna task is pivoting to the complete Casey accession dossier under `records/accessions/6529NM.2026.001/`; it must not duplicate the evidence note already on main.
- After rarity PR #4 is reviewed and merged, freeze complete project metadata snapshots and publish NextGen-compatible trait results for every generative collection represented in the Casey accession. Trait prevalence remains separate from curatorial significance.
- Keys and Gates stays `selected_unminted`. No accession or custody work begins until the Stream topology decision and actual mint evidence exist.
- Contract specification PR #2 remains non-deployed design. Implementation, audit, governance approval, and deployment are separate later gates.

### Integration order

1. Governance evidence note and standards/templates, if their rebased diffs remain independent.
2. Documentation control plane.
3. Keys and Gates records against the final schemas.
4. Reviewed rarity tooling.
5. Casey accession dossier, then full-collection trait snapshots/results.
6. Contract migration specification after all integrity and signature findings are closed.
7. Cross-disciplinary release audit and deterministic manifest.

### Known evidence anchors

- Museum Wave: `5f207393-5418-4a75-8738-e40edb44a94d`
- Keys and Gates Wave: `4ff022b3-aa17-4a0a-ba78-58f64ff1d427`
- Museum custody reference: `networkmuseum.6529.eth`
- Casey accession lot: `6529NM.2026.001`
- 6529Stream implementation pin: `5021c8060950c3fef995271e674ed4b2007fee6d`

### Next actions

1. Publish Phase 1 pull request.
2. Reconstruct all sixteen Keys and Gates records as `selected_unminted`.
3. Verify Casey token identities and transfer evidence, then build the actual accession dossier without overstating incomplete gates.
4. Implement schemas, validation, deterministic manifests, and CI.
5. Produce an implementable on-chain migration contract specification and test vectors.

### Completed research sidecars available locally

- `notes/research/museum-standards-crosswalk.md`
- `notes/research/repository-ci-architecture.md`
- `notes/research/nextgen-rarity-method.md`
- `notes/research/casey-reas-art-technical-research.md`
- `notes/research/casey-reas-onchain-evidence.md`
- `notes/research/keys-and-gates-evidence.md`

These are research inputs, not governed records. They require integration review.

## 2026-08-01 - review-bot routing checkpoint

The `6529reviewbot` source repository was audited before changing Museum review routing. Its specialist kinds are intentionally opt-in rather than part of `review all`, and `followup` is designed for commits made after initial review.

The Museum automatic baseline applies exactly `general`, `security`, `privacy-evidence`, and advisory `glm-swarm` to every pull request. `media-external` and `deploy-actions` are maintainer-requested specialists; Stream-equivalent contract review is manually dispatched through the central head-bound review job while the deployed catalog lacks `stream-contracts`. The active PR-by-PR matrix is preserved in `governance/pull-request-review-policy.md`.

Independent review rejected the first routing draft because it documented five-kind commands that the four-job delivery cap would deny, duplicated automatic synchronize-event follow-up, and assigned external-media and Stream-contract specialists to prose outside their prompt boundaries. The corrected procedure keeps the conservative four-job cap, does not repeat the automatic baseline in specialist commands, and limits each command to four or fewer specialist jobs. `media-external` is now limited to executable external ingest, and `stream-contracts` to normative contract surfaces intentionally equivalent to 6529Stream.

## 2026-08-01 - exact-head review checkpoint

Main is `9f38bd4ba5f779540eabf2dfce019cc1382561e2` at this checkpoint.

### Merged work

- PR #1 merged as `7fa982abaadbd253cb813d71e67accf089759ff2`, adding the complete governance evidence note and append-only decision format.
- PR #9 merged as `72622a670854cc489330d930136bae7318044e41`, adding the risk-based review-bot policy after an independent reviewer rejected and then approved its corrected routing.
- PR #3 merged as `9f38bd4ba5f779540eabf2dfce019cc1382561e2`, adding the Casey REAS art/technical research. Independent review caught and corrected a false Studio exception: Art Blocks V3 token-ID decoding also applies to the Ex Nihilo V3.2.4 Studio token.

### Casey accession dossier

Draft PR #10 constructs lot `6529NM.2026.001` at initial head `880203dca23d3a56ec57468a2ac12069b1776aff`. It contains the formal statement, collection interpretation, seven object records/pages, seven technical/condition reports, provenance/transaction and rights schedules, preservation manifest, public inventory, restricted-annex stub, schemas, and record controls.

Its controlled state remains `received_onchain` with accession completion `not_complete`. The user-confirmed donation and seven-token receipt are recorded; title binding, donor-authority/adverse-provenance diligence, rights bases, render/condition verification, preservation ingest/recovery, display permissions, and independent review remain explicit gates. No deed, license grant, title conclusion, or rarity result is invented.

### Independent review findings in remediation

- PR #7 control plane: enforce accession cross-field identity, reject private-network envelope URIs and duplicate JSON keys, reject self-supersession, close nested schemas, and add executable ACCESSION/RIGHTS/CONDITION event-path fixtures. Receipt, acceptance, acquisition, title passage, custody receipt, and accession must be distinct events, including off-chain/non-token paths.
- PR #8 templates: add a distinct donation-acceptance event and dates, an off-chain transfer/custody path, accurate BagIt required/optional files, a C2PA 2.4 pin, structured PREMIS/IIIF/C2PA/OCFL mappings, and an explicit no-object-authorization consequence for Keys and Gates selection. Markdown remains documentation-only until executable schemas and gates exist.
- PR #6 Keys and Gates: correct OUT-015's statement-declared consent, keep per-work price null while purchase is unverified, and preserve the three previously reviewed foundation registers byte-for-byte. All 16 identities, ranks, votes, media references, statement hashes, CC0 declarations, and `selected_unminted` boundaries otherwise matched evidence.
- PR #4 rarity: match JavaScript left-fold arithmetic exactly, preserve production row order, require one collection plus observation/source provenance, support declared zero-non-Mint-trait tokens, handle NaN/Infinity and output failures without tracebacks, and reject every third-party rarity-service metric while allowing provenance citations.
- PR #2 contract specification: independent cryptographic/protocol review is in progress; no deployment or implementation claim is permitted.

Each remediation is assigned back to its constructor. The original reviewer task will re-review the exact corrected head; constructors do not bind their own approval. Mandatory `Museum validation` remains no-bypass even when other review services are rate-limited or budget-delayed.

## 2026-08-01 - standards and Keys and Gates merge checkpoint

Main is `a821eeadd3193f010dd5d27184ec3cf7dc90500f` at this checkpoint.

### Newly merged work

- PR [#8](https://github.com/6529-Collections/6529networkmuseum/pull/8) merged as `956ca06ba9c4563c844422c400ccb0bd37c94357`. It adds the born-digital/tokenized accession and donation templates plus the operational standards crosswalk. These files remain documentation-only templates until enforced by the executable control plane; they do not authorize an object, prove title, or complete accession.
- PR [#6](https://github.com/6529-Collections/6529networkmuseum/pull/6) merged as `a821eeadd3193f010dd5d27184ec3cf7dc90500f`. It adds the Keys and Gates program record, outcome index, and sixteen independently reviewed outcome records. Every outcome remains `selected_unminted`; no mint, purchase, custody, acquisition, or accession is claimed. The Stream instance-versus-main-subcollection topology remains undecided.

The independent Keys and Gates reviewer was task `019fbe15-7872-7312-a455-697a8835683c`. It approved the eighteen payloads at commit `0e82d12306048c7356cd27587e7d5c84e2bbde80`; the final exact-head binding check passed at `6cd1b0da88f4aa23cd06a18db08bf8b74d77628b`, with payloads unchanged and review metadata correctly bound.

### Current dependency order

1. PR #7 must close the remaining fail-closed validation findings and merge the executable control plane.
2. Draft PR #10 must then migrate the Casey lot into that merged control plane, resolve schema/index integration, add canonical payload hashes and accurate source authority, preserve raw Art Blocks Studio fields, and receive exact-head independent review.
3. PR #4 must match the production NextGen left-fold arithmetic and source-order behavior, enforce collection/source identity, support zero-trait tokens, reject all third-party rarity metrics, and pass exact-head re-review.
4. After PR #4 merges, a separate Luna worktree task (queued as `client-new-thread:1548c2fb-8ba0-465d-82b5-789185a34834`) will freeze complete authoritative metadata observations and publish transparent descriptor results for CENTURY, Pre-Process, Phototaxis, 923 EMPTY ROOMS, and Ex Nihilo (Cosmos).
5. PR #2 must close all cryptographic, authorization, payload-mode, Stream-convergence, URI-safety, reentrancy, supersession, and release-manifest findings before its specification can merge. It remains a design, not a deployed contract.

### Casey accession review boundary

Independent review confirms the seven token identities, CAIP-19 values, common receipt, log indices, custody, and `received_onchain` / `not_complete` state. It blocks accession-safe treatment until cross-file invariants fail closed, canonical payload hashes and source-head evidence are bound, PR #7 integration is complete, historical transaction verification grades are corrected, and the preservation evidence package captures raw metadata/generator bytes. Formal donation acceptance, title passage, rights grants, condition assessment, and preservation completion remain unclaimed gates.

## 2026-08-01 - deployed review-catalog compatibility checkpoint

Production evidence identifies App Runner image `eefe911e-202606222152` as
rejecting `stream-contracts` in the repository catalog. The repository config
now omits that kind so the automatic `general`/`security`/`privacy-evidence`/
`glm-swarm` baseline and synchronize follow-up can resume after merge. This is
a temporary compatibility pin, machine-checked by the catalog fixture; it is
not a permanent specialist decision. Stream-equivalent contract diffs still
require the central `review-job.yml` at a head-bound SHA with supported inputs
until App Runner is upgraded. No production deployment or restart is part of
PR #7.

## 2026-08-01 - exact-head remediation in progress

The independent review of PR #7 head `0a8f6b766c26ae3bde0febd03d95a8e59b3c8b5f`
found three conservative public-control gaps: declared non-text raw evidence
could fall back to text scanning, uppercase UTF-16 credential labels were not
found, and `getattr` could mediate sensitive process/import calls around the
AST guard. The remediation adds fail-closed media routing, bounded folded
UTF-16 scanning, alias-aware sensitive-root dynamic-attribute rejection, and
focused negative tests. No governed records are changed; exact-head review and
head-bound bot reruns follow the cross-platform validation.

## 2026-08-01 - protocol-spec release boundary

The merged control plane validates `specs/` as governed public content, but its
deterministic release manifest initially omitted that root because no protocol
specification existed when the control plane was constructed. The first narrow
remediation exposed a wider boundary omission: governance controls, templates,
GitHub CI/review policy, and named root controls also affected releases without
being committed by the release manifest.

Before the on-chain migration specification can merge, the release inventory is
therefore closed over `.github/`, policies, records, schemas, docs, governance,
specs, templates, scripts, tests, and six named root control files. A formal
`specs/README.md` defines the admission boundary. Tests pin the exact roots and
files, prove that real and future specification files are inventoried, and
reject missing or linked configured roots and files. Evidence, WIP notes, Git
internals, and the self-referential release-artifact directory retain explicit
separate treatment.

## 2026-08-01 - Casey accession exact-head synchronization

PR #10 was rebased once onto current `origin/main` at `ab4ec5e1193382133aa09677fbfb32dbbe51725f`, preserving the merged Casey research and this ledger checkpoint. The dossier now ends at `4b75ece88b354c534137e2f6306965f541a38faa`. Local bootstrap validation, whitespace checks, and the refreshed mandatory Museum validation pass. The PR remains draft and unmerged; no constructor self-review or accession-completion claim is made.

## 2026-08-01 - Casey accession synchronization after PR #8

`origin/main` advanced to `956ca06ba9c4563c844422c400ccb0bd37c94357` after the independently approved templates/crosswalk PR #8. PR #10 was rebased once onto that exact main. The Casey dossier records and schemas are byte-for-byte unchanged from the pre-sync head `ae42e16f5e93a169c30ce0b111fe992fddd59652`, and the approved main templates/crosswalk remain unchanged. The synchronized dossier head is `8435faf858ec4dc807487a618e75baa3f1d0f229`; local bootstrap and whitespace checks pass, and mandatory Museum validation run `30708569720` / job `91391853135` passed. PR #10 remains open, draft, and unmerged for independent integration review; no merge or accession-completion claim is made.

## 2026-08-01 - Hold Casey remediation for PR #7 integration

`origin/main` advanced to `a821eeadd3193f010dd5d27184ec3cf7dc90500f` after independently approved PR #6 merged the Keys and Gates selected-unminted records. PR #7 remains open and is the controlling dependency for the Casey fail-closed control-plane integration, so no rebase or dossier/schema remediation was applied in this checkpoint. PR #10 remains draft at `353858d46c2d2530381bc7664efd77e3abd21bba`; its accession payload is untouched. When synchronization resumes, preserve every `records/programs/6529NM-AP-01/**` payload byte-for-byte against the `a821eea` main-tree baseline while resolving only the required integration conflicts and review findings.

## 2026-08-01 - Casey dossier migrated to merged control plane

`origin/main` was synchronized once at the user-specified PR #7 merge `7193bfb9a0a6ead1871180b931aced755676b327`. The Casey lot is now represented by one enforced `ACCESSION_LOT`, seven `WORK_DESCRIPTION` object records, seven `RIGHTS_STATEMENT` records, and seven `CONDITION_REPORT` records, with public pages and a content-addressed preservation evidence manifest. The seven-token receipt remains custody evidence and the lot remains `received_onchain`/`not_complete`; intake processing is not formal acceptance, title, rights, condition, curatorial, preservation, or display approval. Historical events are classified per-event, `.07` retains raw Studio fields, and every Casey payload has a self-excluding canonical SHA-256 commitment. Reviewer fields remain null for independent review. Bootstrap, fetch guard, and the full 57-test suite pass at this working checkpoint; final manifest/CI and draft-PR head binding remain to be completed.

## 2026-08-01 - post-migration release-inventory synchronization

Main subsequently advanced to `13578fe13a9638e497e96b26b5ce8c4a863543ab` through PR #14, which closes the governed release inventory over `.github/`, policies, records, schemas, docs, governance, specs, templates, scripts, tests, and named root controls. PR #10 was rebased onto that current main so the release manifest and mandatory validation use the merged tooling; Casey payloads and evidence boundaries remain substantive work in this draft. The draft remains open, unmerged, and independent-reviewer metadata remains null.

## 2026-08-01 - Casey final merged-main validation checkpoint

The closed manifest was regenerated at the PR #14 boundary with 146 governed entries and commitments `keccak256:0x2eeacfa36a8f8ddd32df4ddd4e22859848487dfb76133775354dce005754415a` / `sha256:603e6fae89122f6a023483a0f6c3197551287b2897ea05908e3ea6deff9509ba`. Bootstrap, fetch guard, full validator, manifest idempotence, whitespace checks, and the complete 60-test merged-main suite pass (one platform skip). Targeted mutations of a token ID, receipt transfer count, and `received_onchain` state were each rejected after canonical commitments were refreshed. Casey remains `received_onchain`/`not_complete`; reviewer metadata remains null pending the same independent reviewer’s exact-head re-review.

## 2026-08-01 - Casey exact-head review remediation

The same independent reviewer requested changes at `cb1e822b2221cdbcd614dc4b20478ae066223874`. The remediation replaces the dangling provenance evidence path with all seven canonical rights records, removes the nested provenance `$schema` marker, and routes the nested schedule through the accession schema's authoritative transaction-provenance `$defs` reference. Validation now resolves Casey evidence path/record targets and rejects dangling references or malformed nested events. The raw upstream metadata bytes remain unchanged and the public boundary explicitly documents verbatim royalty-routing wallet fields, authenticity signatures, and historical counterparty wallets as source-fidelity/provenance data only, without donor-identity, title, rights, or payment inference.

The evidence manifest was refreshed in declared raw-byte mode; all nine entry hashes/sizes validate, and the seven raw metadata streams remain byte-identical. Its current file SHA-256 is `sha256:98848849d43b808cf231a289f2dada7e760bedbdb486a77648711ab8995160bd`, bound into the lot source/preservation fields and all seven object preservation records. Zero Stream signatures and reviewer-null constructed records are explicitly unsigned placeholders; validator mutations for signed-authority, formal-acceptance, completed-accession, and premature-review interpretations fail closed. The regenerated closed release manifest is `keccak256:0xd97f5d597a5a4dbb94b7453e1a9d74b4835d68e341ba6660bb2accc7c27f42a3` / `sha256:593bb1107c7507748c13df05974c0a6cf333d55a08979e7dcefbc56fa7381c00`. Bootstrap, fetch guard, full validator, manifest idempotence, whitespace checks, and the complete 62-test suite pass (one platform skip). The draft remains `received_onchain`/`not_complete`, open, and pending independent re-review.

## 2026-08-01 - nested preservation manifest hash remediation

The independent exact-head review found one remaining stale field: `preservation_manifest.manifest_sha256` still carried the pre-disclosure `sha256:4091651e...` while the raw evidence manifest and other fixity bindings carried `sha256:98848849d43b808cf231a289f2dada7e760bedbdb486a77648711ab8995160bd`. The nested field is now bound to the actual manifest bytes; `scripts/validate.py` cross-checks it alongside the lot/source and seven object fixity references, and a hash-refreshed targeted mutation rejects divergence. Raw metadata remains unchanged. Bootstrap, fetch guard, full validator, manifest generation/idempotence, whitespace checks, and the complete 63-test suite pass (one platform skip). New release commitments are `keccak256:0x2ff70eadf76e8c82d44f76a780fd22f82c309ee4ee242c1d5b8213af8972e8b0` / `sha256:ccd16b1d03ceebf4cc659a1d5a1421eeb2c4a4002aecdceb5e02c73b2a9a65f5`; the draft remains `received_onchain`/`not_complete` pending re-review.
## 2026-08-01 - Casey full-collection acquisition checkpoint

The follow-on acquisition branch is `codex/casey-reas-collection-snapshots`,
based exactly on synchronized `origin/main`
`6ab83b456f1ad8d1b7b88b79cc960954feb56432`. It adds source configuration,
reviewable acquisition and verification tooling, a materialization fixture, and
one complete v2 run for all five Casey REAS projects represented in accession
lot `6529NM.2026.001`. Governed `records/` payloads were not changed.

The authoritative route is deliberately bulk-first: one observed Ethereum
mainnet block binds the configured on-chain project population view and every
`tokenURI(uint256)` string by batched `eth_call`; the official Art Blocks
Hasura `tokens_metadata` endpoint supplies the complete paginated feature
population with raw page bytes, query/variables, server order, counts, request
hashes, and retry attempts. The current complete run is
`20260801T172252532Z`: CENTURY 1,000, Pre-Process 120, Phototaxis 1,000,
923 EMPTY ROOMS 924, and Ex Nihilo (Cosmos) 256, totaling 3,300 tokens. The
server row order is retained separately from numeric canonical token/trait
ordering. Sampled official token endpoint checks are cross-check evidence only;
their eight feature omissions/differences are visible warnings and do not
replace or reduce the bulk population.

`scripts/verify_casey_snapshot_package.py` passes the run, raw-reference
hashes, population/identity/order checks, prohibited-field checks, and the
scalar materialization fixtures. At this checkpoint PR #4 is independently
merged as `ff1c5825e3b61bfb2df0a639e057297beb946e4d`; descriptor emission is
now permitted only after rebasing this branch to that exact mainline and
running the merged `scripts/rarity/analyze.py`. Collection descriptor outputs
remain transparent statistical descriptors, not quality judgments, value
signals, or canonical truth; constructor/reviewer separation remains explicit
with `review: null` until a separate reviewer is assigned.

## 2026-08-01 - Casey descriptor emission checkpoint

After PR #4 independently merged into `origin/main` at
`ff1c5825e3b61bfb2df0a639e057297beb946e4d`, the branch was rebased so that
the merged `scripts/rarity/analyze.py` is an ancestor and its rarity-tool path
is clean. That exact entry point ran with duplicate policy `error` against all
five complete v2 snapshots. The resulting full collection artifacts are in
`evidence/casey-reas-collection-snapshots/descriptors/`, with descriptor
manifest `descriptor-manifest.json` and result hashes bound to the run.

PR #4's closed-field safety guard rejects any input key containing `metric`,
including the acquisition package's negative `not_a_marketplace_metric`
control annotation. The source snapshots were not changed. Each descriptor
records a hash of an explicit derived tool-input projection and the single
removed path; all source rows, feature values, raw observations, source order,
canonical order, block provenance, and cross-check warnings remain in the
frozen acquisition package. The outputs are transparent statistical
descriptors only, not quality, value, marketplace, or canonical-truth claims.
The descriptor manifest and every descriptor retain `review: null` pending
independent review.

## 2026-08-01 - PR #13 reviewer-remediation construction checkpoint

Reviewer changes requested at exact head
`0181ec4c7eed184dd4bbac963ef30392dca37f34` were remediated on
`codex/casey-reas-collection-snapshots`. The stable source-snapshot commit is
`820f4bb6999fb9df3b094692913d70ebf6d9dc63`; the raw acquisition source commit
is `8585aedb9f176806624a7b069cdd10a6f1995824`. The current package contains
the exact independently merged PR #4 tool at merge commit
`ff1c5825e3b61bfb2df0a639e057297beb946e4d`, Git blob
`755a1b1c948d900496f5e279594223c8c99ab3e8`, and SHA-256
`e4060edf7354aa683458dfa0e620c598673a0c65202c8efadd768ae8dc03cc53`.

The complete run remains `20260801T172252532Z`: 3,300 tokenURI requests,
3,327 total request records, 62 unique reconstructed request bodies, 35,088
materialized traits, 79 raw files, 17 explicitly recorded HTTP group-marker
exclusions, and eight unchanged cross-check warnings. The verifier compares
all raw bytes to the acquisition commit, all snapshots and the child manifest
to the stable source commit, recomputes rows from raw Hasura/JSON-RPC bytes,
recomputes all five descriptor results with the exact tool, and checks the
root inventory and mutation controls. The root package manifest has 171 bound
files (79 raw, 64 derived provenance/request files, five snapshots, and five
descriptors); no tracked file exceeds GitHub's per-file limit.

Generated descriptors remain transparent statistical descriptors only. Review,
curatorial significance, title, rights, accession acceptance, and accession
completion remain null/unclaimed. PR #7's approved safe-HTTPS migration is a
deferred dependency; this draft does not claim that migration or readiness for
merge.

## 2026-08-01 - PR #13 CI runtime-determinism remediation checkpoint

Fresh CI run `30713015267` checked the full-history PR merge ref
`d65bf813a195fba40fb262e54f0f9491974012d0` and failed only during merged PR #4
descriptor recomputation. Native reproduction at that exact merge ref showed
the source verifier itself was sound: descriptors were generated under CPython
`3.12.10`, while `python-version: "3.12"` resolved in Actions to `3.12.13`.
The differing float serialization caused the expected result comparison to
fail at `century: merged PR4 result recomputation`; no source, raw observation,
or descriptor payload was changed.

The workflow now pins CPython `3.12.10` exactly (while retaining full history),
and the verifier rejects any other CPython implementation/version before
recomputing byte/hash-sensitive descriptors. It also checks each recorded
descriptor determinism profile against that pinned runtime, with a dedicated
negative mutation test. Review remains null; PR #7 remains deferred; the PR
remains draft.

## 2026-08-01 - PR #13 exact-head fail-open remediation checkpoint

Independent exact-head review at `d58926fcf9ba5c8fe7ad5d09455db9e202042fd8`
reproduced two fail-open mutations. The root verifier accepted a package README
inventory substitution with internally updated hashes, and it accepted an
OpenSea URL added to a descriptor when descriptor inventory and pointer hashes
were updated. Neither mutation changed the preserved acquisition bytes or
descriptor result payloads in the governed package.

The verifier now derives and checks a closed path/role allowlist for all 172
root inventory entries: package files, the exact five snapshots/descriptors,
the pinned run raw/derived paths, and an explicit fixed list of shared source
files. Semantic bindings must stay inside the package prefix except the
hard-coded PR #4 tool path. A recursive external-reference guard now scans
every bound JSON artifact, including descriptors, results, inputs, methods,
provenance, fixtures, and raw observations. It rejects marketplace/provider
variants, URLs, and imported/precomputed metric field names while allowing the
Museum's generated internal statistical result fields. Two disposable exact
worktree end-to-end mutations cover the README substitution and descriptor
OpenSea/provider injection.

Raw/source bytes, populations, runtime pin, descriptor results, review nulls,
and PR #7 deferral remain unchanged. PR #13 stays draft and must not be
merged or synchronized to PR #7 until this remediation receives independent
exact-head review.

## 2026-08-01 - PR #13 PR7 control-plane integration checkpoint

The two fail-closed findings above were completed before the one permitted
mainline synchronization. The branch was then rebased exactly once onto merged
PR #7 / `origin/main` `7193bfb9a0a6ead1871180b931aced755676b327`. The package no
longer records a deferred PR #7 status: its root dependency binds that merge
commit, the merged control-plane blob pins, and current hashes for
`scripts/safe_fetch.py` and `scripts/check_fetch_guard.py`; those modules and
the control-plane test are now in the closed root inventory.

Every executable network-retrieval path is mediated by `safe_fetch.py`. Because
the authoritative acquisition protocols are JSON-RPC and Hasura POST, the
approved primitive now admits only bounded `application/json` POST bodies in
addition to GET/HEAD, with the same HTTPS-only resolve/pin/redirect/framing/
deadline controls. `check_fetch_guard.py` passes. No acquisition run was
performed: the preserved v2 raw bytes, source commits, populations, 3,300
tokenURI requests, 35,088 traits, 17 explicit exclusions, eight warnings, and
five descriptor payloads remain byte-for-byte unchanged.

The regenerated package has 175 inventory files (79 raw observations and five
descriptors), with package manifest SHA-256
`sha256:9d9b863e728d554454817057bc4e536ff4b367056e4aa6798887eb9ed84fbc89`.
The release manifest is current at SHA-256
`sha256:e2e8cbbcc0149238307f5706a8225f232079265c17e36d11fc33aea2c4307f4b`.
Review metadata remains null, no title/rights/accession acceptance is claimed,
and PR #13 remains a draft pending exact-head independent review.

## 2026-08-01 - PR #14 exact-main synchronization checkpoint

After the complete merged-main suite passed (68 tests, including 17 rarity,
11 Casey mutation, and merged control-plane tests), PR #13 fetched and verified
`origin/main` exactly at `13578fe13a9638e497e96b26b5ce8c4a863543ab` and rebased
the Casey work exactly once. The only conflicts were derived release-manifest
hunks and the append-only ledger; PR #14's closed release inventory and both
Casey ledger entries were preserved. An exact Git comparison reports no changes
under the preserved 79-file raw observation tree.

The package was regenerated without acquisition or descriptor reruns: 175 root
inventory files, 79 raw observations, five descriptors, 3,300 tokenURI
requests, 35,088 traits, 17 exclusions, and eight warnings remain bound. The
rebased package manifest is
`sha256:11e5a963a508fc15c5bfe683986a43aa25b0c85a06a0a98a7b66a621be1df8f6`;
the closed release manifest is
`sha256:518a80d7dfb20b25070c9fee94552824b250cd672e4f7de1fc63f30ea39480f2`.
The exact rebase result before final manifest/ledger commit is `fda242b`; the
working branch remains draft with reviewer, title/rights, and accession
acceptance metadata unbound.

## 2026-08-01 - PR #13 acquisition-pin reachability remediation

Exact-head CI at `8b02fece50b7f93b0c0ca4b6e4db25dff39b6c20` showed that the
historical acquisition pin `8585aedb9f176806624a7b069cdd10a6f1995824` was not
reachable from the rebased remote history, although the local object-rich
worktree could still read it. The acquisition commit pin is therefore updated
to the reachable rebased acquisition commit
`48cd2fbf2914d295cdc4260dedb1345061f5e3b6`, which contains the same preserved
79 raw observation files byte-for-byte. The historical source-snapshot pin
`820f4bb6999fb9df3b094692913d70ebf6d9dc63` remains unchanged and is retained as
a reachable parent without a tree change.

The five descriptors, descriptor manifest, pending review ledger, root package
manifest, and release manifest were regenerated only for this dependency-pin
change. The package now reports SHA-256
`sha256:8b438b09c09eedc8ec53c3d8e4e063f6ebba9f32ff75afe672d6a1cea725cae6`;
the deterministic release-manifest commitment reports
`sha256:6bd97c002283999ae739f705a11e1b2d8fc2cca93e7fa03a2510764bfd706892`.
All populations, source/canonical orderings, raw bytes, exclusion rows,
descriptor results, runtime pin, and null reviewer fields remain unchanged.

## 2026-08-01 - PR #13 symlink and direct-PR4-byte remediation checkpoint

Independent review at `3391d74619a0955fb479ea1ffae706aa8ea37d19` identified a
fail-open bound-raw symlink substitution and an unconfirmed Phototaxis
serialization hash alternative. The pinned PR #4 tool was rerun from the
preserved Phototaxis snapshot under CPython `3.12.10` in isolated constructor
and reviewer trees, including `PYTHONHASHSEED` values `0`, `1`, `2`, `42`,
`123`, and `random`; every raw output was
`sha256:aa3c6259d0529b84cc42ddbf3dbc209d9d44a320440f80d69b5bd8d91b4a5044`,
matching the recorded descriptor. The reported
`sha256:492687b80070621cc10f7dd32855e11ccffefad69c875b039b9eed9efcfa58c8`
was not reproducible by the pinned tool or common JSON reserializations and is
therefore not substituted for governed bytes.

The verifier now lstat-checks every bound package/inventory/raw/derived/
snapshot/descriptor path component, rejects POSIX symlinks and Windows
reparse points/junctions before reads or enumeration, and constrains the
governed package root lexically. The mutation suite includes an end-to-end
same-byte bound-raw symlink case and a Windows reparse-attribute negative
control. Descriptor verification now compares direct merged-PR4 output bytes
and SHA-256 for all five results, in addition to semantic equality, under the
pinned UTF-8/indent/newline serialization boundary.

No acquisition or descriptor rerun was performed. The preserved package still
contains 79 raw files, 3,300 tokenURI requests, 35,088 traits, 3,327 request
records, 62 unique request bodies, 17 explicit exclusions, eight warnings, and
five descriptor outputs; source and canonical orderings remain separate. The
working package manifest is
`sha256:fdaddda0989c34a7b9c1cef4c79faee3eba5d1382d68ed06b4f519ba5a1fc70f`;
the release manifest was regenerated after this append-only checkpoint. Its
current commitment is intentionally reported by the validation handoff rather
than embedded here, avoiding a self-referential ledger/manifest hash.
Review and curatorial metadata remain null; no title/rights/accession
acceptance is claimed. PR #13 remains draft pending the same independent
exact-head review.

## 2026-08-01 - PR #10 Casey dossier package integration checkpoint

PR #10 merged the exact draft head `ec6493ee48ffa155c8c923a669c8ff7a1ad4dba8`
with `origin/main` `9700e842d0c991280b476cc67849d966221a742a` in the isolated
PR worktree. The Casey lot now binds the merged source package at
`evidence/casey-reas-collection-snapshots`, package-manifest SHA-256
`fdaddda0989c34a7b9c1cef4c79faee3eba5d1382d68ed06b4f519ba5a1fc70f`, and
the complete descriptor manifest. Each object maps to its required descriptor:
CENTURY `.01`/`.02`/`.03`, Pre-Process `.04`, Phototaxis `.05`, 923 EMPTY
ROOMS `.06`, and Ex Nihilo (Cosmos) `.07`.

The public and machine records now call the descriptors transparent, linked,
available, and reproducible, anchored by package and descriptor hashes. They
make no OpenSea/marketplace, aesthetic, quality, value, or ranking claim. URLs
are transitional `tree/main` or `blob/main` publication locators only; no
future merge pin is asserted. The seven raw public metadata files remain
byte-identical and keep their raw-byte evidence-manifest binding.

This integration does not change the accession decision: the lot and every
object remain `received_onchain` / `not_complete`; formal acceptance, title,
rights, condition, preservation, and independent registrar/curatorial review
remain incomplete. The draft remains open and must receive independent
exact-head review after validation.
## 2026-08-01 — PR #2 deterministic remediation checkpoint

The PR #2 branch merged `origin/main` at
`9700e842d0c991280b476cc67849d966221a742a` through
`4329953d66360037122691023b1d0d4da42e9ecd`. The V1 specification now pins the
full `keccak256("MUSEUM_BATCH_VECTOR_V1")` value
`0xa4713265f6f293e83885203722026053a888831af3f829e81b6aaed0d5d1d70b`
and batch commitment
`0x1c1c8c0c0c71816b08183589eaca344e6cd6b0ba1bc784c2d5a84337c377fc8d`.
The one-record manifest vector remains
`0x8bb17fc4361cbfe29c586218e716d0c4789973b222ee7a403f9d22f6f483a280`.

The URI harness rejects malformed percent escapes, CGNAT/private/reserved
literals, overlong CIDv1 varints, non-ASCII path characters, and malformed or
explicit ports without throwing. The HTTPS lifecycle harness proves expiry
blocks new writes, renewal restores eligibility, and pre-expiry records remain
readable with their historical assertion. The detached signature-bundle
fixture has a content-addressed IPFS URI, alternate Arweave-form retrieval
reference, schema, then-current 3/3 offline recovery check (superseded by the
exact-threshold 2-of-3 remediation below), and an explicit statement that
it is not published release or deployment evidence. Full validation, a fresh
release manifest, exact-head CI, and independent review remain required before
any merge; implementation and deployment remain separate authorization gates.

## 2026-08-01 - Post-merge fresh-clone publication-pin correction

Supersedes: `2026-08-01 - PR #13 acquisition-pin reachability remediation` in
this ledger.

Post-merge `main` workflow run `30718106015` failed only in the Casey package
verifier. PR-head and long-lived local worktrees could resolve construction
commit `48cd2fbf2914d295cdc4260dedb1345061f5e3b6`, but GitHub's squash merge did
not retain that construction history in the ancestry fetched by a fresh
`main` checkout. The prior entry's claim that the acquisition pin would remain
reachable after squash publication is therefore corrected here; it was
reachable from the PR branch, not from the resulting public main history.

The immutable construction provenance remains unchanged in the package:
`acquisition_commit` is `48cd2fbf2914d295cdc4260dedb1345061f5e3b6` and
`source_snapshot_commit` is `820f4bb6999fb9df3b094692913d70ebf6d9dc63`.
The excluded `latest-run.json` pointer now additionally records
`published_source_commit` as merged main commit
`9700e842d0c991280b476cc67849d966221a742a`. Fresh clones verify the 79 raw
observations, five snapshots, and child run manifest against that reachable
publication commit. A fail-closed mutation test and an ancestry test cover the
new boundary.

No raw observation, snapshot, descriptor, descriptor-result, request,
exclusion, warning, or collection-population byte changed. The regenerated
package-manifest SHA-256 is
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`;
its change is limited to the updated README, verifier, and mutation-test
inventory entries. The excluded `latest-run.json` pointer itself also changed
to add `published_source_commit` and the regenerated package-manifest pointer.
The governed release-manifest SHA-256 is
`sha256:d05f75c65c0af0172a0a2f2207693e4211d5c0f4f69fad8d4907ebd90e12470e`.

After final package and governed-manifest regeneration, the constructor ran
`python scripts/bootstrap_validate.py`, `python scripts/check_fetch_guard.py`,
`python scripts/validate.py`, `python scripts/generate_manifest.py --check`,
`python scripts/verify_casey_snapshot_package.py`, the complete discovered
unittest suite, and `codex-diff-check`. All passed; 75 tests ran with the one
expected Windows named-pipe skip, and the package verifier reproduced 3,300
tokens, 35,088 traits, 79 raw files, and five descriptor outputs.

## 2026-08-01 - PR #10 immutable Casey publication-boundary correction

This append-only checkpoint supersedes the mutable-locator assertion in the
earlier PR #10 package-integration checkpoint. The accession evidence is
two-level: artwork-source bytes are bound to reachable
`published_source_commit` `9700e842d0c991280b476cc67849d966221a742a`; the
reviewed Casey package/toolchain publication is bound to immutable release
commit `bf70ba3fd888d2d1b8add90fe56e913102f8aa68`, package-manifest SHA-256
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`,
and release-manifest SHA-256
`sha256:d05f75c65c0af0172a0a2f2207693e4211d5c0f4f69fad8d4907ebd90e12470e`.
Construction commit OIDs remain provenance labels only.

The accession records use exact `blob/bf70ba3fd888d2d1b8add90fe56e913102f8aa68`
links for release-bound package, descriptor-manifest, and descriptor evidence;
`main` links are reserved for deliberately mutable living documentation. The
dossier refresher and fail-closed validator retrieve and hash the published
bytes with fixed-argument Git history calls, require complete reachable
history, and do not rebind this dossier if a future current package changes.
Tests reject wrong release commits or hashes and mutable `blob/main` links in
release-bound fields. The seven raw public metadata bytes remain separately
bound and unchanged. Formal state remains `received_onchain` / `not_complete`,
with reviewer and authority fields null; no acceptance, title, rights,
condition, preservation, or registrar decision is asserted.

## 2026-08-01 - Casey formal gift authorization and curatorial integration

This checkpoint adds a limited, effective Gift Acceptance and Accession
Authorization for lot `6529NM.2026.001`. It records the user-authorized
institutional decision to formally accept the seven verified gifts under the
adopted Art Blocks preapproval (`6529NM-GOV-1052156`, Wave `#1052156`, drop
`2e88273f-013c-4fdd-bea3-7de5451098e8`) and Donation Acceptance Policy
(`6529NM-GOV-1052812`, Wave `#1052812`, drop
`86e43beb-b55d-42f0-9eea-a3c115b08abc`). The authorization is formally
accepted and effective; its constructed record status and pending independent
review describe documentation QA only, not a provisional institutional
decision. The public donor/authority declaration is expressly user-supplied
and is neither a cryptographic signature nor an executed deed.

The generic Gift Acceptance and Accession Authorization schema is reusable:
it requires one or more assets and closed evidence structures but does not
hard-code this donor, custody name, transfer count, or seven-asset schedule.
Casey-specific semantic checks bind those facts, the shared receipt, exact
CAIP-19 assets, governing records, and the pending completion boundary.

The lot therefore remains `received_onchain` / `not_complete`. The pending
gates are the Stream-equivalent completion certificate and title binding,
rights, condition, preservation, registrar review, and independent exact-head
review. No title, copyright assignment, unrestricted display or publication
right, legal opinion, preservation completion, technical completion, signed
authority, or `accessioned` lifecycle transition is asserted.

The public dossier now includes a sourced Casey Reas artist/practice profile,
a collection essay, and dated object-specific static/live observations on all
seven object pages. These distinguish documented fact, artist or platform
statement, time-specific static documentation surrogate, live generator
observation, and Museum interpretation. The seven raw public metadata files
remain byte-identical to the pre-change Casey branch and retain their manifest
binding. The immutable source/publication evidence remains bound to source
commit `9700e842d0c991280b476cc67849d966221a742a`, publication commit
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68`, package SHA-256
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`,
and release SHA-256
`sha256:d05f75c65c0af0172a0a2f2207693e4211d5c0f4f69fad8d4907ebd90e12470e`.

Before local commit, regenerate the governed manifest and run fetch guard,
complete validation, package verification, and the diff check. The full
discovered unittest suite has already passed: 80 tests, one expected Windows
named-pipe skip.
## 2026-08-01 - PR #2 post-PR #15 Casey-pin integration checkpoint

PR #15 is merged on `origin/main` as
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68`. Its reachable publication
boundary stays `published_source_commit`
`9700e842d0c991280b476cc67849d966221a742a`; the historical Casey construction
provenance remains immutable. PR #2 merges that exact mainline before its
independent exact-head review.

PR #2 changes the governed `tests/test_control_plane.py`, which is deliberately
one of the Casey package's closed external inventory inputs. The reproducible
package builder therefore regenerates only the package inventory and
`latest-run.json` pointer to bind that new test byte. It does not change the
79 raw observations, five snapshots, five descriptor outputs, 3,300-token
population, 35,088 traits, source/canonical ordering, exclusions, warnings,
review-null state, or accession/rights/curatorial status.

The V1 contract specification remains a non-deployment design. Its
TargetRelease signature fixture, URI lifecycle harness, vectors, Stream
bilateral compatibility gate, and immutable wrapper/registry requirements do
not constitute a deployed contract, released TargetRelease, Stream
owner-record mutation, accession, or authorization for a network write. The
next gates remain final local validation, exact-head CI and independent
protocol review, governance approval, a release-evidence rehearsal, and a
separately reviewed implementation and audit.

## 2026-08-01 - PR #2 current Casey toolchain-manifest revision

The immutable historical PR #15 publication remains main commit
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68` with package-manifest SHA-256
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`.
It is not rewritten by this branch. Its reachable
`published_source_commit` remains
`9700e842d0c991280b476cc67849d966221a742a`.

PR #2's governed `tests/test_control_plane.py` evolves the current verification
toolchain. The Casey package therefore has a new current toolchain-manifest
revision, SHA-256
`sha256:fd2da3c8227e8077a22a651507d5537c01915e61d58c9e71488dcb1203929d72`,
with a regenerated `latest-run.json` pointer. This revision binds the evolved
toolchain input; it is not an art-data, accession-authority, or historical
release rewrite.

The integration proof is a closed evidence-path diff against
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68`: only
`package-manifest.json` and the excluded `latest-run.json` pointer may differ
under `evidence/casey-reas-collection-snapshots/`. Thus every raw observation,
snapshot, descriptor and result, reconstructed request, exclusion, warning,
population, and child run-manifest byte remains unchanged. The Casey verifier
also checks the preserved raw bytes, snapshots, and child manifest against the
reachable publication commit and recomputes all five descriptor outputs.

## 2026-08-01 - PR #2 offline vector/ABI checker toolchain amendment

The immutable historical PR #15 publication remains
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68` with Casey package-manifest
SHA-256 `sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`.
Its `published_source_commit`
`9700e842d0c991280b476cc67849d966221a742a` remains unchanged. This amendment
does not rewrite that publication.

PR #2 adds an offline active-manifest/ABI-selector checker and wires it into
the governed control-plane test. The resulting current Casey toolchain-manifest
revision is `sha256:76fe8e967ca9e4da87497b063c3873effa5b85a1d838a222a4bb9560e5f81842`.
It supersedes only this branch's current toolchain pointer, not any historical
art-data release or accession authority. The closed Casey evidence-path diff
continues to allow only `package-manifest.json` and excluded `latest-run.json`
to differ from `bf70ba3...`; raw observations, snapshots, descriptors/results,
requests, exclusions, warnings, populations, and child run manifest remain
byte-identical.

The new checker is offline and independently recomputes the active §13.6
`ff1c5825...` / `0x8bb17fc4...` vector plus the canonical ABI and authorization
allowlists. The state-only HTTPS audit rule is clarified without adding any
network, target-admission, deployment, accession, or migration behavior.
Independent protocol review is still evaluating potential batch-gas and
immutable-target-policy contradictions; this candidate must remain unpushed
and draft pending its exact evidence and disposition.

## 2026-08-01 - PR #2 consolidated protocol-remediation toolchain amendment

The immutable PR #15 Casey publication remains main commit
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68` with package-manifest SHA-256
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`.
Its reachable `published_source_commit` remains
`9700e842d0c991280b476cc67849d966221a742a`. It is historical release
evidence and is not rewritten.

The current PR #2 toolchain-manifest revision is
`sha256:443c412cde107af915c1719e4d2bd2c767ae8fdf9e597cd6e2b8210a7fe654bb`.
It is a governed test/toolchain evolution that binds the expanded offline
control-plane checks; it is not a new art-data release, accession authority,
or deployment claim. The only Casey evidence-tree differences from the
historical PR #15 baseline are `package-manifest.json` and the excluded
`latest-run.json` pointer. Every raw observation, snapshot, descriptor,
descriptor result, reconstructed request, exclusion, warning, population, and
child run-manifest byte remains unchanged; the verifier reproduces 3,300
tokens, 35,088 traits, 79 raw files, and five descriptor outputs from the
reachable publication boundary.

The local, unpushed protocol remediation now makes the batch caller gate
internally satisfiable without calling it a measured gas bound; separates
strict canonicalizer purity from stateful-target non-upgradeability; binds
TargetRelease evidence and identity to the exact target address; derives
release identity before D0/D1 projections; admits exact predecessor/reason
commitments; rejects URI textual aliases; and scopes successor import to a
future V2 interface. The complete TargetRelease fixture is explicitly
non-deployment conformance evidence. Casey remains a completed, received
donation with accession documentation in progress, not an accession-complete
claim. This candidate remains local and draft pending the final validation
pass and reviewer direction; it must not be pushed yet.

## 2026-08-01 - PR #2 executor/dependency remediation toolchain amendment

Correction to earlier in-progress wording: commit `8a2e26a` was pushed to PR `#2`
and the PR was marked ready before this follow-up review began. Statements
above that described the earlier candidate as unpushed/draft remain historical
status at their observation times. The remediation after `8a2e26a` is local
and unpushed, and this task does not mark the PR ready, merge it, or push it.

The immutable PR #15 publication remains main commit
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68` with package-manifest SHA-256
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`
and reachable `published_source_commit`
`9700e842d0c991280b476cc67849d966221a742a`. It is not rewritten.

The complete current-pointer lineage is explicit:

Supersedes (toolchain pointer only):
`sha256:c08749355ea12c2948efdfdeb232675ab4bf693976a94c6ebb4ce24b0b5d08ab`
-> `sha256:fd2da3c8227e8077a22a651507d5537c01915e61d58c9e71488dcb1203929d72`.

Supersedes (toolchain pointer only):
`sha256:fd2da3c8227e8077a22a651507d5537c01915e61d58c9e71488dcb1203929d72`
-> `sha256:76fe8e967ca9e4da87497b063c3873effa5b85a1d838a222a4bb9560e5f81842`.

Supersedes (toolchain pointer only):
`sha256:76fe8e967ca9e4da87497b063c3873effa5b85a1d838a222a4bb9560e5f81842`
-> `sha256:443c412cde107af915c1719e4d2bd2c767ae8fdf9e597cd6e2b8210a7fe654bb`.

Supersedes (toolchain pointer only):
`sha256:443c412cde107af915c1719e4d2bd2c767ae8fdf9e597cd6e2b8210a7fe654bb`
-> `sha256:2b41d542c71d7c2517611efbbd2ad363686a24e223f955fb9f685da3f75718a1`.

The new 65,519-byte package manifest is a governed test/toolchain revision for
the executor/dependency, URI, TargetRelease, Casey-pointer, and optimized-mode
checks. The only Casey evidence-tree differences from the immutable PR #15
baseline remain `package-manifest.json` and the excluded `latest-run.json`
pointer. Every raw observation, snapshot, descriptor, descriptor result,
reconstructed request, exclusion, warning, population, and child run-manifest
byte remains unchanged. This is not a new art-data release, accession
authority, TargetRelease admission, deployment, or network-write claim.

## 2026-08-02 - PR #2 Casey pointer-verifier test amendment

Supersedes (toolchain pointer only):
`sha256:2b41d542c71d7c2517611efbbd2ad363686a24e223f955fb9f685da3f75718a1`
-> `sha256:fc8d7c19f1831edfc274fa35a4c98ebe6aa4774156c03b6ec9981c40bd8010ba`.

This final 65,519-byte toolchain-manifest revision factors the
`latest-run.json` package pointer check into a directly mutation-tested
verifier function. It requires the exact `package-manifest.json` path, measured
byte size, and measured SHA-256. The immutable PR #15 publication, reachable
`published_source_commit`, and all art/source/snapshot/descriptor/result/
request/exclusion/warning/population/child-run-manifest bytes remain unchanged.
The revision is local and unpushed and is not an art-data release, accession
authority, TargetRelease admission, deployment, or network-write claim.

## 2026-08-02 - PR #2 exact-threshold and emergency-independence remediation

Independent exact-head protocol review found five genuine design
contradictions after head `2f6517c`: the mutable authority provider could veto
the claimed emergency path; authority/executor rotations could leave their
cross-bound capability rows stale; the stated 2-of-3 release policy required
three valid signatures; the SHA-1 repository tree OID lacked a reproducible
`bytes32` encoding; and the selector table referred to a forbidden
governance-executor grant.

The local remediation excludes `freezeWrites` and post-freeze `setSuccessor`
from the provider selector set. Their authorization now uses only the
registry-held direct executor address/revision, while successor evidence still
must have been admitted before freeze. The provider-mediated selector-set hash
is `0xe4b26f95f96aa2744535537bbd3c6769693127a9315162ca1d63bffe2fa6a5ff`.
Both rotation directions atomically refresh `AuthorityState` and
`GovernanceExecutorState`; authority rotation emits the new
`GovernanceExecutorAuthorityRebound` audit event.

Release evidence now admits three sorted addresses but carries exactly two
sorted signature entries from that set, both of which must recover. The bundle
schema hash is
`0xff21eb38d2c75ee54155020e7ed88fb1b952963cd8c889b6bb771b9366fb29a3`;
the evidence-schema hash is
`0x57027a81db3fea11b211564ba7381273f6171df37d3621ceb6ab3959e27f996f`.
The regenerated non-deployment vector has release ID
`0x7d3cf4d1cc5a540e950b98c52138a6a75d9e747edf365602af12729adda1a522`
and 837-byte bundle hash
`0x76db1ca68ab4561ad0e6b193d85e853494ea3984010ace8de8369a685efb74c1`.
Git commit and tree SHA-1 values now share one exact encoding: decode the
40 lowercase hex characters and right-align those 20 bytes in `bytes32` with
12 zero high bytes. The Stream-mirror selector table now names the direct
executor closed binding and expressly forbids an executor grant row.

The same local pass pins the sole `NONE` content commitment, adds a measurable
per-URI assertion-capacity deployment gate, and binds the batch-gas checker to
the specification constants/formula. All seven focused harnesses and their
optimized-Python rejection controls pass. Full regeneration, full validation,
fresh exact-head review, CI, and bot disposition remain required. Nothing in
this entry is a deployment, TargetRelease admission, network write, donation
acceptance, or accession-completion act.

## 2026-08-02 - Stream draft owner-record evidence correction

Independent review identified an overstatement in the earlier Stream premise.
At pinned commit `5021c8060950c3fef995271e674ed4b2007fee6d`, Stream's design
document does publish the `OwnerRecord` shape, five owner-record function
signatures, the owner-write and nonce-revocation EIP-712 typehashes, and the
`6529StreamOwnerRecords` domain. The source tree still does not include a
`StreamOwnerRecords` implementation or deployment, and the design document
does not pin an exact stored `recordHash` preimage and read surface.

The local specification now matches the real draft ABI and EIP-712 envelope
bilaterally. Its executable checker recomputes all five selectors, both
typehashes, and a synthetic domain/struct/signing vector. The synthetic module
address is explicitly not a deployment claim. The convergence gate remains
closed pending source, deployed runtime, stored-hash semantics, read ABI,
nonce behavior, and a successful direct/relayed write-read rehearsal. Full
regeneration, validation, exact-head review, CI, and bot disposition remain
required.

The complete local gate subsequently passed on this remediation: bootstrap
validated 226 JSON files; the network-fetch guard passed; all 79 tests passed
with the one expected Windows named-pipe skip; schema, reference, state,
guardrail, and commitment validation passed; the deterministic release
manifest check passed; the Casey evidence package reproduced 3,300 tokens,
35,088 traits, 79 raw files, 3,327 request records, and five descriptor
outputs; and `codex-diff-check` reported no whitespace defects. These local
results do not substitute for fresh exact-head CI or independent review.

## 2026-08-02 - Stream token-subject derivation remediation

Independent Stream review of pushed head `1f2dc03` confirmed the corrected
draft-versus-deployment boundary but found that the synthetic owner-record
EIP-712 vector still supplied a free-form subject. The pinned Stream draft
requires every token-scoped owner record to derive `subjectId` as
`keccak256(abi.encode(STREAM_SUBJECT_TOKEN_V1, chainId, streamCore, tokenId))`.

The local remediation now pins
`STREAM_SUBJECT_TOKEN_V1 =
0x1e576f27850d12bc1ec9255ca277dbecfbc84fb3a9a34c474640dfca89811d7e`,
uses explicitly synthetic Core `0x0000000000000000000000000000000000001001`,
and derives subject
`0x7839d73dfe2384e7818fa90691f4ffa27260eb4af0cfe50f8d1615f8bf6db5b4`
for chain ID `1` and token `771769`. The recomputed owner struct hash is
`0xfb71d60a68e0894166ae306df4fd11238530ee87e5714aa5d8c3e990fb6506f6`
and signing digest is
`0x1fe370911b6eda46ee6153458ffeac7bdc2c0c7fd7e9fb0af6d7385e66df2605`.
The checker, specification, Stream profile, and two independent transcripts
bind the same derivation. The synthetic addresses remain non-deployment test
inputs. Regeneration, full validation, a new pushed head, and fresh exact-head
review are required.

## 2026-08-02 - closed authority selectors and governed release attestors

An exact-head adversarial review found two additional protocol contradictions
after CI was green. First, `admitStreamOwnerRecordInterface` and
`admitHttpsResolverProfile` normatively required active provider capability but
were absent from the closed selector commitment. Second, the release evidence
proved 2-of-3 only over addresses declared by the evidence itself; substituting
three attacker-controlled keys and recomputing signatures remained valid under
the old checker and retained the same release ID.

The remediation makes both trust boundaries explicit. The closed authority set
now includes the two required admission selectors and the new attestor-bound
`admitTargetRelease` selector. The independent release-attestor policy artifact
has a schema, exact 2-of-3 signer list, governance-approved deployment-manifest
authority source, and new-registry-only rotation rule. Its JCS policy hash and
ABI signer-set hash are immutable constructor commitments, public registry
getters, TargetRelease row fields, and inputs to `releaseId`. Evidence and
bundle checkers must equal the external policy, not merely a self-declared
address array; key/policy/set substitutions are negative tests. The checked
file is explicitly a public non-deployment fixture. A real deployment must
replace it with a governance-approved production policy and bind the resulting
commitments in both constructor and release manifest.

## 2026-08-02 - runtime attestation and Stream readback closure

Exact-head independent review of `cf6ff24` found two substantive remaining
gaps, so that head was not merged. First, the 2-of-3 release review existed in
the evidence package but was not unavoidable inside `admitTargetRelease`.
Second, a mirror-link caller could still supply a Stream subject and
owner-record hash without a mandatory adapter readback tying both to the
admitted Stream deployment.

The local remediation makes release approval a registry-enforced EIP-712 gate.
The domain binds chain ID and registry address; the exact struct binds release
ID, D0 conformance hash, D1 signed-document hash, and the immutable policy and
signer-set commitments. Admission accepts exactly two sorted governed signer
addresses and their 65-byte canonical signatures, recovers both on-chain, and
stores the digest, signer addresses, signature commitments, and signature-set
commitment. The deterministic vector now has release ID
`0x118d59bded209701cb211f4515fff0935c96fa4d2aa50d42e0a749d45c0eca85`,
attestation digest
`0xac389ba1bd808d6bb58087be65d31fcbe9ce9593d503a1a267f1aa0d80be5bc3`,
and signature-set hash
`0x8a1d8004d16e0b3de6f7d242a3cfad1e40740d517003d9ab827697e7452db555`.
Its 1,300-byte detached bundle hash is
`0xbc553ca1ffb482755bea510253a73b941dd81b5c313dce82267f6915ca75f70b`.
The executable runtime model rejects missing, duplicate, out-of-order, or
unauthorized signers; altered signatures; changed release/document/policy
fields; and cross-chain or cross-registry replay.

Stream interface admission now binds exact Core and adapter addresses plus
both runtime hashes, domain, vector, and evidence. Mirror-link creation accepts
only the Museum subject, token ID, and expected-hash guard; it rechecks both
runtimes and reads the adapter's Core, domain, vector, collection, derived
subject, and owner-record hash with exact-length bounded calls. It independently
reads Core token-collection identity and requires the Museum subject to be the
registered CAIP-19 identity for the exact chain/Core/token. A new ninth
network-free checker rejects swapped Museum subjects, nonzero adapter collection
substitution, and substitution of every other readback field. The three
changed governed selectors produce closed selector-set hash
`0x4c2a05297ef36555d0bd199b80df1463d02702f6bd1bde9444960279d15957e5`
and therefore new executor binding commitment
`0x40a3c47c9686f82852e14e2b503ff9e02cdbed30d556db7347112bec4061e3f9`.

Focused conformance scripts pass locally. Full regeneration, repository-wide
validation, a new exact head, fresh CI, and fresh independent/bot review remain
required. Nothing in this entry authorizes deployment, a network write, or a
completed accession.

## 2026-08-02 - Museum-subject and Core-collection mirror binding

Exact-head reviews of `eff5811` agreed that release-attestation enforcement
was closed but found two remaining Stream mirror gaps. A valid Stream token
could be linked to the wrong already registered Museum subject, and the model
treated any nonzero adapter collection ID as valid instead of comparing it to
an independent source. That head was not merged.

The local remediation now reconstructs the exact lowercase
`eip155:<chainId>/erc721:<streamCore>/<tokenId>` string, checks its hash and
`MUSEUM_ASSET_PROFILE_CAIP19_V1` row, recomputes the Museum external subject,
and requires equality with the caller's `subjectId`. It also calls the pinned
Stream Core `tokenCollectionIdentity(uint256)` selector `0xa6b638c9` directly,
requires an existing unburned mapping with nonzero collection and serial, and
requires the adapter's independently returned collection ID to equal the Core
result. The retained vector now rejects a wrong existing Museum subject, a
changed token/canonical asset, nonzero adapter/Core collection disagreement,
absent/burned tokens, zero serials, and truncated Core or adapter return data.

Focused harnesses and the full 79-test/validator/Casey-verifier regression pass
are green locally. A regenerated exact commit, push, CI, and fresh independent
reviews are still required; no superseded-head approval counts.

## 2026-08-02 - exact-head control-plane review remediation

CodeRabbit's review of the PR `#2` candidate exposed nine live controls that
were not waived: complete Stream owner-record event/chain/pointer surfaces;
exact canonical Git origin matching; one-read Casey package binding;
canonicalizer gas/input/return bounds; immutable HTTPS address-list evidence;
exact ERC-1271 magic-value handling; historical record-type/family/grant
authorization revisions; and a truly closed dependency external-capability
set. The remediation is in progress and no earlier approval counts.

The dependency policy now rejects `BALANCE`, `EXTCODESIZE`, `EXTCODECOPY`, and
`EXTCODEHASH`; its JCS hash is
`0xf8efb731af735014514f4a5b8ad22a6e2007ba23b11b45a9c8845db3f144ee2c`.
The regenerated non-deployment TargetRelease vector supersedes the earlier
synthetic values with release ID
`0xdeb8472c3dfa2af9d997baf62026478c0cf5b4b8439ac94cdda47a48ac4b48e0`,
attestation digest
`0x682aae357582c8d22cd11f69c58abc9d62ef5847e5b1cd916564768a733a688d`,
and bundle hash
`0x26f70f9a77520b8210eae127c167edeed42f37e25a34abfbd213b02f6d6c6e09`.
The canonicalizer policy now pins 100,000 gas, 4,096 returned bytes, and a
2,048-byte canonical asset ID. Exact-head validation, commit, push, CI, bots,
and independent reviews remain required.

The two independent `d44c559` protocol reviews then converged on one further
P1: Stream's `tokenCollectionIdentity` exists during
`PREPARED_INCOMPLETE`, before an ERC-721 exists, and that prepared identity can
be aborted. The local gate now also calls Core `tokenLifecycle(uint256)`
(`0x8c46d901`), requires its exact 32-byte ABI result to be `MINTED (2)`, and
rejects unknown, prepared, burned, and malformed lifecycle results. The
complete local candidate passes bootstrap over 228 JSON files, fetch guard,
all nine conformance harnesses and optimized-Python rejection, 79 tests with
one expected Windows named-pipe skip, full validation, deterministic manifest,
Casey replay (3,300 tokens, 35,088 traits, 79 raw files, 3,327 requests, five
descriptors), and `codex-diff-check`. A committed exact head and fresh review
remain required.

## 2026-08-02 - evidence-hash amendment and inert activation design

Append-only amendment: the evidence-schema hash
`0x57027a81db3fea11b211564ba7381273f6171df37d3621ceb6ab3959e27f996f`
appearing in an earlier working checkpoint is stale and MUST NOT be used. It is
superseded by the canonical governed hash
`0xff380ff5d024aa7bf60a067141efa6302e679a448054b3109bd05ac8ea5623ce`.
This amendment changes no checked manifest or fixture; it only makes the WIP
history's supersession explicit.

Exact-head review of `5afcbe7` found that constructor verification of
registry-address-bound EIP-712 signatures is circular when those signature
bytes are themselves part of CREATE2 init code. That head was not merged. The
specification now requires a target-address/signature-free inert constructor,
an address-independent initial-authority artifact commitment, and a one-shot
post-deployment `activateInitialAuthority` transaction. Initialization states
`0`, `1`, and `2` are explicit; all other mutators reject states `0` and `1`;
activation sets state `1` before any external call and state `2` last; and any
failure rolls all release, dependency, authority, and executor writes back to
state `0`. The fully registry/chain-bound 2-of-3 release signatures are made
only after the actual deployment address exists. Fresh regeneration,
validation, exact-head review, CI, and merge remain required.

## 2026-08-02 - PR #10 post-protocol-foundation sync checkpoint

The Casey accession branch merged the independently reviewed protocol
foundation from `origin/main` at
`67d8528511917bd6b06a2c9c4bfe4a0b7445034d`. The append-only PR #10 and PR #2
WIP histories were both preserved; generated Casey package and repository
release manifests are being regenerated from the merged source bytes rather
than selecting either stale side of the merge.

The formal Gift Acceptance and Accession Authorization remains bound to the
seven exact CAIP-19 identities, their shared receipt transaction and log
indices, adopted Art Blocks donation preapproval, adopted Donation Acceptance
Policy, donor credit `punk6529`, no consideration, and permanent-collection
intent. The accession lot and all seven objects remain `received_onchain` /
`not_complete`: this sync does not create a title instrument, copyright or
display-right grant, legal conclusion, condition conclusion, preservation
completion, registrar sign-off, independent review, or
`STREAM_ACCESSION_V1` completion event.

The artist/practice profile, five-project collection essay, and seven distinct
object pages remain the current curatorial construction. Their claim-level
source boundaries, immutable-versus-mutable technical distinctions,
923-combinations/924-artworks distinction, 2021/2022 Phototaxis source
conflict, transparent non-market descriptors, and no-rarity/no-value posture
remain unchanged. Full package regeneration, validation, commit, push, exact
CI, specialist review, and independent exact-head approval remain required.

## 2026-08-02 - 923 EMPTY ROOMS edition-language correction

Independent exact-head curatorial review of `7893dd9` found that the machine
object record's phrase “Public edition: 924 unique artworks/tokens” exceeded
the source boundary already enforced in the research dossier and public
scholarship. Art Blocks and Bright Moments report an edition size of 924 and,
separately, describe 923 unique rooms or combinations; the reviewed sources do
not explain the relationship between those figures. The object record now
preserves those two source statements separately, identifies the accessioned
work only as native token `#713`, and adopts no reconciliation theory. The
exact checker has been updated to require that source-limited formulation.

The object payload SHA-256, envelope Keccak content commitment, and governed
release manifest were regenerated after the correction. Targeted Casey
validation, commitment refresh check, full Museum/Casey validation, all eight
Casey dossier-control tests, deterministic-manifest check, and whitespace
check pass locally. The correction requires a new committed head and complete
fresh exact-head CI and independent review; no approval of `7893dd9` carries
forward.

## 2026-08-02 - Casey generic-schema and raw-receipt evidence remediation

Advisory GLM review of `ff8fd6b` found two valid documentation-control issues:
the Casey control note repeated its immutable-evidence paragraph, and the
nominally generic public-inventory schema required exactly seven entries. The
duplicate paragraph is removed. Public-inventory and transaction-provenance
schemas now accept arbitrary non-empty Museum lots while generic semantic
checks enforce object uniqueness, transfer-count equality, exact receipt-log
projection, and one museum-receipt event per object. Behavioral tests exercise
a valid one-object schedule and reject count and log mismatches.

Independent Einstein review of the same head demonstrated that a Casey object
record's contract, token ID, and CAIP-19 could be changed coherently and
recommitted without being compared to the accession lot. It also found that
the `direct_rpc_verified` receipt assertion retained conclusions but not the
raw provider response bytes and acquisition metadata. Both findings are
accepted. The dossier now retains and content-addresses the exact
`eth_getTransactionReceipt` response for transaction
`0xbdde33b32d4b70335b10cbd37c0b00a027844f14c900d82aa4f75b7a7b390498`
and a separate request/acquisition artifact identifying the provider,
transport, method, parameter, client, HTTP result, byte hash, and limitation
that this is one-provider evidence rather than an RPC quorum.

The Casey validator decodes all nine receipt logs, requires seven ERC-721
`Transfer` logs and two `Approval` logs, and joins every transfer's contract,
token ID, source, destination, and log index to the accession identity
schedule. It then joins that schedule bilaterally to the formal gift
authorization, provenance schedule, seven work records, visual-observation
record, and public inventory. The raw receipt and acquisition artifacts are
also bound in the provenance record, preservation manifest, lot, and seven
object fixity fields. Mutation tests now prove rejection of a coherently
rewritten object identity, an altered raw transfer token, and altered RPC
request metadata. The original source limitation remains explicit: the raw
receipt proves Ethereum event/custody facts, not donor identity, legal title,
rights, tax treatment, or accession completion.

This remediation invalidates all earlier PR #10 exact-head approvals. Package
and repository manifests, CI, specialist bots, and independent reviewers must
all run again on the next committed head before merge.

## 2026-08-02 - Casey accession substantive finalization checkpoint

The Casey lot is no longer represented as an intake dossier awaiting a future
reviewer. The current candidate makes and records the Museum's decisions:
title to the seven tokens and the donor's full transferable interest is
accepted; Casey REAS's copyright remains separate; the object-specific Art
Blocks metadata supports the complete conditional CC BY-NC 4.0 Museum-use
matrix; the seven objects and lot are accessioned; and the curatorial,
registrar, condition, technical, display, and preservation findings are stated
in final public and machine-readable records.

The technical conclusion is `pass_with_conditions`. Exact token/custody
identity and retained metadata fixity are green. The official generator routes
were available and all seven produced changing output, so generator, render,
dependency, behavior, documentation, and preservation findings are amber
rather than red. They are not green because the Museum has not yet retained
self-contained generator/dependency packages, complete interaction evidence,
or two-environment reproducibility. Those are concrete active collection-care
actions; `technically_verified`, `preservation_complete`, and unconditional
`display_ready` remain later stricter states without reopening accession.

The package now includes an accession certificate, title/rights determination,
technical/condition review, curatorial decision, lot-level rights schedule,
seven reviewed rights statements, seven reviewed condition reports, executed
object-level title bindings, exact on-chain custody paths, a research-note
resolution addendum, and a deterministic finalization script. The finalizer is
idempotent and `--help` is non-mutating. Generic validators now fail closed on
multi-object custody joins, malformed duplicate projections, malformed visual
frames, and retention contradictions. Casey-specific controls reject any
reversion to intake status, unspecified rights, placeholder title material,
or a pending preservation list.

Local verification at this checkpoint is green: full Museum/Casey validation,
bootstrap validation over 276 JSON files, fetch guard, deterministic manifest,
whitespace check, Python compilation, and 59 unit tests with one expected
Windows named-pipe skip. After final record generation, the deterministic
release manifest commits to Keccak-256
`0x6480dbc430cf80f2f499fd1898892d1597918913ea3b2f0027a57e7340cb28f9`
and SHA-256
`5bf026405e3c6de8755ad1331151c56d0f18e3ff9417f6d7087f0593db2df37a`.
Independent technical review, immutable exact-head URLs,
PR bots, CI, and maintainer review must target the new committed head; earlier
approvals do not carry forward.

## 2026-08-02 - Exact technical facts and chronology correction checkpoint

Exact-head registrar review of commit `05eb786b4ed1ac5f8093cff8f038d5f2923b010d`
rejected two residual contradictions: invented millisecond offsets in the
accession event chronology and canonical discovery pages that still described
the superseded intake state. Both are corrected in the next candidate.

The accession certificate now retains the Ethereum receipt at
`2026-08-01T13:25:47Z`; acceptance, acquisition, and title passage share the
actual `2026-08-01T22:55:00Z` institutional timestamp; and the later reviewed
custody registration is dated `2026-08-02T06:30:00Z` while binding the earlier
source occurrence explicitly. The generic validator permits co-temporal events
but still rejects time moving backwards. No administrative timestamp is
presented as the time of the on-chain transfer.

The technical record now binds each exact generator-response SHA-256,
dependency version, and complete source-reviewed interaction map. For 923 EMPTY
ROOMS, the retained population and reviewed generator establish 924 invocations
numbered 0–923, separate invocation-zero code `999999`, the documented 1–923
combination sequence, and #713 code `555536`; no artistic meaning is assigned to
invocation zero. For Ex Nihilo (Cosmos), the record preserves the generator's
lowercase `r`/`b` implementation and duplicated lowercase comparisons against
the platform's uppercase `R`/`B` instructions as an amber behavior/documentation
discrepancy. Mutation tests reject changes to hashes, dependency versions,
controls, automatic behavior, count structure, and discrepancy disclosure.

The top-level README, repository index, standards crosswalk, and collection
essay now state the completed accession and distinguish it from still-active
software preservation. The governance basis separately binds the authenticated
Wave API `drop_type=WINNER` observation to the reviewed governance register and
states that rating totals do not determine effect.

Local verification after these corrections: Casey dossier validation, bootstrap
validation over 276 JSON files, full control-plane validation, 48 generic tests,
and 11 Casey tests pass; the only skip is the expected Windows named-pipe test.
The finalizer is idempotent.
The corrected deterministic release manifest commits to Keccak-256
`0xd9a06e653d2124c93e2ab14f3d8699c7fed2589ed8fa2d8e60592eabb722c37b`
and SHA-256
`771414c47e784d2a93a1d484481ad19a0dec8e2448661a63486fad56412f7383`.

A separate durable Codex task, `019fc14e-8e9a-73a3-8213-2f4eddc077bf`, is
building the Museum section in the 6529 Evolve monorepo from fresh remote main.
Its scope is a GitHub-release-backed public Museum interface with immutable
manifest verification and a source adapter designed to switch to Ethereum
records later, followed by PR bots, maintainer merge, and post-merge validation.

## 2026-08-02 - Immutable and append-only release-hardening checkpoint

The candidate now pins every GitHub evidence URI inside committed Casey record
payloads to exact source commit `823586e89c365dff26ef598140ef856f96dcd501`;
only envelope discovery URIs remain live. The final validator rejects mutable
`blob/main` and `tree/main` payload evidence links. Rights amendments,
condition reassessments, and object state transitions are append-only,
deterministically identified, and linked to the assertions they supersede.
The completed accession cannot be rewritten by the legacy intake commitment
refresher; that tool now refuses the operation and directs maintainers to the
reviewed finalizer and full validator.

The accession register finalizer is revision-generic and idempotent. It creates
a successor only for a material payload change, preserves prior amendment
history, records the real `2026-08-02T06:30:00Z` revision-three construction
time, and leaves an existing review intact when the payload is unchanged. A
generic control rejects current revisions constructed before their latest
supersession and rejects incomplete or unordered revision histories.

The Casey authority validator now requires exactly the adopted Art Blocks
preapproval `1052156` and Donation Acceptance Policy `1052812`, once each,
including their decision, drop, serial, and source identities. Mutation tests
prove that substitution with another valid Wave winner, omission, and
duplication all fail closed. Additional malformed-input tests cover missing
evidence paths, null reviewers, empty object histories, mutable evidence URLs,
and unhashable accession/provenance identities without validator crashes.

The public collection essay, canonical repository index, and dated research
record now distinguish the historical intake state from the completed
accession. The rebuilt 175-file Casey package commits at
`sha256:e76f18901101efda51361bda30ce22b57a87b9d60e1c21bd4ed2c66c1b41a22d`.
The final hardening pass additionally binds the reviewed title instrument bytes
across the lot, certificate, title-passage event, seven object records, and
seven rights records; binds every condition report to the controlled visual
observation bytes; rejects malformed stewardship-action entries; makes public
page finalization assert the completed state; and removes the obsolete
intake-stage validator and its dormant test corpus. The deterministic Museum
release therefore commits at Keccak-256
`0x072e076dad777042af9bae7569ce3035cd0abeb892d6623949333e6e1deb4eea`
and SHA-256
`217b2597f2a687c8c00b9fcde6fda99402f838e277f327597b0eab3251d00fdd`.
The CI-equivalent discovery suite passes 96 tests with one expected Windows
named-pipe skip; full Museum/Casey validation, package verification, fetch
safety, compilation, deterministic-manifest checking, and whitespace checking
also pass. Independent reviewers Turing (`019fc04f-6d34-7242-992f-3de8ff2b6346`)
and Einstein (`019fc04f-7397-7a30-86b0-65fe1944f27d`) approved exact committed
head `514cb18aee37b0d04c3eeb59703b411ea34f6bf9`; both recomputed the title and
visual-observation byte joins and found no release blocker. The register review
records Turing's documentary-QA approval at `2026-08-02T08:39:53Z`, bound to
payload SHA-256
`0bd254e59ae0dfb60018914c8df55ab7aa76317ac9dfc520737430f5f731409f`.
Adding that review envelope does not change the reviewed register payload; it
does produce the final repository release commitments: Keccak-256
`0x5c9471e01cb0b4b0a84424388df3be3e0214d839ee48db87cfc05f0a3f61d2b2`
and SHA-256
`e459c8e3bf4f19263b50cd27c8481078de85dee1a719715491fdd58d0dd5e12b`.

## 2026-08-02 - Final factual-integrity remediation checkpoint

Luna's exact-head variance review identified seven remaining documentary
integrity defects after the earlier approvals: custody had been mislabeled as
an offer; one certificate link did not bind the current accession-lot bytes;
the descriptor ledger still said review was pending; INDEX statuses
contradicted reviewed records; preservation actions admitted null entries;
generator findings came from finalizer constants rather than an independent
evidence object; and records retained a research head superseded by the
923/924 correction.

The next candidate resolves all seven in substance. Object lifecycle histories
now begin offered only when the donor declaration substantiates the offer, at
`2026-08-01T22:55:00Z`; the earlier Ethereum receipt remains a separately dated
custody fact. The acquisition certificate binds the exact accession-statement
bytes by immutable Git blob URI and SHA-256. The descriptor ledger is
`complete_reviewed`, records two exact-head reviewers and five per-output
approvals, and is enforced by the dossier validator. INDEX labels now match the
reviewed records. The accession-lot schema closes and types the preservation
manifest, and Casey validation requires the exact four substantive stewardship
actions, so null or placeholder substitution fails closed.

Generator findings now originate in the separately retained,
manifest-bound `evidence/casey-reas/generator-observations.json` transcript.
The finalizer and validator load it independently; the validator also pins its
reviewed SHA-256 and requires every object and condition report to bind that
exact transcript. The transcript expressly preserves the absence of raw
generator bytes and therefore does not overstate autonomous preservation.
Corrected art-technical and on-chain research bytes are hash-bound at commit
`951f5afb95c511adaf879d017c662046ff6365b5`; superseded head
`9f38bd4ba5f779540eabf2dfce019cc1382561e2` is rejected in canonical payloads.

Focused negative controls now cover false offered chronology, an unhashable
accession-lot citation, null preservation actions, mutated generator evidence,
and a cleared descriptor review. Sixty-five focused tests pass with one
expected Windows named-pipe skip; the 175-file Casey package verifies with
SHA-256
`2b2e7ce8897688fa8fde9137cf8f0c361e420d0799b6fbb9b6bfb5fa4d7c6299`.
The candidate deterministic release before the final Git-blob URI hardening
committed at Keccak-256
`0xe5325c93e7bc12910909af1399551c95e3d2829a6b7ee5b0bfc03795694cd3cf`
and SHA-256
`36e069cbb1e9c20b000922605f8093907c9a8db560006b3c179fb43c13174471`.
These values are retained as an intermediate checkpoint, not the release
authority. The current commitments are always the values in
`release-artifacts/latest/record-manifest.json` and must be approved against the
resulting exact head.

## 2026-08-02 - Post-accession diligence and final completeness remediation

The final audit rejected three forms of apparent completion: a Casey section in
the on-chain migration specification still described intake-stage gates; the
live ACCESSION_LOT and WORK_DESCRIPTION schemas admitted undeclared nested
fields; and one historical control-plane WIP note was omitted from the index
and still said the canonical register did not exist. The current branch
corrects those source-of-truth defects rather than treating them as future
review work.

Casey record `6529NM.2026.001.DILIGENCE-01` now documents the Museum's final
post-accession title, custody, token-approval, encumbrance, and point-in-time
exact-address sanctions review. Its twenty-two-file evidence package retains
nineteen exact JSON-RPC responses and brackets the contract-read window at
Ethereum finalized block `25,666,454`, hash
`0x03f4728f9ae5949d30d0b3217a4934f3a6bfa64145ac8b97a10ff809e0365cce`.
All seven owners and the ENS resolution match the Museum address; all seven
token-specific approvals are zero. The official OFAC UI screen passed a known
listed-address positive control and returned no exact match for eight
lot-related addresses. The record preserves the limits: no identity or fuzzy
name verification, 50 Percent Rule analysis, transaction tracing, legal
opinion, operator-for-all review, or claim about future state.

The existing public title declaration is treated as the executed institutional
title instrument for the user-authorized full gift, completed delivery, formal
acceptance, and accession. No donor-signed deed or private annex is invented.
The unused optional restricted-annex stub records only that no separate private
annex exists; it does not reopen title. The original gift and accession dates,
records, and hashes remain unchanged. Exact final commitments are intentionally
deferred until independent review, complete local validation, governed PR
checks, and merge.

Independent substantive reviewer Peirce
(`019fc237-73ed-7b33-85a2-cd65cbd207a8`) approved exact constructed commit
`ffd2cf34b66571a9617dc273037e3cf7bc8670c0` at
`2026-08-02T11:35:27Z`. The reviewer recomputed the twenty-two-file
manifest at
`sha256:8770ca3f6a7591c4548a72c18f410bb2e51fa1862d1921d6cd800ffa355b6edd`,
verified all nineteen raw RPC response digests and the exact custody/approval/
ENS/finality results, confirmed the eight OFAC no-match observations and
positive control, and found the title, annex, copyright, and residual-risk
statements consistent with the accepted full-gift record. No substantive
correction was required. A separate schema reviewer exhaustively rejected
unknown-field probes throughout the live accession-lot, object, provenance,
and diligence structures; its preapproval hold was limited to the then-pending
review envelope and two now-corrected test-message assertions.

## 2026-08-02 exact-block evidence correction

PR #16 merged as `b161938bceb80b3c14309e9b0ef6606eff51e63a` at
`2026-08-02T12:07:44Z`. When completed reviewer tasks were closed after merge,
an earlier adversarial report surfaced a real contradiction inside the raw
custody-audit JSON: contract calls had used a second provider's moving
`finalized` tag, while two raw fields described the reads as block-pinned and
same-block. The public Museum note and governed diligence record had already
limited the conclusion to a bracketed finalized window, but the raw evidence
overclaimed its method. Website production briefly refreshed to the 199-entry
`b161938...` manifest; final sign-off was immediately withheld.

Construction moved to `codex/casey-exact-block-evidence`. A fresh read-only
acquisition now anchors finalized block `25,667,060`, hash
`0x01dc7575349d0893386928c218b64a11b8d71e42015b1995bafa7d65e05084e3`,
timestamp `2026-08-02T12:00:23Z`. The head provider returned that same
finalized number and hash before and after the observation window. Every ENS,
`ownerOf`, and `getApproved` read on the call provider used an EIP-1898 block
selector containing the exact hash with `requireCanonical: true`. The new
custody-audit SHA-256 is
`sha256:ed6483d632cbe8c5c72cd395395d698f4e2100e5fb90b242ef39c4efca31b76e`;
all seven owners and ENS still match Museum custody and all seven token-level
approvals remain zero.

The correction also adds independent reconstruction of all nineteen canonical
request digests, exact raw-response IDs and bytes, safe-fetch byte bindings,
EIP-1898 selectors, block responses, ABI address words, CAIP-19 identities,
owners, approvals, and summaries. OFAC validation now pins all eight exact
address/role pairs plus the complete CHATEX/CYBER2/SDN positive control and
detail ID 33854. Diligence manifest traversal now rejects symlinks, Windows
reparse points, and non-regular entries. The replacement twenty-two-file
manifest is
`sha256:5ff2fc3f7d312c889fc05c0fe8f1a79a18880ed84da4cd43b4b7b64c0b204510`.
Revision 2 is intentionally `constructed` pending a new exact-commit
independent review; no PR #16 approval is reused for the changed evidence.

Independent chain/evidence reviewer Poincare
(`019fc278-cbf1-75c1-b630-41483c6ae4df`) and independent control-plane
reviewer Planck (`019fc278-ccbc-73b0-9bbc-9f333296cb6b`) both approved exact
constructed commit `b89604ef1967579241fa72152cf65d92ef3e6151` at
`2026-08-02T12:54:40.157Z` and `2026-08-02T12:52:54.647Z`, respectively.
The primary review envelope binds payload
`sha256:c8ad08661746f5c9f8a0522e2313ea9c6592ea15164520b4f47d0fea497f1513`.
After the approved construction, the review envelope and pending-to-reviewed
labels changed, followed by PR-review hardening of ABI padding validation,
nested-manifest inventory, amendment-history schema enforcement, unsafe-path
and CLI tests, runtime declaration, validator error clarity, and exact-block
index wording. No acquired evidence, RPC method or selector, raw response,
object result, OFAC observation, or museum conclusion changed.

## 2026-08-02 - Public Museum experience and curatorial reset

The production Museum frontend was re-audited against the actual visitor
experience rather than release transport alone. It is a functioning registry
browser, not an acceptable museum: it resolves records but presents no artwork
media, omits the public Casey accession dossier, foregrounds counts/status/JSON,
confuses donation-preapproved scopes with Museum holdings, and presents Keys
and Gates as text despite being a visual selection program. The source adapter
follows moving `main`, fetches Markdown and JSON only, does not normalize
`records/accessions/**/public/*.md` into public routes, has no typed object-media
model, and deliberately omits Markdown images.

`docs/public-museum-experience-standard.md` is the replacement product and
implementation standard. It makes the artwork encounter primary; defines
visitor and institutional information architecture; specifies object, artist,
project, gift, program, exhibition, story, policy, search, media, IIIF, live
generator, rights, provenance, accessibility, performance, security, SEO, and
release behavior; and uses the Casey gift and Keys and Gates as required launch
exemplars. The release boundary is now 200 entries with Keccak-256
`0x101e83c65f913ea6faf1db4c184845fa8bad878497edcaf58096de6f14fa77a5`
and SHA-256
`sha256:aadb082ea555a3b29a5f39dc54a189f3876f91c6ec8089f084cee71168c606a0`.
These are local candidate values, not merged release authority.

The curatorial audit also rejected the existing Casey artist/practice profile
and collection essay as final public scholarship. They are careful accession
research summaries whose structure is controlled by source qualifications and
technical caveats rather than sustained art-historical argument. A user-supplied
five-minute comparison produced an 8,576-word, fifteen-section monograph; that
result is now treated as a floor, not a target. The persistent third lane is
recorded in `notes/wip/2026-08-02-curatorial-writing-redo.md` and owns a finished
Casey monograph, separate project essays, a major seven-work collection essay,
a full donation narrative, seven object entries, and a separate conservation
layer. Evidence must support that writing without becoming its subject.

All 119 repository tests pass with one expected Windows named-pipe skip. The
301-file bootstrap, complete Museum validator, network fetch guard, twenty-two-
file Casey diligence package check, and deterministic 200-entry manifest check
also pass. No frontend code, Casey media bytes, IIIF manifests, or replacement
curatorial texts have yet been merged or deployed; this checkpoint defines and
validates the required redo rather than claiming its implementation.

### 6529-native visual-system correction

The user identified a further release failure: the Museum page does not look
native to `6529.io` and instead uses generic generated-product styling. The
replacement standard now makes visual-system fidelity an absolute launch gate.
The Museum must build from the frontend's actual Montserrat typography, black
ground, white/iron hierarchy, primary-blue accent, global layout/sidebar,
desktop/mobile navigation, spacing, focus, breakpoint, and motion conventions.
Museum differentiation must come from artwork scale, sequence, editorial
pacing, and narrowly justified viewing primitives, not a detached “museum”
theme, oversized serif, rounded-card system, badges, gradients, glass effects,
or dashboard composition.

The exact frontend audit boundary now includes `styles/fonts.css`,
`styles/globals.css`, `tailwind.config.ts`,
`components/layout/WebLayout.tsx`, `components/layout/sidebar/**`,
`hooks/useSidebarSections.ts`, `components/navigation/BottomNavigation.tsx`,
and the existing art surfaces under `components/the-memes/**`,
`components/memelab/**`, and `components/nextGen/collections/**`. The
frontend worker must publish a visual-fidelity matrix, list reused foundations
and justified extensions, and return side-by-side desktop/mobile captures plus
computed-style evidence before product acceptance. The prior 200-entry
candidate manifest commitments above are obsolete because the governed
frontend standard changed after they were generated; new candidate commitments
must be generated only after the current documentation and curatorial edits
stabilize.

### Timeboxed production rescue directive

The user set a hard three-to-four-hour maximum for replacing the embarrassing
production Museum experience while AFK. The authorized release sequence is:
implement the smallest complete non-embarrassing art-first and 6529-native
release in `6529-Collections/6529seize-frontend`; raise and iterate its PR
with all configured bots and required CI; merge under the existing rules;
deploy the exact merge to staging; retain desktop/mobile E2E evidence; promote
the exact verified release to production; repeat the E2E suite in production;
then begin a second improvement sweep against the full public-experience and
curatorial standards.

The rescue release may publish verified existing interpretation while longer
replacement scholarship completes, but it may not fabricate text, media,
rights, status, or technical behavior. Its minimum visitor outcome is actual
Casey art at meaningful scale, an art-led home and holdings collection,
readable Casey gift/accession and seven object routes, native 6529 visual
grammar, corrected mobile overflow, governance/JSON demoted to supporting
evidence, and honest live/fallback labeling. Keys and Gates remains selected
and unminted and must never be presented as a holding. The frontend lane has
been authorized to complete PR, controlled merge, staging deployment, staging
E2E, production deployment, and production E2E without waiting for routine
approval. Finished long-form scholarship and deeper visual refinement continue
immediately after the rescue release as sweep two.

### 21:29 UTC verification and editorial state

- The first complete long-form Casey package now exists in WIP: a 12,557-word
  artist monograph, five project essays, a 4,055-word seven-work collection
  essay, a 2,557-word gift/accession narrative, seven object entries, and a
  4,990-word source-and-chronology control matrix.
- These files remain withheld from the canonical public release while the
  constructor/reviewer correction cycle runs. The first project-essay
  cross-review returned substantive revisions rather than a ceremonial pass;
  all findings are recorded in
  `notes/wip/casey-curatorial-drafts/editorial-review.md` and returned to the
  original authors.
- `python scripts/bootstrap_validate.py` passed at 21:29 UTC with 301 JSON
  files checked while the manuscript package was present.
- The production-rescue frontend is frozen to a coherent art-first slice. Its
  remaining local gates are runtime activation of the strict atomic Casey
  publication adapter, type/test completion, and retained desktop/mobile
  visual evidence before PR review.

### 22:30 UTC public-scholarship promotion checkpoint

The complete Casey publication package has passed independent editorial review
after substantive revision: the artist monograph, seven-work collection essay,
gift narrative, five project essays, seven object entries, and the source and
chronology matrix are all accepted for first release. The accepted manuscripts
are promoted deterministically into the accession's canonical `public/` tree by
`scripts/promote_casey_publications.py`; `scripts/bootstrap_validate.py` now
fails closed if a canonical publication diverges from its accepted manuscript.
This turns the editorial package into reproducible publication source rather
than leaving it as untracked prose or a hand-copied website artifact.

The generated public tree contains sixteen upgraded publications. Local
promotion and bootstrap validation pass with all 301 JSON records checked.
`INDEX.md` and `README.md` now expose the human-readable gift narrative,
project essays, object entries, artist and collection writing, and supporting
research apparatus directly rather than forcing a visitor to discover them
through control-plane records. The release manifest and full package/test
matrix remain to be regenerated and run only after this source boundary is
final; this checkpoint does not claim a merge or deployment.

The finalized local candidate now passes deterministic promotion, bootstrap,
full Museum/Casey semantic validation, the 175-file immutable Casey package
replay, the focused public-page binding regression, manifest idempotence, and
whitespace validation. The complete 119-test run reached one obsolete literal-
sentence assertion after all substantive validators passed; the generated
publication was corrected to preserve that existing assertion, and its focused
regression then passed. Hosted CI will rerun the entire matrix from the exact PR
head. Candidate release commitments are
`sha256:f115c92ec0c02a3d0ffb57b0688503a8ed979cef98749cd736ea04c23314ef0e`
and
`keccak256:0x0143e12b323e7171dc2f4d6233e4cab6e7ec0d3b8542077dca179d814342c523`;
the Casey package SHA-256 is
`4251581350afdee29e67c93e0da9b561d8da56f0382526b9306e7104d9e166be`.
These remain candidate values until governed merge to canonical `main`.

### 2026-08-03 production Museum frontend release checkpoint

The art-first rescue and its second publication sweep are now merged and live
in `6529-Collections/6529seize-frontend`. [Rescue PR #3550](https://github.com/6529-Collections/6529seize-frontend/pull/3550)
merged as `bd0983475802c8a742a1f52416fe480285ab1960`. [Second-sweep PR #3551](https://github.com/6529-Collections/6529seize-frontend/pull/3551)
merged as production main `5acf2f5f85531a0970cd6ba1fd8988f762923865`;
its final reviewed head was `b42e30880aee2792f2b133635d42ed368a3cd997`.

The second sweep publishes the canonical gift narrative, five project essays,
and the visitor-facing *Casey Reas: Sources and chronology* research record as
part of one strict atomic Museum publication. It also makes the gift open with
the first three governed artwork stills, retains exact-commit source links,
keeps live media sandboxed with a timed recovery to the still image, and fixes
the production read-only RPC/session-storage test harness. A final review fix
makes source-matrix section projection ignore heading-like text inside Markdown
fences and fail closed when its exact public boundaries are not unique.

Staging composition `156e2d0c3134d96d78a14b110f5006b57873268d`
embedded the exact production candidate. [Staging deploy run 30779714023](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30779714023)
passed exact HTTP-version verification; automatic manifest-bound [staging E2E
run 30780357100](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30780357100)
passed; and the retained Museum staging sweep passed 14/14 desktop/mobile
routes, all 390-pixel overflow checks, governed media, source links, dossier
disclosure, and live-recovery behavior.

[Production deploy run 30780811939](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30780811939)
completed successfully for exact main
`5acf2f5f85531a0970cd6ba1fd8988f762923865` and produced release
`fe-production-20260803T030417Z-5acf2f5f8553`. Production `/api/version`
matched that SHA three consecutive times with `stale:false`. Exact detached-main
live validation passed all 11 declared production packs (73 tests), core smoke
14/14, WCAG/i18n 6/6, and the retained Museum sweep 14/14 including
desktop/mobile routes, 390-pixel no-overflow, governed art, immutable source
link, dossier, and live recovery. The validation bundles uploaded with the
release are identified as `production-pack-evidence-5acf2f5f`,
`production-companion-evidence-5acf2f5f`, and `production-5acf2f5f`; the
approved S3 copies were read back with SHA-256 metadata.

The current `PRODUCTION: OFF` serialized manual-fallback path has no sanctioned
automatic Production E2E trigger: the manifest-bound workflow is Release-Bus-
only and rejects invented train inputs. The exact detached-main packs above are
the truthful production E2E substitute for this release. The exact
`test:e2e:surface-matrix` command also passed with 26 tests green, 22 intentional
project skips, and zero failures. This disposition is release-specific and does
not create a fallback precedent for later Museum releases.

Final sign-off passed after the deployment manifest's mandatory 30-minute
release-captain checkpoint from 03:26:15 through 03:56:18 UTC. The final sixteen
minutes included thirty-three consecutive polling observations from 03:40:17
through 03:56:18 UTC; every observation retained the exact served and announced
frontend SHA, returned no stale response, and kept the Museum route healthy.
Final atomic readback found
frontend main and live production at `5acf2f5f85531a0970cd6ba1fd8988f762923865`,
canonical Museum main at `04856bc3d137cc2a74a8cf15f068e02d3d026038`,
all seven representative Museum routes at HTTP 200, zero active release actors,
and both Release Bus lanes deliberately `OFF` and changeable under the recorded
fallback controls. The completed manifest validates with no holds or warnings;
its redacted evidence, release report, and watch record were written to the
approved S3 release prefix and read back with SHA-256 metadata.

### 2026-08-03 Open Museum public-record implementation directive

The founder directed the Museum to make a foundational operating idea visible
on the public site: the GitHub repository is not only inspectable but publicly
cloneable and group-editable through pull requests. Anyone should be able to
read the source and revision history and propose a correction, stronger
evidence, deeper scholarship, improved accessibility, or technical and
preservation work. Review and deterministic validation protect the published
record without closing its construction to the network.

This repository phase is explicitly intermediate. Our Fall 2026 goal is for
every admitted Museum record—from governance decisions and policies to
accessions, provenance, rights, preservation events, and later corrections—to
have an on-chain commitment and append-only lineage in a custom contract, with
large documents and media on content-addressed storage. The website remains a
replaceable display and interpretation layer rather than the sole location of
institutional memory. The target is not evidence that a contract is
implemented, audited, deployed, activated, or migrated.

The implementation contract is retained in
`notes/wip/2026-08-03-open-museum-public-record.md`. The Museum repository lane
will publish a governed human-readable statement and contribution guide. The
frontend lane will add the complete idea to About and Sources, a concise
version to the home experience, and a quiet exact-source/contribution colophon
to every Museum page family. Exact-source links bind the active immutable
source commit; contribution actions target only validated canonical repository
paths. The repository lane is gated by PR review, merge, manifest, bootstrap,
fetch-guard, unit-test, and full-validator checks. The frontend lane is gated
by PR review, merge, rendered review, staging E2E, production deployment,
production E2E, and the final rendered-product polish sweep. Both lanes bind to
the same reviewed source state; frontend qualification does not imply contract
deployment or migration.

### 2026-08-03 Museum publication copy-desk checkpoint

The public Museum corpus has completed a sentence-level copy edit across the
Open Museum statement, on-chain transition, contributor guide, curatorial
publication standard, Casey Reas artist and collection essays, gift narrative,
five project essays, seven object entries, curatorial review, and public gift
authorization. The edit removes repeated synthetic antithesis, process
narration, and software-product language while preserving evidence, citations,
rights, provenance, accession status, technical condition, and deployment
boundaries. Adopted policy transcriptions remain verbatim.

The retained Casey manuscripts and sixteen promoted public publications are
reproducible and pass the publication promotion check. Local validation passes
119 unit tests with one intentional Windows skip, the fetch guard, 301-record
bootstrap validation, Casey snapshot verification, diligence manifest check,
full Museum validation, and deterministic manifest verification. The candidate
release remains 213 entries with SHA-256
`sha256:0534cdbe0ffac082c9a37ae3fcf95eb9eea46aa36511bb48978afb22f5cbc246`
and Keccak-256
`0x39fc02bbf1f66fd60adea9ca54b0ee8e079cade31dc69e1e796544ab34dd8cce`.
These values remain candidates until the governed source pull request merges.

The frontend copy edit is implemented in a separate focused branch. About now
leads with mission, governed manuscripts carry their own argument, source and
revision information is treated as a quiet colophon, and the Methods page
presents adopted policies, standards, research methods, on-chain designs, and
technical specifications as a curated source index. Complete technical sources
remain public without being reproduced as visitor-facing essays. Frontend
focused tests, changed lint and typecheck, diff checks, and React Doctor 100/100
pass before source activation and release qualification.

### 2026-08-03 Museum publication exact-head review follow-up

The source copy edit is complete. Exact-head review added five precision
corrections before release: the on-chain transition now defines the
`6529NM_RECORD_MANIFEST` inventory, canonicalization, hashing, ordering, and
contract-export invariant; machine-record copy corrections require an
append-only amendment carrying `supersedes`; chain-native and off-chain receipt
paths are distinguished; the *{Software} Structures* chronology cites Reas for
the 2001 invitation and the Whitney for the 2004 public launch; and generative
trait analysis is bound to the Museum's published NextGen-compatible method,
source snapshot, configuration, and deterministic result set. Four leading
token numbers were recast as normal paragraph prose without changing their
identifiers. Governed release remains pending the refreshed manifest,
exact-head validation, and review readback.

The corrected source tree then passed manuscript promotion parity, bootstrap
validation across 301 JSON files, 119 unit tests with one intentional Windows
named-pipe skip, the network fetch guard, Casey snapshot verification, the
22-file diligence inventory, full Museum validation, deterministic manifest
verification, and the Windows-safe diff check. The refreshed 213-entry
candidate manifest has SHA-256
`sha256:02c0c65f48017156094221aed490915c853dbbcac12b713b43d8aebece2da0fa`
and Keccak-256
`0x9c276bcbfcc142e6933aa3c3f337425398b3e2c1fde059351f6221debad7a4e3`.
These commitments remain candidates until the reviewed source pull request
merges.

### 2026-08-04 institutional-practice source package

The Museum has completed the research and editorial draft for *A field of
practice*, a comparative study of fourteen institutions and institutional
systems: the Met, Getty, MoMA, the Whitney, Tate, Centre Pompidou, SFMOMA, the
Guggenheim, ZKM, Ars Electronica, Rhizome/New Museum, Serpentine Arts
Technologies, the V&A, and LACMA. The package contains an introductory essay,
fourteen profiles, a primary-source register, and a revised Museum scholarship
and editorial standard.

An adversarial factual and prose audit materially changed the first draft.
Every profile now carries primary-source links beside factual claims, examines
a named work or project and a longer research or conservation source, separates
institutional self-description from demonstrated practice, and ends with
specific Museum requirements and limits. The audit corrected MoMA's
exhibition-history completeness claim, Rhizome's May–June 2026 Conifer service
transition, and a Centre Pompidou URL that resolved to a different artwork. It
also removed comparative rankings, prestige language, repetitive antithesis,
and generic technology rhetoric.

The source register records displayed titles, dates shown, source types, access
date, and evidentiary use. Its current 114 unique links pass the local hard-link
audit with no HTTP 404 or server-error response. The package test enforces exact
profile inventory, common publication control, named cases, claim-level links,
profile-to-register source reconciliation, direct HTTPS sources, and selected
editorial prohibitions. Full repository validation, manifest generation,
governed source review, and frontend publication remain pending.

### 2026-08-04 institutional-practice PR #22 review correction

The governed source review correctly found that the comparative essay's link
to Centre Pompidou's *Icône* object record was absent from the source register.
The record was reverified as Vera Molnar, *Icône*, 1964, and registered with
the exact catalogue functions for which the essay cites it. Source
reconciliation now covers the comparative essay and all fourteen profiles;
the register invariant is exactly 114 unique primary-source URLs. Profile
publication dates now validate as ISO dates so later additions do not inherit
the first release date. Rhizome's historical editorial path and archive root
were separately rechecked at HTTP 200. Serpentine's `1.1.0` version remains
correct because its revision history records a substantive hostile-audit
revision after the initial draft.

### 2026-08-04 institutional-practice PR #22 second review correction

The second exact-head review separated four dates and states that had been
compressed in the draft: Tate's Intermedia Art microsite dates (2008–2012),
its Conifer capture dates (November 2019–February 2020), Conifer's completed
May 2026 subscription closure, and its planned June platform replacement. The
current Conifer landing-page notice remains separately cited. A Met grammar
defect was corrected. The publication validator now extracts HTTP as well as
HTTPS Markdown links and rejects any registered public source that is not
HTTPS.

The review request for self-declared immutable edition URLs was not adopted.
The canonical frontend already constructs each exact-commit GitHub source URL
from the verified publication identity. Writing a future merge SHA into its
own manuscript would be circular and would immediately stale on correction.
Pre-publication changes are recorded in this append-only ledger and manuscript
revision histories; they do not fabricate `supersedes` relationships to
versions that were never publicly released.

Status amendment: this paragraph supersedes the pending-validation statement
in the initial 2026-08-04 institutional-practice entry above. The corrected
tree passed the six institutional-publication tests, bootstrap
validation across 301 JSON files, full Museum validation, the network fetch
guard, Casey dossier validation, and the current twenty-two-file Casey
diligence inventory. Deterministic regeneration produced a 230-entry candidate
manifest with SHA-256
`sha256:7ae561a27b5c3494d3bc81035af506ba5c49501ebb5c73a5535a3a2898c1b416`
and Keccak-256
`0xe71d1d744b2bccf1e2c724ab907a5bcc8e53bbf9befdc8f93b21ff89e76dd93c`.
The values remain candidates until governed PR #22 merges.

### 2026-08-04 expanded institutional-practice study

Production was verified before work began: runtime
`88a4f19885f9ff70a1632bda7255b8091263ee86`, `stale:false`, with the overview,
profile, and source routes returning HTTP 200. Six Luna-max research lanes then
covered digital-native institutions, the global digital field, contemporary
museum scholarship, digital conservation, chain-native adjacent practice, and
editorial/web structure. The orchestrator retained source, selection, prose,
test, and release responsibility.

The source draft now contains twenty-seven profiles, an expanded *A field
of practice* overview, a classified adjacent-chain-native-practice essay, an
expanded curatorial publication standard, and a detailed digital-art
stewardship standard. The deterministic institutional source inventory binds
236 unique HTTPS sources to their citation labels and manuscript paths. It is
generated by `scripts/generate_institutional_source_inventory.py` and checked
in CI.

Selection is evidence-based and confers no ranking. HEK, LI-MA, V2_,
transmediale, ACMI, M+, Nam June Paik Art Center, NTT ICC, Centro Multimedia,
Laboratorio Arte Alameda, Dia, Walker Art Center, and MCA Chicago join the
original fourteen profiles. Platforms, marketplaces, festivals, archives, communities,
private collections, and self-described museums remain separately classified;
no mint, sale, vote, exhibition, wallet transfer, or platform publication is
treated as accession, title, rights, or preservation.

Focused tests, source-inventory idempotence, bootstrap validation across 302
JSON files, the complete 126-test suite, full Museum validation, Casey package
verification, and diligence-inventory verification pass. All 236 cited URLs
were observed. HEAD returned 198 HTTP 200 responses; GET rechecks distinguished
five HEAD-only 404s from two stale citations, which were replaced with current
official Bright Moments and MCA Chicago pages. Bot controls and transport
failures at known official domains are recorded as access conditions rather
than treated as evidence of disappearance.

Deterministic regeneration produced a 247-entry candidate manifest with
SHA-256
`sha256:15056aa38c28ef5662063fd9193d211a59dd03797d543fed57a0b82c497c03d5`
and Keccak-256
`0x48e475c5ff45f183f69b1aa28b3b7d6b1fb50269757d51902b4ade68252eca7c`.
The values remain candidates until governed PR review and merge. The website
remains a subsequent atomic publication and release phase.

### 2026-08-04 living-study and public-corpus editorial checkpoint

The same living institutional-practice study now comprises twenty-seven
profiles, the comparative overview, the adjacent-practice study, the public
scholarship and editorial standard, and the source register. No “second
edition” identity is asserted. Review corrections increased the deterministic
inventory to 237 cited HTTPS sources and kept claim-level source notes in the
public manuscripts.

The editorial standard was applied across the Open Museum statements, Casey
Reas artist and collection scholarship, five project essays, seven object
entries, the gift and curatorial accession narratives, Keys and Gates, and the
institutional-practice corpus. Adopted and historical policy transcriptions
remain unchanged. The Casey retained drafts and promoted public pages are again
byte-reproducible through `scripts/promote_casey_publications.py`; its finished
status and interpretation markers were restated in direct Museum prose without
weakening the validation boundary.

Local qualification passes the 126-test repository suite with one intentional
Windows named-pipe skip, deterministic Casey publication promotion, bootstrap
and full Museum validation, fetch guard, snapshot/package verification,
diligence-manifest verification, and institutional-source reconciliation. The
current 247-entry candidate manifest has SHA-256
`sha256:754acbdc27c5b13beb20cf460c95b0a595d9cdeab6f5ee8ad40395db4319c796`
and Keccak-256
`0xe583d775ff1feb724db2187451d290b167f9155b0f2074983d1f7c5ed72e1204`.
These commitments remain candidates until the governed source PR merges.

### 2026-08-04 final public copy desk

Two independent editorial reviews audited the exact integrated source tree.
Accepted corrections removed residual formulaic contrasts and internal workflow
language, attributed the *Ex Nihilo (Cosmos)* non-repetition claim, restored
`noncommercial` to the computational-research rights statement, separated
chain identity and transfer history from legal title, copyright, and accession,
and corrected the `technically_verified`, `preservation_complete`, and
`display_ready` gate language. The study remains one living publication.

The Casey retained drafts regenerate all sixteen promoted public manuscripts
byte-for-byte. The complete 126-test suite passes with one intentional Windows
named-pipe skip; full Museum validation, publication promotion, the 237-source
inventory, and manifest checks pass. The resulting 247-entry candidate manifest
has SHA-256
`sha256:40065c69a864377d92ed48106c48c2abfd72e2ffd3d1b02f9097a4e08a87393f`
and Keccak-256
`0x63a97f876a08a18fa8062df8e60798bde45598962a483318d9289a71eb9e011c`.
These commitments remain candidates until the governed source PR merges.

The review-bot follow-up added the institutional source-inventory command to
the contributor path, removed consent-sensitive biographical detail from the
Keys and Gates public essay, disambiguated token-number paragraph openings for
Markdown, attributed a live-software capability to artist documentation, added
two omitted profile revision notes, and reconciled the 236-URL availability
pass with the later 237-source inventory. Forty-one focused tests and full
Museum, promotion, source-inventory, and manifest checks pass on the follow-up.
## 2026-08-04 generative-systems analysis checkpoint

The user set a world-class algorithm-analysis ambition for the five Casey Reas
projects in accession `6529NM.2026.001` and directed that the result establish
a reusable standard for any generative-art collection. The durable proposal is
indexed at
`notes/wip/2026-08-04-generative-systems-analysis-standard.md`. It separates
the existing NextGen-compatible trait-prevalence layer from a new generative-
system dossier covering identity, genotype, initial phenotype, performance,
participation, encounter, exact source/seed reconstruction, algorithmic score,
collection topology, causal counterfactuals, conservation, publication, and
reproducibility.

The Casey pilot identifies project-specific analytical cores: *CENTURY* as an
off-screen composition made topologically mutable through continuing slice
state; *Pre-Process* as an exact `8 x 3 x 5` traversal whose 120 combinations
occur once each and whose 100 circles expose one behavior through eight
surfaces; *Phototaxis* as a Braitenberg-derived sensor-motion system whose
accumulated path drawing records speed and permits escape beyond the nominal
world; *923 EMPTY ROOMS* as a 923-state combination-with-replacement system
whose colorform field is converted through RGB displacement into a line-built
room; and *Ex Nihilo (Cosmos)* as dodecahedral geometry translated through
colored edges, temporal raster memory, channel displacement, and projected
line fields.

Read-only retrieval on 2026-08-04 confirmed that all seven official generator
response lengths and SHA-256 digests still match the independently reviewed
values in `evidence/casey-reas/generator-observations.json`. No generator bytes
were retained or added in this checkpoint. Source preservation, feature-script
reconstruction, rights clearance for annotated code and counterfactual images,
instrumented trace tooling, cross-environment tests, and independent review
remain open. The proposal is WIP analysis, not adopted policy and not an
accession amendment.

### Five-project dossier construction

The user approved applying the method to every Casey project in the gift. The
proposal is now implemented as the working standard
`docs/generative-system-analysis.md`, the reusable template
`templates/generative-system-dossier.md`, and a constructed research package
at `notes/research/generative-systems/casey-reas/`. The package contains five
project dossiers covering all seven works, a comparative study, and a package
index. It is explicitly pending independent technical, curatorial, rights,
accessibility, and conservation review and has not been promoted into the
reviewed accession publications.

The construction/reconciliation pass materially corrected the initial WIP
analysis. The xorshift projects parse a 16-character slice of an `0x`-prefixed
hash, hence fourteen hash digits before JavaScript bitwise coercion.
*Pre-Process* and *Ex Nihilo* each discard 500,000 values from each of two
`sfc32` streams, one million calls total, rather than one million per stream.
*923 EMPTY ROOMS* invocation 0 dispatches no implemented colorform but retains
the gradient and line-field render path; #713 retains default symmetric depth
while the CDMX special depth applies only to invocation 617. The 256-token *Ex
Nihilo* replay establishes that #248's published `CHUNK=3` maps operationally
to runtime `metaCHUNK=4`, while the unretained feature script leaves the reason
for that semantic mapping unresolved.

Further source-level findings now carried as reviewable claims include the
*Pre-Process* Chinese-remainder inverse and reset/pause-latch caveats;
*Phototaxis* #308's exact three-light field, balanced four-type population,
unbounded active movement, dormant death/rebirth paths, and single-frame
advance when lights are toggled during pause; and *Ex Nihilo*'s partial pause,
which freezes rotation while temporal feedback continues to accumulate.

`python scripts/bootstrap_validate.py` passes with 301 JSON files,
`python scripts/validate.py` passes the full schema/semantic/commitment suite,
the 22-file Casey diligence manifest check passes, and `codex-diff-check`
passes for the complete construction. The public release-manifest check was
run and correctly reports stale because the working standard, template, and
root index change governed release inventory. The manifest was not regenerated
against this unreviewed research construction and the concurrently dirty
homepage WIP; release generation belongs after substantive review and an exact
release-scope freeze.

### Art-first editorial correction

The user rejected the constructed dossiers' initial apparatus-first reading
order: an art connoisseur should not have to cross record status, rights
limitations, preservation caveats, or method vocabulary before reaching the
work. The correction is applied across the Casey package. All five project
dossiers now open with their curatorial proposition; the comparative study and
package index open with the seven-work argument; and research status and
control boundaries appear at the end.

The working standard and reusable template now make this a general rule for
future collections: encounter, thesis, close looking, artistic argument, and
intelligible system first; evidence, rights, conservation, governance status,
and review apparatus last. The change preserves controls while refusing to
make bureaucracy the reader's entrance to the art.

## 2026-08-04 generative-system frontend study

The user clarified two enduring product requirements. First, the Museum should
analyze a generative project as it accessions work while allowing later
acquisitions from the same project to join that analysis. Second, the public
experience should eventually visualize the project as a whole and show where a
particular token falls within it.

The resulting WIP recommendation is indexed at
`notes/wip/2026-08-04-generative-system-frontend-experience.md`. It assigns the
permanent study to the project, token-specific interpretation to object pages,
and acquisition-group interpretation to gift pages. The public label is
**Inside the System**, with a project child route for the immersive study and a
compact **In the system** module on each relevant object page.

The proposed visualizer supports four evidence-honest forms: exhaustive
lattice, finite combinatorial field, sampled field, and dynamic state space.
Museum holdings appear as exact-identity overlays, so a later accession adds a
new marker and close reading without changing the historical gift or treating
non-held project outputs as collection objects. *Pre-Process* is the preferred
first complete-field pilot; *CENTURY* is the preferred first multi-holding
comparison. The recommendation was checked against the live Museum home at
desktop and 390-pixel mobile widths and the current frontend project, object,
gift, story, shell, and publication-domain source. No frontend files were
changed in this study.

## 2026-08-04 Inside the System implementation checkpoint

The five Casey project studies are implemented for local review in a separate
frontend checkout on branch `codex/museum-inside-system`, based on
remote-main commit `aa77ddf836c3c83cc680054e40247f7e4a78a18d`. The build adds
the canonical project child route, art-first study pages, reusable typed study
definitions, a narrow interactive possibility-space island, object-page
position modules, a five-project gift directory, and the Stories/Research
entry point.

All four evidence-honest visualization modes are live. *Pre-Process* exposes
its complete 120-position `8 × 3 × 5` lattice; *923 EMPTY ROOMS* and *Ex Nihilo
(Cosmos)* expose finite combinatorial structure; *CENTURY* exposes an observed
edition field and compares all three Museum works; and *Phototaxis* exposes a
causal dynamic-state sequence with its exact held-token light positions. A
semantic table accompanies every map, and exact accession selection is
shareable through a validated `work` query and object deep link.

Verification passes: formatting, changed-file typecheck and lint, 23 focused
tests, React Doctor 100/100, production build, desktop visual inspection,
keyboard grid movement, and zero-horizontal-overflow inspection. The branch is
uncommitted, unpushed, unmerged, undeployed, and not a public-release claim.
The constructed study definitions remain frontend-bundled until the governed
publication adapter supports optional atomic study groups. A separate future
fix must remove the frontend's exact-seven Casey overlay assumption before a
later acquisition can enter the live publication safely.

## 2026-08-04 Inside the System comparison instrument checkpoint

The frontend review candidate on branch `codex/museum-inside-system` now keeps the
Museum accession fixed at left and lets visitors place any minted project work,
a trait-filtered/random minted work, or a project-specific analytical
counterfactual/session manifestation at right. Piece-specific SVG renderers are
implemented for all five Casey projects, backed by compact indexes for all
3,299 minted project works in the pinned complete snapshots.

Suggested structural neighbor, complement, and uncommon examples are derived
deterministically from published project traits and explicitly reject
marketplace rarity. Exhaustively minted starting grammars use session or
presentation language rather than implying nonexistent tokens. The branch is
still uncommitted, unpushed, unmerged, undeployed, and not an adopted Museum
publication; governed optional project-study envelopes remain the release gate.

## 2026-08-04 Inside the System release-boundary amendment

This checkpoint supersedes only the final release-gate sentence in the
preceding comparison-instrument checkpoint. Version 1 may ship a versioned
frontend display package derived from the repository's pinned snapshots,
reviewed descriptors, and project dossiers. It includes 3,300 edition records,
with *923 EMPTY ROOMS* invocation 0 retained explicitly. The package is an
interpretive access layer, not an accession or governance record.

Release conditions are official art first, persistent **Museum model** labels,
snapshot-backed minted lookup, reviewed NextGen-compatible **less often seen**
selection, and no marketplace or value ranking. Optional atomic remote
project-study records remain future work and are not a blocker for this
display-layer release. No deployment is asserted by this checkpoint.

### 2026-08-04 Keys and Gates responsive media delivery

The active source and frontend branches were created from the latest remote
`main` revisions in clean worktrees; unrelated dirty checkouts were preserved.
The live Keys and Gates Wave was re-read through authenticated 6529 tooling.
The latest direct program update still identifies Stream contract work as the
main blocker, while later chat is forward-looking and supplies no primary mint,
purchase, title, custody, or accession evidence. The sixteen outcomes therefore
remain `selected_unminted`.

All sixteen public submission objects were downloaded from their existing CDN
origin into an untracked local staging area and fixity-checked. They total
233,601,493 bytes and range from 4.1 MB to 46.7 MB. The new deterministic
`6529NM_WEB_PRESENTATION_WEBP_V1_Q82_M6` pipeline applies EXIF orientation,
converts embedded profiles to sRGB, strips source metadata except for the output
sRGB profile, preserves the complete uncropped frame, and emits 640, 1280, and
2400 pixel WebP variants without upscaling. The forty-eight governed
derivatives total 16,103,634 bytes.

The constructed media manifest keeps submitted source, web presentation
surrogate, and any future preservation object distinct. It joins source fixity,
recorded rights status, constructed visual descriptions, derivative fixity,
repository paths, and immutable CDN paths to all sixteen outcome IDs. It does
not activate CC0, establish a preservation master, or alter mint/acquisition/
accession state. The source originals are not committed; their existing public
URLs remain the explicit high-resolution route.

The CDN publication uses a new content-addressed namespace and additive writes
with `image/webp`, inline disposition, one-year immutable caching, stored
SHA-256 metadata, and S3 SHA-256 checksums. Existing source objects are not
overwritten. Repository validation, release-manifest regeneration, frontend
integration, bot review, merge, staging E2E, and production E2E remain the
active gates.

### 2026-08-04 Keys and Gates media determinism amendment

Museum PR #26's first Linux CI run exposed that a newly created LittleCMS sRGB
profile contains a wall-clock creation timestamp. Two otherwise identical
WebP conversions could therefore differ when they crossed a one-second
boundary. The v1 derivative record above remains the historical construction
checkpoint; it is superseded for publication by
`6529NM_WEB_PRESENTATION_WEBP_V2_Q82_M6_FIXED_ICC`.

The v2 generator embeds one repository-pinned 588-byte sRGB profile with
SHA-256
`4ed6f6f05df0d17516662c5fe06ac90e14e0c1936abd15a491b57998c56aef86`
instead of generating a profile at runtime. The new forty-eight derivatives
total 16,093,924 bytes, occupy a separate immutable transform namespace, and
were regenerated twice in separate processes with identical bytes. All v2 CDN
objects were then fetched and checked against the manifest for SHA-256, byte
size, WebP MIME type, and immutable cache headers. The uploaded v1 objects were
not overwritten and are not referenced by the amended manifest.

### 2026-08-04 Keys and Gates media review hardening

Automated PR review identified that ICC-profile hash failures were being
re-wrapped by the generic invalid-profile handler. The hash comparison now
runs outside that handler and a regression test preserves the specific
integrity error. Review also reported a possible aspect-ratio mismatch for the
OUT-009 640-pixel derivative. Direct Pillow inspection confirmed the committed
variants are 640x426, 1280x851, and 2400x1596 and are the uncropped products of
the recorded 6016x4000 source. The validator now independently derives every
declared height from its recorded oriented source dimensions, and a mutation
test rejects a cross-variant ratio change before fixity or geometry checks.

## 2026-08-05 Inside the System production closeout

Canonical generative-system standards, the Casey comparative study, and all
five project dossiers merged through Museum PR
[`#27`](https://github.com/6529-Collections/6529networkmuseum/pull/27) at
`2304497e343197fa0324d3f110255fedbb1e6fa8`. Frontend PR
[`#3594`](https://github.com/6529-Collections/6529seize-frontend/pull/3594)
merged the production experience at
`5b03302719b306b29582d43f6910fd1a843de1f7`; stabilization PR
[`#3602`](https://github.com/6529-Collections/6529seize-frontend/pull/3602)
produced the final production revision
`a36a5a437e68d03c886471caefe0bf01afc3827c`.

The public route family is live for *CENTURY*, *Pre-Process*, *Phototaxis*,
*923 EMPTY ROOMS*, and *Ex Nihilo (Cosmos)*. It provides official art first,
the Museum holding against any minted output, full-edition lookup and filters,
deterministic neighbor/complement/less-often-seen suggestions, and explicitly
labeled project-specific Museum models. All 3,300 minted records in the pinned
snapshots are represented.

Editorial/no-LLM-smell, museum-design, and collector-fun adversarial reviews
all returned **SHIP**. Required frontend CI, security, accessibility,
internationalization, and Museum gates passed. Staging deployment
[`30977518490`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30977518490)
and E2E
[`30978079115`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30978079115)
passed all 14 packs, including Museum 70/70 and Inside the System 8/8.
Production artifact
[`30977459534`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30977459534),
deployment
[`30978958753`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30978958753),
and E2E
[`30979315540`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/30979315540)
passed all 13 packs, again including Museum 70/70 and Inside the System 8/8.
Direct production verification also passed the focused 8-test desktop/mobile
suite, and `/api/version` matched the exact revision.

The continuing ownership rule is now implemented: project scholarship persists
across acquisitions; object pages locate individual holdings; gift pages retain
their historical acquisition scope. A future work from one of these projects
adds an object reading and held-position overlay without being made part of
the Casey gift.

## 2026-08-05 Museum data architecture construction checkpoint

The Museum-native profile now treats Stream as a later interoperability target
instead of the source of Museum semantics. `6529NM_DATA_ARCHITECTURE_V1`
registers eleven complementary standards: Spectrum 5.1, CIDOC CRM 7.1.3, LIDO
1.1, PREMIS 3.0, PROV-O, Getty AAT/ULAN, IIIF Presentation 3.0, C2PA 2.4,
BagIt/RFC 8493, OCFL 1.1 with its 1.1.1 patch context, and CAIP-19 with its
Review/Draft caveat.

The public publication contains one integrated introduction, eleven standard
profiles, and a Casey Reas implementation audit. Every standard page opens with
the question it answers and a collection example before presenting authority,
version, classes or structures, Museum extensions, serialization, validation,
scope, and implementation state. The closed JSON profile and JSON Schema require
exactly eleven unique documents and preserve the five-state distinction among
conceptual mapping, source fields, serialization, validation, and operation.

Four primary-source research lanes and four independent review lanes were used.
The review pass corrected CIDOC physical-domain and software-agent mistakes,
LIDO resource-rights granularity, PREMIS conformance wording, PROV Bundle
typing, IIIF minimum structure and rights URI, C2PA assertion provenance, OCFL
inventory optionality, and recurring standards-engineering prose.

The final Casey audit found no literal data mismatch and strengthened the
control plane. A closed machine schedule now binds every object to title,
CAIP-19 identity, custody log, retained metadata digest, observed generator
digest, accession state, preservation state, and the explicit non-retention of
generator response bytes. The full Museum validator invokes the data-
architecture validator, which also binds exact standard-document paths and the
complete architecture publication to the deterministic release manifest.

Before the correction pass, the complete local control plane passed 139 tests
with one Windows capability skip, plus bootstrap, fetch guard, full validation,
institutional inventory, program media, Casey diligence, and the 3,300-token
snapshot verifier. After correction, eight focused tests, the dedicated data-
architecture validator, the full Museum/Casey validator, manifest check, and
whitespace check passed. The final exact-tree CI-equivalent run then passed in
461.1 seconds: 141 tests with one expected Windows capability skip, bootstrap,
fetch guard, program-media and institutional-source inventory checks, full
Museum/Casey validation, deterministic manifest verification, NextGen
compatibility, all Casey mutation controls, the 3,300-token snapshot verifier,
the diligence manifest, and whitespace validation. Pull request, bot review,
merge, website adapter, staging, and production remain active gates.

PR #30 was reconciled with Museum main after the rights-handbook merge. The
combined semantic validators and deterministic manifest passed. Hosted Museum
validation and the Ubuntu/Windows deterministic jobs all passed on exact head
`490adda4dd48fdc0e7d23b066b5c98c8ba91cf00`. Because the synchronized webhook
did not enqueue its configured follow-up, central head-bound review job
`31035730573` ran the documented 6529bot fallback and returned no findings. Its
one non-blocking coverage observation was adopted by requiring the Casey audit
to contain all eleven complete profile names.

## 2026-08-05 rights education and expression registry

The source corpus for the Museum's public rights learning room is complete.
It joins a closed twenty-two-entry registry to three public manuscripts, seven
exact English Creative Commons legal-code snapshots, and the reviewed rights
records for all seven Casey Reas accessioned objects. The public-domain and
collector guidance states directly that possession of a token or artwork
usually does not transfer copyright, and that copyright expiration places a
large part of art history in the public domain for study, publication, and new
work.

The registry preserves the distinction among a public license, CC0
dedication, Public Domain Mark, RightsStatements.org status term, absence of a
public license, and bespoke terms. Keys and Gates retains its announced CC0
intention as `conditional_not_yet_effective` because the selected works remain
unminted. The Stream-compatible object rights records are unchanged; the new
registry supplies a linked external vocabulary without silently extending the
Stream schema.

## 2026-08-05 Museum Storm publication profile

The live Museum Wave and current frontend/backend source were reviewed before preparing the first proposed-gift Storm. The first media item in part one supplies the leaderboard image in both gallery and compact grid readers. Those surfaces use square containers and 450-pixel derivatives on smaller viewports, with a 1,080-pixel derivative available to the larger desktop gallery. The frontend had a 24,000-character total Storm rule despite the backend's 25,000-character allowance for each part. Frontend PR `6529seize-frontend#3630`, exact current head `de72e2689cf03529fac3454cfef936359eff4d3a`, raises the total to 50,000 and enforces the 25,000-character per-part maximum across both composer paths.

The reusable public standard is `docs/wave-storm-publication-standard.md`. It governs source and live-release pins, character and file budgets, first-media order, square-cover design, image rights and alternative text, exact source fixity, preflight, explicit final posting authorization, API readback, leaderboard/full-drop/mobile inspection, and append-only publication recording.

The Magnum proposal now carries a Museum-made 1,600 × 1,600 typographic title card as part-one media item one. A collage was rejected because all five source photographs are All Rights Reserved and the cover does not need to crop or recombine them. The opaque sRGB PNG and editable SVG are retained beside the proposal. The package binds their hashes and the PNG's byte length, dimensions, color profile, credit, CC0-1.0 rights label, and alternative text. Semantic validation enforces the 50,000-character total, eight-file total, cover position, local-path safety, PNG structure and CRCs, no trailing bytes, exact SHA-256, opaque 8-bit truecolor, 1,600-pixel square dimensions, embedded sRGB profile, and SVG source fixity.

No publication action is authorized yet. The final gate remains the donor's explicit approval of the exact merged manuscript and cover, followed by a separate instruction to post. Publication will not include a vote or any on-chain transfer unless separately directed.

Source validation passed the complete Museum and Casey controls, 159 Python
tests with one intentional skip, program-media and diligence-manifest checks,
and deterministic release-manifest regeneration. The current source release
commitments are SHA-256
`sha256:a2708435addbe41f15336dc93a9931a946245a2d9df51660a97542c54c995136`
and Keccak-256
`0x96b8f25c9ce1abdd2676a79aa886dd17b16678942cef11f6deb0361418899b2b`.
Frontend integration, staged qualification, and production qualification are
the remaining release gates.

## 2026-08-05 rights education production closeout

The remaining gates are complete. Museum PR #29 merged the rights corpus as
`11c79489e0ae65d9a296577c44c881c3f79267d6`; frontend PR #3627 merged the
public experience as `d448d4c282c034fa2a1d5d1d95ce90fc85561e54`.

Staging deploy run `31043258638` and automatic staging E2E run `31044289420`
passed. Production deploy run `31045606678` and automatic production E2E run
`31046152675` passed on exact frontend main. Independent staging and production
checks passed the six focused rights journeys; the final production sweep also
passed all twenty-two expression routes, both audience guides, the Casey
object-to-rights path, exact legal-text access, desktop and 390-pixel rendering,
and version/source identity checks.

Canonical Museum main subsequently advanced through additive PR #30 to
`ad8ea4338659e0825dc5a79295e824eadec876e6`. Its 345-entry manifest commits to
SHA-256 `sha256:258a2aa6a970cc84d036de511902cbc1d5fbb5141067cc146fe83ac879d20544`
and Keccak-256
`0x9ccca279ca25f1d0b65b2430168dd192a87dee77b682f63db25de44fc899ea26`.
At production qualification, the live frontend had refreshed to that exact
source commit; PR #30 did not change the rights corpus. This append-only
closeout changes the repository release commitment again without changing the
public rights corpus. The rights publication is live and no product or release
gate remains open.

## 2026-08-05 rights practice and editorial redesign

The public detail page was reopened after product review. The six-use display
looked like a generic software dashboard, and the no-public-license entry made
ordinary museum display appear exceptional. Four independent research lanes
reviewed museum display and fair-use practice, Creative Commons and public
domain terms, all twelve RightsStatements.org expressions, and the frontend's
visual language.

The source branch now carries registry version 1.1.0 with a second,
action-specific Museum-practice matrix for all twenty-two expressions. The
original instrument-permission matrix remains intact. Public manuscripts now
state directly that lawful acquisition supports faithful display, collection
documentation, scholarship, and care, while copyright ownership remains with
the artist unless transferred. Tests prevent a no-license or uncertain-status
entry from becoming a blanket display, documentation, or preservation ban.

The frontend branch replaces status chips, colored state coding, rounded
dashboard cells, metadata pills, and the boxed visitor note with a ruled
editorial register and quiet metadata. The public component reads the new
Museum-practice matrix and keeps the exact license text and instrument record
available below it. A no-em-dash control applies to the revised public rights
copy.

Local source validation is complete: 151 tests passed with one intentional
platform skip, together with every deterministic validation and package gate
used by hosted Museum CI. The frontend passed 158 Museum regression tests,
changed-file lint and typecheck, and React Doctor 100/100 before its exact
source build. Required remaining gates are final manifest regeneration, both
pull-request review cycles, exact-source frontend build and visual review,
staging deployment and E2E, production deployment and E2E, and a release note
to the Dev Team Chat subwave using the `punk6529bot` identity.
## 2026-08-05 proposed gifts in the Museum Wave [HISTORICAL / SUPERSEDED]

> **Handoff marker:** This entry records the pre-selection proposal state and
> its initial construction counts. The later authenticated 2026-08-08
> `10:15:02.0167151Z` readback is the canonical current status observation:
> **Selected by Museum Wave; acquisition review in progress**. The earlier
> proposal wording and the initial 15-page / 121-link / 39-source inventory are
> historical and superseded by the selected-acquisition corpus below; they are
> retained here for append-only lineage.

> Historical source-state line retained verbatim: “Status: proposed; not yet
> submitted to the Museum Wave”.

The first proposed-gift package uses the Museum Wave rather than a standing
website gallery. One seven-part Storm holds the exact resolution, five
image-led work entries, case, countercase, public chain provenance, rights and
technical limits, and the governed source edition. The parent drop remains the
single TDH voting object. An unselected proposal stays in its decision context
as **closed without selection** and is not exhibited beside artists or Museum
holdings.

Constructed candidate `6529NM-PG-2026-001` contains Magnum Photos 75 tokens
`127`, `145`, `97`, `44`, and `104` as one complete gift offered by punk6529.
Magnum Photos 75 is not in the adopted preapproved-collection register, so the
current donation policy already requires Museum Wave authorization. A future
policy amendment is still required before exact-gift Wave review can be stated
as adopted for preapproved collections.

The package records all five tokenURI values, metadata/image fixity, dimensions,
three-event transfer histories, and owner/approval state at finalized Ethereum
block `25,690,178`, hash
`0x01a42cf70ba13f1ebefa607249fd9009baadb127f2a05fcb6e7573d943cb200c`.
It also records contract administration and token-URI mutability. The public
record makes no donor-identity binding, title, rights, transfer, custody,
acceptance, or accession claim.

`scripts/build_proposed_gift_dossiers.py` deterministically composes the voter
dossier from Storm source parts. Bootstrap validation now rejects path escape,
part reordering, missing/duplicate works, object-image mismatch, stale dossier,
status drift, partial chain observations, broken provenance continuity,
repeated transfer hashes, media/credit drift, noncanonical document topology,
reparse-point paths, and disagreement between the opening and closing
resolutions. The focused proposed-gift suite contains twenty passing tests,
including the 25,000-character part boundary, 50,000-character Storm boundary,
eight-media boundary, and title-card fixity mutations.
No Storm has been posted, no vote has been cast, and no transfer or transaction has been made. The donor has asked the agent to prepare for an eventual authorized publication, but the live post remains gated on explicit approval of the exact final manuscript, cover, and posting action.

Owner review removed the phrase “selects the exact schedule for accession
processing.” The Wave now decides whether to select the five named tokens as
one gift. If the threshold is cleared, the gift is selected; identity, donor
authority, title, rights and technical review, transfer, custody, formal
acceptance, preservation, and accession follow.

The same review required a full curatorial expansion. The opening Storm part
now establishes Magnum’s cooperative and photographic history and the precise
first- and second-release evidence for Magnum Photos 75. Each image-led part
now includes a sourced photographer profile and explains the work’s place in
that practice. The affirmative case now argues from institutional history,
cross-generational photographic practice, group sequence, on-chain object
specificity, and Museum fit. The countercase remains intact and is followed by
a point-by-point response covering donor formation, geographic scope,
vulnerable subjects, archival uncertainty, and retained copyright.

Owner review established the donor-proposed public title as *Conflict at Its
Edges: Five Photographs of Evidence and Aftermath, 1952–2016*. The neutral
“five photographs from Magnum Photos 75” wording is now a descriptor, not the
gift name. The title, subtitle, proposal register, Storm package, opening and
closing parts, controlling resolution, and generated dossier now agree. The
title is independent of Nwagbogu's “indecisive moment” and centers the group's
own concern with the spatial, institutional, evidentiary, and historical edges
of conflict.

Owner review also identified excessive line spacing throughout the rendered
review copy. The cause was hard-wrapped Markdown interpreted as visible soft
breaks. All seven Storm source parts and the controlling resolution now use one
physical source line per prose paragraph, explicit blank-line separation for
semantic blocks, and compact one-line object facts. The public standard and
template now require the same typography.

## 2026-08-05 Storm backend compatibility audit

Exact `6529seize-backend` main
`972d860d20dd512f4e039ab07350037e332e83be` is incompatible with a standalone
frontend increase to 25,000 characters per part and 50,000 per Storm. The
active create route alone rejects aggregate content above 32,768 code units;
the 35,577-unit Magnum manuscript is 2,809 units over that ceiling. Shared Joi
validation remains uncapped, so executable probes accepted 25,001-unit parts
and 50,001-unit totals for create, update, and Wave-description payloads.
OpenAPI's 25,000-per-part declaration is not runtime enforcement.

The persistence and realtime boundaries require coordinated repair.
`drops_parts.content` is `TEXT` under `utf8mb4`; strict disposable MySQL 8.3
accepted 25,000 ASCII characters but rejected 25,000 three-byte and four-byte
characters. The column must be widened if 25,000 is to mean arbitrary Unicode
characters. The backend also sends each complete `ApiDrop` as one API Gateway
WebSocket frame. A minimal exact Magnum `DROP_UPDATE` is 36,652 UTF-8 bytes,
already 3,884 bytes above the 32-KiB frame ceiling, and non-stale send failures
are swallowed after logging. The correct compatibility path is a compact
oversize invalidation/refetch event understood by the frontend before backend
emission, plus shared create/update/Wave validation and exact boundary,
Unicode, fixture, and realtime tests.

Baseline verification passed 44 focused backend tests. Frontend PR
[`#3630`](https://github.com/6529-Collections/6529seize-frontend/pull/3630)
is fully green at `de72e2689cf03529fac3454cfef936359eff4d3a`, but remains a hold-for-companion-change
PR. No backend code, database, deployment, Storm post, vote, or transfer was
mutated.

## 2026-08-05 owner-selected Storm release boundary

The owner selected a no-schema-change contract: each part is limited to both
25,000 JavaScript UTF-16 code units and 65,535 UTF-8 bytes, while total Storm
content is limited to 50,000 UTF-16 code units. Exact boundaries are accepted.
The `TEXT` column remains unchanged. The coordinated release order is frontend
`DROP_UPDATE_REF` compatibility, backend shared validation and compact-event
emission, then the frontend 50,000-unit composer increase. Each production
step follows staging qualification and the final production boundary matrix
uses only a clearly labeled engineering QA Wave.

The owner deferred the Magnum proposal Wave until tomorrow. No gift proposal,
vote, or transfer is authorized in this release lane. After production
qualification, punk6529bot is authorized to post the engineering closeout to
Follow The Repo (`49f0e595-ec7c-4235-8695-a527f61b69f4`).

The exact reporting destination is the Dev Team Chat child Wave
`bf945b75-2912-4ce6-b1f5-95b5b667b7c9`. The production QA matrix includes a
small post, 33,000-unit success, exact 25,000-per-part and 50,000-total success,
exact 65,535-byte success, and +1 rejections for the unit, byte, and aggregate
limits. Successful bodies are verified by hashes and API readback; rejected
bodies must leave the Wave feed unchanged. Full test bodies and credentials
must never enter logs or durable evidence.

## 2026-08-06 Storm limit release execution

Frontend realtime compatibility PR
[`#3633`](https://github.com/6529-Collections/6529seize-frontend/pull/3633)
merged as `f1a8a24937d2557b91f6db1c936ead0736b89dc7`. It reached production inside
deployed frontend main `81ddbf2a6dce7df785c87d9a3192d3ed7a74f1cf` through workflow
`31061048126`. Live `/api/version` returned that exact SHA with `stale:false`,
and manifest-bound production E2E workflow `31061460637` passed. The frontend
therefore understands `DROP_UPDATE_REF` before the backend can emit it.

The broader staging E2E workflow `31059622531` exposed a test-only Museum
diagnostic mismatch after 15 of 16 packs passed. Frontend PR
[`#3636`](https://github.com/6529-Collections/6529seize-frontend/pull/3636)
aligned only the three exact shared-shell transport diagnostics already accepted
by a sibling Museum suite. Direct staging replay passed all six data-architecture
cases on desktop and 390-pixel mobile while all HTTP 5xx responses, page errors,
deployed 429s, and unrelated console errors remained blocking. The PR merged as
`68211368a099cc7a4638febbd9346336e16e8a38` after all required checks and zero
review threads.

Backend limit PR
[`#1906`](https://github.com/6529-Collections/6529seize-backend/pull/1906)
merged as `4bcbe53375d8f9742b548c28000c4b2bc2ac0991` after the full 833-test suite,
backend/API build, DCO, Snyk, Sonar, CodeRabbit, and exact-head 6529bot review
passed. The API-only staging composition is
`0e180e98eea1202e7a51605cc64745e1301e2266`, with prior staging
`691533e5c2a8777a54ef3812e8b468a3f53cc683` and exact main `4bcbe533...` as
parents. Staging deploy attempt `31062172253` failed closed at authorization
before credentials or cloud mutation because the earlier frontend staging E2E
workflow still held the shared actor lease. It will be retried only after that
workflow is terminal.

Frontend composer PR
[`#3630`](https://github.com/6529-Collections/6529seize-frontend/pull/3630)
is refreshed onto frontend main `68211368...` at exact head
`65c35cc0f0980a36476aef49bc57cef35c9533a7`. Its 42 focused tests, changed
lint, 1,372-file changed typecheck, format, Help index sync, and whitespace
checks pass; hosted exact-head CI and reviews are running. It remains held from
merge until the matching backend is production-qualified.

Independent review withheld live-use approval from the first QA harness and
identified four concrete P1 defects in WebSocket URL canonicalization, helper
execution closure pinning, canonical part coordinates, and exact event
correlation. A separate Luna lane is repairing and adversarially testing those
issues. No QA Wave, boundary post, Magnum proposal, vote, transfer, or other
live Wave mutation has occurred.

### Backend production and boundary proof

The previous no-live-mutation statement is superseded for the authorized
engineering QA only. Backend staging workflow `31062543421` and production
workflow `31071386850` succeeded for exact backend main
`4bcbe53375d8f9742b548c28000c4b2bc2ac0991`. Production health reported the
exact commit with database and Redis healthy.

Two independent Luna reviewers approved the final fail-closed QA harness at
SHA-256
`a730294033b2bb1e4895df18bba4e1746153d613b5a3d70f96f7ac7fab5a2fbe`.
The one disposable production child then proved all four accepted cases and all
three exact +1 rejections, with canonical HTTP readback, exact 400 contracts,
three complete realtime frames, and two compact reference frames. The retained
passed-state evidence is 15,476 bytes, SHA-256
`9b2922d609d0d6b1ad752fa2f2f41f6fcb991c6b8dacb458ec32a69782a77d0b`.

Exact child deletion returned 200 and readback returned 404; a fresh Follow The
Repo subwave listing found zero QA remnants. The cleanup receipt SHA-256 is
`7188d4faf52eff91572fbdaacdc3dbf00a473949b010df580dc581c0ad0da452`.
No gift proposal, vote, asset transfer, or Magnum Wave publication occurred.

Frontend composer PR #3630 is rebased onto `0aaaa276...` at exact head
`aae6ca2b7c56938f556d87a93bcbcab740d3663c`. Its local 42-test and changed-file
quality gates pass; hosted exact-head CI and reviews are the active release gate.

### Frontend composer and independent production evidence closeout

Frontend composer PR
[`#3630`](https://github.com/6529-Collections/6529seize-frontend/pull/3630)
merged as `4f5af95a044d8a46af9d549f479a8d59f335d73e`. Exact staging composition
`1d7a6cf61b01ef40801311423d378e9d5d7ab287` passed deploy `31075590780`,
automatic dispatch `31076375475`, staging E2E `31076383322`, and retained
desktop/mobile composer checks. Production deploy `31078927972` succeeded after
two earlier attempts (`31077347684`, `31077898309`) failed closed before cloud
mutation under release-lane contention. Live `/api/version` matched
`4f5af95a044d8a46af9d549f479a8d59f335d73e` three times with `stale:false`, and
the thirty-minute watch completed without drift.

Automatic production E2E `31079280391` exposed a verifier-checkout defect
before browser execution. PR
[`#3645`](https://github.com/6529-Collections/6529seize-frontend/pull/3645)
merged as `d27148d1dfd85ed8cdaa50239d59ac1e524afdc9`; corrected run `31084933482`
passed. The workflow was then hardened so untrusted browser evidence is
verified on a separate clean runner. PR
[`#3651`](https://github.com/6529-Collections/6529seize-frontend/pull/3651)
merged as exact main `b11a43d3bd05a480e3e62c296c8ff3c966cabeb9` after App CI `31087742731`
and all required reviews passed.

Final production E2E
[`31089652308`](https://github.com/6529-Collections/6529seize-frontend/actions/runs/31089652308)
passed against deployed app SHA `4f5af95a044d8a46af9d549f479a8d59f335d73e`.
The read-only runner passed sixteen of sixteen selected packs on first attempt,
including all five Museum packs, with zero product or infrastructure failures.
The isolated verifier passed in fourteen seconds. Downloaded evidence:

- immutable selection SHA-256:
  `6a668937ee1db1ab556223c421d0441ed899651a49a3156bbc63b507ff373d97`;
- selection digest:
  `04310c334ad1adefe0d01d4eec47443c6b29784e6b212f620f9ef7c21626a7ed`;
- accepted `evidence.json` SHA-256:
  `64b841830928395dc5071eeed3535440a192066aad877a74f8ff89ba120c680a`.

The dependent frontend release lane was explicitly cleared after artifact
readback. The Storm contract is live and qualified at 25,000 UTF-16 units and
65,535 UTF-8 bytes per part, and 50,000 UTF-16 units in total, with exact
boundaries accepted. The production QA Wave was deleted and no
`storm-limit-qa-*` child remains. The Magnum proposed-gift Wave remains
unpublished and deferred until the owner's next-day curatorial sign-off.

punk6529bot posted the final technical closeout to Dev Team Chat as drop
`c5571b13-b112-41ba-92b2-e1223bc1746a`, serial `1275454`. API readback
confirmed the full report, its single-part content, author `punk6529bot`, and
destination Wave `bf945b75-2912-4ce6-b1f5-95b5b667b7c9`. No Magnum gift
proposal was included or published.

## 2026-08-06 Magnum Storm final-review edition

The Storm publication standard was advanced to version 1.1.0 and aligned to the production-qualified three-limit contract: 25,000 UTF-16 code units and 65,535 UTF-8 bytes per part, 50,000 UTF-16 code units in total, and eight media files. The standard now fixes the count to exact UTF-8, LF-only Markdown including the final LF; records 20,000/60,000 per-part and 45,000 aggregate editorial targets; documents first-part/first-media leaderboard selection and `contain` presentation; and states the current alternative-text transport limitation without weakening the repository record or visible close-description requirement.

The Magnum package now carries a schema-governed publication profile with the exact API title `Conflict at Its Edges`, deployed frontend/backend observations, authenticated target-Wave readiness, exact per-part and total metrics, and the leaderboard-cover contract. Semantic validation recomputes those fields, enforces both per-part limits and the aggregate limit using JavaScript-compatible UTF-16 counting, rejects invalid UTF-8, BOMs, CR line endings, and missing final LF, and fails metric drift. Twenty-four focused tests pass, including astral-Unicode and multibyte boundary cases.

Production observations at `2026-08-06T11:18:41.858Z` identified frontend `c807f6da8efea7e39405fba8185de153096bf95d` (`stale:false`) and healthy backend `e1ca97c54d42f83c5f7bd613fcfa5a4476b93eb6`. Authenticated Museum Wave observation at `2026-08-06T11:22:06.296Z` confirmed `punk6529bot` can participate, vote, chat, and administer; the Wave remained open at the 69,000,000 TDH threshold and twenty-four-hour hold/time lock. The exact seven-part edition contains 35,577 UTF-16 units, 35,714 UTF-8 bytes, and six ordered media items.

The 1,600-pixel cover passed visual checks at 1,600, 450, and 267 pixels. All five immutable Arweave work images were re-fetched, matched their recorded SHA-256 hashes, and passed visual-to-caption review. No gift proposal has been posted, no vote has been cast, and no transfer has occurred. Publication remains gated on repository merge, refreshed chain/Wave observations, and the owner's explicit `go` for this exact edition.

## 2026-08-06 Magnum proposed-gift publication

The owner supplied the explicit publication instruction. Museum PR
[#31](https://github.com/6529-Collections/6529networkmuseum/pull/31) merged after
exact-head Museum validation and deterministic Ubuntu/Windows checks as
`eb95dfc02f05f220232f770a6d9ab33d50eed38b`. Fresh Wave and read-only finalized
chain preflight passed. `punk6529bot` then created the single seven-part
`PARTICIPATORY` Storm through the authenticated API as drop
[`002bfa4f-8416-48bf-b35e-38f354e9a9f0`](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=002bfa4f-8416-48bf-b35e-38f354e9a9f0),
serial `1276093`. API verification matched the exact seven source parts and six
media records, with rating and raters both zero.

Desktop and 390-pixel browser acceptance confirmed the leaderboard cover, all
five photographs, complete source text, no horizontal overflow, and no console
errors. No vote, transfer, selection, formal acceptance, or accession occurred.
The proposal is now open for the Wave's TDH decision.


## 2026-08-07 Gift-specific TDH approval proposal publication

After exact-text owner approval, `punk6529bot` published the signed one-part
proposal **Gift-Specific TDH Approval for Every Museum Gift** to the 6529
Network Museum Wave as `PARTICIPATORY` drop
[`a991d0b2-4c57-4ae1-b3b1-0680a4772998`](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=a991d0b2-4c57-4ae1-b3b1-0680a4772998),
serial `1281404`.

Authenticated publication readback confirmed the Wave, author, title and type,
one signed text part, and exact content SHA-256
`9883e18bd88331a3f98ad15a6279aaa0cc782aa366537bf13b8ad9e0b39ada76`.
Rating and raters were both zero at publication; the bot cast no vote.

## 2026-08-08 Integrated gifts and acquisition-funding proposal replacement

After Museum Wave discussion distinguished art gifts, authorized acquisition
programs, and funding assets, punk6529 authorized `punk6529bot` in Wave serial
`1282010` to withdraw the pending gift-specific proposal and publish an
integrated replacement.

Immediately before withdrawal, the old drop was still `PARTICIPATORY`, with 14
raters and a rating of `34,387,666`; it had never been observed as `WINNER`.
The bot deleted drop `a991d0b2-4c57-4ae1-b3b1-0680a4772998` at
`2026-08-08T09:02:02.862Z`, and exact-ID readback returned HTTP 404.

The bot then published the signed one-part proposal **Museum Gifts,
Acquisition Programs, and Funding Assets Policy** as
[`401bdae4-1da7-41d0-aeef-73b1da78b39d`](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=401bdae4-1da7-41d0-aeef-73b1da78b39d),
serial `1282040`. Authenticated readback confirmed the title, Wave, author,
`PARTICIPATORY` type, one signed text part, 14,752 UTF-16 units, 14,752 UTF-8
bytes, and SHA-256
`60eaebbbaebab62cbdc10beab31e8e9a8a2a20cf488d5a29dff174f272b1f57d`.
Rating and raters were zero at publication; the bot cast no vote. The proposal
remains open and has no adopted-policy effect unless the live API later reports
`WINNER`.

Authenticated readback at `2026-08-08T09:41:17.704Z` again returned
`PARTICIPATORY`; no adoption is inferred from rank, rating, or elapsed time.
Post-publication review also recorded three fail-closed operational
dispositions without changing the signed Wave text: administrative settlement
asset acceptance awaits a versioned exact-identifier schedule; on-chain art
packages require CAIP-19-shaped identity plus separate title, custody, and
rights facts; and Section 10 cannot bypass Section 9's prior-approval gate for
conversion of unsolicited non-approved assets.
## 2026-08-08 Final pre-vote policy correction

Punk6529's Wave authorization covered withdrawal and replacement with the
review enhancements. A new append-only source incorporates the three
chain-native corrections directly into the ballot: versioned schedule
`6529NM-ASA-1` with exact Ethereum-mainnet CAIP-19-shaped identifiers for
native Ether, USDC, and USDT; CAIP-19-shaped identity for each on-chain artwork
with separate legal title, custody, and rights states; and an explicit bar on
using Section 10 to bypass Section 9's conversion approval.

Authenticated API readback at `2026-08-08T09:43:28.8803627Z` found serial
`1282040` still `PARTICIPATORY`, with `rating: 0`, `realtime_rating: 0`, and
`raters_count: 0`. The deletion API returned success at
`2026-08-08T09:43:30.771Z`. Exact-ID readback at
`2026-08-08T09:45:10.0772336Z` independently returned HTTP 404; the later
verification time does not imply delayed deletion or an overlap between live
ballots. No voter position in serial `1282040` was displaced. Serial `1281404`
is a different record: it accrued 14 raters and a rating of `34,387,666`
between publication and withdrawal, and was withdrawn before adoption rather
than before voting.

The bot published the corrected one-part signed proposal **Museum Gifts,
Acquisition Programs, and Funding Assets Policy** as
[`6387c484-c602-4a2f-8d8b-456395cf077f`](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=6387c484-c602-4a2f-8d8b-456395cf077f),
serial `1282091`, at `2026-08-08T09:43:48.737Z`. Authenticated readback at
`2026-08-08T09:43:57.9531010Z` confirmed the title, Wave, author,
`PARTICIPATORY` type, one signed text part, 16,289 UTF-16 units, 16,289 UTF-8
bytes, exact SHA-256
`ce4962072ddd0cbfacb7a071be51ae779c4cae40410851e6386e49ca405becb2`,
and zero raters and rating. The bot did not vote. Replacement notice serial
`1282092` was posted as drop `fce69ba5-b9e9-4a95-9c10-1e5323d1f192`.

The refreshed repository release manifest has SHA-256
`sha256:f58aa33f2559d6e15e259c754e0fd1bd5e32a45f9bdbf49043c70bbdc2671c1d`
and Keccak commitment
`0x3407d28aef695e042e5bd0ffc2e7ae6845b7d7db03038d767db4baa69aef58f7`.
## 2026-08-08 Keys and Gates WP-4 public corpus

WP-4 is building an isolated public scholarship layer under
records/programs/6529NM-AP-01/public/. The accepted editorial split is now in
place: curated-acquisition.md is the concise art-led gateway and
curatorial-essay.md is the deeper comparative Research Publication
*Access, Control, and Exit*. The corpus covers all sixteen selected photographs,
fifteen distinct artist profiles, deterministic WebP joins and accessibility
text, source/bibliography/context records, and a public rights boundary.

The visitor language remains “Selected through the Keys and Gates acquisition
program; acquisition pending. Mint pending.” The Curated Acquisition ID is
6529NM-CA-2026-002, while program 6529NM-AP-01 and source aliases OUT-001
through OUT-016 remain distinct. The public layer does not claim mint, purchase,
title, custody, effective rights, accession, or Collection membership. Detailed
artist correspondence remains a registrar work-queue matter and is not exposed
in the public tree.

WP-4 did not modify shared schemas or controlled vocabularies. The
publication-integration.md handoff records that WP-1 must assign independent
Work and Artist IDs, retain OUT and handle aliases, admit the 15 Artists, 16
Works, Curated Acquisition, Research Publication, Program, media references,
and typed relations to the canonical release/manifest, and regenerate the
release manifest after rebase. Source PR #36 was merged as
ff26543908c5d1e1851e34b597b36ab13ff20849; WP-4 must rebase onto that exact
main before its own publication PR and preserve the source policy/index/ledger
records.

Local checks currently pass: bootstrap validation, semantic validation, program
media check (48 derivatives), strict UTF-8/no-mojibake check, public link/anchor
inventory, and the 16-page media URL join check.

The final route pass gives all sixteen Works stable title-slug presentation
routes under `records/programs/6529NM-AP-01/public/works/`; OUT-001 through
OUT-016 remain source aliases and media anchors. The public README no longer
describes a projection, and visitor pages use the approved acquisition-pending
language while the formal `selected_unminted` state remains in the institutional
record and source layer. The release manifest was regenerated after this route
pass; its exact commitments will be reported with the final commit and PR.
Typed Work and Artist admission remains pending the WP-1 ontology/release
commit; no shared schema or controlled vocabulary was changed.

## 2026-08-08 Keys and Gates independent review disposition

The full independent review packet is dispositioned in the isolated WP-4
corpus. The visual audit covered all sixteen public presentation derivatives.
OUT-002 now names the sharply defined performer seated in a small white tub or
boat; OUT-011 names the visible dark booklet/document, states that its text is
not legible at the public 640px derivative scale, and removes unnecessary
sensitive biography from the public treatment; OUT-016 names the lit gate,
warning sign, and person-like silhouette. The accessibility JSON, typed media
manifest, public media joins, Work alt text, focused tests, and an append-only
derived accessibility amendment now agree one-to-one. Source and derivative
hashes remain unchanged, and all sixteen outcome `rights_effective_status`
values remain controlling and unverified.

The ethics review is work-specific. OUT-004 keeps the artist's represented
consent coverage attributed while limiting public identity/age language;
OUT-006 treats the artist's self-portrait claim without presuming a separate
model-release doctrine; OUT-010 keeps the head-obscured nude body object-led
while requiring subject-authority/adult-status review if it is not a
self-portrait; OUT-011 separates display of the submitted artwork from
sensitive biography, document identifiers, venue permission, and high-
resolution treatment; and OUT-015 separates the artist's mother/consent
assertion from the second sitter and poster/collage provenance. Content notices
precede OUT-006, OUT-010, and OUT-011, with an additional silhouette note for
OUT-004. No blanket guardian/model-release rule is introduced.

The publication apparatus now records edition 1.0, author/institution,
8 August 2026 research cutoff, suggested citation, three claim-level notes,
and revision history. The curatorial sequence is explicitly order rather than
rank or chronology; final acquired quantity may be fewer than sixteen. The
OUT-002 `teh` title remains source-faithful. Public GIANT spelling is
Humilevskiy with submitted Humilevskyi retained as a raw variant. The arsonic
Fingerprints DAO link is labelled indirect because it is an interview with
Guillaume (Zeblocks). Twstalker mirrors remain excluded.

Pre-rebase checks pass: focused corpus/media tests, 48-derivative media fixity,
strict UTF-8/no-mojibake, public link/anchor inventory, and rights-handbook
validation. The branch has now rebased onto exact canonical main
`4821ea52e4cb8e0f0915824fbc2946ec0f6313b8`; the release manifest is being
regenerated and the full post-rebase validation remains the final local gate.
WP-1 typed Work/Artist admission and canonical release activation remain a
later rebase. No merge or deploy is authorized.

## 2026-08-08 Keys and Gates PR #40 follow-up review

The owning PR review accepted the corpus and identified three bounded
nice-to-haves. OUT-013 now preserves the work's visual syntax in both the
authoritative `media/programs/6529NM-AP-01/accessibility.json` projection and
the typed `records/programs/6529NM-AP-01/media-manifest.json` output: the keys
spell `NO / WHERE / TO`, while the Esc key sits apart below beside the ant.
The public Work alt text is synchronized. The follow-on append-only record
`6529NM-AP-01-MEDIA-ACCESSIBILITY-2026-08-08-002` retains the superseded and
revised file hashes; it does not alter source or derivative bytes.

`scripts/check_public_links.py` now blanks fenced Markdown code blocks before
link extraction. `tests/test_public_links.py` adds a focused missing-target
fixture inside a fenced example, so documentation snippets cannot create
false broken-link findings while real local links remain checked. The Bangla
Unicode control now asserts its complete declared Bangla codepoint tuple; the
unused punctuation tail was removed.

The GLM review's apparent false positives are explicitly resolved: the
accessibility JSON and typed media manifest are modified in this diff; the
shared/root `constructed_visual_description_reviewed` status intentionally
applies to all sixteen reviewed items; OUT-011's booklet/document correction
remains tied to the retained 640px visual audit and deterministic old/new
hashes in amendment 001; the Work rights link resolves; and the fifteen Artist
profiles are complete because Hugo Faz is one canonical artist with two Work
pages. PR #40 remains draft. A later rebase onto the PR39/WP-1 integration
base must regenerate the release manifest and rerun the exact gates; no merge
or deploy is authorized.

The follow-up local gate is complete: 182 repository tests passed with one
intentional skip; bootstrap validation checked 317 JSON files; semantic,
fetch-guard, rights-handbook, media-fixity, Unicode, public-link, and
whitespace checks passed. The regenerated release manifest contains 418
entries, including 43 public Keys and Gates entries, with manifest SHA-256
`sha256:5feed6a9a45cefb4e555d4734d12896e12ef260941b07175ae3b739b9c5b6a07`
and Keccak commitment
`0x6ff753c5719c52143395c02cb7317631e55b62e52adb95f6b4e49f7bc5f28b49`.

## 2026-08-08 Keys and Gates bounded follow-up — current disposition

This section supersedes the prior PR #40 follow-up state for the current dirty
follow-up. Historical amendments 001 and 002 remain append-only records of
their former reviewed assertions; accessibility amendment 003 is the current
publication-state record. It records exact identity
`6529NM-AP-01-MEDIA-ACCESSIBILITY-2026-08-08-003`, supersedes 001 and 002 for
current state, and explains why constructor-only status returned to
`constructed_visual_description_pending_independent_review`.

The canonical accessibility JSON, Work image alts, media-join cells, and typed
manifest now agree for all 16 outcomes. OUT-008 uses the ordered
palm-plantation/residential-boundary description. OUT-011 publishes only 640;
its 1280 and 2400 local derivatives were removed from the public inventory,
with prior hashes `sha256:00f3ff73be1cfff57a5ddf3ae9890cd9a49e1de547c5883cd1ac405bcda6f985`
and `sha256:c704956b390385b6c8f2c9158455292618b8237aa3355ff6b0a2615b3f62c251`
and byte sizes 43850/104860 retained in amendment 003. Current source-record
hashes are `sha256:3a296516f19a2ef1028cfabd6004a1858d0f7eb07b5fd55d6265ae2ca9c90858`
and `sha256:798df3807f67736083af2feaf441c0534c1afa3a37b3af0a8b71546186817f42`.
The generator/schema accept evidence-based per-work public widths; media check
is 46 derivatives and 15,945,214 bytes.

The copy disposition removed unsupported “cold”/“humming” language from
OUT-006 and qualified OUT-015 poster/collage provenance. The Work pages now
use a consistent status line, content notices, and navigation. Artist coverage
is 15 canonical profiles, with one Hugo Faz profile linking OUT-002 and
OUT-011. Evidence-limited profiles are labelled concise/provisional only where
needed. Dead citations were removed rather than replaced by unverified mirrors;
Rakesh’s EatMy.News source was added to the public bibliography; Veerendra’s
“public search results” wording was replaced by an exact biography gap.

Rights review rejected the blanket private-model/guardian-release rule. OUT-004
uses the program’s identifiable-minor exclusion and treats the distant public
silhouettes as non-identifying while retaining represented-consent confirmation
as a gate. OUT-010, OUT-011, and OUT-015 keep image-specific dignity,
subject/venue/document/poster questions and content notices. Museum-created
WebP files are presentation surrogates; no effective CC0, unrestricted reuse,
CDN authorization, future on-chain right, mint, purchase, title, custody, or
accession is claimed. CDN/public presentation authorization remains unresolved.

The exact Bangla title is retained as UTF-8 source text; no unsupported legacy
mojibake claim is made. The historical program sentence “An ant is enclosed
inside the key marked Esc” remains source text; current visual/accessibility
copy records the ant beside/below Esc. The program Wave UUID typo
`4ff0223b...` was corrected to `4ff022b3-aa17-4a0a-ba78-58f64ff1d427` and a
focused source-link regression was added. PR #40 remains draft and WP-1 typed
activation/rebase remains pending. No merge or deploy is authorized.

## 2026-08-08 Keys and Gates follow-up — exact local gate closure

After the final copy and navigation refinements, the deterministic release
manifest was regenerated and checked. It now contains 417 entries, including
44 Keys and Gates public-path entries, with manifest SHA-256
`sha256:964057bc4f67849bfe02d91e1c1c5e721e8c9d77be0026637b66808f946c37c3`
and Keccak commitment
`0x8ec0e3c2ef47b204f06c5f8f870d9ec0dd07ae45a5a2f34908df03e2615723d2`.
The media manifest is current at 46 derivatives and 15,945,214 bytes; OUT-011
has only the 640 derivative in the public inventory. The source-link regression
asserts the canonical Wave UUID
`4ff022b3-aa17-4a0a-ba78-58f64ff1d427` and rejects the historical typo.

Current focused gates pass: `check_public_unicode.py` (44 public Markdown
files), `check_public_links.py` (305 local targets), `generate_program_media.py --check`,
the public-link regression including fenced-code false positives, the Keys and
Gates corpus tests, and the program-media tests. The full repository
validation and complete test suite remain the final pre-push gates. The exact
current branch head will be recorded after the signed follow-up commit; PR #40
remains draft pending WP-1 typed Work/Artist activation and its required
integration rebase. No merge or deploy is authorized.

## 2026-08-08 Keys and Gates registrar disposition — current pre-WP-1 state

This entry supersedes the immediately preceding draft snapshot where it said
that CDN/public presentation authorization remained unresolved. It does not
rewrite that historical snapshot or any source outcome. The completed current
registrar determination for all sixteen selected outcomes is
`PROVISIONAL_EDITORIAL_DISPLAY_LIMITED`. Its evidence trail is the program
record's publication outputs (curatorial subcollection page, individual
standardized object pages, and compact downloadable catalogue), the sixteen
signed `WINNER` selection records, and the retained verbatim submission
rights/consent assertions. The durable amendment is
`6529NM-AP-01-PUBLICATION-AUTHORITY-2026-08-08-005`.

The authority covers only Museum-created WebP presentation surrogates at the
declared per-work widths and Museum-authored catalogue text. It does not
activate CC0, grant unrestricted reuse, expose source/high-resolution bytes,
clear depicted people, sites, venues, posters, documents, or third-party
material, or establish mint, purchase, title, custody, acquisition, accession,
or Collection membership. Every outcome `rights_effective_status` remains
unchanged and controlling. Artists represent that consent/documentation is
available on request where applicable; no consent or private source
instrument is retained in this Museum record. If a future document is
received, it would be handled in a restricted registrar layer.

The two image-specific delivery dispositions are complete and tested. OUT-004
retains only 640 (`HTTP 200`, 45,202 bytes); its exact 1280 and 2400 keys return
`HTTP 404` after invalidation `IBOR4WFJPZAPTU36ZXYOFBWLGK` completed at
`2026-08-08T13:03:13Z`. OUT-011 retains only 640 (`HTTP 200`, 15,306 bytes);
its exact larger keys return `HTTP 404` after invalidation
`I8YFV5J3W4GCFQCZNXU39X6VYQ` completed at `2026-08-08T12:49:27Z`. Amendments
006 and 004 preserve prior derivative hashes/sizes and the derivation rule.
No source original or withheld high-resolution rendition is exposed by the
frontend projection; `source.url` remains provenance-only.

The current public corpus contains fifteen canonical source-layer Artist
profiles and sixteen Work pages, with one Hugo Faz profile linking OUT-002 and
OUT-011, exact all-sixteen accessibility-to-media-to-Work text joins, direct
Acquisition/Research navigation, bidirectional Artist/Work links, and one
consistent visitor status line per Work. Accessibility remains
`constructed_visual_description_pending_independent_review`; the constructor
has not fabricated independent approval. The raw Bangla title remains exact
UTF-8, and the OUT-002 submitted `teh` spelling remains source-faithful.

Open correspondence and registrar questions remain work-specific: authority
and preferred public credit; effective CC0/CCO instrument; depicted-person
consent where represented; source/high-resolution and layered-file scope;
staging, venue, site, poster, graffiti, document, miniature, and third-party
material permissions; source metadata and location safety; and acquisition,
title, custody, mint, preservation, and accession evidence. The public corpus
states these as evidence gaps without exposing a private checklist.

The local final gate is green: focused corpus/media and public-link tests,
fenced-code link regression, strict UTF-8/no-mojibake, 44-derivative media
fixity, bootstrap validation, semantic validation, rights-handbook validation,
fetch guard, manifest check, whitespace check, and the full suite (190 tests,
one intentional skip). PR #40 remains draft. WP-1 identity/vocabulary work is
still the blocker: no provisional Work or Artist IDs were bound, no shared
schema or controlled vocabulary was changed, and no rebase onto WP-1 main,
merge, or deploy is authorized in this state.

## 2026-08-08 Keys and Gates visitor-copy and ontology gate closure

The final visitor-copy pass covers `curated-acquisition.md`,
`curatorial-essay.md`, all fifteen Artist pages, and all sixteen Work pages.
The literal scan returned no occurrences of `exhibition`, `neither`, `rather
than`, `without`, `schema`, `manifest`, or `deployment`. The essay now names
the group and the acquisition; the gateway states that the sequence supplies
a curatorial order. No Exhibition entity or current Exhibition route is
implied. Object-level processing and focus-stacking language remains where it
describes the artwork or practice, and substantive status, rights, and
legibility boundaries remain explicit.

Evidence-limited Artist pages now lead with the practice and geography that
their named sources establish. Their concise `Further research` lines carry
the remaining authority, biography, consent, or rights questions; the former
visitor-facing `Publication note` and Museum-process phrasing have been
removed. The new corpus regression rejects the forbidden ontology and
formulaic scaffolding terms on these visitor paths. The final full suite
passed 191 tests with one intentional skip, and the public link inventory
contains 386 local targets. No provisional Work/Artist IDs were bound and the
WP-1 rebase hold remains in force.

## 2026-08-08 Keys and Gates narrow correction and provenance hardening

The local follow-up from clean head `94c5f193d56388d01828d1ee963c75ad4f5728ee`
aligns all Work Previous/Next links with the published curatorial order: the
four acquisition registers are `Apertures and exits`, `Managed movement`,
`Residual infrastructures`, and `Bodies and interfaces`, and the sixteen-page
navigation chain is tested end to end. Visitor mint language now reads
`Not yet minted; minting route under consideration`; machine/source lifecycle
values remain governed in the source layer.

The essay opening and close now carry a material comparative argument with the
same register labels as the gateway. Fight for Freedom no longer invents
tickets/timetables, repeated image claims, or unresolved graffiti agency;
Now Is Our Time uses visible marks and leaves authorship open. The Sina title
remains exact, while its public interpretation uses `the sitter` and adds no
identity or biographical inference. Six evidence-limited artist pages carry
restrained `Initial profile` expectations; GulYildiz/Gül Yıldız is supported by
the signed submission and Fujifilm profile rather than left in a contradictory
asserted/unresolved state.

The source layer now attributes OUT-004 `my children` and private-release
language to the artist, states that no instrument is retained or independently
verified, keeps OUT-011 consent/venue review open, and attributes OUT-014
automation and flood/water claims to the submission while limiting INA support
to the 1944 dam phase. Typed source URLs retain their `submitted_high_resolution_source`
role and are labelled upstream public source evidence/provenance locators, not
Museum presentation links. Visitor/media tests reject source URL projection and
restricted OUT-004/OUT-011 1280/2400 URLs; authority rows must exactly match the
accessibility and media allowlists.

The release-bound K&G research note now references the exact public OUT-011
Wave/source record while recording that sensitive artist-supplied biography was
reviewed and omitted from Museum projection. Immutable OUT-011 outcome/source
bytes remain unchanged. Publication-authority amendment 005 retains the
positive operational `PROVISIONAL_EDITORIAL_DISPLAY_LIMITED` disposition but is
explicitly a candidate pending fresh exact-commit independent review; no
reviewer identity or review time is fabricated. No WP-1 canonical Work/Artist
IDs were bound, no shared schema/vocabulary was changed, and no push, merge, or
deploy is authorized.

## 2026-08-08 Magnum WINNER status amendment

Post-merge source main is exact `4821ea52e4cb8e0f0915824fbc2946ec0f6313b8`;
Museum validation run [31252451827](https://github.com/6529-Collections/6529networkmuseum/actions/runs/31252451827)
completed green before this narrow branch was created. The authenticated
read-only `punk6529bot` readback at `2026-08-08T10:15:02.0167151Z` is the
canonical current status observation for Magnum. It changed the current Wave
observation for drop `002bfa4f-8416-48bf-b35e-38f354e9a9f0`, serial `1276093`, to signed
`WINNER`, rank `1`, rating/realtime rating `121,603,214`, and `29` raters.
The current public status is **Selected by Museum Wave; acquisition review in
progress**. This establishes Wave selection only. Formal acceptance, donor
authority, transfer, title, custody, rights clearance, technical or
preservation completion, accession, and permanent-Collection membership remain
unestablished.

The prior `2026-08-08T09:06:07.985Z` `PARTICIPATORY` observation is
historical-only (rank `1`, realtime rating `122,969,240`, 29 raters) and is
preserved, as is the signed proposal's publication-time `PARTICIPATORY`
readback. The governed receipt is
`records/proposed-gifts/6529NM-PG-2026-001/public/status-amendments/2026-08-08-winner.md`.
The proposal, Wave package, and register current views now explicitly advance
to revision `2`. Each binds its exact LF-normalized revision-one payload hash
and the canonical source commit `4821ea52e4cb8e0f0915824fbc2946ec0f6313b8`
through one ordered amendment-history entry; the retained source snapshots are
under `records/proposed-gifts/6529NM-PG-2026-001/history/`.
PR #38 remains the separate draft WP-3 scholarship corpus; this amendment does
not rebase or modify that branch.

## 2026-08-08 Magnum lineage identity follow-up

Hosted Museum validation run
[`31254820343`](https://github.com/6529-Collections/6529networkmuseum/actions/runs/31254820343)
completed green at the preceding draft head `a0d2e506101647c50a0d14a5fd12bcd8f185b89d`.
The exact-head follow-up adds a generic stable-identity binding across every
proposed-gift current view: every identity discriminator present on the
current view (`$schema`, `record_type`, `schema_profile`, `proposal_id`, or
`register_id`) must match its retained prior snapshot, and every revised view
must contain a non-empty proposal or register identifier. Current and prior
constructor timestamps must be present and timezone-aware so chronology is
enforced rather than assumed. Deterministic adversarial tests cover copied or
repointed proposal/register snapshots, missing domain identity, invalid and
missing prior constructors, and invalid current constructors.

Compatibility is deliberate: `prior_snapshot_path` remains declared in the
existing v1 amendment-history schema but is optional at that schema layer, so
the published v1 `$id` is not broken by a new required property. The generic
semantic lineage validator requires a safe, existing path for every revised
current view, and a revision-two record missing that path fails semantic
validation. No schema-id bump is required for this additive declaration plus
revision-two semantic invariant. Before ready-state review, the
status-amendment PR was draft and unmerged; the WP-3 scholarship PR remained
separate.

## 2026-08-08 Keys and Gates integration with canonical public ontology

The Keys and Gates corpus is now integrated locally with canonical Museum main
`f31ac3f6c72753d11c9dffbdd42c88fc749695ca`, the structural source release
merged through PR #41. Conflict resolution retained the later independently
inspected accessibility descriptions and the per-work public-width restrictions
for OUT-004 and OUT-011, while preserving the complete WP-1 ontology, route,
Stream-interoperability, and publication-control history.

The deterministic public-entity migration now produces 283 entity and relation
records. The closed visitor inventory contains 468 entries; its assembly bundle
contains 467 embedded entries and is 3,605,784 bytes. The complete governed
manifest contains 741 entries with SHA-256
`sha256:b16e81f1d39b64deba1028d219bfd0031c0d25963b50b9c001512bf21b2c3cfe`
and Keccak commitment
`0xf99c62ddcaaebbd275f3e27e4f4327654c7f8d280a508975d6f0844b6f095054`.
Program-media verification is closed at 44 presentation derivatives and
15,408,782 bytes. All generated artifacts are current. The branch remains
review-pending: no publication catalog, active pointer, mint, acquisition,
accession, or Collection membership has been created.

## 2026-08-09 Keys and Gates independent-review correction

The exact-head review of the integrated candidate found three substantive
release defects and the branch was held. The correction assigns Research
Publication `6529NM-RP-0002`, *Access, Control, and Exit*, at
`/museum/network/research/access-control-and-exit`; relates it to Curated
Acquisition `6529NM-CA-2026-002`, all sixteen Works, all fifteen Artists, and
the publishing Institution; and preserves every pre-existing relation ID while
appending `6529NM-REL-0165` through `6529NM-REL-0197`.

The unsupported identification of *Residual Barrier* as a Berlin Wall segment
has been corrected. The artist-attributed Berlin location is retained, while
the precise site and any relationship to the former Berlin Wall remain
unverified. The stale WP-1 handoff is now a current integration record.

The candidate is text-only. Thirteen direct Markdown image embeds were removed
so all sixteen K&G Works now honor their typed `visual: false`, metadata-only
Media authority. The governed derivatives, fixity, captions, accessibility
records, and source lineage remain available for independent review; image
display requires a later exact reviewed promotion.

The corrected projection contains 119 public entities, 197 public relations,
and one Wave status observation (317 migration records). The visitor inventory
contains 502 entries, the visitor bundle 501 entries, and the complete manifest
775 entries. Its SHA-256 is
`sha256:5523a1c33a688af86fe52139f0766d4fad5189ca66998cec84b1e14b82892482`
and its Keccak commitment is
`0x34e46f644beea8b50a69b6c6ce579772d38b97bdbcc5bc6d791d56bb127cf532`.
Bootstrap checked
655 JSON files; the full semantic validator passed; the complete test suite
passed 292 tests with one expected platform skip. No catalog, pointer, mint,
acquisition, accession, or Collection membership has been activated.

## 2026-08-09 Keys and Gates display-authority closure

The independent rights and media audit found that the candidate branch still
made the forty-four generated WebP files and direct delivery locators available
without a reviewed display-authority record. The current correction fails
closed. All sixteen active width allowlists are empty; the governed media
manifest contains zero derivatives and names no display authority; all
forty-four tracked WebP files are deleted from the current tree; and typed
Media records retain accessibility and evidence joins while exposing no image
locator, dimensions, verified current-file fixity, or visual affordance.

The append-only withdrawal record at
`records/programs/6529NM-AP-01/public/media-delivery-withdrawal-amendment-2026-08-09.md`
binds candidate commit `86b0735e4a81030f94d29973001d3b2751ba8b75`,
the former forty-four-file total of 15,408,782 bytes, and the prior manifest
and accessibility commitments. Historical delivery observations remain
recoverable from that immutable commit and the superseded amendments. They do
not operate as current publication instructions. A later restoration requires
an append-only, independently reviewed exact-commit authority naming the
approved works, widths, accessibility text, rights disposition, and any
work-specific conditions.

The corrected projection remains 119 public entities, 197 public relations,
and one Wave status observation (317 migration records). The visitor inventory
contains 497 entries, the visitor bundle 496 entries, and the complete manifest
732 entries. The final manifest SHA-256 is
`sha256:757c7b8b41fcf82464941d05337ad47e7da3f0ba522e606cf98f635947cae9ca`;
its Keccak commitment is
`0x04f34e03d39f56da26b02f0ca49a74f88282ef44109ccaaa8afe7154652a2f78`.
Bootstrap checked 655 JSON files. The full semantic validator, rights and
institutional controls, public inventory and bundle checks, Casey verifier,
NextGen compatibility tests, and public link checks passed. The complete suite
passed 294 tests with one expected platform skip. Independent ontology review
resolved all 1,010 source-record references and confirmed that permanent
Collection membership remains exactly Casey's seven works. No publication
catalog, active pointer, mint, acquisition, accession, or Collection membership
has been created.

## 2026-08-09 Keys and Gates exact-head publication-bundle correction

Hosted Ubuntu and Windows publication checks on candidate commit
`402e5ab544fb28506c3c34ff11f97d8b9903b807` correctly rejected the visitor
bundle as stale. The withdrawal amendment had received a final Markdown
formatting correction after the bundle was generated. The source inventory was
current; the embedded copy of that amendment in the bundle was not.

The bundle and complete governed manifest were regenerated from the corrected
source. Counts remain unchanged: 497 visitor-inventory entries, 496 bundled
documents, 317 migration records, and 732 complete-manifest entries. The
replacement manifest SHA-256 is
`sha256:d8bcabf12ff439511c6d09bf6445032d30bd6a00d6c679c2c869597746e43fd9`;
its Keccak commitment is
`0x8b637efce21bc0323226aa86fd1e2fc9d735c4f57c39fc61df170c3871ae77b6`.
Inventory, bundle, migration, media, and complete-manifest checks pass on the
regenerated tree. No public catalog, pointer, image delivery, mint,
acquisition, accession, or Collection membership has been activated.

## 2026-08-09 Keys and Gates final curatorial media-language correction

The final curatorial reread found four current-facing references to a public,
current, or technical derivative after active image delivery had been
withdrawn. Those references now identify the historical 640px or review copies
as the basis of the recorded observations. The public rights matrix and the
*No Key, Only Light* content note no longer imply that a derivative is active.
A visitor-bundle regression test now rejects the stale phrases.

The deterministic bundle and governed manifest were regenerated after the copy
correction. Counts remain 497 visitor-inventory entries, 496 bundled documents,
317 migration records, and 732 complete-manifest entries. The replacement
manifest SHA-256 is
`sha256:0ac6d01849dc6b182c000707f7d0928f8f952a3469497710f355a1aeb33e65a9`;
its Keccak commitment is
`0x7c4b862177eb1da2d29227d470d29c1c185878ea5efd7612b652a3096bf847c3`.
The focused K&G corpus suite passes 26 tests, including the new stale-language
controls. No public catalog, pointer, image delivery, mint, acquisition,
accession, or Collection membership has been activated.

## 2026-08-09 Keys and Gates exact-head review-thread correction

The complete unresolved-thread audit found and corrected four remaining
evidence-boundary defects. A public source locator is now described as
provenance context rather than fixity evidence. The Unicode checker reads its
codepoint assertion from the governed file rather than its own constant. The
media generator now rejects a missing or malformed width policy instead of
defaulting the policy open, while preserving an explicit empty list as the
valid withheld state. Public artist and work pages no longer assert unconfirmed
name-handle bridges or an unresolved family relationship; the unsupported
Berlin Wall Memorial source has also been removed.

The copy, bundle, and governed manifest were regenerated after those
corrections. Counts remain 497 visitor-inventory entries, 496 bundled documents,
317 migration records, and 732 complete-manifest entries. The replacement
manifest SHA-256 is
`sha256:a012eb2478d97a8d74509f56d49ff033840bb21a8a1ba4957a7cd656de3567ac`;
its Keccak commitment is
`0x5d33b27e9e745eb4cd30ef1ff26c14eab56e28130f236e8e311ea26ca4657fdf`.
Program-media tests now cover withheld, one-width, missing, non-list, Boolean,
duplicate, unordered, unsupported, and oversized policies. No public catalog,
pointer, image delivery, mint, acquisition, accession, or Collection membership
has been activated.
## 2026-08-08 WP-3 Magnum scholarship corpus [HISTORICAL / SUPERSEDED CONSTRUCTION ENTRY]

> **Handoff marker:** This construction entry predates the current rewrite and
> is retained for append-only lineage. Its proposed-gift wording and initial
> page/link/source counts are historical; current status is the canonical
> 10:15:02.0167151Z selected-review observation, and current corpus counts must
> be taken from the validated files and regenerated manifest.

The pre-branch green source-base check is [run 31252451827](https://github.com/6529-Collections/6529networkmuseum/actions/runs/31252451827) against canonical main `4821ea52e4cb8e0f0915824fbc2946ec0f6313b8`.

WP-3 created the isolated `content/wp-3-magnum/` corpus for proposed gift
`6529NM-PG-2026-001` and Curated Acquisition `6529NM-CA-2026-003`. It contains
the Magnum Photos organization profile, Magnum Photos 75 project profile, five
artist profiles, five public Work projections and essays, acquisition gateway,
group essay, acquisition narrative, caption/evidence and chronology dossiers,
source register, rights/technical/provenance record, media plan, and machine
WP-1 admission drafts.

The five public Work pages now use one visitor status line,
`Proposed in the Museum Wave · Outside the permanent Collection.`, one concise
Further research section, and a clean Source and rights colophon. They do not
publish provisional Work IDs, raw lifecycle/collection tokens, evidence-class
labels, machine-join/frontend directives, or repeated selection-status strings.
Saman’s open research asks for safeguarding/consent/caption/restricted-identity
documentation; identifying the child is not a public research goal.

The exact historical Wave media URLs remain reference/embed-only proposal media
with artist/Magnum credit, `All Rights Reserved`, and a Wave-source label. No
repository derivative, download, full-resolution claim, IIIF, preservation copy,
or Collection publication permission is inferred. The machine join maps each
work to its Wave part, exact URL, token metadata, and source record.

The strict decoded-byte UTF-8/no-mojibake check passes all 15 public pages; the
local link inventory checks 121 links; all 39 source IDs resolve; and the four
machine JSON drafts parse. WP-1 must assign acquisition-independent Work IDs,
admit the organization/project/artists/works/Curated Acquisition/publications/
media/relations as one release group, add the isolated root to the manifest, and
bind the release to the reviewed commit. No shared schema or controlled
vocabulary was changed. The 148-at-block observation and separate 149-issued
research enumeration remain separate claims.

Source PR #36 subsequently merged to exact main
`ff26543908c5d1e1851e34b597b36ab13ff20849`; the WP-3 branch must fetch/rebase
onto that main, preserve the policy/publication/ledger/index records, regenerate
the release manifest, and rerun validation before its draft/ready PR. Do not
adopt the unrelated replacement-policy draft outside this worktree.

## 2026-08-09 Magnum canonical integration candidate

WP-3 is rebased through canonical K&G main
`b021b50c8c394d3f237707eded17fe6bb394b422`. Its visitor corpus has moved from
the construction namespace into
`records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/`. Research
Publication `6529NM-RP-0003` and relations `6529NM-REL-0198` through
`6529NM-REL-0211` complete the typed publication graph. The projection now
contains 120 entities, 211 relations, and one Wave status observation.

The canonical publication join uses the enveloped 8 August observation and its
part-content hashes. The later 9 August public-safe API evidence is retained as
supplemental URL/MIME/media-state readback. It is not the graph's canonical
publication identity. Image delivery remains denied for all five photographs;
the historical URLs are citation evidence only.

Focused Magnum copy, links, UTF-8, media-policy checks and 38 public-entity /
editorial tests pass. The pre-schema candidate boundary was 534 publication
inventory entries, 533 visitor-bundle entries, and 775 manifest entries, with
manifest SHA-256
`sha256:617befc175f8f61897bd6150d85605a641210fdd2540cbfb4d579dae66a1bc80`
and Keccak
`0xed2f45eb33c639ab579345012a02dced06dc830cc066cfc0807a6f2d30979df1`.
Those commitments were superseded when the public-safe evidence and machine
records received required closed top-level governed schemas. The current
candidate boundary contains 534 publication-inventory entries, 533
visitor-bundle entries, and 777 complete-manifest entries. Its authoritative
SHA-256 is
`sha256:bbabfe4e198fe833782257496165374d80adacf37d163eb04388d317d563c4a9`
and its Keccak commitment is
`0x507e63112fb1573b866c28c89cf699f4cea51c23da702029850e10ae1aab4672`.
Exact-head review, merge, reviewed-child promotion, catalog/pointer activation,
frontend binding, and staging/production qualification remain open.

## 2026-08-09 Magnum review correction checkpoint

Candidate `93f8742cb64121cabd8a2f68ccd128879ec49a6e` was rejected by four independent
review lanes. The correction work removes unsupported child and damage-cause
assertions, suppresses direct restricted-photo links throughout visitor prose,
closes all Magnum machine schemas and the seven-part public-safe Wave evidence
schema, moves the four deterministic corpus checks into manifest-governed
`scripts/magnum/`, and includes the scholarship README in every public copy and
Unicode gate. The publication-catalog A-to-B verifier now requires those four
checks unchanged.

The regenerated correction boundary is 534 publication inventory entries, 533
visitor bundle entries, and 781 complete-manifest entries. Its authoritative
commitments live in `release-artifacts/latest/record-manifest.json`; this
manifest-bound ledger deliberately does not duplicate them.
Bootstrap validation, deterministic generation checks, 22-document editorial
and UTF-8 checks, visitor-media suppression, and 40 focused schema/projection
tests pass. Fresh exact-head review, hosted CI, merge, reviewed-child B,
catalog-activation C, and frontend qualification remain open.

## 2026-08-09 Magnum exact-evidence correction

Bot review of the corrected candidate found seven final contract issues. The
Saman and Meloni research notes now state the exact token and issuance
boundaries. The acquisition narrative separates chain transfer evidence from
donor authority, title, custody, rights, and accession. Machine records now use
one exact standalone-route policy, one closed Saman identity-inference shape,
and Work source arrays computed from the source IDs cited on each public Work
page. The Magnum Photos Organization and five Artist projections retain both
the original proposal evidence and the later research-profile evidence, with
the current profile dated to research publication rather than backdated to the
proposal. Generator compound statements were also split to satisfy the Python
style gate.

The focused editorial, media, closed-schema, provenance, and public-entity
suite passes 40 tests. The projection, inventory, bundle, and complete manifest
must now be regenerated; after that, a new signed exact head requires fresh
independent review and hosted CI before candidate A may merge.

The next review pass tightened the apparently-young-subject contract at all
three layers: schema, runtime validator, and adversarial test. A public media
record now requires non-empty accessibility text and a structural prohibition
covering both identity and age classification; child, minor, juvenile,
adolescent, teen, boy, girl, and infant classifications are rejected. The
Magnum media checker now reports malformed list and policy shapes rather than
raising an exception. The isolated A-to-B verifier also executes all four
manifest-bound Magnum checks, and its tests prove that omitting any one of them
fails closed. The supplemental signed-WINNER observation is recorded with its
exact `2026-08-09T02:04:21.7672652Z` observation time.

## 2026-08-09 Magnum final publication-boundary correction

Exact-head curatorial and media review rejected candidate `3958696820cb37faaeda61ade97aad59b82b01a8`.
The visitor corpus had admitted public historical Storm and voter manuscripts,
including five restricted source-image locators and superseded Saman age
language. The correction preserves those files as public governed evidence and
complete-manifest entries while excluding proposed-gift Wave manuscripts,
voter dossiers, resolutions, and status amendments from the website bundle.
Current scholarship remains admitted atomically. An executable regression
checks both preservation and non-delivery.

Research Publication `6529NM-RP-0003` now has a shared edition and citation
record. All 23 manuscripts carry institutional author, edition, publication
date, research cutoff, and a publication-record link. The frontend continues
to construct literal immutable source links from the exact reviewed commit in
the active publication catalog. Offeror credit, proposal-origin grouping,
Museum interpretation, artist authorship, and later donor authority are now
explicitly separate facts.

The same correction incorporates the complete bot-minor audit: URI-scheme and
source-ID checks, exact Seymour credit, row-level rights notices, date precision,
issuer-place spelling, Bar-Am append-only supersession, guarded file reads,
future-safe editorial regexes, Work-publication evidence assertions, WIP table
escaping, and targeted prose corrections. Focused gates pass; complete release
regeneration, exact-head review, hosted CI, B/C activation, and frontend release
remain open.

## 2026-08-09 Magnum exact-record correction

- Corrected generated logical URIs from duplicated `/records/records/` paths to
  stable repository-root paths.
- Rebound Wave-publication evidence to the exact later observation timestamp.
- Reduced Magnum Photos 75 to one typed organization-originator relation plus
  five Project-to-Work context relations. Photographer authorship remains at the
  independent Work level.
- Retired relation IDs `6529NM-REL-0159` through `0164` through append-only
  tombstones; no identifier was reused.
- Regenerated projection: 120 entities, 205 relations, one Wave status
  observation. Focused 44-test, bootstrap, editorial, media, inventory, and
  bundle checks pass.
- Complete pre-commit qualification passed: 306 unit tests with one Windows
  platform skip, the full Museum/Casey validator, Casey package verification,
  the 22-file diligence-manifest check, fetch guard, manifest checks, and
  whitespace validation. Exact-head independent review and hosted CI remain.

## 2026-08-09 Magnum visitor-boundary correction

Independent curatorial and rights/privacy review rejected exact candidate
`e18bbf64135ca0b23ce6c6992a0927c568a357b0`. The visitor bundle had admitted the
full Wave publication receipt and Bar-Am accessibility amendment, preserving
restricted image locators, while generated graph records exposed direct paths
into excluded decision history. Research Publication `6529NM-RP-0003` also
described only one catalogue essay although the manuscript claimed a complete
dossier.

The correction retains all source records in the complete release manifest,
excludes the two locator-bearing JSON records from visitor delivery, replaces
raw decision-history locators in public graph evidence with the public Wave drop
or exact scholarship pages, and binds lifecycle facts to the stable WINNER
observation record ID. `6529NM-RP-0003` is now a research dossier whose machine
profile enumerates 21 exact component manuscripts. New regression tests scan
the JSON visitor boundary, reject missing WINNER-record bindings, and fail if
raw proposal or Wave-history paths re-enter the public graph. The corrected
boundary contains 518 inventory entries and 517 visitor bundle entries.

Focused tests and the full Museum/Casey validator pass. Complete qualification,
fresh exact-head independent review, hosted CI, merge, reviewed-child promotion,
catalog activation, and frontend qualification remain open.

## 2026-08-09 Magnum visitor-reference review

- Exact candidate `be98961c70ccbc184c8fdf534f0f00a6b3036f47` passed hosted
  Ubuntu, Windows, publication, catalog, and Museum validation, but independent
  ontology review rejected its visitor-reference surface.
- Corrected scope: ten public manuscripts, the local-reference checker, its
  adversarial tests, and deterministic publication/manifest regeneration.
- Public manuscripts no longer link to excluded machine records, raw Wave
  receipt paths, or direct Arweave metadata. Stable Museum IDs, the public Wave,
  and the public source register carry the visitor citations.
- The new publication-inventory-aware gate fails closed when a visitor document
  links outside the atomic website corpus or exposes a complete-manifest-only
  evidence marker.
- Merge remains blocked on exact-tree qualification, fresh hosted checks, and
  terminal verdicts from independent curatorial, rights/privacy, ontology, and
  reproducibility reviewers.

## 2026-08-09 Magnum protocol-relative media rejection

- Rights/privacy review rejected exact candidate
  `f7334a5037f6f9921ee6eff5513ec6521b39919d` despite a clean current visitor
  corpus: scheme-relative restricted image targets could evade both visitor
  validators.
- The corrected gates reject remote image embeds under any absolute URI scheme
  or protocol-relative form and normalize restricted locators to their
  scheme-relative spelling before comparison.
- A dedicated regression reproduces the reported `//arweave.net/...` bypass.
- The remaining three reviews of the rejected commit were stopped. All four
  lanes must restart against the next exact candidate.

## 2026-08-09 Magnum canonical-locator rejection

- Rights/privacy review rejected exact candidate
  `21300d9eb7489c584afc93a24de9ae639096330f`: uppercase hosts, explicit default
  ports, and percent-encoded paths could still identify a restricted asset
  without matching its stored URL string.
- Both visitor gates now canonicalize overlapping HTTP(S) and scheme-relative
  locators across host case and trailing dots, IDNA, default ports, bounded
  percent-decoding, dot segments, backslash separators, query/fragment forms,
  encoded nested URLs, and extra post-scheme slashes; malformed host controls
  are rejected.
- The local-reference checker now consumes the exact five-Work media join and
  independently rejects all ten restricted source and historical Wave
  locators; the media-policy checker retains the same closed set.
- Tests exercise Arweave and CloudFront variants through both validators. All
  four independent lanes must restart after the next signed exact candidate.

## 2026-08-09 Magnum one-slash locator rejection

- Rights/privacy review rejected exact candidate
  `29263fcd909465ec69df182be27387ee4da79267`: a restricted external locator
  written with one or zero slash characters after `http:` could still be
  resolved by a browser but was outside the validator extractor.
- Both visitor gates now recognize zero-or-more slash/backslash spellings after
  HTTP(S), normalize the scheme boundary, and compare the resulting host, port,
  and path to the exact restricted media set. Browser-discarded tab/newline
  controls and CommonMark punctuation escapes are removed in the decoded scan
  before comparison; active raw HTML/CSS resource affordances are independently
  prohibited.
- Adversarial tests cover Markdown, reference-style Markdown, HTML-anchor, and
  CSS-container forms. The other three reviews were stopped; all four lanes
  restart only after the new candidate is signed and pushed.

## 2026-08-09 Magnum research-cutoff rejection

- Curatorial review rejected exact candidate
  `d812b1cc7656d39d33fa2c9e72ecb6e5521c0008`: its stated 8 August 2026
  research cutoff preceded source-register observations S53 and S54 on 9
  August, including an observation used by the rights/technical dossier.
- The publication record and every component header now use a 9 August 2026
  cutoff. A deterministic editorial gate parses the canonical cutoff and
  rejects any later ISO-dated source-register observation; a regression test
  restores the rejected 8 August value and requires failure.
- The remaining three reviews were stopped before mutation. Complete
  regeneration, validation, a new signed candidate, fresh hosted CI, and four
  entirely fresh independent reviews remain mandatory.

## 2026-08-09 Magnum escaped custom-scheme rejection

- Rights/privacy review rejected exact candidate
  `e10866237b4e3dfe57dabc4e444b6302425e645e`: a CommonMark-escaped or
  HTML-entity-encoded `ar://<transaction-id>` reference bypassed both visitor
  verifiers even though the rendered destination recovered the prohibited
  custom scheme.
- The local-reference and media-policy gates now share equivalent HTML,
  bounded percent, control-character, and CommonMark decoding before rejecting
  every `ar:` custom-scheme locator. Tests reproduce escaped reference-link,
  entity-encoded HTML-anchor, and percent-encoded inline-link forms through
  both gates.
- The parallel replacement reviewer was stopped before mutation. A newly
  signed exact candidate, complete deterministic qualification, hosted CI, and
  four entirely fresh independent reviews remain mandatory.

## 2026-08-09 Magnum IDNA trailing-dot rejection

- Rights/privacy review rejected exact candidate
  `a5ad49c945501b94b948a246d44836ed4881c176`: Unicode IDNA label separators
  appended to restricted hosts were converted to an ASCII DNS root dot after
  the canonicalizers had already stripped ordinary trailing dots.
- Both visitor gates now strip the root marker after IDNA mapping. Regressions
  cover U+3002, U+FF0E, and U+FF61 on every governed token-source and Wave media
  locator, in bare, inline, reference, and raw-anchor forms, through both
  independent validators.
- The other three reviews were stopped before mutation. Complete
  qualification, a new signed head, hosted CI, and four fresh independent
  reviews remain mandatory.

## 2026-08-09 Magnum C0-control locator rejection

- Rights/privacy review rejected exact candidate
  `adaed1a21f31b15a18703c350a0802fa02602696`: C0 controls appended to a
  restricted media URL survived both comparison keys even though browser URL
  parsing discarded them and recovered the governed locator.
- Both visitor gates now compact the complete ASCII C0 range and DEL before
  comparison. Regressions cover every control on all ten governed locators in
  bare, inline, reference, and raw-anchor forms through both gates.
- Three other lanes had accepted the rejected bytes. Complete qualification,
  a new signed head, hosted CI, and four fresh independent reviews remain
  mandatory.

## 2026-08-09 Magnum control-target path rejection

- Rights/privacy review rejected exact candidate
  `1f01f43ca717fc486593afab73f160316f188652`: NUL-prefixed and
  scheme-inserted Markdown targets crashed the local-reference gate during
  path resolution, although the media-policy gate rejected them.
- Markdown targets are now bounded-decoded before classification; control
  characters and invalid platform paths produce controlled gate errors.
  Regressions place every C0 control and DEL at four URL boundaries for all ten
  governed locators and four rendered forms through both gates.
- The other three reviews were stopped. Complete qualification, a new signed
  head, hosted CI, and four fresh reviews remain mandatory.

## 2026-08-09 reviewed-projection hosted replay correction

- Candidate A `1e8c6f60f1fd2d23e972455cef193ccd43b8e515` merged with the complete
  pending public corpus. The exact reviewed projection passed its explicit
  reviewed-mode replay, but the hosted workflow still invoked the pending-only
  default generator check and would reject candidate B.
- A small candidate-A increment adds a closed existing-review-state replay:
  every generated record must be uniformly pending or uniformly reviewed with
  one identical complete review binding. Mixed or malformed states fail.
- The command remains a reproducibility check, not review authority. Candidate
  B will be rebound to the new direct parent and manifest commitments, then the
  publication catalog will independently enforce the review-only A-to-B delta.

## 2026-08-09 public identity inventory completion

- Canonical reviewed B2 `311ae4281893f404472b8f7ba94454a57a2cd572`
  passed hosted run `31318296722` on all six jobs.
- The strict frontend assembler then identified four generated public entities
  absent from the governed identity inventory: `6529NM-I-0001`,
  `6529NM-C-0001`, `6529NM-ACC-ENT-0001`, and `6529NM-RP-0001`. The latter's
  canonical research route was also absent from the slug inventory.
- Catalog activation was interrupted before mutation. No catalog or pointer
  artifact was created from B2.
- Candidate A3 expands identity bindings to every generated public entity type,
  resolves singleton identities through the inventory, enforces exact graph to
  inventory equality, adds adversarial coverage, and restores all generated
  records to pending review.
- A3 retains the 776-entry release boundary. Exact commitments are computed
  after all governed bytes are final and recorded outside this self-covered
  ledger in the candidate review and release evidence.
- Required continuation: qualify and merge A3; independently generate and audit
  direct-child B3; activate catalog C only from canonical B3; then provide exact
  C commitments to the frontend lane.

## 2026-08-09 Casey Reas public media correction

- Construction is isolated from exact canonical base
  `a9a925861c654f71a85f0129ee5c0ba8ee71e9e4`; the dirty saved-project checkout
  is untouched.
- Append-only source amendment `6529NM-MEDIA-PRES-AMD-2026-08-09-001`
  supersedes exact defective projection snapshot `...-000`. The predecessor
  binds reviewed C4 source `2733944555ae0f80242ec895558bdb7fba7115d3`
  and all twenty-one affected record commitments.
- Seven official Art Blocks PNG stills use IDs `MED-0045`–`0051`, visual primary
  order 1. Existing official generators `MED-0010`–`0016` are visual sandboxed
  interactive media at order 2. Relations `REL-0212`–`0218` bind the stills;
  `REL-0126`–`0132` retain generator identity with corrected order.
- Exact per-object credit, CC BY-NC 4.0 record/link, accessibility text, source
  URL, and observed geometry are bound. Every verified still digest is limited
  to the exact observed mutable-host image response; future bytes and the live
  generator are excluded, and no response is claimed as a retained preservation
  master. Pre-Process `2400 × 1349` is PNG geometry, not canvas geometry.
- Preservation and token JSON remain nonvisual. Magnum and Keys and Gates
  presentation states remain unchanged and are protected by graph validation.
- Candidate A construction is locally qualified: bootstrap checked 690 JSON
  files; the full Museum/Casey validator passed; all 340 generated records,
  inventory, visitor bundle, and complete manifest replay exactly; and the
  complete suite passed 323 tests with one expected Windows platform skip.
  Closed-affordance and exact presentation regressions were added, and the
  constructor audit findings were resolved. The exact manifest commitments
  remain in the generated manifest rather than this self-covered ledger.
- Required continuation is the frozen candidate A commit, exact-head Luna-max
  review, PR/bot/CI convergence, merge, direct reviewed B, catalog C, immediate
  frontend #3695 rebind notice, and exact-green final merge.

## 2026-08-10 Casey media candidate A1 review boundary

- Exact candidate A1 `c008b95af07576622528930b642e0a8f6a6a3d65` passed all six hosted jobs in
  GitHub Actions run `31343115128`.
- The first independent Luna-max lane re-fetched and matched all seven official
  Art Blocks PNG responses and live generators and found no substantive media,
  rights, accessibility, ordering, source-amendment, Magnum, Keys and Gates, or
  release-integrity defect in the reachable A1 tree.
- That lane's formal exact-head verdict is non-authorizing because it failed an
  unrequested one-nibble candidate spelling rather than the supplied A1 SHA.
  Its actor will not be used to generate reviewed B.
- Independent release preflight also confirmed `docs/control-plane.md` retained
  the pre-correction `120 / 205 / 326` projection counts and obsolete
  all-Works-displayable wording. Candidate A2 corrects those statements to the
  current `127 / 212 / 340` graph and the intentional Casey-visual versus Keys
  and Gates/Magnum metadata-only boundary, with a regression test.
- Required continuation is deterministic regeneration and qualification of a
  new frozen A2 head, fresh exact-head Luna-max review by a different actor,
  hosted bot/CI convergence, and only then direct reviewed B and catalog C.

## 2026-08-11 exhibition media and accession presentation

- Keys and Gates now has 44 active Museum-hosted WebP presentation derivatives
  for all sixteen selected Works. OUT-004 and OUT-011 remain 640 pixels only.
- Independent visual review completed with four accessibility corrections and
  no unsafe contextual-display finding. The current accessibility state is
  `constructed_visual_description_reviewed`.
- Conflict at Its Edges now projects the five exact signed Wave images with
  credits, All Rights Reserved labels, fixity, and closed UI affordances.
- The current Conflict status is “Selected by Museum Wave; accession processing
  in progress.” Scholarship, provenance, rights, technical, display, and
  preservation work are the downstream accession package. Only title transfer,
  custody receipt, certificate delivery, final accession, and Collection entry
  remain open.
- The frontend rebuild is art-first and tiered: Works first, curatorial reading
  second, accession record and sources third. Artist and Work routes resolve
  media only through explicit governed relations.
- Source validation passes with 691 JSON files, 340 pending generated records,
  109 focused tests, 44 derivative checks, and the exact Magnum media-policy
  guard. Candidate A must now be frozen, independently reviewed, advanced to a
  reviewed direct child, and catalog-activated before frontend release.

## 2026-08-12 downstream accession media boundary correction

- The Museum confirmed that image review and public catalogue treatment belong
  to downstream accession work. They are not a separate presentation or
  governance process.
- The five Conflict Media entities now project exact observed byte size and
  Wave publication part from the existing accession evidence. This preserves
  the deliberate-load gate for the 16,871,807-byte Palmyra image while keeping
  the raw Wave receipt and token-source locators outside the visitor corpus.
- The schema requires both facts for historical Wave media. The deterministic
  generator emits null for other media roles and exact values for all five
  Conflict records; a focused regression binds Media IDs 0003 and 0041-0044 to
  parts 2-6 and their observed byte sizes.
- Candidate-A regeneration now covers 694 JSON files and 340 pending generated
  records. Bootstrap, schema/record validation, manifest idempotence, and the
  complete repository suite are running before the candidate is frozen.

## 2026-08-12 Conflict accession-media delivery continuity

- Retained staging visual review of frontend runtime `b175c5341aaba7db7aa08da7d867cfc33d0e30c5`
  found the first Conflict photograph blank. Chromium reported
  `net::ERR_BLOCKED_BY_ORB` for the historical Wave-upload CDN locator. The
  automated staging packs had passed, so this is also a retained test-coverage
  finding; production promotion was withheld.
- The five exact Arweave token-source locators, byte sizes, dimensions, and
  SHA-256 digests were already governed in the accession machine package.
  A schema-validated append-only amendment makes those fixity-verified sources
  the active display sources while retaining the Wave-upload locators in each
  Media Reference and manifestation as historical publication evidence.
- This is downstream accession work: technical review, contextual image
  delivery, accessibility, rights, and catalogue publication follow Wave
  selection. It is not a second curatorial decision and does not alter title,
  custody, preservation, formal accession, or permanent Collection status.
- The active restrictions remain All Rights Reserved, acquisition/artist/Work
  context only, no download, zoom, fullscreen, source opening, derivative,
  responsive recompression, IIIF, or preservation-master claim. The 16.9 MB
  Palmyra source remains deliberate-load only.
- The machine amendment binds the prior revision-2 file hashes and prior Media
  payload hashes; integration, join, and Work projections are now revision 3.
  Fixity remains the exact 8 August observation. The 12 August event is the
  browser delivery review and display-source decision, not a new byte claim.
- Required continuation is corrected candidate A generation and validation,
  independent exact-head review, reviewed B, catalogue C activation, frontend
  adapter qualification, and a fresh staging visual/E2E pass before production.

## 2026-08-12 atomic downstream accession amendment publication

- Independent frontend review found that duplicated inline Media fields alone
  could not prove the exact per-Work mapping in the active media-source
  continuity amendment. The amendment is now an atomic visitor-publication
  control document so the adapter can verify every displayed source against it.
- Proposal-time facts retain proposal dates. Rights and technical conclusions
  created by downstream accession review use the amendment observation time;
  Media labels no longer make proposal evidence read as a pre-selection
  accession conclusion.
- The Wave remains the acquisition decision. This correction governs the
  downstream accession record and display source only; it creates no title,
  custody, preservation master, accession, accession number, or Collection
  membership.
- Candidate A CI exposed one expected policy collision: the visitor-reference
  checker treated the newly atomic control JSON as visitor prose. The checker
  now admits only the exact media continuity control path; its general
  manuscript and adjacent-path prohibitions remain closed and are tested.
- Exact follow-up candidate A is `363ab8c0910bab523ec69a754112fb8ce50e054c`.
  Its complete manifest is
  `sha256:0b4f8a83095ce3496524f6bd9196fde813aa6754c6d18714633c7b217c34c01b`
  / `0xac73dfbdff1e299ebcb5c6d1bb6e190d5900b4d58d10019562f3092743773eda`.
  Fresh exact-head CI and independent review are in progress.

## 2026-08-12 future publication/catalog verification performance

- A separate future-process implementation replaces publication/catalog
  per-file `ls-tree`/`cat-file blob` spawning with one exact commit-tree index
  and deterministic, bounded `git cat-file --batch` reads. The batch reader
  is commitment-driven and fail-closed; it does not change Museum content or
  frontend presentation.
- The matched fixture benchmark moved from 25.640 seconds / 863 Git
  subprocesses to 0.938 seconds / 23 Git subprocesses, with four batch reads
  and zero legacy blob reads. Exact byte, missing-object, malformed-response,
  and no-per-file-spawn tests are in place.
- The durable process contract and benchmark ledger are in
  `docs/control-plane.md` and
  `notes/wip/2026-08-12-publication-catalog-batched-git-reads.md`. This work
  is intentionally non-blocking for the active art-first production release.
- Manifest regeneration and complete local validation are green. PR #57 is
  ready at commit `ae6f833`, with all six required Ubuntu/Windows jobs still
  pending and the `6529seize-maintainers` team requested. CodeRabbit reported
  a temporary review-rate limit without actionable findings. Exact-head bot
  or maintainer review, resolved threads, and green required CI remain gates;
  merge is not authorized by this ledger until all are satisfied.

- CodeRabbit then completed review at `079f44c` and identified one valid
  memory-retention issue in the reader cache. The fix bounds the cache to two
  commit readers and adds explicit CLI/finally release; the focused suite is
  green at 42 tests. The full local suite is green at 331 tests (one skipped)
  in 458.866 seconds. The fix head `0e63c74` has all six required CI jobs
  green, and the addressed thread is resolved/outdated. A fresh CodeRabbit
  re-review was rate-limited; maintainer approval remains open.

- Final PR head `31d6f3c2c246bf5786df6132a074a6c2b3f1cb08` completed the fresh
  exact-head CI run `31602796374` green on all six required jobs, including
  deterministic Windows. The addressed CodeRabbit thread remains
  resolved/outdated; fresh bot re-review was externally rate-limited. The
  `6529seize-maintainers` team is still requested but has not approved, so PR
  #57 remains intentionally unmerged until the required exact-head review gate
  is satisfied.

## 2026-08-12 Magnum accession and full-site correction

- The institutional current state is fixed: Casey Reas accession
  `6529NM.2026.001` and Magnum accession `6529NM.2026.002` are completed gifts
  in the permanent Collection; Keys and Gates remains selected, unminted, in
  process, and outside the Collection.
- Finalized custody evidence at Ethereum block `25,741,809` binds all five
  Magnum token manifestations and transfer receipts to the Museum Safe.
  Custody remains distinct from selection and accession authority.
- The Magnum display position now records the Museum's interpretation that
  ordinary credited institutional display, publication, and accessibility use
  follow ownership as they do for another museum. Copyright, commercial
  reproduction, derivatives, licensing, print, and AI-training rights are not
  claimed.
- Candidate records add accession `6529NM.2026.002`, five object/rights/technical
  records, formal gift acceptance, title review, an accession certificate, a
  completed-status amendment, one Accession entity, five accession relations,
  and five permanent Collection relations.
- Public machine projections now require the accessioned state instead of the
  superseded selected/outside-Collection state. Historical PARTICIPATORY and
  WINNER observations remain append-only and are still governed by exact source
  records after the later accession observation.
- The pending graph is 128 entities, 222 relations, and one Wave observation.
  The permanent Collection is exactly 12 Works: seven Casey and five Magnum.
  Bootstrap and full Museum validation are green; complete unit tests are
  running. Independent exact-head review, reviewed B, catalogue C, canonical
  and frontend PR review, staging, production, and every-route audit remain.
- Durable detailed handoff:
  `notes/wip/2026-08-12-magnum-accession-and-full-site-correction.md`.

## 2026-08-13 responsive Magnum Collection delivery

- The live Collection exposed exact source files as ordinary card payloads. The
  five Magnum JPEGs total 24.4 MB, including a 16.9 MB Palmyra source. Lazy
  loading delayed the transfer but did not reduce it; the page supplied no
  `srcset` or smaller approved source.
- The corrective package applies the Museum's existing deterministic
  `6529NM_WEB_PRESENTATION_WEBP_V2_Q82_M6_FIXED_ICC` profile at 640, 1280, and
  2400 pixels to all five fixity-verified sources. It creates fifteen immutable
  content-addressed WebP copies totaling 4,456,502 bytes and records every
  source/derivative hash, dimension, byte size, colour conversion, and CDN key.
- `6529NM.2026.002.DISPLAY-01` records the narrow institutional-display basis:
  no crop, watermark, retouching, content alteration, download right, general
  reproduction, commercial reuse, licensing, derivative licence, or AI
  training. The Arweave files remain the recorded sources and are not the
  default page payload.
- The frontend follow-up must read the accession presentation manifest from the
  exact catalog-bound source, emit responsive `srcset`/`sizes` on every Magnum
  card/hero/detail image, and prove with a cache-disabled browser trace at 390
  and desktop widths that ordinary scrolling never requests an Arweave source.
- Museum source validation and the responsive manifest verifier are green.
  Publication inventory, visitor bundle, and release manifest were regenerated.
  Exact schema validation, immutable S3 upload/header readback, and a public
  CDN byte-hash readback are complete. Source PR #59 is open with its primary
  validation lanes green; remaining gates are final bot disposition and merge,
  frontend integration, staging E2E, production E2E, and live visual/network
  audit.

- The completed-accession candidate now records five distinct Magnum receipt
  transactions rather than one false aggregate event. Each token is bound to
  its exact receipt and Transfer log; the control-plane regression covers both
  this multi-transaction lot and Casey's legacy single-transaction lot.
- The rights projection now separates ordinary credited museum display,
  publication, and accessibility from copyright and general reuse. General
  reproduction, print, derivatives, AI training, and preservation-master use
  are denied; static-image migration/emulation is not applicable.
- An independent audit found and the constructor corrected two current-state
  prose errors: the technical dossier no longer says accession is open, and
  the 9 August donor-ownership observation is explicitly historical and
  superseded for current custody by the 12 August finalized record.
- Full local canonical validation is green at 332 tests (one platform skip),
  with Casey package verification and all Magnum editorial/media/integrity
  checks green. The candidate still requires an exact-commit independent
  review, reviewed-B promotion, catalogue activation, hosted CI/bots, merge,
  frontend qualification, staging, production, and every-route live audit.
- Source PR #59 now carries the required review-pending public projection for
  this changed publication. This is candidate A: no visitor-facing catalogue
  pointer moves until an independent reviewer records reviewed B against this
  exact candidate and the append-only catalogue activation is merged.

## 2026-08-15 Research publication copy and routing correction

- Scope is limited to the public Research edition: the Casey Reas, Keys and
  Gates, and Magnum acquisition essays plus the institutional-practice,
  rights, data-architecture, and scholarship pages exposed in Research.
- The Magnum Research Publication now designates the catalogue essay as its
  readable publication document. The administrative publication record remains
  evidence and no accession, Collection, rights, custody, or program status
  changes.
- Public copy corrections remove formulaic contrast and process boilerplate
  while preserving every factual and evidentiary claim. Revision histories
  record the edit on each changed manuscript.
- Required continuation is pending public-entity generation, deterministic
  validation, exact-head independent review, reviewed B, immutable catalogue C,
  then frontend production-build full-page screenshot review at desktop,
  tablet, and mobile before any frontend PR.
- Candidate A `4fc04577367a6fd650916ea47d7913babd2d0448` was independently
  blocked by `codex-reviewer:museum-publication-source-001` at
  2026-08-15T17:49:08Z. The review identified a stale `1.5.0` Casey source
  version and an accidental removal of the data-architecture publication's
  explicit `not an adopted governance policy` boundary.
- The Casey source version is now `1.5.1`, matching its public essay and
  Research Publication record. The policy boundary is restored verbatim.
  Generated entities, inventory, visitor bundle, and release manifest were
  regenerated; the corrected manifest is SHA-256
  `sha256:599762baf3757a319be23b6cfb0cac4e2a5c9c98ee2e36c8a58f745bfddca78d`
  and Keccak
  `0x8864081c5c94d29a6400649fe84f64ee227126646a6c50538eefb26ba0a1b303`.
  Repeat deterministic validation and fresh exact-head review remain required.

## 2026-08-16 Research exact-page screenshot gate

- Frontend candidate `e0b0652b4382f07555cb76c7b6895d148ff026e6` rendered
  eleven Research routes at desktop, tablet, and mobile as a 33-image corpus.
  Mechanical checks reported zero blockers.
- Independent museum/curatorial and UX/visual reviews passed all 33 images.
  Independent copy/editorial review blocked six visible public-copy defects.
- Source corrections now remove the internal chronology and architecture
  instructions, duplicated generative/on-chain openings, Casey contrast
  formula, and Keys and Gates opaque metaphor. No collection or status fact
  changes.
- Required continuation: regenerate public projections and commitments,
  perform exact-head reviewed-B/catalogue activation, merge the source PR,
  rebuild the frontend against that exact source, and repeat the complete
  screenshot and three-lens adversarial review before frontend merge.
### 2026-08-23 - Vera Molnár accession and production release opened

Authenticated exact-drop readback reports Museum Wave proposal serial
`1296797`, drop `d09d3c3b-d354-4e39-9e1f-1e676e3cb62e`, as `WINNER`.
The selected object is *Themes and Variations* #210,
`eip155:1/erc721:0xe034bb2b1b9471e11cf1a0a9199a156fb227aa5d/210`.

Ethereum transaction
`0x618603d9f21dc09a4a7b2d6b6b242cc337127e8052116d0ee28c6c25f012a5cd`
succeeded in block `25,816,958` at 2026-08-23 09:27:59 UTC and transferred
token `210` from `social.6529.eth` to `networkmuseum.6529.eth`. Independent
latest-head `ownerOf` reads across four RPC transports returned the Museum
address. Finalized-block `ownerOf` and `getApproved` reads then returned the
Museum address and zero approval at block `25,816,984`, hash
`0x4f478846f35928cf4ead31161b54ffc601e9a9a519e035c73767aa3284b119d5`.

The six-hour release is tracked in
`notes/wip/2026-08-23-vera-molnar-accession-and-release.md`. Source work runs
on branch `codex/vera-molnar-accession` from canonical base `a3977a8f`.
Required output includes the complete accession/evidence/reviewer package,
finished artist/project/acquisition/object scholarship, governed responsive
media, atomic frontend activation, exact 1440/820/390 full-page adversarial
museum/UX/copy review, source and frontend PR review/CI, staging E2E,
production E2E and live visual readback.

The custody package completed against finalized block `25,816,984`, hash
`0x4f478846f35928cf4ead31161b54ffc601e9a9a519e035c73767aa3284b119d5`.
It retains the successful receipt, exact Transfer log and EIP-1898
`ownerOf(210)` / `getApproved(210)` reads under summary SHA-256
`sha256:a4f3b10199b566c619c164e352be85072bb71197e2328834ab2d6f2efdd5987b`.
The official Art Blocks metadata, 2400-pixel preview and exact Wave publication
are retained under source-evidence manifest SHA-256
`sha256:71fb6066e1113e22c8586e195bfb8d553dcc8c4d7dec5b33de3ae47d3ebcafe5`.
The exact on-chain project scripts and runtime responses are retained in the
technical evidence package, whose manifest SHA-256 is
`sha256:da5fb28d5c55bc0ae480bf76582e0f47d1db246f4cdd691aa1b2ae162e1d4ccb`.

### 2026-08-23 11:15 UTC - Vera source candidate ready for exact review

The complete constructed accession, evidence, public scholarship, responsive
media, and public-entity projection now pass the bootstrap and full Museum
validators. Focused accession/proposal/entity regression is 88/88. The
candidate projection contains 136 public entities and 233 relations; the
release manifest is SHA-256
`sha256:6ea2956b80d1049fba3fb44751e3de5df21e316c9ec32b0cd1d8b7b611105502`
and Keccak
`0x84d29232bbddfee5b9654bd584ffb12cfe78e1a3e833f140e3e085a8582c64e0`.
The media manifest remains constructed and pending review until candidate A
is committed. The next source mutation is the exact-review B transition.

### 2026-08-23 11:48 UTC - Vera source candidate A2 sealed

Independent registrar review confirmed the accession facts, transfer,
finalized custody, title, rights, Stream-compatible envelopes, entity graph,
and public media mapping. It also caught two publication-package defects: a
raw-byte evidence manifest that did not survive Linux checkout and a stale
visitor corpus bundle. The retained technical text files are now LF-stable;
the evidence package can refresh its manifest from retained observations
without another network acquisition; and the visitor bundle, Stream
commitments, release manifest, and accession condition report have been
regenerated. The corrected source candidate passes bootstrap validation, the
full Museum validator, and the exact manifest check with release SHA-256
`sha256:f197aa99627e150601156109ff90557463d1e899c5b046d97a20a0e7ad1bb476`
and Keccak
`0x8230d2915ab9e9ba0e4ac08afb13caae842d3bb5d4489fb69065fb33ae13a956`.
The complete deterministic test suite and exact-candidate independent review
are running in parallel.

### 2026-08-23 12:02 UTC - Vera candidate A3 curatorial corrections

Candidate A2 passed independent registrar/technical review at
`2026-08-23T11:54:43.724Z`. Independent curatorial/editorial review then
blocked release on an incorrect proposal edition value, an imprecise media
description, overstatement of the Wave API `is_signed` field, one chronology
fragment, and several process-sounding or categorical sentences. Those
findings are corrected in candidate A3. The entity generator now preserves
the historical constructor for existing records and assigns the Vera task
constructor only to the nineteen new Vera entity/relation records. Candidate
A remains intentionally review-pending under the repository's A-to-B control
plane; no review-pending projection will be merged or published.

The three immutable WebP derivatives are present at their governed CDN URLs.
Browser-equivalent HTTP readback returned 200 for 640, 1,280, and 2,400 pixels;
each response matched its declared byte size and SHA-256 and carried
`image/webp` plus `public, max-age=31536000, immutable`. Three temporary copies
uploaded under an incorrect unused prefix were deleted after exact-key
verification. The corrected source candidate passes bootstrap and full
validation, entity migration replay, media verification, and manifest replay
with release SHA-256
`sha256:3ee2d934f6bd1a6b7c889b5e8c4dffc13b425899e9e244da0ac37f7224000c47`
and Keccak
`0xdc0065dde654ad35aae58016b3f56d6b21bd7ff1c42bfbdb0f8d229ade91743d`.
The media generator now rejects locale-formatted timestamps and preserves
canonical RFC 3339 UTC in both the manifest and its constructor record.

Registrar review of A3 found that the public-entity test fixture still used a
13 August review time, now earlier than the Vera records' 23 August
construction. The production generator correctly rejected that impossible
sequence. Candidate A4 advances the fixture beyond construction and is
subject to a new exact-commit full-suite run and independent review.

Candidate A4 also removes ambiguous “signed Wave” language from the Vera
publication. The retained API field is now named `api_reported_is_signed`, the
method is `wave_api_status_readback`, and the public record states that no
independent cryptographic signature evidence is asserted. Martin Grasser's
collaboration paragraph is consolidated. The corrected candidate passes
bootstrap and full validation with release SHA-256
`sha256:6dea14f6c9cba6d7f08933f24bc60c2770ca26d4c2f18133c51c72454db6c931`
and Keccak
`0xbc100acb049cc99548eb3d3314b8f4ce0c07813e9fea65490f41c25745341c15`.

### 2026-08-23 13:06 UTC - Vera candidate A5 publication boundary

The first reviewed promotion exposed a real catalog defect and was withheld:
the visitor inventory admitted Vera's generated entity graph but omitted the
accession certificate, statement, gift authorization, object, rights,
technical, Wave observation, reviewed presentation manifest, and responsive
media from the immutable review boundary. Candidate A5 corrects the boundary
before publication. It adds deterministic pending/reviewed transitions for
the direct accession records and presentation manifest, requires those exact
records in both candidate A and reviewed B, and constrains B to review fields,
delivery approval, and deterministic bundle/manifest consequences. The
frontend does not consume the two superseded Casey media-amendment controls;
they remain in the complete repository manifest but are removed from the
visitor assembly bundle so a pending legacy control cannot leak into the
active corpus. Candidate A5 is review-pending; it is not a publishable tree.

### 2026-08-23 13:24 UTC - Vera reviewed source and catalog activation

Independent review approved exact Candidate A
`2e6e05f1e0b60983b0a1d27cc767326c2d84d00c` at
`2026-08-23T13:22:21Z`, bound to manifest SHA-256
`sha256:f6c720b94f7aceb2cdfcfe6b619fabdc476c9939de9cf18a5bc77b29b0284b08`
and Keccak
`0x4d6c76a0cd08e7ce6fd54945b1f378c55b39581c9c897ec274fdb4ad9dffdedb`.
Reviewed B is `8878c4eec8290a0f25975693d44259aa2109600a`.
The exact A-to-B verifier accepted the 380-path delta: 377 envelope records,
the Vera presentation manifest, visitor bundle, and whole-release manifest.
Catalog C is
`6529NM-PUBCAT-8878c4eec8290a0f25975693d44259aa2109600a`, activated at
`2026-08-23T13:24:38Z` with catalog file SHA-256
`sha256:e043d6258c8615e209081f99ea7d5b04e1aa9367ed71e2f78e580bd0a59ed327`.

### 2026-08-23 13:40 UTC - Vera stable work route correction

The exact source-to-frontend compatibility probe rejected the first catalog
activation with `public_entity_graph_work_route`. The generated Vera Work had
used a descriptive slug, while public Work routes are keyed by their stable
Museum Work identifier. The generator now emits `6529NM-W-0029` and
`/museum/network/works/6529NM-W-0029`. The corrected graph is regenerated in
pending state for exact-commit review before a replacement reviewed release
and catalog activation; the rejected catalog is not being merged to `main`.

Independent review approved exact correction candidate
`def27e6e7d31e7d685cfea08f7cbe01099a03895` at
`2026-08-23T13:56:37.569Z`, bound to manifest SHA-256
`sha256:3134aabd0b1967c7655593dd7a9511855d21d0b187faaf8d3569a751e12da96f`
and Keccak
`0x6d48677fdb943d9f71e99fbeaf1987928651b85329fac388c97734e3c6147a8f`.
The reviewed projection has been regenerated from that exact candidate and
passes the complete Museum validator.

The replacement catalog correctly rejected a mixed review panel: the corrected
entity graph carried the new review while the seven accession records and
presentation manifest retained the prior panel. The whole Vera publication
unit is therefore reopened in pending state. This candidate binds the stable
Work route, all seven direct accession records, the 370-record public graph,
and the presentation manifest to one exact review boundary.

Independent review approved exact unified candidate
`b0483da0943078d49e1a4309776570e258e98f67` at
`2026-08-23T14:08:53.109Z`, bound to manifest SHA-256
`sha256:138e97e0ce113762b7aa5400b3875b31f3246d4e524da0375281a1a03118d491`
and Keccak
`0x22f38906804d77c99f70e0f1bb9e000cb3491c8d4a1263686a4061bd8c3bcd5d`.
The exact boundary is 380 release paths: 369 entity/relation records, the
generated Magnum status observation, seven direct Vera records, the Vera
presentation manifest, visitor bundle, and whole-release manifest. A rapid
secondary review's path-count concern was a category-label mismatch, not a
missing path or content finding; these exact counts reconcile it.

Reviewed B is `a7f1da116cc96ff03e285736f0e0dea34a8dab6b` and passed the
exact append-only A-to-B verifier. Exact catalog transition C is
`8c0715cfd5ae842297db12b6b09fc39fed1273a8`. Catalog
`6529NM-PUBCAT-a7f1da116cc96ff03e285736f0e0dea34a8dab6b` was activated at
`2026-08-23T14:12:48Z`; its file SHA-256 is
`sha256:fc2fbe4dfc03bf367951f35378cb75fe3f7be79fd57b791a7f1cb7f8a19bb76c`
and envelope content hash is
`0x8838e55be5fee4930d44ff8975d214b5e9945b763983156ea2c2a8ca5091a838`.

### 2026-08-23 14:53 UTC - Vera visitor-copy correction reopened for review

Adversarial curatorial and copy review of the rendered frontend found two
source-level statements that required correction before release. The Curated
Acquisition thesis now describes accession of one unique output from the
500-work edition; it no longer implies that the Museum accessioned the entire
project system or completed autonomous preservation. Martin Grasser's public
profile now describes the Museum's presentation of output #210 without
machine-record language. The public graph has been regenerated in pending
state. This replacement candidate is subject to a fresh exact-commit review,
reviewed promotion, release manifest, and catalog activation; the prior PR
head must not merge.

### 2026-08-23 15:22 UTC - Vera corrected reviewed release and catalog

Independent exact-commit review approved unified candidate
`3eab50914a90c079fe0383624e760fc0a954e709`, bound to candidate manifest
SHA-256
`sha256:f672c3503baa823cf4af5eac3bf0513b6b25de6e2674902273cb778f4e771080`
and Keccak
`0xd3b728ca1bdbbf99602d626df93b6903bbacf624f2ef71e064412654e71cf313`.
Reviewed B is `92966f2836ebf2af06edfe0fe2cff25041307c92`; its 380-file
delta from candidate A is the deterministic review promotion only. Catalog C
is `65a7b04bd1b6e76c9bace5426d2966e27b3dd2c1` and activates immutable
catalog `6529NM-PUBCAT-92966f2836ebf2af06edfe0fe2cff25041307c92`.

The first complete Windows suite found one stale test expectation for the
superseded descriptive Vera Work slug. The public route is intentionally keyed
by stable Work identifier `6529NM-W-0029`; the test now asserts that same rule
for all Work records. This test-only repair follows catalog activation and does
not alter the reviewed publication or active catalog.

### 2026-08-23 15:49 UTC - reviewer attribution correction

Post-merge audit confirmed that the reviewed content boundary was complete,
but its reviewer actor ID inaccurately described the review as Vera-specific
even though the approved boundary covered the whole regenerated public entity
and relation graph. The 25 legacy records retain their original reviewer; the
377 records in the 2026-08-23 publication review now use the accurately scoped
actor `codex-reviewer:museum-publication-2026-08-23-independent`.

No approved content or candidate commitment changed. The correction updates
the reviewer attribution and consequent payload, envelope, bundle, and
release-manifest hashes only. The former Vera-specific actor has zero remaining
record occurrences. Bootstrap validation (911 JSON files), deterministic
entity replay (370 records), publication inventory and bundle checks, Vera
media validation, release-manifest validation, and the complete Museum/Casey
validator all pass on the correction branch.

## 2026-11-05 — Salgado scope reset implementation

One ordinary acquisition and six work pages are being integrated in isolated source/frontend branches from refreshed main refs. Historical accession evidence and short labels are retained; normal artist/project/collection links are added. See [dated implementation and review record](2026-11-05-salgado-normal-pages.md). New derived projections and rendered verification remain pending at this checkpoint. Earlier archive/PR-ready/review-bot automatic approval-review denials are preserved.

### Salgado local review completion — 5 November 2026

Thirty actual frontend captures cover the acquisition, six works, artist, project and collection at desktop/tablet/mobile widths. All Salgado photographs load locally, with no overflow or page errors. Canonical new projections remain pending; historical reviews are preserved. Automatic approval review denied the exact eighteen-file public CDN upload; zero uploaded. No PR-ready/review-bot, archive, merge or deploy action occurred. See [completion evidence and remaining publication boundary](2026-11-05-salgado-normal-pages.md#local-review-completed--5-november-2026).

### Salgado display delivery — 5 November 2026

The user explicitly approved the exact eighteen approved display WebPs and existing public Museum CDN destination. All eighteen files were uploaded conditionally and verified by S3 checksum/header readback and exact CDN GET hashes. Delivery totals 9,787,776 bytes; no cache invalidation was required. Source and frontend candidates remain local, with publication integration pending. See the [delivery amendment](2026-11-05-salgado-normal-pages.md#display-delivery-activated--5-november-2026).

5 November 2026: Salgado visitor-copy cleanup approved and staging/production requested. No deployment yet; the existing catalogue protocol requires additional metadata renewal, which automatic approval review rejected pending explicit approval. Current status: notes/wip/2026-11-05-salgado-normal-pages.md.

### 2026-11-29 — Salgado lot renumbering

The owner's 5 November pages are adopted on the accession branch and the lot is
renumbered 6529NM.2026.005 (register revision 7). Custody and decision
readbacks are retained as raw bytes. Title rests on the 13 September
determination and now also on the donor's deed of gift. Completion limit: `independent_review`. The presentation manifest awaits review of
the identifier change, and the eighteen display files need the
`6529NM.2026.005` CDN keys. See the
[renumbering record](2026-11-29-salgado-lot-renumbering.md).

### 2026-10-18 - Museum gifts, acquisition programs, and funding assets policy adopted

A keyless public drops-API readback at `2026-10-18T08:28:48.748Z` reported
proposal serial `1282091`, drop `6387c484-c602-4a2f-8d8b-456395cf077f`, as
`WINNER` with `winning_context.decision_time` `2026-08-10T09:55:07.644Z`,
`rating` `109,017,036`, and 21 raters. SHA-256 over the UTF-8 bytes of the API
part content is
`ce4962072ddd0cbfacb7a071be51ae779c4cae40410851e6386e49ca405becb2`, the digest
in the 8 August publication receipt. Withdrawn serials `1281404` and `1282040`
returned HTTP 404.

Branch `museum-funding-assets-policy` records the policy as `6529NM-POL-004`,
the review-pending decision `6529NM-GOV-1282091`, the evidence package, and
the acquisition script `scripts/acquire_wave_governance_evidence.py`. The owner
asked for this record to land as its own pull request before the MAX PAIN
accession. Status, checks, and release state are in
`notes/wip/2026-10-18-museum-gifts-funding-policy-adoption.md`.

### 2026-10-18 - Funding assets policy A/B/C release on branch

Independent review approved candidate A
`9dd1c3e9ae7c0d8c77071b0b109a2cdc9bb7095f` (manifest SHA-256
`sha256:74eea95ef31da7f314f1d1d9935b2e4d0775010dde8ceab0205c27918dcdd866`,
Keccak `0x64a95512f8901579e36a6d443e534e6335dcf04cb75c2916115a003c7b30cc02`)
at `2026-10-18T09:39:49Z`. Reviewed B is
`17bb167cc948666e527feb2ffb7287de980cbb42`. Catalog C
`7f3a0af033b9fa1f82800e44cf809c6999422523` activates
`6529NM-PUBCAT-17bb167cc948666e527feb2ffb7287de980cbb42` after
`6529NM-PUBCAT-92966f2836ebf2af06edfe0fe2cff25041307c92`. Catalog check,
transition check from `3926d78f`, and the full validation set pass. A later
commit applies the review binding to `6529NM-GOV-1282091`. Nothing has been
pushed or deployed.

### 2026-10-18 - MAX PAIN #4188/7394 accessioned as a community-funded purchase

Branch `max-pain-4188-accession` combines the contributor's submission
(`5d241715`, authorship preserved), the purchase record model
(`ACQUISITION_AUTHORIZATION`, purchase title declaration, purchase register
lots, the `records/proposed-acquisitions/` family, and the per-accession
publication table), and the evidence and media work (GIF raw evidence, the
custody, source, technical, and funding packages, and media schema v3 with
first-frame posters and a token-linked animation). It then constructs
accession `6529NM.2026.004`, object `6529NM.2026.004.01`, Acquisition
Authorization `6529NM.2026.004.AQA-01`, Accession Certificate
`6529NM-ACC-2026-004`, governance decision `6529NM-GOV-1336667`, proposal
record `6529NM-PA-2026-001`, the flash-analysis evidence package, the public
manuscripts, register revision 6, and the Work, Artist, Project, Curated
Acquisition, Accession, and two Media entities with eight relations. A
purchase seller is now recorded by role, with its address only in the lot's
provenance schedule. The 0.068496911687069084 ETH residual is outside the
accession: the Museum has received the funds but has not accepted them.
Candidate A is the branch's final commit; status, open items, and the
regeneration sequence are in
`notes/wip/2026-10-18-max-pain-4188-accession-and-release.md`.

## 2026-10-18 — MAX PAIN contributor submission promoted

The contributor's organizer-approved submission, staged under
`notes/wip/max-pain-4188-staging/` by the 2026-09-27 entry above, is promoted
into accession `6529NM.2026.004`: its essay became the signed public essay,
revised under the coordinator's v3 text, and its blurb, credits, and
chronology informed the object entry, the credits list, and the Sources and
Chronology record. The staging folder is removed from the tree. Its original
text is preserved unchanged in the contributor's commit `5d241715` on pull
request #72 (`777ac81c` before the rebase and
`ea1e4b77f107131b3dfe91b6bded1d60e81c798b` on branch
`max-pain-4188-accession`). That commit is not altered.
### 2026-11-29 - Museum Wave decisions after the 1 August register

A keyless public drops-API readback completed at `2026-11-29T12:52:58.143Z`
reported serials `1282949` (decision time `2026-08-11T09:03:09.156Z`),
`1310268` (`2026-08-21T21:42:09.935Z`), and `1069256`
(`2026-08-10T03:30:07.380Z`) as `WINNER`. Records `6529NM-POL-005`,
`6529NM-GOV-1282949`, and `6529NM-GOV-1310268` are constructed and await
independent review. The register revision for serial `1069256` and the two
collection preapprovals is unresolved. Nothing has been deployed.

### 2026-11-29 - Acquisition and program decisions, lot numbers, identifier blocks

Keyless public drops-API readbacks completed at `2026-11-29T13:21:05.807Z`
(Museum Wave) and `2026-11-29T13:21:11.884Z` (The Memes Main Stage) reported
seven decisions as `WINNER`:

| Serial | Drop | Rating | Raters |
|---|---|---|---|
| `1336667` MAX PAIN by XCOPY | `87e1fc3a-deef-4d1d-bf36-b2a44507f17b` | 97,358,417 | 25 |
| `1344468` Salgado, *Amazônia* (six parts) | `4eeb759a-74e8-43b6-a155-f9b015f003df` | 73,600,740 | 15 |
| `1623969` The Assembly Collection (five parts) | `0092c0c3-8e89-467d-b890-5995423b5aac` | 160,881,473 | 45 |
| `1661405` Terraforms acquisition | `9228008e-dee5-4f81-89bd-72016166c6ff` | 72,534,451 | 17 |
| `943899` Keys and Gates (Main Stage) | `50a07ae1-6b8c-4e4a-b835-5489428a1595` | 132,542,952 | 132 |
| `1400081` Chromie Squiggle Museum Acquisition (Main Stage) | `21864547-9df2-46f0-9ef9-c6bf13814b5c` | 60,979,208 | 81 |
| `1430698` Permanent Pepe (Main Stage) | `a5835e6d-ddfa-454b-9ec9-470ec2a91eac` | 81,478,471 | 105 |

Records `6529NM-GOV-<serial>` for all seven are constructed and await
independent review. The Memes contract's `uri(id)` for cards 493, 550, and 551
returned the Arweave metadata cited in the three Main Stage records. The two
multipart proposals carry one evidence reference per part and no
`proposal_text_sha256`, since no single part holds the whole proposal.

Lot numbers follow arrival in custody: `.004` MAX PAIN, `.005` Salgado, `.006`
Chromie Squiggle #6529, `.007` The Assembly Collection. The identifier blocks
for the parallel lot and program workstreams are in the roadmap entry of the
same date. Pull request #73 adds `scripts/acquire_wave_governance_evidence.py`; this
change adds the same file with `--wave-id` and `--multipart`, so #73 takes the
version on `main` when it merges `main` in. Nothing has been deployed.

### 2026-11-29 - the Museum displays every work it holds

The owner directed on 29 November 2026 that the Museum displays every work in
its collection, with public display derivatives, a public page and the standard
affordances. Display rests on holding the work. Rights records state copyright
and terms for reuse and credit; they are not a condition on display.

The rule is in `RIGHTS.md` ("Display of the collection", cited as
`6529NM-COLLECTION-DISPLAY-01`) and `AGENTS.md`. The accession and stewardship
standards, the proposed-gift and program-media documents, the public entity
ontology and the templates no longer treat display as a permission. The
rights registry's Museum reading of display and online presentation is
`ordinary` for every expression where it had been `contextual`.

In the machinery, a rights status no longer removes zoom, full-screen or
interactive affordances in `scripts/validate.py`. The publication inventory
publishes every accession lot that has a presentation manifest, and a bad
citation now fails the check instead of dropping the lot's media. A lot
manifest cites the collection rule or a lot display record. The Keys and Gates
media generator has no withheld state and requires a derivative for every
selected work. `tests/test_collection_display_rule.py` keeps the rule in place.

The publication record review stage (`prepared_for_contextual_museum_display_pending_review`
before an independent review) remains: it reviews the record's accuracy, not
whether a work may be shown.

Open: the public entity layer still presents the five Magnum works through
their historical Wave images, and the Vera Molnár still lacks zoom and
full-screen. Both need regenerated entity records through the reviewed
publication flow (candidate, independent review, catalog activation).

### 2026-11-29 - MAX PAIN renumbered to lot 6529NM.2026.004

The owner numbered the 2026 lots by arrival in Museum custody: MAX PAIN
(2 September) is `6529NM.2026.004` and the Salgado gift (13 September) is
`6529NM.2026.005`. The draft numbered MAX PAIN `.005`. Every lot path, record
ID, certificate number (`6529NM-ACC-2026-004`), evidence package ID, and text
now uses `.004`; the evidence packages were rebound to their new bytes, and the
records, entities, media manifest, publication inventory, bundle, and release
manifest were regenerated. Entity IDs are unchanged. The readings, their
observation times, and the media bytes are unchanged.

The residual funds are recorded as received, not accepted, quoting the
organizer's Wave message of 14 September 2026 ("for any future XCOPY
purchases"). The earlier wording said the Museum had asked the organizer how
to hold them; no such request was on record, so the question was put on
pull request #74 on 29 November 2026. The essay's publication details cite
pull request #72, and Shelby is credited as organizer and purchasing agent. The organizer's
X post of 7 September 2026 was re-read through X's embed service: it calls the
token "the first XCOPY piece donated to the museum", and its 23 tagged handles
and one untagged name match the credits. The record attributes that claim to the organizer and adds
only what the register shows: no earlier lot includes a work by XCOPY.

Merging `main` brought in the register's `6529NM-GOV-1336667`, from the
2026-11-29 readback, in place of this branch's record of the same decision. The
2026-10-18 readback package stays as evidence that the accession records cite.

After #79, `DISPLAY-01` cites the collection display rule (`RIGHTS.md`,
"Display of the collection") as the basis for showing the work, and sets
only how the flashing animation is shown. Its rights section states CC0 1.0
as the license for reuse, not as a condition on display. The inventory now
finds every lot with a presentation manifest, so the lot table's media list
no longer feeds it.

The second-person review of the lot stays open.
### 2026-11-29 - donor Deed of Gift recorded for lots .001-.003

punk6529 signed a Deed of Gift on 29 November 2026 from
`0x6daa633c23615a29471deafae351727867e7dad1`, the address that sent every work
in lots `.001`, `.002`, `.003`, `.005` and `.007`. The deed is
`6529NM-DEED-2026-11-29-01` in
`evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`: the 1,266 signed
bytes (SHA-256 `0f65a591…c435038`) and the EIP-191 signature. The files are
byte-identical to the copy on PR #71, which chose the folder. Three checks made
that day matched: Foundry `cast wallet verify`, recovery with
`scripts/eip191.py`, and the Etherscan page `verifySig/343925`.

`records/accessions/6529NM.2026.00{1,2,3}/title-binding-amendment-2026-11-29.json`
add the deed to the executed title bindings. Each supersedes its certificate's
title-basis wording and keeps the certificate, the object records, the binding
times and the transfers as they were. `scripts/validate.py` recovers the signer from the retained bytes and
fails if a quoted historical statement changes. The amendments are
`review_pending`.

Open: independent review of the three amendments. PR #71 (`.005`) cites this
folder. PR #84 (`.007`) keeps a second copy in `evidence/deed-of-gift-2026-11-29/`
under `6529NM.2026.007.TITLE-01`; it should cite this folder instead.

### 2026-11-29 - Visitor text for the 1282949 and 1310268 decisions

The language review of #77 graded its visitor-facing text 3 of 10. The
follow-up rewrites the `6529NM-POL-005` header as a standfirst and a Record
section, gives `6529NM-GOV-1282949` and `6529NM-GOV-1310268` titles, and
rewrites their authority effects and evidence labels. The governance decision
schema gains an optional `title`. The adopted policy text and both proposal
texts are unchanged. Detail is in
`notes/wip/2026-11-29-museum-governance-decisions.md`.

## 2026-11-29 — Catalogue model standard

Added `docs/catalogue-model.md` on punk6529's direction. It replaces the primary navigation and route table
of `docs/public-information-architecture.md` when the site adopts it, and maps the ontology's source entity
types onto ten public kinds. No record, route or frontend changed. Open: the Getty AAT terms that classify
acquisition and series sets in release 3; merging the separate ART and AGT records for one person.

### 2026-11-29 - public collections holding the Museum's artists

The ARTIST records for Casey Reas, Vera Molnár, David Seymour (Chim), Larry
Towell and Micha Bar-Am now list the museums and public collections that hold
their work: 47 holdings, each a class-D practice evidence reference to the
institution's own collection page or acquisition announcement
(`scripts/artist_public_collections.py`). Their practice summaries are
rewritten from the artist studies and the cited pages after the PR #85 language
review. The five amended records carry their
own constructor and are review-pending; every other record keeps its
existing review binding, and `--check-existing-review-state` replays the two
scopes separately.

No sourced holding was found for Martin Grasser, Moisés Saman, Lorenzo Meloni
or the fifteen Keys and Gates artists, and their records are unchanged.
Sebastião Salgado (29 holdings) and Snowfro (3) have no ARTIST record on main
yet; their holdings belong in those records when the Salgado and Chromie
Squiggle accessions land. XCOPY has none.

Open: the five records need independent review and a catalog activation before
the site shows the holdings.

### 2026-11-29 14:00 UTC - program catch-up (Keys and Gates, Permanent Pepe, Terraforms)

Recorded the Keys and Gates funding and artist payments as an append-only
amendment, and added review-pending program records `6529NM-AP-02` (Permanent
Pepe) and `6529NM-AP-03` (Terraforms) with evidence packages captured at
finalized block 26,521,155. No contract, token, custody event or accession
number is assigned to any Keys and Gates outcome. No Rare Pepe vault or
Terraforms parcel is in Museum custody. Public entities for the two new
programs are not generated yet.

### 2026-11-29 - deed of gift on the .001-.003 visitor pages

The language review of #91 found two visitor pages that the deed made untrue:
the .001 custody, title and compliance diligence page, which said no
donor-signed deed existed, and the .002 gift acceptance page, which gave the
title basis without the deed. Both now say what is true today, and the .003
object entry gains provenance and record lines. The seven .001 and five .002
object entries each gain a provenance line; the .001 line is added in the
Casey manuscripts under `notes/wip/casey-curatorial-drafts/objects/` and
rendered by `promote_casey_publications.py`.

The three amendments (`record_version` 1.1.0) take the review's wording and
quote each page's earlier wording in `revised_public_statements`; validation
requires each page to carry its current wording. Statements in records stay as
written. The .002 and .003 amendments join the publication inventory.

Open: for .001-.003 the deed joins the institutional title declarations; PR #71
describes the same deed as replacing the determination for .005. The two
accounts should agree. The amendments still await independent review.

### 2026-11-29 14:15 UTC - Assembly Collection accession

Lot `6529NM.2026.007`, The Assembly Collection, Gift of punk6529: 160 tokens selected by Wave proposal 1623969
(decided 6 November 2026, record `6529NM-GOV-1623969`) and received in 48 transactions on 29 November 2026. The change
records the Wave readback (`6529NM-WAVE-OBS-2026-11-29-004`, proposal `6529NM-PG-2026-004`), formal acceptance
(`6529NM.2026.007.GAA-01`), custody for all 160 tokens at finalized block 26,521,091, the Deed of Gift signed by the
donor address (`6529NM-DEED-2026-11-29-01`, verified at 14:01:59 UTC), and accession certificate `6529NM-ACC-2026-007` with one executed title
binding per object. Register revision 6 lists the lot as accessioned. Object, technical, rights, artist and media
records follow in their own changes, on the layout in `notes/wip/2026-11-29-assembly-collection-lot-shell.md`;
independent review is open.

### 2026-11-29 - Assembly artist batch B01

Batch B01 of lot `6529NM.2026.007` adds AGENT and ARTIST records `0100` to
`0106` (Gregory Crewdson, Julie Blackmon, Daniel Gordon, Ben Zank, Matthew
Porter, Summer Wagner, Maria Lax). Seven artist-practice studies share one
structure under `records/accessions/6529NM.2026.007/public/artists/`. The
records come from `scripts/assembly_artists_b01.py`, a separately reviewed
scope of the public entity generator: the fourteen records are review-pending
and no earlier reviewed record changes. Public collections are class-D practice
evidence in the ARTIST records. Details and open items:
`notes/wip/2026-11-29-assembly-artists-b01.md`.

### 2026-11-29 - Assembly artists, batch B03

Seven AGENT and seven ARTIST records (`6529NM-AGT-0120`..`0126`,
`6529NM-ART-0120`..`0126`) and seven artist-practice studies under
`records/accessions/6529NM.2026.007/public/artists/` for Guy Bourdin, Mona
Kuhn, Alberto Rizzo, Amy Elkins, Delphine Diallo, Amanda Lopez and
Kristin-Lee Moolman. The records come from `scripts/assembly_artists_b03.py`,
the first module in the generator's `INDEPENDENT_ADDITIONS`: they stay
`review_pending` while the reviewed graph keeps its 23 August binding, and the
replay never promotes them. `--review-addition assembly_artists_b03` with
`--reviewed` seals them after an independent review. No Work relations are
written; `ARTIST_CREATES_WORK` belongs to the lot's object records.

Open: independent review of the fourteen records and seven studies; the
estate and the publisher of the Guy Bourdin release (Fellowship) have no
agent records yet.

### 2026-11-29 14:20 UTC - Assembly artists, batch B05

Constructed seven AGENT and seven ARTIST entities (`6529NM-AGT-0140`..`0146`,
`6529NM-ART-0140`..`0146`) and seven artist-practice studies for accession
`6529NM.2026.007`: Cristina de Middel, Poulomi Basu, Kris Graves, Michael
Christopher Brown, Kiliii Yuyan, Joey L and Pietro Paolini. The records are a
review-pending addition built by `scripts/assembly_artists_b05.py`; the earlier
graph keeps its 2026-08-23 review binding. Notes:
`notes/wip/2026-11-29-assembly-artists-b05.md`.

### 2026-11-29 - Assembly artist batch B07

Fourteen review-pending records (`6529NM-AGT-0160`..`0166`, `6529NM-ART-0160`..`0166`) and seven
artist-practice studies for lot `6529NM.2026.007`: Yatreda, Diana Sinclair, Misha de Ridder, Devendra Banhart,
Reuben Wu, Akosua Viktoria Adu-Sanyah (Ava Silvery) and Ella Barnes. The generator appends them as a separate
review scope (`SCOPED_EXTENSIONS`), and `--preserve-existing-review-state` regenerates without changing any
reviewed record. Work relations come from the lot's object records. Details and open items:
`notes/wip/2026-11-29-assembly-artists-b07.md`.

### 2026-11-29 - Assembly artists, batch B02

AGENT and ARTIST records `6529NM-AGT-0110`–`0116` and `6529NM-ART-0110`–`0116`
for Joel Meyerowitz, Bruce Gilden, Alec Soth, Richard Renaldi, Sally Davies,
Laurent Chevalier, and Pelle Cass, built by `scripts/assembly_artists_b02.py`
and bound through the identity inventory, with one artist-practice study each
in `records/accessions/6529NM.2026.007/public/artists/`. The fourteen records
form their own review scope and are review-pending; every earlier record keeps
its review binding. Each ARTIST record lists the public collections holding the
artist's work in the format of `scripts/artist_public_collections.py`. The records cite decision
`6529NM-GOV-1623969`; the lot references follow once the lot records are on
`main`. Work records and creator relations stay with the object streams.
Details: `notes/wip/2026-11-29-assembly-artists-b02.md`.

### 2026-11-29 - Assembly artist batch B04

Batch B04 of lot `6529NM.2026.007` adds AGENT and ARTIST records `0130` to
`0133`, `0135` and `0136` (Ara Güler, Sabiha Çimen, Bieke Depoorter,
Alessandra Sanguinetti, Simon Roberts, Stephan Gladieu) and amends Lorenzo
Meloni's `ART-0021` and `AGT-0022` to version 1.1.0 for his second work. Seven
artist-practice studies share one structure under
`records/accessions/6529NM.2026.007/public/artists/`. The records come from
`scripts/assembly_artists/b04.py` through the public entity generator, which
now reads one data module per artist batch. The fourteen B04 records form their
own review-pending scope, and every earlier record keeps its review binding, as
in the public-collection amendment. The records cite lot
`6529NM.2026.007` and resolve once the lot-shell records are on `main`.
Details and open sources: `notes/wip/2026-11-29-assembly-artists-b04.md`.

### 2026-11-29 14:30 UTC - Assembly artist authority, batch B06

Batch B06 of The Assembly Collection (lot 6529NM.2026.007, Museum Wave decision
1623969) adds AGENT and ARTIST records and an artist-practice study for seven
artists: Alejandro Cartagena (`6529NM-AGT-0150` / `6529NM-ART-0150`), Mickey
Smith (`0151`), Silomar Godinho (`0152`, the named original photographer of
Carousel Curated #16), Hans Kemp (`0153`), Luiz Braga (`0154`), Trevor Traynor (`0155`) and
Caitlin Cronenberg (`0156`), and one shared unidentified photographer (`0157`)
for *Carousel Curated* #60, #23 and #1, authority status `unavailable`. Studies are under
`records/accessions/6529NM.2026.007/public/artists/`. The batch also amends
HugoFaz (`6529NM-AGT-0003`) with the role of Carousel Curated slide submitter
and the name form "Hugo Faz", record version 1.1.0, with the prior projection
pinned at commit `3926d78`.

The batch data lives in `scripts/assembly_artists/b06.py`, read by the shared
Assembly artist generator in `build_records` (the `assembly_artists` package
that batches B01 and B04 also use). AGENT and ARTIST records cite lot
`6529NM.2026.007` as their source record, so they resolve once the lot shell is
on `main`. Work records and `ARTIST_CREATES_WORK` relations belong to the
object records for the lot; the batch adds no relations. The Assembly artist
records, and the HugoFaz amendment, form their own review scope, as the
public-collection amendments of #85 do: they are review-pending until
independently reviewed, and every earlier record keeps its review binding
(386 generated records). Public-collection holdings for Cartagena and Braga
are class-D practice evidence in the #85 form. 

### 2026-11-29 - Assembly artist batch B08: the WHO WE ARE photographers

Seven artists from lot `6529NM.2026.007` received AGENT and ARTIST records
(`AGT-0170`–`0176`, `ART-0170`–`0176`) and artist-practice studies: Josip
Artuković, Grayson Lauffenburger, Mike Palmowski, Mehdi Nazeri, Wim Van
Cappellen, Mia Forrest and Livia Elektra. The records come from
`scripts/assembly_artists/b08.py` through the shared Assembly artist hook in
`scripts/migrate_public_entities.py`. Nazeri, Van Cappellen and Livia Elektra
are `established` through Wikidata; the other four are `provisional`. No
public collection holding was found. Details, authority basis and the
repeated-token-name cautions are in
`notes/wip/2026-11-29-assembly-artists-b08.md`.

The Assembly artist records form their own review scope in the generator, as
the public-collection amendments of #85 do: they are review-pending, and every
earlier record keeps its review binding. `--check-existing-review-state`
replays the earlier, public-collection and Assembly scopes separately.

Open: the fourteen new records need the independent review and catalog
activation that the rest of the lot needs. They cite lot `6529NM.2026.007`,
which resolves once the lot-shell records are on `main`.

### 2026-11-29 - Assembly artist batch B09

Batch B09 of lot `6529NM.2026.007` adds AGENT and ARTIST records `0180` to
`0186` (Amy Woodward, Claudia Pawlak, Gregory Eddi Jones, Fernando Gallegos,
Michelle Viljoen, Omar Z. Robles, Ryan Struck). Seven artist-practice studies
share one structure under `records/accessions/6529NM.2026.007/public/artists/`.
The records come from `scripts/assembly_artists_b09.py`, a separately reviewed
scope of the public entity generator: the fourteen records are review-pending
and no earlier reviewed record changes. Amy Woodward's records cover the three
Foundation works by creator 0x269d...55a7 (#11, #12, #17) as well as #92.
Details and open items: `notes/wip/2026-11-29-assembly-artists-b09.md`.

### 2026-11-29 - Assembly artist batch B10

Branch `assembly-artists-b10` adds six AGENT and six ARTIST records, generated by
`scripts/assembly_artists_b10.py`, and six artist-practice studies under
`records/accessions/6529NM.2026.007/public/artists/`. Attributions settled from
the chain and archived Foundation and OpenSea pages: .010 Ahmet Sel, .060 Eman
Ali, .109 Yener Torun (minted by the Samedixs project wallet); .011, .012, .017
Amy Woodward (batch B09). `6529NM-ART/AGT-0194` unused. The new records are
`review_pending`; the published graph keeps its binding, and replay skips the
pending additions. Merge after the lot shell (#84). Detail:
`notes/wip/2026-11-29-assembly-artists-b10.md`.

### 2026-11-29 15:30 UTC - Assembly objects O1 (OpenSea Shared Storefront)

Objects `6529NM.2026.007.108` to `.159`, Works `6529NM-W-0207` to `6529NM-W-0258`: object, technical and rights records
and object entries, built by `scripts/build_assembly_objects_o1.py`; storefront evidence in
`evidence/assembly-collection-opensea-storefront` (contract code, `uri(id)` and `totalSupply(id)` at block 26,521,091,
metadata at the contract's URI byte-identical to the harvest for all 52, decode check of each original). The Works join
the permanent Collection through `6529NM-ACC-ENT-0006`. Series and the Curated Acquisition follow in the curatorial
change; independent review is open. Notes: `notes/wip/2026-11-29-assembly-objects-o1.md`.

## 2026-11-29 — Catalogue model standard

Added `docs/catalogue-model.md` on punk6529's direction. It replaces the primary navigation and route table
of `docs/public-information-architecture.md` when the site adopts it, and maps the ontology's source entity
types onto ten public kinds. No record, route or frontend changed. Open: the Getty AAT terms that classify
acquisition and series sets in release 3; merging the separate ART and AGT records for one person.

### 2026-11-29 - Assembly objects, batch O2 (Foundation and Quantum Art)

Thirty-one works of lot `6529NM.2026.007`, objects `.011`–`.024` on Foundation and `.028`–`.044` on Quantum Art,
now have object, technical and condition, and rights records, object entries with labels and alt text, and Work
entities `6529NM-W-0110`–`W-0123` and `W-0127`–`W-0143`, accessioned under `6529NM-ACC-2026-007`. The evidence
package `evidence/assembly-collection-objects-o2/` holds the chain reads at finalized block 26,521,347, the 31
metadata documents from IPFS, the 31 mint logs and the media hashes. The batch creates `6529NM-ACC-ENT-0006`, which
the other object batches extend. Objects `.011`, `.012` and `.017` are Amy Woodward's. Open: the artist entities from batches B01–B10 and
independent review. Ledger:
`notes/wip/2026-11-29-assembly-objects-o2.md`.

### 2026-11-29 15:00 UTC - Assembly objects, batch O3

Thirty-seven objects of lot `6529NM.2026.007` (Obscura Curated .001-.003, Gregory Crewdson: Dream House
.045-.049, Obscura Foundry .050-.054, The Afronauts .055-.059, WHO WE ARE 200 .067-.070, Carousel Curated
.083-.086, WHO WE ARE .087-.092, Magnum Photos 75 .098-.102) have object, technical (condition) and rights
records and object entries with labels and alt text. `evidence/assembly-collection-objects-o3` keeps the contract
code and EIP-1967 slots, token URIs, metadata bytes, Blockscout transfer histories and mint receipts at finalized
block 26,521,411 (`scripts/acquire_assembly_objects_o3_evidence.py`); all 37 metadata documents match the harvest
and all 25 digests the metadata declares match the retained media. The four Manifold contracts have a fixed
implementation (no upgrade function, empty EIP-1967 admin slot). `scripts/assembly_objects_o3_public_entities.py`
adds 37 accessioned Works with their artist, accession and Collection relations, the shared accession entity
`6529NM-ACC-ENT-0006` and an Unidentified photographer (`6529NM-ART-0157`) for .083, .084 and .086. Open: series and
Curated Acquisition links come from the curatorial change; media from the media change; independent review.

### 2026-11-29 15:00 UTC - Assembly objects, batch O4

Batch O4 of lot `6529NM.2026.007` (40 works, Works `W-0103` to `W-0259` by schedule number) adds object, technical,
rights and object-entry records, the source observation `evidence/assembly-collection-objects-o4/`, and the Work
entities with their creator, accession and Collection relations (REL 2250–2369). It needs the ARTIST entities of
batches B01–B07, B09 and B10 on `main` before it validates. Ledger: `notes/wip/2026-11-29-assembly-objects-o4.md`.

### 2026-11-29 - Assembly Collection display media

Every one of the 160 works in lot `6529NM.2026.007` has display images: 478 WebP files under
`media/accessions/6529NM.2026.007/`, made with the transform of lots .002 and .003 (640, 1280 and 2400 px wide; a source
narrower than 2400 px also gets one image at its own width). The presentation manifest
`records/accessions/6529NM.2026.007/public/presentation-manifest.json` (schema V3) gives each work's source, alt text
from its object entry and images, and cites the collection display rule. `evidence/assembly-collection-media/` records
the token media of every work and the 635 files The Endings 431 loads; the originals stay in the Museum's media store.
#19, #23, #24 and #106 are shown by their first frame; #80 and #104 by their own still; the five videos and The
Endings' HTML book are second media references. The harvest copy of #96 was cut off and was read again in full from
Arweave. In the entity graph each work has a `museum_generated_public_derivative` media reference with view, zoom and
full screen; these records follow the rest of the Assembly graph through the reviewed publication flow.

### 2026-11-29 - Assembly series, platforms and Curated Acquisition (PR #99)

Fifteen series essays and a *Magnum Photos 75* addendum for lot `6529NM.2026.007`, and
`scripts/assembly_curatorial_007.py`, which builds thirteen new series (`PRJ-0200`–`0218`), extends `PRJ-0006`,
adds eight platform and publisher organizations (`ORG-0120`–`0127`) and the Curated Acquisition
`6529NM-CA-2026-007` once the Assembly Works are on `main`. Decisions, identifiers and open items:
`notes/wip/2026-11-29-assembly-curatorial.md`. REL `2800–2944` is used beyond the allocated blocks. Second round (owner, 29 Nov): every release on a platform is a series, so the module now builds 64 series (`PRJ-0200`–`0263`) and ten organizations (`ORG-0120`–`0129`).

### 2026-11-29 - Lost Robbies adoption; selection decisions for lots .002 and .003

A keyless public drops-API readback completed at `2026-11-29T15:17:06.523Z`
reported serials `1069256` (drop `21b4ba5d-1015-4853-89a0-71eaf780199e`,
decision time `2026-08-10T03:30:07.380Z`), `1276093` (drop
`002bfa4f-8416-48bf-b35e-38f354e9a9f0`, `2026-08-08T09:51:10.179Z`), and
`1296797` (drop `d09d3c3b-d354-4e39-9e1f-1e676e3cb62e`,
`2026-08-15T09:40:04.359Z`) as `WINNER`. Serial `1069256` now has 27 raters and
a rating of 93,673,163; the register snapshot recorded 18 raters and
44,711,261 while the proposal was open. Its part digest is
`sha256:681c5b65ebc313105c9c7f22b7d0240aef5086ba33b3d25fd397f5e26ea70914`, the
register's `proposal_content_hash`.

Records `6529NM-GOV-1069256-ADOPTION`, `6529NM-GOV-1276093`, and
`6529NM-GOV-1296797` are constructed and await independent review. The
approved collections register amendment for the original Lost Robbies is open.
Nothing has been deployed.

### 2026-11-29 - Chromie Squiggle #6529 accession (stream C)

PR #82 accessions Snowfro, *Chromie Squiggle #6529*, as lot `6529NM.2026.006` under Main Stage decision
`6529NM-GOV-1400081`, building on RegularDad's PR #75 and SonOfLasG's PR #76, which close with a pointer to #82.
Evidence: custody (mint, receipt, 7,432-window Transfer census), funding (card payout, Safe transfer, 0.5 ETH by
balance arithmetic, payment), technical (project 0 script and token hash), licence transcript, and Wave
projections. Records are built by `scripts/build_chromie_squiggle_6529_accession.py`; the AQA uses the new
`seller_direct_delivery` path. Independent review is pending.
### 2026-11-29 - Record texts shown on the rebuilt 6529.io Museum

Applied section B of the language review of the Museum rebuild to the record
texts release 2 shows. Corrected three untrue statements: the Keys and Gates
acquisition text now states the 16 September 2026 payments from the
payment amendment; the Magnum Photos study says the Museum shows the five
photographs, under the rights map's display rule; the Casey Reas artist study
names REAS Studio, Los Angeles, as publisher of *Process Compendium 2004-2010*
(the book's colophon). The Keys and Gates work pages, program text and essay,
the .002 and .003 object pages, the Casey Reas drafts, the institutional
practice essays and the three adopted policy pages follow the review; adopted
policy texts are unchanged and the funding policy test still checks its text
byte for byte. Work medium strings in the public entities now name the
material first.

Open: the Themes and Variations #210 vote shows as 23 August on release 2
because the only record of that vote there is the Wave observation of
23 August; `6529NM-GOV-1296797` (#101) now carries the decision time
(15 August 2026, 09:40:04 UTC) for the next release. Release 2 publishes twelve documents as policies,
of which the Network adopted two; the other two adopted policies are missing
from it. The document kind is set by the release builder. The Keys and Gates descriptions of OUT-013 (now
"NO / WHERE / TO", as amendment 003 records) and OUT-014 (the view looks down
into the spillway funnel) are corrected in `accessibility.json` and in revision
5 of the program media manifest; the two corrections await independent
review.

### 2026-11-29 - Live readback of the June decisions

A keyless public drops-API readback completed at `2026-11-29T17:57:51.849Z`
reported serials `1052148`, `1052156`, `1052401`, `1052437`, `1052604`, and
`1052812` as `WINNER`, decided between `2026-06-04T11:50:19.818Z` and
`2026-06-05T05:25:15.304Z`, and serial `1052714` as `PARTICIPATORY` with 20
raters and a rating of 2,866,125 (15 raters and 5,646,938 at the 1 August
snapshot). All seven part digests equal the register's `proposal_content_hash`.
Records `6529NM-GOV-<serial>-ADOPTION` (six) and `6529NM-GOV-1052714-STATUS` are
constructed and await independent review. The register is unchanged.

### 2026-11-29 - Signed statements: MadaCollects recorded on .006; Shelby not recorded

MadaCollects's Statement of Gift (Etherscan signature 343927, Museum Wave serial
1719973, 14:35:24 UTC) was verified with Foundry cast 1.7.1 at
`2026-11-29T19:08:30Z`: the 247 signed bytes recover to
`0x89900edbf6b88e99ad849ea34d6e3df969631380`. madacollects.eth resolves to that
address and back, and the 6529 profile MadaCollects lists it. rpc1.6529.io
returned transaction `0x4deea1ed758fb4f81b534d06d4962bbcd6625b634823388f1ff2a7464193b409`
from it to the purchase wallet `0x4616575b0fb13c2ea80b24d9236b9031fd8af8c2`,
0.5 ETH, block 26,207,180 (16 October 2026, 19:25:47 UTC), status 1, finalized
at the reading (finalized block 26,522,817). Recorded as
`6529NM.2026.006.STMT-AMD-01` (review pending), with the evidence under
`evidence/signed-statements/madacollects-statement-of-gift-2026-11-29/`.

Shelby (lot .004): `https://etherscan.io/verifySig/343926` returned HTTP 403
with a browser check to a plain request at 19:01 UTC, and the only Shelby post
about it in the Museum Wave (reply serial 1719963, 14:31:40 UTC) carries the
link without the text or the signature. Nothing is recorded for Shelby until
the exact text and signature are available. RegularDad (.006) has not signed.

### 2026-11-29 - The Collection in Museum Standards

Added the essay `records/essays/public/the-collection-in-museum-standards.md`
for the site's "In museum standards" sections, published as
`RESEARCH_PUBLICATION` `6529NM-RP-0005` (`collection_essay`) with the
Collection, David Seymour's 1952 photograph, *CENTURY #31*, their artists and
Magnum Photos as subjects. Identifiers come from the release 2 payloads.
Detail is in `notes/wip/2026-11-29-museum-standards-essay.md`.

Open: independent review of `RP-0005`; release 3 should publish the text as a
`PRV_DOCUMENT` of kind `essay`.

### 2026-11-29 - Shelby's statement recorded on .004

The owner cleared Etherscan's browser check for signature 343926 and the
coordinator read the page's fields; the 842 bytes (LF, SHA-256
`121dadf49e7e668be39325eabff16e50ca1f7180d48f2a3d1a63cb966ab726c6`) recover
`0xe84576bd68882e037d8e4df484ad9a15e2b855bc` with Foundry cast 1.7.1
(2026-11-29T20:02:53Z). That address is the AQA-01 executing agent; Shelby's
funding call of 28 August (serial 1354590, digest unchanged on reread) names
it; Shelby's reply serial 1719963 links the signature. The 6529 profile Shelby
does not list it, and it has no primary ENS name. rpc1.6529.io at 20:04:58Z
matched the retained responses: purchase 458,999,999,900,000,000 wei with log
407 moving token 171000104188 to the wallet; transfer log 955 moving it to
`0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c`; remainder 68,496,911,687,069,084
wei to the Safe; all status 1. Recorded as `6529NM.2026.004.STMT-AMD-01`
(review pending), bound to the recorded events; no second copy of the chain
responses.

### 2026-11-29 - Assembly catalogue reconciliation

Lot .007 compared with the catalogue Assembly supplied with the gift
([note](2026-11-29-assembly-catalogue-reconciliation.md)). Corrected: .096 title and
date, the A Southern Horror and Ondas series, the .037 and .096 labels, the .087
date note, the Reuben Wu summary, the list of works; thirteen public-collection
holdings added and three library-book entries removed. The catalogue is described in
evidence/assembly-collection-catalogue/donor-catalogue.json and cited on the lot
statement. Open: http-only Portland Art Museum holdings, institutions behind bot
checks, the B02/B05/B10 authority literals.

### 2026-12-04 - Writing guidance removed ahead of 6529 Writer

First of two steps moving the repository to the shared 6529 Writer toolkit.
Removed the prose-style rules: the editorial voice and style rules of
`docs/curatorial-publication-standard.md` (former §12, 12.1–12.5, 12.8, 12.9,
the passive-voice and first-person lines of 12.6 and the wording questions in
§15; now version 1.2.0, §12 renumbered 12.1–12.4), the voice items of
`docs/public-museum-experience-standard.md` §6.3, tone clauses in the
accession, stewardship and Wave Storm standards, the object-record template
and `CONTRIBUTING.md`, and the voice rules of the 2026-08-03 copy-edit note.
Research, evidence, attribution, genre, uncertainty and display rules stay.
Automated language checks stay for the replacement:
`scripts/validate_rights_handbook.py` (no em dash), `scripts/magnum/check_copy_citations.py`
(stale/process copy), and the phrase tests in `tests/test_institutional_practice.py`,
`tests/test_keys_gates_public_corpus.py` and `tests/test_max_pain_accession.py`.

Open: the second step adds 6529 Writer 0.9.1 in its curatorial voice. Until it
lands, language reviews cannot cite §12 or §6.3, which no longer hold voice rules.

### 2026-12-03 - Release 4 record corrections

Branch `claude/release4-corrections` from `main` `2e02ba92`
([note](2026-12-03-release-4-record-corrections.md)). Retired
`6529NM-REL-2937`–`2943` (Foundation `platform` on seven works) with hash-bearing
tombstones. Added `6529NM.2026.001.FIELD-AMD-01`: the ten `sha256` fields beside
`bf70ba3`'s release manifest now read `b7ec8378…` (33,119 bytes, CID
`bafkreifx5sbx…`) in the current view, with `d05f75c6…` as `manifest_sha256`.
Rights registry 1.2.0: 181 object assignments, 171 of them In Copyright at
`http://rightsstatements.org/vocab/InC/1.0/`. `MED-1160` (W-0179 video) cites the
token metadata's own `image_hash`, `ipfs://QmS51RB8myoXbPjUfhLyXBqmitWphs3Ne6bPfQ7kNQR2No`,
re-read from media.6529.io on 4 December (99,140,018 bytes, `51d5be15…`). The IPFS
node refused the file with HTTP 413; raising its upload limit is operations
work. Open: review of the amendment and the assignments; InC-RUU for the 28
works without an identified photographer; the `.160` licence document.

### 2026-12-04 - Keys and Gates CC0 in effect

Decision of 4 December: the sixteen Keys and Gates works are CC0 1.0 from the
payments of 16 September 2026. Added `6529NM-AP-01.RIGHTS.001`–`.016` (about
`6529NM-W-0008`–`0023`; effective at transaction A, B or C for the place) and
sixteen `cc0-1.0` registry assignments; the program note is `effective`.
`6529NM-AP-01-CC0-EFFECTIVE-2026-12-04-001` supersedes the reviewed program and
outcome CC0 statements and records the corrected pages. Open: review of the
rights records and the amendment.

### 2026-12-04 - CC0 record for the Conflict at Its Edges cover

Added `6529NM-PG-2026-001.RIGHTS.01` for `6529NM-MED-0004` (CC0 1.0, effective
`2026-08-06T13:19:28.882Z`, drop `002bfa4f-8416-48bf-b35e-38f354e9a9f0`) and its
`cc0-1.0` registry assignment; 198 assignments in all. Open: review.

### 2026-12-04 - 6529 Writer v0.10.0 adopted

Second step of the writing-guidance change. `.6529-writer.json` sets the voices:
curatorial for `records/**/public/**` and `records/institutional-practice/**`,
with visitor string fields in `records/entities/*.json` and the public
presentation manifests; developer for `AGENTS.md`, `.github/`, `.claude/` and
`tests/`; technical elsewhere. It freezes `notes/wip/`, `notes/research/`,
`evidence/`, `policies/` and the vendored skill. The advisory `Writing`
workflow calls 6529 Writer at `cdf144d` (v0.10.0) in changed mode and is not
required. `.github/6529bot.yml` adds the `language` kind and block, and raises
`maxJobsPerDelivery` to 5 so the five initial jobs are queued. The test
fixture records the deployed reviewbot image `d280fc6f`. The rights handbook's
em-dash checks were replaced by the Writer's `emdash` rule; the other language
checks stay because the Writer does not cover them.

Open: the owner decides whether to relax `emdash` (606 of the 762 strict hits
in a full check). The deployed reviewbot image admits `stream-contracts`, so
the fail-safe omission can be lifted in a separate reviewed change.

### 2026-12-04 - Record fixes for the beta.3 Museum pages

Branch `claude/gate-record-fixes` from `main` `fd33769f`
([note](2026-12-04-public-page-record-fixes.md)). The sixteen Keys and Gates work
pages drop the Source alias line; the overview and corpus introduction name the
program and works in words. The seven Casey Reas object pages (version 1.7.0)
state the license as the rights records do and give status, interpretation and
condition without codes. The founding note keeps its transcription and gains a
dated status note under the program table. Lot `.005`'s presentation manifest is
`approved_for_contextual_museum_display`, so the six Salgado photographs show on
the site. No change: the Bourdin title and date, the decision titles and the
photograph classification (both set by the release build), and the doubled
caption years (set by the site). Keys and Gates place 10, *Checkpoint*, is
recorded as paid by the transfer in transaction C
([amendment](../../records/programs/6529NM-AP-01/public/place-10-payment-amendment-2026-12-04.md));
all sixteen places are paid, 8 ETH. Open: *MAX PAIN*'s manifest waits on its
flash review; lot `.006`'s stills wait on review; the release build needs to
read the payment amendment for the sixteenth payment event.

### 2026-12-05 - Codes left in visitor text after release 2

Branch `claude/gate-record-fixes-2` from `main` `4c7ea4f7`
([note](2026-12-05-visitor-code-fixes.md)). Two Keys and Gates amendment titles drop
their outcome codes, and two register titles drop their work-package codes. The
Assembly rights records and object records say "under its display rule" where
they printed `6529NM-COLLECTION-DISPLAY-01`; the identifier stays in evidence
fields. O1, O2 and O4 were rebuilt by their builders; the 74 O3 records were
rewritten and resealed. Five O4 date notes drop metadata field names, and
W-0194 and W-0195 carry `profile.title_basis` (token name against the gallery's
titles). `tests/test_visitor_text_codes.py` guards all of it.

### 2026-12-05 - RegularDad's statement as purchasing agent

Branch `claude/regulardad-signed-statement` from `main` `af2fc974`
([note](2026-12-05-regulardad-signed-statement.md)). RegularDad's Statement of
Purchasing Agent for lot `.006`, signed from regulardad.eth
(`0x7b5af6790381f932abae790e8b0d0ff50e287f8e`), Etherscan signature 344228, is
recorded as `6529NM.2026.006.STMT-AMD-02` (review pending) with its evidence
under `evidence/signed-statements/regulardad-purchasing-agent-statement-2026-12-05/`.
The schema gains `signer_link` for an agent who signs from a profile wallet and
names the wallet that acted, `agent_funding` events for transfers to the agent,
and `signed_between` with `published_on` for a signing known only within a
window; the validator accepts a seller-direct custody receipt and requires every
transaction the text names to be bound. The purchase essay, the acquisition page and the chronology carry the
statement.

### 2026-12-06 - What a gift vote decides

Branch `claude/gift-vote-wording-r5` from `main` `dd1bf917`
([note](2026-12-06-gift-vote-wording.md)). The Salgado and Assembly gift votes
(`6529NM-GOV-1344468`, `6529NM-GOV-1623969`) end by saying that the vote decides
the Museum takes the gift and that formal acceptance and accession follow the
checks of the policy adopted on 10 August 2026. The standards essay's registry
note links `6529.io/museum/network`. Both records were resealed; the visitor
bundle and the record manifest were regenerated.

### 2026-12-06 - *MAX PAIN* and Squiggle stills on display

Branch `claude/gift-vote-wording-r5` at `22773dd4`
([note](2026-12-06-max-pain-and-squiggle-stills.md)). Lot `.004`'s presentation
manifest approves the three *MAX PAIN* posters for display under
`6529NM.2026.004.DISPLAY-01`; the animation's size limit stays
`provisional_pending_flash_review`, and `--promote-reviewed` now records only the
flash review, in its own change. Lot `.006`'s manifest approves the official
still's copies under `6529NM.2026.006.DISPLAY-01`; the live generator records are
unchanged. Both generators build and check the new state, and
`accession_publication_units.py` holds neither presentation for a review
promotion; both lots' records stay review-bound. The Art Blocks vote
`6529NM-GOV-1052156` is unchanged: the release builder cannot name lot `.001`'s
acquisition in its `about` from the records, and the note gives the builder
change. Open: the flash review; the builder change and the vote's new version.

### 2026-12-06 - Essay sections, the Museum's statement, the Safe's signers

Branch `claude/release6-essays-about-custody` from `main` `100bed74`
([note](2026-12-06-essays-about-safe-signers.md)). `records/publication/essay-sections.json` marks 42 essay-like
texts with a section and a one-line summary; `docs/the-museum-of-the-network.md` publishes the About text as a
statement; `evidence/museum-safe-signers-2026-12-06/` records the Museum Safe's 2 of 7 signers and every owner
and threshold change since 21 February 2026.

### 2026-12-06 - The .005 review receipt, a decimal mint price, the .006 amendments, a hashed dev lock

Branch `claude/r7-records` from `main` `2cdd78ad`
([note](2026-12-06-review-round6-records.md)). The lot `.005` review receipt that
twenty-one records cite is restored at its path with the cited bytes (SHA-256
`217f55b0…`, blob `5dfb18e7`); the records are unchanged. The Permanent Pepe
program record gives the card's mint price as the string `"0.06529"` and is
resealed in place at `1.0.0`. The two lot `.006` signed-statement amendments are
unchanged: the schema and validator give every such amendment the lot's subject,
and the second does not revise the first. `requirements-dev.txt` is now a
hash-pinned lock generated from `requirements-dev.in`, and CI installs it with
`--require-hashes`. Open: the files the receipt names at `4939941a`; a rule for
the subject of lot amendments.

### 2026-12-06 - Docs after the 6 December review

Branch `claude/r7-docs` from `main` `2cdd78ad`, rebased on `d54f26e3`
([note](2026-12-06-review-round6-docs.md)). `README.md` and `CONTRIBUTING.md`
say that the checks need Python 3.12 or newer and the Casey snapshot-package
verifier exactly CPython 3.12.10, and `CONTRIBUTING.md` names the
`STREAM_SOURCE_UNAVAILABLE=1` switch for contributors who cannot read
6529Stream. A reviewer is an identified reviewer who is not the constructor, a
person or a named AI reviewer: `docs/record-model.md` says so and what the
`codex-review:`, `codex-reviewer:` and `claude-reviewer:` IDs name, and the
review policy, the accession standard's completion gate and the catalogue
model follow it; the 55 reviewed records (25, 22 and 8 by prefix) are
unchanged. `docs/catalogue-model.md` says how `record_version` relates to
registry versions. `README.md`, `CONTRIBUTING.md` and the three pages of the
earlier contract plan name 6529 Provenance and the Sepolia test registry; the
plan pages keep their bodies under a dated status note. The manifest format is
1.1.0 with `byte_mode`, the README's decision-records and acquisitions rows no
longer count decisions and lots, and the standards essay drops the release 2 count and says where 6529.io
checks records.

### 2026-12-06 - The registry release pipeline, published

Branch `claude/r7-pipeline` from `main` `d54f26e3`, rebased on `b5f884e0`
([note](2026-12-06-registry-release-pipeline.md)). `tools/registry-release/`
holds the scripts that built, pinned, signed, sent and verified release 6 on
the Sepolia registry, with machine-specific values turned into documented
settings, `make_rel7.py`, and the `6529NM-DOC-nnnn` register. The fetch guard
exempts that folder by exact path beside `scripts/safe_fetch.py` and nothing
else, and fails any Python file outside it that imports from it or loads code
from it; `tests/test_fetch_guard_exemption.py` covers both. The Casey package
manifest re-pins the guard's new SHA-256. Open: the notes-folder list of
unresolved source paths is not published.

### 2026-12-06 - About classes and the statement's links

Branch `claude/r8-about-standards` from `main` `b5f884e0`
([note](2026-12-06-about-classes-and-links.md)). `records/publication/about-classes.json`
gives the 23 About texts their class for the release builder: the 11 outside
standards under `docs/data-architecture/` become `adopted_standard`, the Casey
Reas account becomes `report`, and the Museum's own standards, statements and
founding note keep their class. `docs/the-museum-of-the-network.md` links its
actions, the Collection and the rights guides to 6529.io pages and names the
home page's Verify button. `records/publication/record-summaries.json` gives the lot `.001` field
correction a plain one-line summary for its registry version.

### 2026-12-06 - The MAX PAIN flash review and the Squiggle display

Branch `claude/r9-flash-squiggle` from `main` `d84a3b65`
([note](2026-12-06-flash-review-and-squiggle-display.md)). An independent AI reviewer re-measured *MAX PAIN*'s
retained GIF, reproduced the retained figures, and recommended a 480 CSS pixel cap from modelled browser
resampling at 200 percent zoom; its scripts and figures are in `evidence/xcopy-max-pain-4188-flash-review/`. The
Museum set the cap at 448, the largest tested width under 25 percent on every reading. The generator, the display
record, the object page and the alt text say 448, and the review is recorded on the manifest. The Squiggle object page and display record say the page runs the live work first, a work-specific exception to
§7.4 of the experience standard, and the lot's manifest gains `items[].live_view` with the how-to text.

### 2026-12-06 - Wave vote tallies

From `main` `d84a3b65`
([note](2026-12-06-wave-vote-tallies.md)). `scripts/acquire_wave_vote_tallies.py`
read the 6529 API for the 36 decisions taken by a Wave vote and keeps its 119
answers in `evidence/wave-vote-tallies-2026-12-06/`, with one tally per decision
derived from them: every voter's profile ID, handle, primary wallet, direction,
counted weight, vote as cast and vote changes. All 1,327 counted weights of the
35 decided votes recompute from the vote changes. Release builder change 22
publishes each tally as `<decision>.TALLY-01` and gives the decision `body.vote`.
Open: `6529NM-GOV-1282091.API-01` on the registry gives the rating as 0.

### 2026-12-07 - Acquisition titles and entry dates

Branch `claude/acquisition-titles-dates` from `main` `0ab659fc`
([note](2026-12-07-acquisition-titles-and-entry-dates.md)). Three Curated Acquisitions, the Salgado
accession and lot `.001` in the register take titles that name what was acquired, as revised records,
not corrections; six acquisition texts take new headings. The Essays register drops the five
acquisition stories. Every Curated Acquisition gains `collection_entry`: the UTC date of its lot's last
custody receipt, or, for Keys and Gates, `decided_on` 9 July 2026. Open: the frontend change that reads
`ext.6529networkmuseum.profile.collection_entry`, and review of the new scope.

### 2026-12-09 - Hugo Faz's record of RAW DAO

Branch `claude/assembly-raw-record` from `main` `12601380`
([package](../../evidence/assembly-collection-raw-dao-record/README.md)). Hugo Faz's record of RAW DAO at
commit `843ff9b9…` is kept byte for byte with the Museum's verification: the register's 506 transaction
references, 1,028 votes, the amounts of 50 seller payments and all 160 paths match; eight figures in its essay
differ from the chain, and the pages use the chain's. The gift page's version 2 adds RAW DAO's history, and
`scripts/assembly_provenance.py` derives each object entry's provenance line and adds the package to its
Sources. `bootstrap_validate.py` rejects drive paths, reading JSON as decoded strings; the Stream test's
default clone moves beside the repository. Open: Assembly's confirmation of the receiving address, and the
owners of the selling and paying addresses.

### 2026-12-10 - Local paths in notes

Branch `claude/notes-local-paths` from `main` `3bf8301f`. Four lines in two notes named a local frontend checkout,
and the NextGen rarity note named two local repository folders; they now name the branch or the repository.
`bootstrap_validate.py` searches `notes/` for drive paths, home folders, network shares and credentials. Notes do
not join the governed directories: a pinned review receipt there names its reviewer task as `/root/…`, which the
governed check reads as a home folder, so the notes search leaves out `/root/` alone. INDEX gives the provenance
test's nine pinned lines.

### 2026-12-10 - Quoted credential keys, deeper root paths in notes, env files by variable

Branch `claude/validator-secret-keys` from `main` `3c412490`. The credential-assignment pattern of
`bootstrap_validate.py` admits a closing quote, escaped or not, between the key and its separator. So
`"api_key": "..."` in JSON, and the same key in JSON kept inside a JSON string, fail in governed records, evidence
and notes, as `api_key=...` already did. The binary evidence pattern, which reads raw bytes, matches them too. It
names only its own keys: a `token` key is a token ID in the NFT evidence. The notes search rejects a path deeper
under `/root/` or with an empty segment there. It still admits one segment, the form a pinned review receipt uses,
also in compact JSON. The Magnum custody and Vera Molnar technical acquisition scripts take their env files from
`ALCHEMY_ENV_FILES` and name no machine path. Release 15's IPFS copies, listed in its file index, and the GitHub
history keep the earlier script text.

### 2026-12-11 - The corrected RAW DAO record; Fingerprints DAO's treasury

Branch `claude/raw-dao-record-corrections` from `main` `8058bd95`. The record's commit `32b9f324…` corrects the eight
places and the 0.524131 ETH note the verification raised, except one sentence of the essay's summary that still gives
some 190 contributors, and gives the sources that tie `0xbC49de68…` to Fingerprints DAO. The package keeps it byte for
byte beside `843ff9b9…`, with the two Wave drops of 10 December, the Snapshot space and proposal texts, a record of
Fingerprints DAO's home page, and two new scripts, `read_sources.py` and `check_corrections.py`. The fifth run of
`check_corrections.py` keeps each call of the treasury that sent ETH and checks RAW's Finance Safe too. The gift page's
version 3 names the treasury and its share and gives the chain's facts of 14 and 15 October 2021 on the 253 ETH, which
stays open. The chronology gains rows for 14 October 2021 and 10 and 11 December 2026. Open: Assembly's answer on the
receiving address, and whether and how Fingerprints DAO paid the 253 ETH. The verification also lists three errors in
the record's own text, kept as published. Appendix A's tables leave out each vote's largest voter, the essay says
Fingerprints DAO voted its whole position in RAW's dissolution vote, and two vote links are cut short.

### 2026-12-12 - The registry on Ethereum mainnet in the essay, the about page and the on-chain docs

Branch `claude/launch-stale-sepolia-text` from `main` `f27c9870`, the commit release 1 on Ethereum mainnet was built
from. Six texts still described the Sepolia test registry as the current one. The Collection in Museum Standards
1.1.0 names the registry on Ethereum mainnet, dates its counts by the release of 29 November 2026 they come from, and
cites the six records of its identifier table in mainnet release 1, each checked to carry the same identifiers. The
museum-of-the-network page, the status lines of the August 2026 plan's three pages and the catalogue model's record
versions name the mainnet registry. The essay's public entity gives version 1.1.0. The sweep finds Sepolia only in
history: `notes/wip/`, the release 6 copies and the community review in `tools/registry-release/`, and the retained
vote-tally review. Open: release 1 holds the old texts as `6529NM-DOC-0530`, `-0595`, `-0587` and `-0588`, and the
essay's entity as `6529NM-RP-0005`. A release 2 publishes their corrected versions, and no tool publishes a mainnet
release after release 1 yet.

## 16 December 2026 • Combined second release

The second release starts from the registry’s sealed first release. The earlier five-record package remains
a candidate. Retain its four document corrections and essay update. Add the token URL for Chromie Squiggle
#6529, the token names and title sources for three Magnum photographs and current Wave references for
21 records. Keep the earlier Wave addresses and observations. Each correction cites the prior on-chain version.

The index includes cited source files at their historical commits and the rules for verifying the records.
Check the files against their hashes and the media copies against the public URLs. Review the new package
independently and rehearse it before the publisher signs. Publication remains open.

## 29 December 2026. Release manifest conflicts

Use [the maintainer procedure](../../INDEX.md#refresh-a-conflicted-release-manifest) for competing changes to the generated release digest. The helper leaves review, staging and any branch update to the maintainer.

## 29 December 2026 • Archive recovery and record verification

Added maxand98’s AB5D example with david-6529’s retrieval evidence from #119. The reader’s operation and the recovery of individual artworks remain untested. Documented the unsigned envelope convention and the publication check for #163. The changes leave registry permissions and record schemas intact.

## 29 December 2026 • Community research

The Museum checked the script for *Themes and Variations* against the archived segments and added a dated count of addresses holding Squiggles. The working notes retain contributions from SonOfLasG and maxand98 on Terraforms, Chromie Squiggle, Summer Wagner and the Mneme gift. The Terraforms acquisition still needs reconciliation. The [standalone artwork motion](../../notes/wip/2026-12-29-standalone-artwork-motion.md) offers an alternative to [proposal #1782477](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=e611f2fd-ebf0-4d68-bd7e-63695d362c3c). Existing gift rules remain in force.

## 29 December 2026 • Token ranks in *923 Empty Rooms*

The [trait analysis](../../docs/generative-trait-analysis.md#how-token-scores-tie) documents the rounding effect reported in #178. Both statistical fields reproduce the published scores and ranks for all 924 tokens under the pinned method. The descriptor remains unchanged.

## 29 December 2026 • HEAD response lengths

The [HTTPS fetcher](../../scripts/safe_fetch.py) accepts an empty HEAD response when Content-Length gives the size of the corresponding GET, as [RFC 9110 section 8.6](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.6) specifies. The fetcher caps both declared and received sizes. The [tests](../../tests/test_control_plane.py) cover issue #179.

## 29 December 2026 • Manuscript checks and context links

The [Magnum text check](../../scripts/magnum/check_public_utf8.py) detects a damaged character even when the surrounding text contains valid accents or punctuation (#180). The [link check](../../scripts/check_public_links.py) now preserves the spaces around punctuation when constructing GitHub heading links. Eight links across six *Keys and Gates* texts now point to the intended [context register](../../records/programs/6529NM-AP-01/public/contexts/index.md) sections (#181).

## 29 December 2026 • Purchases delivered in several transactions

The [purchase guide](../../docs/purchase-deliveries.md) explains how to record several deliveries against one payment (#182). Each token has its own transfer evidence. A log index can recur in a later block. The register, title bindings and provenance schedule must identify the same delivery for each object. Existing purchases retain their single receipt.
