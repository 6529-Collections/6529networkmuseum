# When the contract is the artwork

**Draft for review · 22 December 2026 · No authority to receive a gift**

A collector can transfer one work by changing the owner of its contract.
There may be no token ledger. Giving the work token number zero would assert
that such a token exists. It could also confuse the work with a real token
numbered zero.

This proposal covers a single, transferable artwork per Ethereum mainnet
contract. The Museum must be able to establish that the owner controls the
work itself. An administrator of a collection contract may control thousands
of tokens without owning any of them. Exclude collection administration,
wallets, registries, shared models, editions and contracts whose ownership
semantics remain ambiguous. Use the established token route wherever it
identifies the work.

## Decision requested

Review the identifier and the evidence required for a direct gift. The
[registry design](../../docs/external-works-registry.md) reserves namespace
approval to governance. A merge preserves this proposal for review. It
confers no authority to register a subject, accept a gift, instruct a donor,
publish a Provenance assertion or assign an accession number.

## Proposed Museum profile, version 1

Use the existing chain and contract fields. In the standalone branch use
`token_standard: legacy_evm` with a required `asset_key`. The proposed
Museum namespace is `nmwork1`. It has no registered CAIP-19 status.
Omit both `caip19` and `token_id`. A null, an empty string and a placeholder
all fail. A legacy classification alone never selects this branch.

The key is the ASCII string `eip155:1/nmwork1:` followed by the lowercase
contract address, including `0x` and exactly 40 hexadecimal digits.
Reject the zero address. Validate the input address before lowercasing it
for storage. Keep the source spelling in the evidence. Reject whitespace,
suffixes, other chains and disagreement between fields. A proposal uses
`chain_id: "eip155:1"`. An object record uses the integer `1`.

Resolve the address on chain 1 at the recorded finalized block hash. Retain
the deployment transaction, runtime code and its digest, the ABI source and
any implementation or parent dependencies. Reject empty code. Check the
deployment against the artist's project. Stop for review on a different
deployment at the same address, an unexplained code change, an upgrade or
an existing catalogue identity for the same work. Compare chain and address
across profiles before registering. A sale changes the custody record. It
leaves the work key unchanged.

## Changes to the record flow

| Stage | Proposed rule |
| --- | --- |
| Proposed gift | Keep the proposal ID, candidate IDs, donor evidence, curatorial case, rights and governance requirements. Give each object its own contract observation. A shared block can cover several addresses. |
| Object record | Select exactly one identity branch. Retain all common custody, title, rights and completion checks. Require a reference to the reviewed control report for the standalone branch. |
| Gift authorization | Carry the same key and contract from the approved schedule. Bind each object to its own receipt transaction and log index. Reject duplicates and omissions. |
| Publication | Carry the exact key under an approved scheme in Provenance. Keep the Museum ID, external work key and Safe account distinct. Hold publication if a consumer requires an ERC token. |

The [executable draft](../../tests/test_contract_artwork_profile.py) applies
the alternative to copies of the three existing schema fragments in memory.
The active validators continue to reject unsupported records. Before
activation, update the full proposal envelope, dossier builder, receipt
verifier, duplicate checks, manifest and Stream adapter together. Document
the mapping in [Stream interoperability](../../docs/stream-interoperability.md).
Require an approved namespace and an audited interface adapter for each
supported contract family. Do not derive new subject hashes before that
decision.

## Evidence for a direct gift

1. **Before a vote.** Identify each contract and proposed donor. Capture
   the owner at a finalized block. Distinguish an artist's retained work
   from one reacquired on the market. Document intervening transfers and
   the donor's authority to give the work. Record title terms separately.
2. **Before sending instructions.** Confirm the decision and its precise
   scope through the Museum's normal process. Verify the intended Safe,
   chain and sender independently. Review all ways ownership or output
   could change, including administrators, upgrades, delegates, recovery,
   forced sales and dependencies. Check outstanding listings and whether
   they survive transfer. Require cancellation and verify the result.
   Simulate receipt and an onward transfer from the Safe on a fork.
   Record the calls, results and reviewer. Do not ask the Safe to sign a
   live test. Defer the gift if any required operation is unavailable.
3. **At receipt.** Retain a successful finalized transaction and block
   hash. Match the exact emitter, decoded event, prior owner, recipient
   and log index against the approved schedule. Check the owner immediately
   before transfer and at the finalized receipt block. Inspect subsequent
   logs in the block and repeat the ownership and listing checks at the
   custody observation block. Stop on conflicting evidence. A log alone
   cannot establish custody. A contract with different transfer semantics
   needs a separately reviewed adapter.
4. **After receipt.** Preserve the evidence and record custody, gift
   acceptance, title and accession separately under the
   [accession standard](../../docs/accession-standard.md). A transfer or
   vote alone cannot complete these steps.

## One worked example · Face to Face 0041

