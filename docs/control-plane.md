# Documentation-as-code control plane

Status: working implementation standard for the public Museum repository. It
does not promote any WIP proposal, custody fact, accession, or governance
status into an adopted record.

## What is enforced

The repository currently has two compatible validation layers. The foundation
registers in `records/` use local schemas plus a `record_control` block;
`scripts/bootstrap_validate.py` uses the pinned Draft 2020-12 validator,
including `allOf`/`anyOf` composition, and validates every routed record,
including foundation records. It remains authoritative for source-derived
governance checks, raw evidence manifests, local links, public safety, and
constructor/reviewer payload hashes. New Stream-envelope records use the same
schema catalog and semantic checks in `scripts/validate.py`. A record under
`records/` without the Museum envelope names its schema in `$schema`. Both
scripts accept only the schemas listed in `scripts/local_record_schemas.py`. If
its `record_type` is in the controlled vocabulary, `scripts/validate.py` also
requires the schema given there. The required
GitHub job `Museum validation` runs both layers.

The complete control plane is deliberately split between JSON Schema and
semantic checks. Schemas handle types, required fields, patterns, controlled
values, and closed nested objects. `scripts/validate.py` handles the checks
that need the whole repository or need to compare values:

- the off-chain file carries the Museum envelope under `envelope`; the
  executable Stream adapter converts its readable record type, hash
  references, URI, schema and subject identifiers, signature convention, and
  effective time into the exact eight-field `CollectionRecord` ABI shape;
- `payload.schema_id`, `envelope.schemaId`, and the pinned vocabulary agree;
- `envelope.contentHash` is Keccak-256 over the payload's canonical JSON;
- the subject is `keccak256("6529networkmuseum.subject.<record-type-lower>.v1:<subject_id>")`;
- envelope `effectiveAt` matches the payload's UTC timestamp;
- every stable cross-reference resolves to another record in the same public
  register, and `supersedes` preserves same-type append-only lineage without
  self-reference;
- `ACCESSION` carries distinct receipt, acceptance, acquisition, title-passage,
  custody-receipt, and accession events in order, each with its own date,
  authority, and evidence; title passage binds an off-chain instrument and
  custody receipt records its custody path;
- `RIGHTS_STATEMENT` and `CONDITION_REPORT` carry their own dated,
  authority-bound evidence events;
- `GIFT_ACCEPTANCE_AUTHORIZATION` records a formally effective gift decision
  and its authority-evidence limitations without substituting for a pending
  Stream `ACCESSION` completion certificate; its constructed/review-pending
  state is documentation QA, not a reversal of the stated decision;
- `ACQUISITION_AUTHORIZATION` records a formally accepted purchase: the
  governing Wave decision, the executing agent, the seller by role, the
  consideration and payment transaction, the funding basis, and the custody
  receipts. The seller's address is recorded only in the accession lot's
  provenance schedule, which must record the purchase and the Museum receipt.
  Payment and Museum receipt must be separate transactions running
  seller to agent and agent to Museum, the native payment value must equal the
  recorded amount, the basis must include an adopted `WINNER` decision, and
  the credit line may not describe a gift; an `ACCESSION` purchase title
  declaration is valid only for a purchase;
- object workflow history starts at `offered`, follows only the controlled
  transitions, never regresses or repeats a state, and agrees with
  `current_state`;
- accession completion requires verified custody, an executed `TITLE_BINDING`,
  an explicit rights status (`granted`, `denied`, or `not_applicable` are all
  decisions; this gate does not grant rights), condition assessment,
  preservation evidence, and a distinct reviewer;
- the Casey post-accession diligence record must independently pass review,
  bind the complete twenty-two-file evidence package, reproduce all seven
  finalized-state owners and token-level approvals, retain a stable finalized
  block boundary and ENS resolution, and preserve the OFAC positive control,
  eight exact-address no-match observations, and their express limitations;
- a `WINNER` governance observation is adopted, while a `PARTICIPATORY`
  observation cannot be marked adopted;
