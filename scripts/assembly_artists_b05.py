"""Assembly Collection artist batch B05 in the Museum public entity projection.

The seven artists of batch B05 (documentary, place and history) from accession
lot 6529NM.2026.007 each receive one AGENT and one ARTIST entity. The ARTIST
profile cites the Museum's artist-practice study for that artist and, as
class-D practice evidence, each public collection that holds the artist's work,
labelled as the line a visitor reads; the AGENT profile carries the
identity evidence and name variants. Work entities and
ARTIST_CREATES_WORK relations belong to the object records for the lot.

These records are an independently constructed addition. They stay
review-pending until a reviewer approves this exact addition, while the
earlier published graph keeps its own review binding.
"""

from __future__ import annotations

import hashlib
from typing import Any

ACTOR = "claude-code-task:assembly-artists-b05-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T14:20:00Z"
RESEARCH_AT = "2026-11-29T14:15:00Z"
RECORD_VERSION = "1.0.0"
LOT = "6529NM.2026.007"
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
WAVE_DECISION_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
WAVE_OBSERVED_AT = "2026-11-29T13:24:43.051Z"
GITHUB = "https://github.com/6529-Collections/6529networkmuseum/blob/main/"


def _source(label: str, uri: str, evidence_class: str, notes: str | None = None, observed_at: str = RESEARCH_AT) -> dict[str, Any]:
    ref: dict[str, Any] = {"label": label, "uri": uri, "observed_at": observed_at, "evidence_class": evidence_class}
    if notes:
        ref["notes"] = notes
    return ref


def _holding(label: str, record_note: str, uri: str, observed_at: str) -> dict[str, Any]:
    """A public collection holding: class D, sourced to the institution's own page.

    The label is the line a visitor reads, "Institution, City: Title", with the
    city only where the name does not give it. The note opens with "Public
    collection holding" and carries the holder's object number, the kind of
    page and any count, for the Record layer (docs/public-entity-ontology.md).
    """
    return _source(label, uri, "D", f"Public collection holding; {record_note}", observed_at=observed_at)


AGENT_ONLY = {"agent_only": True}

WAVE = _source("The 6529 Network’s vote of 6 November 2026 for the gift of The Assembly Collection; the proposal names the artist", WAVE_DECISION_URL, "B", observed_at=WAVE_OBSERVED_AT)

