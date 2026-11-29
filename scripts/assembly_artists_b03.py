"""AGENT and ARTIST records for batch B03 of The Assembly Collection (lot 6529NM.2026.007).

Seven photographers: Guy Bourdin, Mona Kuhn, Alberto Rizzo, Amy Elkins, Delphine
Diallo, Amanda Lopez and Kristin-Lee Moolman. Each has one AGENT record (the
person behind the name) and one ARTIST record (the public artist page), and each
ARTIST record cites the artist-practice study under
``records/accessions/6529NM.2026.007/public/artists/``.

The records are an independent addition to the reviewed public graph. They stay
``review_pending`` until an independent reviewer approves them, and the replay
in ``migrate_public_entities.infer_existing_review_arguments`` never promotes
them on its own. Work relations (``ARTIST_CREATES_WORK``) belong to the object
records of the lot and are not written here.
"""

from __future__ import annotations

from typing import Any

import artist_public_collections as apc

CONSTRUCTOR_ID = "claude-task:assembly-artists-b03-2026-11-29"
# Construction time of this projection. Research observations of the public
# web sources below were made earlier the same day.
CONSTRUCTED_AT = "2026-11-29T14:30:00Z"
WEB_OBSERVED_AT = "2026-11-29T14:00:00Z"
STUDY_ROOT = "records/accessions/6529NM.2026.007/public/artists"
GOVERNANCE_PATH = "records/governance/6529NM-GOV-1623969.json"
GOVERNANCE_ID = "6529NM-GOV-1623969"
SOURCE_KEY_PREFIX = "assembly-collection:artist:"


def _web(label: str, uri: str, evidence_class: str = "B") -> dict[str, Any]:
    return {"label": label, "uri": uri, "evidence_class": evidence_class}