- constructor and reviewer IDs differ;
- public records contain no restricted field names, credentials, private keys,
  private filesystem paths, or local/private-network URLs; endpoint policy is
  fail-closed for fetches through `scripts/safe_fetch.py`, requiring HTTPS,
  IDNA-first ASCII canonical host syntax, globally routable A/AAAA answers, a
  deterministically selected pinned IP, original-host TLS/SNI and canonical
  Host, peer-IP equality, bounded manual redirects with a fresh resolution at
  every hop, connect/read deadlines, GET/HEAD requests plus bounded JSON POST
  requests with a closed `Accept`/`Content-Type`/`User-Agent` header allowlist,
  a 1 MiB request-body limit, and strict
  Content-Length/Transfer-Encoding/content-encoding framing;
- `scripts/check_fetch_guard.py` rejects direct `requests`, `httpx`, `aiohttp`,
  URL-opener, HTTP-client, raw-socket, dynamic-import, and command-line fetch
  code outside that approved module, including in tests. The fetch primitive
  emits a structured observation containing the canonical URL, resolver
  profile/revision, address set and hash, selected and peer IPs, redirect
  chain, time, status, media type, actual byte length/hash, and relevant
  response headers.
- `scripts/generate_program_media.py --check` verifies that the Keys and Gates
  media manifest joins exactly to all sixteen selected outcomes, that every
  declared WebP exists with the committed raw-byte hash, size, geometry, and
  sRGB profile, and that no undeclared derivative is present.
- `scripts/migrate_public_entities.py --check --check-existing-review-state`
  verifies the deterministic projection using the earlier graph's consistent
  review binding and the separate pending Salgado addition. This replay does not grant
  approval; publication activation separately verifies the exact candidate-A
  parent, reviewer binding, and review-only A-to-B delta. The command verifies
  the Stream-shaped public projection: 707 `PUBLIC_ENTITY` records, 1371 closed
  `PUBLIC_RELATION` records, and one append-only `WAVE_STATUS_OBSERVATION`
  (2079 generated records in total). Thirteen retired relation assertions
  keep append-only identity tombstones, and their identifiers cannot be
  reused. Six are withdrawn draft assertions. The other seven named Foundation
  as a role-player in works it only issued; they were retired on
  3 December 2026 with their prior payload hashes.
  The graph gate covers 95 Artist entities, 12 Organization entities, 74
  Project/Series entities, 197 acquisition-independent Work entities, two
  Acquisition Programs, exact slug/route families, typed Artist
  creator relations, 181 permanent Collection memberships across the Casey,
  Magnum, Vera Molnár and Salgado accessions and the review-pending MAX PAIN,
  Chromie Squiggle #6529 and Assembly Collection accessions, and 16 Keys and
  Gates selections outside the Collection.
  The Salgado addition and the two membership projections it amends are
  pending review, as are the MAX PAIN and Chromie Squiggle #6529 additions and
  the artist records amended with public-collection holdings.
  The records of The Assembly Collection (accession `6529NM.2026.007`) come
  from the modules listed in `ASSEMBLY_MODULES`, in build order: artist
  authorities, Works, display media, then series, platforms and the Curated
  Acquisition. They are independently constructed additions: they stay
  review-pending until their own exact-candidate review (for the fourteen
  records of artist batch B05, `--reviewed --review-assembly-b05`), and the
  replay sets aside every constructor in `assembly_constructor_ids()` and keeps
  the earlier graph's review binding unchanged.
- `tests/test_public_entity_layer.py` verifies every Work/media join against its
  governed presentation state: all 7 Casey Works have an official visual still
  and sandboxed live generator, while the 16 Keys and Gates derivatives and
  five accessioned Magnum photographs retain their distinct rights, source,
  accessibility, fixity, and affordance controls. It fails
  closed on cross-work media reuse, rights/affordance expansion, generic image
  URLs, collection membership without accession, proposal-as-method,
  route/profile mismatches, and nonexistent evidence paths.
- The Magnum lifecycle is append-only. The original `PARTICIPATORY` proposal
  and signed `WINNER` selection remain historical observations. Formal
  acceptance, five verified transfers, and accession `6529NM.2026.002` then
  advance `6529NM-CA-2026-003` and Works `6529NM-W-0024` through `0028` into
  the permanent Collection. Mint, title, custody, rights, technical condition,
  preservation, and display remain independently evidenced facts.

