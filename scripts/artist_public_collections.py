"""Public collections that hold work by artists already in the Museum.

Each holding is sourced to the institution's own collection page for the
artist or object, or to its published acquisition announcement. The holding
enters the ARTIST record as practice evidence (class D), the field the
Assembly artist batches use for collection pages. Artists with no sourced
holding are left unchanged.

The amended ARTIST records form their own review scope: they carry this
module's constructor and stay review-pending until reviewed, while every other
record keeps its existing review binding.
"""

from __future__ import annotations

import copy
from typing import Any

ACTOR = "claude-task:artist-public-collections-2026-11-29"
CONSTRUCTED_AT = "2026-11-29T14:15:00Z"
RECORD_VERSION = "1.1.0"
EVIDENCE_CLASS = "D"

# entity_id -> [(institution, city, what the page shows, url, observed_at)]
HOLDINGS: dict[str, list[tuple[str, str, str, str, str]]] = {
    # Casey Reas
    '6529NM-ART-0001': [
        ('San Francisco Museum of Modern Art', 'San Francisco', 'collection artist page, RGB-052-010-120-557-610 and RGB-156-010-120-432-577, 2017.328-.329',
         'https://www.sfmoma.org/artist/Casey_Reas/',
         '2026-11-29T13:54:53Z'),
        ("Centre Pompidou, Musée national d'art moderne", 'Paris', 'Process 8, AM 2013-1-23',
         'https://www.centrepompidou.fr/en/ressources/oeuvre/cgbq9d',
         '2026-11-29T13:54:53Z'),
        ('Los Angeles County Museum of Art', 'Los Angeles', 'The John Ferraro Building, Los Angeles Department of Water and Power, M.2014.39.1',
         'https://collections.lacma.org/object/189846',
         '2026-11-29T13:54:53Z'),
        ('Whitney Museum of American Art', 'New York', 'UltraConcentrated, 2017.239',
         'https://whitney.org/collection/works/58054',
         '2026-11-29T13:54:53Z'),
        ('Buffalo AKG Art Museum', 'Buffalo', 'METASOTO, 2022:92',
         'https://buffaloakg.org/artworks/202292-metasoto',
         '2026-11-29T13:54:53Z'),
        ('Victoria and Albert Museum', 'London', 'Process 18 (Software 3), E.297:1-2011',
         'https://collections.vam.ac.uk/item/O1225404/',
         '2026-11-29T14:03:08Z'),
        ('Mary and Leigh Block Museum of Art, Northwestern University', 'Evanston', 'Process 6 (Image 3), 2007.22.4',
         'https://www.blockmuseum.northwestern.edu/projects/quarantine-staff-picks.html',
         '2026-11-29T14:03:08Z'),
        ('Landmarks, The University of Texas at Austin', 'Austin', 'A Mathematical Theory of Communication, Landmarks commission 2014',
         'https://landmarks.utexas.edu/artist/casey-reas',
         '2026-11-29T14:03:08Z'),
    ],
    # David Seymour (Chim)
    '6529NM-ART-0017': [
        ('International Center of Photography', 'New York', 'collection constituent page, 2,301 items',
         'https://www.icp.org/browse/archive/constituents/chim-david-seymour',
         '2026-11-29T13:54:59Z'),
        ('George Eastman Museum', 'Rochester', 'collection person page, 166 works',
         'https://collections.eastman.org/people/54616/chim-david-seymour',
         '2026-11-29T13:54:59Z'),
        ('National Gallery of Art', 'Washington, DC', 'collection artist page, portfolio 2008.122.38.1-12',
         'https://www.nga.gov/artists/31211-david-seymour',
         '2026-11-29T13:54:59Z'),
        ('Library of Congress', 'Washington, DC', 'acquisition announcement, David "Chim" Seymour photograph collection',
         'https://blogs.loc.gov/picturethis/2023/06/vatican-city-israel-and-other-new-additions-to-the-david-chim-seymour-photograph-collection/',
         '2026-11-29T13:54:59Z'),
        ('Amgueddfa Cymru, Museum Wales', 'Cardiff', 'First child (Miriam Trito) born in the settlement of Alma, Israel, NMW A 55589',
         'https://museum.wales/collections/online/object/f906b3a6-354e-3f0b-a48c-ef178588cfd9',
         '2026-11-29T13:54:59Z'),
        ('The Metropolitan Museum of Art', 'New York', 'The Blackboard, Poland, 59.559.70',
         'https://www.metmuseum.org/art/collection/search/270155',
         '2026-11-29T13:54:59Z'),
        ('Harvard Art Museums', 'Cambridge, MA', 'Untitled (Greek orphans sleeping amidst bedding and hanging laundry), P2004.27',
         'https://www.harvardartmuseums.org/collections/object/55144',
         '2026-11-29T13:54:59Z'),
        ('The Cleveland Museum of Art', 'Cleveland', 'Paul Vaillant-Couturier at the tribute to Romain Rolland, 2018.529',
         'https://www.clevelandart.org/art/2018.529',
         '2026-11-29T13:54:59Z'),
        ('Los Angeles County Museum of Art', 'Los Angeles', 'Spanish Civil War, Barcelona, M.91.359.6',
         'https://collections.lacma.org/object/96807',
         '2026-11-29T13:54:59Z'),
        ('Minneapolis Institute of Art', 'Minneapolis', 'The first male child born in the Italian immigrant settlement, Alma, Israel, 93.75.1.8',
         'https://search.artsmia.org/id/4642',
         '2026-11-29T14:03:00Z'),
        ('Victoria and Albert Museum', 'London', 'Eliezer Tritto and his daughter Myriam, Alma, Israel, E.3788-2007',
         'https://collections.vam.ac.uk/item/O86054/',
         '2026-11-29T14:03:00Z'),
    ],
    # Larry Towell
    '6529NM-ART-0018': [
        ('Museum London', 'London, Ontario', 'Jenin Refugee Camp, West Bank, May 2002, 019.A.078',
         'https://collection.museumlondon.ca/objects/58482/jenin-refugee-camp-west-bank-may-2002',
         '2026-11-29T13:54:59Z'),
        ('Montreal Museum of Fine Arts', 'Montreal', 'Rafah Refugee Camp, Gaza, 2011.297',
         'https://www.mbam.qc.ca/en/works/59068/',
         '2026-11-29T13:54:59Z'),
        ('Amgueddfa Cymru, Museum Wales', 'Cardiff', 'Ann Towell, NMW A 55646',
         'https://museum.wales/collections/online/object/f3a5366e-38bb-375a-9fe7-f2173cf50499',
         '2026-11-29T13:54:59Z'),
        ('J. Paul Getty Museum', 'Los Angeles', 'La Batea Colony, Zacatecas, Mexico, 2010.4.3',
         'https://www.getty.edu/art/collection/object/109E64',
         '2026-11-29T13:54:59Z'),
        ('Museum of Fine Arts, Houston', 'Houston', 'Untitled, from here is new york, 2005.551',
         'https://emuseum.mfah.org/objects/77539/untitled',
         '2026-11-29T13:54:59Z'),
    ],
    # Micha Bar-Am
    '6529NM-ART-0019': [
        ('International Center of Photography', 'New York', 'collection constituent page, 132 items',
         'https://www.icp.org/browse/archive/constituents/micha-bar-am',
         '2026-11-29T14:03:00Z'),
        ('The Cleveland Museum of Art', 'Cleveland', 'The Western Wall, Fisheye View, Jerusalem, 2025.362',
         'https://www.clevelandart.org/art/2025.362',
         '2026-11-29T14:03:00Z'),
        ('Minneapolis Institute of Art', 'Minneapolis', 'First Soldier at the Wall, Six Day War, 98.265.6.1',
         'https://search.artsmia.org/id/11157',
         '2026-11-29T14:03:00Z'),
    ],
    # Vera Molnár
    '6529NM-ART-0022': [
        ("Centre Pompidou, Musée national d'art moderne", 'Paris', 'Quatre éléments distribués au hasard, AM 2008-189',
         'https://www.centrepompidou.fr/fr/ressources/oeuvre/cez6op',
         '2026-11-29T13:54:37Z'),
        ('Los Angeles County Museum of Art', 'Los Angeles', 'A la recherche de Paul Klee, M.2020.3',
         'https://collections.lacma.org/object/253843',
         '2026-11-29T13:54:37Z'),
        ('Victoria and Albert Museum', 'London', '(Des)Ordres, E.271-2011',
         'https://collections.vam.ac.uk/item/O1193781/',
         '2026-11-29T13:54:37Z'),
        ('Tate', 'London', 'collection artist page, Transformations 1-21, T15545',
         'https://www.tate.org.uk/art/artists/vera-molnar-29208',
         '2026-11-29T13:54:37Z'),
        ('The Museum of Modern Art', 'New York', 'Molndrian',
         'https://www.moma.org/collection/works/417832',
         '2026-11-29T13:54:37Z'),
        ('National Gallery of Art', 'Washington, DC', 'collection artist page, Interruptions, 2018.38.1',
         'https://www.nga.gov/artists/49303-vera-molnar',
         '2026-11-29T13:54:37Z'),
        ('The Morgan Library & Museum', 'New York', 'Interruptions, 2017.353',
         'https://www.themorgan.org/drawings/item/405692',
         '2026-11-29T13:54:37Z'),
        ('Museum of Fine Arts, Houston', 'Houston', 'hypertransformation of 20 concentric squares',
         'https://emuseum.mfah.org/objects/139837/hypertransformation-of-20-concentric-squares',
         '2026-11-29T13:54:37Z'),
        ('Buffalo AKG Art Museum', 'Buffalo', 'collection artist page, (Dés)Ordre, P2023:48',
         'https://buffaloakg.org/person/vera-molnar',
         '2026-11-29T13:54:37Z'),
        ('Museum of Fine Arts, Budapest', 'Budapest', 'Letter from my Mother I, K.89.3',
         'https://mfab.hu/artworks/23378',
         '2026-11-29T13:54:37Z'),
        ('Hungarian National Gallery', 'Budapest', 'Montagne Sainte-Victoire Divided into Twenty-Five Squares, 2008.3.B',
         'https://en.mng.hu/artworks/20205/',
         '2026-11-29T14:04:12Z'),
        ('Ludwig Museum, Museum of Contemporary Art', 'Budapest', 'Deporté du Sillon, acquired 2022',
         'https://www.ludwigmuseum.hu/en/node/28577',
         '2026-11-29T13:54:37Z'),
        ('mumok, Museum moderner Kunst Stiftung Ludwig Wien', 'Vienna', 'Transformations, MD 321/0',
         'https://www.mumok.at/en/online-collection/detail/transformations-31145',
         '2026-11-29T13:54:37Z'),
        ('Museum Ritter', 'Waldenbuch', 'collection artist page, 9 carrés dispersés par le vent du large',
         'https://www.museum-ritter.de/en/inhalt/collection/works-in-the-collection/artists-m-r/vera-molnar.html',
         '2026-11-29T13:54:37Z'),
        ('Sainsbury Centre, University of East Anglia', 'Norwich', 'Twenty-five Squares, 31319C',
         'https://sainsburymuseum.com/art-and-objects/31319c-twenty-five-squares/',
         '2026-11-29T14:04:12Z'),
        ('ZKM | Center for Art and Media Karlsruhe', 'Karlsruhe', 'person page, artist of the collection',
         'https://zkm.de/en/person/vera-molnar',
         '2026-11-29T14:04:12Z'),
        ('Bibliothèque nationale de France', 'Paris', '800 rectangles à géométrie variable, Département des Estampes et de la photographie',
         'https://catalogue.bnf.fr/ark:/12148/cb40534980w',
         '2026-11-29T14:04:12Z'),
        ('Paksi Képtár, Paksi Városi Múzeum', 'Paks', '1924-ben születtem 2/2 B, PVM.PK.2009.7.2',
         'https://to.hu.museum-digital.org/object/185154',
         '2026-11-29T14:04:12Z'),
        ('Frac Bretagne', 'Rennes', 'collection page, 13 works by the artist',
         'https://www.fracbretagne.fr/en/the-collection/',
         '2026-11-29T14:04:12Z'),
        ('Kunstmuseum Reutlingen', 'Reutlingen', 'collection artist index',
         'https://www.kunstmuseum-reutlingen.de/de/Sammlung/Kuenstlerinnen-und-Kuenstler',
         '2026-11-29T14:04:12Z'),
        ('Museum Haus Konstruktiv', 'Zurich', 'collection artist page, Parcours à angles droits',
         'https://www.hauskonstruktiv.ch/en/artists/vera-molnar',
         '2026-11-29T14:04:12Z'),
        ('Museum für Konkrete Kunst und Design', 'Ingolstadt', 'Stiftung für Konkrete Kunst und Design collection page, Hypertransformations',
         'https://mkkd-ingolstadt.de/stiftung/vera-moln%C3%A1r',
         '2026-11-29T14:04:12Z'),
    ],
}


