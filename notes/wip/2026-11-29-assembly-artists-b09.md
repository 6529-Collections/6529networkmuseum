# Assembly artist batch B09: construction note

- **Date:** 29 November 2026
- **Lot:** `6529NM.2026.007`, The Assembly Collection
- **Batch:** B09, photographers of the NFT period
- **Records:** AGENT and ARTIST `0180` to `0186`, constructed review-pending in their own review scope
- **Data module:** `scripts/assembly_artists_b09.py`; test `tests/test_assembly_artists_b09.py`

## Artists and records

| Artist | ARTIST | AGENT | Authority | Getty ULAN | Wikidata | Works in the lot (schedule number, reserved Work) |
|---|---|---|---|---|---|---|
| Amy Woodward | `6529NM-ART-0180` | `6529NM-AGT-0180` | provisional | none | none | .011 W-0110, .012 W-0111, .017 W-0116, .092 W-0191 |
| Claudia Pawlak | `6529NM-ART-0181` | `6529NM-AGT-0181` | provisional | none | none | .022 W-0121, .054 W-0153, .140 W-0239, .141 W-0240, .142 W-0241 |
| Gregory Eddi Jones | `6529NM-ART-0182` | `6529NM-AGT-0182` | provisional | none | none | .005 W-0104, .006 W-0105, .007 W-0106, .053 W-0152 |
| Fernando Gallegos | `6529NM-ART-0183` | `6529NM-AGT-0183` | provisional | none | none | .051 W-0150 |
| Michelle Viljoen | `6529NM-ART-0184` | `6529NM-AGT-0184` | provisional | none | none | .138 W-0237, .139 W-0238 |
| Omar Z. Robles | `6529NM-ART-0185` | `6529NM-AGT-0185` | provisional | none | none | .025 W-0124 |
| Ryan Struck | `6529NM-ART-0186` | `6529NM-AGT-0186` | provisional | none | none | .079 W-0178 |

The studies are under `records/accessions/6529NM.2026.007/public/artists/`, one per artist, with the sections
of batch B01: an opening thesis and a work in the gift, practice and development, bodies of work, the works in
this gift, sources, and numbered notes. REL block 1400–1449 is unused: Work records and `ARTIST_CREATES_WORK`
relations come with the object batches, and the validator requires no Work relation on an ARTIST.

## Authority rule

The batch follows the rule of B01 and B04: `established` needs an artist, publisher or issuer source naming the
person and a Getty ULAN or Wikidata record describing the same person by a second fact. None of the seven has
either record (ULAN SPARQL and Wikidata searches, 29 November 2026): Wikidata's only Amy Woodward (Q127164687)
is a Canadian cyclist born in 1983; its only Michelle Viljoen (Q91242201) and Omar Robles (Q55127563) are
researchers identified by ORCID with no photography facts; ULAN has no Fernando Gallegos (its closest, Luis
Jorge Gallegos, 500672266, is another Mexican photographer). All seven are therefore `provisional`. Each
identification is firm:

- Woodward: *WHO WE ARE #7* metadata names her. The three Foundation works (#11, #12, #17) carry no name;
  `tokenCreator()` returns 0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7, which she published on X on 15 October
  2021 to verify her Foundation account, and Foundation's profile for the address is @AmyWoodward with her
  website. B10 reached the same result independently.
- Pawlak: *In Translation #2* metadata names her; claudiapawlak.eth (0x71b4…9259) is the Foundation creator of
  *Impulse* and is encoded in the *Serce Matki* token numbers; her Foundation and Ephimera profiles carry it.
- Jones: contract name and metadata.
- Gallegos: metadata. His full name, Fernando Luis Gallegos Morales, is on his 2020 UANL thesis record; the
  thesis thanks Alejandro Cartagena and analyses books he edited, which ties it to him.
- Viljoen: no token field names her. Her own tweet of 23 March 2021 publishes the creator address
  0x7a92…aef8; michelleviljoen.eth resolves to it; OpenSea's collection page names her account mich_viljoen as
  owner; SuperRare's profile for Michelle Viljoen gives the same address.
- Robles: the *City* contract (OZRCITY) was created through Foundation's collection factory by omarzrobles.eth;
  his site shows *Baller* in *City*.
- Struck: metadata `created_by`; ryanstruck.eth deployed the *TV Series* contract (Manifold, not Obscura).

## Public collections

The ARTIST profile has no holdings field; holdings are class-D practice evidence (#85's label rule).
Verified: Gregory Eddi Jones, Victoria and Albert Museum, *Flowers for Donald and Countries glorious* (2018,
photobook, 38041019000496), read from the V&A collections API (record O1786572) on 29 November 2026. No public
collection record was found for the other six. Artist-claimed holdings (for example Jones's books in museum
libraries, RAWDAO for Viljoen) are not entered.

## Facts verified on chain

- Obscura Foundry: transaction 0x9ff063d8…b250 (block 14,561,448, 11 April 2022 01:31:48 UTC) burned placeholder
  tokens 150096–150100 and minted works 100002, 100039, 100074, 100088 and 100106 to one address. All five are
  in the gift (#54, #53, #52, #51, #50).
- *49/23*: the gift's contract 0x18b9…aa0b is thirdweb DropERC721M (migration), set up 6 December 2023; the
  release contract of 29 March 2023 is 0xb543…448c.

## Open items

- Pawlak: institutions and years of the B.F.A. and M.A. (CV names none; IPA 2019 lists Ryerson); *Serce Matki*
  dated 2019 (artist, token) or 2018–19 (PhMuseum).
- Jones: no source for university teaching; *Hanami Blocks* dated February 2022 in his biographies, released
  18 March 2022 by Obscura; *Flowers for donald* book listed as self-published on his current CV.
- Viljoen: *From The Other Side* described on her 2021 site as reflections of 2018–19 in New York, London and
  Japan; the release text gives five years and adds Cape Town. Exhibitions rest on her CV.
- Robles: birth year unsourced; degree institution unnamed.
- Struck: New York (bio) or New Jersey (site structured data); festival award years not given.
- The Obscura Foundry mentorship is four weeks in Obscura's announcement and three months in the Jones interview.
