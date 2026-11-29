"""Public collections that hold work by artists already in the Museum.

Each holding is sourced to the institution's own collection page for the
artist or object, or to its published acquisition announcement. It enters the
ARTIST record as practice evidence (class D), the field the Assembly artist
batches use for collection pages. The label is the line a visitor reads: the
institution's published name, the city where the name does not give it, and
the title of the work the source shows. The holder's object number, the kind
of page and any count go in the evidence note, which opens with
"Public collection holding". Each list is in alphabetical order of
institution. The amendment also re-issues each practice summary with facts
from the artist study and the cited collection pages. Artists with no sourced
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
NOTE_PREFIX = "Public collection holding"


def holding(
    institution: str,
    city: str | None,
    title: str | None,
    record: str | None,
    url: str,
    observed_at: str,
) -> dict[str, Any]:
    """One holding: city is None where the institution's name gives it."""

    return {"institution": institution, "city": city, "title": title, "record": record, "url": url, "observed_at": observed_at}


REAS_AT = "2026-11-29T13:54:53Z"
REAS_AT_2 = "2026-11-29T14:03:08Z"
MOLNAR_AT = "2026-11-29T13:54:37Z"
MOLNAR_AT_2 = "2026-11-29T14:04:12Z"
MAGNUM_AT = "2026-11-29T13:54:59Z"
MAGNUM_AT_2 = "2026-11-29T14:03:00Z"

