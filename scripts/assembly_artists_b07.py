"""Assembly Collection artist batch B07: one AGENT and one ARTIST per artist.

Lot 6529NM.2026.007, artist batch B07 (moving image, sound and process). The
records form their own review scope: they are constructed review-pending and
leave every earlier review binding unchanged. Work relations come from the
object records of the lot and are not asserted here.
"""

from __future__ import annotations

from typing import Any

ACTOR = "claude-task:assembly-artists-b07-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T14:15:00Z"
LOT = "6529NM.2026.007"
DECISION_ID = "6529NM-GOV-1623969"
DECISION_PATH = f"records/governance/{DECISION_ID}.json"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
ROLE_CONTEXT = "Artist of works in The Assembly Collection, Gift of punk6529, 2026"
HOLDING_NOTE_PREFIX = "Public collection holding"

# Each artist: reserved IDs, kind, labels, authority, name variants, practice,
# public-collection holdings and the outside sources behind them. A holding is
# practice evidence (class D) sourced to the institution's own collection page,
# labelled and noted as docs/public-entity-ontology.md sets out. Evidence
# classes follow the record model: B for the artist's or issuer's own
# statement, D for third-party sources, authority files and collection pages,
# E for the Museum's study, A for chain records.
ARTISTS: list[dict[str, Any]] = [
    {
        "key": "yatreda",
        "art": "6529NM-ART-0160",
        "agt": "6529NM-AGT-0160",
        "agent_kind": "COLLECTIVE",
        "label": "Yatreda",
        "slug": "yatreda",
        "authority_status": "provisional",
        "names": [
            ("Yatreda", "preferred", "artist_statement", [("Yatreda biography", "https://yatreda.com/bio", "B")]),
            ("ያጥሬዳ", "alternate", "artist_statement", [("Yatreda biography", "https://yatreda.com/bio", "B")]),
            ("Yatreda", "source_label", "wave", [("Museum Wave decision 1623969", DECISION_PATH, "B"), ("Contract name ANDROMEDA OF AETHIOPIA VOL II by Yatreda, contract of eip155:1/erc721:0xa2830b0519ab246a52a85ba09cf0f11f36b105db/461", "https://etherscan.io/address/0xa2830b0519ab246a52a85ba09cf0f11f36b105db", "A")]),
        ],
        "authority_sources": [
            ("Yatreda biography: family-based collective led by its founder Kiya Tadele", "https://yatreda.com/bio", "B"),
            ("Strong Hair series page", "https://yatreda.com/strong-hair", "B"),
            ("Strong Hair collection contract, contract of eip155:1/erc721:0xfe30433e45f10cb9210dc5f3f12f7ba15a65fd18/89", "https://etherscan.io/address/0xfe30433e45f10cb9210dc5f3f12f7ba15a65fd18", "A"),
        ],
        "summary": "Yatreda, a family collective of Ethiopian artists led by its founder, Kiya Tadele, films costumed sitters in slow black-and-white portraits drawn from Ethiopian history and legend. The camera turns around each sitter or holds still for half a minute or more.",
        "areas": ["motion portraiture", "film and digital art", "Ethiopian history and legend", "sculpture"],
    },
    {
        "key": "diana-sinclair",
        "art": "6529NM-ART-0161",
        "agt": "6529NM-AGT-0161",
        "agent_kind": "PERSON",
        "label": "Diana Sinclair",
        "slug": "diana-sinclair",
        "authority_status": "provisional",
        "names": [
            ("Diana Sinclair", "preferred", "artist_statement", [("Diana Sinclair, Info", "https://dianasinclair.com/info/", "B"), ("PLATO artist page", "https://www.platogallery.com/diana-sinclair", "D")]),
            ("Diana Sinclair", "source_label", "wave", [("Museum Wave decision 1623969", DECISION_PATH, "B")]),
        ],
        "authority_sources": [
            ("Diana Sinclair, Info", "https://dianasinclair.com/info/", "B"),
            ("Fortune NFTy 50 entry giving her wallet as dianaesinclair.eth", "https://fortune.com/nfty-50/2021/diana-sinclair/", "D"),
            ("Foundation token eip155:1/erc721:0x3b3ee1931dc30c1957379fac9aba94d1c48a5405/71666, minted to dianaesinclair.eth", "https://etherscan.io/nft/0x3b3ee1931dc30c1957379fac9aba94d1c48a5405/71666", "A"),
        ],
        "summary": "Diana Sinclair, born in 2004, has made water her subject since 2020, from her first photographs of a young man standing thigh-deep in it to cyanotypes and a pool-tile sculpture about segregated swimming pools. Reimagining Black Gold (2021), in the Museum, returns to that first series as a short video loop.",
        "areas": ["photography", "video and generative image", "cyanotype and installation", "Black diaspora histories"],
    },
    {
        "key": "misha-de-ridder",
        "art": "6529NM-ART-0162",
        "agt": "6529NM-AGT-0162",
        "agent_kind": "PERSON",
        "label": "Misha de Ridder",
        "slug": "misha-de-ridder",
        "authority_status": "provisional",
        "names": [
            ("Misha de Ridder", "preferred", "artist_statement", [("Misha de Ridder, CV", "https://www.mishaderidder.com/cv.html", "B")]),
            ("Misha de Ridder", "source_label", "wave", [("Museum Wave decision 1623969", DECISION_PATH, "B")]),
        ],
        "authority_sources": [
            ("Misha de Ridder, CV, born 1971 in Alkmaar; keyword feral mimesis", "https://www.mishaderidder.com/cv.html", "B"),
            ("Wikidata Q1815698, born 1971 in Alkmaar, photographer", "https://www.wikidata.org/wiki/Q1815698", "D"),
            ("Nieuwe Instituut, Imagine The Earth Is Your Lover, participant list", "https://nieuweinstituut.nl/en/events/imagine-earth-your-lover", "D"),
            ("Foundation token eip155:1/erc721:0x3b3ee1931dc30c1957379fac9aba94d1c48a5405/33877, minted by feralmimesis.eth", "https://etherscan.io/nft/0x3b3ee1931dc30c1957379fac9aba94d1c48a5405/33877", "A"),
        ],
        "summary": "Misha de Ridder, born in Alkmaar in 1971, photographs dunes, chalk cliffs and open country on film with a large-format field camera, waiting until the light makes a place look unreal. His film water makes us wet, in the Museum, holds for one minute on sunlight in shallow running water.",
        "areas": ["landscape photography", "moving image", "photobooks", "protocol art"],
    },
    {
        "key": "devendra-banhart",
        "art": "6529NM-ART-0163",
        "agt": "6529NM-AGT-0163",
        "agent_kind": "PERSON",
        "label": "Devendra Banhart",
        "slug": "devendra-banhart",
        "authority_status": "provisional",
        "names": [
            ("Devendra Banhart", "preferred", "published_source", [("Serralves exhibition page", "https://serralves.pt/en/ciclo-serralves/2011-devendra-banhart-offering-cloud-of-scattered-genitalia", "D"), ("SFMOMA artist record", "https://www.sfmoma.org/artist/Devendra_Banhart/", "D")]),
            ("Devendra Banhart", "source_label", "wave", [("Museum Wave decision 1623969", DECISION_PATH, "B")]),
        ],
        "authority_sources": [
            ("Wikidata Q223443, born 1981 in Houston, draftsperson", "https://www.wikidata.org/wiki/Q223443", "D"),
            ("Serralves, born 1981 in Houston", "https://serralves.pt/en/ciclo-serralves/2011-devendra-banhart-offering-cloud-of-scattered-genitalia", "D"),
            ("Foundation token eip155:1/erc721:0x3b3ee1931dc30c1957379fac9aba94d1c48a5405/24006 and the minting wallet's Foundation transfers", "https://eth.blockscout.com/api/v2/addresses/0x27af2b4c00b8db10a0a7025dedbd31d2b83eb813/token-transfers?type=ERC-721&token=0x3B3ee1931Dc30C1957379FAc9aba94D1C48a5405", "A"),
        ],
        "holdings": [
            # institution (its published form), city where the name does not give it,
            # work title, object number or page type, collection page, observed at
            ("San Francisco Museum of Modern Art", None, "Banded King Snake and Thunder Maiden", "2007.181", "https://www.sfmoma.org/artwork/2007.181/", "2026-11-29T13:55:00Z"),
        ],
        "summary": "Devendra Banhart, born in Houston in 1981, has drawn and painted beside his music for more than two decades, borrowing forms from thangka painting and ukiyo-e prints. Crystal Scum (2021), in the Museum, animates a photograph of a mat of algae and sets it to a score.",
        "areas": ["drawing and painting", "poetry", "music", "animated image with sound"],
    },
    {
        "key": "reuben-wu",
        "art": "6529NM-ART-0164",
        "agt": "6529NM-AGT-0164",
        "agent_kind": "PERSON",
        "label": "Reuben Wu",
        "slug": "reuben-wu",
        "authority_status": "established",
        "names": [
            ("Reuben Wu", "preferred", "artist_statement", [("Reuben Wu, About", "https://www.reubenwu.com/about", "B"), ("Aeroglyph Variations #49 metadata, Artist attribute, eip155:1/erc721:0x13871d86f4b1641caee7540439de13c5725e6d31/200049", "https://arweave.net/XY3I4odr_J46UrHmKlSqv6HTNuM-XuszsGIGwhYmK1Y/200049", "B")]),
            ("Reuben Wu", "source_label", "wave", [("Museum Wave decision 1623969", DECISION_PATH, "B")]),
        ],
        "authority_sources": [
            ("Reuben Wu, About", "https://www.reubenwu.com/about", "B"),
            ("Obscura, Aeroglyph Variations", "https://obscura.io/curated/reuben-wu", "B"),
            ("Wikidata Q11301458, photographer, member of Ladytron", "https://www.wikidata.org/wiki/Q11301458", "D"),
        ],
        "summary": "Reuben Wu lights remote landscapes with lamps carried by drones and records the lit land and the light's path in long exposures. His Aeroglyph Variations, photographed in December 2021, keep one view of a sandstone pillar in New Mexico while the hour and the lines of light above it change.",
        "areas": ["landscape photography", "drone-carried light", "long exposure", "serial photography"],
    },
    {
        "key": "akosua-viktoria-adu-sanyah",
        "art": "6529NM-ART-0165",
        "agt": "6529NM-AGT-0165",
        "agent_kind": "PERSON",
        "label": "Akosua Viktoria Adu-Sanyah",
        "slug": "akosua-viktoria-adu-sanyah",
        "authority_status": "established",
        "names": [
            ("Akosua Viktoria Adu-Sanyah", "preferred", "artist_statement", [("Akosua Viktoria Adu-Sanyah, About", "https://akosuaviktoria.com/about", "B"), ("Behold The Ocean credits", "https://www.beholdtheocean.com/why-and-how", "B")]),
            ("Ava Silvery", "pseudonym", "artist_statement", [("Behold The Ocean credits: Ava Silvery / Akosua Viktoria Adu-Sanyah", "https://www.beholdtheocean.com/why-and-how", "B"), ("Contract name Ava Silvery, contract of eip155:1/erc721:0x76501fde1ccb70b2cf4bc25209562b6e4373abb2/4, /18 and /21", "https://etherscan.io/address/0x76501fde1ccb70b2cf4bc25209562b6e4373abb2", "A")]),
            ("Akosua Viktoria A. // Ava Silvery", "source_label", "artist_statement", [("Artist credit in the token text of History, eip155:1/erc721:0x76501fde1ccb70b2cf4bc25209562b6e4373abb2/18", "https://arweave.net/MQxuzxPgPamLT0BSIuHNyHuODpD2O-Lys8YpxswQTIs", "B")]),
        ],
        "authority_sources": [
            ("Akosua Viktoria Adu-Sanyah, About", "https://akosuaviktoria.com/about", "B"),
            ("Behold The Ocean, Chapter 1 work pages No 04, No 18 and No 21", "https://www.beholdtheocean.com/chapter-1", "B"),
            ("Ava Silvery contract created from avasilvery.eth", "https://etherscan.io/tx/0x11342319822564bb078885f12131142858882b88859eaaa28f1e4fe181c303d7", "A"),
            ("Wikidata Q132238695, born 1990, active in Switzerland", "https://www.wikidata.org/wiki/Q132238695", "D"),
        ],
        "summary": "Akosua Viktoria Adu-Sanyah, a German-Ghanaian artist born in 1990 and based in Zurich, prints in the analogue colour darkroom. Behold The Ocean, published under the name Ava Silvery, photographs climate research in the Strait of Magellan and captions the pictures with the scientists' words.",
        "areas": ["analogue photography", "darkroom process", "climate science and the ocean", "installation and the photobook"],
    },
    {
        "key": "ella-barnes",
        "art": "6529NM-ART-0166",
        "agt": "6529NM-AGT-0166",
        "agent_kind": "PERSON",
        "label": "Ella Barnes",
        "slug": "ella-barnes",
        "authority_status": "provisional",
        "names": [
            ("Ella Barnes", "preferred", "artist_statement", [("Ella Barnes, About", "https://www.ellabarnesart.com/about", "B"), ("Verse, Soul Shapes by Ella Barnes", "https://verse.works/series/soul-shapes-by-ella-barnes", "D")]),
        ],
        "authority_sources": [
            ("Ella Barnes, About and CV", "https://www.ellabarnesart.com/-cv-", "B"),
            ("Soul Shapes contract created by ellabarnesart.eth, contract of eip155:1/erc721:0x1ab337d3051e4c2cbb67a98cc477baa0f6c0728b/6", "https://etherscan.io/address/0x1ab337d3051e4c2cbb67a98cc477baa0f6c0728b", "A"),
            ("Desire Path #3 on Soul Shapes", "https://desirepathart.substack.com/p/desire-path-3", "D"),
        ],
        "summary": "Ella Barnes makes cyanotypes without a camera, shaping light with shadows cast by sculpted paper, wire and fabric. She teaches the process and has released her work on the blockchain as scans of physical originals.",
        "areas": ["cyanotype", "cameraless photography", "sculpture and collage", "teaching"],
    },
]


