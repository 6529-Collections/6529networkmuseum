# Hugo Faz's record of The Assembly Collection, and its verification

Hugo Faz's record of how RAW DAO built, governed and sold the collection whose works reached the Museum as
accession 6529NM.2026.007. It gives each work's entry to RAW's vault, its price, the vote or committee that chose it,
its exit and its path to the Museum, and every RAW DAO Snapshot vote. Hugo Faz (HugoFaz in the 6529 network), a
member of RAW DAO who took part in building the collection, made it as witness, organiser and reviewer, from the
Ethereum chain, Snapshot and dated public texts. He delivered it in the Museum Wave on 8 December 2026. On
10 December the record was corrected at commit `32b9f324…` in the places the Museum's verification listed, though
one sentence of its summary still gives the earlier count of contributors.

The package keeps the record byte for byte as delivered and as corrected, with the Wave drops that delivered, answered
and corrected it. It adds the Museum's verification of both against the chain, Snapshot and Fingerprints DAO's website.

## Files

- `record/843ff9b96da5ffe8810002bc3a1a538b6d2c4284/`: the 22 files of `hugofaz-art/assembly-collection-record` at
  that commit, read through the GitHub API on 9 December 2026 from 19:48:25 to 19:48:34 UTC. For each file the
  manifest gives its git blob SHA-1, recomputed from the bytes kept here. The 13 Python scripts in `method/scripts/`
  are kept as `.py.txt`, so that nothing in the Museum's repository can import or run them. The Museum did not run
  them.
- `record/32b9f324db21ab1a94378c4a1226cbb1c641518e/`: the 22 files at the commit that corrects the essay, read through
  the GitHub API on 11 December 2026 from 00:04:37 to 00:04:44 UTC and kept the same way. Four files differ from
  `843ff9b…`: `README.md`, `essay.md`, `method/METHOD.md` and `data/spam-airdrops.csv`.
- `wave/drops/`: six drops in the 6529 Network Museum Wave, as `GET /api/v2/drops/<drop>` returned them without
  signing in:
  - `695610bd-…`, HugoFaz, 8 December 2026, 12:13 UTC: the record's delivery.
  - `97a13acf-…`, lavalette, 9 December 2026, 14:41 UTC: Shane Lavalette of Assembly, on the record.
  - `625bf9ea-…`, HugoFaz, 9 December 2026, 16:26 UTC, and `9b205254-…`, punk6529, 19:16 UTC: its acknowledgement.
  - `9903616e-…`, 10 December 2026, 17:10 UTC: the discrepancies the verification found, and a question about
    `0xbC49de68…`.
  - `e3348344-…`, 10 December 2026, 22:37 UTC: the answer from the record's author, announcing the corrections.
    These two were read on 11 December 2026 at 00:04:44 UTC.
- `verification/verification.md`: what was checked, how, and the result, with the discrepancies found and the check
  of their corrections.
- `verification/results/`: one file per check, each written by one of the scripts. `discrepancy-checks.json`,
  `scan-analysis.json` and `liquidation-check.json` hold the values the discrepancies and the essay's other chain
  facts rest on. `nonraw-paths.json` and `raw-paths.json` give each of the 160 works' full transfer history, and
  `raw-custody.json` the custody chain of the 130 that passed through the vault. `raw-paths.json` marks all 130
  `"match": false`: its claim, `onward_path`, begins at the vault's exit, and `compare_raw_custody.py` makes the
  comparison that holds. `corrections-check.json` holds the chain values the check of the corrected record rests on.
- `verification/raw/snapshot/`: the Snapshot hub's answers, read 9 December 2026 from 19:37:02 to 19:37:32 UTC, and
  the queries in `queries.json`. `space-fingerprints.eth.json` and `proposals-fingerprints.eth-raw-dao-texts.json`
  were read on 11 December 2026 at 00:19:15 UTC by `read_sources.py`, which holds their queries. Each answer is kept
  as its parsed JSON, written again; the bytes are not the hub's.
- `verification/raw/web/fingerprintsdao.xyz.json`: Fingerprints DAO's home page as its server sent it on
  11 December 2026 at 00:19:16 UTC, recorded by `read_sources.py`: the response's status, size and SHA-256, and every
  link in it. The page carries scripts, so its bytes are not kept.
