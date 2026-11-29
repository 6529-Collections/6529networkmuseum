"""Assembly Collection artist batch B09: one AGENT and one ARTIST per artist.

Lot 6529NM.2026.007, artist batch B09 (photographers of the NFT period):
Amy Woodward, Claudia Pawlak, Gregory Eddi Jones, Fernando Gallegos, Michelle
Viljoen, Omar Z. Robles and Ryan Struck. The records form their own review
scope: they are constructed review-pending and leave every earlier review
binding unchanged. Work relations come from the object records of the lot and
are not asserted here.

Authority status follows the rule of batches B01 and B04. An artist is
``established`` when an artist, publisher or issuer source names the person
and Getty ULAN or Wikidata describes the same person by a second fact. Without
an authority file the status is ``provisional``. No artist in this batch has a
ULAN or Wikidata record, so all seven are ``provisional``; each is identified
by the token, contract or the artist's own published address, and by the
artist's own site and independent press.

Each ARTIST record's practice evidence names the public collections that hold
the artist's work in the form set by ``artist_public_collections`` (#85): one
class-D reference per holding, labelled with the institution, the city where
the name does not give it, and the work's title, with a note that opens
``Public collection holding`` and carries the object number. Each is sourced
to the institution's own collection page.

Platform names, handles and ENS names appear in the evidence labels, where they
identify the artist; the name variants hold names only.
"""

from __future__ import annotations

from typing import Any

import artist_public_collections as public_collections

ACTOR = "claude-task:assembly-artists-b09-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T17:00:00Z"
LOT = "6529NM.2026.007"
DECISION_ID = "6529NM-GOV-1623969"
DECISION_PATH = f"records/governance/{DECISION_ID}.json"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
ROLE_CONTEXT = "Photographer"

# Observation times: the decision readback, the lot's token metadata harvest,
# web sources and authority checks, and collection pages.
DECISION_AT = "2026-11-29T13:21:05.128Z"
WEB_AT = "2026-11-29T14:45:00Z"
HOLDINGS_AT = "2026-11-29T15:05:00Z"

Source = tuple[str, str, str, str]  # label, uri, observed_at, evidence class


def web(label: str, uri: str, evidence_class: str = "B") -> Source:
    return (label, uri, WEB_AT, evidence_class)


def token(label: str, uri: str, observed_at: str) -> Source:
    return (label, uri, observed_at, "B")


def chain(label: str, uri: str) -> Source:
    return (label, uri, WEB_AT, "A")


def holding(institution: str, city: str | None, title: str | None, record: str | None, uri: str, observed_at: str = HOLDINGS_AT) -> dict[str, Any]:
    return public_collections.holding(institution, city, title, record, uri, observed_at)


DECISION: Source = ("The 6529 Network's vote of 6 November 2026 for the gift of The Assembly Collection", DECISION_PATH, DECISION_AT, "B")
FOUNDATION_CONTRACT = "https://etherscan.io/address/0x3b3ee1931dc30c1957379fac9aba94d1c48a5405"
OBSCURA_FOUNDRY = web("Obscura, Introducing the Obscura Foundry Commission, 18 March 2022", "https://paragraph.com/@obscuradao/introducing-the-obscura-foundry-commission")

