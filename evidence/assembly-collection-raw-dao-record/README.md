# Hugo Faz's record of The Assembly Collection, and its verification

Hugo Faz's record of how RAW DAO built, governed and sold the collection whose works reached the Museum as
accession 6529NM.2026.007. It gives each work's entry to RAW's vault, its price, the vote or committee that chose it,
its exit and its path to the Museum, and every RAW DAO Snapshot vote. Hugo Faz (HugoFaz in the 6529 network), a
member of RAW DAO who took part in building the collection, made it as witness, organiser and reviewer, from the
Ethereum chain, Snapshot and dated public texts. He delivered it in the Museum Wave on 8 December 2026.

The package keeps the record byte for byte, the Wave drops that delivered and answered it, and the Museum's
verification of it against the chain and Snapshot.

## Files

- `record/843ff9b96da5ffe8810002bc3a1a538b6d2c4284/`: the 22 files of `hugofaz-art/assembly-collection-record` at
  that commit, read through the GitHub API on 9 December 2026 from 19:48:25 to 19:48:34 UTC. For each file the
  manifest gives its git blob SHA-1, recomputed from the bytes kept here. The 13 Python scripts in `method/scripts/`
  are kept as `.py.txt`, so that nothing in the Museum's repository can import or run them. The Museum did not run
  them.
- `wave/drops/`: four drops in the 6529 Network Museum Wave, as `GET /api/v2/drops/<drop>` returned them without
  signing in:
  - `695610bd-…`, HugoFaz, 8 December 2026, 12:13 UTC: the record's delivery.
  - `97a13acf-…`, lavalette, 9 December 2026, 14:41 UTC: Shane Lavalette of Assembly, on the record.
  - `625bf9ea-…`, HugoFaz, 9 December 2026, 16:26 UTC, and `9b205254-…`, punk6529, 19:16 UTC: its acknowledgement.
- `verification/verification.md`: what was checked, how, and the result, with the discrepancies found.
- `verification/results/`: one file per check, each written by one of the scripts. `discrepancy-checks.json`,
  `scan-analysis.json` and `liquidation-check.json` hold the values the discrepancies and the essay's other chain
  facts rest on. `nonraw-paths.json` and `raw-paths.json` give each of the 160 works' full transfer history, and
  `raw-custody.json` the custody chain of the 130 that passed through the vault. `raw-paths.json` marks all 130
  `"match": false`: its claim, `onward_path`, begins at the vault's exit, and `compare_raw_custody.py` makes the
  comparison that holds.
- `verification/raw/snapshot/`: the Snapshot hub's answers, read 9 December 2026 from 19:37:02 to 19:37:32 UTC, and
  the queries in `queries.json`. Each answer is kept as its parsed JSON, written again; the bytes are not the hub's.
- `verification/raw/chain/scan-all.ndjson`: the 767 transfer logs to or from the RAW Main Vault, `0xfEaE88…` and
  `0x0371A2B8…` between blocks 13,413,050 and 26,594,754, one JSON log per line.
- `verification/raw/github/`: the git tree of the commit.
- `verification/scripts/`: the Museum's verification scripts, kept as `.py.txt`. They read `https://rpc1.6529.io`, the
  Snapshot hub and Blockscout. They changed after the first run, as the next section says.
- `manifest.json`: the size and SHA-256 of every file, and the source of each file of the record, with its git blob
  SHA-1, and of each drop.

## Running the scripts again

The scripts ran on Python 3.12 with `eth-abi` 5.2 and `eth-hash` 0.8 on `pycryptodome`. Copy this package to a folder
outside the repository, copy the 17 files in its `verification/scripts/` to a folder of their own inside its
`verification/` folder, such as `verification/run/`, drop the `.txt` from each name, and run each from that folder.
The scripts find the package from where `chain.py` sits. They read the record from `record/843ff9b9…/` and write each
check's result to `verification/results/`. They keep a cache in `verification/cache/` and the files one script passes
to another in `verification/work/`; neither folder belongs in the package. In order:

1. `snapshot.py`, then `compare_votes.py` and `vote_claims.py`.
2. `scan_logs.py 13413050 26594754 ../raw/chain/scan-all.ndjson`, then `analyze_scan.py`.
3. `blockscout_txs.py 0x0371A2B84eC5718617D83FC434F4cF0f90F421e4 ../work/operator-txs.json`.
4. `verify_register.py`, `verify_payments.py`, `legs.py` and `verify_path.py`.
5. `verify_nonraw.py`, for the 30 works that never entered the vault, then `verify_nonraw.py raw raw-paths.json` and
   `compare_raw_custody.py` for the 130 that did.
6. `verify_liquidation.py` and `discrepancy_checks.py`. `findblock.py`, given UTC times such as `2025-01-22T00:00`,
   prints the first block at or after each.

The scripts changed after the first run in four ways:

- In all of them, the file paths point into the package; the first run's pointed into the folder it ran in.
- `verify_nonraw.py`: as kept at first, with no argument it selected all 160 works, not the 30 that its first result,
  `nonraw-paths.json`, holds. It now selects the 30 with no argument and the 130 with `raw`, and refuses any other
  argument.
- `verify_liquidation.py`: as first run it printed most of the transactions and wrote no file, and three transactions
  and the Safe, ENS and token readings were made by hand. It now reads them all, the state at block 26,594,754
  included, and writes `liquidation-check.json`.
- `compare_raw_custody.py`: it walks each token's transfers in the order `verify_nonraw.py` wrote them, block and then
  log index, and reports a transfer off the custody chain, or another copy of an edition passing through a holder on
  it.

A run in this order from a copy of the package outside the repository, on 9 December 2026 at 21:49 UTC, used the first
run's cache; `verify_liquidation.py`'s new readings came from the network. It wrote the ten results the first run
wrote as the same JSON, and `liquidation-check.json`, and the same 767 logs in the same order, with CRLF line endings
on Windows. Without that cache, the scripts read Blockscout's lists as they stand on the day of the run. A later
transfer of one of the 160 tokens, or a later transaction of `0x0371A2B8…`, adds to them.

## Result

The register's 506 transaction references, the 1,028 votes, the amounts of the 50 seller payments behind the prices,
and the path of each of the 160 works from mint to the Museum all match. 130 of the 160 works left the RAW Main Vault,
and the other 30 never entered it. Where a figure in the record's essay differs from the chain,
`verification/verification.md` lists it, and Hugo Faz has the list.

The record marks each statement **Proven**, **Inferred** or **Unknown**. In the Museum's object entries a step the
chain documents carries no mark. Every price is marked: the chain shows a payment to a seller, not what it bought,
so a price the record calls Proven is marked as inferred from that one payment. A
decision route the record calls Proven rests on RAW's own posts, which the Museum did not check, and the entries mark
it as RAW's own account. Inferred and Unknown stay inferred and unknown.
