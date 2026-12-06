# Essay sections, the Museum's statement, and the Safe's signers

Three additions for the next release on the beta.3 registry.

## Essay sections and summaries

`records/publication/essay-sections.json` (schema `schemas/essay-sections.schema.json`) gives each of 42 essay-like
texts a section and a one-line summary: 9 `collection` essays about the Museum's acquisitions, 4 `guide` texts on
rights and on the Museum's standards, and 29 `research` texts, the *A field of practice* study, its 27
institutional profiles and the study of adjacent practice. The release builder copies each entry into the text's
document record as `ext.6529networkmuseum.essay_section` and `ext.6529networkmuseum.summary`; the Essays page
groups by section and shows the summary in place of the first sentence. Each record keeps its kind.
`tests/test_essay_sections.py` checks that every path is a text in the tree and that every profile is listed.

The lot essays chosen are `community-funded-acquisition.md` for lots .004 and .006, both Salgado texts of lot .005
(`forest-water-and-community.md` and `acquisition-narrative.md`), and `gift-and-acquisition.md` for lot .007.
The per-artist studies of lot .007 are not on the Essays page.

## The museum of the network

`docs/the-museum-of-the-network.md` is the owner-approved About text as a statement, filed under About with the
Museum's other statements, so any reader of the registry can show it. The live parts of the 6529.io page, the
Safe's signer list and the live counts, are left out. One sentence that pointed to the live list now says the
signers can be read from Ethereum, and the "Check it yourself" section no longer names 6529.io's home page.
punk6529's invitation stays as a quoted, attributed passage. The text is one of the explicit manuscripts in
`scripts/generate_public_publication_inventory.py`, so the publication inventory and the visitor corpus bundle
carry it, and the release builder publishes the texts that inventory lists.

## The Museum Safe's signers

`evidence/museum-safe-signers-2026-12-06/safe-signers.json`, written by `scripts/acquire_museum_safe_signers.py`,
records the Museum Safe (`0xbECfa2bA5a782D11E1a0e821E8F2e30b6684178c`, Safe 1.4.1) as read on 6 December 2026:
2 of 7 signers, and every owner and threshold change since its creation on 21 February 2026, read from the Safe's
SafeSetup, AddedOwner, RemovedOwner and ChangedThreshold events on Ethereum mainnet. Replaying the events gives the
owners and threshold the chain reports. One signer has a 6529-chain identity (nws_maybe); for the other six the
gateway returns none. The registry's release builder, which lives outside this repository, reads this folder and
publishes it as a `chain_state` observation, `6529NM-SAFE-SIGNERS-20261206`, one subject per snapshot, so the next
signer change is a new snapshot beside this one. The script reads through `scripts/safe_fetch.py`, and
`--block 26570813` reads this snapshot's chain fields again. The identities are read again at that run's time,
which `identities_read_at` records, so they can differ if a signer's 6529-chain identity has changed.
