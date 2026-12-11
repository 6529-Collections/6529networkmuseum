# Method: how each column was obtained, what is proven, what is inferred, what is missing

Written 7 Dec 2026. Folder: `NUA local/bench/assembly-essay/registro/`. Everything here was read from public sources; nothing was posted, signed or sent. The scripts that produce the files are in this folder (`build_register.py`, `engine.py`, `payments.py`, `curation.py`, `write_md.py`, `gen_votacoes.py`); the raw API responses are in `raw/` and `cache/`.

## 1. What the files contain

| File | Content |
|---|---|
| `registro-por-obra.csv` | 188 rows, 53 columns: 158 distinct tokens that entered the RAW Main Vault (non-spam) plus the 30 museum works that never entered it. |
| `registro-por-obra.md` | The same rows as readable blocks, grouped by decision route and ordered by date. |
| `spam-airdrops.csv` | 12 unsolicited tokens: the 8 in the acquisitions ledger (NFTLottery, Voiceverse, Flying Land, Gyaku, Atsui Fantasy, Qubits, MKOJ, apyether) and 4 the ledger missed, found by the Museum's check in December 2026 (NativePunk.xyz Genesis Items, o-ether.net, poolether.org, ether-blaze.com). |
| `votacoes.md`, `votos-todos.csv` | The 27 rawdao.eth proposals and the 3 Fingerprints proposals that mention RAW, with all 1,028 votes. `votacoes.md` is written in Portuguese. |

The acquisitions ledger in the working notes has 167 rows. They are 166 distinct tokens: the ENS name `1112383905…9169` appears twice (deposited 14 Oct 2021, left on 17 May 2022, returned 19 May 2022). The register carries it once and records the round trip in its path column. `row_id` is `R` plus the ledger line number (so R103 is absent and the spam rows carry their own numbers in `spam-airdrops.csv`); the 30 non-RAW works are `N` plus their museum schedule number. 166 minus 8 spam = 158.

## 2. The mechanism the chain shows (read this before the price columns)

- The Main Vault Safe (`0xF9FF406304e9075d93A2328cE4550b87e0757A10`, 106 executed transactions, nonces 0 to 105) never executed a marketplace call. Its own transactions are plain ETH transfers, $RAW transfers, `signMessage`, approvals and multiSends.
- In every entry transaction the token reaches the Safe because the sender calls the NFT contract: `transferFrom` 56, `safeTransferFrom` 47, `proxyAssert` through OpenSea's OwnableDelegateProxy 50 (a seller-initiated transfer), mints and airdrops 9, Seaport `fulfillAdvancedOrder` 6 (all spam). There is no atomic purchase.
- Payment is therefore a separate ETH transfer from the Safe, on a different day, and the chain does not say which token it paid for. The old rule in `notes/onchain/README.md` (ETH from the Safe to the sender within -1 to +21 days of the entry) found 45 priced rows. It missed payments made through an intermediate wallet and payments made weeks before or after the delivery.
- Many sellers sent part of the money back (0.2 to 1.99 ETH) to the Safe or to the intermediate wallet, some on the same day. The chain does not say why. The register therefore gives three numbers per seller, never one: paid, returned, net.

## 3. Columns, one by one

**Identification.** `artist`, `title`, `series`: for the 130 works in the museum, from `evidence/assembly-collection-catalogue/list-of-works.json` in the museum repository (`attribution_confidence`: 132 certain, 25 high, 3 unidentified across the 160). `artist_status` is PROVEN for "certain", INFERRED for "high", UNKNOWN for "unidentified". For tokens outside the museum, the artist comes from the token description when it names one (PROVEN), from a named series that the museum attributes elsewhere (INFERRED, with the reason in `artist_basis`), or is UNKNOWN. The artist is named, not the platform; where the only name on record is a platform or a sitter, the column says UNKNOWN and says why. `series` is derived from the museum title or the title prefix and is a convenience, not a record.

