"""Assembly Collection artist batch B02: AGENT and ARTIST authorities.

Seven photographers from lot 6529NM.2026.007 (Street, city and colour). Work
records and ARTIST_CREATES_WORK relations belong to the object streams; this
module emits only the AGENT and ARTIST entities, each bound through the governed
identity inventory, and points every ARTIST at its artist-practice study.
"""

from __future__ import annotations

from typing import Any

from artist_public_collections import holding, holding_evidence, sort_key

ACTOR = "claude-task:assembly-artists-b02-2026-11-29"
AT = "2026-11-29T15:30:00Z"
LOT = "6529NM.2026.007"
GOVERNANCE_DECISION = "6529NM-GOV-1623969"
# Source records every B02 authority cites: the Museum Wave decision that
# selected the gift. The lot statement and gift acceptance join this list once
# the lot records are on main.
REFERENCES = (GOVERNANCE_DECISION,)
STUDY_ROOT = f"records/accessions/{LOT}/public/artists"
WEB_AT = "2026-11-29T14:00:00Z"


def _source_key(slug: str) -> str:
    return f"{LOT}:artist:{slug}"


# Each entry: slug, preferred label, alternate name forms with their evidence,
# practice summary and areas, authority links (ULAN and Wikidata where a second
# fact confirmed the match), the artist's own pages, and the token metadata
# observed for the lot (fetched 29 Nov 2026).
ARTISTS: tuple[dict[str, Any], ...] = (
    {
        "slug": "joel-meyerowitz",
        "study_title": "Joel Meyerowitz: From the Street to the Cape",
        "label": "Joel Meyerowitz",
        "ulan": ("500017876", "Meyerowitz, Joel"),
        "wikidata": "Q322577",
        "alternates": (),
        "artist_pages": (("Artist biography", "https://www.joelmeyerowitz.com/bio"),),
        "token_metadata": (("Token metadata, Truro, Massachusetts, 1976", "https://arweave.net/_PRAfl2704zbxftfJ4s228i8Nfswh10elS4A4M0_3yo", "2026-11-29T13:17:18Z"),),
        "areas": ["street photography", "colour photography", "large-format photography"],
        "summary": "Joel Meyerowitz photographed the streets of New York from 1962, carrying colour and black-and-white film from the start. In the summer of 1976 he took an eight-by-ten-inch view camera to Cape Cod, and the colour photographs he made there were published as Cape Light in 1978. He photographed the site of the World Trade Center from September 2001 to May 2002, mainly with a four-by-five view camera.",
    },
    {
        "slug": "bruce-gilden",
        "study_title": "Bruce Gilden: A Few Feet and a Flash",
        "label": "Bruce Gilden",
        "ulan": ("500344149", "Gilden, Bruce"),
        "wikidata": "Q991646",
        "alternates": (),
        "artist_pages": (("Artist biography", "https://www.brucegilden.com/about"),),
        "token_metadata": (("Token metadata, 27, 1986", "https://ipfs.io/ipfs/Qmf4DtFvanfe5ntg31yXiB7qb63r5E8pDA4YyQKs6e883C/metadata.json", "2026-11-29T13:17:52Z"),),
        "areas": ["street photography", "portraiture", "flash photography"],
        "summary": "Bruce Gilden photographs strangers on the street from a few feet away, often with a flash, in New York since the 1970s and in long projects in Haiti and Japan. The Museum holds 27, 1986, one of his New York street photographs.",
    },
    {
        "slug": "alec-soth",
        "study_title": "Alec Soth: The Photograph in Sequence",
        "label": "Alec Soth",
        "ulan": ("500122638", "Soth, Alec"),
        "wikidata": "Q979236",
        "alternates": (),
        "artist_pages": (("Artist biography", "https://alecsoth.com/photography/about"),),
        "token_metadata": (("Token metadata, Dog Days, Bogotá #37", "https://arweave.net/RgorxpaWbBKonxa5V3hC4zDrxzzvWvquhxlExHxg68g", "2026-11-29T13:17:47Z"),),
        "areas": ["documentary photography", "photobooks", "portraiture"],
        "summary": "Alec Soth builds photographic projects as sequences and books, from Sleeping by the Mississippi (2004) onward. The Collection holds four photographs from Dog Days, Bogotá, made in Colombia in 2003.",
    },
    {
        "slug": "richard-renaldi",
        "study_title": "Richard Renaldi: Strangers Before the View Camera",
        "label": "Richard Renaldi",
        "ulan": None,
        "wikidata": "Q30323553",
        "authority_extra": (("George Eastman Museum, Richard Renaldi: Manhattan Sunday", "https://eastman.org/richard-renaldi-manhattan-sunday"),),
        "alternates": (),
        "artist_pages": (("Aperture author biography", "https://store.aperture.org/products/touching-strangers"),),
        "token_metadata": (("Token metadata, Touching Strangers – Jane, Teressa, Robert, and Thomas", "https://ipfs.io/ipfs/QmdayAi9fFxnWW78CDseNFAQ8zKgy3ema97392KE2FWwTp/32", "2026-11-29T13:17:33Z"),),
        "areas": ["portraiture", "large-format photography"],
        "summary": "Richard Renaldi photographs people he meets in public with an eight-by-ten-inch view camera. In Touching Strangers, begun in 2007, he poses strangers together in physical contact, often in the poses people keep for family and partners.",
    },
    {
        "slug": "sally-davies",
        "study_title": "Sally Davies: New Yorkers at Home",
        "label": "Sally Davies",
        "ulan": None,
        "wikidata": "Q3945647",
        "alternates": (),
        "artist_pages": (("Artist biography", "https://www.sallydaviesphoto.com/content.html?page=1"),),
        "token_metadata": (("Token metadata, New Yorkers – Charlie Romanofski", "https://ipfs.io/ipfs/QmYPYrcYTqdaodeUBUYnGHfpVXzZYfA79LUfu4HhPy78G3/58", "2026-11-29T13:17:33Z"),),
        "areas": ["street photography", "portraiture", "painting"],
        "summary": "Sally Davies, a painter and photographer who grew up in Canada, moved to New York in 1983 and has photographed the Lower East Side and the East Village for decades. In New Yorkers she photographs the city's residents at home, among the things they have gathered.",
    },
    {
        "slug": "laurent-chevalier",
        "study_title": "Laurent Chevalier: Black New York on 35mm Film",
        "label": "Laurent Chevalier",
        "ulan": None,
        "wikidata": None,
        "authority_extra": (("The Metropolitan Museum of Art, Watson Library, Enough by Laurent B. Chevalier", "https://www.metmuseum.org/perspectives/library-black-history-month-2023"),),
        "alternates": (("Laurent B. Chevalier", "published_source", "Artist website", "https://www.laurentbchevalier.com/about", "B"),),
        "artist_pages": (("Artist biography", "https://www.laurentbchevalier.com/about"), ("Laurent B. Chevalier, Enough, 2014–2019", "https://www.laurentbchevalier.com/enough")),
        "token_metadata": (("Token metadata, Enough – #71", "https://ipfs.io/ipfs/QmaXAk7oTKeP8mTZHRrgzrAuXthy8DyKF9AfRfWB2XnMcR/42", "2026-11-29T13:17:24Z"),),
        "areas": ["street photography", "black-and-white film photography", "filmmaking"],
        "summary": "Laurent Chevalier photographs Black life in New York on black-and-white film. Enough, made between 2014 and 2019, was published by Kris Graves Projects in 2020, with poems by Jamila Lysicott.",
    },
    {
        "slug": "pelle-cass",
        "study_title": "Pelle Cass: A Place Gathered over Time",
        "label": "Pelle Cass",
        "ulan": ("500081266", "Cass, Pelle"),
        "wikidata": "Q133628903",
        "alternates": (),
        "artist_pages": (("Artist CV", "https://pellecass.com/cv"),),
        "token_metadata": (("Token metadata, Frog Pond, Summer", "https://ipfs.io/ipfs/Qmcv7yTDRayVt8mL6bhmtA5AzRFqaYpemSsLWKHCF7k9ui/metadata.json", "2026-11-29T13:17:48Z"),),
        "areas": ["composite photography", "street photography"],
        "summary": "Pelle Cass makes composite photographs from many exposures of one place, keeping some figures and leaving out the rest without altering any. He has worked this way since Selected People, begun in 2008, and turned the method on sport in Crowded Fields (2017–2019).",
    },
)