# One row per artist. ``token_label`` is the issuer's own metadata naming the
# artist, observed at the harvest time; ``variants`` lists the further name
# forms with the sources that carry them; ``authority_refs`` are external
# authority files matched by a second fact (see the study's "Authority files").
ARTISTS: list[dict[str, Any]] = [
    {
        "key": "guy-bourdin",
        "name": "Guy Bourdin",
        "agent": "6529NM-AGT-0120",
        "artist": "6529NM-ART-0120",
        "agent_kind": "PERSON",
        "authority_status": "established",
        "role_contexts": ["photographer"],
        "token_label": {
            "label": "Artist credit in the published text of Ad Campaign, 1975",
            "uri": "https://arweave.net/AE9ojEH0AQeWjS5ghDYHqoI-XH8ap2XH2hu5yTYEEbY",
            "observed_at": "2026-11-29T13:17:55Z",
        },
        "authority_refs": [
            _web("Getty ULAN 500096087, French photographer, 1928–1991", "https://vocab.getty.edu/page/ulan/500096087", "D"),
            _web("Wikidata Q1029005, born 2 December 1928, died 29 March 1991", "https://www.wikidata.org/wiki/Q1029005", "D"),
        ],
        "variants": [
            ("Guy Louis Banarès", "legal", [_web("The Guy Bourdin Estate, chronology, 1928", "https://www.guybourdin.org/guy-bourdin"), _web("Getty ULAN 500096087", "https://vocab.getty.edu/page/ulan/500096087", "D")]),
            ("Edwin Hallan", "pseudonym", [_web("The Guy Bourdin Estate, chronology, 1953", "https://www.guybourdin.org/guy-bourdin"), _web("Getty ULAN 500096087", "https://vocab.getty.edu/page/ulan/500096087", "D")]),
        ],
        "summary": "Guy Bourdin made fashion photographs as scenes from stories he left unfinished, for French Vogue from 1955 to 1987 and for the shoe company Charles Jourdan from 1965. In the two Charles Jourdan photographs in the gift, of 1975 and 1978, the woman is gone or lies still in the grass, and neither picture shows what happened to her.",
        "areas": ["fashion photography", "advertising photography"],
        "study": "guy-bourdin-artist-practice.md",
        "study_title": "Guy Bourdin: Fashion as Fiction",
    },
    {
        "key": "mona-kuhn",
        "name": "Mona Kuhn",
        "agent": "6529NM-AGT-0121",
        "artist": "6529NM-ART-0121",
        "agent_kind": "PERSON",
        "authority_status": "established",
        "role_contexts": ["photographer"],
        "token_label": {
            "label": "Artist credit in the published text of Bushes and Succulents - Bushes #32",
            "uri": "ipfs://QmQZmKV27YUJTRAvcB2UYiidGQfr6qx4yWTNE8m2o1fAQw/41",
            "observed_at": "2026-11-29T13:17:32Z",
        },
        "authority_refs": [
            _web("Getty ULAN 500344462, Brazilian photographer, born 1969, active in the United States", "https://vocab.getty.edu/page/ulan/500344462", "D"),
            _web("Wikidata Q16205823, born 1969 in São Paulo", "https://www.wikidata.org/wiki/Q16205823", "D"),
        ],
        "variants": [],
        "summary": "Mona Kuhn photographs the nude in natural light, with friends she has known for years, and publishes her series as books. In Bushes & Succulents (2017–18) she set solarized photographs of women beside colour photographs of succulents; the gift holds one of each.",
        "areas": ["the nude", "darkroom solarization"],
        "study": "mona-kuhn-artist-practice.md",
        "study_title": "Mona Kuhn: The Nude Among Friends",
    },
    {
        "key": "alberto-rizzo",
        "name": "Alberto Rizzo",
        "agent": "6529NM-AGT-0122",
        "artist": "6529NM-ART-0122",
        "agent_kind": "PERSON",
        "authority_status": "established",
        "role_contexts": ["photographer"],
        "token_label": {
            "label": "Artist credit in the published text of Rizzo Collection #5",
            "uri": "ipfs://QmXb6QfxJ5faLUgfMUeatNWs7hLCoPfzK5ci8udmffBFT4/72",
            "observed_at": "2026-11-29T13:17:34Z",
        },
        "authority_refs": [
            _web("J. Paul Getty Museum, Alberto Rizzo, Italian, 1931–2004", "https://www.getty.edu/art/collection/person/105QKX", "D"),
            _web("Wikidata Q2831825, fashion photographer, died 9 October 2004 (gives 1932 as birth year)", "https://www.wikidata.org/wiki/Q2831825", "D"),
        ],
        "variants": [],
        "summary": "Alberto Rizzo photographed fashion for New York magazines from 1965 and drew on and cut up his pictures in the darkroom; from the 1980s he made series of street shadows and cut paper. Eye Shadow, a beauty page for Harper's Bazaar, sets a photographed eye inside a drawn face.",
        "areas": ["fashion and beauty photography", "darkroom composites"],
        "study": "alberto-rizzo-artist-practice.md",
        "study_title": "Alberto Rizzo: Photograph and Line",
    },
    {
        "key": "amy-elkins",
        "name": "Amy Elkins",
        "agent": "6529NM-AGT-0123",
        "artist": "6529NM-ART-0123",
        "agent_kind": "PERSON",
        "authority_status": "established",
        "role_contexts": ["photographer"],
        "token_label": {
            "label": "Artist credit in the published text of Anxious Pleasures - 2021_0221",
            "uri": "ipfs://QmQXwTakTM2BGPiCe1fpvxTx4LUJQiyiUSBtnWCktaXS5F/115",
            "observed_at": "2026-11-29T13:17:35Z",
        },
        "authority_refs": [
            _web("Wikidata Q28856401, American photographer, official website amyelkins.com", "https://www.wikidata.org/wiki/Q28856401", "D"),
        ],
        "variants": [],
        "summary": "Amy Elkins has made portraits under conditions that prevented contact: of men serving life and death sentences, whom she knew only by letter, and of herself, every day for a year in lockdown. Anxious Pleasures (2020–21) is a sequence of 377 self-portraits printed as cyanotypes, by sunlight on cotton.",
        "areas": ["portraiture", "cyanotype"],
        "study": "amy-elkins-artist-practice.md",
        "study_title": "Amy Elkins: The Daily Self-Portrait",
    },
    {
        "key": "delphine-diallo",
        "name": "Delphine Diallo",
        "agent": "6529NM-AGT-0124",
        "artist": "6529NM-ART-0124",
        "agent_kind": "PERSON",
        "authority_status": "established",
        "role_contexts": ["photographer", "visual artist"],
        "token_label": {
            "label": "Artist credit in the published text of Divine - Samsara",
            "uri": "ipfs://QmYYjsBhq6XmhP6K28HXahFcxiA8X5RbRYg5gf4Z6WuGE1/44",
            "observed_at": "2026-11-29T13:17:22Z",
        },
        "authority_refs": [
            _web("Getty ULAN 500780877, French and Senegalese artist, photographer", "https://vocab.getty.edu/page/ulan/500780877", "D"),
            _web("Wikidata Q30228170, born 1977 in Paris, educated at the Académie Charpentier", "https://www.wikidata.org/wiki/Q30228170", "D"),
        ],
        "variants": [
            ("Delphine Diaw Diallo", "alternate", [_web("africanah.org, Delphine Diaw Diallo, Highness Project, 19 August 2015", "https://africanah.org/?p=11396", "D")]),
        ],
        "summary": "Delphine Diallo, a French and Senegalese photographer based in Brooklyn, photographs women after long conversations with them and often sets the portraits in collage among masks, carved heads and old studio portraits. The gift holds three works from Divine, made between 2015 and 2021: Samsara, Live and Love No. 2 and Malick Sidibe's Camera.",
        "areas": ["portraiture", "collage"],
        "study": "delphine-diallo-artist-practice.md",
        "study_title": "Delphine Diallo: Portrait and Collage",
    },
    {
        "key": "amanda-lopez",
        "name": "Amanda Lopez",
        "agent": "6529NM-AGT-0125",
        "artist": "6529NM-ART-0125",
        "agent_kind": "PERSON",
        "authority_status": "provisional",
        "preferred_source_kind": "artist_statement",
        "role_contexts": ["photographer"],
        "token_label": {
            "label": "Artist credit in the published text of Guadalupe - Sacred Crown",
            "uri": "ipfs://QmQDTVm4YfPTEmd93zGwPc5wsuJLv4Ra4qTEnzApXaKcu5/24",
            "observed_at": "2026-11-29T13:17:23Z",
        },
        "authority_refs": [
            _web("Amanda Lopez, artist website, biography", "https://www.amandalopezphoto.com/contact"),
            _web("National Museum of American History, Lowrider Mama, 2022.0040.19, credited to Amanda Lopez", "https://n2t.net/ark:/65665/ng4300b8804-dc71-45e3-9a62-c9b0c17ff4db", "D"),
        ],
        "variants": [
            ("Amanda López", "alternate", [_web("GEMA Spotlight, 2 April 2025", "https://gema.org/news/photographer-amanda-lopez-uses-her-lens-to-portray-stories-less-told", "D")]),
        ],
        "summary": "Amanda Lopez photographs her family, her friends and Chicano culture, from lowriders to the image of Our Lady of Guadalupe on medals, altars and clothing. The gift holds two photographs from her series Guadalupe: Sacred Crown (2019) and the self-portrait Pasado, Presente, Futuro.",
        "areas": ["portraiture", "Chicano and Mexican American culture"],
        "study": "amanda-lopez-artist-practice.md",
        "study_title": "Amanda Lopez: Guadalupe and the Family Portrait",
    },
    {
        "key": "kristin-lee-moolman",
        "name": "Kristin-Lee Moolman",
        "agent": "6529NM-AGT-0126",
        "artist": "6529NM-ART-0126",
        "agent_kind": "PERSON",
        # No token field names the photographer. The attribution rests on the
        # published project credits and the first-person token descriptions.
        "authority_status": "provisional",
        "preferred_source_kind": "published_source",
        "role_contexts": ["photographer", "filmmaker"],
        "token_label": None,
        "authority_refs": [
            _web("1 Granary, 28 Hats for Lamu, photography credit, 10 December 2020", "https://1granary.com/fashion-image/28-hats-for-lamu-a-virtual-exhibition-about-environmental-empathy/", "D"),
            _web("Dazed, 14 June 2022, credits 28 Hats for Lamu to Moolman and Louise Ford", "https://www.dazeddigital.com/art-photography/article/56311/1/kristin-lee-moolman-interview-photos-kenya-creative-community", "D"),
            _web("Wikidata Q131441126, South African photographer and filmmaker", "https://www.wikidata.org/wiki/Q131441126", "D"),
        ],
        "variants": [],
        "summary": "Kristin-Lee Moolman, a photographer and filmmaker in Johannesburg, makes fashion portraits with stylists and gives the full-length pose of the fashion photograph to friends and to sitters from outside fashion. 28 Hats for Lamu (2020), made with the stylist Louise Ford, photographs islanders on Lamu, off the coast of Kenya, wearing hats made for a local contest from waste and found materials.",
        "areas": ["fashion photography", "portraiture"],
        "study": "kristin-lee-moolman-artist-practice.md",
        "study_title": "Kristin-Lee Moolman: Portraits in Costume",
    },
]

