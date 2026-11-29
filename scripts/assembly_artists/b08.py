"""Batch B08 of The Assembly Collection artists: the WHO WE ARE photographers.

Seven new artists, each with one AGENT and one ARTIST record. All seven made
portraits for Obscura's WHO WE ARE project (2021-2022); Josip Artuković's
gift also includes a photograph from his Obscura commission *Tea Soaked
Madeleines*, and Grayson Lauffenburger's a photograph from his series
*SK876*.

Authority status follows the rule the artist batches share. An artist is
``established`` when an artist source names the person and an external
authority file (Getty ULAN or Wikidata) describes the same person by a second
fact: birth year and birthplace, nationality and occupation, or a handle or
official website that matches the artist's own. Without an authority file the
status is ``provisional``. No public collection holding was found for any of
the seven (see ``assembly/collections-B08.json``).
"""

from __future__ import annotations

LOT = "6529NM.2026.007"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
CONSTRUCTED_AT = "2026-11-29T15:00:00Z"
WEB_AT = "2026-11-29T14:55:00Z"
AUTHORITY_AT = "2026-11-29T14:40:00Z"


def source(label: str, uri: str, observed_at: str, evidence_class: str) -> dict[str, str]:
    return {"label": label, "uri": uri, "observed_at": observed_at, "class": evidence_class}


def web(label: str, uri: str, evidence_class: str = "B") -> dict[str, str]:
    return source(label, uri, WEB_AT, evidence_class)


def study(slug: str) -> str:
    return f"{STUDY_ROOT}/{slug}-artist-practice.md"


def token(title: str, uri: str, fetched_at: str) -> dict[str, str]:
    return source(f"Token metadata, {title}", uri, fetched_at, "B")


def wikidata(qid: str) -> dict[str, str]:
    return source(f"Wikidata {qid}", f"https://www.wikidata.org/wiki/{qid}", AUTHORITY_AT, "D")


def preferred(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "preferred", "source_kind": kind, "sources": list(sources)}


def label(value: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "source_label", "source_kind": "published_source", "sources": list(sources)}


def alternate(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "alternate", "source_kind": kind, "sources": list(sources)}


OBSCURA_PROJECTS = web("Obscura, Community Projects (archived June 2022)", "https://web.archive.org/web/20220630111756/https://obscura.io/community-projects", "D")
VELLUM_LA = web("Vellum LA, WHO WE ARE billboard exhibition (archived January 2022)", "https://web.archive.org/web/20220128091305/https://www.vellumla.com/news/vellum-la-x-obscura-who-we-are-outdoor-billboard-exhibition-across-los-angeles", "D")

ARTUKOVIC_TSM6 = token("Tea Soaked Madeleines #6", "https://arweave.net/Q_oFidtCzrjmVgFV9-yssGeSySw7hJY_XrGsu3_W0jQ/5/6", "2026-11-29T13:17:40Z")
ARTUKOVIC_WWA200_29 = token("WHO WE ARE #29 (WHO WE ARE 200)", "ipfs://QmXPtbHu3qwmSs8bieFioE9mf5DQyH4LZCBjeQ7fhbEhYk/metadata.json", "2026-11-29T13:17:44Z")
ARTUKOVIC_WWA10 = token("WHO WE ARE #10", "https://arweave.net/ttaLwd6ewkBIhj5n1C8PNGHRddqXJCZquFq8oamO9UU", "2026-11-29T13:17:53Z")
ARTUKOVIC_PHMUSEUM = web("PhMuseum, Josip Artuković profile", "https://phmuseum.com/u/artukovic-1")
ARTUKOVIC_PROJECT = web("PhMuseum, Tea Soaked Madeleines", "https://phmuseum.com/projects/tea-soaked-madeleines")
ARTUKOVIC_ARTCONNECT = web("ArtConnect, Josip Artuković", "https://www.artconnect.com/josip-artukovic-5ax-AlT9hpryrJT-zG_sl")
ARTUKOVIC_INTERVIEW = web("Obscura, Tea Soaked Madeleines: An Interview with Josip Artuković (22 March 2022)", "https://paragraph.com/@obscuradao/tea-soaked-madeleines-an-interview-with-josip-artukovi", "D")
ARTUKOVIC_FOUNDRY = web("Obscura, Introducing the Obscura Foundry Commission (18 March 2022)", "https://paragraph.com/@obscuradao/introducing-the-obscura-foundry-commission", "D")