Proposed key for [0041](https://face.han.io/0x8e428672f169be2245c82d07ecfd312fcec40041)

`eip155:1/nmwork1:0x8e428672f169be2245c82d07ecfd312fcec40041`

The child contract identifies the work. The parent supplies the model.
The [creation receipt](https://etherscan.io/tx/0x8202fdc97ef0eac3fb4da01329cedd6d5f0a221b948eb415f58c54620a3a4aca#eventlog)
records the child's `FaceCreated` at log 433 and the parent's `Created`
at log 434 with the child address as the first indexed argument.

### What the code permits

On 22 December 2026, Etherscan reported exact source matches for the
[Face](https://etherscan.io/address/0x8e428672f169be2245c82d07ecfd312fcec40041#code)
and [FaceToFace](https://etherscan.io/address/0x42348fa4f0f60a04dd9e7468650728fabaccc796#code)
contracts.

- Only the owner can call `transferOwnership(address)`, `listForSale(uint256)`
  and `cancelFromSale()`. A direct transfer rejects the zero address,
  cancels an active offer and requires no receiver callback. Confirm that
  the intended Safe can exercise these controls in a separate simulation.
- Anyone can call `buyNow()` at the exact active price. Both paths emit
  `OwnershipTransferred(address,address)` with both owners indexed.
  In [an actual sale of 0041](https://etherscan.io/tx/0x60cdc00c10fcff6114047d79862dd01fb9c8b0e0d760cbfbfe912bb508642375#eventlog),
  log 187 records `SaleCompleted` and log 188 records `OwnershipTransferred`.
  A verifier relying on log 188 alone could misclassify that sale as a gift.
- For this direct gift adapter, require the successful zero-value call to
  this Face from the approved sender with the Safe as the decoded argument.
  Inspect the inner call for a batched transfer. Reject a sale event from
  this Face in the receipt. Stop if the call path cannot be established.
  The donor's statement and title documents establish intent separately.
- The Face fixes its seed and parent at deployment. The reviewed child
  exposes no artist override, upgrade or seizure function. The parent's
  artist can collect the parent's balance. The freeze prevents further
  teaching and a second freeze. The parent has no setter for a Face's owner.

### Reproduce the observation

Use Ethereum mainnet archive reads at [block 26,679,495](https://etherscan.io/block/26679495).
Confirm block hash `0x4459d680292053d2ab671acf7dac48bca9173b1c19feb680535adb2a7c112282`.
These historical observations establish neither present ownership nor Museum receipt.

| Read | Result |
| --- | --- |
| Child `parent()` | `0x42348fa4f0f60a04dd9e7468650728fabaccc796` |
| Parent `isFace(0041 address)` and `frozen()` | Both true |
| Child `owner()` | `0x9d61df64ad9d952a363c2aadf678f33ba66e2a6f` |
| Child `currentOffer()` | Inactive, zero wei |
| Child `face()` | 1,024 decoded bytes, SHA-256 `db11f5146de9bca76b1119c62c152bab6716f1588ab9e76b71aa9d050be80cb2` |

The decoded `faceHTML()` string contains the same 2,048 hexadecimal
characters as the pixel buffer. This comparison checks the data only.
The renderer uses a 32 × 32 canvas, equal RGB channels and opaque alpha.
Preserve its HTML separately. Generate the public derivative from the raw
bytes without running embedded scripts on a Museum page. Preserve the seed,
weights, parent code and drawing instructions alongside the output.

### Safe custody precedent

At the same block, [Face 439](https://etherscan.io/address/0x259a180dc24d2d48e66994bf6f34af22e0285f7a)
reported [this Safe](https://etherscan.io/address/0x5078d1e25a84a3aa133c9c5de5c46c84384ddd93)
as owner after a [batched transfer](https://etherscan.io/tx/0x4c505d49d376c832a8d87197d90192b360fd1d52cc5643771942f2514ad01782)
containing `transferOwnership(address)`. Both that Safe and the
[Museum Safe](https://etherscan.io/address/0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c)
returned `1.4.1` from `VERSION()` and the same `masterCopy()` address.
The Museum still needs to simulate receipt and onward transfer with its own configuration.

## Artist clarification before acceptance

The proposer must record the applicable licence, credit and rights holder.
For any ambiguity about independent rendering, third-party exhibition,
storage of executable HTML, preservation copies, migration or redistribution,
ask the artist in writing. Attach a public-safe summary of the answer and
its scope to the review. Record unanswered questions explicitly. If the
intended use depends on an unresolved grant, refer it to the Museum before
acceptance. Do not infer an additional grant from contract control.

[Existing policy](../../RIGHTS.md#display-of-the-collection) governs display
of works the Museum holds. This pre-acceptance review leaves that policy
intact. No artist permission or commitment to donate 0041 is asserted here.

## Questions for maintainers

- Should the Museum register this profile or use an existing approved
  identifier with the same collision rules?
- Which body approves the interface adapters and records their versions?
- Which evidence references should the Museum and Provenance share for
  contract observations and independent rendering?

The separate acquisition proposal can cite this review once the Museum has
settled the general rule.