The bootstrap layer additionally verifies that governance decisions reproduce
the source snapshot, `WINNER`/`PARTICIPATORY` effects are not reclassified,
approved collections reference adopted decisions, evidence manifest paths,
media types, sizes, and raw-byte hashes match, and every reviewed
`record_control.payload_sha256` matches its record payload. Manifest-authorized
raw binary evidence is checked before UTF-8 public-safety scanning and is
limited in this profile to two explicitly declared, structurally parsed image
types. A PNG must have a valid signature, IHDR/IEND, chunk bounds and CRCs,
and no trailing bytes. A GIF (`image/gif`, GIF87a or GIF89a) must pass the
strict walk in `scripts/gif_structure.py`: the logical screen descriptor,
color tables, every extension and image block, and every data sub-block
length are bounds-checked; only Graphic Control, Comment, Plain Text, and the
admitted application extensions (`NETSCAPE2.0`, `ANIMEXTS1.0`, and
`XMP DataXMP`) are accepted, with GIF89a extensions rejected in a GIF87a
file, at most one Graphic Control Extension per rendering block, and frames
inside the logical screen; and the trailer byte `0x3B` must be the final byte.
The walk never decompresses or renders image data. Both types receive the
same known credential-pattern gate across raw bytes, ASCII/UTF-8,
and UTF-16LE/BE spans, including cloud-key/token, path, DSA/PGP/generic PEM,
and private-key shapes; this detects known shapes, not arbitrary
steganography. Every unmanifested evidence file must also use a recognized
textual suffix and pass raw executable/polyglot signature checks before UTF-8
decoding; non-text evidence therefore requires an approved raw-byte manifest
entry. Undeclared undecodable bytes and unapproved media types fail closed.
Markdown templates and explanatory prose never satisfy these executable event
or completion gates.

The repository may contain no canonical records while the record register is
being established. In that case the validator still compiles every schema and
validates the vocabulary catalog. Test fixtures exercise the full relationship
and completion path without making claims about the live Museum collection.

## Record layout

Each record is a JSON object with exactly three top-level properties:

```json
{
  "$schema": "https://6529networkmuseum.org/schemas/record-envelope-v1.json",
  "envelope": {
    "recordType": "WORK_DESCRIPTION",
    "subjectId": "0x…",
    "contentHash": {
      "algorithm": 1,
      "digest": "0x…",
      "canonicalizationId": "0x886c…9044"
    },
    "uri": "ipfs://…",
    "schemaId": "0x5bb3…6a3c",
    "signatureScheme": "0x…",
    "signatureHash": {
      "algorithm": 2,
      "digest": "0x…",
      "canonicalizationId": "0x886c…9044"
    },
    "effectiveAt": 0
  },
  "payload": {}
}
```

Shared Stream schema IDs are copied from the pinned interoperability profile in
[`docs/stream-interoperability.md`](stream-interoperability.md). Museum-native
schema IDs are Keccak-256 commitments to their exact `*_V1` literal. The
controlled-vocabulary catalog is the single machine-readable list of supported
envelope record types, their schema paths, workflow states, rights classes, evidence classes, and
hash identifiers.

## Canonicalization and manifests

The release profile is RFC 8785-compatible constrained I-JSON:

- objects sort keys by UTF-16 code units;
- strings use JSON's shortest valid escaping and UTF-8 output;
- booleans, null, arrays, finite IEEE-754 numbers, and safe integers are supported;
- non-finite values, unsafe integers, and Unicode surrogate code points are
  rejected rather than normalized differently by different runtimes;
- number serialization is delegated to the pinned RFC 8785 implementation and
  is covered by golden vectors for negative zero, exponent cutovers, precision,
  and subnormal values.

