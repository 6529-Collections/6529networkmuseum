# The Collection in Museum Standards

In 1952 David Seymour photographed an armed figure, seen from behind, above a
rocky desert valley. The Museum knows the photograph as object
6529NM.2026.002.01. Other systems number the photograph, its maker and its kind
of object. The Getty files its maker under one number and its kind of object
under another, Wikidata gives the man a third, and on Ethereum the work is token
127 of the Magnum Photos 75 contract. A record that carries all of these numbers
can be read by each of those systems without asking the Museum.

The 6529 Network Museum therefore writes each record in the standards that
museums, libraries and archives already share, and names its artists and objects
with the vocabularies those standards use. It publishes the result on a
blockchain, where anyone can confirm that a copy matches what the Museum
published and when. Seymour's photograph carries these identifiers in the
Museum's record:[^records]

| Identifier | From | Names |
| --- | --- | --- |
| 6529NM.2026.002.01 | 6529 Network Museum | The photograph as an object in the Collection |
| AAT 300046300 | Getty Art & Architecture Thesaurus | Photographs, the kind of object |
| AAT 300025687 | Getty Art & Architecture Thesaurus | Photographers, Seymour's role |
| ULAN 500069009 | Getty Union List of Artist Names | David Seymour |
| Q375282 | Wikidata | David Seymour |
| eip155:1/erc721:0xe628b59d34f42b16c53f4d697f1ffd4d8d987b91/127 | Ethereum, written in the CAIP-19 form | Token 127 of the Magnum Photos 75 contract on Ethereum |

## CIDOC CRM and Linked Art

The CIDOC Conceptual Reference Model describes the history of a thing as a chain
of events. A production links a work to its maker, an acquisition moves it from
one owner to another, and each event has its time and place. The CIDOC CRM
Special Interest Group develops the model for CIDOC, the documentation committee
of the International Council of Museums. It is an international standard, ISO
21127:2023.[^crm] The group's members include the Bibliothèque nationale de
France, the Germanisches Nationalmuseum, Historic England and the Getty
Conservation Institute.[^crm-members]

Linked Art turns the model into documents a computer can fetch and read. A
community of museum professionals builds it on a subset of CIDOC CRM 7.1.3, with
the Getty vocabularies as its source of terms.[^la-model] An editorial board has
run the project since January 2019. Institutions that have taken part in its
work include the J. Paul Getty Trust, the Louvre, the Metropolitan Museum of
Art, the Museum of Modern Art, the Rijksmuseum, the Smithsonian Institution and
the Victoria and Albert Museum.[^la-community]

In the Museum's Linked Art record, Seymour's photograph is a visual item
classified as a photograph. Its production names David Seymour, whose own record
points to his ULAN and Wikidata entries, and it carries the object number and
the token as identifiers. Each document cites the registry record it came from,
with that record's version and its address on IPFS, a network that finds a file
by a code computed from its contents. The release of the Museum's record on
29 November 2026 produced 522 Linked Art documents, and all of them passed the
official Linked Art schemas.[^la-export]

## The Getty vocabularies

The Getty Research Institute keeps three lists that let catalogues name things
the same way. The Art & Architecture Thesaurus (AAT) holds concepts: kinds of
object, materials, techniques and roles. The Union List of Artist Names (ULAN)
holds people and corporate bodies connected with art, from artists and studios
to patrons and repositories. The Getty Thesaurus of Geographic Names (TGN) holds
more than three million places.[^getty-lists] The lists grow through
contributions, and the Victoria and Albert Museum and the Rijksmuseum are among
the AAT's more than three hundred contributors. The Getty names researchers in
art history, museums, art libraries and archives as their main users.[^aat]

Every entry has a number that stays the same in any language or spelling. The
Museum's record classifies Seymour's photograph as AAT 300046300, photographs,
and gives his part in it two roles: 300025103, artists (visual artists), and
300025687, photographers. Casey Reas's *CENTURY #31*, software made in 2021 that
runs in a web browser, is classified as 300266042, generative art, and
300386810, digital art (visual works). A catalogue that files its own holdings
under these numbers can set them beside the Museum's works without translating a
word. In the release of 29 November 2026, AAT terms classify sixty records and
thirty-three creators' roles.[^release-2]

## Wikidata

Wikidata describes David Seymour as a Polish photographer, and ULAN describes
him as an American one.[^seymour] A record that carries both numbers sends its
reader to both descriptions.