- `verification/raw/chain/scan-all.ndjson`: the 767 transfer logs to or from the RAW Main Vault, `0xfEaE88…` and
  `0x0371A2B8…` between blocks 13,413,050 and 26,594,754, one JSON log per line.
- `verification/raw/github/`: the git tree of each commit.
- `verification/scripts/`: the Museum's verification scripts, kept as `.py.txt`. They read `https://rpc1.6529.io`, the
  Snapshot hub and Blockscout, and `read_sources.py` reads Fingerprints DAO's website. The first 17 and
  `check_corrections.py` changed after their first run, as the next section says.
- `manifest.json`: the size and SHA-256 of every file, and the source of each file of the record, with its git blob
  SHA-1, and of each drop.

## Running the scripts again

The scripts ran on Python 3.12 with `eth-abi` 5.2 and `eth-hash` 0.8 on `pycryptodome`. Copy this package to a folder
outside the repository, copy the 19 files in its `verification/scripts/` to a folder of their own inside its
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
7. For the corrected record, `read_sources.py` and `check_corrections.py`. They need only the standard library, and
   they write over the files they keep: `raw/snapshot/space-fingerprints.eth.json`,
   `raw/snapshot/proposals-fingerprints.eth-raw-dao-texts.json`, `raw/web/fingerprintsdao.xyz.json` and
   `results/corrections-check.json`. `check_corrections.py` reads every log it needs from block 13,400,000 to the
   head, 2,000 blocks a request, and the state at the head, so its holdings and owners are those of the day it runs.

The scripts changed after the first run in five ways:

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
- `check_corrections.py`: it ran five times on 11 December 2026, each time over the logs from block 13,400,000 to the
  head block, of 00:26, 00:34, 00:44, 00:55 and 02:20 UTC in turn. The first run looked for the treasury's
  `ExecutionSuccess` in each transaction it read by hash, so it gave the vault's $RAW transfer of 14 October 2021 as
  failed. From the second run on, it reads that event from the Safe the transaction calls, and only for
  `execTransaction`. The third run added the treasury's executions, and the fourth their gas refunds. The fifth keeps
  each call that sent ETH and adds RAW's Finance Safe `0xc2428eb3…`. It checks the destinations of that ETH against the
  senders of ETH to the vault and the Finance Safe, and no longer reads the ENS names of the treasury's owners. Each
  run's ENS reads asked for the latest block rather than its head block by number, in the run's first seconds. Apart
  from the first run's reading of that transfer, each run gave the same values as the runs before it for what they both
  read. The package keeps the last script and its result. `read_sources.py` ran once, at 00:19:15 UTC, as kept.

A run in this order from a copy of the package outside the repository, on 9 December 2026 at 21:49 UTC, used the first
run's cache; `verify_liquidation.py`'s new readings came from the network. It wrote the ten results the first run
wrote as the same JSON, and `liquidation-check.json`, and the same 767 logs in the same order, with CRLF line endings
on Windows. Without that cache, the scripts read Blockscout's lists as they stand on the day of the run. A later
transfer of one of the 160 tokens, or a later transaction of `0x0371A2B8…`, adds to them.

## Result

The register's 506 transaction references, the 1,028 votes, the amounts of the 50 seller payments behind the prices, and
the path of each of the 160 works from mint to the Museum all match. 130 of the 160 works left the RAW Main Vault, and
the other 30 never entered it. Where a figure in the record's essay as delivered differs from the chain or Snapshot,
`verification/verification.md` lists it. Commit `32b9f324…` corrects those places, and the corrected figures match the
chain and Snapshot. One sentence of the essay's summary still gives some 190 contributors, where the chain gives 635
wallets; the verification notes it. It also lists three errors in the record's own text, which the Museum keeps as
published. Appendix A's tables of the largest voters leave out each vote's largest voter. Line 213 of the essay says
Fingerprints DAO voted its whole position in RAW's dissolution vote, which that vote's totals rule out. The links to two
votes are cut short.

The record marks each statement **Proven**, **Inferred** or **Unknown**. In the Museum's object entries a step the
chain documents carries no mark. Every price is marked: the chain shows a payment to a seller, not what it bought,
so a price the record calls Proven is marked as inferred from that one payment. A
decision route the record calls Proven rests on RAW's own posts, which the Museum did not check, and the entries mark
it as RAW's own account. Inferred and Unknown stay inferred and unknown.
