# Release 4 record corrections (3 December 2026)

Four problems found in the records that release 3 published to the Sepolia
registry, and what this change does about each. Base: `main` at `2e02ba92`.

## 1. Foundation named as a role-player in seven works it only issued

`6529NM-REL-2937` to `6529NM-REL-2943` were `AGENT_PLAYS_ROLE` relations, role
`platform`, from Foundation (`6529NM-ORG-0123`) to `W-0110`, `W-0111`, `W-0116`,
`W-0118`, `W-0121`, `W-0122` and `W-0123`. An exporter reads a role on a Work as
a share in making it, so LIDO and Linked Art showed Foundation as a second maker.

Every other work a platform issued is modelled without such a relation. A
platform publishes the series the work belongs to
(`ORGANIZATION_PUBLISHES_PROJECT`, role `publisher`). A work issued outside a
series names its platform in its mint fact, as *MAX PAIN* #4188/7394 names
Nifty Gateway. The seven Works already name Foundation in their medium and mint
fact. `W-0122` belongs to *Imagine The Earth Is Your Lover*, which The One
Minutes originated; Foundation did not publish that series.

The seven relations are retired in
[`schemas/public-relation-identity-inventory.json`](../../schemas/public-relation-identity-inventory.json)
(version 1.7.0) with `retired_at` 2026-12-03T23:00:00Z, `superseded_by: null`,
and two new optional tombstone fields that keep the retired record's hashes:
`prior_payload_sha256` and `prior_content_keccak256`. Their record files are
removed from `records/relations/`. The relation plan in
`scripts/assembly_curatorial_007.py` keeps their places, so no later relation
ID moves, and skips every ID the inventory retires. Foundation's entity record
is unchanged: it still cites the seven object records.

## 2. Lot .001: a body hash in a field named `sha256`

Ten objects in `6529NM.2026.001` (three) and `6529NM.2026.001.01` to `.07` (one
each) name `release-artifacts/latest/record-manifest.json` at commit
`bf70ba3fd888d2d1b8add90fe56e913102f8aa68` and give `sha256`
`d05f75c6…12470e`. That is the manifest's own `manifest_sha256`: the SHA-256 of
its RFC 8785 body without `manifest_commitment` and `manifest_sha256`. The
file's 33,119 bytes hash to `b7ec8378e6d43c3838011a1e3092f566584750ca719912ccc8b2ec70bbc4987e`,
which is the hash in its address
`ipfs://bafkreifx5sbxrzwuhq4dqai2dyyjf5lglbdvbstrtejmzsfs5rylxreypy`.
Recomputed on 3 December from `git show` and from `media.6529.io` (22:58:44Z).