Wikidata is a multilingual knowledge base. Volunteers and automated programs
write its structured data, which Wikidata releases under Creative Commons CC0.
Text in its other namespaces uses CC BY-SA 4.0.[^wikidata-licensing] The data
is available to Wikipedia, the other Wikimedia projects and anyone else who
wants it.[^wikidata] Items have Q identifiers and properties have P identifiers.[^wikidata-identifiers]
P245 holds an item's ULAN number.[^p245]

The release of 29 November 2026 gives Wikidata numbers for twelve artists and
organizations, six of them with ULAN numbers as well. For Casey Reas, Q5006090,
Wikidata is the only shared authority the record names. For Seymour, Wikidata's
entry points to his ULAN number. For Magnum Photos it did not. On 29 November
2026 Wikidata's entry, Q372899, carried no ULAN number, although ULAN lists the
cooperative as 500372881, founded in Paris in 1947 with Seymour among its first
members. The Museum's record carries the Wikidata and ULAN numbers
together.[^magnum]

## LIDO

LIDO, short for Lightweight Information Describing Objects, carries descriptions
of museum objects to the online portals that gather them. A museum can then
supply one set of records to many portals without rewriting it for each.[^lido]
LIDO applies the CIDOC CRM and grew out of two earlier formats: CDWA Lite, from
the J. Paul Getty Trust and ARTstor, and museumdat, from the German Museums
Association. Version 1.0 was delivered at the CIDOC conference in Shanghai in
November 2010, and version 1.1 followed in December 2021.[^lido-background] The
LIDO Working Group of the documentation committee looks after it. Portals
publish their own LIDO profiles: the German Digital Library has one, and so does
Finland's Finna.[^lido-profiles]

In LIDO the photograph is one record. It holds the title, the object number and
the token's address, and it gives the kind of object, photographs, by its AAT
number. Its production event names David Seymour by his ULAN and Wikidata
numbers, states his roles and dates the photograph 1952. The release of
29 November 2026 made twenty-nine LIDO records, one for each work in it, and all
of them passed the LIDO 1.1 schema.[^lido-export]

## IIIF

The International Image Interoperability Framework, IIIF, is a set of open
standards for delivering images and other digital objects online with their
attribution. Its Image API serves pixels at any size or crop, which allows deep
zoom into large files. Its Presentation API describes how an object appears in a
viewer, in a document called a manifest.[^iiif] Seventy-three institutions
belong to the IIIF Consortium, among them the British Library, the Bibliothèque
nationale de France, the J. Paul Getty Trust, the National Gallery of Art, the
Smithsonian Institution and the Vatican Library.[^iiif-members]

The Museum's manifests follow Presentation 3.0. Each one places an image of a
work on a canvas, names the work it shows, and carries the record's identifiers
and rights statements beside it. The manifests point to whole image files, which
a viewer scales in the browser to show full screen or to zoom. An image that
documents a work, such as a screenshot of a live generator, is linked beside the
manifest and never painted on a canvas, so a viewer does not present
documentation as the work.[^iiif-export]

## PREMIS

PREMIS is the international standard for the metadata that keeps digital objects
usable over time. A working group convened by OCLC and RLG wrote the first
version, and the Library of Congress maintains it. The Library reports it in use
in digital preservation projects around the world.[^premis] Its editorial
committee includes members from the Library of Congress, the US National
Archives and Records Administration, the Royal Library of Denmark and Yale
University Library, and from two makers of preservation software, Preservica and
Artefactual Systems.[^premis-committee] Version 3.0 describes four things:
objects, events, rights and agents.[^premis-3]

Among the things PREMIS records is fixity, checked with a digest: a short code
computed from a file's exact bytes, which changes if a single byte does. The
Museum's PREMIS record lists every version of every record and every file a
release names, each with its digest, and records each publication as an event
with the transaction that made it. For Seymour's photograph, a preservation
system can recompute the digest of each version of its record on any copy it
holds. The PREMIS record of the release of 29 November 2026 described 589 record
versions and 702 files in this way, and it passed the PREMIS 3.0 schema that
day.[^premis-export]

## Spectrum

Spectrum is the UK's collections-management standard, developed and managed by
Collections Trust. It defines twenty-one procedures, from object entry and
cataloguing to loans, condition checking and rights management. Nine are
primary, and following them is a requirement for Museum Accreditation in the
UK.[^spectrum] The current version, 5.1, appeared in September
2022.[^spectrum-5-1] Spectrum sets out what a museum does and in what order. It
is a set of procedures with no file format of its own.

