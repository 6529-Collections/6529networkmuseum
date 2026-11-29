"""Batch B04 of The Assembly Collection artists: Magnum Photos 75 and documentary portfolios.

Six new artists and one amendment. Lorenzo Meloni already has records from
accession 6529NM.2026.002 (ARTIST 6529NM-ART-0021, AGENT 6529NM-AGT-0022);
this batch extends them and leaves the reserved IDs 6529NM-ART-0134 and
6529NM-AGT-0134 unused.

Authority status follows one rule for the batch. An artist is
``established`` when an agency or artist source names the person and an
external authority file (Getty ULAN or Wikidata) describes the same person by
a second fact: birth year, nationality and occupation, or an official website
that matches the artist's own. Without an authority file the status is
``provisional``.
"""

from __future__ import annotations

LOT = "6529NM.2026.007"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
CONSTRUCTED_AT = "2026-11-29T14:30:00Z"
WEB_AT = "2026-11-29T13:55:00Z"
AUTHORITY_AT = "2026-11-29T13:45:00Z"


def source(label: str, uri: str, observed_at: str, evidence_class: str) -> dict[str, str]:
    return {"label": label, "uri": uri, "observed_at": observed_at, "class": evidence_class}


def study(slug: str) -> str:
    return f"{STUDY_ROOT}/{slug}-artist-practice.md"


def magnum_token(number: int, metadata: str, fetched_at: str) -> dict[str, str]:
    return source(f"Token metadata, Magnum Photos 75 #{number}", f"https://arweave.net/{metadata}", fetched_at, "B")


def ulan(ulan_id: str) -> dict[str, str]:
    return source(f"Getty ULAN {ulan_id}", f"https://vocab.getty.edu/page/ulan/{ulan_id}", AUTHORITY_AT, "D")


def wikidata(qid: str) -> dict[str, str]:
    return source(f"Wikidata {qid}", f"https://www.wikidata.org/wiki/{qid}", AUTHORITY_AT, "D")


def preferred(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "preferred", "source_kind": kind, "sources": list(sources)}


def label(value: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "source_label", "source_kind": "published_source", "sources": list(sources)}


def alternate(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "alternate", "source_kind": kind, "sources": list(sources)}


GULER_TOKEN = magnum_token(29, "GtCj_hrCBwM5T8wpk9LO9iB4pjV4G3xUHlkob-Lrupo", "2026-11-29T13:17:56Z")
GULER_MUSEUM = source("Ara Güler Museum biography", "https://aragulermuzesi.com/tr/ara-guler", WEB_AT, "B")
GULER_MAGNUM = source("Magnum Photos, Ara Güler, 1928-2018", "https://www.magnumphotos.com/newsroom/ara-guler-1928-2018/", WEB_AT, "B")
GULER_VAM = source("Victoria and Albert Museum, E.118-2002", "https://collections.vam.ac.uk/item/O233943/", WEB_AT, "D")

CIMEN_TOKEN = magnum_token(55, "Ep0wT8MIVQmBJwpOpgPMmIP_ivJAx-5XN1A9nAgZmJA", "2026-11-29T13:17:55Z")
CIMEN_MAGNUM = source("Magnum Photos, Sabiha Çimen profile", "https://www.magnumphotos.com/photographer/sabiha-cimen/", WEB_AT, "B")
CIMEN_WPP = source("World Press Photo 2020, Hafız: Guardians of the Qur'an", "https://www.worldpressphoto.org/collection/photo-contest/2020/sabiha-cimen/5", WEB_AT, "D")

DEPOORTER_TOKEN = magnum_token(53, "6VtqEY2tE_Oq6ex2fOzGiuIveJgTJyRSjV_yg_GxuDA", "2026-11-29T13:17:56Z")
DEPOORTER_MAGNUM = source("Magnum Photos, Bieke Depoorter profile", "https://www.magnumphotos.com/photographer/bieke-depoorter/", WEB_AT, "B")

SANGUINETTI_TOKEN = magnum_token(27, "CTdn5DRc2MNO3s-taNkK4pSoRsrNPj7AWBQ0XSkSzvU", "2026-11-29T13:17:57Z")
SANGUINETTI_MAGNUM = source("Magnum Photos, Alessandra Sanguinetti profile", "https://www.magnumphotos.com/photographer/alessandra-sanguinetti/", WEB_AT, "B")
SANGUINETTI_SFMOMA = source("San Francisco Museum of Modern Art, Alessandra Sanguinetti", "https://www.sfmoma.org/artist/Alessandra_Sanguinetti/", WEB_AT, "D")

