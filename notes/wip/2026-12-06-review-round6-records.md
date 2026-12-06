# The .005 review receipt, a decimal mint price, the .006 amendments and a hashed dev lock (6 December 2026)

The changes are on branch `claude/r7-records`, from `main` at `2cdd78ad`. An outside review of the
repository at `100bed74` raised these points in its part 5 (5.4 and the three items of 5.7). Each
was checked against `main` at `2cdd78ad` before any change.

## 5.4 The lot .005 review receipt is back at its cited path

The claim holds. The accession certificate, accession statement and gift acceptance authorization
of lot `6529NM.2026.005`, with its six object, six rights and six technical records, cite
`notes/wip/2026-09-13-salgado-commit-review-receipt.json` with SHA-256
`217f55b0d12bbde57da5748ea940d0617664ce5796ad8c78b8489699cddab59d`. So do
`evidence/salgado-amazonia-admission/admission-amendment.json` and the visitor corpus bundle. No
commit on `main` held the file. It was added in `7c1c2586` on the branch `codex/salgado-accession`,
which `git ls-remote origin` no longer lists.

The file is restored with the bytes of commit `f3bd0d8179679f59523d38885b0350357b57cc23`, Git blob
`5dfb18e7c39b385de4c6aa32316dd49afaa7e38f`, the same blob as in `7c1c2586`. It has 16,217 bytes, LF
line endings only, no carriage return and no byte-order mark. Its SHA-256 is `217f55b0…`. The IPFS
address `bafkreibbp5k3bujlxxsx3jlur2uubudbozsm4v4wvwghrocis2m43wvvtu` is a raw CIDv1 whose digest,
decoded, is the same SHA-256.

`.gitattributes` gives `*.json` `text eol=lf`. A file without carriage returns passes that filter
unchanged. After the commit, `git ls-files --eol` gives `i/lf w/lf attr/text eol=lf`,
`git rev-parse HEAD:<path>` gives blob `5dfb18e7…`, and the stored blob's SHA-256 is `217f55b0…`.
The records that cite the receipt are unchanged.

What stays open: the receipt binds an earlier review receipt and review text,
`notes/wip/2026-09-13-salgado-review-receipt.json` and
`notes/wip/2026-09-13-salgado-independent-review.md`, and a 70-file inventory, all at commit
`4939941ae69d5edf0eec86712186add1666ab410`. Neither file is on `main`, and that commit is not an
ancestor of `main`. The receipt's own hash now checks; the files it names cannot yet be checked from
this repository. The receipt gives its reviewer kind as `independent_ai_agent`, appointed by the user; that is the
subject of point 5.3, not changed here.

## 5.7 (first item) The Permanent Pepe card's mint price is a decimal string

The claim holds. Before the change, `rules.acquisition.funding_card.mint_price_eth` in
`records/programs/6529NM-AP-02/program.json` was the JSON number `0.06529`: the only floating-point
number in the payloads of the 2,697 envelope records under `records/` and `media/`. The accession
standard gives payment amounts as decimal strings, and the same record gives `amount_eth` and
`budget_eth` as strings. The field is now `"0.06529"`; a scan after the change finds no
floating-point number in any payload.

The record is constructed and pending review, so it is resealed in place, as the release 4
corrections did for unreviewed records ([note](2026-12-03-release-4-record-corrections.md)). Its
`record_version` stays `1.0.0`. It has no `record_control` block: it is an envelope record, and the
`record_control.revision` of the older program form (`6529NM-AP-01`) does not apply.

| Field | Before | After |
|---|---|---|
| `payload.payload_sha256` | `sha256:00e01ec736ba8f589c60598c5f0521f5563c57e7d6635dc27f8d6136a248bb74` | `sha256:ce409d22eeb2127285143d808a2e34d2cb7abd12bb621aa4f96653b1cc3b06a4` |
| `envelope.contentHash.digest` | `0x37d96c0926555b350dbf2eb73bc0fb5e862cbabaa0577713eaac93f39b42ecca` | `0x487d2f58e659d2ad01d4541f22316f536d3ca77284a2ab6bb35b2f0e791f6aca` |

`payload_sha256` is the SHA-256 of the canonical JSON (`scripts/canonical.py`) of the payload
without that field, the omitted-field rule of `scripts/validate.py`. `contentHash.digest` is the
Keccak-256 (`validate.keccak256`) of the canonical payload. The repository has no general reseal
tool: each builder seals its own records, and no builder writes this record. A short script applied
the same two rules. It wrote the file as `json.dumps(indent=2, ensure_ascii=False)` with a final
newline, as the file was written before.

The envelope form of `schemas/accession-program.schema.json` places no constraint on `rules`, so a
string is accepted. `git grep mint_price_eth` finds this record and
`evidence/permanent-pepe-program/summary.json`, and no script or test. The evidence summary keeps
its number: the record cites it by SHA-256 (`71e8c0ec…`) as the retained reading of 29 November
2026, and it is not an envelope payload. Only the release manifest embeds the record's hash; it is
regenerated.

## 5.7 (second item) The two .006 amendments: no change

The claim holds as stated: `signed-statement-amendment-2026-11-29.json`
(`6529NM.2026.006.STMT-AMD-01`) and `signed-statement-amendment-2026-12-05.json`
(`6529NM.2026.006.STMT-AMD-02`) have the same envelope `subjectId`,
`0xf2d0a157c8e468f3babce8609187bd53c94e349dee3f4129c494f8369bbbfb62`, and both give
`record_version` `1.0.0`. It is the only shared `subjectId` among the 2,697 envelope records.

