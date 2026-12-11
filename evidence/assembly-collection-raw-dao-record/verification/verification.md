# Verification of Hugo Faz's record of The Assembly Collection

Read 9 December 2026, 19:30 to 20:30 UTC, and the readings in `results/liquidation-check.json` at 21:49 UTC. The
record checked is commit `843ff9b96da5ffe8810002bc3a1a538b6d2c4284` of `hugofaz-art/assembly-collection-record`, kept
byte for byte in `../record/843ff9b96da5ffe8810002bc3a1a538b6d2c4284/`. Each check below was made from our own reads,
without running the record's scripts:

- Ethereum mainnet through the JSON-RPC endpoint `https://rpc1.6529.io` (chain ID 1): transactions, receipts, blocks,
  `eth_getLogs`, and `eth_call` at block 26,594,754.
- The Snapshot hub, `https://hub.snapshot.org/graphql`, read 19:37:02 to 19:37:32 UTC; the answers are in
  `raw/snapshot/`.
- Blockscout (`https://eth.blockscout.com`) to list the transactions of two addresses, to read reverse ENS names and
  token names, and as a second, independent source for the full transfer history of each of the 160 tokens. Every
  Blockscout transaction used in an ETH or count result was read again through the RPC endpoint.
- A scan of every ERC-721 `Transfer` and ERC-1155 `TransferSingle` and `TransferBatch` log to or from the RAW Main
  Vault (`0xF9FF406304e9075d93A2328cE4550b87e0757A10`), `0xfEaE88b979ec76FF83F96dfBb5CFca42b92B6A1F` and
  `0x0371A2B84eC5718617D83FC434F4cF0f90F421e4`, from block 13,413,050 (14 October 2021) to block 26,594,754 (the head
  on 9 December 2026), in windows of 2,000 blocks: 767 logs.

The per-check results are in `results/`. Hugo's standing words are kept: **Proven** (read from a transaction, a signed
vote or a dated public text), **Inferred** and **Unknown**.

## Result

The record holds where the Museum depends on it. Every transaction hash in the register, every Snapshot vote and the
amount of every seller payment behind a price was read and matches. The chain confirms that 130 of the 160 works came
out of the RAW Main Vault and that the other 30 never entered it.

| Area | Confirmed |
| --- | --- |
| The 160-token path, `0xfEaE88…` to `social.6529.eth` to the Museum | 6 of 6 checks; 160 of 160 tokens |
| Register transactions (`entry_tx`, `exit_tx`, `museum_delivery_tx`, path hops) | 506 of 506 (188, 155, 160 and 3) |
| Each object's full path, against a second source | 160 of 160 |
| Snapshot | 30 of 30 proposals; 1,028 of 1,028 votes |
| Prices | 50 of 50 seller payment amounts, 47 of them from the payer the script expects (three through a Disperse contract); 7 of 7 funding legs; both totals |
| Liquidation and other chain facts | 12 of 13 claims; 1 partly |

Eight discrepancies were found, all in the essay's narrative figures, and two notes. They are listed below. The
Museum's pages use the chain's figures in each case.

## The 160-token path