# Each entry: identity keys and IDs, the study file, the practice summary, the
# name variants with their evidence, and the identity and authority evidence.
ARTISTS: list[dict[str, Any]] = [
    {
        "key": "cristina-de-middel",
        "label": "Cristina de Middel",
        "agent": "6529NM-AGT-0140",
        "artist": "6529NM-ART-0140",
        "summary": "Cristina de Middel worked as a press photographer in Spain before she began retelling documented stories in images she stages herself. The Afronauts (2012) restages a Zambian plan of 1964 to send a crew to the moon; the Museum holds five of its photographs, among them THE PARADE and HAMBA.",
        "areas": ["documentary photography", "staged photography", "photobooks"],
        "names": [
            ("Cristina de Middel", "preferred", "published_source", [
                _source("Magnum Photos photographer profile", "https://www.magnumphotos.com/photographer/cristina-de-middel/", "B"),
                _source("Tate artist record", "https://www.tate.org.uk/art/artists/cristina-de-middel-20458", "D"),
                WAVE,
            ]),
            ("Cristina De Middel", "alternate", "artist_statement", AGENT_ONLY, [
                _source("Artist curriculum vitae", "https://lademiddel.com/wp-content/uploads/2026/07/CV_Cristina-De-Middel.0226.ENGLISH-.pdf", "B"),
            ]),
            ("Cristina De Middel", "source_label", "published_source", AGENT_ONLY, [
                _source("Artist credit in the token text of HAMBA from THE AFRONAUTS", "https://arweave.net/Ob7Z9WgK0JaqYAJdsqAq7iMoAuXkte0hBWrnmPlaXsA", "B"),
            ]),
            ("Cristina de Middel Puch", "alternate", "published_source", [
                _source("Spanish Ministry of Culture, Gold Medals for Merit in the Fine Arts 2024", "https://www.cultura.gob.es/actualidad/2024/12/241223-cmin-medallas-bellas-artes.html", "D"),
            ]),
        ],
        "identity": [
            _source("Artist website", "https://lademiddel.com/about", "B"),
            _source("Magnum Photos photographer profile", "https://www.magnumphotos.com/photographer/cristina-de-middel/", "B"),
            WAVE,
        ],
        "holdings": [
            _holding('Deutsche Börse Photography Foundation, Frankfurt am Main: HAMBA, JAMBO and YINQABA', 'collection artist page, c-prints dated 2012', 'https://www.deutscheboersephotographyfoundation.org/en/collect/artists/cristina-de-middel.php', '2026-11-29T14:05:00Z'),
            _holding('Tate, London: 46 works', 'collection artist page, 46 works', 'https://www.tate.org.uk/art/artists/cristina-de-middel-20458', '2026-11-29T14:05:00Z'),
        ],
        "authority_links": [
            _source("Wikidata Q16215220", "https://www.wikidata.org/wiki/Q16215220", "D",
                    "Matched by birth year 1975, birthplace Alicante, occupation photographer and Tate artist ID 20458. No Getty ULAN record found."),
        ],
    },
    {
        "key": "poulomi-basu",
        "label": "Poulomi Basu",
        "agent": "6529NM-AGT-0141",
        "artist": "6529NM-ART-0141",
        "summary": "Poulomi Basu photographs violence against women and against land in India and Nepal, and has carried that work into film and virtual reality. Centralia, made over ten years in the forests of central and eastern India, follows the war there between Maoist guerrillas and the Indian state; the Museum holds Centralia #7, a landscape of smoking spoil heaps.",
        "areas": ["documentary photography", "staged photography", "film and virtual reality"],
        "names": [
            ("Poulomi Basu", "preferred", "published_source", [
                _source("Rencontres d'Arles artist page", "https://www.rencontres-arles.com/en/poulomi-basu", "D"),
                _source("Dewi Lewis Publishing, Centralia", "https://www.dewilewis.com/products/centralia", "B"),
                WAVE,
            ]),
            ("Poulomi Basu", "source_label", "published_source", [
                _source("Release text of Centralia #7", "https://api.opensea.io/api/v2/metadata/ethereum/0x495f947276749Ce646f68AC8c248420045cb7b5e/80141737210111839928667523403933295145384279437019335330195524798370386280449", "B"),
            ]),
        ],
        "identity": [
            _source("Artist website", "https://www.poulomibasu.com/about", "B"),
            _source("Victoria and Albert Museum collection record", "https://collections.vam.ac.uk/item/O1712507/", "D"),
            WAVE,
        ],
        "holdings": [
            _holding('Autograph, London: Fireflies', 'published accession of 22 works, June 2021', 'https://autograph.org.uk/exhibitions/poulomi-basu-fireflies', '2026-11-29T14:10:00Z'),
            _holding('Victoria and Albert Museum, London: #2, from the series ‘Centralia’', 'PH.2012-2022', 'https://collections.vam.ac.uk/item/O1712507/', '2026-11-29T14:05:00Z'),
        ],
        "authority_links": [
            _source("Wikidata Q107526649", "https://www.wikidata.org/wiki/Q107526649", "D",
                    "Matched by birth year 1983, Indian citizenship, occupation photographer and official website poulomibasu.com. No Getty ULAN record found."),
        ],
    },
    {
        "key": "kris-graves",
        "label": "Kris Graves",
        "agent": "6529NM-AGT-0142",
        "artist": "6529NM-ART-0142",
        "summary": "Kris Graves photographs American monuments and the places where Black men were killed by police, and publishes photobooks through Kris Graves Projects, which he founded in 2009. The Museum holds four of his monument photographs from 2020, among them the marker for Stonewall Jackson’s arm at Locust Grove, Virginia.",
        "areas": ["documentary photography", "landscape and the built environment", "publishing"],
        "names": [
            ("Kris Graves", "preferred", "artist_statement", [
                _source("Artist website", "https://www.krisgraves.com/info", "B"),
                _source("Cleveland Museum of Art collection record", "https://www.clevelandart.org/art/2021.106", "D"),
                WAVE,
            ]),
            ("Kris Graves", "source_label", "published_source", [
                _source("Artist credit in the token text of Privileged Mediocrity – The Arm of Stonewall Jackson", "ipfs://QmSwz9nSccSzoekF6AZFEMeB4hi8dDS2zigKXA8mXETiFg/11", "B"),
            ]),
        ],
        "identity": [
            _source("Artist website", "https://www.krisgraves.com/info", "B"),
            _source("Kris Graves Projects", "https://www.krisgravesprojects.com/info", "B"),
            WAVE,
        ],
        "holdings": [
            _holding('The Cleveland Museum of Art: American Monuments', '2021.106', 'https://www.clevelandart.org/art/2021.106', '2026-11-29T14:05:00Z'),
            # Named in the biography in Assembly's catalogue; the Getty's collection data, read at 20:29 UTC.
            _holding('The J. Paul Getty Museum, Los Angeles: Self-portrait at Stonewall Jackson Shrine, Woodford, Virginia', '2021.64.8; negative 2020, print 2021; 16 works by Graves on 29 November 2026', 'https://www.getty.edu/art/collection/object/10NKHQ', '2026-11-29T20:29:00Z'),
        ],
        "authority_links": [
            _source("Wikidata Q85104376", "https://www.wikidata.org/wiki/Q85104376", "D",
                    "Matched by birth year 1982, birthplace New York City and occupation photographer. No Getty ULAN record found."),
        ],
    },
    {
        "key": "michael-christopher-brown",
        "label": "Michael Christopher Brown",
        "agent": "6529NM-AGT-0143",
        "artist": "6529NM-ART-0143",
        "summary": "Michael Christopher Brown photographed the 2011 Libyan uprising on an iPhone and published the pictures in Libyan Sugar (2016). He lived in Cuba in 2015 and 2016; the Museum holds three photographs from a numbered Cuba series he released as tokens in 2021.",
        "areas": ["documentary photography", "photojournalism", "artist books"],
        "names": [
            ("Michael Christopher Brown", "preferred", "artist_statement", [
                _source("Artist website", "https://michaelchristopherbrown.com/info", "B"),
                _source("International Center of Photography, Infinity Awards 2017", "https://www.icp.org/infinity-awards/michael-christopher-brown", "D"),
            ]),
            ("Michael Christopher Brown", "source_label", "wave", [WAVE]),
        ],
        "identity": [
            _source("Artist website", "https://michaelchristopherbrown.com/info", "B"),
            _source("michaelchristopherbrown.eth, the Ethereum name of the address that issued the three works", "https://etherscan.io/name-lookup-search?id=michaelchristopherbrown.eth", "A"),
            WAVE,
        ],
        "holdings": [],
        "authority_links": [
            _source("Wikidata Q28828792", "https://www.wikidata.org/wiki/Q28828792", "D",
                    "Matched by occupation photographer, education at Ohio University and official website michaelchristopherbrown.com. No Getty ULAN record found."),
        ],
    },
    {
        "key": "kiliii-yuyan",
        "label": "Kiliii Yuyan",
        "agent": "6529NM-AGT-0144",
        "artist": "6529NM-ART-0144",
        "summary": "Kiliii Yuyan, a photographer of Hèzhé (Nanai) and Chinese descent, built skin-on-frame kayaks for about twenty years and began photographing in Alaska while learning to sew sealskin boats from Iñupiaq elders in Utqiaġvik. National Geographic published his story on the town’s whaling crews in 2018. The Museum holds his photograph of a captive gyrfalcon in Nome, Alaska, from the series Rumors of Arctic Belonging.",
        "areas": ["documentary photography", "Indigenous communities and conservation", "the Arctic"],
        "names": [
            ("Kiliii Yuyan", "preferred", "artist_statement", [
                _source("Artist website", "https://www.kiliii.com/sitemap.xml", "B"),
                WAVE,
            ]),
            ("Kiliii Yuyan", "source_label", "published_source", [
                _source("Artist credit in the token text of Rumors of Arctic Belonging – Captive Gyrfalcon, Nome, Alaska", "ipfs://QmVZicoUGtAv47hcYD7hyWGRLBUeumb17okcqBPGNvRPeq/13", "B"),
            ]),
            ("Kiliii Yüyan", "alternate", "published_source", [
                _source("National Geographic Society, explorer profile", "https://www.nationalgeographic.com/impact/article/kiliii-yuyan-explorer-story", "D"),
                _source("Amon Carter Museum of American Art, artist page", "https://www.cartermuseum.org/artists/kiliii-yuyan", "D"),
            ]),
        ],
        "identity": [
            _source("National Geographic Society, explorer profile", "https://www.nationalgeographic.com/impact/article/kiliii-yuyan-explorer-story", "D"),
            _source("Amon Carter Museum of American Art, artist page", "https://www.cartermuseum.org/artists/kiliii-yuyan", "D"),
            WAVE,
        ],
        "holdings": [],
        "authority_links": [
            _source("Amon Carter Museum of American Art, artist page", "https://www.cartermuseum.org/artists/kiliii-yuyan", "D",
                    "Birth year 1979 and heritage as published by the museum. No Wikidata item or Getty ULAN record found."),
        ],
    },
    {
        "key": "joey-l",
        "label": "Joey L",
        "agent": "6529NM-AGT-0145",
        "artist": "6529NM-ART-0145",
        "summary": "Joey L, a Canadian-born photographer and director based in Brooklyn, has photographed in Ethiopia since he was a teenager, in portraits and in a short film made with Daasanach and Hamar people. The Museum holds Ahemed at Dallol, his photograph of a navigator crossing the sulphur springs of Dallol in Ethiopia’s Afar Region.",
        "areas": ["portrait photography", "documentary photography", "film"],
        "names": [
            ("Joey L", "preferred", "published_source", [
                _source("Artist credit in the token text of Ethiopia – Ahemed at Dallol", "ipfs://QmTdbTBmM6LwugV57uzoVdv5DzdxuqSuUQrLXYCUEpQoJv/22", "B"),
            ]),
            ("Joey L.", "alternate", "published_source", [
                _source("Sudest57 photographer page", "https://sudest57.com/en/photographers/joey-l-photographer/", "B"),
                _source("CreativeLive instructor page", "https://www.creativelive.com/instructor/joey-l", "D"),
            ]),
            ("Joey Lawrence", "alternate", "wave", [WAVE]),
            ("Joey Lawrence", "alternate", "authority_record", [
                _source("Wikidata Q6214445", "https://www.wikidata.org/wiki/Q6214445", "D"),
            ]),
        ],
        "identity": [
            _source("Sudest57 photographer page", "https://sudest57.com/en/photographers/joey-l-photographer/", "B"),
            _source("CreativeLive instructor page", "https://www.creativelive.com/instructor/joey-l", "D"),
            WAVE,
        ],
        "holdings": [],
        "authority_links": [
            _source("Wikidata Q6214445", "https://www.wikidata.org/wiki/Q6214445", "D",
                    "Label Joey Lawrence with alias Joey L; matched by Canadian nationality, occupation photographer and official website joeyl.com. No Getty ULAN record found."),
        ],
    },
    {
        "key": "pietro-paolini",
        "label": "Pietro Paolini",
        "agent": "6529NM-AGT-0146",
        "artist": "6529NM-ART-0146",
        "summary": "Pietro Paolini, a Florentine photographer and a founder of the collective TerraProject, photographed Bolivia under Evo Morales, Ecuador under Rafael Correa and Venezuela around the death of Hugo Chávez between 2009 and 2014, and gathered the work in Buscando a Bolívar (2019). The Museum holds his 2010 view of La Paz from the Bolivian part.",
        "areas": ["documentary photography", "collective practice", "photobooks"],
        "names": [
            ("Pietro Paolini", "preferred", "published_source", [
                _source("TerraProject, About", "https://www.terraproject.net/about/", "B"),
                _source("World Press Photo, 2012 Photo Contest", "https://www.worldpressphoto.org/collection/photo-contest/2012/pietro-paolini/1", "D"),
                _source("Editorial RM, Buscando a Bolívar", "https://www.editorialrm.com/en/catalog/buscando-a-bolivar", "B"),
            ]),
        ],
        "identity": [
            _source("TerraProject, About", "https://www.terraproject.net/about/", "B"),
            _source("TerraProject, Bolivianas, with a link to the Foundation collection", "https://www.terraproject.net/works/bolivianas/", "B"),
            _source("Token text of Buscando a Bolívar – Bolivia#03, with Paolini’s account of the journey", "ipfs://QmaitPvmpLQ6KKz6o8NaEwbKV2fA9PraUwEna2nStD7tu7/metadata.json", "B"),
        ],
        "holdings": [],
        "authority_links": [
            _source("Wikidata Q133622471", "https://www.wikidata.org/wiki/Q133622471", "D",
                    "Matched by birth year 1981, occupation photographer and work location Florence. Getty ULAN 500005439 and Wikidata Q774078 describe the painter Pietro Paolini (1603-1681), a different person. No Getty ULAN record found for the photographer."),
        ],
    },
]

