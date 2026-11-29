"""Assembly Collection artist batch B01: one AGENT and one ARTIST per artist.

Lot 6529NM.2026.007, artist batch B01 (constructed and staged photography):
Gregory Crewdson, Julie Blackmon, Daniel Gordon, Ben Zank, Matthew Porter,
Summer Wagner and Maria Lax. The records form their own review scope: they are
constructed review-pending and leave every earlier review binding unchanged.
Work relations come from the object records of the lot and are not asserted
here.

Authority status follows one rule for the batch. An artist is ``established``
when an artist, gallery or publisher source names the person and Getty ULAN or
Wikidata describes the same person by a second fact: birth year and place,
occupation, or a social handle that matches the artist's own. Without an
authority file the status is ``provisional``.

Each ARTIST record's practice evidence names the public collections that hold
the artist's work, one class-D reference per holding labelled
``Public collection: <institution>, <city>; <object or page>``, sourced to the
institution's own collection page.
"""

from __future__ import annotations

from typing import Any

ACTOR = "claude-task:assembly-artists-b01-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T16:00:00Z"
LOT = "6529NM.2026.007"
DECISION_ID = "6529NM-GOV-1623969"
DECISION_PATH = f"records/governance/{DECISION_ID}.json"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
ROLE_CONTEXT = "creator of works in The Assembly Collection, lot 6529NM.2026.007"

# Observation times: token metadata as harvested for the lot, the decision
# readback, authority files, web sources, and collection pages.
WEB_AT = "2026-11-29T14:30:00Z"
AUTHORITY_AT = "2026-11-29T14:15:00Z"
DECISION_AT = "2026-11-29T13:21:05.128Z"
HOLDINGS_RECHECKED_AT = "2026-11-29T15:40:00Z"

Source = tuple[str, str, str, str]  # label, uri, observed_at, evidence class


def web(label: str, uri: str, evidence_class: str = "B") -> Source:
    return (label, uri, WEB_AT, evidence_class)


def ulan(ulan_id: str, fact: str) -> Source:
    return (f"Getty ULAN {ulan_id}, {fact}", f"https://vocab.getty.edu/page/ulan/{ulan_id}", AUTHORITY_AT, "D")


def wikidata(qid: str, fact: str) -> Source:
    return (f"Wikidata {qid}, {fact}", f"https://www.wikidata.org/wiki/{qid}", AUTHORITY_AT, "D")


def holding(institution: str, city: str, item: str, uri: str, observed_at: str = WEB_AT) -> Source:
    return (f"Public collection: {institution}, {city}; {item}", uri, observed_at, "D")


DECISION: Source = ("Museum Wave decision 1623969, The Assembly Collection", DECISION_PATH, DECISION_AT, "B")
# The proposal text names Summer Wagner, Maria Lax and Matthew Porter among the
# staged photographers; the token metadata of their works does not.
PROPOSAL: Source = (
    "Museum Wave proposal 1623969, text naming the artist",
    "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac",
    DECISION_AT,
    "B",
)

CREWDSON_TOKEN: Source = ("Token metadata, Gregory Crewdson: Dream House, token 52", "https://arweave.net/8H0oMa6I3cCs87Qcbdo-sPCagqd0FZWgo8LlL2VNdnA", "2026-11-29T13:17:39Z", "B")
CREWDSON_TEMPLON = web("Templon, Gregory Crewdson artist page and CV", "https://www.templon.com/artists/gregory-crewdson/")
CREWDSON_PURCHASE = web("SUNY Purchase, Gregory Crewdson alumni profile", "https://www.purchase.edu/live/profiles/3359-gregory-crewdson-85")
CREWDSON_SUBSTACK = web("Gregory Crewdson, Dream House 20th Anniversary #1", "https://gregorycrewdson.substack.com/p/dream-house-20th-anniversary-1")
CREWDSON_AVANT = web("Avant Arte, Gregory Crewdson: 25 years of Twilight", "https://avantarte.com/insights/articles/gregory-crewdson-25-years-of-twilight", "D")

BLACKMON_TOKEN: Source = ("Token metadata, Quantum Art, Homegrown - Night Windows", "ipfs://QmbyJA7oEp4pSoZnPaaVRXAhXYh6ZNuYTwXKgVQ6cwYXAa/59", "2026-11-29T13:17:32Z", "B")
BLACKMON_BIO = web("Julie Blackmon, biography", "https://www.julieblackmon.com/bio")
BLACKMON_MANN = web("Robert Mann Gallery, Julie Blackmon biography", "https://www.robertmann.com/bio-blackmon")

