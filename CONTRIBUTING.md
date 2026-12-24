# Contributing to the 6529 Network Museum

The 6529 Network Museum publishes its policies, collection records, accession
documents, provenance, technical research, and curatorial writing in public.
Anyone may inspect this material and propose an improvement.

Contributions range from a corrected date or stronger citation to new object
research, visual analysis, preservation evidence, or tooling.

## Contributing inference

Start with [`docs/accession-standard.md`](docs/accession-standard.md).

### Check one public record against its sources

Choose one public object record and one claim, such as a date, edition size or credit.
Ask an agent to map each occurrence of the claim to a public source. Open the sources
yourself. Cite the page, section or catalog entry that supports the proposed reading.

For a collection study, divide the records among contributors and use the same evidence
table. Separate what the source states from your interpretation. Flag conflicting
accounts and missing evidence. Keep restricted records and unpublished correspondence
out of prompts and public reports. Preserve attribution and the rights information for
each source.

You can give an AI agent this starting prompt.

> Check whether a reader can trace a published fact to its source. Identify the relevant
> source and one counterexample to try. Give me a plan, the expected result and what
> remains unverified. Use only public material. Do not post, push or take any live
> action.

Check each suggestion yourself. Share one reproducible example with the revision you
checked and what you ruled out. Combine duplicate findings before submitting a report.
Use [SECURITY.md](SECURITY.md) for sensitive reports.

## Ways to contribute

We welcome pull requests that provide:

- factual corrections supported by reliable evidence;
- primary sources or stronger scholarly references;
- artist, project, collection, gift, and object-level research;
- careful curatorial interpretation and visual analysis;
- provenance, rights, title, custody, condition, technical, or preservation
  research;
- clearer accessibility descriptions, captions, and reading structure;
- reproducible data, validation, and conservation tooling;
- corrections to broken links, formatting, or public documentation.

