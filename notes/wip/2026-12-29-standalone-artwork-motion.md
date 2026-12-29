# Direct gifts of standalone Ethereum artworks

Draft for a Museum vote. [SonOfLasG’s proposal #1782477](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=e611f2fd-ebf0-4d68-bd7e-63695d362c3c) would also approve the Face to Face adapter. This alternative reserves each adapter for a separate vote. The existing policy applies until a vote adopts an amendment.

Some artists make one transferable work per smart contract. When the work has no token ID, our gift policy asks the donor for a number that does not exist. Inventing token zero could confuse the work with an actual token. The Museum can identify the work by its contract while retaining every curatorial and custody check.

## Motion

At the decision time of an adopted vote, replace item 3 of section 4 of the [Museum Gifts, Acquisition Programs, and Funding Assets Policy](https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=6387c484-c602-4a2f-8d8b-456395cf077f) with the following text and adopt the rules below for future direct gifts.

> 3. Artist, title, date, project or collection, edition and, for every on-chain object, a stable CAIP-19-shaped identifier alongside the chain, contract and token ID. For a direct gift of a qualifying standalone Ethereum artwork without a token ID, provide the chain, contract and Museum work key defined below instead of the CAIP-19-shaped identifier and token ID.

### 1. Which works qualify

One Ethereum mainnet contract must identify exactly one transferable artwork. The registrar must establish from the artist’s documentation, code and provenance that control of that contract conveys control of that work. Use the existing token route whenever it identifies the work. Exclude collection administration, wallets, registries, shared models, editions, unclear control and any work excluded by existing Museum policy.

### 2. How the Museum identifies the work

Approve the Museum’s internal identifier profile nmwork1, version 1. The work key is `eip155:1/nmwork1:` followed by the contract’s validated nonzero address in lowercase, including `0x` and exactly 40 hexadecimal digits. Omit both token ID and CAIP-19 fields. The profile has no registered CAIP-19 status. Transfer leaves the key unchanged.

For example, the contract of Face to Face 0041 would give `eip155:1/nmwork1:0x8e428672f169be2245c82d07ecfd312fcec40041`. A token suffix or another chain is invalid. This example confers no status on the work.

Resolve each address at a recorded finalized block on Ethereum mainnet. Preserve the original address, deployment transaction, code and digest, interface source and dependencies. Check all catalogue identifiers for duplicates. Stop on empty code, conflicting identity, redeployment, an upgrade or unexplained change until independent review resolves the discrepancy. Never reuse the key for a different work.

### 3. Before the first gift vote for each contract family

Publish a versioned method for checking that family’s ownership, transfers, sales and dependencies, with an independent technical audit and passing examples of valid and rejected transactions. Obtain separate Museum TDH approval of the exact method and version before use. Changes require renewed approval. Require end-to-end tests of proposal, receipt, catalogue, duplicate detection and publication using the same key. Keep the route closed if a required system cannot represent it faithfully. Existing registry governance retains authority over registration and publication.

### 4. Before each gift vote

Publish the complete section 4 package for the exact gift. Confirm the donor’s authority, ownership history, title terms, rights, preservation plan and ability to reproduce the work. Disclose all powers that can alter control or output, including upgrades, delegates, forced sales and external dependencies. An independent reviewer must demonstrate receipt and onward transfer using a simulation of the intended Museum Safe with its current configuration. Publish the results and evidence references without sensitive operational details. Never conduct a live test. Defer the vote if a required check fails.

### 5. Before transfer and at receipt

Require a separate winning Museum TDH vote on the exact gift. Before issuing instructions, verify the decision, donor, chain, work, receiving Safe and cancellation of all listings. Repeat the simulation if relevant conditions change.

Require documented gift intent and no consideration. Check the actual transfer call, including any inner call, and reject a sale even when it emits an ownership transfer. Match each approved work to its successful finalized transaction, block hash, emitting contract, log index, sender and recipient. Verify ownership immediately before transfer, at the finalized receipt block and at the later custody check. Review intervening events and outstanding listings. Stop for unresolved discrepancies.

### 6. Limits

All other gift, title, rights, custody, permanent holding, display, preservation and accession rules continue unchanged. Control alone conveys no additional copyright permission. Unsolicited transfers remain unaccepted. This vote approves no work, donor, contract family, software deployment, registry entry, live transfer, purchase or accession.

A yes vote adopts this limited route and its safeguards. A no vote leaves the current policy unchanged.

## Research credit

[SonOfLasG’s proposal and examples](https://github.com/6529-Collections/6529networkmuseum/pull/161) informed this motion. The text above governs the decision.
