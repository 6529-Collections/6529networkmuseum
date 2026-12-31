# The Museum's public record

The Museum's records are public: anyone can read them in the Museum's GitHub
repository and propose a correction.

The Museum's public-safe collection records, accession documents, research,
policies, and curatorial texts are maintained in the public
[`6529-Collections/6529networkmuseum`](https://github.com/6529-Collections/6529networkmuseum)
repository. Anyone can read the sources and revision history, make a copy, or
propose a correction, new evidence, a stronger interpretation, improved
accessibility, or better technical and preservation documentation through a
pull request.

Public access has a defined boundary. Restricted donor, legal,
custody-security, and personal information remains outside the repository,
public content-addressed storage, and public contract state. The
[contribution guide](../CONTRIBUTING.md) and [rights map](../RIGHTS.md) set out
what may be submitted and reused.

## Revision as a public act

Every pull request proposes a revision. Accepted changes retain their source,
discussion, authorship, and place in the published sequence after editorial
and evidence review, deterministic validation, and maintainer approval.

Contributors can improve many kinds of Museum work:

- a date, title, or chain fact;
- an artist or project source;
- provenance, title, rights, condition, or preservation evidence;
- an object description or curatorial argument;
- an accessibility description or reading structure;
- a schema, validator, or reproducible research method.

The contribution guide explains how to
[propose an improvement](../CONTRIBUTING.md). A correction identifies the
record it supersedes and carries that record's history forward.

## Catalogue, permanent record, and public encounter

The Museum currently presents its work through three layers.

### Published catalogue

The repository carries the Museum's public working catalogue and revision
history. Readers can inspect its sources, follow its revisions, and propose
amendments through reviewed pull requests. Cryptographic commitments fix each
edition and bind it to the complete governed inventory from which it was
published.

### Permanent record

The Museum publishes its record to
[6529 Provenance](https://github.com/6529-Collections/6529-provenance), a
`ProvenanceRegistry` contract on Ethereum mainnet, at
[`0x03412407fB9B9c38fFBA1046712a6d8cd9D52707`](https://eth.blockscout.com/address/0x03412407fB9B9c38fFBA1046712a6d8cd9D52707).
The published records and the files listed in the release index are stored on
IPFS, and the registry holds each record's digest, schema, IPFS address,
authority, effective time, and append-only lineage.

Release 1 was sealed on 11 December 2026 with 3,676 records and 6,805 indexed
files. A record that changes is published as a new version of the same subject
without erasing earlier versions. 6529 Provenance superseded the August 2026
plan for a contract of the Museum's own.

### Public encounter

The website presents the art and its scholarship. It is designed for close
looking, reading, accessibility, and discovery. The published catalogue
supplies the authority behind each page.

The site draws its records from the registry and verifies each record against
its hash before displaying it. Exhibitions and software may change; accession,
provenance, and publication histories will remain continuous.

## Continuity

The catalogue, permanent record, and website keep the collection available for
study as people and interfaces change.

Explore the
[public record](https://github.com/6529-Collections/6529networkmuseum), read
[how contributions work](../CONTRIBUTING.md), or follow the
[on-chain transition](onchain-transition.md).