If you are unsure where a contribution belongs,
[open a GitHub issue](https://github.com/6529-Collections/6529networkmuseum/issues/new/choose)
describing what you found and the evidence available. A maintainer can help
identify the right record.

## Reporting a problem

Report a wrong fact or a missing source with the Correction form, and a
broken page or script with the Bug report form, on the
[new issue page](https://github.com/6529-Collections/6529networkmuseum/issues/new/choose).

- Search the open and closed issues first. If the problem is already
  there, add a thumbs-up, or a comment with evidence the issue lacks.
- Report one problem per issue.
- Report only what you have checked yourself. A report written with an
  AI tool is welcome when you have checked every fact and link in it.
  Do not file unverified findings from an AI or automated review, alone
  or in bulk.
- Do not post keys, tokens, seed phrases, private messages or other
  people's personal data.
- Report restricted material published by mistake, or a security
  problem, privately, as [SECURITY.md](SECURITY.md) describes, never in
  an issue or a wave.
- Without a GitHub account, post in the
  [6529 Tech Feedback wave](https://6529.io/waves/e933d8d6-0c78-4e8f-aa12-f67d8c11b4dc)
  on 6529.io.

## Pull requests preserve attribution

Anyone may fork the repository, propose a change, and participate in its visible
revision history. Evidence review, repository validation, and maintainer
approval determine which proposals enter the Museum's published record.

Every accepted contribution remains attributable through its commit and
pull-request history. A material change to scholarship or evidence also names
the contributor in the relevant record or cites the pull request. Pseudonymous
credit is welcome.

## Choose the right kind of change

### Correcting a published fact

A correction preserves the published assertion's lineage. It names the current
statement, proposed replacement, reason for the change, supporting evidence,
and whether an append-only amendment or `supersedes` record is required.

Conflicting sources can coexist with attribution until review determines which
statement, if any, should supersede another.

### Improving scholarship

Curatorial writing makes a specific, supportable argument about the art.
Distinguish documented fact, artist or platform statements, technical
observation, and Museum interpretation. Cite sources close to the claims they
support. Exclude market framing, unsupported importance claims, and
marketplace rarity scores.

### Adding chain or technical evidence

Use CAIP-19-shaped citations for on-chain objects. Record the chain, contract,
token, transaction, block, observation time, method, and finality assumptions.
Preserve title, custody, copyright, and preservation rights as separate facts.
Accession requires its own reviewed record; wallet custody, transfers,
airdrops, and Wave `WINNER` labels establish other facts. The Museum displays
every work it holds ([rights map](RIGHTS.md#display-of-the-collection)).

### Improving accessibility

Describe what a visitor needs to perceive or operate. Alt text should identify
the visual structure that matters; longer descriptions can explain behavior,
motion, interaction, or variation. Base every sensory detail on direct
observation.

## Repository map

- `policies/` — founding and adopted policy sources;
- `records/governance/` — proposals and decisions;
- `records/collections/` — approved donation collections;
- `records/programs/` — accession programs and outcomes;
- `records/accessions/` — accession lots, objects, rights, technical records,
  evidence bindings, and public scholarship;
- `docs/` — Museum standards and migration design;
- `schemas/`, `scripts/`, and `tests/` — the documentation-as-code control
  plane;
- `INDEX.md` — the complete human-readable repository index.

Read `README.md`, `INDEX.md`, `docs/record-model.md`,
`docs/accession-standard.md`, and `docs/stream-interoperability.md` before
changing governed records.

## Make a pull request

A pull request starts with a focused branch and the smallest coherent set of
records and documentation. Include sources, observation dates, and evidence
classes where the record model requires them; use live API status and
observation time for governance claims; update `INDEX.md` when adding a
canonical document or durable research note; run the validation commands; then
explain the issue, proposed change, evidence, and remaining uncertainty.

The canonical repository is
[`6529-Collections/6529networkmuseum`](https://github.com/6529-Collections/6529networkmuseum).

## Validate locally

Use CPython 3.12.10, the version CI pins, and install the pinned development
requirements. The checks need Python 3.12 or newer:
`tests/rarity/test_nextgen_compat.py` expects the compensated float summation
that `sum` uses from Python 3.12 on.
`scripts/verify_casey_snapshot_package.py` stops unless the interpreter is
exactly CPython 3.12.10, because the descriptor bytes and result hashes it
recomputes were recorded under that version.

One unit test,
`test_exact_pinned_stream_v2_source_and_authorization_caveat` in
`tests/test_stream_adapter_and_publication_catalog.py`, reads a pinned commit
of 6529Stream, a private repository, from a clone at `STREAM_SOURCE_ROOT`
(default: a folder named `6529Stream` beside this repository's folder).
Without that clone the test errors. If you
cannot read 6529Stream, set `STREAM_SOURCE_UNAVAILABLE=1` before running the
unit tests, as CI does when it has no read credential, and the test is
skipped:

```powershell
$env:STREAM_SOURCE_UNAVAILABLE = "1"
```

In a POSIX shell, run `export STREAM_SOURCE_UNAVAILABLE=1` instead. Then run
the checks:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python scripts/bootstrap_validate.py
python scripts/check_fetch_guard.py
python scripts/verify_casey_snapshot_package.py
python scripts/migrate_public_entities.py --check
python scripts/validate.py
python scripts/build_casey_diligence_manifest.py --check
python scripts/generate_institutional_source_inventory.py --check
python scripts/generate_manifest.py --check
```

If your change intentionally alters the governed release inventory, regenerate
the release manifest with `python scripts/generate_manifest.py`, inspect the
diff, and rerun the manifest check.

Contributors who cannot run the validation suite locally may open a pull
request and identify the omitted checks. CI will report the results, and
maintainers can help with schema and manifest mechanics.

All pull requests run the same strict Museum validation and deterministic
Ubuntu/Windows suites. Review bots may add security, privacy/evidence, media,
deployment, or general feedback according to the changed files.

## Public and restricted material

This is a public repository. Never submit private donor contact information,
non-public legal instruments, tax or appraisal material, Safe internals,
signer or hardware-wallet details, private storage locations, credentials,
private keys, seed phrases, or non-public signing payloads.

Public records may refer to a restricted instrument by a content hash and a
non-sensitive custodian reference. The restricted material remains outside the
public record.

## Rights and attribution

Only contribute text, data, or media that you have the right to submit. State
the source and applicable license. Token ownership and copyright are separate;
record the reproduction rights supplied by the applicable license or grant.

By submitting a pull request, you confirm that you have the right to contribute
the material and agree that an accepted contribution may be published,
preserved, mirrored to content-addressed storage, and represented by on-chain
commitments under the terms stated in [`RIGHTS.md`](RIGHTS.md). Artworks and
third-party source material remain subject to their own stated rights.

## Where the record is published

Museum records are written and reviewed here, on GitHub. The Museum publishes
them to [6529 Provenance](https://github.com/6529-Collections/6529-provenance),
a `ProvenanceRegistry` contract on Ethereum mainnet, at
`0x03412407fB9B9c38fFBA1046712a6d8cd9D52707`. Each release names the Museum
commit it was built from. The records are stored on IPFS, and the registry
holds each record's digest and IPFS address. A record that changes is
published as a new version of the same subject
([record versions](docs/catalogue-model.md#record-versions)).

Git commits and pull-request discussions stay in this repository as the record
of how each published record was made.
