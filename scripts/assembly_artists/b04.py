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


def holding(institution: str, title: str | None, record: str, uri: str, observed_at: str) -> dict[str, str]:
    """A public-collection holding in the format of docs/public-entity-ontology.md."""

    label = institution if title is None else f"{institution}: {title}"
    return {"label": label, "uri": uri, "observed_at": observed_at, "class": "D", "notes": f"Public collection holding; {record}"}


def study(slug: str) -> str:
    return f"{STUDY_ROOT}/{slug}-artist-practice.md"


def magnum_token(number: int, metadata: str, fetched_at: str) -> dict[str, str]:
    return source(f"Text issued with Magnum 75 #{number}", f"https://arweave.net/{metadata}", fetched_at, "B")


def ulan(ulan_id: str) -> dict[str, str]:
    return source(f"Getty Union List of Artist Names, {ulan_id}", f"https://vocab.getty.edu/page/ulan/{ulan_id}", AUTHORITY_AT, "D")


def wikidata(qid: str) -> dict[str, str]:
    return source(f"Wikidata, {qid}", f"https://www.wikidata.org/wiki/{qid}", AUTHORITY_AT, "D")


def preferred(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "preferred", "source_kind": kind, "sources": list(sources)}


def label(value: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "source_label", "source_kind": "published_source", "sources": list(sources)}


def alternate(value: str, kind: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"value": value, "variant_role": "alternate", "source_kind": kind, "sources": list(sources)}


GULER_TOKEN = magnum_token(29, "GtCj_hrCBwM5T8wpk9LO9iB4pjV4G3xUHlkob-Lrupo", "2026-11-29T13:17:56Z")
GULER_MUSEUM = source("Ara Güler Museum biography", "https://aragulermuzesi.com/tr/ara-guler", WEB_AT, "B")
GULER_MAGNUM = source("Magnum Photos, Ara Güler, 1928-2018", "https://www.magnumphotos.com/newsroom/ara-guler-1928-2018/", WEB_AT, "B")
GULER_VAM = source("Victoria and Albert Museum, Coffee House at Kartal, Turkey, 1956", "https://collections.vam.ac.uk/item/O233943/", WEB_AT, "D")

CIMEN_TOKEN = magnum_token(55, "Ep0wT8MIVQmBJwpOpgPMmIP_ivJAx-5XN1A9nAgZmJA", "2026-11-29T13:17:55Z")
CIMEN_MAGNUM = source("Magnum Photos, Sabiha Çimen profile", "https://www.magnumphotos.com/photographer/sabiha-cimen/", WEB_AT, "B")
CIMEN_WPP = source("World Press Photo 2020, Hafız: Guardians of the Qur'an", "https://www.worldpressphoto.org/collection/photo-contest/2020/sabiha-cimen/5", WEB_AT, "D")

DEPOORTER_TOKEN = magnum_token(53, "6VtqEY2tE_Oq6ex2fOzGiuIveJgTJyRSjV_yg_GxuDA", "2026-11-29T13:17:56Z")
DEPOORTER_MAGNUM = source("Magnum Photos, Bieke Depoorter profile", "https://www.magnumphotos.com/photographer/bieke-depoorter/", WEB_AT, "B")

SANGUINETTI_TOKEN = magnum_token(27, "CTdn5DRc2MNO3s-taNkK4pSoRsrNPj7AWBQ0XSkSzvU", "2026-11-29T13:17:57Z")
SANGUINETTI_MAGNUM = source("Magnum Photos, Alessandra Sanguinetti profile", "https://www.magnumphotos.com/photographer/alessandra-sanguinetti/", WEB_AT, "B")

MELONI_TOKEN = magnum_token(67, "W2gbMc65iyvb8ohDNR4Gffs_tvY472why2i3z7gx9fo", "2026-11-29T13:17:54Z")
MELONI_MAGNUM = source("Magnum Photos, Lorenzo Meloni profile", "https://www.magnumphotos.com/photographer/lorenzo-meloni/", WEB_AT, "B")