CONSTRUCTED_RECORD_IDS = frozenset(
    record_id for item in ARTISTS for record_id in (item["agent"], item["artist"])
)


def study_path(item: dict[str, Any]) -> str:
    return f"{STUDY_ROOT}/{item['key']}-artist-practice.md"


def add_records(
    m: Any,
    records: dict[str, dict[str, Any]],
    relation_indexes: dict[str, str],
    used_relation_keys: set[str],
    identity_inventory: dict[str, Any],
    review_arguments: dict[str, Any] | None = None,
) -> None:
    """Append the batch's AGENT and ARTIST records to the projection.

    The batch adds no relations; ``relation_indexes`` and ``used_relation_keys``
    keep the signature shared by the other separately reviewed scopes.
    """

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    indexes = m.identity_binding_indexes(identity_inventory)
    slugs = {row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])}

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"duplicate Assembly B05 projection path: {relative}")
        payload.update(
            created_at=CONSTRUCTED_AT,
            observed_at=CONSTRUCTED_AT,
            record_version=RECORD_VERSION,
            constructor={"id": ACTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT},
        )
        records[relative] = m.finalize(payload, relative, **args)

    def bound(entity_type: str, item: dict[str, Any], expected: str) -> str:
        entity_id = indexes.get(entity_type, {}).get(f"{LOT}:artist:{item['key']}")
        if entity_id != expected:
            raise ValueError(f"Assembly B05 identity binding mismatch for {entity_type} {item['key']}: {entity_id!r}")
        return entity_id

    for item in ARTISTS:
        agent_id = bound("AGENT", item, item["agent"])
        artist_id = bound("ARTIST", item, item["artist"])
        slug_row = slugs.get(artist_id)
        if slug_row is None or slug_row.get("public_slug") != item["key"] or slug_row.get("preferred_label") != item["label"]:
            raise ValueError(f"Assembly B05 public slug inventory mismatch for {artist_id}")
        path = study_path(item)
        digest = hashlib.sha256((m.ROOT / path).read_bytes()).hexdigest()
        study = {
            "label": f"{item['label']} artist-practice study",
            "uri": GITHUB + path,
            "sha256": f"sha256:{digest}",
            "observed_at": CONSTRUCTED_AT,
            "evidence_class": "E",
        }
        # A variant marked AGENT_ONLY (a change of case, for example) stays a
        # search key on the AGENT authority and is not printed with the artist.
        agent_variants: list[dict[str, Any]] = []
        artist_variants: list[dict[str, Any]] = []
        for value, role, kind, *rest in item["names"]:
            flags = rest[0] if len(rest) == 2 else {}
            refs = rest[-1]
            variant = {"value": value, "variant_role": role, "source_kind": kind, "evidence_refs": refs}
            agent_variants.append(variant)
            if not flags.get("agent_only"):
                artist_variants.append(variant)
        identity = list(item["identity"])
        authority_links = list(item["authority_links"])

        agent_relative, agent_payload = m.entity(
            agent_id, "AGENT", item["label"], None, None, CONSTRUCTED_AT,
            {
                "profile_type": "AGENT",
                "agent_kind": "PERSON",
                "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": identity + authority_links},
                "name_variants": agent_variants,
                "role_contexts": ["artist", "photographer"],
            },
            [artist_id], identity, reviewed=args.get("reviewed", False),
        )
        finish(agent_relative, agent_payload)

        artist_relative, artist_payload = m.entity(
            artist_id, "ARTIST", item["label"], item["key"], slug_row["canonical_route"], CONSTRUCTED_AT,
            {
                "profile_type": "ARTIST",
                "authority": {"authority_status": "established", "authority_record_ids": [agent_id], "evidence_refs": [study, *authority_links]},
                "practice": {"summary": item["summary"], "areas": item["areas"], "evidence_refs": [study, *item["holdings"]]},
                "name_variants": artist_variants,
            },
            [agent_id], [study, *identity], reviewed=args.get("reviewed", False),
        )
        finish(artist_relative, artist_payload)
