# The registry release pipeline, published (6 December 2026)

The changes are on branch `claude/r7-pipeline`, from `main` at `d54f26e3`, rebased on `b5f884e0`. They publish the
scripts that built, pinned, signed, sent and verified release 6 of the Museum catalog on the Sepolia registry
`0xD21b24aE64D82685B0752db11Fe6af473999A55C`, sealed on 6 December 2026 from Museum commit `2cdd78ad`.

## What is in tools/registry-release/

- `museum-b3r6/` (20 files) and `museum-b3r6-chain/` (13 files), with the names and relative layout they ran
  with, since the scripts find each other through the parent of their own folder.
- `make_rel7.py`, which writes release 7's copies from release 6's.
- `doc-ids.json`, the `6529NM-DOC-nnnn` register release 6's build wrote: 573 paths, 22 superseded IDs, 3
  withdrawn IDs.
- `README.md`: the steps in order, each script, the folders the scripts read beside this one, the settings, the
  signer module's interface, the sender's `ExecFile.s.sol`, the register, and a Changes list. It links
  the catalogue model's section on record versions for how a `record_version` relates to a registry version.

Only machine-specific values changed, each into an environment variable with a documented default: three absolute
folders and a temporary-folder default, the signer module's path, three signer names, the mainnet, Sepolia and
archive RPC URLs, and the IPFS gateway URLs. `make_rel7.py` drops the three replacements it required for machine
paths. The README's Changes section lists every edit file by file. The 6529.io and api.6529.io URLs left in
`build_r4.py` are citations the build writes into payloads, not endpoints it calls, so they stay.

## The fetch guard

`scripts/check_fetch_guard.py` now exempts `tools/registry-release/`, compared by exact path parts, beside
`scripts/safe_fetch.py`, and nothing else. `tests/test_fetch_guard_exemption.py` pins `EXEMPT_PATHS` to those two
paths and checks a network call at 15 locations. The 4 inside the two exempt paths pass. The other 11 fail, among
them `tools/registry-release-extra/`, `tools/Registry-Release/` and `other/tools/registry-release/`.

The guard also fails any Python file outside the folder, `scripts/safe_fetch.py` included, that reaches back into
it:

- an import of a pipeline module (the 21 published names, plus the stem of every `.py` file in the folder), of a
  release folder name, or of a top-level `tools` package;
- a call that changes `sys.path` or `PYTHONPATH`, loads a module or file (`importlib`, `imp`, `runpy`, `site`,
  `__import__`, `exec`, `compile`, `eval`) or starts a process, whose arguments name the folder, a release folder
  or a pipeline module, directly or through a name assigned in the same module.

Its limit: a path handed to a function as a parameter is not followed into the function. No Python file outside
the folder has a pipeline module's name; a test keeps it so.

## The Casey package pins the guard's hash

`evidence/casey-reas-collection-snapshots/package-manifest.json` records the SHA-256 of
`scripts/check_fetch_guard.py` twice: as `pr7_safety_dependency.fetch_guard_module_sha256` and in its inventory of
external sources. `scripts/verify_casey_snapshot_package.py` fails when the file no longer has that hash. The
manifest was rebuilt with `scripts/build_casey_package_manifest.py` and the commits it records (source snapshot
`820f4bb6`, acquisition `48cd2fbf`). Only the guard's hash and size changed, and `latest-run.json`'s pointer to the
manifest, as when `bootstrap_validate.py` changed in #74. The accession records cite the package manifest at commit
`bf70ba3f`, so they are unchanged.

## Scans

The secret and machine-path scan of the folder found no secret, key file path, credential value or private
credential name after the edits. Its hits are Museum record words (authorization, authority, author), NFT
`token` and the build's `TOKEN_RE`, and the old machine paths, which the edits removed. The 64-hex scan found seven
mainnet transaction hashes in `chainfacts.json` and the registry's runtime code hash, used twice. Neither stands
next to a key word.

## Open

- `unresolved-source-paths.txt`, a notes-folder input release 6 read, is not published; a rerun without it can
  index fewer files.
- The pipeline was not re-run from the published copy: it needs the earlier releases' folders and network access.