ROBERTS_TOKEN = source("Text issued with Polyarnye Nochi #4", "ipfs://QmXtmAPxgc5H1AHbB9cLMWadF3Mv89qDyexgfBkbUnGM66/metadata.json", "2026-11-29T13:18:01Z", "B")
ROBERTS_SITE = source("Simon Roberts, biography and curriculum vitae", "https://www.simoncroberts.com/information/", WEB_AT, "B")
ROBERTS_PLATES = source("Simon Roberts, Polyarnye Nochi plate list", "https://www.simoncroberts.com/wp-content/uploads/2018/03/Polyarnye-Nochi-Plates-1.pdf", WEB_AT, "B")
ROBERTS_VAM = source("Victoria and Albert Museum, Brighton West Pier, 2011", "https://collections.vam.ac.uk/item/O1418641/", WEB_AT, "D")

GLADIEU_TOKEN = source("Text issued with Pyongyang Sci-Tech Complex I", "ipfs://bafybeihaq4lrobllzant4xigrm4upzvj4juxlya52rfvew4elv2aqug7fu/26.json", "2026-11-29T13:18:05Z", "B")
GLADIEU_BIO = source("Stephan Gladieu biography", "https://www.stephangladieu.fr/bio/", WEB_AT, "B")
GLADIEU_SERIES = source("Stephan Gladieu, North Koreans portraits", "https://www.stephangladieu.fr/article-08-fr/", WEB_AT, "B")

