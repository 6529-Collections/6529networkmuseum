"""Batch B01 of The Assembly Collection artists: constructed and staged photography.

Seven new artists: Gregory Crewdson, Julie Blackmon, Daniel Gordon, Ben Zank,
Matthew Porter, Summer Wagner and Maria Lax. No artist in the batch has an
earlier Museum record, so the batch makes no amendments.

Authority status follows one rule for the batch. An artist is
``established`` when an artist, gallery or publisher source names the person
and an external authority file (Getty ULAN or Wikidata) describes the same
person by a second fact: birth year and place, occupation, or a social handle
that matches the artist's own. Without an authority file the status is
``provisional``.

Public collections holding each artist's work are listed in the studies'
sources; the ARTIST profile has no holdings field.
"""

from __future__ import annotations

LOT = "6529NM.2026.007"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
CONSTRUCTED_AT = "2026-11-29T16:00:00Z"
WEB_AT = "2026-11-29T14:30:00Z"
AUTHORITY_AT = "2026-11-29T14:15:00Z"
DECISION = "records/governance/6529NM-GOV-1623969.json"


def source(label: str, uri: str, observed_at: str, evidence_class: str) -> dict[str, str]:
    return {"label": label, "uri": uri, "observed_at": observed_at, "class": evidence_class}


def study(slug: str) -> str:
    return f"{STUDY_ROOT}/{slug}-artist-practice.md"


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


WAVE_DECISION = source("Museum Wave decision 1623969, The Assembly Collection", DECISION, "2026-11-29T13:21:05.128Z", "B")
# The proposal text names Summer Wagner, Maria Lax and Matthew Porter among the
# staged photographers; the token metadata of their works does not.
WAVE_PROPOSAL = source("Museum Wave proposal 1623969, text naming the artist", "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac", "2026-11-29T13:21:05.128Z", "B")

CREWDSON_TOKEN = source("Token metadata, Gregory Crewdson: Dream House, token 52", "https://arweave.net/8H0oMa6I3cCs87Qcbdo-sPCagqd0FZWgo8LlL2VNdnA", "2026-11-29T13:17:39Z", "B")
CREWDSON_TEMPLON = source("Templon, Gregory Crewdson artist page and CV", "https://www.templon.com/artists/gregory-crewdson/", WEB_AT, "B")
CREWDSON_PURCHASE = source("SUNY Purchase, Gregory Crewdson alumni profile", "https://www.purchase.edu/live/profiles/3359-gregory-crewdson-85", WEB_AT, "B")
CREWDSON_SUBSTACK = source("Gregory Crewdson, Dream House 20th Anniversary #1", "https://gregorycrewdson.substack.com/p/dream-house-20th-anniversary-1", WEB_AT, "B")
CREWDSON_AVANT = source("Avant Arte, Gregory Crewdson: 25 years of Twilight", "https://avantarte.com/insights/articles/gregory-crewdson-25-years-of-twilight", WEB_AT, "D")
CREWDSON_WHITNEY = source("Whitney Museum of American Art, Gregory Crewdson", "https://whitney.org/artists/4138", "2026-11-29T15:40:00Z", "D")

BLACKMON_TOKEN = source("Token metadata, Quantum Art, Homegrown - Night Windows", "ipfs://QmbyJA7oEp4pSoZnPaaVRXAhXYh6ZNuYTwXKgVQ6cwYXAa/59", "2026-11-29T13:17:32Z", "B")
BLACKMON_BIO = source("Julie Blackmon, biography", "https://www.julieblackmon.com/bio", WEB_AT, "B")
BLACKMON_MANN = source("Robert Mann Gallery, Julie Blackmon biography", "https://www.robertmann.com/bio-blackmon", WEB_AT, "B")
BLACKMON_CMA = source("Cleveland Museum of Art, 2008.46", "https://www.clevelandart.org/art/2008.46", "2026-11-29T15:40:00Z", "D")