The Museum's accessions follow Spectrum's acquisition and accessioning
procedure, and each step ends in a dated record. For Seymour's photograph the
first records show the transfer that brought the token to the Museum's address
in Ethereum block 25,741,708. They also show the acceptance and accession of the
gift on 12 August 2026 under lot 6529NM.2026.002. A later record adds the deed
of gift that punk6529 signed on 29 November 2026. A reader outside the Museum
sees each step as a separate act with its own date and evidence. Valuation and
insurance, which Spectrum also covers, stay out of the public record.

## Dates in EDTF

A catalogue date is often a year, a season or an estimate. The Extended
Date/Time Format, created by the Library of Congress, writes each of these in a
form software can read: 1984? is an uncertain year, 2004-06~ an approximate
month, and 2001-21 spring 2001. Its level 0 follows ISO 8601-1, the
international date standard, and its marks for doubt are described in ISO
8601-2.[^edtf] Every date in the Museum's published record is written in EDTF.
Seymour's photograph is dated 1952, the year alone, which software reads as any
day from 1 January to 31 December 1952. Had the Museum doubted the year, it
would have written 1952? instead.

## Token addresses in CAIP-19

CAIP-19 names a token on any blockchain in one line of text. It comes from the
Chain Agnostic Standards Alliance, a self-organized group of blockchain
developers.[^caip] In Seymour's token address, eip155:1 is Ethereum's main
network, erc721 the kind of token, 0xe628b59d34f42b16c53f4d697f1ffd4d8d987b91
the contract that issued Magnum Photos 75, and 127 the token. The release of
29 November 2026 names twenty-one tokens this way. The record keeps the address
beside the object number. The object number belongs to the Museum. The address
belongs to the chain, and it stays the same whoever holds the token.

## The 6529 Provenance registry

The Museum publishes its record to 6529 Provenance, a registry contract on
Ethereum mainnet. The registry's first release was sealed there on
11 December 2026. The release of 29 November 2026 went to an earlier test
registry. Each record enters as a numbered version. For each version, the
registry keeps the record's address on IPFS and a fingerprint of its exact
bytes, among other fields. The fingerprint is the record's Keccak-256 digest. A
later version leaves the earlier ones in place, so a correction appears as a new
version beside the statement it corrects, each dated by the transaction that
published it.

A reader can check a record without the Museum's help, by fetching it from IPFS,
computing its fingerprint and comparing it with the one the registry holds. If a
single character has changed, the two differ. Linked Art documents cite the
version each statement came from, and the PREMIS record carries the digests, so
the same check can start from either. The Museum's site at 6529.io runs it on
its server for every record before it builds a page. In the reader's browser,
the site checks each image against the fingerprint the release lists for it,
and checks the records again when the reader presses Verify.[^registry]

The chain fixes the Museum's statement and its date. Whether the statement is
right rests on the evidence the record cites, such as a transaction or a deed.
The records' files are served from 6529's own IPFS node, and a copy kept
anywhere else can be checked against the same fingerprints.[^deployment]

## The token of *CENTURY #31*

*CENTURY #31* shows where the shared vocabularies end. Sixteen vertical slices
cut a circular field of blue, slate and cream, and seventeen fine lines cross
them. Reas describes the lines as moving.[^century] The Getty has a term for the
work's token, AAT 300444149, non-fungible tokens, and the Museum's record uses
it. Linked Art, built on CIDOC CRM, has classes for objects, people, events and
digital files, and none for a token. In the Museum's Linked Art record the token
becomes a digital object that shows the work, with its CAIP-19 address as an
identifier. A still image from Art Blocks documents one state of the picture.
The lines themselves move only in a browser, and every record of them is a
description or a still.

## Notes and sources

