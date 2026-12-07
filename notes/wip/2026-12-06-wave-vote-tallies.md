# Wave vote tallies

The full tally of each Museum decision the 6529 Network took by a Wave vote, read from the 6529 API on
6 December 2026, for release 10 on the beta.3 registry.

## What the repository holds

- `evidence/wave-vote-tallies-2026-12-06/`: the API's 119 answers byte for byte, one tally per decision derived
  from them, a summary and a manifest; its README gives the method, the checks and the limits.
- `scripts/acquire_wave_vote_tallies.py`: reads the answers through `scripts/safe_fetch.py` and derives the
  tallies; `--derive-only` derives them again from `raw/` without the network.
- `tests/test_wave_vote_tallies.py`: the manifest hashes every file, one tally exists per Wave-vote decision, the
  tallies derive again byte for byte, and the totals are the sums of each list.
- `docs/catalogue-model.md`, "Vote tallies": the record shape.

## The record shape

Each decision gets a `PRV_OBSERVATION` `api_status`, `<decision>.TALLY-01`, whose `body.result` is the tally's
`result` unchanged, and a new version citing it with `supports: vote_tally`. A decided vote also gets `body.vote`
`{for, against}`, the sums of the list. Release builder change 22 makes both. It publishes a package only when
`review.json` in it approves the package's manifest by its SHA-256, from a reviewer who is not the constructor.

## The figures

36 decisions: 17 in the Museum Wave, 3 on The Memes Main Stage and 16 Keys and Gates selections. 1,347 voter rows,
294 distinct profiles. For the 35 decided votes, all 1,327 counted weights recompute from the vote changes under the
24-hour time lock. In every tally, the voters with a weight above 0 equal the Wave's voter count. The Wave's stored
total differs from the list's net by 0 to 52 TDH in 34 votes, and by 3,546,361 in `6529NM-GOV-1052437`.
`6529NM-GOV-1052714` was still open when read.

## Open

- The release-3 build read `6529NM-GOV-1282091`'s rating as 0 from a note on a later readback, so its
  `.API-01` observation on the registry says 0; the API's figure is 109,017,036. A correction is not part of this
  change.
- The handles and primary wallets are the API's values at the read.