HOLDINGS: dict[str, list[dict[str, Any]]] = {
    # Casey Reas
    "6529NM-ART-0001": [
        holding("Buffalo AKG Art Museum", None, "METASOTO", "2022:92",
                "https://buffaloakg.org/artworks/202292-metasoto", REAS_AT),
        holding("Centre Pompidou, Musée national d'art moderne", "Paris", "Process 8", "AM 2013-1-23",
                "https://www.centrepompidou.fr/en/ressources/oeuvre/cgbq9d", REAS_AT),
        holding("Landmarks, The University of Texas at Austin", None, "A Mathematical Theory of Communication", "Landmarks commission, 2014",
                "https://landmarks.utexas.edu/artist/casey-reas", REAS_AT_2),
        holding("Los Angeles County Museum of Art", None, "The John Ferraro Building, Los Angeles Department of Water and Power", "M.2014.39.1",
                "https://collections.lacma.org/object/189846", REAS_AT),
        holding("San Francisco Museum of Modern Art", None, "RGB-052-010-120-557-610 and RGB-156-010-120-432-577", "collection artist page; 2017.328, 2017.329",
                "https://www.sfmoma.org/artist/Casey_Reas/", REAS_AT),
        holding("Victoria and Albert Museum", "London", "Process 18 (Software 3)", "E.297:1-2011",
                "https://collections.vam.ac.uk/item/O1225404/", REAS_AT_2),
        holding("Whitney Museum of American Art", "New York", "UltraConcentrated", "2017.239",
                "https://whitney.org/collection/works/58054", REAS_AT),
    ],
    # David Seymour (Chim)
    "6529NM-ART-0017": [
        holding("Amgueddfa Cymru – Museum Wales", "Cardiff", "First child (Miriam Trito) born in the settlement of Alma, Israel", "NMW A 55589",
                "https://museum.wales/collections/online/object/f906b3a6-354e-3f0b-a48c-ef178588cfd9", MAGNUM_AT),
        holding("The Cleveland Museum of Art", None, "French writer Paul Vaillant-Couturier at the tribute to French writer Romain Rolland for his 70th birthday, Palais de la Mutualité, Paris, January 31, 1936", "2018.529",
                "https://www.clevelandart.org/art/2018.529", MAGNUM_AT),
        holding("George Eastman Museum", "Rochester", None, "collection person page, 166 works on 29 November 2026",
                "https://collections.eastman.org/people/54616/chim-david-seymour", MAGNUM_AT),
        holding("Harvard Art Museums", "Cambridge, Massachusetts", "Untitled (Greek orphans sleeping amidst bedding and hanging laundry)", "P2004.27",
                "https://www.harvardartmuseums.org/collections/object/55144", MAGNUM_AT),
        holding("International Center of Photography", "New York", None, "collection constituent page, 2,301 items on 29 November 2026",
                "https://www.icp.org/browse/archive/constituents/chim-david-seymour", MAGNUM_AT),
        holding("Library of Congress", "Washington, DC", "David Seymour (CHIM) photograph collection", "acquisition announcement of 173 photographs",
                "https://blogs.loc.gov/picturethis/2023/06/vatican-city-israel-and-other-new-additions-to-the-david-chim-seymour-photograph-collection/", MAGNUM_AT),
        holding("Los Angeles County Museum of Art", None, "Spanish Civil War, Barcelona", "M.91.359.6",
                "https://collections.lacma.org/object/96807", MAGNUM_AT),
        holding("The Metropolitan Museum of Art", None, "The Blackboard, Poland", "59.559.70",
                "https://www.metmuseum.org/art/collection/search/270155", MAGNUM_AT),
        holding("Minneapolis Institute of Art", None, "The first male child born in the Italian immigrant settlement, Alma, Israel", "93.75.1.8",
                "https://search.artsmia.org/id/4642", MAGNUM_AT_2),
        holding("National Gallery of Art", "Washington, DC", None, "collection artist page; portfolio 2008.122.38.1-12",
                "https://www.nga.gov/artists/31211-david-seymour", MAGNUM_AT),
        holding("Victoria and Albert Museum", "London", "Eliezer Tritto and his daughter Myriam, Alma, Israel", "E.3788-2007",
                "https://collections.vam.ac.uk/item/O86054/", MAGNUM_AT_2),
    ],
    # Larry Towell
    "6529NM-ART-0018": [
        holding("Amgueddfa Cymru – Museum Wales", "Cardiff", "Ann Towell lies in the grass to rest on a spring day in front of an abandoned pioneer house and barn in rural Ontario", "NMW A 55646",
                "https://museum.wales/collections/online/object/f3a5366e-38bb-375a-9fe7-f2173cf50499", MAGNUM_AT),
        holding("The J. Paul Getty Museum", "Los Angeles", "La Batea Colony, Zacatecas, Mexico", "2010.4.3",
                "https://www.getty.edu/art/collection/object/109E64", MAGNUM_AT),
        holding("Montreal Museum of Fine Arts", None, "Rafah Refugee Camp, Gaza", "2011.297",
                "https://www.mbam.qc.ca/en/works/59068/", MAGNUM_AT),
        holding("Museum London", "London, Ontario", "Jenin Refugee Camp, West Bank, May 2002", "019.A.078",
                "https://collection.museumlondon.ca/objects/58482/jenin-refugee-camp-west-bank-may-2002", MAGNUM_AT),
        holding("The Museum of Fine Arts, Houston", None, "Untitled, from here is new york", "2005.551",
                "https://emuseum.mfah.org/objects/77539/untitled", MAGNUM_AT),
    ],
    # Micha Bar-Am
    "6529NM-ART-0019": [
        holding("The Cleveland Museum of Art", None, "The Western Wall–Fisheye View, Jerusalem", "2025.362",
                "https://www.clevelandart.org/art/2025.362", MAGNUM_AT_2),
        holding("International Center of Photography", "New York", None, "collection constituent page, 132 items on 29 November 2026",
                "https://www.icp.org/browse/archive/constituents/micha-bar-am", MAGNUM_AT_2),
        holding("Minneapolis Institute of Art", None, "First Soldier at the Wall, Six Day War", "98.265.6.1",
                "https://search.artsmia.org/id/11157", MAGNUM_AT_2),
    ],
    # Vera Molnár
    "6529NM-ART-0022": [
        holding("Bibliothèque nationale de France, Département des Estampes et de la photographie", "Paris", "800 rectangles à géométrie variable", "catalogue record",
                "https://catalogue.bnf.fr/ark:/12148/cb40534980w", MOLNAR_AT_2),
        holding("Buffalo AKG Art Museum", None, "(Dés)Ordre", "collection artist page; P2023:48",
                "https://buffaloakg.org/person/vera-molnar", MOLNAR_AT),
        holding("Centre Pompidou, Musée national d'art moderne", "Paris", "Quatre éléments distribués au hasard", "AM 2008-189",
                "https://www.centrepompidou.fr/fr/ressources/oeuvre/cez6op", MOLNAR_AT),
        holding("Frac Bretagne", "Rennes", None, "collection page, 13 works by the artist on 29 November 2026",
                "https://www.fracbretagne.fr/en/the-collection/", MOLNAR_AT_2),
        holding("Hungarian National Gallery", "Budapest", "Montagne Sainte-Victoire Divided into Twenty-Five Squares", "2008.3.B",
                "https://en.mng.hu/artworks/20205/", MOLNAR_AT_2),
        holding("Kunstmuseum Reutlingen", None, None, "collection artist index",
                "https://www.kunstmuseum-reutlingen.de/de/Sammlung/Kuenstlerinnen-und-Kuenstler", MOLNAR_AT_2),
        holding("Los Angeles County Museum of Art", None, "A la recherche de Paul Klee", "M.2020.3",
                "https://collections.lacma.org/object/253843", MOLNAR_AT),
        holding("Ludwig Museum – Museum of Contemporary Art", "Budapest", "Deporté du Sillon", "acquired 2022",
                "https://www.ludwigmuseum.hu/en/node/28577", MOLNAR_AT),
        holding("The Morgan Library & Museum", "New York", "Interruptions", "2017.353",
                "https://www.themorgan.org/drawings/item/405692", MOLNAR_AT),
        holding("mumok – Museum moderner Kunst Stiftung Ludwig Wien", "Vienna", "Transformations", "MD 321/0",
                "https://www.mumok.at/en/online-collection/detail/transformations-31145", MOLNAR_AT),
        holding("Museum Haus Konstruktiv", "Zurich", "Parcours à angles droits", "collection artist page",
                "https://www.hauskonstruktiv.ch/en/artists/vera-molnar", MOLNAR_AT_2),
        holding("Museum of Fine Arts, Budapest", None, "Letter from my Mother I", "K.89.3",
                "https://mfab.hu/artworks/23378", MOLNAR_AT),
        holding("The Museum of Fine Arts, Houston", None, "hypertransformation of 20 concentric squares", None,
                "https://emuseum.mfah.org/objects/139837/hypertransformation-of-20-concentric-squares", MOLNAR_AT),
        holding("The Museum of Modern Art", "New York", "Molndrian", None,
                "https://www.moma.org/collection/works/417832", MOLNAR_AT),
        holding("Museum Ritter", "Waldenbuch", "9 carrés dispersés par le vent du large", "collection artist page",
                "https://www.museum-ritter.de/en/inhalt/collection/works-in-the-collection/artists-m-r/vera-molnar.html", MOLNAR_AT),
        holding("National Gallery of Art", "Washington, DC", "Interruptions", "collection artist page; 2018.38.1",
                "https://www.nga.gov/artists/49303-vera-molnar", MOLNAR_AT),
        holding("Paksi Képtár, Paksi Városi Múzeum", "Paks", "1924-ben születtem 2/2 B", "PVM.PK.2009.7.2",
                "https://to.hu.museum-digital.org/object/185154", MOLNAR_AT_2),
        holding("Sainsbury Museum and Art Centre, University of East Anglia", "Norwich", "Twenty-five Squares", "31319C",
                "https://sainsburymuseum.com/art-and-objects/31319c-twenty-five-squares/", MOLNAR_AT_2),
        holding("Tate", None, "Transformations 1-21", "collection artist page; T15545",
                "https://www.tate.org.uk/art/artists/vera-molnar-29208", MOLNAR_AT),
        holding("Victoria and Albert Museum", "London", "(Des)Ordres", "E.271-2011",
                "https://collections.vam.ac.uk/item/O1193781/", MOLNAR_AT),
        holding("ZKM | Center for Art and Media Karlsruhe", None, None, "person page: artist of the collection",
                "https://zkm.de/en/person/vera-molnar", MOLNAR_AT_2),
    ],
}


