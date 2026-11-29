"""Batch B06 of The Assembly Collection artists: archives, publications and photobooks.

Seven new artists: Alejandro Cartagena, Mickey Smith, Silomar Godinho, Hans
Kemp, Luiz Braga, Trevor Traynor and Caitlin Cronenberg. The batch's Carousel
Curated slot is Silomar Godinho, the named original photographer of Carousel
Curated #16; the gift's other three Carousel slides have unknown makers and no
artist record.

Authority status follows one rule for the batch. An artist is
``established`` when the artist's own site, a publisher or a museum names the
person and the token metadata names the same person as the maker. Silomar
Godinho is known only from the token metadata and his son's note, so his
status is ``source_label_only``. Getty ULAN, Wikidata and Library of Congress
entries are cited only where a second fact (birth year and place, a book or
an occupation) matches.

The batch amends HugoFaz (``6529NM-AGT-0003``), who submitted Carousel
Curated #16 to the archive. Public collections holding each artist's work are
listed in the studies' sources; the ARTIST profile has no holdings field.
"""

from __future__ import annotations

LOT = "6529NM.2026.007"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
CONSTRUCTED_AT = "2026-11-29T14:30:00Z"
WEB_AT = "2026-11-29T14:00:00Z"
AUTHORITY_AT = "2026-11-29T14:00:00Z"
TOKEN_AT = "2026-11-29T13:20:00Z"
DECISION = "records/governance/6529NM-GOV-1623969.json"


def source(label: str, uri: str, observed_at: str, evidence_class: str) -> dict[str, str]:
    return {"label": label, "uri": uri, "observed_at": observed_at, "class": evidence_class}


def study(slug: str) -> str:
    return f"{STUDY_ROOT}/{slug}-artist-practice.md"


def ulan(ulan_id: str) -> dict[str, str]:
    return source(f"Getty ULAN {ulan_id}", f"https://vocab.getty.edu/page/ulan/{ulan_id}", AUTHORITY_AT, "D")


def wikidata(qid: str) -> dict[str, str]:
    return source(f"Wikidata {qid}", f"https://www.wikidata.org/wiki/{qid}", AUTHORITY_AT, "D")


def loc_name(lccn: str) -> dict[str, str]:
    return source(f"Library of Congress Name Authority File {lccn}", f"https://id.loc.gov/authorities/names/{lccn}.html", AUTHORITY_AT, "D")


def holding(institution: str, title: str, record: str, uri: str, observed_at: str) -> dict[str, str]:
    """A public-collection holding in the form of docs/public-entity-ontology.md."""
    spec = source(f"{institution}: {title}", uri, observed_at, "D")
    spec["notes"] = f"Public collection holding; {record}"
    return spec


def preferred(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "preferred", "source_kind": kind, "sources": list(sources)}


def label(value: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "source_label", "source_kind": "published_source", "sources": list(sources)}


def alternate(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "alternate", "source_kind": kind, "sources": list(sources)}


WAVE_DECISION = source("The 6529 Network's vote of 6 November 2026 for the gift of The Assembly Collection", DECISION, "2026-11-29T13:21:05.128Z", "B")
WAVE_PROPOSAL = source("Proposal and gift schedule, The Assembly Collection, 2026", "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac", "2026-11-29T13:21:05.128Z", "B")