# Amy Woodward
AW_WWA7 = token("Artist credit in the token text of WHO WE ARE #7", "https://arweave.net/KeXUqVZMwcba_sBHO45boo78C-Pu-tOGtT-guXW7WWw", "2026-11-29T13:17:53Z")
AW_TANI = token("Artist statement in the token text of Tani and her daughters", "ipfs://QmXXLqHxZf7Xv8CaZdTXr6BMFQnSPo3GTD7YvE8NHTjNbC/metadata.json", "2026-11-29T13:17:10Z")
AW_SITE = web("Amy Woodward, Info and CV", "https://www.amywoodward.com.au/info")
AW_VISURA = web("Visura, Amy Woodward, artist statement", "https://visura.co/awoodward")
AW_FOUNDATION = web("Foundation profile @AmyWoodward, address 0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7, archived 4 July 2022", "https://web.archive.org/web/20220704124038/https://foundation.app/@AmyWoodward?tab=created")
AW_TWEET = web("Amy Woodward on X (@amy___woodward), 15 October 2021, publishing her Foundation address, archived", "https://web.archive.org/web/20211015024112/https://twitter.com/amy___woodward/status/1448841338565238786")
AW_CREATOR = chain("Creator address 0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7 recorded by Foundation for Tani and her daughters, J in the shower #2 and Nymphaeaceae #1", FOUNDATION_CONTRACT)
AW_BJP = web("British Journal of Photography, Diane Smyth, 21 July 2022", "https://www.1854.photography/?p=64736", "D")
AW_DAZED = web("Dazed, Sophie Axon, 27 September 2022, calling her an Australian photographer", "https://www.dazeddigital.com/art-photography/article/57057/1/amy-woodward-s-portraits-capture-the-intimate-realities-of-early-motherhood", "D")
AW_OBSCURA = web("Obscura, The Motherhood Gaze, 16 February 2022", "https://paragraph.com/@obscuradao/the-motherhood-gaze-the-cost-of-censoring-motherhood-3")
AW_MGA = web("Monash Gallery of Art, 2021 Bowness Photography Prize finalists, archived", "https://web.archive.org/web/20220223172832/https://www.mga.org.au/exhibition/view/exhibition/271", "D")

# Claudia Pawlak
CP_TOKEN = token("Artist credit in the token text of In Translation #2", "https://arweave.net/Q_oFidtCzrjmVgFV9-yssGeSySw7hJY_XrGsu3_W0jQ/1/2", "2026-11-29T13:17:41Z")
CP_SITE = web("Claudia Pawlak, biography and CV", "https://www.claudiapawlak.com/bio")
CP_SERCE = web("Claudia Pawlak, Serce Matki", "https://www.claudiapawlak.com/sercematki")
CP_FOUNDATION = web("Foundation profile @claudia, Claudia Pawlak, address 0x71b49fe06436d997b14228c96ac9bf4439147259, archived 5 July 2022", "https://web.archive.org/web/20220705071014/https://foundation.app/@claudia")
CP_EPHIMERA = web("Ephimera profile claudslr, Claudia Pawlak, archived 19 May 2022", "https://web.archive.org/web/20220519143846/https://ephimera.com/claudslr")
CP_ENS = chain("ENS reverse record claudiapawlak.eth for 0x71b49fe06436d997b14228c96ac9bf4439147259", "https://eth.blockscout.com/address/0x71B49fE06436D997b14228C96aC9bf4439147259")
CP_OBSCURA = web("Obscura, In Translation: an interview with Claudia Pawlak, 24 March 2022", "https://paragraph.com/@obscuradao/in-translation-an-interview-with-claudia-pawlak")
CP_WHIG = web("Kingston Whig-Standard, Julia McKay, 21 May 2015, archived", "https://web.archive.org/web/20150804113340/http://www.thewhig.com/2015/05/21/award-winning-photographer-called-a-natural", "D")
CP_FEATURESHOOT = web("Feature Shoot, Ellyn Kail, 29 March 2022", "https://www.featureshoot.com/2022/03/exploring-photography-in-the-metaverse/", "D")
CP_PHMUSEUM = web("PhMuseum, Most Importantly, Love Your Mother, 2018-2019", "https://phmuseum.com/projects/most-importantly-love-your-mother")

# Gregory Eddi Jones
GEJ_TOKEN = token("Copyright line in the token text of 49/23 (#001)", "ipfs://QmaLywrksz23TvAKmd7KJP9fzCuDPa7o3pHJCixuBjgRp5/0", "2026-11-29T13:16:53Z")
GEJ_CONTRACT = chain("Contract name 49/23 by Gregory Eddi Jones", "https://etherscan.io/address/0x18b9dcf27425da53b83848cfa2c760c9156aaa0b")
GEJ_HANAMI = token("Artist credit in the token text of Hanami Blocks #14", "https://arweave.net/Q_oFidtCzrjmVgFV9-yssGeSySw7hJY_XrGsu3_W0jQ/2/14", "2026-11-29T13:17:40Z")
GEJ_SITE = web("Gregory Eddi Jones, Info", "https://www.gregoryeddijones.com/info")
GEJ_C4 = web("C4 Journal, Paula Gortázar, 49/23: an interview with Gregory Eddi Jones, 14 September 2023", "https://c4journal.com/49-23-an-interview-with-gregory-eddi-jones/", "D")
GEJ_BJP = web("British Journal of Photography, Marigold Warner, 16 June 2021", "https://www.1854.photography/2021/06/gregory-eddi-jones-promise-land/", "D")
GEJ_YIELD = web("Yield, Mike Rippy, interview, 24 June 2022", "https://www.yieldmagazine.org/content/interview-with-amir-gregory-eddi-jones", "D")
GEJ_OBSCURA = web("Obscura, Hanami Blocks: an interview with Gregory Eddi Jones, 23 March 2022", "https://paragraph.com/@obscuradao/hanami-blocks-an-interview-with-gregory-eddi-jones")
GEJ_FOUNDATION = web("Foundation profile @gregoryeddijones, archived 2 November 2021", "https://web.archive.org/web/20211102090611/https://foundation.app/@gregoryeddijones")