# Practice summaries re-issued with the holdings. Each states facts from the
# artist study or from the collection pages cited in the same practice evidence.
SUMMARIES: dict[str, str] = {
    "6529NM-ART-0001": (
        "Casey Reas writes software that generates images. With Ben Fry he began Processing, a programming "
        "environment for the visual arts, in 2001. In his Process series, developed from 2004, a short English "
        "text describes forms and their behaviors and software draws the result, as in Process 8 of 2005 and "
        "Process 18 (Software 3) of 2010."
    ),
    "6529NM-ART-0017": (
        "David Seymour photographed the Spanish Civil War in Barcelona about 1936, Greek orphans in 1948 and, in "
        "1951, the first children born at Alma, a settlement of Italian immigrants in Israel. The Museum's "
        "photograph, Patrolling the border between the Negev Desert and Jordan, 1952, shows a turned figure with "
        "a rifle beside a pale shelter, in eroded terrain."
    ),
    "6529NM-ART-0018": (
        "Larry Towell photographs in black and white and returns to the same places over many years. In the 1980s "
        "he photographed the civil war in El Salvador; later subjects include the refugee camps at Jenin and Rafah "
        "in 2002 and 2003. The Museum's photograph, made in Suchitoto in 1986, shows two government soldiers with "
        "rifles inside a church, beneath a large crucifix."
    ),
    "6529NM-ART-0019": (
        "Micha Bar-Am photographed Israel's wars and civic life at close range. His photograph First Soldier at the "
        "Wall was made in the Six Day War in 1967. The Museum's photograph, Demonstration, Western Wall, Jerusalem, made in 1989, "
        "shows a figure moving through smoke as a canister hangs in the air."
    ),
    "6529NM-ART-0022": (
        "Vera Molnár made geometric drawings by hand, among them Quatre éléments distribués au hasard of 1959, and "
        "from 1968 with a computer and a plotter, as in A la recherche de Paul Klee of 1970. She set a rule, "
        "repeated it, and let error and chance vary the result. Her titles name the operation: Interruptions, "
        "Transformations."
    ),
}