CARTAGENA_TOKEN = source("Token metadata, Siblings #14, The Alejandro Cartagena Archive (OpenSea metadata service)", "https://api.opensea.io/api/v1/metadata/0x495f947276749Ce646f68AC8c248420045cb7b5e/0xbcd11037513c18cc56f22b1da6263d344a237b1a000000000001600000000001", TOKEN_AT, "B")
CARTAGENA_ABOUT = source("Alejandro Cartagena, About", "https://alejandrocartagena.com/about", WEB_AT, "B")
CARTAGENA_SFMOMA = source("SFMOMA, Alejandro Cartagena collection record", "https://www.sfmoma.org/artist/Alejandro_Cartagena/", WEB_AT, "D")
# Public collections, each on the institution's own page, in institution order.
CARTAGENA_HOLDINGS = [
    holding("National Gallery of Victoria, Melbourne", "Carpoolers # 5", "2024.187, Bowness Family Fund for Photography, 2024", "https://ngv.vic.gov.au/explore/collection/work/152171", "2026-11-29T13:40:00Z"),
    holding("San Francisco Museum of Modern Art", "Grupos Recortados #62, from the series Photographic Structures", "2019.202, Accessions Committee Fund purchase", "https://www.sfmoma.org/artwork/2019.202/", "2026-11-29T13:50:00Z"),
    holding("San Francisco Museum of Modern Art", "Suburbia Mexicana, Lost Rivers #32 [NFT]", "PH23.040.m1, gift of Fellowship; the collection artist page lists prints from Suburbia Mexicana, Carpoolers and Photographic Structures and seven NFT versions", "https://www.sfmoma.org/artwork/PH23.040.m1/", "2026-11-29T13:50:00Z"),
    holding("Santa Barbara Museum of Art", "Car Poolers 20 and Fragmented Cities, Escobedo", "collection artist page, 2 works on 29 November 2026", "https://collections.sbma.net/people/6835/alejandro-cartagena/objects", "2026-11-29T13:52:00Z"),
]
CARTAGENA_APERTURE = source("Aperture, Alejandro Cartagena: Ground Rules", "https://store.aperture.org/products/alejandro-cartagena-ground-rules", WEB_AT, "B")

SMITH_TOKEN = source("Token metadata, TIME & AGAIN #24 by Mickey Smith", "https://etherscan.io/nft/0x4f47eb80e0c6b47766fae58be5fbeafe9505e134/100074", TOKEN_AT, "B")
SMITH_BIO = source("Mickey Smith, biography", "https://www.mickeysmith.com/biography", WEB_AT, "B")
SMITH_OBSCURA = source("Obscura, Mickey Smith, TIME & AGAIN", "https://www.obscura.io/collections/mickey-smith", WEB_AT, "B")