| Check | Result |
| --- | --- |
| 4 November 2026: `0xfEaE88b979ec76FF83F96dfBb5CFca42b92B6A1F` to `social.6529.eth` (`0x6DAA633C23615a29471dEaFae351727867E7dAD1`) | 160 tokens, one unit each, in 22 transactions, blocks 26,342,893 to 26,343,689, 17:17:59 to 19:57:59 UTC. The set equals the 160 works of the gift schedule; nothing else moved between the two addresses that day. Confirmed. |
| 29 November 2026: `social.6529.eth` to `networkmuseum.6529.eth` | Each of the 160 register rows names a delivery transaction; each was read and moves its token from `social.6529.eth` to the Museum Safe: 160 of 160. The Museum's custody evidence (`evidence/assembly-collection-custody/`) already records the 48 transactions, blocks 26,519,876 to 26,520,524. Confirmed. |
| 130 tokens left the RAW Main Vault | 129 went from the vault to `0x0371A2B84eC5718617D83FC434F4cF0f90F421e4`, 127 in January 2025 and two Guy Bourdin works (*Ad Campaign, 1975* and *Guy Bourdin Archives*) on 5 May 2024, and from it to `0xfEaE88…` on 22 January 2025; 1 (*Pyongyang Sci-Tech Complex I*, token 26) went from the vault straight to `0xfEaE88…` on 28 January 2025. Confirmed, 130 of 130. |
| The other 30 never entered the vault | Confirmed, 30 of 30: none of the 30 tokens appears in any vault log. 25 (*The Alejandro Cartagena Archive*) reached `0xfEaE88…` from `0xEF5245d9685CD918a2Bf0d216c2e7091446AcFF6` on 18 November 2022; 2 (the Foundation works by misha de ridder and Devendra Banhart) from the same address on 11 July 2023; 3 (Gregory Eddi Jones, *49/23*) were minted to `0xfEaE88…` on 2 January 2025. |
| `0xfEaE88…` held each of the 160 without a break | Confirmed, 160 of 160. Each token arrives once and leaves once, on 4 November 2026, except *Crystal Scum* (Foundation, token 24006), which went from `0xfEaE88…` to the Foundation market contract on 11 July 2023 and came back on 22 January 2025, as the register's `onward_path` says. |
| Each object's full path, from mint to the Museum | Confirmed, 160 of 160, against Blockscout's transfer history. For the 30 works that never entered the vault, every dated hop in `onward_path` matches. For the 130 RAW works, the custody chain read backwards from the Museum Safe passes through the register's `entry_tx` (sender and date) and `exit_tx` (recipient and date), and its later hops equal `onward_path`. The chain holds every transfer of the token, except for *Pasado, Presente, Futuro*, an edition of 46 copies minted to 45 addresses in two transactions, whose other copies never pass through an address on its chain. `raw-paths.json` marks all 130 `"match": false` because there `onward_path`, which begins at the vault's exit, is set against the whole history; `raw-custody.json` holds the comparison. |

## The register: every transaction hash

The register has 188 rows and names 195 distinct transactions in its entry, exit, delivery, sale and path columns. All
195 receipts were read; all succeeded.

| Column | Rows | Confirmed | What was compared |
| --- | --- | --- | --- |
| `entry_tx` | 188 | 188 | The token (contract and ID) moves in that transaction to the RAW Main Vault (158 rows) or to `0xfEaE88…` (30 rows), from `from_address`, at `date_in_utc` to the second. |
| `exit_tx` | 155 | 155 | The token moves from the vault to `exit_recipient`, on `exit_date`. |
| `museum_delivery_tx` | 160 | 160 | The token moves from `social.6529.eth` to the Museum Safe. |
| Path hops with a hash (`onward_path`) | 3 | 3 | The ENS name's round trip of 17 and 19 May 2022. |

The full log scan also tests the register as a list. 170 distinct tokens entered the vault. 158 are the register's RAW
rows and 8 are the unsolicited tokens in `data/spam-airdrops.csv`; every one of those 166 was seen entering the vault.
The other 4 are also unsolicited (see the eighth discrepancy). 155 tokens left the vault, the register's 155 exits: 150
to `0x0371A2B8…`, 2 to `0xfEaE88…` and 3 to other addresses. No work is missing from the register.

## Votes

| Check | Result |
| --- | --- |
| Appendix A, 30 proposals (27 in `rawdao.eth`, 3 in `fingerprints.eth`) | Every score, choice label, total, voter count, voting window and author matches Snapshot: 30 of 30. |
| `data/votes-all.csv`, 1,028 votes | Every row's voter, voting power and time match Snapshot, and for single-choice votes the choice: 1,028 of 1,028. Snapshot holds no vote missing from the file. |
| The essay's named votes | A21, A24, A25, A26, A27 and B03 as the essay gives them match Snapshot. The A25 voters for option C include `mishaderidder.eth`, `twinflames.eth` and `trevortraynor.eth` (reverse ENS). Neither the 500,000 nor the 400,000 wallet voted in A25. |

## Prices

