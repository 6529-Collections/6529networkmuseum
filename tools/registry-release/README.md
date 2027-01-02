# Registry release pipeline

The 6529 Network Museum catalog is published to the registry
[`0x03412407fB9B9c38fFBA1046712a6d8cd9D52707`](https://eth.blockscout.com/address/0x03412407fB9B9c38fFBA1046712a6d8cd9D52707)
on Ethereum mainnet, where its release 1 was sealed on 11 December 2026.

These scripts build a release of the 6529 Network Museum catalog from the repository's records at one Museum
commit. They publish it to a 6529 Provenance registry through a Safe and check what the registry then holds. They are
the copies that made release 6 on the Sepolia test registry `0xD21b24aE64D82685B0752db11Fe6af473999A55C`
(contract v1.0.0-beta.3), sealed on 6 December 2026 from Museum commit
`2cdd78adbf16668ece4699b126800b55332ec503`. Values that belonged to the machine that ran them are now settings;
[Changes](#changes) lists each edit.

A [community review of these copies](review-2026-12-06.md) on 6 December 2026 raised 33 items. None made a record
on the registry wrong, and the scripts that build release 10 fix each one. Their successors in
[`museum-b3r17/` and `museum-b3r17-chain/`](#the-release-17-builder) built release 17, and the tools in
[`mainnet/`](mainnet/README.md) publish the catalog on Ethereum mainnet.

## Release 6 as sent

- 65 records, sequences 4,479 to 4,543: 63 new versions with reason `update` and 2 new subjects with reason
  `initial`. The reasons and summaries the release set are in
  [`museum-b3r6/reasons-pr123.json`](museum-b3r6/reasons-pr123.json).
- Two Safe transactions from the test Safe `0x87BD1Be4FbDEf9251C318b4870542217AA2AdB68`, each signed by two of
  its three owners and sent by the deployer `0x26A3f4505145b5E6164260cc868e50ddd9863697`:

  | Part | Safe nonce | SafeTx hash | Transaction | Block | Gas used |
  | --- | --- | --- | --- | --- | --- |
  | 1 of 2, 51 records | 243 | `0x7f49c6f997db35eedb72844750f43f102be3daeed3b568e955af0e586e29fcef` | [`0xa58b5580…`](https://sepolia.etherscan.io/tx/0xa58b558034a193b39e5e0d5d60ff895f9fbbec41547d311dfe782555a72b0d6e) | 12,283,040 | 35,721,009 |
  | 2 of 2, 14 records | 244 | `0x7de2dd3ae694c9d08b9f5eb3659ab97ff810a76b1661abab7b7f9f71f2a9ae91` | [`0x82094cae…`](https://sepolia.etherscan.io/tx/0x82094cae80ab1bdc857e0a567b3f22d63d1b3e7fc6ed671bb47a524a4244997c) | 12,283,041 | 10,108,073 |

- Pinned on 6529 IPFS before signing: the 11 files no earlier release had pinned, the file index, the 65 payloads
  and the manifest. `pin_r6.py check` read the 80 pinned items back byte for byte with no mismatch.
- At the finalized block 12,283,045, toolkit v0.5.5's `examples/verify-release.mjs` found all 65 versions of
  release 6 matching their digest, canonical form and CID. With `--files` it found all 6,402 files of the file
  index matching their size, SHA-256 and CID (406,963,348 bytes). Releases 1 to 5 passed at the same block.

Each release header names its Museum commit, its manifest and the root of its file index. The registry held these
at block 12,282,300 (releases 1 to 5) and 12,283,045 (release 6):

| Release | Records | First sequence | Museum commit | Manifest CID | File index CID |
| --- | --- | --- | --- | --- | --- |
| 1 | 3,467 | 1 | `fd33769f` | `bafkreibkdkrqpa5xx75jsecbeaxfilqqlmqzsfgpbcdqobmjhzw75g3foe` | `bafybeicob66bgwvu4hnaked6mr7qik267egvmpnkolpqbxgv74yypu4feq` |
| 2 | 206 | 3,468 | `4c7ea4f7` | `bafkreicd3e5ywelhvh335aygxr3rguk7hhy54dhoigbqxbgzl53vw36yra` | `bafybeidqefxeoixewppz52btkazub5nb3yu4ddmvjqit5oqpr2hupt2uye` |
| 3 | 728 | 3,674 | `b00e91d8` | `bafkreiespbxejp3cavzy57f7xxsfoczurxmqzxkz7ls7axk7ifehlvnp5m` | `bafybeiaztpseatzsfhnxjlul4wm7xn64bqmzv6j46aippilquj3effwakq` |
| 4 | 13 | 4,402 | `d5123a49` | `bafkreiap36w64wvbuxg32lwos3a4ayecj6w5iuxew4chb5fqytm7fvoptu` | `bafybeidhotmrmjxexgvpsgzm26mkqnt6e65twtvwnwsbm7m6fss2h7lq7i` |
| 5 | 64 | 4,415 | `100bed74` | `bafkreihjyxjxeh5bqsuzxst62ifilif2dodome7ozbrb7u4z4wzxytkore` | `bafybeiholcetlt3rf6fs64t3czteouagnbzniagazkl7fs4yzv2nzollr4` |
| 6 | 65 | 4,479 | `2cdd78ad` | `bafkreicvxbnvgmviaf36hg7to72eaysplvdpbil6nx2wwf3fvwrwdsvraa` | `bafybeictw6x4e4nmm3p3ufu6d324mgugt4auxus4yrxg4gckn2koxq3l24` |

## The release 17 builder

`museum-b3r17/` and `museum-b3r17-chain/` build the catalog at one Museum commit and compare each subject with its
current version on the Sepolia registry. They descend from the scripts that built release 10, which carry the
review's fixes. The fixes to the scripts that signed, pinned and sent the Sepolia releases (items 7, 8, 10 to 12,
and item 13's fork simulation) are in those scripts, which are not here.

On 11 December 2026 they built release 17 from Museum commit `f27c98700c154a17a06322733e4d49fc67d5b5e2`, against
the registry's releases 1 to 16: 3 new versions, of `6529NM-CA-2026-007`, `6529NM-DOC-0462` and `6529NM-DOC-0529`.
Release 17 was never sent. Mainnet release 1 took each subject's current version from releases 1 to 16 and that
build ([How release 1 is built](mainnet/README.md#how-release-1-is-built)). Later mainnet releases build the
catalog with a copy of these scripts ([Later releases](mainnet/README.md#later-releases)).

From `museum-b3r17/` in Git Bash:

```bash
./build_r17.sh <commit> [<local repository holding the commit>]
```

It reads the chain and pins, uploads, signs and sends nothing. It stops with a non-zero exit at the first failed
gate. In order:

- It checks that the toolkit checkout is at `bec0b1dade9bee78d71edd5910e82e3b37371150` (tag `v0.7.2`), fetches
  `main` into the bare clone `src/`, and resolves the commit. `needed_commits.py` checks that the clone holds every
  commit an earlier release's file lists name.
- `beta3_state.mjs` reads the registry at the finalized block, checks that it holds releases 1 to 16 exactly against
  their payloads, and writes `beta3-state.json`. `chain_state.mjs` and `current.py` do the same for the
  predecessor registry's releases 1 to 3.
- `build_r4.py` builds the catalog at the commit into `r4/`, and `ipfs_fetch.py`, `sha_check.py` and
  `review_checks.py` check it. `build_b3.py` turns that build into version 1 of every subject on the registry
  (`b3/`). `build_rel17.py` compares each subject with its current version and writes the release into `build/`.
  After each build the script stops if a payload names the Museum's GitHub repository.
- `fileindex.mjs` writes the local file index and checks it with the toolkit's `verifyFileIndex`.
- `plan_r17.py --draft` writes `manifest.json` and `plan.json` in `museum-b3r17-chain/`, and
  `registrations_r17.mjs` lists any registration the release needs. `rel17_checks.py` runs the release's gates.

`museum-b3r17/`:

| File | What it does |
| --- | --- |
| `build_r17.sh` | Runs the steps above |
| `needed_commits.py` | Checks the bare clone holds every commit the earlier releases' file lists name, and keeps each on a ref |
| `current.py` | Compares the predecessor registry with the payloads of its releases 1 to 3; writes `current.json` |
| `build_r4.py` | Builds the catalog at a commit, with every builder change and gate since the predecessor's release 3 |
| `build_v12.py` | Authority IDs, Getty AAT terms, roles and media for works and agents; `build_r4.py` imports it |
| `build_b3.py` | Turns `build_r4.py`'s output into version 1 of every subject on the registry |
| `build_rel17.py` | Compares each subject with its current version on the registry and writes the release |
| `check055.py` | Runs toolkit v0.7.2's profile checker in a process of its own |
| `sha_check.py` | Checks every SHA-256 a payload gives beside a file reference against the bytes it names |
| `ipfs_fetch.py` | Reads third-party IPFS files that the SHA-256 check left unresolved, and keeps only their SHA-256 |
| `review_checks.py` | Checks dates, dropped fields, references, hashes, GitHub addresses and CIDs from the written files alone |
| `rel17_checks.py` | The release's gates on the file index, GitHub addresses, the predecessor's address, the manifest and the plan |
| `fileindex.mjs` | Writes the local file index and checks it with the toolkit's verifier |
| `unixfs.py` | UnixFS CIDs as the 6529 IPFS add endpoint makes them (CIDv1, raw leaves, 1 MiB chunks) |
| `aat_terms.json` | The Getty AAT terms the build uses, each checked on Getty's SPARQL endpoint |
| `blocktimes.json`, `chainfacts.json` | Cached mainnet block times and transaction facts, so the build reads the chain only for new ones |
| `reviewed-external-cids.json` | The third-party CIDs that pass unresolved, each with its reason |

`museum-b3r17-chain/`:

| File | What it does |
| --- | --- |
| `beta3_state.mjs` | Reads the registry and checks it holds releases 1 to 16 exactly; writes `beta3-state.json` |
| `chain_state.mjs` | Reads the predecessor registry at a finalized block; writes `chain-state.json` |
| `plan_r17.py` | Writes the manifest and one publish call per record with its expected prior version |
| `registrations_r17.mjs` | Lists what the registry must register before the release opens; writes `registrations.json` |

The scripts read the folders beside them as the release 6 copies do
([What the scripts read beside this folder](#what-the-scripts-read-beside-this-folder)), with these differences:

- releases 1 to 16 of the registry as built: `museum-b3/` and `museum-b3r2/` to `museum-b3r16/`, each with
  `build/`, and the `manifest.json` of each in `museum-b3-chain/` and `museum-b3r2-chain/` to
  `museum-b3r16-chain/`;
- `museum-b3r16/r4/doc-ids.json`, release 16's document ID table, in place of release 5's;
- `toolkit-0.7.2/`, tag `v0.7.2` (`bec0b1d`), built (`dist/`, `node_modules/`), in place of `toolkit-0.5.2/` and
  `toolkit-0.5.5-r2/`.

These scripts read eight of the release 6 copies' [settings](#settings), with the same defaults:

- `MUSEUM_TMP` in `build_r17.sh`;
- `MUSEUM_RPC` in `build_r17.sh`, `beta3_state.mjs` and `registrations_r17.mjs`;
- `MUSEUM_ARCHIVE_RPC` in `chain_state.mjs`;
- `MUSEUM_MAINNET_RPC`, `MUSEUM_MAINNET_RPC_ALT`, `MUSEUM_NOTES_DIR` and `MUSEUM_UNRESOLVED_SOURCE_PATHS` in
  `build_r4.py`;
- `MUSEUM_IPFS_GATEWAYS` in `ipfs_fetch.py`.

Only machine-specific values and some comments changed from the copies that ran. Git stores each file with LF line
endings, and five of them were CRLF files: `aat_terms.json`, `blocktimes.json`, `chainfacts.json`, `fileindex.mjs`
and `sha_check.py`. The edits:

- `build_r4.py`: the folder of inputs that held the signed Deed of Gift, a fixed folder on that machine, is
  `MUSEUM_NOTES_DIR`. The list of unresolved source paths, a file in another folder there, is
  `MUSEUM_UNRESOLVED_SOURCE_PATHS`. The two mainnet RPC URLs are `MUSEUM_MAINNET_RPC` and `MUSEUM_MAINNET_RPC_ALT`.
  Adds `import os`. Its comments and messages name those folders by their variables, and one comment no longer
  says who raised its list.
- `build_v12.py`: two comments no longer point to a notes file that is not published.
- `ipfs_fetch.py`: the gateway list is `MUSEUM_IPFS_GATEWAYS`, with the same four gateways in the same order. Adds
  `import os`.
- `build_r17.sh`: `MUSEUM_TMP`'s default, a fixed folder on that machine's D: drive, is the shell's own `TMP` and
  `TEMP`.
- `chain_state.mjs`: the default RPC reads `MUSEUM_ARCHIVE_RPC` first; the usage line says so.
- `beta3_state.mjs`, `registrations_r17.mjs`: the default RPC reads `MUSEUM_RPC` first. An RPC given on the
  command line still comes first.

### Fixes after mainnet release 2

A code review of these scripts after they built mainnet release 2 found the defects below. The catalog's data
reaches none of them. For each fix to a rule of the Python scripts, to the GitHub gate in `build_r17.sh` and to
`registrations_r17.mjs`, [`test_builder_fixes.py`](mainnet/test_builder_fixes.py) has a case that fails under the
old code. The other fixes to `build_r17.sh`, and those to `beta3_state.mjs` and `chain_state.mjs`, have no such
case. The rebuild below ran each of them on paths with no space, `%` or apostrophe: it shows that they still work,
not that the fixed cases do.
Built again at Museum `82a1f2d0` with these fixes, the scripts give the same mainnet release 2: the same five
records, byte for byte, from the same 3,676 catalog payloads. Change 28 still keeps the current version of the 182
re-filed texts. The 21 agents and 3 sets it no longer keeps equal their current versions, so none of them comes out
as a new version.
The release 6 copies in `museum-b3r6/` keep the first, second, fourth and fifth defects as release 6 ran.

- `build_r4.py`, signed statements: the amendment that records a statement must name that statement's own signed
  bytes, SHA-256, signer and signature. A statement ID alone matched the first amendment with that ID, and two
  folders can share one.
- `build_r4.py`, a payment no event records yet: the funding transfer names the wallet the chain says sent it. With
  a linked amendment, that wallet can be another than the signer's.
- `build_r4.py`, vote tallies: each tally, and each API answer it cites, must have the SHA-256 the reviewed manifest
  lists for it. The review covered the manifest's own bytes.
- `build_r4.py`, relations on the Museum's tombstone list: one is retired whenever the registry holds it as active
  and no source at the commit makes it. That holds even when the predecessor registry's release 2 payloads, which the
  build starts from, hold it. It holds as well when the build only carries the relation forward, in a new version
  that points an edge at a merged subject's survivor or names its sources by IPFS CID. A relation on the list that a
  source at the commit still makes stops the build. The Museum's own migration refuses that state, and the builder
  neither retires the relation nor keeps it active.
- `build_r4.py`, a creator role an earlier version carried: the photographer term comes back only on a photograph
  its artist made, not on a found photograph.
- `build_v12.py`: the release-1 medium wording matches as a whole word: photograph, photographs or photographic.
  "Photography" no longer passes as a photograph.
- `build_rel17.py`, change 28: a superseded subject keeps its current version only when its successor names it in
  `supersedes`, as a re-filed text's successor does. A merged agent or set keeps the build's payload, so a change to
  it is published, and the equality gate compares the catalog with that payload. For a text that change 28 keeps,
  the gate compares the catalog with the kept version, not with the build's payload from before change 28. At
  `82a1f2d0`, 8 of the 182 kept texts have that payload built from the file that now holds their successor's text,
  and such a gate would fail them.
- `build_rel17.py`, title bases: a leaf that names the Museum repository on GitHub must carry the value the build's
  own rewrite gives it. That value is an IPFS address with any `#` fragment, or a `ni:` hash, and never a GitHub
  address. The rewrite reads a `main` ref and a path gone at its commit as it does in the rest of the payload. The
  comparison skipped such URIs.
- `build_r4.py`, a citation of a path gone at its commit: the bytes come from the last commit in that commit's own
  history that held the path, never from another branch.
- `build_r4.py`, the Deed of Gift: the `MUSEUM_NOTES_DIR` copy of the signature record is needed only when the
  Museum tree has no complete `signature.json` beside the signed bytes.
- `build_b3.py`, `build_rel17.py`: a run that stopped between the two renames left the last good build only in
  `out.old`. The next run puts it back before it moves anything.
- `build_r17.sh`: the GitHub gate stops when grep cannot read a folder, where it read exit 2 as a clean scan. Three
  Python one-liners take their paths as arguments, so a path with an apostrophe works.
- `beta3_state.mjs`, `chain_state.mjs`, `registrations_r17.mjs`: Node's `url` module turns the folder and the
  toolkit's modules into file paths and URLs, so a path with a space or `%` works. `registrations_r17.mjs` removes
  an earlier `registrations.json` before it loads the toolkit or reads anything, so that a run that fails leaves
  none.
- `plan_r17.py`: an earlier `plan.json` goes before the new manifest is written.
- `current.py`, `rel17_checks.py`: a docstring and a message now say what the code does.

### Authority of Wave decisions

`museum-b3r17/build_r4.py` builds Wave decisions without `body.authority`. The [PRV_DECISION definition](https://github.com/6529-Collections/6529-provenance-app/blob/main/profile/docs/families/PRV_DECISION.md) defines that optional field as the policy or mandate the decision rests on. The builder keeps each Museum record's `references`, in their original order, in `ext.6529networkmuseum.references`. Accessions and authorisations keep the authority links that their own records name.

`museum-b3r17/review_checks.py` accepts the removal of an authority that the earlier builder took from the first governance reference, provided that both versions keep the same references and those references match the Museum source. It still rejects other unexplained removals. The `WaveDecisionAuthority` and `WaveDecisionAuthorityReview` tests in [`test_builder_fixes.py`](mainnet/test_builder_fixes.py) run the decision builder and the review check on small inputs.

## Repository records and registry versions

A repository record's `record_version` and a subject's version number on the registry are independent; the
[catalogue model](../../docs/catalogue-model.md#record-versions) says how they relate. `build_rel6.py` compares
each subject's payload at the commit with the subject's newest version on the registry. It publishes the next
version only when they differ, leaving out `revision` and the commit stamp the builder puts on a record it dates at
the Museum commit. Each release header names the Museum commit it was built from, as in the table above.

## Steps

You need the folders listed under [What the scripts read beside this folder](#what-the-scripts-read-beside-this-folder),
and these programs. The machine that ran release 6 is a Windows host with Git Bash, Windows PowerShell 5.1,
Python 3.12.10 (pycryptodome 3.23.0, eth-abi 5.2.0, eth-keys 0.7.0, rfc8785 0.1.4), Node.js 24.16.0, Git and
Foundry 1.7.1 (`forge`, `cast`, `anvil`). `dryrun_rel6.sh` uses Git Bash's `pwd -W` to pass Windows paths to Python
and Node.

1. Run the dry run from `museum-b3r6/` in Git Bash, with the Museum commit and the release's reason notes:

   ```bash
   ./dryrun_rel6.sh 2cdd78adbf16668ece4699b126800b55332ec503 reasons-pr123.json
   ```

   It pins, uploads, signs and sends nothing, and stops with a non-zero exit at the first failed gate. In order:

   - It checks that the toolkit checkout is at `1a749345783246e27b9795269459558f5f6ab036` (tag `v0.5.5`), fetches
     `main` into the bare clone `src/`, and resolves the commit. `needed_commits.py` exits 1 if the clone lacks a
     commit that an earlier release's file lists name, and keeps each such commit on a `refs/keep/` ref.
   - `beta3_state.mjs` reads the registry at the finalized block, checks that it holds releases 1 to 5 exactly
     against their payloads, and writes `beta3-state.json`. `verify_release.py` runs toolkit v0.5.5's
     `verify-release.mjs` for releases 5 (with `--files`), 4, 3, 2 and 1 at that block, with `gateway.mjs` serving
     the local bytes by CID.
   - `chain_state.mjs` reads the predecessor registry at a finalized block, and `current.py` compares it with the
     local payloads of that registry's releases 1 to 3.
   - `build_r4.py` builds the catalog at the commit into `r4/`, and `ipfs_fetch.py`, `sha_check.py` and
     `review_checks.py` check it. `build_b3.py` turns that build into version 1 of every subject on the current
     registry (`b3/`). `build_rel6.py` compares each subject with its current version and writes release 6 into
     `build/`. After each build the script stops if a payload names the Museum's GitHub repository.
     `fileindex.mjs` writes the local file index and checks it with the toolkit's `verifyFileIndex`.
   - `plan_r6.py --draft` writes `manifest.json` and `plan.json` in `museum-b3r6-chain/`. When the catalog at the
     commit equals what the registry holds, `rel6_checks.py` runs and the dry run ends with exit 0. Otherwise
     `registrations_r6.mjs` lists any registration the release needs, `rel6_checks.py` runs release 6's gates, and
     `exports_rel6.mjs` with the toolkit's `scripts/standards-schemas.mjs` checks the Linked Art, IIIF, LIDO and
     PREMIS exports against their official schemas.
   - `sim_r6.py` simulates every publish on Sepolia with `eth_simulateV1`. `batches_r6.py` packs the batches,
     builds each Safe transaction and its hash, and simulates each batch. `full_sim_r6.py` simulates the whole
     release, seal included, in one request. `fork_sim_r6.py` runs every Safe transaction on an Anvil fork
     through the Safe, then verifies releases 1 to 6 on the fork.
   - `pin_r6.py dryrun` checks every file, folder and payload CID against its bytes and counts what no earlier
     release pinned.

   The last lines name the commit. For release 6, `pin_r6.py dryrun` printed `6402 files (406,963,348 bytes, every
   CID checked; 11 not pinned before, ...)`, followed by `== dry run done at
   2cdd78adbf16668ece4699b126800b55332ec503; nothing pinned, signed or sent`.

2. Pin the release from `museum-b3r6-chain/`, one step at a time:

   ```bash
   python -X utf8 pin_r6.py files
   python -X utf8 pin_r6.py folders
   python -X utf8 pin_r6.py index
   python -X utf8 pin_r6.py payloads
   python -X utf8 pin_r6.py manifest
   python -X utf8 pin_r6.py check
   ```

   `files` writes `../museum-b3r6/build/file-index.json` and stops if it differs from the local index. `index`
   stops unless the index's CID is `plan.json`'s `rootCid`, and `manifest` unless the manifest's raw CID is
   `plan.json`'s `manifestCid`. Each step stops when the add endpoint returns a CID other than the one the bytes
   give. `pinned.json` records each pin by SHA-256, so a rerun sends only bytes not pinned before. `check` fetches
   every pinned item back from `MUSEUM_IPFS_GATEWAY` and exits 1 on a mismatch.

3. Build the Safe transactions and their hashes from `museum-b3r6-chain/`:

   ```bash
   python -X utf8 batches_r6.py pack
   python -X utf8 batches_r6.py safetxs
   python -X utf8 batches_r6.py hashes
   ```

   `pack` writes `batches.json` from `plan.json` and `sim.json`, and `safetxs` writes `safetxs.json`. `hashes`
   reads the Safe's nonce from the chain and writes `safetx-hashes.json`. For release 6 it gave nonce 243 and 244
   with the SafeTx hashes in the table above.

4. Sign and send from `museum-b3r6-chain/` in Windows PowerShell:

   ```powershell
   $env:MUSEUM_SIGNER_MODULE = 'C:\path\to\Signer.psm1'
   $env:MUSEUM_SAFE_SIGNERS = 'first-owner,second-owner'
   $env:MUSEUM_DEPLOYER_SIGNER = 'deployer'
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\supervise_r6.ps1
   ```

   `supervise_r6.ps1` runs `run_r6.ps1` up to 20 times and writes `run.log`. After a run that stops before it
   broadcasts, such as on an RPC error, it waits 20 s and starts again. When a transaction reverts on chain it
   stops with exit 2, and after 20 failed runs with exit 3. `run_r6.ps1` first checks the chain and the files. It
   stops unless the chain is Sepolia (11155111), the registry has the beta.3 code hash, the Safe owns it, and it is
   not frozen. It also stops unless `plan.json` is a release-6 plan with records and `pinned.json` holds
   `plan.json`'s `rootCid`. Then, for each Safe transaction that `batches_r6.py next` names, it
   has the two owners sign the hash, writes the `execTransaction` calldata to `exec-N.hex`, and sends it from the
   deployer with `forge script script/ExecFile.s.sol:ExecFile`. Each receipt goes to `live-log.jsonl`. Each
   step reads the chain first, so a stopped run resumes. For release 6, `run.log` ends with the two
   transactions, `done` and `SUPERVISOR: done`.

5. Verify the release at a finalized block from the toolkit checkout (`toolkit-0.5.5-r2`):

   ```bash
   REGISTRY=0xD21b24aE64D82685B0752db11Fe6af473999A55C RELEASE=6 node examples/verify-release.mjs --files
   ```

   Without `BLOCK` it reads the finalized block. `RPC_URL` defaults to PublicNode's Sepolia endpoint, and
   `IPFS_GATEWAYS` replaces the toolkit's default gateways. It exits 1 on any mismatch or failed fetch, and
   prints `OK` when the release checks.

`make_rel7.py` starts the next release. It copies the release-6 scripts into `museum-b3r7/` and
`museum-b3r7-chain/` with the bare clone and the IPFS cache, renames each one for release 7, and edits it so that
release 6 joins the baseline. It stops if either folder exists, or if a text it expects to replace is missing.

## Scripts

`museum-b3r6/`, the build side:

| File | Step | What it does |
| --- | --- | --- |
| `dryrun_rel6.sh` | 1 | Runs the dry run in the order above |
| `needed_commits.py` | 1 | Checks the bare clone holds every commit the earlier releases' file lists name, and keeps each on a ref |
| `current.py` | 1 | Compares the predecessor registry with the payloads of its releases 1 to 3; writes `current.json` |
| `build_r4.py` | 1 | Builds the catalog at a commit as profile V1.2, with every builder change and gate since the predecessor's release 3 |
| `build_v12.py` | 1 | Authority IDs, Getty AAT terms, roles and media for works and agents; `build_r4.py` imports it |
| `build_b3.py` | 1 | Turns `build_r4.py`'s output into version 1 of every subject on the current registry |
| `build_rel6.py` | 1 | Compares each subject with its current version on the registry and writes release 6 |
| `check055.py` | 1 | Runs toolkit v0.5.5's profile checker in a process of its own |
| `sha_check.py` | 1 | Checks every SHA-256 a payload gives beside a file reference against the bytes it names |
| `ipfs_fetch.py` | 1 | Reads third-party IPFS files that the SHA-256 check left unresolved, and keeps only their SHA-256 |
| `review_checks.py` | 1 | Reviewer's checks from the written files alone: dates, dropped fields, references, hashes, GitHub addresses, CIDs |
| `rel6_checks.py` | 1 | Release 6's gates on the file index, GitHub addresses, the predecessor's address, the manifest and the plan |
| `fileindex.mjs` | 1 | Writes the local file index and checks it with the toolkit's verifier |
| `exports_rel6.mjs` | 1 | Runs the toolkit's Linked Art, IIIF, LIDO and PREMIS exporters over the catalog after release 6 |
| `unixfs.py` | 1, 2 | UnixFS CIDs as the 6529 IPFS add endpoint makes them (CIDv1, raw leaves, 1 MiB chunks) |
| `fieldmap.py` | none | Writes the field map with one example payload per kind into the notes folder |
| `aat_terms.json` | 1 | The Getty AAT terms the build uses, each checked on Getty's SPARQL endpoint |
| `blocktimes.json`, `chainfacts.json` | 1 | Cached mainnet block times and transaction facts, so the build reads the chain only for new ones |
| `reasons-pr123.json` | 1 | Release 6's reasons and summaries for its republished subjects (`build_rel6.py --reasons`) |

`museum-b3r6-chain/`, the chain side:

| File | Step | What it does |
| --- | --- | --- |
| `beta3_state.mjs` | 1 | Reads the registry and checks it holds releases 1 to 5 exactly; writes `beta3-state.json` |
| `chain_state.mjs` | 1 | Reads the predecessor registry at a finalized block; writes `chain-state.json` |
| `verify_release.py` | 1 | Runs toolkit v0.5.5's `verify-release.mjs` against `gateway.mjs` |
| `gateway.mjs` | 1 | Serves local builds' bytes by CID on 127.0.0.1, for the dry run's checks |
| `plan_r6.py` | 1 | Writes the manifest and one publish call per record with its expected prior version |
| `registrations_r6.mjs` | 1 | Lists what the registry must register before the release opens; writes `registrations.json` |
| `sim_r6.py` | 1 | Simulates every publish on Sepolia with `eth_simulateV1`; writes `sim.json` |
| `batches_r6.py` | 1, 3, 4 | Packs batches, builds Safe transactions, hashes and calldata, simulates batches, names the next transaction |
| `full_sim_r6.py` | 1 | Simulates the whole release, seal included, in one `eth_simulateV1` request |
| `fork_sim_r6.py` | 1 | Runs every Safe transaction on an Anvil fork through the Safe, then verifies releases 1 to 6 |
| `pin_r6.py` | 1, 2 | Pins files, folders, the file index, payloads and the manifest on 6529 IPFS, and reads them back |
| `supervise_r6.ps1` | 4 | Runs `run_r6.ps1` until the release is sealed or a transaction reverts |
| `run_r6.ps1` | 4 | Signs each Safe transaction with two owners and sends it from the deployer |

In this folder, [`make_rel7.py`](make_rel7.py) writes the next release's copies, and
[`doc-ids.json`](doc-ids.json) is the document ID register.

## The document ID register

`doc-ids.json` is the table that maps each repository path the catalog publishes as a text to its subject,
`6529NM-DOC-nnnn`. It holds 573 paths in `ids`, numbered from `6529NM-DOC-0001` to `6529NM-DOC-0595`. `superseded`
maps 22 old IDs to the IDs that replaced them when a text changed kind, and `withdrawn` lists the 3 IDs whose texts
the catalog no longer publishes. `build_r4.py` starts from the predecessor's release 3 table and keeps every
number of the previous release's table. It gives a new path the number after the highest one in use. It never
re-sorts. A subject's ID is the Keccak-256 hash of the namespace, record type and local ID (`subject_id` in
`build_r4.py`), so a renumbered path would become a new subject, and its old number would name another text.
Two Keys and Gates amendments under `records/programs/` took `6529NM-DOC-0593` and `6529NM-DOC-0594` in release 3.
In release 6, `docs/the-museum-of-the-network.md` sorts before them and took `6529NM-DOC-0595`. This copy is the
table release 6's build wrote to `museum-b3r6/r4/doc-ids.json`: release 5's table with that one path added.
Release 7's build reads it from that path.

## What the scripts read beside this folder

The scripts find each other through the parent of their own folder, so every folder below sits beside
`museum-b3r6/` and `museum-b3r6-chain/`, as on the machine that ran release 6. None of them is published here.
You can fetch the payloads and manifests of every earlier release from IPFS by the CIDs the registry holds. Each
release header names its manifest CID and the CID of its file index, and each version names its payload's CID.
Toolkit v0.5.5's `verify-release.mjs` fetches them that way.

| Folder | What it holds |
| --- | --- |
| `museum-b3r6/src/` | A bare clone of this repository, with a `refs/keep/` ref for each commit an earlier release's file lists name |
| `museum-b3r6/ipfs-cache/` | `sha256.json`, the SHA-256 of each third-party IPFS file the build cites, written by `ipfs_fetch.py` |
| `museum-b3/`, `museum-b3r2/` to `museum-b3r5/` | Releases 1 to 5 of the current registry as built: `build/` with `records.json`, `payloads/`, `files.json`, `folders.json` and `file-index.json`; `museum-b3r5/r4/doc-ids.json` is release 5's document ID table |
| `museum-b3-chain/`, `museum-b3r2-chain/` to `museum-b3r5-chain/` | Each of those releases' `manifest.json`, `plan.json` and `pinned.json` |
| `museum-v11/`, `museum-v12/` | Releases 1 and 2 of the predecessor registry: `records.json` and `payloads/` of each, and `museum-v12/pinned.json`; `museum-v11/pin_payloads.py` holds the pin request (`post`, `LIMIT`) |
| `museum-r3/` | Release 3 of the predecessor registry: `build/` with its records, payloads, file lists, file index and document ID table |
| `museum-r3-chain/` | That release's `pinned.json`, and `pin_folder.py`, the request that pins a folder |
| `museum-profile/` | The predecessor's release-1 builder (`build.py`, read for its document kinds) and its `doc-ids.json` |
| `museum-wave/` | `decisions.json`, the Museum Wave's decisions read on 29 November 2026; the build only compares them, and skips them when missing |
| `pin-catalog/` | `files/`, the bytes the predecessor's first pins kept, by CID; its `pinned.json` and `index.json` |
| `toolkit-0.5.2/` | [6529-provenance-app](https://github.com/6529-Collections/6529-provenance-app) at tag `v0.5.2` (`aae18e9`); `build_r4.py` uses its profile checker |
| `toolkit-0.5.5-r2/` | 6529-provenance-app at tag `v0.5.5` (`1a74934`), built (`dist/`, `node_modules/`) |
| `prov-deploy-beta1/` | The sender: a Foundry project with forge-std and solc 0.8.37, such as a checkout of [6529-provenance](https://github.com/6529-Collections/6529-provenance), with `script/ExecFile.s.sol` below |
| `notes/` | `deed-of-gift-signature.json`, read on every build, and `deed-of-gift-signed-message.txt`, read when the commit lacks the deed; `unresolved-source-paths.txt`, optional |

`build_r4.py` reads `notes/deed-of-gift-signature.json` with the keys `signature`, `signer_address`,
`message_sha256`, `message_utf8`, `signed_on`, `published` and `lots`. The repository holds the same signed deed in
[`evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/`](../../evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/):
`message_utf8` is the text of `signed-message.txt`, and `published` is `signature.json`'s `published_verification`.
Release 6 also read `unresolved-source-paths.txt`, the website's list of cited repository paths missing from the
file index (one tab-separated path, citing record and release per line). The build adds each path to the files it
indexes, so a rerun without it can index fewer files.

`run_r6.ps1` sends each transaction with this script in the sender folder:

```solidity
// SPDX-License-Identifier: Apache-2.0
pragma solidity 0.8.37;

import {Script} from "forge-std/Script.sol";

/// Sends a prepared Safe execTransaction calldata file to the Safe. Local tooling, not committed.
contract ExecFile is Script {
    function run(address safe, string calldata path) external {
        bytes memory data = vm.parseBytes(vm.readFile(path));
        vm.startBroadcast();
        (bool ok, bytes memory ret) = safe.call(data);
        vm.stopBroadcast();
        require(ok && ret.length == 32 && abi.decode(ret, (bool)), "execTransaction failed");
    }
}
```

## Settings

Each setting is an environment variable. Unset, it takes the default, which is the value release 6 ran with
unless the default names a folder.

| Variable | Read by | Default |
| --- | --- | --- |
| `MUSEUM_TMP` | `dryrun_rel6.sh` | The shell's `TMP` and `TEMP`, else `/tmp` |
| `MUSEUM_RPC` | `dryrun_rel6.sh`, `beta3_state.mjs`, `registrations_r6.mjs`, `batches_r6.py`, `sim_r6.py`, `full_sim_r6.py`, `fork_sim_r6.py` (the fork's upstream), `run_r6.ps1` | `https://ethereum-sepolia-rpc.publicnode.com` |
| `SIM_RPC` | `dryrun_rel6.sh`, which passes it as `MUSEUM_RPC` to the `eth_simulateV1` steps | `https://ethereum-sepolia-rpc.publicnode.com` |
| `MUSEUM_ARCHIVE_RPC` | `chain_state.mjs`, which needs a node that serves older state | `https://sepolia.gateway.tenderly.co` |
| `MUSEUM_MAINNET_RPC` | `build_r4.py`, for block times and transaction facts the cache files lack | `https://ethereum-rpc.publicnode.com` |
| `MUSEUM_MAINNET_RPC_ALT` | `build_r4.py`, tried in turn with `MUSEUM_MAINNET_RPC` for transaction facts | `https://rpc1.6529.io` |
| `MUSEUM_IPFS_GATEWAYS` | `ipfs_fetch.py`, comma-separated, tried in order | `https://ipfs.io/ipfs/,https://dweb.link/ipfs/,https://gateway.pinata.cloud/ipfs/,https://media.6529.io/ipfs/` |
| `MUSEUM_IPFS_GATEWAY` | `pin_r6.py` (read-back), `exports_rel6.mjs` (content URLs in the exports) | `https://media.6529.io/ipfs/` |
| `MUSEUM_NOTES_DIR` | `build_r4.py`, `fieldmap.py` | `notes/` in this folder |
| `MUSEUM_UNRESOLVED_SOURCE_PATHS` | `build_r4.py` | `unresolved-source-paths.txt` in `MUSEUM_NOTES_DIR` |
| `MUSEUM_V12_PROFILE_DIR` | `build_v12.py` when run alone; under `build_r4.py` the toolkit v0.5.2 checker is already loaded | `6529-provenance-app/profile/` in this folder |
| `MUSEUM_CHAIN_DIR` | `run_r6.ps1`, `supervise_r6.ps1` | The scripts' own folder |
| `MUSEUM_SENDER_REPO` | `run_r6.ps1` | `prov-deploy-beta1/` in this folder |
| `MUSEUM_SIGNER_MODULE` | `run_r6.ps1` | `Signer.psm1` in `museum-b3r6-chain/` |
| `MUSEUM_SAFE_SIGNERS` | `run_r6.ps1`: the signer names of two Safe owners, comma-separated, sorted by owner address | None; the script stops when it is unset |
| `MUSEUM_DEPLOYER_SIGNER` | `run_r6.ps1`: the deployer's signer name | None; the script stops when it is unset |
| `CHUNK` | `sim_r6.py`: publishes per `eth_simulateV1` request | `480` |

`run_r6.ps1` imports the signer module, which is not published, and calls two of its functions.
`Invoke-Tool NAME ARGS` runs a program and returns its output. `Invoke-Signed SIGNER NAME ARGS` runs a program with
the key that `SIGNER` names and returns its output. `run_r6.ps1` uses `Invoke-Signed` for
`cast wallet sign --no-hash` with each owner and for `forge script ... --broadcast` with the deployer. The scripts
here pass only signer names; the module holds the keys.

`pin_r6.py` pins through `pin_payloads.post` (in `museum-v11/`) and `pin_folder.pin` (in `museum-r3-chain/`).
Each sends a multipart POST to the 6529 IPFS add endpoint,
`https://api-ipfs.6529.io/api/v0/add?cid-version=1&raw-leaves=true&chunker=size-1048576&pin=true`, with a content
type and a user agent as its only headers, and no credential. `pin_r6.py` checks each CID the endpoint returns against the CID the bytes give.

## Network access and the fetch guard

[`scripts/check_fetch_guard.py`](../../scripts/check_fetch_guard.py) fails any Python file in the repository that
reaches the network other than through [`scripts/safe_fetch.py`](../../scripts/safe_fetch.py). That module caps each
request and response at 1 MiB (1,048,576 bytes), admits only HTTPS on port 443, and rejects local hosts. The
scripts here read Ethereum mainnet and Sepolia over JSON-RPC, read IPFS gateways and write to the 6529 IPFS add
endpoint, and run simulations and verification. Some of that runs against an Anvil fork and a local gateway on
127.0.0.1. They also move files larger than 1 MiB: release 6's file index has 1,548,528 bytes, and its largest new
file 18,093,207 bytes. So the guard exempts `tools/registry-release/`, compared by exact path parts, beside
`scripts/safe_fetch.py`, and nothing else. [`tests/test_fetch_guard_exemption.py`](../../tests/test_fetch_guard_exemption.py)
fails if the list of exempt paths changes.

These tools never run in CI or in the record checks. The same guard fails any Python file outside this folder that
imports one of its modules or adds it to `sys.path` or `PYTHONPATH`. It also fails one that loads or runs a file
here through `importlib`, `runpy`, `exec` or a process.

## What was checked

On the published copies, every Python file parses, `node --check` passes on every `.mjs` file, `bash -n` passes
on `dryrun_rel6.sh`, and the PowerShell parser reports no error in the two `.ps1` files. `make_rel7.py`, run on a
copy of this folder with empty `src/` and `ipfs-cache/` folders, applied every replacement it requires and wrote
the release 7 folders. Step 5's command without `--files` ran on 6 December 2026 at the finalized block
12,283,164 and printed `OK`, with all 65 versions of release 6 matching. The dry run, the pins and the signing were
not run from this folder: they need the folders above and network access. The other release 6 figures come from
that run's logs.

## Changes

Only machine-specific values changed; every other line is as release 6 ran. Git stores each file with LF line
endings. Unchanged: `aat_terms.json`, `blocktimes.json`, `build_b3.py`, `build_rel6.py`, `chainfacts.json`,
`check055.py`, `current.py`, `fileindex.mjs`, `needed_commits.py`, `reasons-pr123.json`, `rel6_checks.py`,
`review_checks.py`, `sha_check.py` and `unixfs.py` in `museum-b3r6/`; `batches_r6.py`, `fork_sim_r6.py`,
`gateway.mjs`, `plan_r6.py`, `sim_r6.py` and `verify_release.py` in `museum-b3r6-chain/`; and `doc-ids.json`,
copied from `museum-b3r6/r4/doc-ids.json`.

- `museum-b3r6/build_r4.py`: the notes folder, a fixed folder on that machine, is `MUSEUM_NOTES_DIR`. The list of
  unresolved source paths, a file in a second notes folder there, is `MUSEUM_UNRESOLVED_SOURCE_PATHS`. The two
  mainnet RPC URLs are `MUSEUM_MAINNET_RPC` and `MUSEUM_MAINNET_RPC_ALT`. Adds `import os`.
- `museum-b3r6/build_v12.py`: the profile folder, an absolute path to a toolkit checkout, is
  `MUSEUM_V12_PROFILE_DIR`. Adds `import os`.
- `museum-b3r6/fieldmap.py`: the output file in the notes folder is `release3-field-map.md` in
  `MUSEUM_NOTES_DIR`. Adds `os` to the imports.
- `museum-b3r6/ipfs_fetch.py`: the gateway list is `MUSEUM_IPFS_GATEWAYS`, with the same four gateways in the same
  order. Adds `import os`.
- `museum-b3r6/exports_rel6.mjs`: the gateway URL, in three places, is `MUSEUM_IPFS_GATEWAY`.
- `museum-b3r6/dryrun_rel6.sh`: `MUSEUM_TMP`'s default, a fixed folder on that machine's D: drive, is the shell's
  own `TMP` and `TEMP`.
- `museum-b3r6-chain/run_r6.ps1`: the RPC default reads `MUSEUM_RPC` first. The signer module's path, the
  scripts' folder and the sender repository, absolute paths on that machine, are `MUSEUM_SIGNER_MODULE`,
  `MUSEUM_CHAIN_DIR` and `MUSEUM_SENDER_REPO`. The owners' and the deployer's signer names are
  `MUSEUM_SAFE_SIGNERS` and `MUSEUM_DEPLOYER_SIGNER`. Added lines stop the script before it reads the chain
  unless `MUSEUM_SAFE_SIGNERS` names two signers and `MUSEUM_DEPLOYER_SIGNER` is set.
- `museum-b3r6-chain/supervise_r6.ps1`: the scripts' folder, an absolute path on that machine, is
  `MUSEUM_CHAIN_DIR`.
- `museum-b3r6-chain/chain_state.mjs`: the default RPC reads `MUSEUM_ARCHIVE_RPC` first; the usage line says so.
- `museum-b3r6-chain/beta3_state.mjs`, `museum-b3r6-chain/registrations_r6.mjs`: the default RPC reads
  `MUSEUM_RPC` first. An RPC given on the command line still comes first.
- `museum-b3r6-chain/full_sim_r6.py`: the default RPC reads `MUSEUM_RPC` first. Adds `import os`. As run, it
  ignored the `MUSEUM_RPC` that `dryrun_rel6.sh` sets to `SIM_RPC`; both defaults are the same endpoint.
- `museum-b3r6-chain/pin_r6.py`: the read-back gateway is `MUSEUM_IPFS_GATEWAY`. Adds `os` to the imports.
- `make_rel7.py`: drops the three replacements it required for machine paths: the `MUSEUM_TMP` default in
  `dryrun_rel6.sh` and the folder paths in `run_r6.ps1` and `supervise_r6.ps1`. With the settings above, the
  release 7 copies need none.