MELONI_TOKEN = magnum_token(67, "W2gbMc65iyvb8ohDNR4Gffs_tvY472why2i3z7gx9fo", "2026-11-29T13:17:54Z")
MELONI_MAGNUM = source("Magnum Photos, Lorenzo Meloni profile", "https://www.magnumphotos.com/photographer/lorenzo-meloni/", WEB_AT, "B")

ROBERTS_TOKEN = source("Token metadata, Polyarnye Nochi #4", "ipfs://QmXtmAPxgc5H1AHbB9cLMWadF3Mv89qDyexgfBkbUnGM66/metadata.json", "2026-11-29T13:18:01Z", "B")
ROBERTS_SITE = source("Simon Roberts, biography and curriculum vitae", "https://www.simoncroberts.com/information/", WEB_AT, "B")
ROBERTS_PLATES = source("Simon Roberts, Polyarnye Nochi plate list", "https://www.simoncroberts.com/wp-content/uploads/2018/03/Polyarnye-Nochi-Plates-1.pdf", WEB_AT, "B")
ROBERTS_VAM = source("Victoria and Albert Museum, E.10-2019", "https://collections.vam.ac.uk/item/O1418641/", WEB_AT, "D")

GLADIEU_TOKEN = source("Token metadata, Pyongyang Sci-Tech Complex I", "ipfs://bafybeihaq4lrobllzant4xigrm4upzvj4juxlya52rfvew4elv2aqug7fu/26.json", "2026-11-29T13:18:05Z", "B")
GLADIEU_BIO = source("Stephan Gladieu biography", "https://www.stephangladieu.fr/bio/", WEB_AT, "B")
GLADIEU_SERIES = source("Stephan Gladieu, North Koreans portraits", "https://www.stephangladieu.fr/article-08-fr/", WEB_AT, "B")

PHOTOGRAPHER_ROLES = ["photographer", f"creator of a work in lot {LOT}"]

