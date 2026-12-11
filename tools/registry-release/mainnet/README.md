# Mainnet release 1

These scripts deploy a 6529 Provenance registry, contract `v1.0.0`, on Ethereum mainnet and publish the 6529 Network
Museum catalog to it as release 1. The registry's owner is the Museum's Safe. A publisher key that the Safe
authorizes sends the deployment and every release transaction. The Safe signs one transaction: the 21 registrations
of profile V1.3 and the publisher's authorization.

Nothing here has run on mainnet. Each step below has run on a local Anvil fork of mainnet, as
[the rehearsal](#rehearsal) records.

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
| `test_mainnet_callsites.py` | Where `plan_mainnet.py`, `prepare_mainnet.py` and `publish_mainnet.py` call the gates, with a stub chain | nothing |

`gateway_mainnet.mjs` serves the release's bytes from local files under their CIDs, so `verify` can check the
whole release before anything is pinned. `tokens_mainnet.mjs` builds the manifest's `tokens` member with the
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
| `filesBuild`, `museumRepo` | Optional: the Sepolia build whose `files.json` lists the index's files (default `overlayBuild`), and a Museum clone holding every commit it names (default: the one its `records.json` names; `git fetch <repository URL> <commit>` adds a commit a clone lacks). Only the local gateway reads them |
| `maxFeeGwei`, `tipGwei` | The highest fee the script pays per gas, and its priority fee |
| `targetGas` | The gas a publish transaction aims under; the cap per transaction is 16,777,216 |
| `lineage` | `fresh` (the default) or `migration`: how release 1 relates to the Sepolia registry, below |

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
  bytes, so a label ABI-encoded in call data is read too. Each reading is also read NFKC-folded without invisible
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
  toolkit.
- `prepare_mainnet.py` removes an earlier `prepare.json` before it writes anything, reads the chain before it writes
  `safe-tx-builder.json`, and writes `prepare.json` last. A run that stops leaves no `prepare.json` beside files it
  did not check.
- `publish_mainnet.py` stops unless the build, the plan, `prepare.json`, `safe-tx-builder.json`, `mainnet.json` and
  the toolkit agree, and unless every batch's records encode to the call data in `plan.json`, whose SHA-256 it shows.
- Off an Anvil fork, `publish_mainnet.py run` refuses a `prepare.json` that is a preview or has no `preview` field,
  and a lineage other than `fresh`. It deploys and opens release 1 only on `deployDay` in UTC. On another day it
  refuses a run that has either still to do, before it asks for the password. It checks the day again before
  `openRelease`, since the wait for the Safe transaction can pass midnight. A run that resumes after `openRelease`
  goes on, on any day. If the deployment lands and the Safe transaction comes after midnight UTC,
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
and did not see mined.

## Rehearsal

`rehearse_fork.py` runs every step on a local Anvil fork of Ethereum mainnet under Osaka rules, with a throwaway
keystore made for the run as the publisher. It builds for the day it runs. With `--safe` it uses the owner Safe as
the fork holds it and impersonates its owner on the fork. Its report records the commit of these tools with a
clean-tree flag, the toolkit pin and `plan.json`'s SHA-256, and names the fork endpoint by scheme and host only.
The throwaway password reaches `cast` through `CAST_PASSWORD`. At the end, whether or not the run ended well, the
script reads every file the run wrote. It stops if one holds the throwaway key, its password, the fork URL, or a path
segment or query value of the URL of 8 characters or more.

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

`pins_mainnet.py` lists what release 1 needs on 6529 IPFS that no pin record of the Sepolia releases covers. For
the release 1 build of 11 December 2026 that is 3,677 items, 17,914,894 bytes:

- the 3,676 payloads, 16,746,391 bytes; every payload is new, since each names profile V1.3 and the mainnet
  registry;
- the manifest, `bafybeihqr33odueftycbajjtq5o5wvngiiutqk4poepk3z5lbn2aq263qi`, 1,168,503 bytes, pinned as UnixFS
  with 1 MiB raw leaves to give its CID.

The file index and its files are release 16's, which its pins cover. Of the 3,859 CIDs the payloads cite as
evidence, the pin records cover all but 12, which are artists' media named since the Sepolia releases. The script
lists those 12 apart, for the owner, and does not count them in the release's items. They, the 9 profile V1.3
schemas and the 3 canonicalization pages the registrations name were served by media.6529.io.

Only the registry declaration's payload depends on `deployDay`, through its `effective_at`, and with it the
manifest, which names the declaration's digest. Built for 11 instead of 10 December 2026, the other 3,675 payloads
and the file index stayed byte for byte the same, and the manifest's CID changed. The 3,675 payloads can be pinned
before the deploy day; the declaration's payload and the manifest are pinned after `prepare_mainnet.py` runs on the
day.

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
1 writes itself. That includes full-width and percent-encoded text, and characters that show nothing, such as
zero-width spaces, bidi isolates and variation selectors. They also cover a lineage, `deployDay`, toolkit, toolkit
pin or plan that does not agree, and a toolkit checkout whose `git status` fails. The rest cover the report on the
files under the root, and `publish_mainnet.py`'s preview, lineage and deploy-day checks.

`test_mainnet_callsites.py` runs `plan_mainnet.py`, `prepare_mainnet.py` and `publish_mainnet.py` on that build,
with a stub for the chain and stand-ins for the provenance build and the toolkit's `bootstrap.py` and token index.
Each check where those scripts call a gate stops its case:

- in the plan: the deploy day, the toolkit and the scan;
- in prepare: a build it did not make, the plan's toolkit and address, the registrations digest, the Safe batch and
  the last scan;
- in prepare, on the chain: the endpoint's chain ID and chain 1, the owner's code, its Safe version and singleton,
  and MultiSendCallOnly's code, all read before the Safe file is written;
- in publish, on the chain: the endpoint's chain ID and chain 1, the CREATE2 deployer's code, the owner's code, and
  the init code hash against `prepare.json`;
- in publish: a preview, the batches against `plan.json`, the scan, and the deploy day before the password, after
  it, and before `openRelease` after the wait for the Safe transaction.

The tests run on the deploy day, on the checkout in use ([On the deploy day](#on-the-deploy-day)). The repository's
CI does not run them, since its Python packages do not include `eth_abi`.