# Public collections holding each artist's work, in the format of
# docs/public-entity-ontology.md: one class-D practice evidence reference per
# holding, sourced to the institution's own collection page, labelled with the
# institution, the city where its name does not give it, and the work's title;
# the object number or page type goes in the note. Alphabetical by institution.
HOLDINGS_AT = "2026-11-29T14:00:00Z"
# Holdings named in the biographies of Assembly's catalogue and found on the
# institution's own collection page, fetched again between 20:28 and 20:33 UTC.
CATALOGUE_HOLDINGS_AT = "2026-11-29T20:33:00Z"
HOLDINGS: dict[str, list[dict[str, Any]]] = {
    "guy-bourdin": [
        apc.holding("The J. Paul Getty Museum", "Los Angeles", "Charles Jourdan advertisement", "2011.67.1",
                    "https://www.getty.edu/art/collection/object/109HRW", HOLDINGS_AT),
        apc.holding("San Francisco Museum of Modern Art", None, "Charles Jourdan, Spring 1975", "2004.809",
                    "https://www.sfmoma.org/artwork/2004.809/", CATALOGUE_HOLDINGS_AT),
        apc.holding("Tate", None, "Untitled (Solange Gèze, Artist's Wife)", "collection artist page, 27 works on 29 November 2026",
                    "https://www.tate.org.uk/art/artists/guy-bourdin-13592", HOLDINGS_AT),
        apc.holding("Victoria and Albert Museum", "London", "Cracks on a surface", "PH.303-1985",
                    "https://collections.vam.ac.uk/item/O118900/cracks-on-a-surface-photograph-bourdin-guy/", HOLDINGS_AT),
    ],
    "mona-kuhn": [
        apc.holding("The J. Paul Getty Museum", "Los Angeles", "Realm", "2025.96.1; 13 objects on 29 November 2026, among them Portrait 37 (2013.15)",
                    "https://www.getty.edu/art/collection/object/1V51J5", HOLDINGS_AT),
        apc.holding("Los Angeles County Museum of Art", None, "Group", "M.2010.183.2.18",
                    "https://collections.lacma.org/object/158450", CATALOGUE_HOLDINGS_AT),
    ],
    "alberto-rizzo": [
        apc.holding("The J. Paul Getty Museum", "Los Angeles", "Noir 3", "2019.112.2; also Noir 2 (2019.112.1) and Bonded Head: Fold (2019.112.4)",
                    "https://data.getty.edu/museum/collection/object/f7140643-858b-4fc1-be63-5dc84b58cbd1", HOLDINGS_AT),
        apc.holding("Victoria and Albert Museum", "London", "Harper's Bazaar cover image, 1970", "E.170-2015",
                    "https://collections.vam.ac.uk/item/O1313310/", CATALOGUE_HOLDINGS_AT),
    ],
    "amy-elkins": [],
    "delphine-diallo": [
        apc.holding("FAMM – Femmes Artistes du Musée de Mougins", None, "Highness (Hybrid V)", "CL1339; also Shiva Awake (CL1340) and The Appearance of Kali (CL1341)",
                    "https://collection.famm.com/en/collection/CL1339?q=diallo&c=", HOLDINGS_AT),
    ],
    "amanda-lopez": [
        apc.holding("National Museum of American History, Smithsonian Institution", "Washington", "Lowrider Mama", "2022.0040.19; accession 2022.0040 also holds Mi Madre (2022.0040.06) and La Reina, Miss Ashleigh (2022.0040.09)",
                    "https://n2t.net/ark:/65665/ng4300b8804-dc71-45e3-9a62-c9b0c17ff4db", HOLDINGS_AT),
    ],
    "kristin-lee-moolman": [],
}