GORDON_TOKEN: Source = ("Token metadata, Portrait Studio #1 (OpenSea metadata service)", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/6484179830931259573376771265931460699144932255994859023856858859780461035521", "2026-11-29T13:18:03Z", "B")
GORDON_KASMIN = web("Kasmin Gallery, Daniel Gordon", "https://www.kasmingallery.com/artists/12/works/")
GORDON_APERTURE = web("Aperture, Daniel Gordon: Houseplants", "https://store.aperture.org/products/daniel-gordon-houseplants")
GORDON_NYPL = web("New York Public Library, Photographers' Identities Catalog 281235, American, born 1980", "https://pic.nypl.org/constituents/281235.json", "D")

ZANK_TOKEN: Source = ("Token metadata, BEN ZANK, Bethells #56/101", "https://arweave.net/ktzvDiMNbghWPE5wbva7H0B6IXHrUBbpIvTXiCyXwM8/56", "2026-11-29T13:17:55Z", "B")
ZANK_SITE = web("Ben Zank, book and biography", "https://www.benzank.com/book")
ZANK_CRIMSON = web("The Harvard Crimson, Portrait of an Artist: Benjamin R. Zank", "https://www.thecrimson.com/article/2020/12/8/portrait-of-an-artist-zank/", "D")
ZANK_COLOSSAL = web("Colossal, Ben Zank, 20 March 2026, Instagram benzank", "https://www.thisiscolossal.com/2026/03/ben-zank-surreal-portraits/", "D")

PORTER_VERSE = web("Verse, The Heights by Matthew Porter", "https://verse.works/series/the-heights-by-matthew-porter", "D")
PORTER_APERTURE = web("Aperture, Matthew Porter: The Heights", "https://store.aperture.org/products/matthew-porter-the-heights")
PORTER_XIPPAS = web("Xippas, Matthew Porter", "https://www.xippas.com/artists/matthew-porter/")

WAGNER_SITE = web("Summer Wagner, about", "https://www.summergwagner.com/aboutsummerwagner")
WAGNER_COLLECTIONS = web("Summer Wagner, collections", "https://www.summergwagner.com/summerwagnercollections")
WAGNER_INT = web("It's Nice That, Summer Wagner, 4 December 2024", "https://www.itsnicethat.com/articles/summer-wagner-photography-discover-041224", "D")

LAX_TOKEN: Source = ("Token metadata, Some Kind of Heavenly Fire, Heavenly Fire #11", "ipfs://QmVS4RKHHfPJGSJKvSYU8Wk4cR4N7Rg7S2FrbgUvA4wbz8/metadata.json", "2026-11-29T13:17:59Z", "B")
LAX_OPEN_DOORS = web("Open Doors Gallery, Maria Lax", "https://opendoors.gallery/artists/maria-lax")
LAX_SETANTA = web("Setanta Books, Maria Lax", "https://www.setantabooks.com/en-us/collections/maria-lax")
LAX_FUJIFILM = web("Fujifilm, GFX Challenge Grant 2021, Maria Lax, born 1987 in Oulu", "https://www.fujifilm-x.com/en-ca/gfx-challenge-grant-program/year-2021/regional-grant-award/maria-lax/")

# Each artist: reserved IDs, kind, labels, authority, name variants, practice,
# public collections, and the outside sources behind them. Evidence classes
# follow the record model: B for the artist's, gallery's or issuer's own
# statement, D for third-party sources, authority files and collection pages,
# E for the Museum's study.
ARTISTS: list[dict[str, Any]] = [
    {
        "key": "gregory-crewdson",
        "art": "6529NM-ART-0100",
        "agt": "6529NM-AGT-0100",
        "agent_kind": "PERSON",
        "label": "Gregory Crewdson",
        "slug": "gregory-crewdson",
        "authority_status": "established",
        "names": [
            ("Gregory Crewdson", "preferred", "published_source", [CREWDSON_TOKEN, CREWDSON_TEMPLON]),
            ("Gregory Crewdson", "source_label", "published_source", [CREWDSON_TOKEN]),
            ("Crewdson, Gregory", "alternate", "authority_record", [ulan("500128025", "American photographer, born 1962 in Brooklyn")]),
        ],
        "authority_sources": [
            CREWDSON_TOKEN,
            CREWDSON_TEMPLON,
            CREWDSON_PURCHASE,
            ulan("500128025", "American photographer, born 1962 in Brooklyn"),
            wikidata("Q1347062", "born 26 September 1962, photographer, ULAN 500128025"),
        ],
        "summary": "Gregory Crewdson stages photographs of American towns and houses at dusk with the crews, lighting and sets of film production, joining many exposures into one picture. Dream House (2002), his only editorial commission, was made on location at a closed family house in Rutland, Vermont.",
        "areas": ["staged photography", "cinematic lighting", "American small towns"],
        "practice_sources": [CREWDSON_SUBSTACK, CREWDSON_AVANT, CREWDSON_TEMPLON],
        "holdings": [
            holding("Whitney Museum of American Art", "New York", "19 works, 1993 to 2021-22", "https://whitney.org/artists/4138", HOLDINGS_RECHECKED_AT),
            holding("The Metropolitan Museum of Art", "New York", "Untitled, 1988, 1991.1173", "https://www.metmuseum.org/art/collection/search/266458", HOLDINGS_RECHECKED_AT),
            holding("Nelson-Atkins Museum of Art", "Kansas City", "Untitled (Twilight), 2001, 2022.36", "https://art.nelson-atkins.org/objects/73902/untitled"),
            holding("Saint Louis Art Museum", "St. Louis", "Untitled (Natural Wonder), 1993, 31:1994", "https://www.slam.org/collection/objects/55269/"),
            holding("Princeton University Art Museum", "Princeton", "Untitled (Natural Wonder), 1994, 1995-122", "https://artmuseum.princeton.edu/art/collections/objects/5886"),
            holding("Yale University Art Gallery", "New Haven", "Hover, 2008.105.3", "https://artgallery.yale.edu/collections/objects/126784"),
            holding("Montreal Museum of Fine Arts", "Montreal", "Untitled (Birds around Home), 1997, 2001.3", "https://mbam.qc.ca/en/works/35174"),
            holding("TBA21 Thyssen-Bornemisza Art Contemporary", "Vienna", "Dream House, 2002, twelve digital C-prints", "https://tba21.org/dream-house-2002", HOLDINGS_RECHECKED_AT),
        ],
    },
    {
        "key": "julie-blackmon",
        "art": "6529NM-ART-0101",
        "agt": "6529NM-AGT-0101",
        "agent_kind": "PERSON",
        "label": "Julie Blackmon",
        "slug": "julie-blackmon",
        "authority_status": "established",
        "names": [
            ("Julie Blackmon", "preferred", "artist_statement", [BLACKMON_BIO, BLACKMON_TOKEN]),
            ("Julie Blackmon", "source_label", "published_source", [BLACKMON_TOKEN]),
            ("Blackmon, Julie", "alternate", "authority_record", [ulan("500372987", "American photographer, born 1966")]),
        ],
        "authority_sources": [
            BLACKMON_TOKEN,
            BLACKMON_BIO,
            BLACKMON_MANN,
            ulan("500372987", "American photographer, born 1966"),
            wikidata("Q4764098", "born 1966 in Springfield, photographer, ULAN 500372987"),
        ],
        "summary": "Julie Blackmon stages and digitally builds scenes of family life in her hometown of Springfield, Missouri, with her relatives and neighbours as cast. Her pictures take their model from seventeenth-century Dutch genre painting and show children at play with the adults almost absent.",
        "areas": ["staged photography", "domestic life", "digital composite"],
        "practice_sources": [BLACKMON_BIO, BLACKMON_MANN],
        "holdings": [
            holding("Cleveland Museum of Art", "Cleveland", "Before the Storm, 2007, 2008.46", "https://www.clevelandart.org/art/2008.46", HOLDINGS_RECHECKED_AT),
            holding("Nelson-Atkins Museum of Art", "Kansas City", "Birds at Home, 2007, 2008.13.2", "https://art.nelson-atkins.org/objects/54432/birds-at-home"),
            holding("Nelson-Atkins Museum of Art", "Kansas City", "Cherry, 2006, 2018.69.4", "https://art.nelson-atkins.org/objects/71354/cherry"),
        ],
    },
    {
        "key": "daniel-gordon",
        "art": "6529NM-ART-0102",
        "agt": "6529NM-AGT-0102",
        "agent_kind": "PERSON",
        "label": "Daniel Gordon",
        "slug": "daniel-gordon",
        "authority_status": "established",
        "names": [
            ("Daniel Gordon", "preferred", "published_source", [GORDON_KASMIN, GORDON_TOKEN]),
            ("Daniel Gordon", "source_label", "published_source", [GORDON_TOKEN]),
            ("Gordon, Daniel", "alternate", "authority_record", [ulan("500293806", "American photographer and collagist, born 1980 in Boston")]),
        ],
        "authority_sources": [
            GORDON_TOKEN,
            GORDON_KASMIN,
            GORDON_APERTURE,
            GORDON_NYPL,
            ulan("500293806", "American photographer and collagist, born 1980 in Boston"),
            wikidata("Q5217313", "born 1980, Bard College and Yale School of Art, ULAN 500293806"),
        ],
        "summary": "Daniel Gordon prints images found online, cuts and assembles them into paper sculptures of heads, figures and still lifes, and photographs the result in the studio. Portrait Studio, begun about 2008, applied the method to the portrait; still life has been his principal subject since.",
        "areas": ["constructed photography", "collage", "portraiture and still life"],
        "practice_sources": [GORDON_KASMIN, GORDON_APERTURE],
        "holdings": [
            holding("Hood Museum of Art, Dartmouth", "Hanover, New Hampshire", "Still Life with Shadows and Pears, 2012, 2018.37.128", "https://hoodmuseum.dartmouth.edu/objects/2018.37.128", HOLDINGS_RECHECKED_AT),
        ],
    },
    {
        "key": "ben-zank",
        "art": "6529NM-ART-0103",
        "agt": "6529NM-AGT-0103",
        "agent_kind": "PERSON",
        "label": "Ben Zank",
        "slug": "ben-zank",
        "authority_status": "established",
        "names": [
            ("Ben Zank", "preferred", "artist_statement", [ZANK_SITE, ZANK_TOKEN]),
            ("Ben Zank", "source_label", "published_source", [ZANK_TOKEN]),
            ("Benjamin R. Zank", "alternate", "published_source", [ZANK_CRIMSON]),
        ],
        "authority_sources": [
            ZANK_TOKEN,
            ZANK_SITE,
            ZANK_CRIMSON,
            ZANK_COLOSSAL,
            wikidata("Q108764522", "photographer, Instagram benzank"),
        ],
        "summary": "Ben Zank stages pictures on location in which a figure's face is hidden by a plant, an object or the ground itself, turning ordinary streets and landscapes into scenes of isolation. Urban Anomalies gathers nearly a decade of this work.",
        "areas": ["staged photography", "surreal portraiture", "self-portraiture"],
        "practice_sources": [ZANK_SITE, ZANK_CRIMSON, ZANK_COLOSSAL],
        "holdings": [],
    },
    {
        "key": "matthew-porter",
        "art": "6529NM-ART-0104",
        "agt": "6529NM-AGT-0104",
        "agent_kind": "PERSON",
        "label": "Matthew Porter",
        "slug": "matthew-porter",
        "authority_status": "established",
        "names": [
            ("Matthew Porter", "preferred", "published_source", [PORTER_APERTURE, PORTER_VERSE]),
            ("Matthew Porter", "source_label", "wave", [PROPOSAL]),
            ("Porter, Matthew", "alternate", "authority_record", [ulan("500524788", "American photographer, born 1975 in State College")]),
        ],
        "authority_sources": [
            PORTER_VERSE,
            PORTER_APERTURE,
            PORTER_XIPPAS,
            PROPOSAL,
            ulan("500524788", "American photographer, born 1975 in State College"),
            wikidata("Q133617292", "born 1975 in State College, photographer"),
        ],
        "summary": "Matthew Porter builds photographs by montage, studio models and digital work. His long series of airborne muscle cars, published as The Heights, sets scale models in mid-air over streets in San Francisco and Los Angeles, each picture a freeze-frame from an imagined 1970s car chase.",
        "areas": ["constructed photography", "montage", "the American West"],
        "practice_sources": [PORTER_APERTURE, PORTER_XIPPAS, PORTER_VERSE],
        "holdings": [
            holding("The Metropolitan Museum of Art", "New York", "110 Junction, 2010, 2012.274", "https://www.metmuseum.org/art/collection/search/302427"),
        ],
    },
    {
        "key": "summer-wagner",
        "art": "6529NM-ART-0105",
        "agt": "6529NM-AGT-0105",
        "agent_kind": "PERSON",
        "label": "Summer Wagner",
        "slug": "summer-wagner",
        "authority_status": "provisional",
        "names": [
            ("Summer Wagner", "preferred", "artist_statement", [WAGNER_SITE, WAGNER_COLLECTIONS]),
            ("Summer Wagner", "source_label", "wave", [PROPOSAL]),
        ],
        "authority_sources": [PROPOSAL, WAGNER_SITE, WAGNER_COLLECTIONS, WAGNER_INT],
        "summary": "Summer Wagner stages photographs on location, often with the nude figure in the landscapes of the post-industrial Midwest, using long exposures, practical effects and colour grading. She began photographing in 2020 and first released her work as NFTs on Foundation in October 2021.",
        "areas": ["staged photography", "the figure in landscape", "the American Midwest"],
        "practice_sources": [WAGNER_SITE, WAGNER_COLLECTIONS, WAGNER_INT],
        "holdings": [],
    },
    {
        "key": "maria-lax",
        "art": "6529NM-ART-0106",
        "agt": "6529NM-AGT-0106",
        "agent_kind": "PERSON",
        "label": "Maria Lax",
        "slug": "maria-lax",
        "authority_status": "provisional",
        "names": [
            ("Maria Lax", "preferred", "published_source", [LAX_OPEN_DOORS, LAX_SETANTA]),
            ("Maria Lax", "source_label", "wave", [PROPOSAL]),
        ],
        "authority_sources": [PROPOSAL, LAX_TOKEN, LAX_OPEN_DOORS, LAX_SETANTA, LAX_FUJIFILM],
        "summary": "Maria Lax photographs at night with coloured light and long exposures, joining her pictures to archives and folklore. Some Kind of Heavenly Fire returns to the UFO sightings reported around her hometown in northern Finland, recorded in a book by her grandfather.",
        "areas": ["staged photography", "night photography", "folklore and archive"],
        "practice_sources": [LAX_OPEN_DOORS, LAX_SETANTA, LAX_FUJIFILM],
        "holdings": [],
    },
]


def study_path(artist: dict[str, Any]) -> str:
    return f"{STUDY_ROOT}/{artist['slug']}-artist-practice.md"


def identity_source_key(artist: dict[str, Any]) -> str:
    return f"{LOT}:artist:{artist['key']}"


def record_ids() -> set[str]:
    return {artist[kind] for artist in ARTISTS for kind in ("art", "agt")}


def add_records(m, records, relation_indexes, used_relation_keys, identity_inventory, review_arguments=None):
    """Append the B01 review scope without changing any earlier record."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    at = CONSTRUCTED_AT
    indexes = m.identity_binding_indexes(identity_inventory)
    slug_rows = {row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])}

    def ev(source: Source) -> dict[str, Any]:
        label, uri, observed_at, evidence_class = source
        return m.evidence(label, uri, observed_at, evidence_class)

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly B01 projection path: {relative}")
        payload.update(created_at=at, constructor={"id": ACTOR, "role": "constructor", "observed_at": at})
        records[relative] = m.finalize(payload, relative, **args)

    decision = ev(DECISION)
    for artist in ARTISTS:
        source_key = identity_source_key(artist)
        for entity_type, field in (("AGENT", "agt"), ("ARTIST", "art")):
            bound = indexes[entity_type].get(source_key)
            if bound != artist[field]:
                raise ValueError(f"Assembly B01 {entity_type} binding for {source_key!r} is {bound!r}, expected {artist[field]!r}")
        study = m.evidence(f"{artist['label']} artist-practice study", study_path(artist), at, "E")
        authority_evidence = [ev(source) for source in artist["authority_sources"]]
        practice_evidence = [study, *(ev(source) for source in artist["practice_sources"]), *(ev(source) for source in artist["holdings"])]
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
            raise ValueError(f"Assembly B01 slug inventory row missing or different for {artist['art']}")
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
