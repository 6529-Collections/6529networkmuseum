# 2026-11-29 - The Collection in Museum Standards

The essay `records/essays/public/the-collection-in-museum-standards.md` is the
text the "In museum standards" sections of the rebuilt site link to. punk6529
asked for "a section of the website (in essays I guess) explaining the museum
ontologies". It is the Museum's first essay that belongs to no work, artist,
acquisition or series, so it lives in its own folder, `records/essays/public/`,
and is published as its own `RESEARCH_PUBLICATION`, `6529NM-RP-0005`, kind
`collection_essay`, at `/museum/network/research/the-collection-in-museum-standards`.
`RP-0004` stays reserved by `scripts/salgado_public_entities.py`, whose test
asserts it is never emitted. Release 3 should publish the text as a
`PRV_DOCUMENT` of kind `essay` with `documents` links to the six subjects.

## Choices

- The worked example is David Seymour, *Patrolling the border between the
  Negev Desert and Jordan*, 1952 (`6529NM.2026.002.01`, `6529NM-W-0024`): the
  only work in release 2 with an AAT type, two AAT role terms, a ULAN number
  and a Wikidata number. Casey Reas, *CENTURY #31*, supplies the generative-art
  terms and the token class question that closes the essay. Salgado has no AAT,
  ULAN or Wikidata identifiers in any Museum record yet, so it is not used.
- Every identifier was read from the release 2 payloads on 6529's IPFS
  gateway (manifest `bafkreigf6ylp2egyomdgi5eaxbpj2mibo2s4u4zdhmu7fmnszgvyi2c3i4`)
  and checked against the Getty pages and the Wikidata API on 29 November 2026.
- IIIF: the Museum's manifests (toolkit v0.4.2) name no Image API service, so
  the essay says viewers scale whole files; it makes no deep-zoom claim for the
  Museum's images.
- The registry is described as running on Sepolia, with files served from
  6529's IPFS node, as `6529-provenance/docs/deployments.md` states.

## Sources that refused automated reading

Collections Trust's Spectrum pages returned HTTP 403. The Spectrum facts come
from Museums Galleries Scotland (21 procedures, nine primary, Accreditation)
and the Museums Association (5.1, September 2022). The Getty's vocabulary
landing pages render without text; the per-vocabulary "About" pages were used.

## Open

- Independent review of `6529NM-RP-0005`.
- The release 3 builder sets each document's kind; it should give this text
  `essay`.
- TGN appears only as a description; no Museum record names a TGN place yet.