LAUFFENBURGER_WWA200_95 = token("WHO WE ARE #95", "ipfs://QmVbFDSi3BmMQ2X2RmW339YPETypUcvwfG5vcgiANBnDMg/metadata.json", "2026-11-29T13:17:44Z")
LAUFFENBURGER_WWA34 = token("WHO WE ARE #34", "https://arweave.net/WxaBWNN7taZVr9cHTJuxum-MYXQusQIoiENY1VcrtbM", "2026-11-29T13:17:52Z")
LAUFFENBURGER_SK876_02 = token("SK876_02", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/69238379012082582326815842151744673974432907131388900053180832194722231484417", "2026-11-29T13:18:02Z")
LAUFFENBURGER_SITE = web("Grayson Lauffenburger, information and contact", "https://www.graysonlauffenburger.com/information")
LAUFFENBURGER_SK876 = web("Grayson Lauffenburger, SK876", "https://www.graysonlauffenburger.com/sk876")
LAUFFENBURGER_GEOMETRY = web("Grayson Lauffenburger, GEOMETRY, artist's text", "https://eth.blockscout.com/api/v2/tokens/0x10551a9bCF027F451631c204548cB72005517E17/instances/1")

PALMOWSKI_WWA200_108 = token("WHO WE ARE #108", "ipfs://QmVKiKHKNcrGw3cGB4kPpRVJxCjr77tM4NegjZejukPrTZ/metadata.json", "2026-11-29T13:17:45Z")
PALMOWSKI_SITE = web("Mike Palmowski, website", "https://mikepalmowski.com/")
PALMOWSKI_PERSONAL = web("Mike Palmowski, personal work", "https://mikepalmowski.com/personal")
PALMOWSKI_FOUNDATION = web("Mike Palmowski, Foundation profile (archived November 2021)", "https://web.archive.org/web/20211108074505/https://foundation.app/@mikepalmowski")
PALMOWSKI_MALLORCA = web("Mike Palmowski, Mallorca Bloom (archived October 2021)", "https://web.archive.org/web/20211004200330/https://opensea.io/collection/mallorca-bloom")

NAZERI_WWA200_179 = token("WHO WE ARE #179", "ipfs://Qmb5XJFuRooCkUnzjX6TLmS4mDxQrcejPPt3ncjf3zVqQa/metadata.json", "2026-11-29T13:17:45Z")
NAZERI_ABOUT = web("Mehdi Nazeri, About", "https://www.mnazeri.com/about.html")
NAZERI_PROJECTS = web("Mehdi Nazeri, Projects", "https://www.mnazeri.com/work.html")
NAZERI_MOSCOW = web("Moscow International Foto Awards, 2016 winners", "https://www.moscowfotoawards.com/winners/country/2016/10-9201-16", "D")
NAZERI_REFOCUS = web("Refocus Awards, Mehdi Nazeri", "https://refocus-awards.com/artists/mehdi-nazeri", "D")

VAN_CAPPELLEN_WWA49 = token("WHO WE ARE #49", "https://arweave.net/W-Vhz3qw9Vym_qJOr8i_bQTHd_ONBlvjrSLS6bYSSZs", "2026-11-29T13:17:51Z")
VAN_CAPPELLEN_HOME = web("Wim Van Cappellen, Blue Moment (archived September 2022)", "https://web.archive.org/web/20220925080433/https://www.bluemomentvisuals.com/")
VAN_CAPPELLEN_ABOUT = web("Wim Van Cappellen, About me (archived September 2022)", "https://web.archive.org/web/20220925082006/https://www.bluemomentvisuals.com/about-me/")
VAN_CAPPELLEN_OBSCURA = web("Obscura, About", "https://obscura.io/about", "D")
VAN_CAPPELLEN_TWT = web("Wim Van Cappellen, The World Today, artist's statement", "https://arweave.net/0oNiSTSkZc_QY7WFCus5X0oI0xqL54oDF_Ru1qqiBYY/83/51")

FORREST_WWA41 = token("WHO WE ARE #41", "https://arweave.net/sAp3GNvSX9JV43w7xTfKWu8Rf1gKTyueUrvxYFSihfw", "2026-11-29T13:17:51Z")
FORREST_SITE = web("Mia Forrest, website", "https://www.mia-forrest.com/")
FORREST_SITE_2022 = web("Mia Forrest, website (archived February 2022)", "https://web.archive.org/web/20220201104936/http://www.mia-forrest.com/")
FORREST_BLOOM = web("Mia Forrest, Bloom", "https://www.mia-forrest.com/bloom")
FORREST_SEASONS = web("Mia Forrest, Seasons", "https://www.mia-forrest.com/seasons")

ELEKTRA_WWA29 = token("WHO WE ARE #29", "https://arweave.net/c1GCKAPE8aWR8DTnCA9u2l42ljSSKUloBRv7G_4TRoM", "2026-11-29T13:17:52Z")
ELEKTRA_WWA200_79 = web("Livia Elektra, WHO WE ARE #79 self-portrait and statement", "https://eth.blockscout.com/api/v2/tokens/0x8f793086437a5aa2204ea18c9afeb9d7023ad839/instances/137")
ELEKTRA_WWA200_153 = web("Livia Elektra, WHO WE ARE #153", "https://eth.blockscout.com/api/v2/tokens/0x8f793086437a5aa2204ea18c9afeb9d7023ad839/instances/48")
ELEKTRA_FORBES = web("Forbes Brasil, De discos a NFTs (25 May 2022)", "https://forbes.com.br/forbes-tech/2022/05/de-discos-a-nfts-a-fotografa-brasileira-que-aposta-na-tokenizacao/", "D")
ELEKTRA_OLHAR = web("Olhar Digital, Artistas brasileiros se rendem de vez aos NFTs (27 October 2022)", "https://olhardigital.com.br/2022/10/27/colunistas/artistas-brasileiros-se-rendem-de-vez-aos-nfts/", "D")
ELEKTRA_SUPERRARE = web("SuperRare, Livia Elektra", "https://superrare.com/elektra")

PHOTOGRAPHER_ROLES = ["photographer", f"creator of a work in lot {LOT}"]

BATCH = {
    "batch": "B08",
    "lot": LOT,
    "constructor_id": "claude-task:assembly-artists-b08-2026-11-29",
    "constructed_at": CONSTRUCTED_AT,
    "artists": [
        {
            "key": "josip-artukovic",
            "name": "Josip Artuković",
            "agent_id": "6529NM-AGT-0170",
            "artist_id": "6529NM-ART-0170",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("josip-artukovic"),
            "summary": "Josip Artuković is a Croatian photographer whose black-and-white work treats memory as an inheritance held in ordinary objects and in the bearing of the people who carry it. His series Tea Soaked Madeleines, commissioned by Obscura in 2022, stages members of his family and the objects of their house in eastern Croatia; his portraits set single sitters against a plain ground.",
            "areas": ["fine art photography", "portraiture", "family and memory", "black-and-white photography"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [ARTUKOVIC_TSM6, ARTUKOVIC_WWA10, ARTUKOVIC_PHMUSEUM, ARTUKOVIC_INTERVIEW],
            "practice_sources": [ARTUKOVIC_PHMUSEUM, ARTUKOVIC_PROJECT, ARTUKOVIC_ARTCONNECT, ARTUKOVIC_INTERVIEW, ARTUKOVIC_FOUNDRY],
            "name_variants": [
                preferred("Josip Artuković", "published_source", ARTUKOVIC_TSM6, ARTUKOVIC_PHMUSEUM),
                label("Josip Artuković", ARTUKOVIC_TSM6, ARTUKOVIC_WWA10),
                alternate("Josip Artukovic", "published_source", ARTUKOVIC_WWA200_29),
            ],
        },
        {
            "key": "grayson-lauffenburger",
            "name": "Grayson Lauffenburger",
            "agent_id": "6529NM-AGT-0171",
            "artist_id": "6529NM-ART-0171",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("grayson-lauffenburger"),
            "summary": "Grayson Lauffenburger is a photographer from California, based in Berlin, whose commercial, sports and documentary portraits reduce a picture to one figure in a plain or geometric frame. His series SK876 records skateboarding culture and portraits in Kingston, Jamaica.",
            "areas": ["portraiture", "commercial and sports photography", "documentary series", "film photography"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [LAUFFENBURGER_WWA34, LAUFFENBURGER_WWA200_95, LAUFFENBURGER_SK876_02, LAUFFENBURGER_SITE, LAUFFENBURGER_SK876],
            "practice_sources": [LAUFFENBURGER_SITE, LAUFFENBURGER_SK876, LAUFFENBURGER_GEOMETRY],
            "name_variants": [
                preferred("Grayson Lauffenburger", "published_source", LAUFFENBURGER_SITE, LAUFFENBURGER_WWA34),
                label("Grayson Lauffenburger", LAUFFENBURGER_WWA34, LAUFFENBURGER_WWA200_95),
            ],
        },
        {
            "key": "mike-palmowski",
            "name": "Mike Palmowski",
            "agent_id": "6529NM-AGT-0172",
            "artist_id": "6529NM-ART-0172",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("mike-palmowski"),
            "summary": "Mike Palmowski is a German commercial and fashion photographer who works on 35mm and medium-format film and builds his pictures from coloured light and the held pause of a scene. His personal series include Mallorca Bloom and Simpler Days (2021).",
            "areas": ["fashion photography", "portraiture", "street photography", "colour film photography"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [PALMOWSKI_WWA200_108, PALMOWSKI_SITE, PALMOWSKI_FOUNDATION],
            "practice_sources": [PALMOWSKI_SITE, PALMOWSKI_PERSONAL, PALMOWSKI_FOUNDATION, PALMOWSKI_MALLORCA],
            "name_variants": [
                preferred("Mike Palmowski", "published_source", PALMOWSKI_SITE, PALMOWSKI_WWA200_108),
                label("Mike Palmowski", PALMOWSKI_WWA200_108),
            ],
        },
        {
            "key": "mehdi-nazeri",
            "name": "Mehdi Nazeri",
            "agent_id": "6529NM-AGT-0173",
            "artist_id": "6529NM-ART-0173",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("mehdi-nazeri"),
            "summary": "Mehdi Nazeri is an Iranian documentary photographer, born in Bandar Abbas in 1988 and based in Dubai, who follows single lives and places in southern Iran over long periods. His projects record the red ochre miners of Hormuz Island, the margins of Bandar Abbas and child labour in the brick kilns near Isfahan.",
            "areas": ["documentary photography", "portraiture", "southern Iran", "labour and social conditions"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [NAZERI_WWA200_179, NAZERI_ABOUT, wikidata("Q33060537")],
            "practice_sources": [NAZERI_ABOUT, NAZERI_PROJECTS, NAZERI_MOSCOW, NAZERI_REFOCUS],
            "name_variants": [
                preferred("Mehdi Nazeri", "published_source", NAZERI_ABOUT, NAZERI_WWA200_179),
                label("Mehdi Nazeri", NAZERI_WWA200_179),
                alternate("مهدی ناظری", "authority_record", wikidata("Q33060537")),
            ],
        },
        {
            "key": "wim-van-cappellen",
            "name": "Wim Van Cappellen",
            "agent_id": "6529NM-AGT-0174",
            "artist_id": "6529NM-ART-0174",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("wim-van-cappellen"),
            "summary": "Wim Van Cappellen is a Belgian photographer, born in Antwerp, who covered conflicts and disasters for the Paris agency REA in the 1990s and later helped run the Brussels press agency Reporters. Since returning to photography during the pandemic he has made portraits and reportage in Belgium and works with the photography platform Obscura, which names him among its founders.",
            "areas": ["photojournalism", "portraiture", "reportage", "photography curation"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [VAN_CAPPELLEN_WWA49, VAN_CAPPELLEN_ABOUT, wikidata("Q97000389")],
            "practice_sources": [VAN_CAPPELLEN_HOME, VAN_CAPPELLEN_ABOUT, VAN_CAPPELLEN_OBSCURA, VAN_CAPPELLEN_TWT, VELLUM_LA],
            "name_variants": [
                preferred("Wim Van Cappellen", "published_source", VAN_CAPPELLEN_ABOUT, VAN_CAPPELLEN_WWA49),
                label("Wim Van Cappellen", VAN_CAPPELLEN_WWA49),
                alternate("Wim van Cappellen", "published_source", VAN_CAPPELLEN_TWT),
            ],
        },
        {
            "key": "mia-forrest",
            "name": "Mia Forrest",
            "agent_id": "6529NM-AGT-0175",
            "artist_id": "6529NM-ART-0175",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("mia-forrest"),
            "summary": "Mia Forrest is an Australian artist trained in music and film whose photographs and moving images cut and stretch time, from slit-scan studies of flowers to portraits assembled from several moments. Her later work uses natural processes, such as plant biodata and sound-driven pigment, as the systems that generate her images.",
            "areas": ["photography", "moving image and slit-scan", "generative systems", "botanical subjects"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [FORREST_WWA41, FORREST_SITE, FORREST_SITE_2022],
            "practice_sources": [FORREST_SITE, FORREST_SITE_2022, FORREST_BLOOM, FORREST_SEASONS],
            "name_variants": [
                preferred("Mia Forrest", "published_source", FORREST_SITE, FORREST_WWA41),
                label("Mia Forrest", FORREST_WWA41),
            ],
        },
        {
            "key": "livia-elektra",
            "name": "Livia Elektra",
            "agent_id": "6529NM-AGT-0176",
            "artist_id": "6529NM-ART-0176",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("livia-elektra"),
            "summary": "Livia Elektra is a Brazilian photographer and musician, the singer of the bands Fake Number and VENVS, known for her photographs for single and album covers and music videos. Her portraits and NFT works pair a single face and warm light with texts written like lyrics.",
            "areas": ["portrait photography", "music photography", "photography and song"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [ELEKTRA_WWA29, ELEKTRA_WWA200_79, ELEKTRA_FORBES, wikidata("Q111838327")],
            "practice_sources": [ELEKTRA_WWA200_79, ELEKTRA_FORBES, ELEKTRA_OLHAR, ELEKTRA_SUPERRARE],
            "name_variants": [
                preferred("Livia Elektra", "published_source", ELEKTRA_WWA29, ELEKTRA_FORBES),
                label("Livia Elektra", ELEKTRA_WWA29),
                alternate("Lívia Elektra", "published_source", ELEKTRA_OLHAR),
                alternate("Elektra", "published_source", ELEKTRA_WWA200_153, ELEKTRA_WWA200_79),
            ],
        },
    ],
}
