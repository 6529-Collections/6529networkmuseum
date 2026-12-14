# Sources and chronology

Times are UTC. Evidence classes follow the Museum's record model: A for a direct chain read, D for a published page or post. "Museum evidence" means a file already in this repository, re-read for this note on 14 December 2026.

| Date and time (UTC) | Event | Source | Class |
|---|---|---|---|
| 27 November 2020 | *Chromie Squiggle* entered as project 0 on the original Art Blocks contract, priced at 0.035 ETH | Museum series essay, note 6 (the Museum's reading); not re-read for this note | A, via the Museum |
| 30 November 2020, 09:26:24 | *Chromie Squiggle #1739* minted by a call to `purchase(0)` paying 0.035 ETH, block 11,359,304, transaction `0xed87c8552914a5110967b24a77a8ee256a0d69b516eeca355fcfe2570f76b8a5`, to `0xf983557ec70fbf1a4b1e247af7bf10247e9b69c4` | Transaction and block read from two RPC providers, 14 December 2026 | A |
| 16 January 2021, 21:13:03 | Public minting paused at block 11,668,635, with 9,037 tokens minted, numbers 0 to 9036. Every public mint paid 0.035 ETH | Museum evidence: `evidence/chromie-squiggle-token-set/derived/token-set.json`, phase counts and mint values | A, via the Museum |
| 16 to 31 January 2021 | 32 more Squiggles minted through the artist's address after the pause, so 9,069 tokens existed at the end of January | Same token set, mints counted by month | A, via the Museum |
| 8 April 2026, 14:42 | SquiggleDAO announces the Display Station, running Snowfro's C++ port of the script | SquiggleDAO post on X | D |
| 17 September 2026, 21:27 | SquiggleDAO announces the Artist Box | SquiggleDAO post on X | D |
| 20 September 2026 | ab5d.xyz reads the project script from Art Blocks' index; its SHA-256 matches the Museum's copy | ab5d.xyz essay; hash recomputed for this note from the Museum's copy | D and A |
| 23 September 2026, 10:47:11 | #1739 transferred from `0xb4496906d6ea2685e7a46a14baefae9fe3bf0d2f` to the ab5d.xyz Safe, `0xdd19308a9731cdecb67e0d80ca6823394208c045`, block 26,039,422, transaction `0xa6b6e7a705728c6d3c26eaf9c1cdf4b0c5e8598aa2ad580f49b6b24002e15522` | Receipt and block read, 14 December 2026 | A |
| 13 December 2026, 20:07:23 | ab5d.xyz release 1 sealed on its 6529 Provenance registry, `0xAB5Db80B65b25eC637B7641Dc4050FB0323F1E62`, block 26,623,625, transaction `0x76be00e7987631137acb1de820b715ba8eebcfd98830f267f98800ed089367eb`. It includes a project record for *Chromie Squiggle* and a work record for #1739 | Receipt and block read, 14 December 2026 | A |
| 14 December 2026, 08:23:59 | ab5d.xyz release 2 sealed, block 26,627,298, transaction `0xf0972bfebac22d369ffc60d72f88eac2a6e55309dfce340e489b0ca64eb42bbf`. It covers other works, not #1739 | Receipt and block read, 14 December 2026 | A |
| 14 December 2026 | `ownerOf(1739)` returns the ab5d.xyz Safe at block 26,627,456 | Contract call, 14 December 2026 | A |

## Not checked for this note

- The holders of #1739 between its mint in 2020 and its transfer in September 2026.
- Whether Snowfro's C++ port is public, and whether its output matches the stored script.
- How many Artist Boxes have been delivered, and to which museums.
