# Gift votes: what the Network's vote decides

The Wave decisions on the Salgado gift (`6529NM-GOV-1344468`, 30 August 2026) and the Assembly gift
(`6529NM-GOV-1623969`, 6 November 2026) ended their `authority_effect` with "This decision does not
itself accept, acquire, or accession any work." The sentence matched the Museum Gifts, Acquisition
Programs, and Funding Assets Policy, under which a clearing vote selects the exact gift and formal
acceptance follows the checks, but it read as if the vote decided nothing.

Both now end: "The vote decides that the Museum takes this gift. Under the gift policy adopted on 10
August 2026, the Museum formally accepts and accessions the works once they arrive and pass its title,
rights and custody checks." Both votes came after the policy's adoption. The Salgado record already said
that acceptance and accession follow the checks, so its earlier sentence now lists only the checks:
"Donor authority, legal title, gift terms, rights, technical review, transfer, custody receipt, condition
and preservation are checked after the vote." The records were resealed
(`payload_sha256` and the envelope's content hash), after checking that resealing each unchanged record
reproduced its committed bytes. No other record cites either record's digest.

The policy adoption itself, `6529NM-GOV-1282091`, keeps "does not itself accept, acquire, or accession
any work or asset": adopting a policy accepts nothing. The earlier gift votes, `6529NM-GOV-1276093`
(lot .002) and `6529NM-GOV-1296797` (lot .003), already say that the Network voted for the gift, and
.003's says when the Museum accepted the work.

The essay *The Collection in Museum Standards* linked the retired preview address
`6529.io/museum/network-onchain`. The sentence the note supports now names the Museum's site at
6529.io, which checks every record in the browser before showing it, and the `[^registry]` note gives
`6529.io/museum/network`. The visitor corpus bundle and the release record manifest were regenerated.

## Accession is its own step (review, 6 Dec)

Review pointed out that "the Museum formally accepts and accessions the works once they arrive and pass its
title, rights and custody checks" made those checks sufficient for accession. The accession standard does not:
formal gift acceptance does not move an object to `accessioned`, and the Assembly lot's accession statement is
still `not_complete` although its works arrived. Both records keep the first sentence, "The vote decides that
the Museum takes this gift.", and now say that the Museum formally accepts the works after they arrive and pass
the policy's checks, and accessions them after its accession review is complete.
