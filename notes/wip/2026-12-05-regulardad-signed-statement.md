# RegularDad's statement as purchasing agent (5 December 2026)

RegularDad signed the Statement of Purchasing Agent for Chromie Squiggle #6529, lot
`6529NM.2026.006`. Base: `main` at `af2fc974`.

## What was signed

- Text: the 899 bytes the Museum posted in the Museum Wave on 4 December 2026, 13:20:06 UTC
  (serial 1738230), under the heading "6529 Network Museum - Statement of Purchasing Agent".
  SHA-256 `e42251d30c39e6dbbf322bc3268f8471c91818d4ebf44a5c4f13783752eec663`.
- Signer: `0x7b5af6790381f932abae790e8b0d0ff50e287f8e`. regulardad.eth resolves to it and back,
  and RegularDad's 6529 profile lists it. The profile does not list the purchase wallet
  `0x4616575b0fb13c2ea80b24d9236b9031fd8af8c2`, which the text names.
- Scheme: EIP-191 `personal_sign`. `cast wallet verify` and `scripts/eip191.py` recover the signer.
- Published at Etherscan signature 344228. RegularDad posted the link in the Museum Wave on
  5 December 2026, 14:28:20 UTC (serial 1740363).

His signature of 29 November (Etherscan 343942) over the first text is not used. That text said
he paid the seller "from this address" and was signed from the profile wallet, not the purchase
wallet.

## What the text names, as read from the chain

- `0x618d011c…`: the Museum Safe's transfer of the card proceeds to the purchase wallet,
  recorded in the funding package.
- `0xcafeb32b…`: the seller's transfer of the token to the Museum, block 26,227,049, recorded as
  the custody receipt of `6529NM.2026.006.AQA-01`.
- `0x8895c9e8…`: the payment, 3.01 ETH from the purchase wallet to the seller, block 26,227,396,
  recorded as the authorization's payment transaction.

## Record

`6529NM.2026.006.STMT-AMD-02`, `SIGNED_STATEMENT_AMENDMENT`, kind
`purchasing_agent_statement`, supersedes `6529NM.2026.006.AQA-01`'s statement about the executing
agent. Evidence: `evidence/signed-statements/regulardad-purchasing-agent-statement-2026-12-05/`.

The validator required the signer to be the executing agent and every event to come from it.
Two changes, both in the accession standard:

- `signed_statement.signer_link` (kind `profile_wallet`) names the acting wallet and a retained
  6529 profile reading. When the signer is not the executing agent the link is required, its
  acting address must be the agent, the signed text must name it, the statement's own evidence
  manifest must list the reading, and the reading must give the profile's wallets under the
  signatory's handle with the signer among them. The projection keeps the handle and the
  profile's three wallets with their ENS names.
- For a seller-direct delivery the custody receipt comes from the seller, and the payment moves
  no token.
- The Safe's transfer of the proceeds is bound as an `agent_funding` event: the transaction runs
  from a Safe signer to the Safe, and `credited_wei` (2,513,665,000,000,000,000 wei) is read
  from the Safe's inner call to the purchase wallet, which must succeed.
- The signed text must name every bound transaction, and every transaction hash in the text
  must be bound. `recorded_in` must reach the recorded event with every compared field.
- The evidence fixes only a window for the signing, so the statement records `signed_between`
  (4 December 2026, 13:20:06.513 UTC to 5 December 2026, 14:28:20.803 UTC) and `published_on`
  (5 December 2026) in place of `signed_on`.
- The curated summary in `signature.json` names the seller by role only; the seller's address
  stays in the provenance schedule and the retained chain evidence.

## Pages

The purchase essay, the acquisition page and the chronology carry the statement; the chronology
quotes the signed text in full. The earlier amendment's wording stays on each page, so the
publication lines gain a sentence. The current view gains a line.