def holding_evidence(artist: dict[str, Any]) -> list[dict[str, Any]]:
    """Public-collection holdings in the format of docs/public-entity-ontology.md."""

    refs = []
    for institution, city, title, record, uri, observed_at in sorted(
        artist.get("holdings", []), key=lambda row: (row[0][4:] if row[0].startswith("The ") else row[0]).casefold()
    ):
        label = institution + (f", {city}" if city else "") + (f": {title}" if title else "")
        notes = HOLDING_NOTE_PREFIX + (f"; {record}" if record else "")
        refs.append({"label": label, "uri": uri, "observed_at": observed_at, "evidence_class": "D", "notes": notes})
    return refs


def study_path(artist: dict[str, Any]) -> str:
    return f"{STUDY_ROOT}/{artist['slug']}-artist-practice.md"


def identity_source_key(artist: dict[str, Any]) -> str:
    return f"{LOT}:artist:{artist['key']}"


def record_ids() -> set[str]:
    return {artist[kind] for artist in ARTISTS for kind in ("art", "agt")}


def add_records(m, records, relation_indexes, used_relation_keys, identity_inventory, review_arguments=None):
    """Append the B07 review scope without changing any earlier record."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    at = CONSTRUCTED_AT
    indexes = m.identity_binding_indexes(identity_inventory)
    slug_rows = {row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])}

    def ev(label: str, source: str, evidence_class: str) -> dict[str, Any]:
        return m.evidence(label, source, at, evidence_class)

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly B07 projection path: {relative}")
        payload.update(created_at=at, constructor={"id": ACTOR, "role": "constructor", "observed_at": at})
        records[relative] = m.finalize(payload, relative, **args)

    decision = ev("Museum Wave decision 1623969, The Assembly Collection", DECISION_PATH, "B")
    for artist in ARTISTS:
        source_key = identity_source_key(artist)
        for entity_type, field in (("AGENT", "agt"), ("ARTIST", "art")):
            bound = indexes[entity_type].get(source_key)
            if bound != artist[field]:
                raise ValueError(f"Assembly B07 {entity_type} binding for {source_key!r} is {bound!r}, expected {artist[field]!r}")
        study = ev(f"{artist['label']} artist-practice study", study_path(artist), "E")
        authority_evidence = [ev(label, uri, cls) for label, uri, cls in artist["authority_sources"]]
        variants = [
            {"value": value, "variant_role": role, "source_kind": kind, "evidence_refs": [ev(label, uri, cls) for label, uri, cls in sources]}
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
            raise ValueError(f"Assembly B07 slug inventory row missing or different for {artist['art']}")
        artist_payload = m.entity(
            artist["art"], "ARTIST", artist["label"], slug_row["public_slug"], slug_row["canonical_route"], at,
            {
                "profile_type": "ARTIST",
                "authority": {"authority_status": artist["authority_status"], "authority_record_ids": [artist["agt"]], "evidence_refs": [study, *authority_evidence]},
                "practice": {"summary": artist["summary"], "areas": artist["areas"], "evidence_refs": [study, *holding_evidence(artist)]},
                "name_variants": variants,
            },
            [*references, artist["agt"]], [study, decision],
            reviewed=args.get("reviewed", False),
        )
        finish(*artist_payload)