# Public collections holding each artist's work, in the format of
# scripts/artist_public_collections.py: the institution's own collection page
# for the artist or object, label for the visitor, object number or page kind
# in the note, alphabetical by institution. Richard Renaldi and Sally Davies
# have no holding with such a source. Laurent Chevalier's book Enough is in
# museum libraries, which hold the book, not his photographs.
HOLDINGS_AT = "2026-11-29T16:03:33Z"
POMPIDOU_AT = "2026-11-29T16:03:23Z"
# Holdings named in the biographies of Assembly's catalogue and found on the
# institution's own collection page, fetched again at 20:30 UTC.
CATALOGUE_HOLDINGS_AT = "2026-11-29T20:30:00Z"
HOLDINGS: dict[str, list[dict[str, Any]]] = {
    "joel-meyerowitz": [
        holding("Art Institute of Chicago", None, "Hartwig House, Truro, Cape Cod", "collection object page",
                "https://www.artic.edu/artworks/58356", WEB_AT),
        holding("Brooklyn Museum", None, "Provincetown, Cape Cod", "1994.179.2",
                "https://www.brooklynmuseum.org/objects/153407", WEB_AT),
        holding("Centre Pompidou, Musée national d'art moderne", "Paris", "Provincetown cape cod", "AM 1985-274",
                "https://www.centrepompidou.fr/en/ressources/oeuvre/cGX8dE", POMPIDOU_AT),
        holding("The Cleveland Museum of Art", None, "Man on Champs Élysées", "2021.202",
                "https://www.clevelandart.org/art/2021.202", HOLDINGS_AT),
        holding("Harvard Art Museums", "Cambridge, Massachusetts", "Provincetown", "2012.280",
                "https://harvardartmuseums.org/collections/object/342927", WEB_AT),
        holding("The J. Paul Getty Museum", "Los Angeles", "Steel on East Side of Site", "collection person page",
                "https://www.getty.edu/art/collection/person/104Y7X", WEB_AT),
        holding("Minneapolis Institute of Art", None, "Truro, Cape Cod", "78.14",
                "https://collections.artsmia.org/art/2527", HOLDINGS_AT),
        holding("The Museum of Modern Art", "New York", "Clothesline, Provincetown, Cape Cod", "collection object page; purchased 1977",
                "https://www.moma.org/collection/works/46184", WEB_AT),
        holding("San Francisco Museum of Modern Art", None, None, "collection artist page",
                "https://www.sfmoma.org/artist/Joel_Meyerowitz/", WEB_AT),
        holding("Victoria and Albert Museum", "London", "Cocktail Party, Wellfleet", "PH.1193-2022",
                "https://collections.vam.ac.uk/item/O1480858/", HOLDINGS_AT),
        holding("Walker Art Center", "Minneapolis", None, "collection artist page",
                "https://www.walkerart.org/collections/artist/joel-meyerowitz/", WEB_AT),
        holding("Whitney Museum of American Art", "New York", None, "collection artist page",
                "https://whitney.org/artists/3504", WEB_AT),
    ],
    "bruce-gilden": [
        holding("The Cleveland Museum of Art", None, "Palermo Dogs", "2021.38",
                "https://www.clevelandart.org/art/2021.38", HOLDINGS_AT),
        holding("Harvard Art Museums", "Cambridge, Massachusetts", "New York City", "2.2002.584",
                "https://harvardartmuseums.org/collections/object/159105", WEB_AT),
        holding("The J. Paul Getty Museum", "Los Angeles", "Untitled, Milwaukee State Fair", "collection person page; 2015.95",
                "https://www.getty.edu/art/collection/person/105KT6", WEB_AT),
        holding("The Museum of Modern Art", "New York", "New York City", "collection object page",
                "https://www.moma.org/collection/works/52158", WEB_AT),
        holding("Victoria and Albert Museum", "London", "Haiti, 1988", "RPS.2166-2024",
                "https://collections.vam.ac.uk/item/O1785498/", HOLDINGS_AT),
    ],
    "alec-soth": [
        holding("Art Institute of Chicago", None, "Untitled 26, from the series Dog Days, Bogotá", "collection object page",
                "https://www.artic.edu/artworks/198466", WEB_AT),
        holding("The Cleveland Museum of Art", None, "Misty", "2007.235",
                "https://www.clevelandart.org/art/2007.235", HOLDINGS_AT),
        holding("The J. Paul Getty Museum", "Los Angeles", None, "collection person page; 2010.42, 2015.96",
                "https://www.getty.edu/art/collection/person/105F24", WEB_AT),
        holding("Los Angeles County Museum of Art", None, "Charles, Vasa, MN", "M.2003.131.7",
                "https://collections.lacma.org/object/125039", CATALOGUE_HOLDINGS_AT),
        holding("Minneapolis Institute of Art", None, "Charles, Vasa, Minnesota", "2007.110.2",
                "https://collections.artsmia.org/art/105014", HOLDINGS_AT),
        holding("The Museum of Modern Art", "New York", "Charles, Vasa, Minnesota", "collection object page",
                "https://www.moma.org/collection/works/149860", WEB_AT),
        holding("San Francisco Museum of Modern Art", None, "The Hewlett-Packard garage, Palo Alto", "collection artist page",
                "https://www.sfmoma.org/artist/Alec_Soth/", WEB_AT),
        holding("Walker Art Center", "Minneapolis", "Bogotá Funsaver", "collection artist page, 58 works on 29 November 2026",
                "https://www.walkerart.org/collections/artist/alec-soth/", WEB_AT),
        holding("Whitney Museum of American Art", "New York", "Charles, Vasa, MN", "collection artist page; 2004.20",
                "https://whitney.org/artists/9258", WEB_AT),
    ],
    "pelle-cass": [
        holding("Addison Gallery of American Art", "Andover, Massachusetts", "Red House", "1983.8",
                "https://addison.andover.edu/search-the-collection/?embark_query=/objects-1/info/7565?records=60&sort=0&objectName=Red%20House", CATALOGUE_HOLDINGS_AT),
        holding("Harvard Art Museums", "Cambridge, Massachusetts", "Untitled", "P1982.125",
                "https://harvardartmuseums.org/collections/object/286064", WEB_AT),
    ],
}


