# The Assembly Collection — museum record (draft)

RAW DAO, community curation, and the path of 160 photographs to the 6529 Network Museum (2021–2026). Accession 6529NM.2026.007.

**Status:** reviewed by Hugo Faz, 8 Dec 2026. Built from public sources (the Ethereum chain through Blockscout, Snapshot, and dated public texts on Mirror, X and Discord), with Hugo Faz, a RAW DAO member who took part in building the collection, as witness, organiser and reviewer.

## Read

| | |
|---|---|
| [**Essay**](essay.md) | Nine sections. Each opens with a Summary, followed by a Record: dates, vote tallies, amounts, addresses and transaction hashes. |
| [**Appendix A — Votes**](appendix-a-votes.md) | Every RAW DAO governance vote (rawdao.eth) and the related Fingerprints DAO votes. |
| [**Appendix B — Register**](appendix-b-register.md) | One entry per work: entry transaction, price, decision route, member status, exit, museum location. |

## Data

| | |
|---|---|
| [`data/register-by-work.csv`](data/register-by-work.csv) | 188 rows × 53 columns: the 158 works that entered the RAW Main Vault, plus the 30 museum works that never did. |
| [`data/votes-all.csv`](data/votes-all.csv) | All 1,028 individual Snapshot votes. |
| [`data/spam-airdrops.csv`](data/spam-airdrops.csv) | 12 unsolicited tokens excluded from the register (8 in the acquisitions ledger, 4 found in the Museum's check). |

## Method

- [`method/METHOD.md`](method/METHOD.md): how each column was obtained, what is proven, what is inferred, what is missing.
- [`method/votacoes-pt.md`](method/votacoes-pt.md): the vote record in Portuguese (working version).
- [`method/scripts/`](method/scripts/): the scripts that built the register. The raw API responses they read (~830 MB) are kept offline and are not in this repository.

Every factual statement carries one standing: **Proven** (read from a transaction, a signed vote or a dated public text), **Inferred** (a deduction from proven facts, with the reasoning given) or **Unknown**.