# Fernando Gallegos
FG_TOKEN = token("Artist credit in the token text of POINT OF ENTRY #13", "https://arweave.net/Q_oFidtCzrjmVgFV9-yssGeSySw7hJY_XrGsu3_W0jQ/4/13", "2026-11-29T13:17:40Z")
FG_CV = web("Fernando Gallegos, CV, archived 23 September 2023", "https://web.archive.org/web/20230923205119/https://gallegosfer.com/cv")
FG_ABOUT = web("Fernando Gallegos, About, archived 14 June 2025", "https://web.archive.org/web/20250614111437/https://gallegosfer.com/about")
FG_THESIS = web("UANL, El trabajo fotográfico como forma narrativa, master's thesis, 2020", "https://rediab.uanl.mx/Record/eprints-24969/Details", "D")
FG_CROMA = web("Revista Croma, Ricardo Vera Mejía, Regular Coffee and Books: Café y Fotolibros, 30 June 2023", "https://revistacroma.uanl.mx/index.php/revista/article/view/108", "D")
FG_OBSCURA = web("Obscura, POINT OF ENTRY: an interview with Fernando Gallegos, 25 March 2022", "https://paragraph.com/@obscuradao/point-of-entry-an-interview-with-fernando-gallegos")
FG_FOUNDATION = web("Foundation profile @gallegosfer, archived", "https://web.archive.org/web/20260122065315/https://foundation.app/@gallegosfer")