Neither proposed fix follows from the repository's rules, so the records are unchanged:

- **The shared subject is what the rules require.** The subject is
  `keccak256("6529networkmuseum.subject.<record-type-lower>.v1:<subject_id>")`
  ([control plane](../../docs/control-plane.md)). `schemas/signed-statement-amendment.schema.json`
  allows only a lot ID (`^6529NM\.\d{4}\.\d{3}$`) as `subject_id`, and
  `validate_signed_statement_amendment` in `scripts/validate.py` fails a record whose `subject_id`
  is not its `accession_lot_id`. The title-binding and field-correction amendments have the same
  rule. So every signed-statement amendment of one lot has the lot's subject. A distinct subject for
  the second amendment would fail the schema and the validator; it needs a rule change to all three
  amendment types, their schemas, the validator, the accession standard and the tests.
- **The second amendment is not a version of the first.** In this repository `record_version` counts
  revisions of one record. The .001 title-binding amendment went from `1.0.0` to `1.1.0` when it was
  revised in place, and amended artist records go to `1.1.0`. `STMT-AMD-02` revises nothing in
  `STMT-AMD-01`. Each supersedes `6529NM.2026.006.AQA-01` (the schema allows only an `AQA-NN` record
  in `supersedes`), each replaces a different statement of it (`/funding_basis/statement` and
  `/executing_agent/statement`), and both stand. `STMT-AMD-02` already lists `STMT-AMD-01` in
  `references`. Giving it `1.1.0` would say that it revises the gift statement, and a reader that
  takes the latest record for a record type and subject as current
  ([on-chain design](../../docs/onchain-design.md)) would drop MadaCollects's statement of gift.

Both fixes also change a published record: either one changes the payload and its content hash, so
the registry would need a new version of that record. The registry gives the records the
publisher's own subject IDs, which no repository file lists, so neither repository fix changes a
published subject.

A rule decision would settle it. Either every lot amendment type takes its own record ID as
subject, or the accession standard says that one lot's amendments of one type share the lot's
subject and are ordered by `effective_at`.

## 5.7 (third item) The development requirements are a hash-pinned lock

The claim held: `requirements-dev.txt` pinned four packages by version, with no hashes and no pins
for their dependencies.

- `requirements-dev.in` keeps the four top-level pins, unchanged: `jsonschema==4.25.1`,
  `Pillow==12.3.0`, `pycryptodome==3.23.0`, `rfc8785==0.1.4`.
- `requirements-dev.txt` is generated with `uv pip compile requirements-dev.in --python-platform
  x86_64-unknown-linux-gnu --python-version 3.12 --generate-hashes --no-header -o
  requirements-dev.txt` (uv 0.11.19), under a header that gives the command. It pins nine packages;
  the dependencies are `attrs==26.1.0`, `jsonschema-specifications==2025.9.1`,
  `referencing==0.37.0`, `rpds-py==2026.9.1` and `typing-extensions==4.16.0`.
- Each package lists the hash of every file PyPI lists for its version, 268 hashes in all: 87 for
  Pillow, 41 for pycryptodome and 128 for rpds-py. A comparison with PyPI's JSON listing for each
  version found no file missing.
- `--python-platform x86_64-pc-windows-msvc` gives a byte-identical file, and pip-tools 7.6.0
  (`pip-compile --generate-hashes` on Python 3.12.10, Windows) gives the same versions and the
  same hash sets.
- The four `pip install` steps in `.github/workflows/museum-validation.yml` add `--require-hashes`.
  `README.md`, `CONTRIBUTING.md` and `docs/control-plane.md` keep `python -m pip install -r
  requirements-dev.txt`: pip turns on hash checking when a requirement carries a hash.
- A fresh venv on `D:` (Python 3.12.10, Windows) installed the lock with `--require-hashes`, and
  the checks below ran in it. For Linux, `pip download --require-hashes --only-binary=:all:` for
  CPython 3.12 on `manylinux` x86_64 tags up to glibc 2.39 (Ubuntu 24.04) found a wheel for every
  package: Pillow `manylinux_2_27`/`manylinux_2_28`, pycryptodome `abi3` `manylinux2014`, and
  rpds-py `manylinux2014`. The CI runners themselves were not run before the pull request.
- `requirements-dev.in` is outside the release manifest's closed list of root control files, which
  names `requirements-dev.txt`. The list is unchanged.

## Checks

Run on the branch with the venv above, `TMP` and `TEMP` on `D:`:
`scripts/bootstrap_validate.py`, `scripts/validate_full_with_casey.py`,
`scripts/generate_manifest.py` then `--check`, the `--check` runs of
`generate_public_publication_inventory.py`, `generate_public_publication_bundle.py`,
`migrate_public_entities.py --check-existing-review-state`,
`build_chromie_squiggle_6529_accession.py`, `generate_chromie_squiggle_6529_media.py`,
`finalize_max_pain_accession.py` and `generate_program_media.py`, `scripts/check_fetch_guard.py`,
and `python -m unittest discover -s tests` with `STREAM_SOURCE_UNAVAILABLE=1`. The pull request
gives each result.