| Check | Result |
| --- | --- |
| Payments to sellers | 115 rows from 50 sellers carry a payment. For each seller, the ETH the payment transaction sends to the seller equals `eth_gross_group`: 50 of 50. In 47 the ETH comes from the vault or the intermediate wallet the row names. `payments-check.json` lists the other three as "payer not vault/agent": they are one Disperse call (`0x7bf385e0…`) sent by `0x5b7B7175…`, the intermediate wallet the rows name, which the vault funded with 5 ETH on 9 August 2022 (`0xfd967a40…`). The ETH reaches those sellers from the Disperse contract (`0xD152f549…`), which the script does not count as a payer. |
| Returns | Where `return_tx` is given, the seller's transfer back equals `eth_returned_group`: all match. `eth_net_group` equals gross minus returned, and `eth_net_per_token` is the net divided by `group_size`, in every row. |
| Funding of the intermediate wallets | 7 of 7 funding legs named in `payment_path` send the stated amount from the vault. |
| Totals | 253.6383 ETH paid and 229.6489 ETH net for 115 rows; 197.625 ETH net for the 108 Museum works that carry a price. |

A price on the chain is a payment to a seller. Which token a payment bought is not on the chain, and a payment to a
seller who delivered several tokens is split evenly. The register marks those prices **Inferred**, and they stay
Inferred. It marks six single payments to a work's seller **Proven** and says the chain cannot show what they
bought; the Museum's entries mark those prices as inferred from that payment.

## The liquidation and other essay facts

`verify_liquidation.py` reads each transaction below, and the two Safes' owners and thresholds, `fingerprints.eth` and
the owner of the Twin Flames #49 token at block 26,594,754 (9 December 2026, 19:36:11 UTC, the scan's last block). It
writes them to `results/liquidation-check.json`. As first run it printed most of the transactions and wrote no file;
three transactions and the Safe, ENS and token readings were made by hand at the latest block. The script now reads
them all and writes the file, and its values are the ones below. The payout rounds and the selling address's January
2025 income are in `results/discrepancy-checks.json`.

| Claim | Result |
| --- | --- |
| Vault to `0x0371A2B8…`: 109 tokens on 8 January 2025 (`0x0bafbead…`), 21 on 13 January (`0x3ce8ec74…`), 9 on 19 January (`0x348d08f3…`) | Confirmed. |
| `0x0371A2B8…` is a signer of RAW's OPEX Safe (`0xBFA8502b…`) | Confirmed at block 26,594,754: `getOwners()` lists it among five owners, threshold 2. |
| `0x0371A2B8…` to `0xfEaE88…`, 22 January 2025, 143 tokens in four transactions | Confirmed: 50, 50, 32 and 11 tokens at 21:31:35, 21:46:47, 21:55:35 and 22:07:35 UTC (`0xe01edec9…`, `0x7f530c8e…`, `0xde0eac7d…`, `0x32e8f644…`). |
| `0x267be1C1…` pays `0x0371A2B8…` 2.0, 2.0 and 1.0 ETH | Confirmed: 20:16:59, 21:41:59 and 21:51:11 UTC. |
| `0x267be1C1…` later funds `0xfEaE88…` with 0.15 ETH in August 2025 | Confirmed: 2 August 2025, 15:39:11 UTC, `0xb5116344a69633c1e33af1a0f08585ee2bd49522f4c7d0ead2f4acbef4b5b52b`. |
| 28 January 2025: two works from the vault to `0xfEaE88…` (`0x2ab6c52c…`), and 7.0465 ETH to `0x0371A2B8…` (`0x35aca7c0…`) | Confirmed: Larva Lads #1383 and token 26 of `0x65946acd…`; 7.046497 ETH. |
| 1 April 2023 payout, `0x73bd7836…`: 407.956 ETH to 669 wallets, 172.92 ETH to the Fingerprints DAO Safe | Confirmed from the MultiSend calldata: 669 recipients, 407.956000 ETH, 172.9247 ETH to `0xbC49de68…`. |
| 3 to 4 February 2025: 35.438 ETH to 621 wallets, 16.303 ETH to Fingerprints | Confirmed for 3 February; a second round followed on 4 February (second discrepancy). |
| 29 January 2025: 31,800 $PRINTS to `0xbC49de68…`, then 9.54 WETH from `fingerprints.eth` | Confirmed: the $PRINTS at 21:57:35 UTC (`0xe62bed50…`), the WETH at 21:58:59 (`0x2d5c99b0…`). `fingerprints.eth` resolves to `0x0872ab8f55b6e66767a67c443bf5b3ae0852c9d5`, which sent the 9.54 WETH. |
| 10 January 2025: *September 20: Set 1 #1* to `0x6B67623f…` for 0.4875 WETH | Confirmed: the token and 0.4875 WETH move between the two addresses that day. |
| Twin Flames #49: PartyBid wins at 850.42 WETH; 894,031.28 $FLAMES minted, 22,350.78 to the fee recipient; 850.42 ETH reaches the vault | Confirmed (`0x7f383850…`, `0xd528bb98…`). Token 0 of `0x3c28de56…` is still owned by the $FLAMES vault `0x6A59972C…`. |
| 80 ETH for $PRINTS (`0x92c97766…`), 294 ETH to USDC (`0x8763a231…`), 31,800 $PRINTS and 0.98 ETH to `0x0371A2B8…` (`0x621f8400…`) | Confirmed. |
| RAW Main Vault owners and threshold | Confirmed at block 26,594,754: the five addresses the essay names, threshold 2. |