**Contract, token, standard, edition.** From the ledger and the entry transaction's token transfer (Blockscout). For tokens on the OpenSea Shared Storefront the token id packs the creator in the high 160 bits and the supply in the low 40 bits, so `edition_qty` is the supply read from the id. For single ERC-721 tokens it reads "1"; an edition number is taken from the title only when the title prints one (for example `#56/101`).

**OpenSea link.** `https://opensea.io/assets/ethereum/<contract>/<tokenId>`.

**date_in_utc, entry_tx, entry_method, from_address, from_ens.** The timestamp, hash and method of the transaction that moved the token into the Safe (Blockscout `/transactions/{hash}`); the sender is the `from` of the token transfer. ENS names are the reverse records Blockscout returns; OpenSea usernames are not available from a keyless source and are not given.

**acquisition_mechanism.** What the entry transaction is (see section 2). It states that the Safe made no marketplace call.

**Price columns.** For each sender: `eth_gross_group` is the ETH that left the Safe (or an intermediate wallet funded by the Safe) towards that sender; `eth_returned_group` is what that sender sent back to the Safe or to the same intermediate wallet; `eth_net_group` is the difference; `group_size` is the number of rows delivered by that sender; `eth_net_per_token` is the net divided equally. A single payment to a seller who delivered several tokens is split equally and the column `price_basis` says so; the split is not a price on the record.
- Payments to the sellers were found by following the Safe's outgoing ETH (Safe Transaction Service, all 106 transactions) and then the normal transactions of the five intermediate wallets (section 4). The Disperse call of 9 Aug 2022 (`0x7bf385e0…cf1f`) from the sixth wallet was read from its decoded input.
- `payment_path` shows each hop with the funding amount, date and hash.
- `price_status`: PROVEN when one token, one direct Safe-to-seller payment within 45 days of the delivery; INFERRED when the payment is split over several tokens, passes through an intermediate wallet, or is more than 45 days from the delivery; NONE-EXPECTED when the route is a proven or inferred donation, gift, airdrop or mint; UNKNOWN when a payment would be expected and none was found.
- `usd_at_day_close` is empty in every row. No daily ETH close series from a source I could cite is in the package, and Blockscout's per-transaction rate is not stated to be a daily close. Nothing was filled in.

**decision_route, route_status, route_source, framework_vote, vote_tally.** The route is one of the 22 labels in the table of section 5. `route_source` is the public statement, vote or date-and-payer reasoning behind it. `framework_vote` is the Snapshot proposal that created the mechanism (A08, A09, A10, A19, A14/A15 or the Fingerprints incubation vote), with its tally. `vote_tally` is the tally of the vote that decided this specific work only where one exists on the record (the founding piece; the donation); otherwise the literal "tally not preserved (Discord poll)" for Community Curation and ad hoc picks, or "no vote recorded". The committee-era and season picks were voted on Discord or on forms that the archive does not keep (forum archive: no season thread names a winner).

**artist_member, member_evidence.** Three tiers, kept apart on purpose.
- `yes`: a public record names the artist as a RAW member, founding artist, committee member or key member, and the record is cited in the row (Mirror "RAW Data" 6 Jul 2022; the Fingerprints text quoted in the forum notes; RAW posts on X of 21 Apr, 14 Jun and 18 Aug 2022; the A09 roster). Nine artists reach it (Aversano, Cartagena, Viljoen, Van de Roer, Tyler, Pawlak, Robles, Lavalette, Gallegos). Rows whose artist attribution is itself INFERRED say so.
- `wallet-evidence`: the wallet that created the token (the minter, read from the token id or the first mint transfer) voted on a rawdao.eth proposal, held $RAW at the 1 Apr 2023 payout, received $RAW from the Main Vault, received $FLAMES in Nov 2021, or received a 2022 compensation Disperse payment from RAW. No record says that wallet belongs to the artist. The creator wallet is not always the artist: the Amazon Facades minter `0x22fdb908…` may be a facilitator.
- `not shown`: neither of the above. This does not mean the artist was not a member.
The RAW Collection Artist Pass (Snapshot A17) does not grant membership or governance, so holding one is not evidence.