The records are reviewed, and the Casey validator binds their wording, so they
are not rewritten. A new append-only record type, `FIELD_CORRECTION_AMENDMENT`
([schema](../../schemas/field-correction-amendment.schema.json), schema ID
`0xc45bcf88…57a9ab`), records the correction as
`6529NM.2026.001.FIELD-AMD-01`
([record](../../records/accessions/6529NM.2026.001/field-correction-amendment-2026-12-03.json)).
It supersedes the accession statement and lists, for each of the ten objects,
the recorded `sha256` and the current values `sha256` (file bytes) and
`manifest_sha256` (body hash). `scripts/validate.py` checks the quotes and
completeness; `scripts/validate_casey_dossier.py` recomputes the size, the two
hashes and the CID from the file at its commit. The rule is in the
[accession standard](../../docs/accession-standard.md#fields-corrected-after-accession).

## 3. Rights URIs for the IIIF manifests

The rights registry is the field the record model gives an external rights
term: an object assignment ties a rights record to an expression whose
`canonical_uri` is the term's URI
([stream interoperability](../../docs/stream-interoperability.md#external-rights-vocabulary)).
The registry assigned only the seven Casey objects. It now assigns all 181
rights records:

| Expression | URI | Records |
| --- | --- | ---: |
| `rightsstatements-inc` | `http://rightsstatements.org/vocab/InC/1.0/` | 171 (.002 ×5, .005 ×6, .007 ×160) |
| `cc-by-nc-4.0` | `https://creativecommons.org/licenses/by-nc/4.0/` | 8 (.001 ×7, .003) |
| `cc0-1.0` | `https://creativecommons.org/publicdomain/zero/1.0/` | 1 (.004, *MAX PAIN*) |
| `custom-license` | none | 1 (.006, Chromie Squiggles NFT License) |

The twelve RightsStatements.org URIs in the registry were `https://`; they now
use `http://`, the form RightsStatements.org defines and IIIF and the profile's
vocabulary policy take. Registry version 1.2.0. The validator requires the
http form, one assignment per rights record, and agreement with the record: a
Creative Commons assignment needs the license named in the record, and In
Copyright needs a record with no public license and no derivative grant.

Profile V1.2 allows `PRV_RIGHTS.body.licence` (`name`, `uri`) on any kind, and
the Museum's vocabulary policy lists `http://rightsstatements.org/vocab/` as a
licence prefix, so a `copyright_status` record can carry the URI there.

Why *MAX PAIN*'s CC0 never reached its manifest: release 3's
`6529NM.2026.004.RIGHTS.01` already carries the CC0 URI, but it is `about` the
object `6529NM.2026.004.01`. The toolkit's IIIF export reads only rights whose
`about` (role `primary`) is the manifest's own subject, and all 184 manifests
are built for `digital_object` subjects (the media records). The release 3
build wrote 180 rights payloads, every rights record except
`6529NM.2026.003.RIGHTS.01`, which kept its earlier version; all 180 are about
objects, so no manifest found any. The cause is in the build and the export,
not in this repository.

## 4. W-0179 video: the token's own CID

`6529NM-MED-1160` cited the video at Nifty Gateway's CDN, the address in the
token's `animation_url`. The token metadata's own `image_hash` names the same
bytes on IPFS, `ipfs://QmS51RB8myoXbPjUfhLyXBqmitWphs3Ne6bPfQ7kNQR2No`, and
`evidence/assembly-collection-media/sources.json` already records them there
(read through Pinata on 29 November, 99,140,018 bytes, SHA-256
`51d5be1537339bfb4216365e2caeef373c6e78172308d503ec43490b777bfd63`). On
4 December, 13:09:51Z to 13:09:52Z, `https://media.6529.io/ipfs/QmS51RB8my…`
returned 99,140,018 bytes with that SHA-256, and the CIDv0 recomputed from the
bytes (256 KiB chunks, the default for `ipfs add`) is `QmS51RB8my…`.

The record now cites that CID. `scripts/generate_assembly_media.py` cites, for
a token video whose `animation_url` is on a host that can change what it
serves, the IPFS address the token metadata names for the same bytes; only
.080 has such a pair. In the lot presentation manifest the item's `url` is the
CID, `token_metadata_fields` is `["image_hash"]`, and `same_bytes_at` keeps the
CDN address. In `MED-1160`, `source_locator.uri` and `token_source_locator.uri`
are the CID, `source_observation.status` is `retrieved`, and both fixity bases
say that the CID is the token metadata's own `image_hash` and that the
`animation_url` names the same bytes at the CDN. Size and SHA-256 are
unchanged. The evidence file is unchanged. The lot's public records are
constructed and unreviewed, so they are regenerated in place, as #111 did;
`MED-1160`'s earlier payload was `sha256:e7a7f60a08b12eeefdc911279a44bdd2e5b3b312233180a78c0dd44d7c2eff5d`
(content hash `0x16644130f5059f6419a26f64a1d50ff7ab779bc0f2bdf5e898a2b77177a51796`).
No CSP change.

Before this decision, the video was downloaded from the CDN on 3 December
(same size and SHA-256) and sent to 6529's IPFS node with
`/api/v0/add?cid-version=1&raw-leaves=true&chunker=size-1048576&pin=true`. The
node answered HTTP 413; hash-only adds of 60 MB and more also get 413, and the
node refuses `block/put`, `dag/import` and `pin/add` with 403. That add would
have given `bafybeic7zeckf2zl2vfmshilkmcwkxnzyqm4xdudedub5nrhzslbysd7am`. One
1 MiB chunk, `bafkreidhmaqtavapo35phduubfvvuwqmehffg4yf5jg2z4sryeo2egppbi`, was
added and pinned during the attempt.

## 5. Keys and Gates: CC0 in effect (decided 4 December)

The program is CC0-only (`program.json` `rules.rights`), and the artist of
each of the sixteen selected photographs declared CC0 in the submission (fifteen
artists; HugoFaz made two), most on condition of
selection and purchase by the Museum. The 6529 Network selected all sixteen in
the vote that closed on 9 July 2026, and the Museum Safe paid for all sixteen
places on 16 September 2026; selection and payment met the condition of the call; the place 10 payee question has no bearing on it. CC0 1.0 dedicates
each work to the public domain.

- Sixteen new `RIGHTS_STATEMENT` records,
  `records/programs/6529NM-AP-01/rights/6529NM-AP-01.RIGHTS.001.json` to
  `.016.json`, `object_id` the Work (`6529NM-W-0008` to `0023`), each quoting
  the artist's declaration, all nine grants `granted`, effective at the payment
  transaction for the place: A (`0xf56ed6ff…`, 23:54:47 UTC) for places 1–4, 11
  and 16; B (`0x180ab94f…`, 23:57:59) for 5–9; C (`0xfee8e9c0…`, 23:59:23) for
  10 and 12–15. Place 10 uses C, which carried the 0.5 ETH the funding record
  could not tie to the artist's profile wallet.
- The rights registry assigns each of them `cc0-1.0`; the program note is
  `effective`. The registry schema and validator accept program works.
- The program record and the sixteen outcome records are reviewed and stay as
  written. `cc0-effectiveness-amendment-2026-12-04.md`
  (`6529NM-AP-01-CC0-EFFECTIVE-2026-12-04-001`) supersedes their CC0 statements,
  and those the media manifest projects from them, and quotes the earlier
  wording of each corrected page: the sixteen work pages, the institutional
  record, the rights and consent register, the program note and the program
  media delivery standard. `6529NM-CA-2026-002` is regenerated.
- The registry's CC0 URI is `https://creativecommons.org/publicdomain/zero/1.0/`,
  the form the Museum vocabulary policy of profile V1.2 requires; the IIIF
  export writes the `http://` form in manifests.
- Declarations of places 2, 10 and 11 speak of the work being "permanently
  accessioned", and place 15 of use "upon accession"; they are quoted as
  written.

## 6. The Conflict at Its Edges cover is CC0 (decided 4 December)

`6529NM-MED-0004`, the Museum's cover for the *Conflict at Its Edges* proposal,
had no rights record; its media record says `cleared`, "Source rights label:
CC0-1.0". New record `6529NM-PG-2026-001.RIGHTS.01`
(`records/proposed-gifts/6529NM-PG-2026-001/rights/`), `object_id`
`6529NM-MED-0004`, CC0 1.0, all grants `granted`, effective
`2026-08-06T13:19:28.882Z`, the drops API `created_at` of drop
`002bfa4f-8416-48bf-b35e-38f354e9a9f0` (serial 1276093), which carried the
cover in part 1. It cites the drop link, the publication package
(`wave-storm.json`, part 1 media `rights_label: CC0-1.0`), the readback
`6529NM-WAVE-PUB-OBS-2026-08-08-001` and the retained API projection. The
Wave text itself has no CC0 sentence; the label travels with the published
media in the package and the readback. The registry assigns it `cc0-1.0`.

## Open

- Operations: the 6529 IPFS node's upload limit (HTTP 413 at 60 MB and above)
  keeps large media off the node; raising it is separate work. Whether the node
  pins `QmS51RB8my…` is unknown, since `pin/ls` is refused.
- The object entry for .080 still links the video at the CDN address the token's
  `animation_url` names.
- 28 works in lot .007 (`.083`, `.084`, `.086` and the 25 Carousel Curated
  slides) have no identified photographer; they are In Copyright. In Copyright:
  Rights-holder(s) Unlocatable or Unidentifiable would need a recorded search.
- `.160` links a licence document that its rights record does not describe; the
  document was not readable from three gateways on 3 December.
- The essay *The Collection in Museum Standards* says the manifests carry
  rights statements; that holds once the build joins rights to the manifests.
- Independent review of `6529NM.2026.001.FIELD-AMD-01` and of the registry
  assignments.
