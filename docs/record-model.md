# Record model

## Purpose

The Museum reviews records on GitHub and publishes them through 6529 Provenance on Ethereum. The repository must remain portable to content-addressed storage and to an append-only on-chain registry without changing the meaning of a record.

## Five record domains

1. **Institution and policy** — founding purpose, collection posture, custody principles, collecting scope, donation acceptance, and future amendments.
2. **Governance** — proposals, decisions, vote observations, source status, and the exact authority each decision grants.
3. **Programs and outcomes** — an approved accession program, its rules and budget, and separately identified selected works.
4. **Accessions and objects** — accession statements, individual object records, rights, title binding, technical/preservation evidence, and curatorial statements.
5. **Protocol migration** — schema IDs, record envelopes, deterministic hashes, append-only lineage, and the intended on-chain authorization model.

## Stable identifiers

- Policy: `6529NM-POL-<NNN>`
- Governance decision: `6529NM-GOV-<wave-serial>`
- Approved collection: `6529NM-COL-<slug>`
- Accession program: `6529NM-AP-<NN>`
- Program outcome: `6529NM-AP-<NN>-OUT-<NNN>`
- Accession lot: `6529NM.<year>.<sequence>`
- Object within an accession: `6529NM.<year>.<sequence>.<item>`
- Gift acceptance authorization: `6529NM.<year>.<sequence>.GAA-<NN>`
- Acquisition authorization (purchase): `6529NM.<year>.<sequence>.AQA-<NN>`
- Proposed acquisition (purchase proposal): `6529NM-PA-<year>-<NNN>`
- Visual observation set: `6529NM.<year>.<sequence>.VO-<NN>`
- Associated documentation: append `-MD01`, `-IMG01`, `-VID01`, `-TECH01`, `-TX01`, or another registered suffix.

Accession numbers identify Museum records. Chain, artist, and collection information belongs in separate typed fields.

## Authority and source status

Every material assertion must state who made it, when it was observed, and what evidence supports it. Evidence uses the shared five-class profile:

| Class | Meaning | Examples |
|---|---|---|
| A | Directly chain-verifiable | contract, token ID, transaction, block, owner |
| B | Authoritative issuer, artist, or governance source | signed artist statement, adopted Wave proposal, project data |
| C | Museum-generated technical verification | render test, checksum, condition report |
| D | Third-party historical source | marketplace history, bibliography, rarity analysis |
| E | Curatorial interpretation | significance, visual analysis, collection relationship |

Evidence classes describe epistemic status, not importance. Marketplace-derived data must never be presented as if it were chain state.

## Constructor and reviewer

Each record carries a `constructor`, for whoever wrote it, and a `reviewer`. A record whose `record_status` is `reviewed` was approved by an identified reviewer who is not its constructor: a person, or a named AI reviewer. Its `reviewer` holds that reviewer's ID. In a record that is `review_pending`, `reviewer` is `null`. A comment from a review bot on a pull request is advisory and does not count as a review.

Reviewer IDs that start with `codex-review:` or `codex-reviewer:` name OpenAI Codex agents, and those that start with `claude-reviewer:` name Anthropic Claude agents; the rest of each ID names the review. Constructor IDs that start with `claude-task:`, `claude-code-task:` or `codex-task:` name AI agents in the same way.

`scripts/validate.py` checks that a reviewed record names a reviewer, that the reviewer's ID differs from the constructor's, and that the review is not dated before the record was created. Some record types are bound to a reviewed release: public entities and relations, Wave status and publication observations, and media-description amendments. Their review must also name the reviewed commit and the reviewed manifest's SHA-256 and Keccak-256, list the reviewer among its reviewer IDs, and have the outcome `approved`. The script does not check whether a person or an AI agent stands behind an ID.

## Visual observation records

`VISUAL_OBSERVATION` is a reusable, closed evidence-class-C record for static-response and live-render observations. It binds each Museum object to the retained raw-metadata source bytes, the image and generator URLs extracted from those bytes, capture fixity and byte size, viewport/canvas geometry, render-environment completeness, and explicit retention status. Cross-field validation requires source/capture URL agreement, ordered object scope, coherent screenshot-pair state, and projected object/CAIP identity uniqueness.

Timing fields must name what was actually measured. A downloaded file's local `LastWriteTimeUtc` is an observation-completion proxy, not a server `Date` or independently instrumented request timestamp. A command to wait between screenshots records a minimum wait, not exact elapsed time when screenshot and hashing overhead are unmeasured. Unknown frame times, browser versions, and user agents remain `null`; they are never reconstructed from a completion timestamp.

A digest can fix bytes that are not publicly retained, but it cannot make those bytes recoverable. Non-retention and its rights/preservation reason must be explicit. A visual observation is not a condition report, full generator capture, determinism proof, preservation completion, or display-readiness decision.

## Append-only corrections

Published facts are not deleted or overwritten without lineage. A correction is a new record or amendment that:

- identifies the superseded record;
- states what changed and why;
- preserves the prior record's hash;
- has its own authority, effective time, and evidence;
- leaves immutable source material intact.

Current-view indexes may point to the newest record, but they do not erase history.

## How to verify a published record

The Museum leaves its off-chain record envelopes unsigned by design. Zero values in `signatureScheme` and `signatureHash.digest` mean the envelope carries no individual signature. Recomputing `contentHash` lets you check the contents. Anyone can compute that digest, so it cannot tell you who approved the record.

1. Check the pull request and commit history for the contributor, review and merge decision. Where a record cites a governance decision or a signed instrument, check that evidence separately.
2. Find the subject and version in the [Museum’s Ethereum registry](../README.md) using the [catalogue mapping](catalogue-model.md#mapping-to-6529-provenance). The registry entry identifies the version the Museum’s publisher submitted. A merge alone leaves publication unconfirmed.
3. Retrieve that version using its IPFS address and check the published file against the digest in the registry. The registry digest applies to the published file. The envelope’s `contentHash` covers the content inside the envelope.

## Release commitments

`release-artifacts/latest/record-manifest.json` inventories the closed governed
release boundary: records and policies, governance and review controls,
protocol specifications, templates, validation source and tests, plus named
root controls. The exact roots, files, and intentional exclusions are defined
in [`control-plane.md`](control-plane.md). JSON descriptors include a
Stream-shaped `HashRef` using Keccak-256 over constrained RFC 8785 canonical
JSON. Text files also receive LF-normalized SHA-256 digests for repository and
archival tooling.