GODINHO_TOKEN = source("Token metadata, Carousel Curated #16 (Original Artist, Submitter, slide notes)", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/16", TOKEN_AT, "B")
CAROUSEL_WIKI = source("Obscura wiki, Carousel Curated", "https://broken-fisher-2f4.notion.site/Carousel-Curated-4d8fa5c7c1b041f8a5a67972e24c0e80", WEB_AT, "B")

KEMP_TOKEN = source("Token metadata, Bikes of Burden #1. Chicken and Ducks.", "https://etherscan.io/nft/0x495f947276749ce646f68ac8c248420045cb7b5e/24110165408155573398908987562152031273205884089304227586706331057776777756673", TOKEN_AT, "B")
KEMP_ABOUT = source("Hans Kemp, About", "https://www.hanskemp.com/about/", WEB_AT, "B")
KEMP_BIKES = source("Hans Kemp, Bikes of Burden", "https://www.hanskemp.com/bikes-of-burden/", WEB_AT, "B")

BRAGA_TOKEN = source("Token metadata, Amazon Facades #31 (Artist: Luiz Braga)", "https://eth.blockscout.com/api/v2/tokens/0x495f947276749ce646f68ac8c248420045cb7b5e/instances/15826926224869239857655383558262259138198887829202176581703316097017644580865", TOKEN_AT, "B")
BRAGA_SITE = source("Luiz Braga, official site", "https://www.luizbraga.com.br/", WEB_AT, "B")
BRAGA_HOLDINGS = [
    # Named in the biography in Assembly's catalogue; MASP's collection page, fetched at 20:31 UTC.
    holding("Museu de Arte de São Paulo Assis Chateaubriand", "A preferida", "MASP.01768; analogue photograph, 1987, gift of Pirelli, 1992", "https://masp.org.br/acervo/obra/a-preferida", "2026-11-29T20:31:00Z"),
    holding("Museu de Arte Moderna de São Paulo", "Rosa no arraial", "credit line \"Coleção MAM São Paulo\" on the museum's site search page; no collection-record page found", "https://mam.org.br/?s=luiz+braga", "2026-11-29T14:05:00Z"),
]
BRAGA_TOMIE = source("Instituto Tomie Ohtake, Luiz Braga: Máscara, espelho e escudo", "https://www.institutotomieohtake.org.br/exposicoes/interna/luiz-braga-mascara-espelho-e-escudo", WEB_AT, "B")

TRAYNOR_TOKEN = source("Token metadata, Newsstand 068 (Photographer: Trevor Traynor)", "https://etherscan.io/nft/0xb40d894215584dbf1577207762ef161e12db630d/67", TOKEN_AT, "B")
TRAYNOR_NEWSSTANDS = source("Trevor Traynor, NEWSSTANDS", "https://www.trevortraynor.com/newsstandsxyz", WEB_AT, "B")
TRAYNOR_MYL = source("Trevor Traynor, Made You Look", "https://www.trevortraynor.com/madeyoulookphotos", WEB_AT, "B")

CRONENBERG_TOKEN = source("Token metadata, The Endings 431", "https://etherscan.io/nft/0xea232fa18ec871df1caa0a7068d7b5127942f86e/431", TOKEN_AT, "B")
UNKNOWN_60 = source("Token metadata, Carousel Curated #60 (Original Artist: Unknown)", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/60", TOKEN_AT, "B")
UNKNOWN_23 = source("Token metadata, Carousel Curated #23 (Original Artist: Unknown)", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/23", TOKEN_AT, "B")
UNKNOWN_1 = source("Token metadata, Carousel Curated #1 (Original Artist: Unknown)", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/1", TOKEN_AT, "B")

CRONENBERG_LOC_BOOK = source("Library of Congress catalogue record, The Endings (2018)", "https://www.loc.gov/item/2017055969/", WEB_AT, "B")

HUGOFAZ_STATEMENT = source("HugoFaz, Keys and Gates submission statement naming Hugo Faz", "records/programs/6529NM-AP-01/outcomes/OUT-002.json", CONSTRUCTED_AT, "B")
HUGOFAZ_SUBMITTER = source("Token metadata, Carousel Curated #16, Submitter: Hugo Faz", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/16", TOKEN_AT, "B")
HUGOFAZ_PRIOR = source("Earlier version of this record (1.0.0)", "https://github.com/6529-Collections/6529networkmuseum/blob/3926d78faacf67a62b8d9b48e15d26c43b52eae9/records/entities/6529NM-AGT-0003.json", CONSTRUCTED_AT, "B")


BATCH = {
    "batch": "B06",
    "constructor_id": "claude-code-task:assembly-artists-b06-2026-11-29",
    "constructed_at": CONSTRUCTED_AT,
    "lot": LOT,
    "artists": [
        {
            "key": "alejandro-cartagena",
            "name": "Alejandro Cartagena",
            "agent_id": "6529NM-AGT-0150",
            "artist_id": "6529NM-ART-0150",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("alejandro-cartagena"),
            "summary": "Alejandro Cartagena, a Mexican photographer born in Santo Domingo in 1977 and based in Monterrey since 1990, photographs the housing estates and highways of the city's expansion, and collects, republishes and cuts apart found Mexican studio and family photographs. The Museum holds twenty-five scans of found prints from his archive, released from August 2021.",
            "areas": ["documentary photography", "found and vernacular photographs", "photobooks and publishing", "archive practice"],
            "role_contexts": ["photographer", "collector and publisher of found photographs", "photobook publisher"],
            "authority_sources": [wikidata("Q107193024"), CARTAGENA_ABOUT, CARTAGENA_SFMOMA, CARTAGENA_TOKEN, WAVE_DECISION],
            "practice_sources": [CARTAGENA_ABOUT, CARTAGENA_APERTURE, *CARTAGENA_HOLDINGS],
            "name_variants": [
                preferred("Alejandro Cartagena", "published_source", CARTAGENA_ABOUT, wikidata("Q107193024")),
                label("Alejandro Cartagena", CARTAGENA_TOKEN, WAVE_PROPOSAL),
            ],
        },
        {
            "key": "mickey-smith",
            "name": "Mickey Smith",
            "agent_id": "6529NM-AGT-0151",
            "artist_id": "6529NM-ART-0151",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("mickey-smith"),
            "summary": "Mickey Smith, an American artist born in Duluth, Minnesota, in 1972 and living in New Zealand since 2012, photographs bound periodicals and books on library shelves as the last reader left them, without touching or relighting them. The Museum holds two complete triptychs from The Library of Obsolescence, EBONY and LOOK, and TIME & AGAIN #24 from her 2022 Obscura Foundry commission.",
            "areas": ["photography", "conceptual art", "libraries and archives", "installation"],
            "role_contexts": ["artist", "photographer"],
            "authority_sources": [wikidata("Q6838790"), SMITH_BIO, SMITH_TOKEN, WAVE_DECISION],
            "practice_sources": [SMITH_BIO, SMITH_OBSCURA],
            "name_variants": [
                preferred("Mickey Smith", "published_source", SMITH_BIO, wikidata("Q6838790")),
                label("Mickey Smith", SMITH_TOKEN, WAVE_PROPOSAL),
            ],
        },
        {
            "key": "silomar-godinho",
            "name": "Silomar Godinho",
            "agent_id": "6529NM-AGT-0152",
            "artist_id": "6529NM-ART-0152",
            "agent_kind": "PERSON",
            "authority_status": "source_label_only",
            "study": study("silomar-godinho"),
            "summary": "Silomar Godinho made colour slides as an amateur photographer in Brazil in the 1970s. Carousel Curated #16, his portrait of his future wife on the coast at Natal, processed in December 1975, was submitted to the Carousel Curated slide archive by his son, Hugo Faz.",
            "areas": ["amateur photography", "colour slide film", "family photography"],
            "role_contexts": ["amateur photographer", "photographer of Carousel Curated #16"],
            "authority_sources": [GODINHO_TOKEN, WAVE_DECISION],
            "practice_sources": [GODINHO_TOKEN, CAROUSEL_WIKI],
            "name_variants": [
                preferred("Silomar Godinho", "published_source", GODINHO_TOKEN),
                label("Silomar Godinho", GODINHO_TOKEN),
            ],
        },
        {
            "key": "hans-kemp",
            "name": "Hans Kemp",
            "agent_id": "6529NM-AGT-0153",
            "artist_id": "6529NM-ART-0153",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("hans-kemp"),
            "summary": "Hans Kemp, a Dutch photographer and publisher born in 1962, has lived and worked in Asia since the early 1990s, in Hong Kong, Vietnam and now Bangkok. His book Bikes of Burden photographs motorbikes in Vietnam carrying loads far wider than their frames; the Museum holds Bikes of Burden #1, the image he chose for the book's cover.",
            "areas": ["documentary photography", "street photography", "photobooks and publishing", "photography of Southeast Asia"],
            "role_contexts": ["photographer", "publisher"],
            "authority_sources": [loc_name("nr99029762"), wikidata("Q94296259"), KEMP_ABOUT, KEMP_TOKEN, WAVE_DECISION],
            "practice_sources": [KEMP_ABOUT, KEMP_BIKES],
            "name_variants": [
                preferred("Hans Kemp", "published_source", KEMP_ABOUT, wikidata("Q94296259")),
                label("Hans Kemp", KEMP_TOKEN),
                alternate("Kemp, Hans, 1962-", "authority_record", loc_name("nr99029762")),
            ],
        },
        {
            "key": "luiz-braga",
            "name": "Luiz Braga",
            "agent_id": "6529NM-AGT-0154",
            "artist_id": "6529NM-ART-0154",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("luiz-braga"),
            "summary": "Luiz Braga, born in Belém in 1956, has photographed the city and the Amazon riverside since the 1970s, taking his colour from painted houses and boats and from artificial light at night; since 2004 he has turned a camera's night-shot mode on daylight for the series now called Mapa do Éden. The Museum holds Amazon Facades #31 and #23, two painted house fronts of the kind where his colour work began.",
            "areas": ["colour photography", "documentary photography", "Amazonian popular culture", "portraiture"],
            "role_contexts": ["photographer"],
            "authority_sources": [ulan("500337689"), wikidata("Q99493098"), BRAGA_SITE, BRAGA_TOKEN, WAVE_DECISION],
            "practice_sources": [BRAGA_SITE, BRAGA_TOMIE, *BRAGA_HOLDINGS],
            "name_variants": [
                preferred("Luiz Braga", "published_source", BRAGA_SITE, ulan("500337689")),
                label("Luiz Braga", BRAGA_TOKEN),
                alternate("Luiz Otávio Salameh Braga", "authority_record", ulan("500337689")),
            ],
        },
        {
            "key": "trevor-traynor",
            "name": "Trevor Traynor",
            "agent_id": "6529NM-AGT-0155",
            "artist_id": "6529NM-ART-0155",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("trevor-traynor"),
            "summary": "Trevor Traynor, an American photographer and director, has photographed news kiosks and their operators for NEWSSTANDS since 2012, always from the same frontal position, in more than twenty cities, alongside long series on hip-hop and on subway stations. The Museum holds Newsstand 068, made in Barcelona in 2012.",
            "areas": ["photography", "street photography", "serial photography", "print culture"],
            "role_contexts": ["photographer", "director"],
            "authority_sources": [TRAYNOR_NEWSSTANDS, TRAYNOR_MYL, TRAYNOR_TOKEN, WAVE_DECISION],
            "practice_sources": [TRAYNOR_NEWSSTANDS, TRAYNOR_MYL],
            "name_variants": [
                preferred("Trevor Traynor", "published_source", TRAYNOR_NEWSSTANDS),
                label("Trevor Traynor", TRAYNOR_TOKEN),
            ],
        },
        {
            "key": "caitlin-cronenberg",
            "name": "Caitlin Cronenberg",
            "agent_id": "6529NM-AGT-0156",
            "artist_id": "6529NM-ART-0156",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("caitlin-cronenberg"),
            "summary": "Caitlin Cronenberg, a Canadian photographer and film director born in Toronto in 1984, made her name with portraits of musicians, actors and politicians. The Endings, made with the art director Jessica Ennis, stages the ends of relationships as single photographs cast and lit like film scenes; the Museum holds the photograph Slow Burn and copy 431 of the book's interactive edition.",
            "areas": ["portrait photography", "staged photography", "photobooks", "film direction"],
            "role_contexts": ["photographer", "film director"],
            "authority_sources": [loc_name("n2017069866"), wikidata("Q56855485"), CRONENBERG_LOC_BOOK, CRONENBERG_TOKEN, WAVE_DECISION],
            "practice_sources": [CRONENBERG_LOC_BOOK],
            "name_variants": [
                preferred("Caitlin Cronenberg", "published_source", CRONENBERG_LOC_BOOK, wikidata("Q56855485")),
                label("Caitlin Cronenberg", CRONENBERG_TOKEN),
                alternate("Cronenberg, Caitlin, 1984-", "authority_record", loc_name("n2017069866")),
            ],
        },
        {
            # One shared creator for the three Carousel Curated slides whose
            # records give "Original Artist: Unknown". It stands for an unknown
            # maker on each slide; the slides may have three photographers.
            "key": "unidentified-photographer",
            "name": "Unidentified photographer",
            "agent_id": "6529NM-AGT-0157",
            "artist_id": "6529NM-ART-0157",
            "agent_kind": "PERSON",
            "authority_status": "unavailable",
            "study": study("unidentified-photographer"),
            "summary": "Three colour slides from the first Carousel Curated drop, released in March 2022, reached the archive without their photographers' names: Carousel Curated #60, a volleyball game at Krimml, Austria, processed in January 1989; #23, a couple embracing beside a fire engine, on red-bordered Kodachrome; and #1, a young woman in a convertible. The three are probably by three different photographers.",
            "areas": ["colour slide film", "found photographs"],
            "role_contexts": ["unidentified photographer of found colour slides"],
            "authority_sources": [UNKNOWN_60, UNKNOWN_23, UNKNOWN_1, CAROUSEL_WIKI, WAVE_DECISION],
            "practice_sources": [UNKNOWN_60, UNKNOWN_23, UNKNOWN_1, CAROUSEL_WIKI],
            "name_variants": [
                {"value": "Unidentified photographer", "variant_role": "preferred", "source_kind": "museum_record", "sources": [UNKNOWN_60, UNKNOWN_23, UNKNOWN_1]},
                label("Unknown", UNKNOWN_60, UNKNOWN_23, UNKNOWN_1),
            ],
        },
    ],
    "amendments": {
        # HugoFaz submitted Carousel Curated #16, his father's slide. The basis
        # for the match: the same name in his own Keys and Gates statements, the
        # Museum's profile placing him in São Paulo (the slide note places his
        # mother in Brazil's south-east), and his Obscura commission; Carousel
        # Curated is an Obscura project.
        "6529NM-AGT-0003": {
            "record_version": "1.1.0",
            "authority_sources": [HUGOFAZ_SUBMITTER, HUGOFAZ_STATEMENT, HUGOFAZ_PRIOR],
            "add_role_contexts": ["Carousel Curated slide submitter"],
            "add_name_variants": [alternate("Hugo Faz", "artist_statement", HUGOFAZ_STATEMENT, HUGOFAZ_SUBMITTER)],
            "add_source_record_ids": [LOT],
        },
    },
}