GORDON_TOKEN = source("Token metadata, Portrait Studio #1 (OpenSea metadata service)", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/6484179830931259573376771265931460699144932255994859023856858859780461035521", "2026-11-29T13:18:03Z", "B")
GORDON_KASMIN = source("Kasmin Gallery, Daniel Gordon", "https://www.kasmingallery.com/artists/12/works/", WEB_AT, "B")
GORDON_APERTURE = source("Aperture, Daniel Gordon: Houseplants", "https://store.aperture.org/products/daniel-gordon-houseplants", WEB_AT, "B")
GORDON_NYPL = source("New York Public Library, Photographers' Identities Catalog 281235", "https://pic.nypl.org/constituents/281235.json", WEB_AT, "D")
GORDON_HOOD = source("Hood Museum of Art, 2018.37.128", "https://hoodmuseum.dartmouth.edu/objects/2018.37.128", "2026-11-29T15:40:00Z", "D")

ZANK_TOKEN = source("Token metadata, BEN ZANK, Bethells #56/101", "https://arweave.net/ktzvDiMNbghWPE5wbva7H0B6IXHrUBbpIvTXiCyXwM8/56", "2026-11-29T13:17:55Z", "B")
ZANK_SITE = source("Ben Zank, book and biography", "https://www.benzank.com/book", WEB_AT, "B")
ZANK_CRIMSON = source("The Harvard Crimson, Portrait of an Artist: Benjamin R. Zank", "https://www.thecrimson.com/article/2020/12/8/portrait-of-an-artist-zank/", WEB_AT, "D")
ZANK_COLOSSAL = source("Colossal, Ben Zank, 20 March 2026", "https://www.thisiscolossal.com/2026/03/ben-zank-surreal-portraits/", WEB_AT, "D")

PORTER_TOKEN = source("Token metadata, The Heights #21 (OpenSea metadata service)", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/109783743562104113267455418004326105291658827415131225335944952236337835016193", "2026-11-29T13:18:01Z", "B")
PORTER_VERSE = source("Verse, The Heights by Matthew Porter", "https://verse.works/series/the-heights-by-matthew-porter", WEB_AT, "D")
PORTER_APERTURE = source("Aperture, Matthew Porter: The Heights", "https://store.aperture.org/products/matthew-porter-the-heights", WEB_AT, "B")
PORTER_XIPPAS = source("Xippas, Matthew Porter", "https://www.xippas.com/artists/matthew-porter/", WEB_AT, "B")
PORTER_MET = source("The Metropolitan Museum of Art, 2012.274", "https://www.metmuseum.org/art/collection/search/302427", WEB_AT, "D")

WAGNER_TOKEN = source("Token metadata, Foundation, Druid's Prayer #1", "ipfs://QmPP9WBSZQAmbt5YDEog4vJUfGox6Abiqofow4JxHDZpf1/metadata.json", "2026-11-29T13:17:05Z", "B")
WAGNER_SITE = source("Summer Wagner, about", "https://www.summergwagner.com/aboutsummerwagner", WEB_AT, "B")
WAGNER_COLLECTIONS = source("Summer Wagner, collections", "https://www.summergwagner.com/summerwagnercollections", WEB_AT, "B")
WAGNER_INT = source("It's Nice That, Summer Wagner, 4 December 2024", "https://www.itsnicethat.com/articles/summer-wagner-photography-discover-041224", WEB_AT, "D")

LAX_TOKEN = source("Token metadata, Some Kind of Heavenly Fire, Heavenly Fire #11", "ipfs://QmVS4RKHHfPJGSJKvSYU8Wk4cR4N7Rg7S2FrbgUvA4wbz8/metadata.json", "2026-11-29T13:17:59Z", "B")
LAX_OPEN_DOORS = source("Open Doors Gallery, Maria Lax", "https://opendoors.gallery/artists/maria-lax", WEB_AT, "B")
LAX_SETANTA = source("Setanta Books, Maria Lax", "https://www.setantabooks.com/en-us/collections/maria-lax", WEB_AT, "B")
LAX_FUJIFILM = source("Fujifilm, GFX Challenge Grant 2021, Maria Lax", "https://www.fujifilm-x.com/en-ca/gfx-challenge-grant-program/year-2021/regional-grant-award/maria-lax/", WEB_AT, "B")

PHOTOGRAPHER_ROLES = ["photographer", f"creator of a work in lot {LOT}"]

BATCH = {
    "batch": "B01",
    "lot": LOT,
    "constructor_id": "claude-task:assembly-artists-b01-2026-11-29",
    "constructed_at": CONSTRUCTED_AT,
    "artists": [
        {
            "key": "gregory-crewdson",
            "name": "Gregory Crewdson",
            "agent_id": "6529NM-AGT-0100",
            "artist_id": "6529NM-ART-0100",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("gregory-crewdson"),
            "summary": "Gregory Crewdson stages photographs of American towns and houses at dusk with the crews, lighting and sets of film production, joining many exposures into one picture. Dream House (2002), his only editorial commission, was made on location in a closed family house in Rutland, Vermont.",
            "areas": ["staged photography", "cinematic lighting", "American small towns"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [CREWDSON_TOKEN, CREWDSON_TEMPLON, CREWDSON_PURCHASE, ulan("500128025"), wikidata("Q1347062")],
            "practice_sources": [CREWDSON_SUBSTACK, CREWDSON_AVANT, CREWDSON_TEMPLON, CREWDSON_WHITNEY],
            "name_variants": [
                preferred("Gregory Crewdson", "published_source", CREWDSON_TOKEN, CREWDSON_TEMPLON),
                label("Gregory Crewdson", CREWDSON_TOKEN),
                alternate("Crewdson, Gregory", "authority_record", ulan("500128025")),
            ],
        },
        {
            "key": "julie-blackmon",
            "name": "Julie Blackmon",
            "agent_id": "6529NM-AGT-0101",
            "artist_id": "6529NM-ART-0101",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("julie-blackmon"),
            "summary": "Julie Blackmon stages and digitally builds scenes of family life in her hometown of Springfield, Missouri, with her relatives and neighbours as cast. Her pictures take their model from seventeenth-century Dutch genre painting and show children at play with the adults almost absent.",
            "areas": ["staged photography", "domestic life", "digital composite"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [BLACKMON_TOKEN, BLACKMON_BIO, BLACKMON_MANN, ulan("500372987"), wikidata("Q4764098")],
            "practice_sources": [BLACKMON_BIO, BLACKMON_MANN, BLACKMON_CMA],
            "name_variants": [
                preferred("Julie Blackmon", "artist_statement", BLACKMON_BIO, BLACKMON_TOKEN),
                label("Julie Blackmon", BLACKMON_TOKEN),
                alternate("Blackmon, Julie", "authority_record", ulan("500372987")),
            ],
        },
        {
            "key": "daniel-gordon",
            "name": "Daniel Gordon",
            "agent_id": "6529NM-AGT-0102",
            "artist_id": "6529NM-ART-0102",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("daniel-gordon"),
            "summary": "Daniel Gordon prints images found online, cuts and assembles them into paper sculptures of heads, figures and still lifes, and photographs the result in the studio. Portrait Studio, begun about 2008, applied the method to the portrait; still life has been his principal subject since.",
            "areas": ["constructed photography", "collage", "portraiture and still life"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [GORDON_TOKEN, GORDON_KASMIN, GORDON_APERTURE, GORDON_NYPL, ulan("500293806"), wikidata("Q5217313")],
            "practice_sources": [GORDON_KASMIN, GORDON_APERTURE, GORDON_HOOD],
            "name_variants": [
                preferred("Daniel Gordon", "published_source", GORDON_KASMIN, GORDON_TOKEN),
                label("Daniel Gordon", GORDON_TOKEN),
                alternate("Gordon, Daniel", "authority_record", ulan("500293806")),
            ],
        },
        {
            "key": "ben-zank",
            "name": "Ben Zank",
            "agent_id": "6529NM-AGT-0103",
            "artist_id": "6529NM-ART-0103",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("ben-zank"),
            "summary": "Ben Zank stages pictures on location in which a figure's face is hidden by a plant, an object or the ground itself, turning ordinary streets and landscapes into scenes of isolation. Urban Anomalies gathers nearly a decade of this work.",
            "areas": ["staged photography", "surreal portraiture", "self-portraiture"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [ZANK_TOKEN, ZANK_SITE, ZANK_CRIMSON, ZANK_COLOSSAL, wikidata("Q108764522")],
            "practice_sources": [ZANK_SITE, ZANK_CRIMSON, ZANK_COLOSSAL],
            "name_variants": [
                preferred("Ben Zank", "artist_statement", ZANK_SITE, ZANK_TOKEN),
                label("Ben Zank", ZANK_TOKEN),
                alternate("Benjamin R. Zank", "published_source", ZANK_CRIMSON),
            ],
        },
        {
            "key": "matthew-porter",
            "name": "Matthew Porter",
            "agent_id": "6529NM-AGT-0104",
            "artist_id": "6529NM-ART-0104",
            "agent_kind": "PERSON",
            "authority_status": "established",
            "study": study("matthew-porter"),
            "summary": "Matthew Porter builds photographs by montage, studio models and digital work. His long series of airborne muscle cars, published as The Heights, sets scale models in mid-air over streets in San Francisco and Los Angeles, each picture a freeze-frame from an imagined 1970s car chase.",
            "areas": ["constructed photography", "montage", "the American West"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [PORTER_VERSE, PORTER_APERTURE, PORTER_XIPPAS, PORTER_MET, WAVE_PROPOSAL, WAVE_DECISION, ulan("500524788"), wikidata("Q133617292")],
            "practice_sources": [PORTER_APERTURE, PORTER_XIPPAS, PORTER_MET],
            "name_variants": [
                preferred("Matthew Porter", "published_source", PORTER_APERTURE, PORTER_VERSE),
                alternate("Porter, Matthew", "authority_record", ulan("500524788")),
            ],
        },
        {
            "key": "summer-wagner",
            "name": "Summer Wagner",
            "agent_id": "6529NM-AGT-0105",
            "artist_id": "6529NM-ART-0105",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("summer-wagner"),
            "summary": "Summer Wagner stages photographs on location, often with the nude figure in the landscapes of the post-industrial Midwest, using long exposures, practical effects and colour grading. She began photographing in 2020 and first released her work as NFTs on Foundation in October 2021.",
            "areas": ["staged photography", "the figure in landscape", "the American Midwest"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [WAVE_PROPOSAL, WAVE_DECISION, WAGNER_TOKEN, WAGNER_SITE, WAGNER_COLLECTIONS],
            "practice_sources": [WAGNER_SITE, WAGNER_COLLECTIONS, WAGNER_INT],
            "name_variants": [
                preferred("Summer Wagner", "artist_statement", WAGNER_SITE, WAVE_PROPOSAL),
            ],
        },
        {
            "key": "maria-lax",
            "name": "Maria Lax",
            "agent_id": "6529NM-AGT-0106",
            "artist_id": "6529NM-ART-0106",
            "agent_kind": "PERSON",
            "authority_status": "provisional",
            "study": study("maria-lax"),
            "summary": "Maria Lax photographs at night with coloured light and long exposures, joining her pictures to archives and folklore. Some Kind of Heavenly Fire returns to the UFO sightings reported around her hometown in northern Finland, recorded in a book by her grandfather.",
            "areas": ["staged photography", "night photography", "folklore and archive"],
            "role_contexts": PHOTOGRAPHER_ROLES,
            "authority_sources": [WAVE_PROPOSAL, WAVE_DECISION, LAX_TOKEN, LAX_OPEN_DOORS, LAX_SETANTA, LAX_FUJIFILM],
            "practice_sources": [LAX_OPEN_DOORS, LAX_SETANTA, LAX_FUJIFILM],
            "name_variants": [
                preferred("Maria Lax", "published_source", LAX_OPEN_DOORS, LAX_SETANTA),
            ],
        },
    ],
}
