# Mainnet releases

These scripts deploy a 6529 Provenance registry, contract `v1.0.0`, on Ethereum mainnet and publish the 6529 Network
Museum catalog to it as release 1. The registry's owner is the Museum's Safe. A publisher key that the Safe
authorizes sends the deployment and every release transaction. The Safe signs one transaction: the 21 registrations
of profile V1.3 and the publisher's authorization. [Later releases](#later-releases) need no Safe transaction.

On 11 December 2026 they deployed the registry `0x03412407fB9B9c38fFBA1046712a6d8cd9D52707` and published release 1:
3,676 records in 47 publish transactions, sealed in block 26,610,016. At block 26,610,022, toolkit v0.7.3's
`verify-release.mjs --files` found all 3,676 versions matching their digest, canonical form and CID, and all 6,805
files of the file index matching their size, SHA-256 and CID. Each step had run first on a local Anvil fork of
mainnet, as [the rehearsal](#rehearsal) records.

## What the owner does

1. Creates the publisher key as an encrypted keystore: `cast wallet new <folder> museum-publisher`. Foundry asks
   for a password and prints the key's address and the keystore's path. The key never leaves that file.
2. Gives the address to whoever runs `prepare_mainnet.py`, and sends the key the ETH that `preflight` names.
3. Runs `python publish_mainnet.py --config mainnet.json run --keystore <path>` and types the password once.
4. When the script prints `NOW SIGN THE SAFE TRANSACTION`, drops `safe-tx-builder.json` into Safe{Wallet}'s
   Transaction Builder, checks the Safe transaction hash against the one that line prints for the Safe's nonce at
   that moment, signs and executes it. The script sees it on the chain and carries on alone to the seal.

The scripts never read the password from a file, an argument or the environment, and never print, log or store the
key. Only `--password-stdin` reads it from standard input, and the script refuses that flag on any node but Anvil.
Where the prompt cannot hide what is typed, as without a terminal, `run` stops before it reads the password.

## On the deploy day

Whoever runs `prepare_mainnet.py` works from one checkout of these tools with no changes, and in this order:

1. runs the tests ([Tests](#tests)) on that checkout, and goes on only if they pass;
2. runs `python prepare_mainnet.py --config mainnet.json`, which builds for the day and writes `prepare.json`;
3. pins the registry declaration's payload and the manifest ([Pins](#pins));
4. runs `python publish_mainnet.py --config mainnet.json preflight`, and hands over to the owner's step 3.

## The scripts

| Script | What it does | Sends |
| --- | --- | --- |
| `prepare_mainnet.py` | Checks the provenance tag, the code hashes, the toolkit pin and the owner Safe. Runs the two below, checks what release 1 writes itself, reports on the files under its root, and writes `safe-tx-builder.json`, `published-scan.json` and `prepare.json` | nothing |
| `build_mainnet.py` | Release 1's payloads: every subject the Sepolia registry holds, at its current version, as version 1 under profile V1.3 | nothing |
| `plan_mainnet.py` | The manifest with its token map, the release header, and the publish batches | nothing |
| `publish_mainnet.py preflight` | Checks the chain, simulates the deployment, runs `Deploy.s.sol` as a simulation, and prices the remaining work | nothing |
| `publish_mainnet.py run` | Deploys, waits for the Safe transaction, opens release 1, publishes every batch, seals | the publisher's transactions |
| `publish_mainnet.py status` | What the registry holds against the plan, and the ETH the rest needs | nothing |
| `publish_mainnet.py verify` | The toolkit's `examples/verify-release.mjs --files` for release 1 at the finalized block | nothing |
| `pins_mainnet.py` | What release 1 needs on 6529 IPFS that no earlier pin covers | nothing |
| `rehearse_fork.py` | All of the above on an Anvil fork, with a throwaway key and a Safe on the fork | to the fork only |
| `test_mainnet_gates.py` | Each gate below on small synthetic inputs, with a stand-in toolkit | nothing |
| `test_mainnet_callsites.py` | Where `plan_mainnet.py`, `prepare_mainnet.py`, `publish_mainnet.py` and `pins_mainnet.py` call the gates, with a stub chain; the local gateway; the rehearsal's output folder | nothing |
| `copy_builder.py` | A copy of the release 17 builder for a later release's catalog build | nothing |
| `build_next.py` | Release N's payloads: each subject of the catalog at the commit that differs from its current version, as its next version | nothing |
| `plan_next.py` | Release N's manifest, header and publish batches, each record with its expected prior version | nothing |
| `publish_next.py preflight`, `run`, `status`, `verify` | As for release 1, for release N: `run` opens the release, publishes every batch and seals | the publisher's transactions |
| `pins_next.py` | What release N needs on 6529 IPFS, and the folder that announces it | nothing |
| `rehearse_next.py` | Release N on an Anvil fork, with a throwaway publisher the owner Safe authorizes on the fork | to the fork only |
| `test_next_gates.py` | `build_next.py`'s comparison and gates, and `plan_next.py`'s publish records, on synthetic inputs | nothing |
| `test_next_publish.py` | `publish_next.py`'s checks before the password and before each signature, with a stub chain, and `pins_next.py`'s file checks | nothing |
| `test_builder_fixes.py` | The fixes to the release 17 builder ([Fixes after mainnet release 2](../README.md#fixes-after-mainnet-release-2)), each on synthetic inputs | nothing |

`gateway_mainnet.mjs` serves the release's bytes from local files under their CIDs, so `verify` can check the
whole release before anything is pinned. It serves an item only when its bytes give the CID asked for, and serves the
payloads, the manifest and the file index as it read them at its start. `tokens_mainnet.mjs` builds the manifest's `tokens` member with the
toolkit's `buildTokenIndex`. `unixfs.py` computes CIDs as the 6529 IPFS add endpoint lays files out.

## `mainnet.json`

| Field | Value |
| --- | --- |
| `chainId`, `rpc` | `1` and an Ethereum mainnet endpoint. The scripts refuse any other chain unless the node is Anvil |
| `owner` | The Museum's Safe on mainnet. `prepare_mainnet.py` reads its version, which decides the MultiSendCallOnly Safe{Wallet} batches through (1.3.0, 1.4.1 or 1.5.0), and stops on any other |
| `publisher` | The address `cast wallet new` printed |
| `salt` | `keccak256("6529networkmuseum.mainnet.v1.0.0")`; the scripts refuse a salt that is not 32 bytes |
| `registry` | Filled in by `prepare_mainnet.py` from the owner, the salt and the creation code |
| `deployDay` | The UTC date the registry declaration's `effective_at` names. `prepare_mainnet.py` refuses any date but today's in UTC; with `--not-today` it makes a preview, which `publish_mainnet.py` sends only to an Anvil fork |
| `toolkit` | A checkout of the provenance toolkit with `dist` built |
| `toolkitTag`, `toolkitDistSha256` | `v0.7.3` and `9b5c45a1…`: the scripts stop unless they name [the toolkit pin](#the-toolkit-pin) committed in `common.TOOLKIT_PIN` |
| `provenanceRepo`, `provenanceTag` | A checkout of 6529-provenance at the tag, built with `forge build` |
| `runtimeCodeHash`, `creationCodeHash` | The tag's code hashes, which `prepare_mainnet.py` checks against the build and the tag's snapshot |
| `sepoliaState` | The Sepolia registry's state as the release pipeline reads it |
| `overlayBuild` | Optional: a Sepolia release build not yet on the chain, taken as its subjects' current versions |
| `fileIndex` | The file index of the Museum commit the catalog was built at |
| `filesBuild` | The Sepolia build whose `files.json` lists the index's files (default `overlayBuild`). The report on the files under the root, `pins_mainnet.py` and the local gateway read it |
| `museumRepo` | A Museum clone with every commit `filesBuild` names (`git fetch <repository URL> <commit>` adds one). A `fresh` build needs it to cite source records by CID. The report and the gateway default to the clone in `filesBuild`'s `records.json` |
| `maxFeeGwei`, `tipGwei` | The highest fee the script pays per gas, and its priority fee |
| `targetGas` | The gas a publish transaction aims under; the cap per transaction is 16,777,216 |
| `lineage` | `fresh` (the default) or `migration`: how release 1 relates to the Sepolia registry, below |
| `work` | The folder the scripts write to, resolved against the folder `mainnet.json` is in: `build/`, `plan/`, `prepare.json`, `safe-tx-builder.json`, `published-scan.json`, `logs/` and `pins/` |

## How release 1 is built

- Every subject is published once, at version 1, with `expectedVersion` 0. Its payload is the Sepolia payload of its
  current version with two changes: `profile` becomes `PRV_PROFILE_V1.3`, and `revision` follows `lineage`.
  `build_mainnet.py` stops if any other field differs.
- With `lineage` `fresh`, `revision` becomes `{reason: initial}`. The declaration and the manifest name no
  predecessor. Release 1 is built this way.
- Sepolia releases 1 and 2 left 493 evidence entries whose `ref` is a record on the Museum's records registry on
  Sepolia, `0xee91c45a…`, by subject, version and digest. With `lineage` `fresh`, each cites a file by CID instead,
  in the form the catalog's later records use: `ref` `ipfs://<CID>` and `content` with the bytes, sha256 and CID.
  Class, label and supports stay.
  - A `source_record` entry (366) cites the Museum's source record file at commit `92966f28`, the commit those
    releases restated. The file is `{envelope, payload}`: its envelope names the ref's subject, the label's record
    type, and the ref's digest as keccak256 over RFC 8785, and its payload carries the label's record ID. The build
    computes keccak256 over the RFC 8785 bytes of the payload and stops unless it is the ref's digest. The CID is
    that of the whole file, which holds the record the ref named; it is not the CID of the canonical bytes alone.
  - A `content` entry (127) cites the document's text, the record's own `body.content`: the ref's digest is its
    sha256, and its CID is the raw CID of that sha256.
  - An entry with any other `supports` stops the build.
- With `lineage` `fresh`, what release 1 writes itself names no Sepolia. That covers each payload and record
  label, the manifest, `plan.json` (the release label and every call's data), the file index's own text and the
  Safe batch. The pattern (`common.TESTNET`) is the word, its chain ID in decimal or hex (`0xaa36a7`), the Museum's three
  Sepolia registries (its records registry `0xee91c45a…` and the catalog's `0x10e1c00d…` and `0xd21b24ae…`) and the
  Sepolia test Safe `0x87BD1Be4…`. Each file is read as it is, as JSON with its escapes decoded, and each hex run as
  bytes read as Latin-1 and as UTF-8, so a label ABI-encoded in call data is read too. Each reading is also read NFKC-folded without invisible
  characters, and percent-decoded. Under either lineage none of these names the Museum repository on GitHub.
  `build_mainnet.py` checks each payload and label, and `plan_mainnet.py` the release label, manifest, `plan.json`
  and file index. `prepare_mainnet.py` reads all of them again before it writes `prepare.json`, and
  `publish_mainnet.py run` before it asks for the password. Words that start with "test" are counted in
  `published-scan.json` for a reader, and stop nothing: the catalog uses the word in ordinary English and in file
  paths.
- That scan does not read the files the file index lists, or the texts the payloads cite by CID. Those are the
  Museum's own files as they are at their commits, published under release 1's root or cited from it.
  `prepare_mainnet.py` reads each listed file from where `gateway_mainnet.mjs` does, and reports in
  `published-scan.json` (`underRoot`), stopping on nothing, which name Sepolia or the repository on GitHub. For the
  release 1 build of 11 December 2026 it read all 6,804: 10 name Sepolia or a Sepolia registry, among them the
  catalog's `README.md` and `CONTRIBUTING.md`, and 2,937 name the repository on GitHub.
- With `lineage` `migration`, `revision` becomes `{reason: migration, summary}`, the reason the profile gives for a
  subject carried into a successor registry, and the summary names the version the subject has on Sepolia. The
  registry declaration names the Sepolia registry as its `predecessor`, and so does the manifest.
- Either way the registry declaration is the new registry's own, with reason `initial`.
- Subject IDs do not change: each derives from the namespace, the record type and the local ID, not the registry.
- The manifest is over 1 MiB, so its CID is that of its UnixFS layout with 1 MiB raw leaves. The toolkit's
  verifier accepts that layout.
- A call to an address without code succeeds and does nothing, so the Safe transaction is signed after the
  deployment. The script asks for it at that point.
- Safe{Wallet} sends a Transaction Builder batch as one delegate call to the MultiSendCallOnly of the Safe's own
  version. `prepare_mainnet.py` checks that contract's code hash against `safe-deployments`, and that the owner
  Safe's singleton (its storage slot 0) is the canonical Safe or SafeL2 singleton of its version with that
  singleton's code hash. It prints the Safe transaction hash at the Safe's current nonce, and `publish_mainnet.py
  run` prints it again at the nonce when it asks for the signature.

## The toolkit pin

`common.TOOLKIT_PIN` holds the toolkit that the fork rehearsal of 11 December 2026 ran. It also holds the digest of
the 21 registration calls that toolkit makes (keccak256 of their call data, in order), which is the same on the fork
and on mainnet:

| | Value |
| --- | --- |
| Tag | `v0.7.3` |
| Commit | `8a12a3cebc0807471a1e480d3f5e487f1a374791` |
| `dist/` hash | `9b5c45a15d266f5a6c1af2cb893bf81274c6b1a0d7381c85361aecdbefc98401` |
| Registrations digest | `0xc6d241e19e6151736727a3622789e3ea08e13f67affe3f65d37b59dedd5c9e12` |

Every script stops unless the toolkit checkout has all of these:

- the pinned commit, which the tag names, and no changes;
- the pinned `dist/` hash;
- a `node_modules` that pnpm installed from the tree's `pnpm-lock.yaml`. pnpm keeps a copy of the lock file it
  installed from, `node_modules/.pnpm/lock.yaml`, and the two must be the same.

`prepare_mainnet.py` also stops unless the registrations give the pinned digest. The pin does not hash
`node_modules` itself or the Python packages. `prepare.json` records the versions of Python, Node, `eth-abi`,
`eth-account`, `pycryptodome` and `rfc8785` that ran, and a fork rehearsal on the deploy day runs them all. Another
toolkit needs a new rehearsal and a change to `common.TOOLKIT_PIN`.

## What ties the steps together

- `build/records.json` and `plan/plan.json` record the lineage, `deployDay`, the declaration's `effective_at` and
  the toolkit's commit, `dist/` hash and clean-tree flag. `plan_mainnet.py` stops unless the build is for
  `mainnet.json`'s lineage and day and was made with the toolkit as it is, and every script stops unless both were
  made from a toolkit checkout with no changes.
- `prepare.json` records the same, the SHA-256 of `plan.json`, and the digest of the 21 registration calls alone
  (keccak256 of their call data, in order), which is the same on the fork and on mainnet.
  `prepare_mainnet.py --skip-build` stops unless the existing build and plan agree with `mainnet.json` and the
  toolkit. `prepare_mainnet.py` and `publish_mainnet.py` also stop unless `plan/manifest.json` and
  `build/file-index.local.json` have the SHA-256 that `plan.json` records for them, and unless each payload in the
  build gives the CID that `plan.json` names for its record. `publish_mainnet.py` reads `plan.json` once: its
  checks, its scan and its transactions all use that read.
- `plan_mainnet.py` writes `manifest.json` and `plan.json` only after all its checks pass, so a plan that stops
  leaves the earlier pair as it was.
- `prepare_mainnet.py` removes an earlier `prepare.json` before its first check, reads the chain before it writes
  `safe-tx-builder.json`, and writes `prepare.json` last. A run that stops leaves no `prepare.json` beside files it
  did not check.
- `publish_mainnet.py` stops unless the build, the plan, `prepare.json`, `safe-tx-builder.json`, `mainnet.json` and
  the toolkit agree, and unless every batch's records encode to the call data in `plan.json`, whose SHA-256 it shows.
- Off an Anvil fork, `publish_mainnet.py run` refuses a `prepare.json` that is a preview or has no `preview` field,
  and a lineage other than `fresh`. It deploys and opens release 1 only on `deployDay` in UTC. On another day it
  refuses a run that has either still to do, before it asks for the password. It checks the day again before
  `openRelease`, since the wait for the Safe transaction can pass midnight, and before it signs either transaction,
  after any wait for the base fee. Once one of them is broadcast, it sends no replacement on a later day: that
  transaction can still be mined, and the next run looks for it first. A run that resumes after `openRelease` goes
  on, on any day. If the deployment lands and the Safe transaction comes after midnight UTC,
  `prepare_mainnet.py` is run again for the new day: the registry's address and the Safe transaction do not change.
- `verify-release.mjs` reports the registry as "build v1.0.0-beta.3". That is the toolkit's name for this runtime
  code hash (`src/config/builds.ts`), after the release that first shipped the code. Release v1.0.0 has the same
  code, and the contract holds no version string.

## Sending

Each step is read from the chain before it is taken, so a run that stops starts again where the chain stands. A
record already on the registry is not sent again, and the registry refuses one sent twice. Each batch is estimated
on the chain immediately before it is sent, and one over `targetGas` is split in two. Before each batch the script
checks that the key holds enough ETH for the rest at the current fees, and waits for more if it does not. One
transaction is in flight at a time. One not mined in three minutes is sent again at the same nonce with fees raised
by a quarter, up to `maxFeeGwei`. Each transaction goes to `<work>/logs/receipts.jsonl` once signed, before it is
broadcast, and each receipt goes there too. A new run first finds the receipt of any transaction an earlier run signed
and did not see mined. A last line that a stopped run left unfinished is set aside: the rows before it stand, and
the line moves to `receipts-torn.txt` before the next row is written.

A run that resumes does not replace a transaction an earlier run sent. It waits nine minutes for that transaction,
then stops with "still pending". If the base fee has risen above the transaction's max fee (`maxFeeGwei` in its
last `sent` row in `receipts.jsonl`), the transaction stays pending until the base fee falls below that max fee. Run
again then: the run finds the receipt and goes on. If the node drops the transaction, its nonce is free again, and
the next run goes on from what the chain holds. Send nothing else from the key in the meantime.

## Rehearsal

`rehearse_fork.py` runs every step on a local Anvil fork of Ethereum mainnet under Osaka rules, with a throwaway
keystore made for the run as the publisher. It builds for the day it runs. With `--safe` it uses the owner Safe as
the fork holds it and impersonates its owner on the fork. Its report records the commit of these tools with a
clean-tree flag, the toolkit pin and `plan.json`'s SHA-256, and names the fork endpoint by scheme and host only.
The throwaway password reaches `cast` through `CAST_PASSWORD`. At the end, whether or not the run ended well, the
script ends the publisher and Anvil, waits for them, and reads every file the run wrote. It stops if one holds the
throwaway key, its password, the fork URL, or a path segment or query value of the URL of 8 characters or more. Its
output folder, `work`, must be a folder of its own. The script stops if it is the config's folder or holds an input,
and empties it only when an earlier rehearsal made it (its `.rehearsal-work` file). With `--interrupt-after`, while
the publisher is stopped, the script sends the first batch again and requires the registry to refuse it by its
expected version (`VersionMismatch`).

Each run below read the Sepolia registry's state at its finalized block 12,310,661 (16 sealed releases, 3,676
subjects, every version's payload matching the chain byte for byte). The owner was the Safe
`0x10edE0205ce1b09271a269cD562722c513CB1e6F`, Safe 1.5.0 with threshold 1. The registry went to
`0x03412407fB9B9c38fFBA1046712a6d8cd9D52707`, the address `prepare_mainnet.py` predicted. Each publisher was stopped
after a set number of publish receipts and started again; the second start found the receipt the first had not
logged and went on from the registry's state.

| Step | Transactions | Gas, `migration`, 10 Dec | Gas, `fresh`, 10 Dec | Gas, release 1 build, 11 Dec |
| --- | --- | --- | --- | --- |
| Deployment | 1 | 5,237,447 | 5,237,447 | 5,237,447 |
| The Safe transaction (22 calls, MultiSendCallOnly 1.5.0) | 1 | 3,079,191 | 3,079,191 | 3,079,191 |
| `openRelease` | 1 | 382,169 | 382,157 | 382,169 |
| `publish`, 3,676 records | 47 | 674,131,814 | 674,132,918 | 674,132,654 |
| `sealRelease` | 1 | 68,508 | 68,508 | 68,508 |
| Total | 51 | 682,899,129 | 682,900,221 | 682,899,969 |

The release 1 build is `fresh` with the 493 evidence entries cited by CID. The largest publish transaction in any
run used 14,764,780 gas, under the 16,777,216 cap. At 1 gwei the 51 transactions cost 0.683 ETH; at the base fee of
0.156 gwei and a tip of 0.05 gwei during the first run, 0.141 ETH. The Safe's own `getTransactionHash` gave the hash
`prepare_mainnet.py` printed. A batch sent a second time was refused (`ReleaseNotOpen`). After 70 more blocks,
`verify-release.mjs --files` from toolkit v0.7.3, reading the release's bytes from `gateway_mainnet.mjs`, found in
each run:

- 3,676 of 3,676 versions matching their digest, canonical form and CID;
- the manifest committed, matching the header's CID, with 3,676 rows and no problems;
- the file index as a UnixFS file with 1 MiB raw leaves, and 6,804 of 6,804 files matching their size, SHA-256
  and CID (420,052,886 bytes).

## Pins

`pins_mainnet.py` lists what release 1 needs on 6529 IPFS that no pin record of the Sepolia releases covers. It
stops unless the toolkit is the pinned one, since the toolkit's profile makes the registration documents. For the
release 1 build of 11 December 2026 that is 3,689 items, 18,015,197 bytes:

- the 3,676 payloads, 16,746,391 bytes; every payload is new, since each names profile V1.3 and the mainnet
  registry;
- the manifest, `bafybeihqr33odueftycbajjtq5o5wvngiiutqk4poepk3z5lbn2aq263qi`, 1,168,503 bytes, pinned as UnixFS
  with 1 MiB raw leaves to give its CID;
- the 12 documents the registrations name by CID, 100,303 bytes: the 9 profile V1.3 schemas and the 3
  canonicalization pages. A schema's CID is of its RFC 8785 bytes, not of the toolkit's indented file.
  `pins_mainnet.py` writes all 12 to `pins/registration`, and no pin record of the Sepolia releases covers them.

The file index and its files are release 16's, which its pins cover. Of the 3,859 CIDs the payloads cite as
evidence, the pin records cover all but 11, which are artists' media named since the Sepolia releases; a folder a
pin record covers counts as covered. The script lists those 11 apart, for the owner, and does not count them in the
release's items. They and the 12 registration documents were served by media.6529.io, which does not show that
they are pinned.

Only the registry declaration's payload depends on `deployDay`, through its `effective_at`, and with it the
manifest, which names the declaration's digest. Built for 11 instead of 10 December 2026, the other 3,675 payloads
and the file index stayed byte for byte the same, and the manifest's CID changed. The 3,675 payloads can be pinned
before the deploy day; the declaration's payload and the manifest are pinned after `prepare_mainnet.py` runs on the
day.

## Later releases

Release N, for N above 1, holds the next version of each subject whose payload at a new Museum commit differs from
its current version on the registry, and version 1 of each new subject. The publisher key sends it alone:
`openRelease`, the publish batches and `sealRelease`. The registrations it needs are in place since release 1, and
the key stays authorized.

1. `python copy_builder.py --from S/museum-b3r17 --name museum-m<N>` copies the release 17 builder
   ([`museum-b3r17/`](../README.md#the-release-17-builder)) into `S/museum-m<N>/` and `S/museum-m<N>-chain/`, beside
   the earlier Sepolia releases' folders (`S`). The scripts and their inputs come from this checkout, with the
   [fixes made after mainnet release 2](../README.md#fixes-after-mainnet-release-2). From `S/museum-b3r17/` the
   copy takes only the IPFS cache and `src/`. In the five scripts that name the builder's folders, the copy names
   its own.
2. From `S/museum-m<N>/` in Git Bash, `./build_r17.sh <commit> [<local repository holding the commit>]` builds
   the catalog at the commit into `S/museum-m<N>/build/`. It checks the Sepolia registry's releases 1 to 16 as
   release 17's build did, and sends nothing to Sepolia.
3. `next.json` is `mainnet.json` with three more fields: `release` (N), `previous` (the work folders of releases 1
   to N-1, in order) and `reasons`. `overlayBuild`, `filesBuild` and `fileIndex` name the build of step 2,
   `sepoliaState` its `S/museum-m<N>-chain/beta3-state.json`, and `museumRepo` its `src/`. `work` is a new folder.
   The reasons file gives each changed subject `{"reason": "update" | "correction", "summary": "..."}`. An optional
   `maxTotalGas` caps the gas `publish_next.py` expects the remaining work to take, checked before the password.
4. `python build_next.py --config next.json` builds the release; `python plan_next.py --config next.json` plans
   it; `python pins_next.py --config next.json` lists what to pin and the folder that announces it.
5. `python rehearse_next.py --config rehearsal.json --fork-url URL --compare-plan <work>/plan/plan.json` sends the
   release on a fork, where the owner Safe authorizes a throwaway publisher, and verifies it with `--files`. The
   fork endpoint must serve archive state. `verify-release.mjs` reads every version the registry holds through the
   fork, and that takes longer than an endpoint without archive state keeps the fork block's state. Once the
   endpoint drops it, the fork cannot read the registry's storage and verify stops.
6. After the pins, the owner runs `python publish_next.py --config next.json run --keystore <path> --plan-sha256
   <SHA-256 of the reviewed plan.json>` and types the password once. Before the password, the run stops if plan.json
   has another SHA-256 or if openRelease or the seal does not encode again from the files. It also stops there if the
   openRelease estimate is over the per-transaction gas cap. A batch or the seal whose estimate is over the cap stops
   the run before it is signed. `publish_next.py --config next.json verify --release N --files` checks the release
   at the finalized block, and waits at most two hours for it.

### How release N is built

`build_next.py` runs `build_mainnet.py`, unchanged, on the Sepolia state and the build of step 2. That gives the
catalog at the commit as version 1 of every subject on this registry, converted as release 1 was, and runs release
1's gates over the whole catalog. It then reads each subject's current version from the previous work folders. Each
payload must hash to its manifest row's digest, and each manifest must be the one its `plan.json` names.

A subject has changed when its payload differs from its current version once `revision` is set aside, or when its
label differs. Two fields carry the commit the builder ran at, and differ at every commit with nothing else
changed: `ext.6529networkmuseum.commit`, and `effective_at` on a record the builder dates at the commit. A
difference in either counts only when the old value is not the current version's commit, or its time. That commit
is the one the Sepolia release the version came from was built at, or release 1's commit for a version from
release 17's build. A subject whose only difference is an earlier `effective_at` keeps its current version.

Each changed subject's next version is the catalog's payload with `revision` from the reasons file. A correction
also gets `corrects`: this registry, the subject, the current version and its digest. An `effective_at` before the
current version's becomes the commit's time, or the current version's if that is later; an observation's stops the
build. A changed subject without a reason stops the build, and so does a reason for a subject that did not change.
The release's payloads, labels, manifest, `plan.json` and file index must name neither Sepolia nor the Museum
repository on GitHub, as in release 1.

Each publish record carries its expected prior version, the version the build compared with, or 0 for a new
subject. The registry refuses a record whose subject is at another version (`VersionMismatch`). Before the password,
`publish_next.py` checks that releases 1 to N-1 are sealed with the manifest digests, labels and record counts
`plan.json` names. It also checks that each subject is at the version and digest the build compared with, or at
this release's own from an earlier run, and that the sequence count agrees. The sending, the receipts log and the
resume are `publish_mainnet.py`'s.

## Tests

```
python -m unittest discover -s tools/registry-release/mainnet -p "test_*.py"
```

`test_mainnet_gates.py` runs the build on a few synthetic subjects with a stand-in toolkit and a small git
repository of source records. Each of these build cases stops and leaves the last good build in place:

- a citation whose digest is wrong, found only in a nested `contentHash`, not what the payload hashes to, or of
  another algorithm or canonicalization;
- a subject with no source record or with two, and a label naming another record;
- a `supports` that is neither kind, and a content entry whose sha256 or CID differs;
- Sepolia in a nested field, a key, upper case or `\u` escapes, its hex chain ID, and the test Safe;
- a label naming Sepolia, and the Museum repository's GitHub address.

The other cases cover the evidence gate (a changed class, label, supports or extra key) and the scan of what release
1 writes itself. That includes full-width and percent-encoded text, characters that show nothing, such as
zero-width spaces, bidi isolates and variation selectors, and such text in UTF-8 hex. They also cover a lineage,
`deployDay`, toolkit, toolkit pin or plan that does not agree, a build from a toolkit other than the pinned one, and
a toolkit checkout whose `git status` fails. A payload changed after the plan has its own case. The rest cover the
report on the files under the root, and `publish_mainnet.py`'s preview, lineage and deploy-day checks. Two more
cover the `plan.json` the run hashes against `prepare.json`, which is the one it sends, and a `receipts.jsonl`
whose last line a stopped run left unfinished.

`test_mainnet_callsites.py` runs `plan_mainnet.py`, `prepare_mainnet.py`, `publish_mainnet.py` and
`pins_mainnet.py` on that build, with a stub for the chain and stand-ins for the provenance build and the toolkit's
`bootstrap.py` and token index. Each check where those scripts call a gate stops its case:

- in the plan: the toolkit pin, before any toolkit code runs, then the deploy day, the build's toolkit, the scan,
  and the manifest alone naming Sepolia; a plan that stops leaves the earlier manifest;
- in prepare: a build it did not make, a manifest or file index other than the plan's, the plan's toolkit and
  address, the registrations digest, the Safe batch and the last scan. A prepare that stops at its first check
  leaves no `prepare.json`;
- in prepare and in publish: a payload changed after the plan;
- in prepare, on the chain: the endpoint's chain ID and chain 1, the owner's code, its Safe version and singleton,
  and MultiSendCallOnly's code, all read before the Safe file is written;
- in publish, on the chain: the endpoint's chain ID and chain 1, the CREATE2 deployer's code, the owner's code, and
  the init code hash against `prepare.json`;
- in publish: a preview, a manifest or file index other than the plan's, the batches against `plan.json`, and the
  scan;
- in publish: a `plan.json` that changes after the run reads it, which no check reads again;
- in publish, the deploy day: before the password, after it, before `openRelease` after the wait for the Safe
  transaction, and before each signature after the wait for fees, with no second broadcast after midnight;
- in publish: the row each transaction gets before its broadcast, which the next run finds, a password prompt
  without a terminal, and `verify` from a toolkit other than the pinned one;
- in the pin list: the toolkit pin, payloads against `plan.json`, the registration documents no pin record covers,
  and cited folders.

The local gateway's cases need Node: the gateway serves a payload as it read it at its start, and a listed file over
1 MiB only under its own CID. The rehearsal's cases cover its output folder and how it ends the publisher and Anvil.

`test_next_gates.py` builds release 1 with `build_mainnet.py` on the same synthetic subjects, then release 2 from
a second commit of their repository. Its cases cover:

- a correction, which pins the current version, and an update, which does not;
- a catalog with no change, or with a change only to the commit stamps, which leaves nothing to release, and a stamp
  change beside another change;
- a missing reason, a reason for a subject with no change, reasons of the wrong shape, a reasons file or entry that
  is not a JSON object, and a summary naming Sepolia;
- a new subject, which takes version 1;
- an `effective_at` earlier than the current version's, kept when nothing else changed and raised to the commit's
  time when something did;
- a subject the catalog drops, a pin of this registry outside `corrects`, a previous payload that does not hash to
  its manifest row, and the wrong number of previous releases.

One more case checks that a build that stops leaves the last good one in place. Two more decode a publish record,
whose last field is the expected prior version, and check the seal's call data and the release label. The last
four cover `copy_builder.py`. It takes the scripts from the checkout, never from `--from`. It removes a copy that
stops partway, even one that stops before its second folder is made, so that the next run is not stopped by its
folders. It removes only the folders that run made: a folder another run made in the meantime stays.

`test_next_publish.py` plans that release 2 with `plan_next.py` and runs `publish_next.py` against a stub chain that
answers the registry's read calls. A good run reaches the password; each case below stops before it, and nothing is
signed:

- no `--plan-sha256` on chain 1, or another SHA-256;
- plan.json and next.json naming another publisher;
- a batch, openRelease or the seal that does not encode again from the files, another label, and earlier releases
  other than 1 to N-1;
- an endpoint on another chain, or a chain other than mainnet that is not Anvil;
- a registry with other runtime code, another owner, frozen, without the key as a publisher, or without a
  registration the release needs;
- another release count, and release N-1 not sealed or sealed with another manifest, label or count;
- another release open, and release N open with another manifest;
- a sequence gap, a subject at an unexpected version, and records on the registry while the release is not open;
- an openRelease estimate over the per-transaction gas cap, and remaining work over `maxTotalGas`.

Release N already sealed ends with "nothing to send" and asks for no password. A publish estimate over the cap
after the password stops the batch before it is signed. Three cases cover `pins_next.py`:

- a new file whose bytes are not its index entry's;
- a carried file whose earlier index gives another size or SHA-256;
- mfs.tsv's rows: one path and CID each, in path order, with every file, the manifest, the file index and each
  payload.

Four more cover `verify --local-gateway`. Verify runs only after the gateway's first line says it listens, and
`node` ends when the gateway does not start and when a Ctrl-C stops the start. The port check reads no port of the
machine the tests run on.

`test_builder_fixes.py` loads `build_r4.py`, `build_v12.py` and `build_rel17.py` from a stand-in folder, with a stub
of the toolkit's profile tools and empty document ID tables. It checks each rule of
[Fixes after mainnet release 2](../README.md#fixes-after-mainnet-release-2) on synthetic inputs. A small git
repository serves the citation cases. Five more cases check that the builder calls the title basis, citation and
Deed of Gift helpers where the old rules stood. They also check that it marks the relations it only carries forward,
and that it stops on a tombstoned relation a source still makes. Bash runs the GitHub gate as `build_r17.sh` defines
it. Node runs `registrations_r17.mjs` from a folder whose path holds a space and a `%`, with a stand-in toolkit that
stops it before it reads a chain. For each fix to a rule of these scripts, a case fails under the old code.

Six further tests cover the authority of Wave decisions. Four run `wave_decision` and check that the builder keeps
general references without copying the first one into `body.authority`. Two run `review_checks.py` and check that it
accepts only the removal of an inferred authority with its references retained. See [Authority of Wave
decisions](../README.md#authority-of-wave-decisions).

The tests run on the deploy day, on the checkout in use ([On the deploy day](#on-the-deploy-day)). The repository's
CI does not run them, since its Python packages do not include `eth_abi`.
