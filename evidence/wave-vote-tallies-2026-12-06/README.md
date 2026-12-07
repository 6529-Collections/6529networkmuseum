# Wave vote tallies, read 6 December 2026

The full tally of each of the 36 Museum decisions put to a TDH-weighted Wave vote. For each voter it gives the
6529 profile ID, handle and primary wallet, and whether they voted for, voted against or withdrew their vote. It
gives the weight the Wave counted at its decision, the vote as they last set it before the decision, and every
change to their vote with its time. For each vote it gives the Wave's rules, when the proposal was posted, when the Wave
decided, and the totals.

`scripts/acquire_wave_vote_tallies.py` read the public 6529 API, without signing in, from 20:55:44 to 20:56:07 UTC.

| Wave | Decisions |
| --- | --- |
| 6529 Network Museum (`5f207393-5418-4a75-8738-e40edb44a94d`) | 17 `6529NM-GOV-*` records |
| The Memes, Main Stage (`b6128077-ea78-4dd9-b381-52c4eadb2077`) | `6529NM-GOV-943899`, `6529NM-GOV-1400081`, `6529NM-GOV-1430698` |
| Keys and Gates (`4ff022b3-aa17-4a0a-ba78-58f64ff1d427`) | `6529NM-AP-01-OUT-001` to `-016` |

## Files

- `raw/`: the 119 answers as the API sent them, 5,964,213 bytes in all. `waves/<wave>.json` is
  `GET /api/waves/<wave>`. `drops/<drop>.json` is `GET /api/v2/drops/<drop>`. `voters/<drop>-p<page>.json` is
  `GET /api/waves/<wave>/voters?drop_id=<drop>`, 100 voters a page. `logs/<drop>-o<offset>.json` is
  `GET /api/waves/<wave>/logs?drop_id=<drop>&log_types=DROP_VOTE_EDIT`, 100 vote changes a page, oldest first.
- `tallies/<decision>.json`: one tally per decision, derived from `raw/` alone. `result` is what the registry
  record carries; `checks`, `sources` and `notes` stay here.
- `summary.json`: one line per decision.
- `manifest.json`: the size and SHA-256 of every file, and the URL and read time of every answer.

Each answer is kept whole, profile objects included, because the voters' profiles are what this package records.
The 29 November 2026 governance package kept projections without them.

To derive the tallies again from `raw/`, without the network:

```bash
python scripts/acquire_wave_vote_tallies.py evidence/wave-vote-tallies-2026-12-06 --derive-only
```

## How the Wave counts a vote

All three Waves count TDH with a time lock of 24 hours. A voter's counted weight is the mean of their vote over the
24 hours before the decision, rounded down, where a vote against is a negative number. A vote first set an hour
before the decision counts for one twenty-fourth of its size, so `counted` can be below `cast`. When a winning drop
is decided, the Wave keeps each voter's counted weight, and the voters endpoint serves those kept weights. For the
35 decided votes the script recomputed every counted weight from the vote changes, the decision time and the time
lock, in whole numbers: all 1,327 match.

29 voters have a counted weight of 0. 27 of them set their vote back to 0 before the 24 hours began, and their
direction is `withdrawn`. The other 2 set a vote of 1 and 5 TDH too late for a whole unit to count. The Wave's own
voter count leaves all 29 out, and in every tally the voters with a weight above 0 equal that count.

## The totals

`for` and `against` are the sums of the list. `vote_total` is the final vote the Wave stored for the drop when it
decided, which the API serves apart from the per-voter list, and `list_minus_vote_total` is `for - against -
vote_total`. In 7 of the 35 decided votes the two agree; in 27 they differ by 1 to 52 TDH. In
`6529NM-GOV-1052437` the list gives 89,196,836 net and the Wave stored 85,650,475, a difference of 3,546,361. The
API gives no breakdown of the stored total, so the tally records both. Both exceed the Museum Wave's threshold of
69,000,000.

The stored totals and voter counts match the Museum's earlier records: the 29 November 2026 readbacks for the
decisions that kept a rating, and the Keys and Gates outcome records. One readback did not: the release-3 build
read `6529NM-GOV-1282091`'s rating as 0 from a note on a later read, where the API's figure is 109,017,036.

## Limits

- Handles and primary wallets are the API's values at the read. A profile that changed its handle or primary
  wallet after voting shows the new one; the profile ID does not change.
- `6529NM-GOV-1052714` was undecided at the read (status `ACTIVE`, voting open). Its weights are each voter's
  vote at the read, it has no decision time, and its decision record gets no vote counts.
- The tally records what the API returned. It does not establish adoption: the Wave status and the Museum's
  decision records do that.