[^records]: Version 1 of each record in release 1 of the Museum's registry on Ethereum mainnet, read from IPFS on 12 December 2026: the photograph, [6529NM-W-0024](https://media.6529.io/ipfs/bafkreibtgvgrqpojqyllngwuumgouilhbjiqd47z6eosylka3n76xy5g64); David Seymour, [6529NM-ART-0017](https://media.6529.io/ipfs/bafkreift7u76my3d64uv56phhl5yxkioljodvbmlum5esyifz2smwzxhuu); Magnum Photos, [6529NM-ORG-0002](https://media.6529.io/ipfs/bafkreias6klwwethuh4zhaeytkspdw3rgaw7zfa3qvpaudepa4f5byolqq); *CENTURY #31*, [6529NM-W-0001](https://media.6529.io/ipfs/bafkreigbrcxkamtx2tfn7aszf6743jg4zhnw5skelqx7cez5wtivdndsnu), and its token, [6529NM.2026.001.01](https://media.6529.io/ipfs/bafkreieiu3jeqygyvx6wko4femjfdsu2fjiaptx6s4aded253gmeoda5tq); Casey Reas, [6529NM-ART-0001](https://media.6529.io/ipfs/bafkreia25gcgkra7vpiwl34ay3hpylmnoaw3q4o2ct5rw3p4vrgnykt3py).
[^crm]: CIDOC CRM, [home page](https://cidoc-crm.org/), read 29 November 2026.
[^crm-members]: CIDOC CRM Special Interest Group, [list of members](https://cidoc-crm.org/sig-members-list), read 29 November 2026.
[^la-model]: Linked Art, [About](https://linked.art/about/) and [Model](https://linked.art/model/), read 29 November 2026.
[^la-community]: Linked Art, [Community](https://linked.art/community/), read 29 November 2026. The page lists the institutions that have contributed to and engaged with the work of the initiative.
[^la-export]: 6529 Provenance toolkit, [Linked Art export](https://github.com/6529-Collections/6529-provenance-app/blob/v0.4.2/docs/standards/linked-art.md), v0.4.2.
[^getty-lists]: Getty Research Institute, [About the AAT](https://www.getty.edu/research/tools/vocabularies/aat/about.html), [About ULAN](https://www.getty.edu/research/tools/vocabularies/ulan/about.html) and [About TGN](https://www.getty.edu/research/tools/vocabularies/tgn/about.html), read 29 November 2026. TGN then held 3,020,110 place records.
[^aat]: Getty Research Institute, [About the AAT](https://www.getty.edu/research/tools/vocabularies/aat/about.html).
[^release-2]: The manifest of the release of 29 November 2026, [bafkreigf6ylp2egyomdgi5eaxbpj2mibo2s4u4zdhmu7fmnszgvyi2c3i4](https://media.6529.io/ipfs/bafkreigf6ylp2egyomdgi5eaxbpj2mibo2s4u4zdhmu7fmnszgvyi2c3i4), on IPFS. The terms were read on the Getty's pages for [300046300](https://vocab.getty.edu/page/aat/300046300), [300025103](https://vocab.getty.edu/page/aat/300025103), [300025687](https://vocab.getty.edu/page/aat/300025687), [300266042](https://vocab.getty.edu/page/aat/300266042), [300386810](https://vocab.getty.edu/page/aat/300386810) and [300444149](https://vocab.getty.edu/page/aat/300444149) on 29 November 2026.
[^seymour]: Wikidata, [Q375282](https://www.wikidata.org/wiki/Q375282); Getty, [ULAN 500069009](https://vocab.getty.edu/page/ulan/500069009); both read 29 November 2026.
[^wikidata]: Wikidata, [Introduction](https://www.wikidata.org/wiki/Wikidata:Introduction), read 29 November 2026.
[^wikidata-licensing]: Wikidata, [Licensing](https://www.wikidata.org/wiki/Wikidata:Licensing), read 26 December 2026.
[^wikidata-identifiers]: Wikidata, [Help:Items](https://www.wikidata.org/wiki/Help:Items/en) and [Help:Properties](https://www.wikidata.org/wiki/Help:Properties), read 26 December 2026.
[^p245]: Wikidata, [Property P245, Union List of Artist Names ID](https://www.wikidata.org/wiki/Property:P245).
[^magnum]: Wikidata, [Q372899](https://www.wikidata.org/wiki/Q372899), and Getty, [ULAN 500372881](https://vocab.getty.edu/page/ulan/500372881), both read 29 November 2026; Wikidata, [Q5006090](https://www.wikidata.org/wiki/Q5006090).
[^lido]: ICOM International Committee for Documentation, [What is LIDO](https://icom-documentation.mini.icom.museum/working-groups/lido/lido-overview/about-lido/what-is-lido/), read 29 November 2026.
[^lido-background]: ICOM International Committee for Documentation, [LIDO's background](https://icom-documentation.mini.icom.museum/working-groups/lido/lido-overview/about-lido/lidos-background/), read 29 November 2026.
[^lido-profiles]: ICOM International Committee for Documentation, [LIDO profiles](https://icom-documentation.mini.icom.museum/working-groups/lido/lido-overview/profiles/), read 29 November 2026.
[^lido-export]: 6529 Provenance toolkit, [LIDO export](https://github.com/6529-Collections/6529-provenance-app/blob/v0.4.2/docs/standards/lido.md), v0.4.2. The schema is the LIDO 1.1 XML Schema from lido-schema.org.
[^iiif]: IIIF, [How IIIF works](https://iiif.io/get-started/how-iiif-works/), read 29 November 2026.
[^iiif-members]: IIIF Consortium, [Members](https://iiif.io/community/consortium/members/), read 29 November 2026.
[^iiif-export]: 6529 Provenance toolkit, [IIIF manifests](https://github.com/6529-Collections/6529-provenance-app/blob/v0.4.2/docs/standards/iiif.md), v0.4.2.
[^premis]: Library of Congress, [PREMIS: Preservation Metadata Maintenance Activity](https://www.loc.gov/standards/premis/), read 29 November 2026.
[^premis-committee]: Library of Congress, [PREMIS Editorial Committee](https://www.loc.gov/standards/premis/premis-editorial-committee.html), read 29 November 2026.
[^premis-3]: Library of Congress, [PREMIS version 3.0](https://www.loc.gov/standards/premis/v3/index.html).
[^premis-export]: 6529 Provenance toolkit, [PREMIS export](https://github.com/6529-Collections/6529-provenance-app/blob/v0.4.2/docs/standards/premis.md), v0.4.2.
[^spectrum]: Museums Galleries Scotland, [Collections management: accountability and ethics](https://www.museumsgalleriesscotland.org.uk/advice-article/collections-management-accountability-and-ethics/), read 29 November 2026; Collections Trust, [Spectrum](https://collectionstrust.org.uk/spectrum/).
[^spectrum-5-1]: Museums Association, [“Revised Spectrum guidance aims to move away from gatekeeper mindset”](https://www.museumsassociation.org/museums-journal/news/2022/09/revised-spectrum-guidance-aims-to-move-away-from-gatekeeper-mindset/), 16 September 2022.
[^edtf]: Library of Congress, [Extended Date/Time Format (EDTF)](https://www.loc.gov/standards/datetime/), read 29 November 2026.
[^caip]: Chain Agnostic Standards Alliance, [home page](https://chainagnostic.org/) and [CAIP-19: Asset Type and Asset ID Specification](https://standards.chainagnostic.org/CAIPs/caip-19), read 29 November 2026.
[^century]: 6529 Network Museum, [catalogue entry for *CENTURY #31*](../../accessions/6529NM.2026.001/public/6529NM.2026.001.01.md), citing Casey Reas, [“CENTURY”](https://reas.com/century).
[^registry]: The registry, [0x03412407fB9B9c38fFBA1046712a6d8cd9D52707](https://eth.blockscout.com/address/0x03412407fB9B9c38fFBA1046712a6d8cd9D52707), on Ethereum mainnet; the Museum's site is at [6529.io/museum/network](https://6529.io/museum/network).
[^deployment]: The file index of release 1, [bafybeidvdyo6hx6ddviruvncyygdq26lpxrpbfaobbogvwv4ccstwpeiha](https://media.6529.io/ipfs/bafybeidvdyo6hx6ddviruvncyygdq26lpxrpbfaobbogvwv4ccstwpeiha), served by 6529's IPFS node at media.6529.io. It gives each file's digest and IPFS address.

## Revision note

- **1.0.0, 29 November 2026:** First published. On 6 December 2026 the description of the Museum's site was brought up to date and a count of the registry's records was removed.
- **1.1.0, 12 December 2026:** The registry section names the registry on Ethereum mainnet. The counts are dated by the release of 29 November 2026 they come from, and the notes cite the records of release 1 on Ethereum mainnet and their files on IPFS. On 14 December 2026 the opening was corrected to say what other systems number, the description of Wikidata was shortened, and a long sentence about the photograph's first records was split in two. On 26 December 2026 the Wikidata description was corrected to distinguish the licence for structured data from the licence for text in other namespaces, and Q identifiers for items from P identifiers for properties.

---

Published 29 November 2026 by the 6529 Network Museum; version 1.1.0, 12 December 2026. Research to 29 November 2026, and for the registry to 12 December 2026.