# Museum texts that source a summary fact and were not yet in the record's
# practice evidence.
SUMMARY_SOURCES: dict[str, list[tuple[str, str]]] = {
    "6529NM-ART-0018": [
        ("Larry Towell work entry", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/works/02-larry-towell-145.md"),
    ],
    "6529NM-ART-0019": [
        ("Micha Bar-Am work entry", "records/proposed-gifts/6529NM-PG-2026-001/public/scholarship/works/03-micha-bar-am-97.md"),
    ],
    "6529NM-ART-0022": [
        ("Vera Molnár artist-practice study", "records/accessions/6529NM.2026.003/public/vera-molnar-artist-practice.md"),
    ],
}


def sort_key(item: dict[str, Any]) -> str:
    name = item["institution"]
    return (name[4:] if name.startswith("The ") else name).casefold()


def holding_evidence(item: dict[str, Any]) -> dict[str, Any]:
    label = item["institution"]
    if item["city"]:
        label += f", {item['city']}"
    if item["title"]:
        label += f": {item['title']}"
    notes = NOTE_PREFIX if not item["record"] else f"{NOTE_PREFIX}; {item['record']}"
    return {
        "label": label,
        "uri": item["url"],
        "observed_at": item["observed_at"],
        "evidence_class": EVIDENCE_CLASS,
        "notes": notes,
    }


def add_records(m: Any, records: dict[str, dict[str, Any]], review_arguments: dict[str, Any] | None = None) -> None:
    """Amend each ARTIST record with its sourced public-collection holdings."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    reviewed = bool(args.get("reviewed"))
    for entity_id, holdings in sorted(HOLDINGS.items()):
        relative = f"records/entities/{entity_id}.json"
        if relative not in records:
            raise ValueError(f"public-collection amendment target {entity_id} is not generated")
        payload = copy.deepcopy(records[relative]["payload"])
        if payload.get("entity_type") != "ARTIST":
            raise ValueError(f"public-collection amendment target {entity_id} is not an ARTIST")
        if holdings != sorted(holdings, key=sort_key):
            raise ValueError(f"public-collection holdings for {entity_id} are not in institution order")
        added = [holding_evidence(item) for item in holdings]
        urls = [item["uri"] for item in added]
        if len(urls) != len(set(urls)):
            raise ValueError(f"repeated public-collection source for {entity_id}")
        practice = payload["profile"]["practice"]
        if any(item in practice["evidence_refs"] for item in added):
            raise ValueError(f"public-collection evidence already present on {entity_id}")
        # A new list: a generated record may share one evidence list between
        # its practice, authority and status fields, and the holdings belong
        # to practice alone.
        sources = [m.evidence(label, path, CONSTRUCTED_AT, "E") for label, path in SUMMARY_SOURCES.get(entity_id, [])]
        practice["evidence_refs"] = [*practice["evidence_refs"], *sources, *added]
        practice["summary"] = SUMMARIES[entity_id]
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