def _holdings(slug: str) -> list[dict[str, Any]]:
    items = HOLDINGS.get(slug, [])
    if items != sorted(items, key=sort_key):
        raise ValueError(f"public-collection holdings for {slug} are not in institution order")
    added = [holding_evidence(item) for item in items]
    urls = [item["uri"] for item in added]
    if len(urls) != len(set(urls)):
        raise ValueError(f"repeated public-collection source for {slug}")
    return added


def _ev(label: str, uri: str, observed_at: str, evidence_class: str) -> dict[str, Any]:
    return {"label": label, "uri": uri, "observed_at": observed_at, "evidence_class": evidence_class}


def _authority_links(m: Any, artist: dict[str, Any]) -> list[dict[str, Any]]:
    links = []
    if artist["ulan"]:
        links.append(_ev(f"Getty ULAN {artist['ulan'][0]}", f"https://vocab.getty.edu/page/ulan/{artist['ulan'][0]}", WEB_AT, "D"))
    if artist["wikidata"]:
        links.append(_ev(f"Wikidata {artist['wikidata']}", f"https://www.wikidata.org/wiki/{artist['wikidata']}", WEB_AT, "D"))
    for label, uri in artist.get("authority_extra", ()):
        links.append(_ev(label, uri, WEB_AT, "D"))
    return links


