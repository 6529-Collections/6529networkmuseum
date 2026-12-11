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
   Transaction Builder, checks the Safe transaction hash against the one `prepare_mainnet.py` printed, signs and
   executes it. The script sees it on the chain and carries on alone to the seal.

The scripts never read the password from a file, an argument or the environment, and never print, log or store the
key. Only `--password-stdin` reads it from standard input, and the script refuses that flag on any node but Anvil.

## The scripts

| Script | What it does | Sends |
| --- | --- | --- |
| `prepare_mainnet.py` | Checks that the provenance checkout is at the tag and that its build gives the code hashes in `mainnet.json`. Predicts the registry address, runs the two below, and writes `safe-tx-builder.json` and `prepare.json` | nothing |
| `build_mainnet.py` | Release 1's payloads: every subject the Sepolia registry holds, at its current version, as version 1 under profile V1.3 | nothing |
| `plan_mainnet.py` | The manifest with its token map, the release header, and the publish batches | nothing |
| `publish_mainnet.py preflight` | Checks the chain, simulates the deployment, runs `Deploy.s.sol` as a simulation, and prices the remaining work | nothing |
| `publish_mainnet.py run` | Deploys, waits for the Safe transaction, opens release 1, publishes every batch, seals | the publisher's transactions |
| `publish_mainnet.py status` | What the registry holds against the plan, and the ETH the rest needs | nothing |
| `publish_mainnet.py verify` | The toolkit's `examples/verify-release.mjs --files` for release 1 at the finalized block | nothing |
| `pins_mainnet.py` | What release 1 needs on 6529 IPFS that no earlier pin covers | nothing |
| `rehearse_fork.py` | All of the above on an Anvil fork, with a throwaway key and a Safe on the fork | to the fork only |

`gateway_mainnet.mjs` serves the release's bytes from local files under their CIDs, so `verify` can check the
whole release before anything is pinned. `tokens_mainnet.mjs` builds the manifest's `tokens` member with the
toolkit's `buildTokenIndex`. `unixfs.py` computes CIDs as the 6529 IPFS add endpoint lays files out.

## `mainnet.json`

| Field | Value |
| --- | --- |
| `chainId`, `rpc` | `1` and an Ethereum mainnet endpoint |
| `owner` | The Museum's Safe on mainnet. `prepare_mainnet.py` reads its version, which decides the MultiSendCallOnly Safe{Wallet} batches through (1.3.0, 1.4.1 or 1.5.0), and stops on any other |
| `publisher` | The address `cast wallet new` printed |
| `salt` | `keccak256("6529networkmuseum.mainnet.v1.0.0")` |
| `registry` | Filled in by `prepare_mainnet.py` from the owner, the salt and the creation code |
| `deployDay` | The UTC date the registry declaration's `effective_at` names. `prepare_mainnet.py` refuses any date but today's in UTC; with `--not-today` it makes a preview, which `publish_mainnet.py` sends only to an Anvil fork |
| `toolkit` | A checkout of the provenance toolkit with `dist` built |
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
  predecessor, and no payload names Sepolia, its chain ID or any of its three catalog registries. Release 1 is
  built this way.
- Sepolia releases 1 and 2 left 493 evidence entries that cite a record on the Museum's records registry on
  Sepolia, `0xee91c45a…`. With `lineage` `fresh`, each cites the same bytes by CID instead, in the form the
  catalog's later records use: `ref` `ipfs://<CID>` and `content` with the bytes, sha256 and CID. A `source_record` entry (366) names
  a Museum source record at commit `92966f28`, the commit those releases restated. That record carries the entry's
  digest as its `contentHash`. A `content` entry (127) names the document's text, whose sha256 is the entry's digest and
  the record's own `body.content`. The build stops if any digest does not match.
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
  version. `prepare_mainnet.py` checks that contract's code hash against `safe-deployments` and prints the Safe
  transaction hash at the Safe's current nonce, for the owner to compare before signing.

## Sending

Each step is read from the chain before it is taken, so a run that stops starts again where the chain stands. A
record already on the registry is not sent again, and the registry refuses one sent twice. Each batch is estimated
on the chain immediately before it is sent, and one over `targetGas` is split in two. Before each batch the script
checks that the key holds enough ETH for the rest at the current fees, and waits for more if it does not. One
transaction is in flight at a time. One not mined in three minutes is sent again at the same nonce with fees raised
by a quarter, up to `maxFeeGwei`. Each transaction and receipt goes to `<work>/logs/receipts.jsonl`. A new run first
finds the receipt of any transaction an earlier run sent and did not see mined.

## Rehearsal

`rehearse_fork.py` runs every step on a local Anvil fork of Ethereum mainnet under Osaka rules, with a throwaway
keystore made for the run as the publisher. It builds for the day it runs. With `--safe` it uses the owner Safe as
the fork holds it and impersonates its owner on the fork.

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
evidence, the pin records cover all but 12, which are artists' media named since the Sepolia releases. These 12,
the 9 profile V1.3 schemas and the 3 canonicalization pages the registrations name were served by media.6529.io.

Only the registry declaration's payload depends on `deployDay`, through its `effective_at`, and with it the
manifest, which names the declaration's digest. Built for 11 instead of 10 December 2026, the other 3,675 payloads
and the file index stayed byte for byte the same, and the manifest's CID changed. The 3,675 payloads can be pinned
before the deploy day; the declaration's payload and the manifest are pinned after `prepare_mainnet.py` runs on the
day.