# Michelle Viljoen
MV_TOKEN = token("Series statement in the token text of From The Other Side #12", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/55440886487937580274167437341387519678257013986126543852077000321738339254273", "2026-11-29T13:18:02Z")
MV_SITE = web("Michelle Viljoen, About", "https://michelle-viljoen.com/pages/about")
MV_SITE_2021 = web("Michelle Viljoen, From the Other Side, archived 19 September 2021", "https://web.archive.org/web/20210919021323/https://michelle-viljoen.com/portfolio/from-the-other-side/")
MV_TWEET = web("Michelle Viljoen on X (@mich_viljoen), 23 March 2021, publishing her address 0x7a926e039b30b9ca5a0499e6a8b1f7fe2c30aef8, archived", "https://web.archive.org/web/20210323141447/https://twitter.com/mich_viljoen/status/1374363638421716993")
MV_OPENSEA = web("OpenSea, From The Other Side, owner mich_viljoen, archived 5 February 2023", "https://web.archive.org/web/20230205085933/https://opensea.io/collection/from-the-other-side")
MV_SUPERRARE = web("SuperRare, Michelle Viljoen (mich_viljoen)", "https://superrare.com/mich_viljoen")
MV_ENS = chain("ENS name michelleviljoen.eth for 0x7a926e039b30b9ca5a0499e6a8b1f7fe2c30aef8", "https://eth.blockscout.com/address/0x7a926e039b30b9ca5a0499e6a8b1f7fe2c30aef8")
MV_ORMS = web("Orms, Maker Series interview with Michelle Viljoen, 21 September 2016", "https://www.ormsdirect.co.za/blogs/digital-photography/ormsmakerseries-interview-with-designer-and-photographer-michelle-viljoen", "D")
MV_LENSCULTURE = web("LensCulture, Michelle Viljoen, archived 4 August 2021", "https://web.archive.org/web/20210804064826/https://www.lensculture.com/michelle-viljoen", "D")

# Omar Z. Robles
OZR_TOKEN = token("City statement in the token text of Baller", "ipfs://QmXgPf8AAS4WNuox8jXxJhDx7RiCyaf7gF1L1WJvSirnm4/metadata.json", "2026-11-29T13:17:23Z")
OZR_CONTRACT = chain("Contract City (OZRCITY), created through Foundation's collection factory by omarzrobles.eth, 30 November 2021", "https://eth.blockscout.com/tx/0xda3f535a7aa6bcd043bed0c0873ad13db3fc40398c663f329fa2c88d54bebb79")
OZR_SITE = web("Omar Z. Robles, The Author", "https://www.omarzrobles.xyz/the-author")
OZR_CITY = web("Omar Z. Robles, City", "https://www.omarzrobles.xyz/city-collections/city")
OZR_ABOUT_CITY = web("Omar Z. Robles, About the City", "https://www.omarzrobles.xyz/about-the-city")
OZR_FOUNDATION = web("Foundation profile @omarzrobles, Omar Z. Robles, archived 8 June 2021", "https://web.archive.org/web/20210608102407/https://foundation.app/@omarzrobles")
OZR_HOBBS = web("HuffPost, Brad Hobbs, On the streets with Omar Z. Robles, 18 August 2015", "https://www.huffpost.com/entry/on-the-streets-with-omar-_b_7975424", "D")
OZR_HUFF_2016 = web("HuffPost, Omar Z. Robles photographs of ballerinas in the streets, 8 August 2016", "https://www.huffpost.com/entry/omar-z-robles-photos-of-ballerinas-in-streets_us_57a8a91ee4b03ba68013115f", "D")
OZR_HUFF_2015 = web("HuffPost, Mallika Rao, Omar Robles ballet photos, 28 April 2015", "https://www.huffpost.com/entry/omar-robles-ballet-photos_n_7155290", "D")
OZR_PHOTOVILLE = web("Photoville, Omar Z. Robles", "https://photoville.nyc/people/omar-z-robles/", "D")

# Ryan Struck
RS_TOKEN = token("Artist credit in the token text of Small Set", "https://arweave.net/85PeTNc6ujyL4tcmKldR-khpxf03zil7PxdH9Ichsjk", "2026-11-29T13:17:48Z")
RS_SITE = web("Ryan Struck, Bio and Contact", "https://ryanstruck.com/Bio-&-Contact/1/")
RS_TV = web("Ryan Struck, TV Series", "https://ryanstruck.com/Personal/TV-Series/1/")
RS_ENS = chain("ENS name ryanstruck.eth for 0x8611abf2e6fc4ba00e9e3d10cdb1e5382cde1f84, deployer of the TV Series contract", "https://bens.services.blockscout.com/api/v1/1/domains/ryanstruck.eth")
RS_FOUNDATION = web("Foundation profile @ryanstruck, archived 12 December 2024", "https://web.archive.org/web/20241212015308/https://foundation.app/%40ryanstruck")
RS_MAEKAN = web("Maekan, Eugene Kan, Relics on the Curbside, 18 October 2018, archived", "https://web.archive.org/web/20191019222013/https://maekan.com/article/relics-on-the-curbside-a-series-of-abandoned-tvs-with-ryan-struck/", "D")
RS_BOOOOOOOM_2018 = web("Booooooom, Photographer Spotlight: Ryan Struck, 28 June 2018", "https://www.booooooom.com/2018/06/28/photographer-spotlight-ryan-struck/", "D")
RS_BOOOOOOOM_2022 = web("Booooooom, Photographer Spotlight: Ryan Struck, 6 May 2022", "https://www.booooooom.com/2022/05/06/photographer-spotlight-ryan-struck-2/", "D")

# Each artist: reserved IDs, kind, labels, authority, name variants, practice,
# public collections, and the outside sources behind them. Evidence classes
# follow the record model: A for chain state, B for the artist's, publisher's
# or issuer's own statement, D for third-party sources and collection pages,
# E for the Museum's study.
ARTISTS: list[dict[str, Any]] = [
    {
        "key": "amy-woodward",
        "art": "6529NM-ART-0180",
        "agt": "6529NM-AGT-0180",
        "agent_kind": "PERSON",
        "label": "Amy Woodward",
        "slug": "amy-woodward",
        "authority_status": "provisional",
        "names": [
            ("Amy Woodward", "preferred", "artist_statement", [AW_SITE, AW_WWA7]),
            ("Amy Woodward", "source_label", "published_source", [AW_WWA7]),
        ],
        "authority_sources": [AW_WWA7, AW_SITE, AW_DAZED, AW_FOUNDATION, AW_TWEET, AW_CREATOR, AW_TANI, AW_VISURA, AW_BJP],
        "summary": "Amy Woodward, an Australian photographer born in country Victoria in 1989, photographs pregnancy, birth and the first years of a family from inside that life, in natural light and at close range. The Museum holds three photographs she released on Foundation in 2021, Tani and her daughters, J in the shower #2 and Nymphaeaceae #1, and WHO WE ARE #7 (2022), her portrait of the beekeeper Nathan Laird.",
        "areas": ["family photography", "motherhood and domestic life", "portraiture"],
        "practice_sources": [AW_VISURA, AW_BJP, AW_DAZED, AW_OBSCURA, AW_MGA],
        "holdings": [],
    },
    {
        "key": "claudia-pawlak",
        "art": "6529NM-ART-0181",
        "agt": "6529NM-AGT-0181",
        "agent_kind": "PERSON",
        "label": "Claudia Pawlak",
        "slug": "claudia-pawlak",
        "authority_status": "provisional",
        "names": [
            ("Claudia Pawlak", "preferred", "artist_statement", [CP_SITE, CP_TOKEN]),
            ("Claudia Pawlak", "source_label", "published_source", [CP_TOKEN]),
        ],
        "authority_sources": [CP_TOKEN, CP_SITE, CP_FOUNDATION, CP_EPHIMERA, CP_ENS, CP_OBSCURA, CP_WHIG],
        "summary": "Claudia Pawlak, a Canadian photographer who grew up in Kingston, Ontario, and works in Toronto, photographs her family on medium-format film and prints plants generated by machine learning as cyanotypes. The Museum holds five of her works: three photographs from Serce Matki, her series on her mother; Impulse - Self Portrait (2021); and In Translation #2 (2022).",
        "areas": ["film photography", "family archive", "cyanotype and machine learning"],
        "practice_sources": [CP_SERCE, CP_PHMUSEUM, CP_OBSCURA, CP_FEATURESHOOT, OBSCURA_FOUNDRY],
        "holdings": [],
    },
    {
        "key": "gregory-eddi-jones",
        "art": "6529NM-ART-0182",
        "agt": "6529NM-AGT-0182",
        "agent_kind": "PERSON",
        "label": "Gregory Eddi Jones",
        "slug": "gregory-eddi-jones",
        "authority_status": "provisional",
        "names": [
            ("Gregory Eddi Jones", "preferred", "artist_statement", [GEJ_SITE, GEJ_TOKEN]),
            ("Gregory Eddi Jones", "source_label", "published_source", [GEJ_CONTRACT, GEJ_HANAMI]),
        ],
        "authority_sources": [GEJ_CONTRACT, GEJ_TOKEN, GEJ_HANAMI, GEJ_SITE, GEJ_C4, GEJ_FOUNDATION],
        "summary": "Gregory Eddi Jones, born in Syracuse, New York, in 1986, makes photographs without a camera, reworking pictures already in circulation by hand and by software. The Museum holds four of his works: three from 49/23 (2023), images made with an AI model laid over pages of Popular Photography from 1949, and Hanami Blocks #14 (2022), cherry blossom seen through receding white frames.",
        "areas": ["appropriated photography", "collage and print process", "AI and the photographic image"],
        "practice_sources": [GEJ_SITE, GEJ_BJP, GEJ_YIELD, GEJ_C4, GEJ_OBSCURA, OBSCURA_FOUNDRY],
        "holdings": [
            holding("Victoria and Albert Museum", "London", "Flowers for Donald and Countries glorious", "38041019000496", "https://collections.vam.ac.uk/item/O1786572/"),
        ],
    },
    {
        "key": "fernando-gallegos",
        "art": "6529NM-ART-0183",
        "agt": "6529NM-AGT-0183",
        "agent_kind": "PERSON",
        "label": "Fernando Gallegos",
        "slug": "fernando-gallegos",
        "authority_status": "provisional",
        "names": [
            ("Fernando Gallegos", "preferred", "artist_statement", [FG_CV, FG_TOKEN]),
            ("Fernando Gallegos", "source_label", "published_source", [FG_TOKEN]),
            ("Fernando Luis Gallegos Morales", "alternate", "published_source", [FG_THESIS]),
        ],
        "authority_sources": [FG_TOKEN, FG_CV, FG_FOUNDATION, FG_OBSCURA, FG_THESIS, FG_CROMA],
        "summary": "Fernando Gallegos, born in Hermosillo, Sonora, in 1987, photographs the Latin American city in fragments, often at night, and edits photobooks for Alejandro Cartagena and others. The Museum holds POINT OF ENTRY #13 (2022), a concrete post lit white by a flash, with a climbing plant on its face.",
        "areas": ["urban landscape", "night photography", "photobook editing"],
        "practice_sources": [FG_CROMA, FG_ABOUT, FG_OBSCURA, FG_THESIS, OBSCURA_FOUNDRY],
        "holdings": [],
    },
    {
        "key": "michelle-viljoen",
        "art": "6529NM-ART-0184",
        "agt": "6529NM-AGT-0184",
        "agent_kind": "PERSON",
        "label": "Michelle Viljoen",
        "slug": "michelle-viljoen",
        "authority_status": "provisional",
        "names": [
            ("Michelle Viljoen", "preferred", "artist_statement", [MV_SITE, MV_SUPERRARE]),
        ],
        "authority_sources": [MV_TWEET, MV_ENS, MV_OPENSEA, MV_SUPERRARE, MV_SITE, MV_SITE_2021, MV_TOKEN, MV_ORMS],
        "summary": "Michelle Viljoen, born in South Africa in 1989 and based in Cape Town, photographs strangers through windows and doorways, alone with a thought in a public place. The Museum holds two photographs from From The Other Side, a series released in 2021: a man reading behind a café window, and a pair of hands behind the glass of a court door.",
        "areas": ["street photography", "window and reflection", "painting from photographs"],
        "practice_sources": [MV_TOKEN, MV_ORMS, MV_SITE, MV_LENSCULTURE, MV_SUPERRARE],
        "holdings": [],
    },
    {
        "key": "omar-z-robles",
        "art": "6529NM-ART-0185",
        "agt": "6529NM-AGT-0185",
        "agent_kind": "PERSON",
        "label": "Omar Z. Robles",
        "slug": "omar-z-robles",
        "authority_status": "provisional",
        "names": [
            ("Omar Z. Robles", "preferred", "artist_statement", [OZR_SITE, OZR_FOUNDATION]),
            ("Omar Robles", "alternate", "published_source", [OZR_HUFF_2015]),
        ],
        "authority_sources": [OZR_CONTRACT, OZR_CITY, OZR_SITE, OZR_FOUNDATION, OZR_TOKEN, OZR_HOBBS, OZR_PHOTOVILLE],
        "summary": "Omar Z. Robles, born and raised in Caguas, Puerto Rico, trained as a mime in Paris and photographs dancers in the streets of New York and other cities. The Museum holds Baller (2021), a street photograph of a young man cycling across a crosswalk with a basketball balanced on his head.",
        "areas": ["street photography", "dance photography", "photojournalism"],
        "practice_sources": [OZR_HOBBS, OZR_HUFF_2016, OZR_HUFF_2015, OZR_ABOUT_CITY, OZR_PHOTOVILLE],
        "holdings": [],
    },
    {
        "key": "ryan-struck",
        "art": "6529NM-ART-0186",
        "agt": "6529NM-AGT-0186",
        "agent_kind": "PERSON",
        "label": "Ryan Struck",
        "slug": "ryan-struck",
        "authority_status": "provisional",
        "names": [
            ("Ryan Struck", "preferred", "artist_statement", [RS_SITE, RS_TOKEN]),
            ("Ryan Struck", "source_label", "published_source", [RS_TOKEN]),
        ],
        "authority_sources": [RS_TOKEN, RS_SITE, RS_ENS, RS_FOUNDATION, RS_MAEKAN],
        "summary": "Ryan Struck, a self-taught photographer and director based in New York, has photographed television sets left on curbs and roadsides in New Jersey, New York, Pennsylvania, Massachusetts and Iceland since 2013. The Museum holds Small Set, released in 2022, a small television on the gravel in front of a house in Pennsylvania.",
        "areas": ["documentary photography", "consumer waste and the roadside", "infrared photography"],
        "practice_sources": [RS_TV, RS_MAEKAN, RS_BOOOOOOOM_2018, RS_BOOOOOOOM_2022],
        "holdings": [],
    },
]


def study_path(artist: dict[str, Any]) -> str:
    return f"{STUDY_ROOT}/{artist['slug']}-artist-practice.md"


def study_label(m, artist: dict[str, Any]) -> str:
    """Cite the study by its published title, as a reader sees it."""

    title = (m.ROOT / study_path(artist)).read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
    return f"6529 Network Museum, “{title}”"


def identity_source_key(artist: dict[str, Any]) -> str:
    return f"{LOT}:artist:{artist['key']}"


def record_ids() -> set[str]:
    return {artist[kind] for artist in ARTISTS for kind in ("art", "agt")}


def add_records(m, records, relation_indexes, used_relation_keys, identity_inventory, review_arguments=None):
    """Append the B09 review scope without changing any earlier record."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    at = CONSTRUCTED_AT
    indexes = m.identity_binding_indexes(identity_inventory)
    slug_rows = {row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])}

    def ev(source: Source) -> dict[str, Any]:
        label, uri, observed_at, evidence_class = source
        return m.evidence(label, uri, observed_at, evidence_class)

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly B09 projection path: {relative}")
        payload.update(created_at=at, constructor={"id": ACTOR, "role": "constructor", "observed_at": at})
        records[relative] = m.finalize(payload, relative, **args)

    decision = ev(DECISION)
    for artist in ARTISTS:
        source_key = identity_source_key(artist)
        for entity_type, field in (("AGENT", "agt"), ("ARTIST", "art")):
            bound = indexes[entity_type].get(source_key)
            if bound != artist[field]:
                raise ValueError(f"Assembly B09 {entity_type} binding for {source_key!r} is {bound!r}, expected {artist[field]!r}")
        study = m.evidence(study_label(m, artist), study_path(artist), at, "E")
        authority_evidence = [ev(source) for source in artist["authority_sources"]]
        holdings = sorted(artist["holdings"], key=public_collections.sort_key)
        practice_evidence = [study, *(ev(source) for source in artist["practice_sources"]), *(public_collections.holding_evidence(item) for item in holdings)]
        variants = [
            {"value": value, "variant_role": role, "source_kind": kind, "evidence_refs": [ev(source) for source in sources]}
            for value, role, kind, sources in artist["names"]
        ]
        references = [DECISION_ID]

        agent_payload = m.entity(
            artist["agt"], "AGENT", artist["label"], None, None, at,
            {
                "profile_type": "AGENT",
                "agent_kind": artist["agent_kind"],
                "authority": {"authority_status": artist["authority_status"], "authority_record_ids": [], "evidence_refs": [*authority_evidence, decision]},
                "name_variants": variants,
                "role_contexts": [ROLE_CONTEXT],
            },
            [*references, artist["art"]], [decision, study],
            reviewed=args.get("reviewed", False),
        )
        finish(*agent_payload)

        slug_row = slug_rows.get(artist["art"])
        if not slug_row or slug_row.get("public_slug") != artist["slug"]:
            raise ValueError(f"Assembly B09 slug inventory row missing or different for {artist['art']}")
        artist_payload = m.entity(
            artist["art"], "ARTIST", artist["label"], slug_row["public_slug"], slug_row["canonical_route"], at,
            {
                "profile_type": "ARTIST",
                "authority": {"authority_status": artist["authority_status"], "authority_record_ids": [artist["agt"]], "evidence_refs": [study, *authority_evidence]},
                "practice": {"summary": artist["summary"], "areas": artist["areas"], "evidence_refs": practice_evidence},
                "name_variants": variants,
            },
            [*references, artist["agt"]], [study, decision],
            reviewed=args.get("reviewed", False),
        )
        finish(*artist_payload)