**Exit columns.** `exit_date`, `exit_tx`, `exit_recipient` and `onward_path` come from `notes/onchain/exit_ledger.csv`, which lists every outgoing token transfer of the Safe; the paths were not re-derived. `sale_price` is filled only where a sale shows on the record: Where My Vans Go #85 (6.5527 ETH, 12 Jun 2024), Twin Flames #57 (10.00125 ETH, 20 Jan 2025), September 20: Set 1 #1 (0.4875 WETH, 10 Jan 2025) and the five Carpoolers (4.54 ETH in total on Foundation, 13 May 2024, the amounts are not mapped to single tokens). Those four prices were read in the earlier on-chain pass and not re-read; the sale transaction hash is given so they can be checked. For the 142 rows that went to `0xfEaE88…` on 22 Jan 2025, the README records one lot payment of 5.0 ETH (2 + 2 + 1) from `0x267be1C1…`; it is repeated in those rows as a lot, with no per-token price.

**current_holder, in_museum_160, museum_* columns.** For the 160 museum works, from `evidence/assembly-collection-custody/summary.json` (owner at finalized block 26521091 on 29 Nov 2026, delivery transaction per work). For the 28 non-museum works that left the Safe, the last transfer in Blockscout's instance transfers (read Dec 2026). For tokens still listed as not exited, "Main Vault".

**status.** PROVEN only if the route is PROVEN and the price is PROVEN or NONE-EXPECTED; UNKNOWN if the route or an expected price is UNKNOWN; INFERRED otherwise. Counts: PROVEN 11, INFERRED 124, UNKNOWN 53 (the 30 non-RAW works are UNKNOWN because no price is found for them).

## 4. How the 117 "no payment found" rows were reduced

The ledger flagged 117 rows with no payment. After following the money through the intermediate wallets, 115 of the 158 RAW rows carry a payment (net 229.65 ETH over 50 sellers; gross 253.64 ETH). The intermediate wallets, each funded by the Safe and each read from its own transactions:

| Wallet | Funded | Paid out |
|---|---|---|
| `0x78055C4F…` | 40 ETH on 23 Feb 2022 and 40 ETH on 2 Mar 2022 | 8Fe211 5.0; c4f970 5.0; BB8ad9 18.0; 12983b 2.5; 6a9fda 9.4; 3a3323 2.0; 7b272d 3.1; 10.0 to `0x35DBc695`; returned 25.4371 to the Safe on 28 Mar |
| `0x35DBc695…` | 2.5 from the Safe on 12 Apr 2022 plus 10 from `0x78055C` | D4Da3d 2.5; 7ed0B3 1.5; 25f418 5.5; 8DC816 1.4553; Eb264E 2.0 |
| `0x147DEe2b…` | 11 ETH on 2 May 2022 | F987f2 5.5; 763372 4.0; b0C431 0.7; EeE716 1.0 |
| `0x8B145840…` | 11 ETH on 23 May 2022 | e936f4 1.0; 135300 3.0; A814BB 3.0; 884454 2.0 |
| `0x41f02460…` | 5 ETH on 27 Jun 2022 | 2A970d 0.5; 0125f2 2.0; 6CBFDA 2.0 |
| `0x5b7B7175…` | 5 ETH on 9 Aug 2022 | one Disperse call: aA3677 1.3; DE1fDB 2.5; E53B43 1.1 |

Direct Safe-to-seller payments account for the rest: the December 2021 first wave (9 to 23 Dec), the Quantum Season 1 pass (41 ETH, 30 May 2022), Magnum 75 (7 ETH, 11 Jul 2022), Fellowship 137 (25 ETH to `0xB69189…` for 5 of its 9 tokens, 10 Aug 2022), the September 2022 payments and North Korea (1.5 ETH on 28 Sep 2022, delivery on 7 Nov 2022). Three payments precede their delivery by months: Obscura Foundry (2.75 ETH on 23 Dec 2021, delivered 11 Apr 2022), The Heights #21 (1.5 ETH on 23 Dec 2021, delivered 23 May 2022) and North Korea. `0x045792BB…` is not an art buyer: it received 35.28 ETH in four transfers and paid monthly compensation through Disperse to 51 wallets (Jan to Jul 2022); those wallets are one of the membership sets.