## Discrepancies

None of these touches the register's transactions or the path of any of the 160 works. Each is stated with the chain
read that settles it; the values are in `results/discrepancy-checks.json` and `results/scan-analysis.json`.

1. **The Cartagena Archive's arrival.** The essay (Sections 1 and 8) says the 25 works of *The Alejandro Cartagena
   Archive* were minted to `0xfEaE88…` on 2 January 2025. On the chain they first moved from
   `0xBCD11037513c18cC56F22B1DA6263d344A237b1A` to `0xEF5245d9685CD918a2Bf0d216c2e7091446AcFF6` on 20 and 23 August
   2021, and reached `0xfEaE88…` from `0xEF5245d9…` on 18 November 2022. The three tokens minted to `0xfEaE88…` on
   2 January 2025 are Gregory Eddi Jones's *49/23*. The register's `onward_path` has the chain's dates; only the essay
   differs.
2. **A second payout round on 4 February 2025.** The essay gives one round, 35.438 ETH to 621 wallets, and 443.39 ETH
   distributed in all. The operator paid two rounds: on 3 February, 20:26 to 22:49 UTC, 621 transfers to 621 wallets,
   35.438153 ETH, 16.303 ETH of it to `0xbC49de68…`; on 4 February, 14:48 to 20:12 UTC, 530 transfers to 528 wallets,
   2.887429 ETH, none of it to `0xbC49de68…`. With the 2023 payout the total is 446.281582 ETH, of which
   `0xbC49de68…` received 189.2277 ETH (42.4 per cent, not 42.7).
3. **"149 transfers".** The essay says the vault sent 149 works to `0x0371A2B8…` in January 2025, and its itemized
   list (109, 21, 9, 1 and 3) sums to 143. The chain has 143 in January 2025 and 7 more on 5 May 2024: 150 in all.
4. **Fire #18380.** Of the 143 tokens `0x0371A2B8…` sent to `0xfEaE88…` on 22 January 2025, 142 came from the vault.
   The other, token 18380 of `0xa3c81f1f…`, was minted to `0x0371A2B8…` on 30 January 2023, never entered the vault,
   is not in the register and is still at `0xfEaE88…`. The essay's "145 tokens in all went to 0xfEaE88" counts it, so
   144 of the 145 were RAW's.
5. **USDC back to ETH, 19 January 2023.** The essay's A23 entry gives 300.03 ETH; its A24 entry gives 300.62. The
   transaction `0x69e2b5ab…` sends 300.62403 ETH to the vault.
6. **The A26 vote list.** The essay lists five A26 votes down to 10,000 and leaves out two others of 10,000:
   `0x6B796Cc1222e57875AAC57aD8c049137Ea898bb0` (Option A) and `0x96657983C61204DFB339363446d7ef834c8cd7B6` (Option B).
   Appendix A has all three, and the tallies are right.
7. **The PartyBid's contributors.** The essay calls the PartyBid "a collective bid of about 190 wallets" and the
   collection's funders "some 190 contributors". The PartyBid contract (`0x2e213d57…`) logged 677 contributions from
   635 distinct wallets. 190 is the number of wallets that received $FLAMES on the evening of 23 November 2021, as the
   Record says; 509 had received them by 25 December 2021.