PHOTOGRAPHER_ROLES = ["photographer"]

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
            "study_title": "Ara Güler: Visual Historian of Istanbul",
            "summary": "Ara Güler photographed Istanbul and Anatolia for the Turkish and international press from 1950 and called himself a visual historian. The Museum holds his 1986 photograph of eight Mevlevi dancers in Istanbul, seen from above as a ring of white skirts on a dark floor.",
            "areas": ["photojournalism", "portraiture", "architecture and archaeology"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [GULER_TOKEN, GULER_MUSEUM, GULER_MAGNUM, ulan("500115259"), wikidata("Q623586")],
            "practice_sources": [GULER_MUSEUM, GULER_MAGNUM],
            "holdings": [
                holding("Victoria and Albert Museum, London", "Coffee House at Kartal, Turkey, 1956", "E.118-2002", "https://collections.vam.ac.uk/item/O233943/", "2026-11-29T13:50:00Z"),
            ],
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
            "study_title": "Sabiha Çimen: Girlhood in the Qur’an School",
            "summary": "Sabiha Çimen, a self-taught photographer born in Istanbul in 1986, studied at a Qur'an school for girls from 1998 to 2001 and returned to such schools from 2017 to 2021 to photograph Hafız, living about a fortnight at each. The Museum holds her 2018 photograph of Nehir embracing a friend at a picnic.",
            "areas": ["documentary photography", "portraiture", "Qur'an schools"],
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
            "study_title": "Bieke Depoorter: The Photographer’s Authority",
            "summary": "Bieke Depoorter builds her work from chance encounters and the relationships that follow, and since As It May Be (2017) has handed part of its authorship to the people she photographs. The Museum holds her 2017 portrait of Agata Kay on a Paris metro escalator, from the first year of their three-year collaboration.",
            "areas": ["documentary photography", "portraiture", "photobooks"],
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
            "study_title": "Alessandra Sanguinetti: The Cousins and the Wall",
            "summary": "Alessandra Sanguinetti works over years and decades with the same people and places, from the countryside south of Buenos Aires to two cousins photographed from childhood into adulthood. Her 2004 photograph at Abu Dis sets the separation wall against two children crossing the cleared ground beneath it.",
            "areas": ["documentary photography", "portraiture", "long-term series"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [SANGUINETTI_TOKEN, SANGUINETTI_MAGNUM, ulan("500373005"), wikidata("Q17184148")],
            "practice_sources": [SANGUINETTI_MAGNUM],
            "holdings": [
                holding("The Museum of Modern Art, New York", "Untitled, from the series On the Sixth Day", "46.2003; object record in the Museum of Modern Art's published collection data, one of ten works from On the Sixth Day", "https://www.moma.org/collection/works/88078", "2026-11-29T16:24:00Z"),
                holding("San Francisco Museum of Modern Art", "Ophelias", "2005.124; collection artist page, 17 works on 29 November 2026", "https://www.sfmoma.org/artist/Alessandra_Sanguinetti/", WEB_AT),
            ],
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
            "study_title": "Simon Roberts: Russia Before England",
            "summary": "Simon Roberts, a British photographer born in 1974, photographs landscape as a place made and used by the people in it, usually with a large-format camera from a raised position. The Museum holds Polyarnye Nochi #4, an abandoned truck in the snow at Kola Bay, from the series he made in Russia in December 2004 and January 2005.",
            "areas": ["landscape photography", "documentary photography", "large-format photography"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [ROBERTS_PLATES, ROBERTS_SITE, ROBERTS_TOKEN, wikidata("Q7519664")],
            "practice_sources": [ROBERTS_SITE, ROBERTS_PLATES],
            "holdings": [
                # Named in the biography in Assembly's catalogue; the foundation's collection page, fetched at 20:31 UTC.
                holding("Deutsche Börse Photography Foundation, Frankfurt am Main", "Deflated Crocodile, Yekaterinburg, Urals, Russia, 2005", "collection artist page, 12 c-prints made in Russia in 2004 and 2005", "https://www.deutscheboersephotographyfoundation.org/en/collect/artists/simon-roberts.php", "2026-11-29T20:31:00Z"),
                holding("Victoria and Albert Museum, London", "Brighton West Pier", "E.10-2019", "https://collections.vam.ac.uk/item/O1418641/", "2026-11-29T13:50:00Z"),
            ],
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
            "study_title": "Stephan Gladieu: Posed in Pyongyang",
            "summary": "Stephan Gladieu, a self-taught French photographer born in 1969, moved from reportage to posed portraits of people in the uniform, costume or setting of the group they belong to. The Museum holds Pyongyang Sci-Tech Complex I (2017), six schoolchildren posed around a model fighter jet in Pyongyang.",
            "areas": ["portrait photography", "documentary photography", "group portraits"],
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
            "role_contexts": ["photographer"],
            "relabel_evidence": {"Proposed gift object label": "Object label for Palmyra, Syria, 6529.io, 6 August 2026"},
            "add_name_variants": [label("Lorenzo Meloni", MELONI_TOKEN)],
            "add_source_record_ids": [LOT],
        },
        "6529NM-ART-0021": {
            "record_version": "1.1.0",
            "study": study("lorenzo-meloni"),
            "study_title": "Lorenzo Meloni: Palmyra and Paris, 2016",
            "summary": "Lorenzo Meloni, an Italian photographer based in Paris, photographed the wars in Iraq, Syria and Libya from 2013 to 2019 and gathered the work in We Don't Say Goodbye (2022). The Museum holds two of his photographs from 2016: a soldier among the ruins of Palmyra five days after its recapture, and a hooded protester walking out of a blue haze in Paris on 1 May.",
            "areas": ["documentary photography", "war photography", "photobooks"],
            "authority_sources": [MELONI_TOKEN, MELONI_MAGNUM],
            "practice_sources": [MELONI_MAGNUM],
            "add_name_variants": [label("Lorenzo Meloni", MELONI_TOKEN)],
            "add_source_record_ids": [LOT],
            "relabel_evidence": {
                "Proposed gift artist label": "Object label for Palmyra, Syria, 6529.io, 6 August 2026",
                "Museum artist research profile": "Lorenzo Meloni, in Conflict at Its Edges, 6529 Network Museum, 9 August 2026",
            },
        },
    },
}