Rows still without a price (43 of 158): 20 are donations, gifts, airdrops, mints or the founding deposits (NONE-EXPECTED), and 23 are UNKNOWN. The 23 are: the five Afronauts (pre-DAO; no payment on the chain), EBONY ×3 (the sender is the artist's own wallet), God's People 0075, Portrait Machine #24, Bastard Countryside #25, the !gm token, Small Set, The Endings 431, Newzztandz 061, Larva Lads #1383, y00ts #5983, the four Crewdson studies (announced as one set with a work whose 25 ETH went to another wallet) and the two tokens delivered by the agent wallet `0x41f02460` itself.

## 5. Decision routes: what was matched and how

| Route | Rows | Basis |
|---|---|---|
| Founding deposit, Twin Flames #49 | 1 | Fingerprints incubation vote; token identity inferred |
| Deposit by a Safe owner | 4 | sender is an owner; no public record |
| Pre-DAO launch, Afronauts | 5 | RAW on X 2 Nov 2021; Mirror 17 Aug 2022 |
| First Curation Committee window | 46 | INFERRED by Safe payment dates, 9 to 23 Dec 2021 (three deliveries came later: Obscura Foundry, The Heights, and the unpaid EBONY on 18 Jan 2022); A08 of 19 Jan 2022 states the first committee's tenure was complete |
| Curation Committee 2022-01 | 26 | INFERRED by date and payer (agent `0x78055C`), 23 Feb to 11 Mar 2022; A09 |
| Community Curation first season | 5 | INFERRED by date and payer (agent `0x35DBc6`), 28 Mar to 12 Apr 2022 |
| April season | 7 | INFERRED by date and payer; Urban Anomalies PROVEN by RAW's 11 May 2022 post naming Ben Zank |
| Seasons 3, 4, 5, 6, 7 | 4, 3, 3, 3, 1 | INFERRED by nominee match in the forum thread and payment date; the forum records no winner |
| Ad hoc: Quantum Season 1, Magnum 75, Fellowship 137 | 12, 5, 9 | PROVEN by RAW's own Mirror and X statements |
| Donation by DT Luiz | 6 | PROVEN statement (X 4 Apr 2022) and votes A14/A15; sender-to-person link inferred |
| Donation by D'Amico | 1 | PROVEN by Mirror "RAW Data"; sender-to-person link not stated |
| Gift | 2 | RAW posts on X, 5 and 9 Jul 2022 |
| Airdrop, mint | 6 | zero-address mints, or X 7 Sep 2022 for Sadéos |
| Unclear | 9 | no payment, no announcement |

Routes with a PROVEN tag: 43 of the 158 RAW rows; INFERRED 106; UNKNOWN 9. A season match is INFERRED because the forum shows the nominations and the chain shows the payment, and nothing on the record connects them. Two timing facts follow from the chain and are stated in the rows: the Quantum Season 1 pass reached the Safe and was paid on 30 May 2022, while the Mirror post dates it June 2022; and the April-season payments of 3 May 2022 precede the Season 3 thread (12 May) whose nominees are matched to the 2 Jun 2022 payments.

## 6. The 30 museum works that never entered the Main Vault

3 Gregory Eddi Jones "49/23" (minted straight to `0xfEaE88…` on 2 Jan 2025, multicall), Misha de Ridder "water makes us wet" (Foundation, in `0xEF5245d9` from Aug 2021, to `0xfEaE88…` on 11 Jul 2023), Devendra Banhart "Crystal Scum" (Foundation, same path, 11 Jul 2023) and 25 Alejandro Cartagena Archive tokens (OpenSea Shared Storefront; from `0xBCD11037` to `0xEF5245d9` on 20 and 23 Aug 2021, then to `0xfEaE88…` on 18 Nov 2022). All 30 went `0xfEaE88…` to `0x6DAA633C` (social.6529.eth) on 4 Nov 2026 and to the museum Safe on 29 Nov 2026. None of their transfers involves the Main Vault (Blockscout instance transfers). The register finds no price for any of them: the legs into `0xfEaE88…` are not sales on their face, and the earlier Foundation auction prices were not extracted. Route, status: PROVEN as "not RAW"; price UNKNOWN.

## 7. What is not closed

1. Which token each payment paid for. The chain shows the money, not the order. Groups are split equally; 0.4 to 1.99 ETH returned by many sellers has no explanation on the chain.
2. The reason for the returns (marketplace fee refund, discount, or something else). Unexplained.
3. Who wrote the Discord polls' results for Community Curation and ad hoc picks. No tally survives; no season thread names a winner. Every Season route is therefore INFERRED.
4. The first committee's members and picks (Dec 2021 to Jan 2022). Only A08's remark that its tenure was complete is on the record.
5. Who is behind `0x5A6a2f4C` (Twin Flames #57), `0x0BC4f582` (Carpoolers), `0x5C2a00d4` (September 20: Set 1 #1) and `0xc8a803ea` (Bethells). Their posts on X name the donor; the wallets are unlabelled.
6. Who owns `0xfEaE88…`. The earlier notes infer Assembly; nothing proves it.
7. USD values: none filled (section 3).
8. Four sale prices (section 3) were read in an earlier pass; per-token Carpoolers prices and any other sale on the way to the museum are not extracted.
9. Payments from the Safe that match no seller: 0x509A83 3.6 ETH (21 Dec 2021), 0xc2Fe 1.0 ETH (21 Dec 2021, a Safe owner), 0x799E1F 0.75 ETH (21 Dec 2021, the creator wallet of Twin Flames #57), 7.0465 ETH to the operator on 28 Jan 2025, and the sibling Safes (Finance 475 ETH in, OPEX 25 ETH). They are not art payments on their face and are not in the register.
10. Light Years (A22, 70 ETH, 31,336 yes / 3,250 no): approved; no transfer of the contract touches any RAW Safe (as the earlier README says).
11. Whether the artists in `not shown` rows were members. Absence of a record is not a finding.

## 8. Differences with the existing notes

- "117 rows with no payment" (`notes/onchain/README.md`): after following the intermediate wallets and early or late payments, 115 of 158 RAW rows have a payment; 23 remain UNKNOWN.
- The README's "marketplace-fee refund pattern" is not explained by the chain; the register reports paid, returned and net and does not name a cause.
- `notes/x/X-RAW-DAO-search.md` labels "From the Other Side" as Rizacan; the museum catalogue attributes it to Michelle Viljoen (confidence "high"), and the minter wallet is michelleviljoen.eth.
- The X notes name the Quantum Season 1 artist "Michael Jelinek?"; RAW's own Mirror post names Mercedes Jelinek.
- The notes call the Twin Flames #57 sender "DT Luiz"; the chain sender is an unlabelled `0x5A6a2f4C`. The link is the same-day post, not a label.
- Mirror dates the Quantum Season 1 purchase to June 2022; the 41 ETH payment and the 12 tokens are dated 30 May 2022 on the chain.
- The ledger lists the ENS name twice (rows of 14 Oct 2021 and 19 May 2022); it is one token that left and returned.
- `0x045792BB…` is a compensation Disperse payer, not an art agent (the older notes group its movements with the buyers).
- Where the museum catalogue and a token's own metadata differ on a title, the register shows the museum's.

## 9. Rules kept

Read-only everywhere; files written only in this folder; nothing under `nua-server/` touched; no commits; no Discord, no browser, no wallet. Quotations from public posts are short and attributed. Requests to Blockscout, the Safe Transaction Service and the Snapshot hub were paced and cached.