def add_records(m: Any, records: dict[str, dict[str, Any]], identity_indexes: dict[str, dict[str, str]], finish: Any, reviewed: bool) -> None:
    """Emit the B02 AGENT and ARTIST entities into the generated projection."""

    references = list(REFERENCES)
    for artist in ARTISTS:
        key = _source_key(artist["slug"])
        art_id = identity_indexes["ARTIST"][key]
        agt_id = identity_indexes["AGENT"][key]
        study_path = f"{STUDY_ROOT}/{artist['slug']}-artist-practice.md"
        study = m.evidence(artist["study_title"], study_path, AT, "E")
        pages = [_ev(label, uri, WEB_AT, "B") for label, uri in artist["artist_pages"]]
        tokens = [_ev(label, uri, observed, "B") for label, uri, observed in artist["token_metadata"]]
        authority_links = _authority_links(m, artist)

        variants = [{
            "value": artist["label"],
            "variant_role": "preferred",
            "source_kind": "published_source",
            "evidence_refs": [*tokens, pages[0]],
        }]
        if artist["ulan"]:
            variants.append({
                "value": artist["ulan"][1],
                "variant_role": "alternate",
                "source_kind": "authority_record",
                "evidence_refs": [authority_links[0]],
            })
        for value, source_kind, label, uri, evidence_class in artist["alternates"]:
            variants.append({
                "value": value,
                "variant_role": "alternate",
                "source_kind": source_kind,
                "evidence_refs": [_ev(label, uri, WEB_AT, evidence_class)],
            })

        agent_evidence = [*pages, *tokens, *authority_links]
        relative, payload = m.entity(agt_id, "AGENT", artist["label"], None, None, AT, {
            "profile_type": "AGENT",
            "agent_kind": "PERSON",
            "authority": {"authority_status": "established", "authority_record_ids": [], "evidence_refs": agent_evidence},
            "name_variants": variants,
            "role_contexts": ["photographer", "artist in the Assembly Collection"],
        }, references, agent_evidence, reviewed=reviewed)
        _place(records, relative, payload, finish)

        artist_evidence = [study, *pages, *authority_links]
        route = f"/museum/network/artists/{artist['slug']}"
        relative, payload = m.entity(art_id, "ARTIST", artist["label"], artist["slug"], route, AT, {
            "profile_type": "ARTIST",
            "authority": {"authority_status": "established", "authority_record_ids": [agt_id], "evidence_refs": artist_evidence},
            "name_variants": variants,
            "practice": {"summary": artist["summary"], "areas": artist["areas"], "evidence_refs": [study, *_holdings(artist["slug"])]},
        }, [agt_id, *references], artist_evidence, reviewed=reviewed)
        _place(records, relative, payload, finish)


def _place(records: dict[str, dict[str, Any]], relative: str, payload: dict[str, Any], finish: Any) -> None:
    if relative in records:
        raise ValueError(f"duplicate Assembly B02 projection path: {relative}")
    payload["created_at"] = AT
    payload["constructor"] = {"id": ACTOR, "role": "constructor", "observed_at": AT}
    records[relative] = finish(payload, relative)