8. **Unsolicited tokens.** The essay and `data/spam-airdrops.csv` count 8. Four more entered the vault: token 341 of
   *NativePunk.xyz Genesis Items* (`0x074b13ad…`, 2 November 2022) and three tokens named "claim rewards on …"
   (`0x065fcf16…`, 28 August 2024; `0xd42bd47a…`, 4 October 2024; `0xb4d374a9…`, 17 March 2025).

Two notes that are not errors:

- The essay calls `0xbC49de68bCBD164574847A7ced47e7475179C76B` the Fingerprints DAO Safe. `fingerprints.eth` resolves
  to a different address, `0x0872ab8f55b6e66767a67c443bf5b3ae0852c9d5`, and the essay does not give the source that
  ties `0xbC49de68…` to Fingerprints. The Museum's text does not name it as Fingerprints' Safe. (Superseded on
  11 December 2026: the corrected essay gives its sources, and the Museum's text now names the address as Fingerprints
  DAO's treasury. See [the corrected record](#the-corrected-record-of-10-december-2026).)
- On 29 January 2025 `0x045792BB…`, the wallet that made RAW's monthly Disperse payments, sent `0x0371A2B8…`
  0.524131 ETH (`0x854be6cc…`). The essay's sum of January 2025 inflows leaves it out; it was RAW's own money, not a
  sale.

## Not checked

- Texts off the chain: Mirror, 𝕏, Discord, the RAW forum in the Wayback Machine, the DT Journal, Assembly's
  announcements. The Museum's pages quote none of them. The decision routes the register marks **Proven** rest on
  them: 33 of the 130 works that passed through the vault (25 bought outside the curation rounds, five acquired at
  RAW's founding, and one each in Community Curation, by airdrop and as a gift). The Museum's entries mark those
  routes as RAW's own account. The **Inferred** routes rest in part on the forum's nominations.
- Which artists were RAW members (Section 3 and the `artist_member` column). The Museum's pages do not state it.
- The sale prices of works that are not in the Museum (*Where My Vans Go #85*, *Twin Flames #57*, *September 20: Set
  1 #1*, the five *Carpoolers*). The *Where My Vans Go #85* sale transaction was read: the buyer paid 7.4888 ETH to
  Seaport; the amount the vault received was not isolated.
- The vault's signers and threshold on the dates the essay gives; they were read at block 26,594,754 only. (Read on
  11 December 2026 from the vault's events: its setup and five owner and threshold changes, the last on
  21 December 2021. See [the corrected record](#the-corrected-record-of-10-december-2026).)

## The corrected record of 10 December 2026

On 10 December 2026 at 17:10 UTC the discrepancies above were posted in the Museum Wave, with the question of what
ties `0xbC49de68…` to Fingerprints (drop `9903616e-9fc4-41a2-900b-6f21d3a8021c`). At 17:23 UTC commit
`32b9f324db21ab1a94378c4a1226cbb1c641518e` was made in `hugofaz-art/assembly-collection-record`, and at 22:37 UTC the
record's author wrote in the Wave that each point was corrected (drop `e3348344-4c44-ebe5-a223-d13892eb6609`). The
commit changes `README.md`, `essay.md`, `method/METHOD.md` and `data/spam-airdrops.csv`; the other 18 files keep their
git blobs. The Museum keeps the commit byte for byte in `../record/32b9f324db21ab1a94378c4a1226cbb1c641518e/`, read
through the GitHub API on 11 December 2026 from 00:04:37 to 00:04:44 UTC, with its git tree in `raw/github/`.

Two scripts checked it, without running the record's scripts. On 11 December 2026 `check_corrections.py` read
`https://rpc1.6529.io`: the logs from block 13,400,000 to block 26,603,941 (02:20:11 UTC), the transactions it names,
and the state at that block. Its ENS reads, of the address of `fingerprints.eth` and of the reverse names of that
address and of `0xbC49de68…`, asked for the latest block, not block 26,603,941. The run made them in its first seconds,
after 02:20:17 UTC. It wrote `results/corrections-check.json`. `read_sources.py` read the Snapshot space and proposal
texts and Fingerprints' website at 00:19:15 to 00:19:16 UTC and kept them in `raw/snapshot/` and `raw/web/`.

| Correction at `32b9f324…` | Result |
| --- | --- |
| 1. The 25 works of *The Alejandro Cartagena Archive* reached `0xfEaE88…` from `0xEF5245d9…` on 18 November 2022; the three tokens minted to it on 2 January 2025 are *49/23* | Matches discrepancy 1, and the two transactions were read again: from `0xEF5245d9…`, at 22:00:47 and 22:02:23 UTC (`0xb0bb506c…`, `0xb30d773e…`). |
| 2. A second round on 4 February 2025: 2.887429 ETH to 528 wallets, none to `0xbC49de68…`; 446.281582 ETH in all; that address's share 42.4 per cent | Matches discrepancy 2. |
| 3. 143 works to `0x0371A2B8…` in January 2025, 150 with the seven of 5 May 2024 | Matches discrepancy 3. |
| 4. Fire #18380 never entered the vault, so 144 of the 145 tokens were RAW's | Matches discrepancy 4. |
| 5. A23: 300.62403 ETH | Matches discrepancy 5. |
| 6. A26: the two votes of 10,000 | The essay now lists `0x6B796Cc1…` (A) and `0x96657983…` (B), as discrepancy 6 gives them. |
| 7. The PartyBid: 677 contributions from 635 wallets, 888.66 ETH; 190 wallets claimed $FLAMES that evening, 533 in all | The figures match the chain: 677 `Contributed` logs from 635 wallets, 888.660569 ETH in all; 533 `Claimed` logs from 533 wallets, from 23 November 2021 to 19 October 2026. The 190 matches discrepancy 7. One sentence still gives the earlier figure, as the note below the table says. |
| 8. Twelve unsolicited tokens, rows S9 to S12 of `data/spam-airdrops.csv` | Confirmed: each row's transaction, contract, token and time. In S10 to S12 the `from` column gives the transfer's `from`, which is not the transaction's sender. |
| The 0.524131 ETH of 29 January 2025 | Confirmed: `0x854be6cc…`, from `0x045792BB…` at 18:42:59 UTC. |

One sentence that discrepancy 7 covers is unchanged at `32b9f324…`. The essay's summary, line 336 of `essay.md`, still
says that the attempt "was funded by the fractional sale of a single photograph to some 190 contributors". Lines 40, 55
and 100 give the PartyBid's 635 wallets, as the chain does.

### Fingerprints DAO's treasury

The corrected essay gives three sources for `0xbC49de68…`, and the Museum read each:

- The Snapshot space `fingerprints.eth`, named "Fingerprints DAO", gives `https://fingerprintsdao.xyz` as its website
  (`raw/snapshot/space-fingerprints.eth.json`).
- That site's home page links `https://opensea.io/0xbc49de68bcbd164574847a7ced47e7475179c76b`. It also links the
  Snapshot space, the `twitter.com/FingerprintsDAO` account and a Discord invitation. `raw/web/fingerprintsdao.xyz.json`
  records the response's SHA-256 and every link in it; the page carries scripts, so its bytes are not kept.
- Etherscan labels the address "FingerprintsDAO: Treasury". The Museum read the label in a browser on 10 December 2026
  at 23:59 UTC and kept no copy.

At block 26,603,941 the address is a Safe, version 1.1.1, with six owners and a threshold of four. The owners include
`0x22aF33c98967DF7d7c83ED246AD59b9E47e079Bc`, which wrote both of Fingerprints' RAW DAO proposals, and
`0x600c33790DF27499f094b181124DF8358C4d41aA`. It holds 19 Autoglyphs and 122 Voxelglyphs. Read at the latest block in
the run's first seconds, `fingerprints.eth` resolves to `0x0872aB8F55b6e66767A67C443Bf5b3ae0852C9d5`, whose reverse
record names `fingerprints.eth`. That address has no code at block 26,603,941.

No source of 2021 that the Museum read names `0xbC49de68…`; the three above are as they stand in 2026. The tie in 2021
rests on two facts. Fingerprints DAO's Bridge Proposal, closed on 22 October 2021, has Fingerprints contributing 253 ETH
for 12.5 per cent of RAW's tokens. On 14 October 2021 RAW's vault sent `0xbC49de68…` 1,250,000 $RAW, an eighth of the
supply.

### The 253 ETH

Fingerprints DAO's RAW DAO Bridge Proposal, by `0x22aF33c9…`, closed on 22 October 2021. It says that Fingerprints
contributing 253 ETH for 12.5 per cent of RAW's tokens "is confirmed and will take place". The Incubation Proposal,
which closed on 11 October 2021, says that members of Fingerprints would contribute *Twin Flames #49*, "acquired for
506ETH". Both texts are in `raw/snapshot/proposals-fingerprints.eth-raw-dao-texts.json`. The chain, from
`results/corrections-check.json`:

- 14 October 2021, 03:50:36 UTC: RAW's vault is set up with one owner, `0x22aF33c9…`, and a threshold of one
  (`0x5549725d…`). At 22:13:57 UTC it adds `0xDbA7DcBcc5B2eB79Fd01f9fB7C89810Bbf31CE19` as an owner (`0x0ce48a6a…`),
  and at 22:44:57 UTC `0x0bD7aBa6…` (`0xaff4ee8d…`). Its threshold becomes two on 23 November 2021, and it adds two
  more owners in December 2021; no owner is removed.
- 22:28:57 UTC: the vault sends 1,250,000 $RAW to `0xbC49de68…`, in a transaction sent by `0xDbA7Dc…` (`0xd996e8fc…`).
- 22:49:43 UTC: `0xDbA7Dc…` transfers *Twin Flames #49*, token 0 of `0x3c28de56…`, to the vault (`0x5fa65f21…`).
- 15 October 2021, 10:19:27 UTC: `0xbC49de68…` sends 256 ETH to `0xDbA7Dc…` (`0xc2de0678…`). This execution and
  the treasury's execution of 69 seconds earlier, which sends 10 ETH to `0x7af805dc…` at 10:18:18 UTC
  (`0x458b7fbf…`), were both submitted from `0x600c3379…`, one of the treasury's owners at block 26,603,941.
  Submitting an execution does not show who signed it.
- A Safe sends ETH only in an execution, signed by its owners or made by a module. From block 13,400,000 to block
  26,603,941, `0xbC49de68…` made 83 executions, all through `execTransaction`, and no module executed for it. Decoded,
  with each MultiSend batch split into its parts, they make 112 calls, 34 of them with ETH, 3,345.319958 ETH in all.
  None goes to the vault, to RAW's operating Safe `0xbfa8502b…`, to its Finance Safe `0xc2428eb3…` or to the PartyBid,
  and the one call to `0xDbA7Dc…` is the 256 ETH. None of the executions paid a gas refund. The result lists the 34
  calls with ETH.
- In the same blocks no WETH `Transfer` goes from `0xbC49de68…` to the vault or to the Finance Safe. Both are Safes
  of version 1.3.0, which log a `SafeReceived` event for each plain ETH payment. The vault logs 62, 1,241.237295 ETH
  in all, from 52 senders and from the vault itself, with 0 ETH. The Finance Safe logs 8, 776.624034 ETH in all,
  from 4 senders. None comes from `0xbC49de68…`, and none from an address the treasury's executions sent ETH to.

The chain does not show what the 256 ETH paid for. The account of the gift keeps the 253 ETH as an open point.

### Errors found in the record

The Museum keeps the record's bytes as published, and lists these three errors as found, not corrected. Each is in
both copies, `843ff9b9…` and `32b9f324…`.

- Each of Appendix A's 30 tables of the largest voters starts at rank 2 and leaves out the proposal's largest vote in
  `data/votes-all.csv`. In A24, RAW's dissolution vote, that is 500,000 For from
  `0x8eCb02329f35633E6Ff47e7f3d61d5eaC7BFb860`. The appendix's results include these votes, and the table below gives
  all 30. Its introduction names the file of votes `votos-todos.csv`; the record's file is `data/votes-all.csv`.
- Line 213 of `essay.md` says that Fingerprints DAO "voted its whole position for dissolution after a unanimous internal
  vote", and line 237 gives that position as 1,250,000 votes. A24's For total, 1,116,665.50, is less than those
  1,250,000 votes. Its 63 voters also cast 37,966.88 Against, its largest vote is 500,000, and none of the record's
  1,028 votes comes from `0xbC49de68…`. B03, in which Fingerprints decided how to cast its votes, has 2,247,033.19 For
  and none against from 20 voters, and was held in Fingerprints' own Snapshot space.
- The Snapshot links to A14 and A15 end in `0x852d76a54c...` and `0xbd4db353bd...`, in six entries of
  `appendix-b-register.md`, six rows of `data/register-by-work.csv` and `method/scripts/curation.py.txt`. Appendix A
  gives the full ids, `0x852d76a54c244f219359e737e37d46bb64ee260b88c33a36260a012ca19d2c5a` and
  `0xbd4db353bdb0456223780fd34936edaf5fd1a0a1dc91f132ad6ca9e4c7598ef0`.

Appendix A leaves out these 30 votes, the largest of each proposal in `data/votes-all.csv`. Voting power is in $RAW for
A01 to A27 and in the Fingerprints token for B01 to B03, as in the appendix.

| Proposal | Voter | Voting power | Choice |
| --- | --- | --- | --- |
| A01 | `0x24D5918fb55606cCfa95ef37A409Ce1F604e686C` | 14,575.00 | For |
| A02 | `0x24D5918fb55606cCfa95ef37A409Ce1F604e686C` | 14,575.00 | For |
| A03 | `0x24D5918fb55606cCfa95ef37A409Ce1F604e686C` | 14,575.00 | For |
| A04 | `0x24D5918fb55606cCfa95ef37A409Ce1F604e686C` | 14,575.00 | For |
| A05 | `0x9bd2458909298ecB6B32eF9c2Fb0178de591E775` | 6,800.00 | NO |
| A06 | `0x3d66c6Ba3cE3FDC988654D72ED83A478851fDe49` | 8,500.97 | For |
| A07 | `0x62D5E41cF6Bd108B800863bff48b491c2D845716` | 10,000.00 | Approve |
| A08 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A09 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | Abstain |
| A10 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A11 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A12 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A13 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A14 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | yes |
| A15 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | yes |
| A16 | `0x6B67623ff56c10d9dcFc2152425f90285fC74DDD` | 11,000.00 | For |
| A17 | `0xC304Eef1023e0b6e644f8ED8f8c629fD0973c52d` | 2,593.01 | For |
| A18 | `0xC304Eef1023e0b6e644f8ED8f8c629fD0973c52d` | 2,593.01 | Abstain |
| A19 | `0xC304Eef1023e0b6e644f8ED8f8c629fD0973c52d` | 2,793.01 | For |
| A20 | `0x8907fAE9148107978673922ff47aeEe71414c349` | 3,415.50 | For |
| A21 | `0xD003115C2EE0375641277222641FF1D5c577a1B7` | 84,000.00 | For |
| A22 | `0x6B796Cc1222e57875AAC57aD8c049137Ea898bb0` | 10,000.00 | yes |
| A23 | `0xD003115C2EE0375641277222641FF1D5c577a1B7` | 72,000.00 | For |
| A24 | `0x8eCb02329f35633E6Ff47e7f3d61d5eaC7BFb860` | 500,000.00 | For |
| A25 | `0x6B796Cc1222e57875AAC57aD8c049137Ea898bb0` | 10,000.00 | Option A |
| A26 | `0x8eCb02329f35633E6Ff47e7f3d61d5eaC7BFb860` | 500,000.00 | Option B |
| A27 | `0x8eCb02329f35633E6Ff47e7f3d61d5eaC7BFb860` | 500,000.00 | For |
| B01 | `0x237fD6248D615330F7aab678297dd9880A6Ee15C` | 748,000.00 | Option 3 |
| B02 | `0x5C06e45082BBAFEf4Ae48669e43Cd5Ab86Ac1a5c` | 206,096.46 | Option 1 > Option 2 > Option 3 |
| B03 | `0x237fD6248D615330F7aab678297dd9880A6Ee15C` | 750,233.48 | For |