def holding_evidence(institution: str, city: str, detail: str, url: str, observed_at: str) -> dict[str, Any]:
    return {
        "label": f"Public collection: {institution}, {city}; {detail}",
        "uri": url,
        "observed_at": observed_at,
        "evidence_class": EVIDENCE_CLASS,
    }


def add_records(m: Any, records: dict[str, dict[str, Any]], review_arguments: dict[str, Any] | None = None) -> None:
    """Amend each ARTIST record in place with its sourced public-collection holdings."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    reviewed = bool(args.get("reviewed"))
    for entity_id, holdings in sorted(HOLDINGS.items()):
        relative = f"records/entities/{entity_id}.json"
        if relative not in records:
            raise ValueError(f"public-collection amendment target {entity_id} is not generated")
        payload = copy.deepcopy(records[relative]["payload"])
        if payload.get("entity_type") != "ARTIST":
            raise ValueError(f"public-collection amendment target {entity_id} is not an ARTIST")
        added = [holding_evidence(*holding) for holding in holdings]
        urls = [item["uri"] for item in added]
        if len(urls) != len(set(urls)):
            raise ValueError(f"repeated public-collection source for {entity_id}")
        practice = payload["profile"]["practice"]
        if any(item in practice["evidence_refs"] for item in added):
            raise ValueError(f"public-collection evidence already present on {entity_id}")
        # A new list: a generated record may share one evidence list between
        # its practice, authority and status fields, and the holdings belong
        # to practice alone.
        practice["evidence_refs"] = [*practice["evidence_refs"], *added]
        payload["record_version"] = RECORD_VERSION
        payload["constructor"] = {"id": ACTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT}
        for field in ("created_at", "observed_at", "effective_at"):
            payload[field] = CONSTRUCTED_AT
        status = "published" if reviewed else "review_pending"
        payload["entity_status"] = status
        payload["status_observation"]["status_label"] = status
        payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
        payload["reviewer"] = None
        payload["record_status"] = "review_pending"
        payload["review_status"] = "pending_independent_review"
        records[relative] = m.finalize(payload, relative, **args)
