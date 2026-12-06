# Docs after the 6 December review (6 December 2026)

Points 5.1, 5.2, 5.3, 5.5 (second bullet only) and 5.6 of part 5 of the 6 December review of this
repository, which read commit `100bed74`. Base: `main` at `2cdd78ad`, rebased on `d54f26e3`. Each claim
was checked against `2cdd78ad` before any change.

## 5.1 Python version

Holds. `tests/rarity/test_nextgen_compat.py` asserts that `sum([1e16, 1.0, -1e16, 1.0])` is 2.0, which
holds from Python 3.12 on, when `sum` began to compensate float rounding.
`scripts/verify_casey_snapshot_package.py` pins `"python_version": "3.12.10"` and
`verify_rarity_runtime` compares it exactly. All four jobs in `.github/workflows/museum-validation.yml`
pin 3.12.10.

`README.md` and `CONTRIBUTING.md` said "Python 3.11 or newer". They now say that the checks need
Python 3.12 or newer, that the snapshot-package verifier runs only on CPython 3.12.10, and that CI pins
that version. `CONTRIBUTING.md` gives the reason for each.

## 5.2 The Stream test switch

Holds. `tests.test_stream_adapter_and_publication_catalog`, run with `STREAM_SOURCE_ROOT` pointing at
a missing folder: 28 tests, 1 error (`git rev-parse` exited 128 in
`test_exact_pinned_stream_v2_source_and_authorization_caveat`). With `STREAM_SOURCE_UNAVAILABLE=1`:
28 tests, OK, 1 skipped.

`CONTRIBUTING.md` names the test, the private repository it reads, `STREAM_SOURCE_ROOT` and its default,
and the switch, with the PowerShell and POSIX commands, before the list of checks. `README.md` names
the switch and links there.

## 5.3 Reviewer IDs

The records hold; the docs did not match them. On 6 December 2026 the maintainers decided that a named
AI reviewer is an acceptable reviewer, and that the docs change to match the records.

Count over the 2,697 records under `records/`: 2,641 `review_pending`, 55 `reviewed`, 1 `superseded`.
Reviewer IDs of the 55:

| Prefix | Records | Where |
| --- | ---: | --- |
| `codex-review:` | 25 | lot `.001` |
| `codex-reviewer:` | 22 | lot `.005` (21), `6529NM-PG-2026-003` (1) |
| `claude-reviewer:` | 8 | lot `.003` (6), `6529NM-GOV-1282091` (1), `6529NM-PG-2026-002` (1) |

Every one of the 55 carries one of the three prefixes, so none leaves unclear whether a person or an
AI reviewed it. Every `review_pending` record has `reviewer` `null`. Constructor prefixes over all
2,697 records: `claude-task:` 2,102, `codex-task:` 489, `claude-code-task:` 106. The 13 test fixtures
under `tests/fixtures/` marked `reviewed` use role names (`museum-reviewer`, `conservator`, `curator`,
`outcome-reviewer`); they are not records and are unchanged.

- `docs/record-model.md`: new section *Constructor and reviewer*. A reviewed record was approved by an
  identified reviewer who is not its constructor, a person or a named AI reviewer, and `reviewer` holds
  the ID; a bot comment on a pull request is not a review. It says what the reviewer and constructor
  prefixes name, and what `scripts/validate.py` checks: a reviewed record names a reviewer whose ID differs
  from the constructor's, and a review-bound record (public entity or relation, Wave status or publication
  observation, media-description amendment) also names the reviewed commit and manifest hashes, lists the
  reviewer among its reviewer IDs and has the outcome `approved`.
- `governance/pull-request-review-policy.md`, step 7: the same rule.
- `docs/accession-standard.md`, completion gate: "a second person has reviewed the record" becomes the
  same rule.
- `docs/catalogue-model.md`, track 3: "a second person's review" becomes the same rule.

`git grep -n -i "second person\|a person\|human review"` in `docs/` and `governance/`, each hit read:
the other hits are about artists, funders, vocabulary agents and human-readable text.
`docs/implementation-roadmap.md` line 474, "exact-head bot and human review", is a release gate in a
dated roadmap entry and is unchanged. No record changed, and `scripts/validate.py` is unchanged: no
edited page claims more than it checks.

## 5.5, second bullet: record versions