CONSTRUCTED_RECORD_IDS = frozenset(
    record_id for row in ARTISTS for record_id in (row["agent"], row["artist"])
)


def add_records(m: Any, records: dict[str, dict[str, Any]], identity_inventory: dict[str, Any], review_arguments: dict[str, Any] | None = None) -> None:
    """Append the fourteen B03 AGENT and ARTIST records to ``records``."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    indexes = m.identity_binding_indexes(identity_inventory)
    slugs = {row["entity_id"]: row for row in identity_inventory.get("public_slug_inventory", [])}

    def observed(ref: dict[str, Any], observed_at: str = WEB_OBSERVED_AT) -> dict[str, Any]:
        return {"label": ref["label"], "uri": ref["uri"], "observed_at": observed_at, "evidence_class": ref["evidence_class"]}

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"duplicate Assembly B03 projection path: {relative}")
        payload["created_at"] = CONSTRUCTED_AT
        payload["constructor"] = {"id": CONSTRUCTOR_ID, "role": "constructor", "observed_at": CONSTRUCTED_AT}
        records[relative] = m.finalize(payload, relative, **args)

    governance = m.evidence("Decision of 6 November 2026 selecting The Assembly Collection as a proposed gift", GOVERNANCE_PATH, WEB_OBSERVED_AT, "B")
    for row in ARTISTS:
        source_key = SOURCE_KEY_PREFIX + row["key"]
        for entity_type, field in (("AGENT", "agent"), ("ARTIST", "artist")):
            bound = indexes[entity_type].get(source_key)
            if bound != row[field]:
                raise ValueError(f"{entity_type} identity binding for {source_key!r} is {bound!r}, expected {row[field]!r}")
        slug_row = slugs.get(row["artist"])
        if slug_row is None or slug_row.get("preferred_label") != row["name"]:
            raise ValueError(f"missing or mismatched public slug row for {row['artist']}")

        holdings_rows = HOLDINGS[row["key"]]
        if holdings_rows != sorted(holdings_rows, key=apc.sort_key):
            raise ValueError(f"public-collection holdings for {row['artist']} are not in institution order")
        if len({item["institution"] for item in holdings_rows}) != len(holdings_rows):
            raise ValueError(f"one public-collection holding per institution for {row['artist']}")
        holdings = [apc.holding_evidence(item) for item in holdings_rows]
        study_path = f"{STUDY_ROOT}/{row['study']}"
        study = m.evidence(row["study_title"], study_path, CONSTRUCTED_AT, "E")
        authority_refs = [observed(ref) for ref in row["authority_refs"]]
        token = row["token_label"]
        token_ref = (
            {"label": token["label"], "uri": token["uri"], "observed_at": token["observed_at"], "evidence_class": "B"}
            if token
            else None
        )
        label_refs = [token_ref] if token_ref else authority_refs[:2]
        effective_at = token["observed_at"] if token else WEB_OBSERVED_AT

        name_variants = [
            {"value": row["name"], "variant_role": "preferred", "source_kind": row.get("preferred_source_kind", "authority_record"), "evidence_refs": [*authority_refs, *([token_ref] if token_ref else [])]},
        ]
        if token_ref:
            name_variants.append({"value": row["name"], "variant_role": "source_label", "source_kind": "published_source", "evidence_refs": [token_ref]})
        for value, role, refs in row["variants"]:
            name_variants.append({"value": value, "variant_role": role, "source_kind": "published_source", "evidence_refs": [observed(ref) for ref in refs]})

        agent_evidence = [*label_refs, governance]
        relative, payload = m.entity(
            row["agent"], "AGENT", row["name"], None, None, effective_at,
            {
                "profile_type": "AGENT",
                "agent_kind": row["agent_kind"],
                "authority": {"authority_status": row["authority_status"], "authority_record_ids": [], "evidence_refs": [*authority_refs, *([token_ref] if token_ref else [])]},
                "name_variants": name_variants,
                "role_contexts": row["role_contexts"],
            },
            [GOVERNANCE_ID],
            agent_evidence,
        )
        finish(relative, payload)

        artist_evidence = [study, *label_refs, governance]
        relative, payload = m.entity(
            row["artist"], "ARTIST", row["name"], slug_row["public_slug"], slug_row["canonical_route"], CONSTRUCTED_AT,
            {
                "profile_type": "ARTIST",
                "authority": {"authority_status": row["authority_status"], "authority_record_ids": [row["agent"]], "evidence_refs": [study, *authority_refs]},
                "practice": {"summary": row["summary"], "areas": row["areas"], "evidence_refs": [study, *holdings]},
                "name_variants": name_variants,
            },
            [row["agent"], GOVERNANCE_ID],
            artist_evidence,
        )
        finish(relative, payload)