BATCH = {
    "batch": "B04",
    "lot": LOT,
    "constructor_id": "claude-task:assembly-artists-b04-2026-11-29",
    "constructed_at": CONSTRUCTED_AT,
    "artists": [
        {
            "key": "ara-guler",
            "name": "Ara Güler",
            "agent_id": "6529NM-AGT-0130",
            "artist_id": "6529NM-ART-0130",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("ara-guler"),
            "summary": "Ara Güler photographed Istanbul and Anatolia for the Turkish and international press from 1950 and described himself as a visual historian. His photographs of the city's streets, ceremonies, and people, his reportage on ancient sites, and his portraits of artists are kept by the Ara Güler Museum and Archive in Istanbul.",
            "areas": ["photojournalism", "Istanbul", "portraiture", "architecture and archaeology"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [GULER_TOKEN, GULER_MUSEUM, GULER_MAGNUM, ulan("500115259"), wikidata("Q623586")],
            "practice_sources": [GULER_MUSEUM, GULER_MAGNUM],
            "name_variants": [
                preferred("Ara Güler", "published_source", GULER_TOKEN, GULER_MUSEUM),
                label("Ara Güler", GULER_TOKEN),
                alternate("Güler, Ara", "authority_record", ulan("500115259")),
                alternate("Guler, Ara", "published_source", GULER_VAM),
            ],
        },
        {
            "key": "sabiha-cimen",
            "name": "Sabiha Çimen",
            "agent_id": "6529NM-AGT-0131",
            "artist_id": "6529NM-ART-0131",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("sabiha-cimen"),
            "summary": "Sabiha Çimen is a self-taught photographer from Istanbul whose work centres on women, Islamic culture, and portraiture. Her project Hafız portrays girls in Turkey's Qur'an schools, a world she knew as a student, through portraits made over months of shared life with them.",
            "areas": ["documentary photography", "portraiture", "girlhood and religious education"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [CIMEN_TOKEN, CIMEN_MAGNUM, wikidata("Q98214261")],
            "practice_sources": [CIMEN_MAGNUM, CIMEN_WPP],
            "name_variants": [
                preferred("Sabiha Çimen", "published_source", CIMEN_TOKEN, CIMEN_MAGNUM),
                label("Sabiha Çimen", CIMEN_TOKEN),
            ],
        },
        {
            "key": "bieke-depoorter",
            "name": "Bieke Depoorter",
            "agent_id": "6529NM-AGT-0132",
            "artist_id": "6529NM-ART-0132",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("bieke-depoorter"),
            "summary": "Bieke Depoorter builds her work from chance encounters and the relationships that follow, and increasingly shares its authorship with the people she photographs. Agata, made over three years with a woman she met in Paris in 2017, turns that collaboration into the subject of the work.",
            "areas": ["documentary photography", "portraiture", "collaboration and authorship"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [DEPOORTER_TOKEN, DEPOORTER_MAGNUM, ulan("500698725"), wikidata("Q26772601")],
            "practice_sources": [DEPOORTER_MAGNUM],
            "name_variants": [
                preferred("Bieke Depoorter", "published_source", DEPOORTER_TOKEN, DEPOORTER_MAGNUM),
                label("Bieke Depoorter", DEPOORTER_TOKEN),
                alternate("Depoorter, Bieke", "authority_record", ulan("500698725")),
            ],
        },
        {
            "key": "alessandra-sanguinetti",
            "name": "Alessandra Sanguinetti",
            "agent_id": "6529NM-AGT-0133",
            "artist_id": "6529NM-ART-0133",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("alessandra-sanguinetti"),
            "summary": "Alessandra Sanguinetti works over years and decades with the same people and places, from the countryside south of Buenos Aires to two cousins photographed from childhood into adulthood. Her 2004 photograph at Abu Dis sets the separation wall against two children crossing the cleared ground beneath it.",
            "areas": ["documentary photography", "portraiture", "family and time"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [SANGUINETTI_TOKEN, SANGUINETTI_MAGNUM, ulan("500373005"), wikidata("Q17184148")],
            "practice_sources": [SANGUINETTI_MAGNUM, SANGUINETTI_SFMOMA],
            "name_variants": [
                preferred("Alessandra Sanguinetti", "published_source", SANGUINETTI_TOKEN, SANGUINETTI_MAGNUM),
                label("Alessandra Sanguinetti", SANGUINETTI_TOKEN),
                alternate("Sanguinetti, Alessandra", "authority_record", ulan("500373005")),
            ],
        },
        {
            "key": "simon-roberts",
            "name": "Simon Roberts",
            "agent_id": "6529NM-AGT-0135",
            "artist_id": "6529NM-ART-0135",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("simon-roberts"),
            "summary": "Simon Roberts photographs landscape as a social fact, usually with a large-format camera and from raised positions, in series on Russia, England, Britain's piers, and its politics. Polyarnye Nochi records the polar night in the industrial towns and harbours of the Kola Peninsula in the winter of 2004 and 2005.",
            "areas": ["landscape photography", "documentary photography", "Russia and Britain"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [ROBERTS_PLATES, ROBERTS_SITE, ROBERTS_TOKEN, wikidata("Q7519664")],
            "practice_sources": [ROBERTS_SITE, ROBERTS_PLATES, ROBERTS_VAM],
            "name_variants": [
                preferred("Simon Roberts", "artist_statement", ROBERTS_SITE, ROBERTS_PLATES),
                alternate("Roberts, Simon", "published_source", ROBERTS_VAM),
            ],
        },
        {
            "key": "stephan-gladieu",
            "name": "Stephan Gladieu",
            "agent_id": "6529NM-AGT-0136",
            "artist_id": "6529NM-ART-0136",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("stephan-gladieu"),
            "summary": "Stephan Gladieu is a self-taught French photographer who moved from reportage to posed portraits that present people as members of a collective. His North Korean portraits of 2017 and 2018 place workers and students in the sites where they work and study.",
            "areas": ["portrait photography", "documentary photography", "collective identity"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [GLADIEU_TOKEN, GLADIEU_BIO, wikidata("Q109467063")],
            "practice_sources": [GLADIEU_BIO, GLADIEU_SERIES],
            "name_variants": [
                preferred("Stephan Gladieu", "published_source", GLADIEU_TOKEN, GLADIEU_BIO),
                label("Stephan Gladieu", GLADIEU_TOKEN),
                alternate("Stéphan Gladieu", "authority_record", wikidata("Q109467063")),
            ],
        },
    ],
    "amendments": {
        "6529NM-AGT-0022": {
            "record_version": "1.1.0",
            "authority_status": "provisional",
            "authority_sources": [MELONI_TOKEN, MELONI_MAGNUM],
            "add_role_contexts": [f"creator of a work in lot {LOT}"],
            "add_name_variants": [label("Lorenzo Meloni", MELONI_TOKEN)],
            "add_source_record_ids": [LOT],
        },
        "6529NM-ART-0021": {
            "record_version": "1.1.0",
            "study": study("lorenzo-meloni"),
            "summary": "Lorenzo Meloni treats conflict as a historical, material, and cultural process, following wars in the Middle East, North Africa, and Asia into their aftermath and the objects that survive them. The Museum holds two of his 2016 photographs: the ruins of Palmyra after the city's recapture, and a hooded protester walking out of a blue haze in Paris on 1 May.",
            "areas": ["documentary photography", "architecture and conflict", "ruins and historical memory", "civic unrest"],
            "authority_sources": [MELONI_TOKEN, MELONI_MAGNUM],
            "practice_sources": [MELONI_MAGNUM],
            "add_name_variants": [label("Lorenzo Meloni", MELONI_TOKEN)],
            "add_source_record_ids": [LOT],
        },
    },
}