JSON entries receive a Stream-shaped Keccak/JCS `content_hash`. Museum-authored
text receives an LF-normalized SHA-256 digest, while declared WebP media receives
a raw-byte SHA-256 digest. Every entry names its byte mode. The manifest itself commits its
canonical body with both Keccak/JCS and SHA-256. Its closed directory inventory
covers `.github/`, `policies/`, `records/`, `schemas/`, `docs/`, `governance/`,
`media/`, `specs/`, `templates/`, `scripts/`, and `tests/`. It also covers the root control
files and the published Casey Reas generative-system dossier directory at
`notes/research/generative-systems/casey-reas/`. The root control files are
`.gitattributes`, `.gitignore`, `AGENTS.md`, `CONTRIBUTING.md`, `INDEX.md`,
`LICENSE`, `README.md`, `RIGHTS.md`, and `requirements-dev.txt`. Entries use sorted
repository-relative POSIX paths.
Generation fails closed if any configured root or named control file is missing,
linked, a reparse point, or not the expected regular-file/directory type.
Non-regular entries inside governed directories, including pipes, sockets, and
devices, are also rejected rather than silently omitted.

Evidence remains in separately governed raw-byte manifests so authenticated
source bytes are never silently normalized. Outside the explicitly governed
Casey Reas dossier directory, `notes/` is the indexed WIP and research notebook,
not a release authority. `release-artifacts/` is excluded to
avoid a self-referential manifest; Git internals are never inventoried.

The program-media verifier separately parses every WebP and reconciles its raw
bytes with the constructed program media manifest. Binary media is never passed
through line-ending normalization.

## Publication/catalog Git-read contract

Publication catalog construction and approval are exact-tree operations. The
full lowercase reviewed commit is the only Git source selector; the worktree
is not a substitute for that tree. The verifier must therefore:

1. index the commit's NUL-delimited `git ls-tree -r --full-tree` output once
   per commit and accept only an exact path whose mode is `100644` or `100755`
   and whose object type is `blob`;
2. derive the requested object IDs from the already-validated release manifest,
   public inventory, bundle, and review-record path sets;
3. sort and de-duplicate those IDs, read them through
   `git cat-file --batch` in deterministic batches of at most 256 objects, and
   parse each response by its declared byte length; and
4. compare the resulting bytes and LF-normalized/JSON commitments against the
   existing manifest and publication bindings. Pointer and immutable-catalog
   activation checks additionally compare the current worktree bytes directly
   with the retained commit-tree bytes.

The reader cache is scoped to a repository root and full commit ID for the
current process only, and is bounded to two commit readers: the maximum needed
for candidate/reviewed or previous/current comparisons. The catalog CLI clears
that cache in a `finally` block after every command; direct library callers
should call `clear_cached_git_tree_readers()` after a verification lifecycle.
It is an optimization boundary, not a new authority:
the commit tree, object type, object ID, raw bytes, byte mode, SHA-256, and
JSON Keccak/JCS commitment remain independently checked. Missing paths,
non-ordinary entries, missing objects, wrong or reordered object responses,
truncated bodies, malformed headers, duplicate paths, and unexpected trailing
bytes are errors. There is no per-file Git fallback, because a fallback would
reintroduce the Windows process-spawn defect and make the control-plane
performance depend on the number of publication files.

The batch size is a resource bound only. It does not change the commitment
domain or the result: two platforms reading the same full commit and the same
closed path set must produce byte-identical catalog entries and catalog
commitments.

## Local commands

From the repository root:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
python scripts/bootstrap_validate.py
python scripts/build_proposed_gift_dossiers.py --check
python scripts/check_fetch_guard.py
python scripts/generate_program_media.py --check
python scripts/validate.py
python scripts/generate_manifest.py
python scripts/generate_manifest.py --check
```

Run `python scripts/build_proposed_gift_dossiers.py` after changing a proposed
gift's Storm source parts, then run its `--check` mode. Run the release-manifest
generator after changing a policy, canonical record, schema,
governance or control-plane document, protocol specification, template,
repository control, tool, or test. Commit the resulting
`release-artifacts/latest/record-manifest.json` with the change.
The pull-request workflow runs the bootstrap validator, test suite, full
validator, and stale-manifest check on every PR with a bounded job timeout and
pinned Python dependencies. A separate deterministic matrix runs the same
portable checks on Ubuntu and Windows; it does not replace the required
`Museum validation` job.

## Adding a correction

Do not edit a published assertion in place. Add a new record with a new
`record_id`, set `supersedes` to the prior record ID, state the
`supersession_reason`, retain the prior content hash in the historical record,
and include evidence plus independent review. The validator rejects unresolved
references and cross-type supersession.