Holds: no page said how a record's `record_version` relates to its registry version.
`docs/catalogue-model.md` gains *Record versions* under *Mapping to 6529 Provenance*. A constructed
record pending review is regenerated in place, as
[the release 4 corrections](2026-12-03-release-4-record-corrections.md) describe for lot `.007`, and its
`record_version` changes only when its builder writes a new one. "Keeps 1.0.0" is not true of every
pending record: of the 2,641, 2,573 are at 1.0.0, 55 at 1.1.1, 12 at 1.1.0 and 1 at 1.2.0 (public
entities and relations, and three title-binding amendments), so the page says "most". The
registry numbers each subject's versions from 1, in the release that publishes them; release 1 of
`0xD21b24aE64D82685B0752db11Fe6af473999A55C` carries every subject as version 1, and the earlier
versions stay on the predecessor registry `0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03`. Each release
header names its source commit. Read from Sepolia on 6 December 2026 (`getRelease`, block 12,282,463):
releases 1 to 5 name `fd33769f`, `4c7ea4f7`, `b00e91d8`, `d5123a49` and `100bed74`.

The first bullet of 5.5, the release builder, is outside this change.

## 5.6 Pages that described the earlier plan

- `README.md` lines 26 to 32 and `CONTRIBUTING.md` *Where the record is going* (now *Where the record
  is published*) described a custom contract with design in progress. Both now say that the Museum
  publishes to 6529 Provenance, a `ProvenanceRegistry` contract, on the Sepolia test registry
  `0xD21b24aE64D82685B0752db11Fe6af473999A55C`, and that no registry runs on Ethereum mainnet.
- `docs/onchain-design.md`, `specs/onchain/contract-migration-v1.md` and `docs/onchain-transition.md`
  have a status note dated 6 December 2026 at the top: the page describes the August 2026 plan for a
  contract of the Museum's own, superseded by 6529 Provenance and never deployed. Their bodies are kept
  as written. The `README.md` and `INDEX.md` rows for the three pages say the same.
- `docs/onchain-transition.md` gave the manifest format as version 1.0.0. `scripts/generate_manifest.py`
  and `release-artifacts/latest/record-manifest.json` say 1.1.0, and each entry carries `byte_mode`
  (`raw` for image, PDF and font files, `lf-normalized` for the rest). The page now gives both.
- `README.md` table: `records/governance/` holds 20 decision files (19 adopted, 1 not adopted) besides
  `decisions.json`, and `records/accessions/` holds seven lots, `.001` to `.007`. The two rows that named
  one decision and one lot now describe what each folder holds, without a count that would go stale.
- *The Collection in Museum Standards*: "The registry's second release holds 589 records" counted
  release 2 of the earlier registry; release 2 of the current one holds 206. The sentence is removed.
  The sentence that said the site checks every record in the browser before showing it now says that
  6529.io's server checks every record before it builds a page, and that the browser checks each image
  against the release's fingerprints and checks the records again when the reader presses Verify
  (`lib/museum/onchain/runtime.server.ts` and `museum.ts` in `6529seize-frontend` `origin/main`).
  The essay's other mentions of "the Museum's second release" name the release of 29 November 2026 and
  are unchanged.
- `docs/catalogue-model.md` line 130 was right and is unchanged.

On 6 December 2026 at block 12,282,463 the registry's `releaseCount()` was 5 and `openReleaseId()` was
0, read through two public endpoints. Release 1 holds 3,467 records and release 2 holds 206. The edited
pages give no release count and link to 6529 Provenance's deployments page.

## Checks

Run on this branch with CPython 3.12.10, `TMP` and `TEMP` on `D:`. The full unit suite ran on the
branch at base `2cdd78ad`; every other check was run again after the rebase on `d54f26e3`:

- `python scripts/bootstrap_validate.py`: passed, 5,329 JSON files after the rebase (5,328 before).
- `python scripts/generate_public_publication_bundle.py`, then `--check`: the visitor corpus bundle
  was stale after the essay and page edits; regenerated, then current.
  `python scripts/generate_public_publication_inventory.py --check`: current.
- `python scripts/generate_manifest.py`, then `--check`: regenerated, then current, before and after
  the rebase.
- `python scripts/magnum/check_local_references.py`: passed, 319 relative links.
  `python scripts/magnum/check_copy_citations.py`: passed, 24 public Markdown files.
- `python -m unittest tests.test_public_entity_layer`: 52 tests, OK.
- `python scripts/migrate_public_entities.py --check --check-existing-review-state`: 2,079 records
  verified. `python scripts/validate_full_with_casey.py`: passed. `python scripts/check_fetch_guard.py`
  and `python scripts/magnum/check_public_utf8.py`: passed. The ten `specs/onchain/*_check_v1.py`
  harnesses: each exited 0.
- `python -m unittest discover -s tests` with `STREAM_SOURCE_UNAVAILABLE=1`: 599 tests, OK
  (skipped=2).
- `6529-writer check --diff origin/main`: one flagged hit, "private" in "the private 6529Stream
  repository" in `README.md`, kept because it names the repository's visibility; no strict hit.
- `codex-diff-check`: clean.
