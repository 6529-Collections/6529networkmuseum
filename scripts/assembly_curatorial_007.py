"""Series, platforms and the Curated Acquisition of lot 6529NM.2026.007 (The Assembly Collection).

This module runs after the Assembly object, artist and media modules in
``migrate_public_entities.build_records``. It adds:

- one PROJECT_OR_SERIES entity for each series the artists or publishers made
  (``SERIES``), with its essay under ``public/series/``, and extends the
  existing Magnum Photos 75 series (6529NM-PRJ-0006) with the five Assembly
  works;
- one ORGANIZATION for each platform or publisher that issued the works
  (``ORGANIZATIONS``), linked to the series it published and to its works
  outside those series;
- the Curated Acquisition 6529NM-CA-2026-007, which brings together every
  Assembly Work in the graph, and the Gift Acquisitions program's production
  relation to it.

The Works themselves come from the object modules, which leave
``project_or_series_entity_ids`` and ``acquisition_entity_ids`` empty. This
module fills both fields on each Work, so the Work, the series and the
acquisition always agree. The accession entity 6529NM-ACC-ENT-0006 belongs to
the object modules.

Groupings in the gift proposal that are not series (Quantum Art, Carousel
Curated and the moving-image group) have no series entity. Their platforms are
organizations.

Run ``python scripts/assembly_curatorial_007.py --inventories`` to add this
module's identity, slug, alias and relation rows to the governed inventories.
It binds only the Works the inventories already hold, so it is safe to rerun
after more Works arrive.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
ACTOR = "claude-task:assembly-curatorial-007"
LOT = "6529NM.2026.007"
BASE = f"records/accessions/{LOT}"
SERIES_ROOT = f"{BASE}/public/series"
CERT = "6529NM-ACC-2026-007"
CERT_PATH = f"{BASE}/accession-certificate.json"
GAA = f"{LOT}.GAA-01"
GAA_PATH = f"{BASE}/gift-acceptance-authorization.json"
WAVE_OBS = "6529NM-WAVE-OBS-2026-11-29-004"
WAVE_OBS_PATH = "records/proposed-gifts/6529NM-PG-2026-004/wave-status-observation.json"
GOV = "6529NM-GOV-1623969"
CUSTODY_PATH = "evidence/assembly-collection-custody/summary.json"
DEED_PATH = "evidence/deed-of-gift-2026-11-29/summary.json"
COLLECTION_ESSAY = f"{BASE}/public/assembly-collection.md"
GIFT_ESSAY = f"{BASE}/public/gift-and-acquisition.md"
ACQUISITION = "6529NM-CA-2026-007"
ACQUISITION_SLUG = "the-assembly-collection"
ACQUISITION_TITLE = "The Assembly Collection"
ACCESSION = "6529NM-ACC-ENT-0006"
GIFT_PROGRAM = "6529NM-AP-ENT-0001"
MAGNUM_PROJECT = "6529NM-PRJ-0006"
SELECTED_AT = "2026-11-29T13:24:43.051Z"
ACCEPTED_AT = "2026-11-29T13:30:00.000Z"
ACCESSIONED_AT = "2026-11-29T14:15:00.000Z"
CONSTRUCTED_AT = "2026-11-29T17:00:00.000Z"
RECORD_VERSION = "1.0.0"
SCHEDULE = range(1, 161)
PROJECT_ROUTE = "/museum/network/projects/"
ORGANIZATION_ROUTE = "/museum/network/organizations/"
ACQUISITION_ROUTE = "/museum/network/acquisitions/"


def object_id(number: int) -> str:
    return f"{LOT}.{number:03d}"


def work_id(number: int) -> str:
    return f"6529NM-W-{99 + number:04d}"


def schedule_number(work: str) -> int:
    return int(work.rsplit("-", 1)[1]) - 99


# Series that their artists or publishers made. Each tuple:
# (PRJ, slug, title, maker entity IDs, schedule numbers, relation basis, scope statement)
SERIES: list[tuple[str, str, str, list[str], list[int], str, str]] = [
    ("6529NM-PRJ-0200", "dream-house", "Dream House", ["6529NM-ART-0100"], [45, 46, 47, 48, 49], "artist_defined",
     "Gregory Crewdson's 2002 portfolio of twelve staged photographs of family life, made with film actors, issued as NFTs by Fellowship in 2022. The Museum holds the exterior Untitled, 2002 with its two contact prints and two Polaroid studies."),
    ("6529NM-PRJ-0201", "dog-days-bogota", "Dog Days, Bogotá", ["6529NM-ART-0112"], [75, 76, 77, 78], "artist_defined",
     "Alec Soth's photographs of Bogotá, made in 2003 during the adoption of his daughter, published by Steidl in 2007 and issued as NFTs by Assembly in 2022. The Museum holds four of them."),
    ("6529NM-PRJ-0202", "the-afronauts", "The Afronauts", ["6529NM-ART-0140"], [55, 56, 57, 58, 59], "artist_defined",
     "Cristina de Middel's 2012 series of staged photographs about the Zambian space programme of 1964, self-published as a book in 2012 and issued as NFTs in 2021. The Museum holds five of them."),
    ("6529NM-PRJ-0204", "who-we-are", "WHO WE ARE", [], [67, 68, 69, 70, 87, 88, 89, 90, 91, 92], "source_project_record",
     "Obscura's portrait project of people in the NFT world, made by photographers from that world under a grant to 100 photographers and issued in two chapters in 2021 and 2022. The Museum holds ten portraits by eight photographers."),
    ("6529NM-PRJ-0205", "alejandro-cartagena-archive", "The Alejandro Cartagena Archive", ["6529NM-ART-0150"], list(range(111, 136)), "artist_defined",
     "Found twentieth-century photographs from Mexico that Alejandro Cartagena collected at flea markets and issued in 2021 as unique NFTs, each a scan of a whole silver gelatin print, sorted into titled groups. The Museum holds twenty-five."),
    ("6529NM-PRJ-0207", "library-of-obsolescence", "Library of Obsolescence", ["6529NM-ART-0151"], [143, 144, 145, 146, 147, 148], "artist_defined",
     "Mickey Smith's NFT triptychs of bound periodicals photographed in libraries as the last reader left them, from her project Volume. The Museum holds the complete EBONY and LOOK triptychs."),
    ("6529NM-PRJ-0208", "aeroglyph-variations", "Aeroglyph Variations", ["6529NM-ART-0164"], [1, 2, 3], "artist_defined",
     "Fifty-five photographs that Reuben Wu made of one view of the New Mexico badlands on 12 and 13 December 2021, each with a different figure of light drawn by a drone, commissioned for Obscura Curated. The Museum holds three."),
    ("6529NM-PRJ-0209", "apiary", "Apiary", ["6529NM-ART-0190"], [71, 72, 73, 74], "artist_defined",
     "Robin Friend's night photographs of Lewes around Guy Fawkes Night, published by Loose Joints in 2021 and issued as forty-three NFTs on Foundation. The Museum holds four."),
    ("6529NM-PRJ-0210", "gods-people", "God's People", ["6529NM-ART-0192"], [15, 16, 18, 20], "artist_defined",
     "Chadwick Tyler's ongoing series of portraits, landscapes and still lifes of the American South, begun in 2013 and issued as numbered single editions on Foundation. The Museum holds four, made between 2015 and 2021."),
    ("6529NM-PRJ-0211", "southern-horror", "Southern Horror", ["6529NM-ART-0142"], [155, 156, 157], "artist_defined",
     "Kris Graves's photographs of memorials and monuments in the American South, made on a National Geographic commission and issued as numbered NFTs in 2021. The Museum holds three."),
    ("6529NM-PRJ-0212", "serce-matki", "Serce Matki", ["6529NM-ART-0181"], [140, 141, 142], "artist_defined",
     "Claudia Pawlak's 2019 photographs of her mother, made from the papers her mother kept and from portraits, issued as eleven NFTs. The Museum holds three."),
    ("6529NM-PRJ-0215", "bastard-countryside", "Bastard Countryside", ["6529NM-ART-0190"], [21], "artist_defined",
     "Robin Friend's large-format photographs of the margins of the British landscape, begun in 2003 and published by Loose Joints in 2018. The Museum holds one."),
    ("6529NM-PRJ-0216", "privileged-mediocrity", "Privileged Mediocrity", ["6529NM-ART-0142"], [41], "artist_defined",
     "Kris Graves's photographs of the monuments and public spaces through which American power remembers itself, published as a book in 2021. The Museum holds one, issued by Quantum Art."),
    ("6529NM-PRJ-0217", "in-translation", "In Translation", ["6529NM-ART-0181"], [54], "artist_defined",
     "Claudia Pawlak's 2022 series of 25 plants generated by a machine-learning model and printed as cyanotypes, issued by Obscura Foundry. The Museum holds one."),
    ("6529NM-PRJ-0218", "the-endings", "The Endings", ["6529NM-ART-0156"], [94, 104], "artist_defined",
     "Caitlin Cronenberg and Jessica Ennis's book of 28 staged stories about the end of a relationship, published by Chronicle Books in 2018 and reissued as NFTs in 2022. The Museum holds the single edition Slow Burn and copy 431 of the NFT book."),
]
MAGNUM_WORKS = [98, 99, 100, 101, 102]
MAGNUM_ESSAY = f"{SERIES_ROOT}/magnum-photos-75-assembly.md"


def series_essay(slug: str) -> str:
    return f"{SERIES_ROOT}/{slug}.md"


# Platforms and publishers. Each entry: ORG, slug, label, kind, roles, history, name variants, sources,
# series it published (PRJ), series it originated (PRJ), works outside those series it issued (n), role.
ORGANIZATIONS: list[dict[str, Any]] = [
    {
        "id": "6529NM-ORG-0120", "slug": "quantum-art", "label": "Quantum Art", "kind": "platform",
        "roles": ["photography NFT platform", "issuer of Quantum Curated"],
        "history": "Quantum Art announced itself in August 2021 as a platform for NFT photographic artworks. By November 2021 it curated and released collections by photographers under the name Quantum Curated, among them Julie Blackmon, Joey L and Sally Davies, from a contract deployed on 2 November 2021.",
        "names": ["Quantum Art"],
        "sources": [("Quantum Art home page, archived 13 August 2021", "https://web.archive.org/web/20210813004813/https://quantum.art/", "B"),
                    ("Quantum Art home page, archived 28 November 2021", "https://web.archive.org/web/20211128003334/https://www.quantum.art/", "B"),
                    ("Quantum Art contract", "https://etherscan.io/address/0x46ac8540d698167fcbb9e846511beb8cf8af9bd8", "A")],
        "publishes": ["6529NM-PRJ-0216"], "originates": [],
        "works": [n for n in range(28, 45) if n != 41], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0121", "slug": "obscura", "label": "Obscura", "kind": "platform",
        "roles": ["photography NFT platform", "commissioner of Obscura Curated and Obscura Foundry", "originator of WHO WE ARE"],
        "history": "Obscura is an organization for photographers working with NFTs, founded in October 2021 by Alejandro Cartagena, Cooper Ray, Tony Herrera and Wim Van Cappellen. It paid photographers through seasonal commissions, among them Obscura Curated and Obscura Foundry, through the WHO WE ARE grant to 100 photographers, and through community projects such as Carousel Curated.",
        "names": ["Obscura", "Obscura DAO"],
        "sources": [("Obscura, About", "https://obscura.io/about", "B"),
                    ("Obscura, Curated commission", "https://obscura.io/commissions/curated", "B"),
                    ("Obscura, Foundry commission", "https://obscura.io/commissions/foundry", "B"),
                    ("Obscura, Community Projects", "https://obscura.io/community-projects", "B")],
        "publishes": ["6529NM-PRJ-0208", "6529NM-PRJ-0217"], "originates": ["6529NM-PRJ-0204"],
        "works": [50, 51, 52, 53], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0122", "slug": "carousel-curated", "label": "Carousel Curated", "kind": "archive",
        "roles": ["archive of found slide film", "Obscura community project"],
        "history": "Carousel Curated is an archive of found colour slides issued as NFTs under Obscura, which describes it as an ongoing catalogue that aims to become the world's largest archive of found slide film. Each token reproduces one recovered slide and names the person who submitted it. Its first season, Carousel Drop #1, was issued from March 2022.",
        "names": ["Carousel Curated"],
        "sources": [("Obscura, Community Projects", "https://obscura.io/community-projects", "B"),
                    ("Carousel Curated contract, token instances and transfers", "https://eth.blockscout.com/token/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7", "A")],
        "publishes": [], "originates": [],
        "works": [83, 84, 85, 86], "work_role": "publisher",
    },
    {
        "id": "6529NM-ORG-0123", "slug": "foundation", "label": "Foundation", "kind": "platform",
        "roles": ["NFT marketplace", "issuing platform"],
        "history": "Foundation was an Ethereum marketplace on which artists minted their own works as NFTs and sold them at auction. Its shared contract was deployed on 13 January 2021, and its collection factory let artists create contracts of their own. On 27 April 2026 Foundation announced that the platform would remain offline.",
        "names": ["Foundation"],
        "sources": [("Foundation home page, read 29 November 2026", "https://foundation.app/", "B"),
                    ("Foundation shared contract", "https://etherscan.io/address/0x3b3ee1931dc30c1957379fac9aba94d1c48a5405", "A")],
        "publishes": ["6529NM-PRJ-0209", "6529NM-PRJ-0210", "6529NM-PRJ-0215"], "originates": [],
        "works": [11, 12, 13, 14, 17, 19, 22, 23, 24], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0124", "slug": "opensea", "label": "OpenSea", "kind": "platform",
        "roles": ["NFT marketplace", "issuer and metadata host of the OpenSea Shared Storefront"],
        "history": "OpenSea is a marketplace for NFTs, founded in 2017. Its Shared Storefront is a single ERC-1155 contract for tokens made by many creators, which mints each token at its first transfer. OpenSea's API serves the metadata of the Shared Storefront tokens, and its servers hold their images.",
        "names": ["OpenSea", "OpenSea Shared Storefront"],
        "sources": [("Y Combinator, OpenSea", "https://www.ycombinator.com/companies/opensea", "D"),
                    ("OpenSea, Creator FAQ", "https://support.opensea.io/en/articles/8867028-creator-faq", "B"),
                    ("OpenSea Shared Storefront, verified contract source", "https://eth.blockscout.com/address/0x495f947276749Ce646f68AC8c248420045cb7b5e?tab=contract", "A")],
        "publishes": ["6529NM-PRJ-0205", "6529NM-PRJ-0207", "6529NM-PRJ-0211", "6529NM-PRJ-0212"], "originates": [],
        "works": [108, 109, 110, 136, 137, 138, 139, 149, 150, 151, 152, 153, 154, 158, 159], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0125", "slug": "nifty-gateway", "label": "Nifty Gateway", "kind": "platform",
        "roles": ["NFT marketplace", "issuing platform"],
        "history": "Nifty Gateway was an NFT marketplace founded in 2018 by Duncan and Griffin Cock Foster and bought by the exchange Gemini in November 2019. It sold NFTs in releases called drops. It closed on 23 April 2026.",
        "names": ["Nifty Gateway"],
        "sources": [("Nifty Gateway home page, read 29 November 2026", "https://niftygateway.com/", "B"),
                    ("CoinDesk, Nifty Gateway NFT marketplace guide", "https://www.coindesk.com/learn/nifty-gateway-nft-marketplace-a-beginners-guide", "D")],
        "publishes": [], "originates": [],
        "works": [80], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0126", "slug": "assembly", "label": "Assembly", "kind": "publisher",
        "roles": ["gallery and agency for photography", "publisher of NFT releases"],
        "history": "Assembly was a gallery and agency for photography and lens-based art, founded by Ashlyn Davis Burns and Shane Lavalette. It launched online in March 2021 and opened a gallery in Houston in May 2022. Its NFT releases, among them Alec Soth's Dog Days, Bogotá, open with the words “Assembly presents”.",
        "names": ["Assembly"],
        "sources": [("Maxwell Rabb, “How Assembly Propels Mid-Career Artists to New Heights,” Artsy, 22 December 2023", "https://www.artsy.net/article/artsy-editorial-assembly-propels-mid-career-artists-new-heights", "D"),
                    ("Artsy, Assembly", "https://www.artsy.net/partner/assembly", "D"),
                    ("Lavalette, studio site", "https://www.lavalette.com/", "B")],
        "publishes": ["6529NM-PRJ-0201"], "originates": [],
        "works": [136, 158, 159], "work_role": "publisher",
    },
    {
        "id": "6529NM-ORG-0127", "slug": "fellowship", "label": "Fellowship", "kind": "publisher",
        "roles": ["gallery for digital art", "publisher of NFT releases"],
        "history": "Fellowship describes itself as a contemporary art gallery for digital art. It presented Gregory Crewdson's Dream House as an online exhibition from 15 August to 15 September 2022 and issued its tokens on a contract deployed on 19 April 2022.",
        "names": ["Fellowship"],
        "sources": [("Fellowship, About", "https://fellowship.xyz/about-us", "B"),
                    ("Fellowship, Dream House by Gregory Crewdson", "https://fellowship.xyz/exhibition/dream-house-by-gregory-crewdson", "B")],
        "publishes": ["6529NM-PRJ-0200"], "originates": [],
        "works": [], "work_role": "publisher",
    },
]


# ---------------------------------------------------------------------------
# Relation identities. Every relation keeps the ID of its fixed position, so a
# Work that arrives later takes the ID reserved for it and no ID moves.
#   2500-2659  CURATED_ACQUISITION_BRINGS_TOGETHER_WORK, by schedule number
#   2660-2741  PROJECT_CONTEXTUALIZES_WORK, in SERIES order then Magnum
#   2742-2768  series makers, originators and publishers
#   2769-2820  platform to Work
#   2821       Gift Acquisitions produces the acquisition
# 2500-2699 is the curatorial block, 2700-2799 came with the acquisition from
# the lot shell, and 2800-2849 is claimed here as overflow (no other block).
def relation_plan() -> list[tuple[str, str, str, str, dict[str, Any], int | None]]:
    """(relation ID, type, source, target, qualifier, schedule number the relation depends on)."""

    rows: list[tuple[str, str, str, str, dict[str, Any], int | None]] = []
    for n in SCHEDULE:
        rows.append((f"6529NM-REL-{2499 + n:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", ACQUISITION, work_id(n), {"display_order": n}, n))
    next_id = 2660
    for project, _slug, _title, _makers, numbers, _basis, _scope in SERIES:
        for n in numbers:
            rows.append((f"6529NM-REL-{next_id:04d}", "PROJECT_CONTEXTUALIZES_WORK", project, work_id(n), {}, n))
            next_id += 1
    for n in MAGNUM_WORKS:
        rows.append((f"6529NM-REL-{next_id:04d}", "PROJECT_CONTEXTUALIZES_WORK", MAGNUM_PROJECT, work_id(n), {}, n))
        next_id += 1
    assert next_id == 2742, next_id
    for project, _slug, _title, makers, _numbers, _basis, _scope in SERIES:
        for maker in makers:
            rows.append((f"6529NM-REL-{next_id:04d}", "AGENT_PLAYS_ROLE", maker, project, {"role": "creator"}, None))
            next_id += 1
    for org in ORGANIZATIONS:
        for project in org["originates"]:
            rows.append((f"6529NM-REL-{next_id:04d}", "ORGANIZATION_ORIGINATES_PROJECT", org["id"], project, {"role": "originator"}, None))
            next_id += 1
    for org in ORGANIZATIONS:
        for project in org["publishes"]:
            rows.append((f"6529NM-REL-{next_id:04d}", "ORGANIZATION_PUBLISHES_PROJECT", org["id"], project, {"role": "publisher"}, None))
            next_id += 1
    assert next_id == 2769, next_id
    for org in ORGANIZATIONS:
        for n in org["works"]:
            rows.append((f"6529NM-REL-{next_id:04d}", "AGENT_PLAYS_ROLE", org["id"], work_id(n), {"role": org["work_role"]}, n))
            next_id += 1
    assert next_id == 2821, next_id
    rows.append(("6529NM-REL-2821", "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", GIFT_PROGRAM, ACQUISITION, {}, None))
    return rows


def present_numbers(identity_inventory: dict[str, Any]) -> list[int]:
    """Schedule numbers whose Work the governed inventory binds."""

    bound = {row["entity_id"] for row in identity_inventory["identity_bindings"]["WORK"]}
    return [n for n in SCHEDULE if work_id(n) in bound]


def present_series(identity_inventory: dict[str, Any]) -> list[tuple[str, str, str, list[str], list[int], str, str]]:
    """Series with at least one Work in the graph. A series without Works cannot exist."""

    present = set(present_numbers(identity_inventory))
    return [row for row in SERIES if present.intersection(row[4])]


def active_relations(identity_inventory: dict[str, Any]) -> list[tuple[str, str, str, str, dict[str, Any], int | None]]:
    present = set(present_numbers(identity_inventory))
    projects = {row[0] for row in present_series(identity_inventory)}
    if present.intersection(MAGNUM_WORKS):
        projects.add(MAGNUM_PROJECT)
    rows = []
    for row in relation_plan():
        _relation_id, kind, source, target, _qualifier, n = row
        if n is not None and n not in present:
            continue
        if target.startswith("6529NM-PRJ-") and target not in projects:
            continue
        if kind == "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION" and not present:
            continue
        if source == ACQUISITION and not present:
            continue
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Inventories


def _array_end(text: str, key: str, indent: str) -> int:
    # Match the key at its own indentation: "source_aliases" is also a field
    # inside each required_bootstrap_curated_acquisitions row.
    cursor = text.index("\n" + indent + '"' + key + '":')
    cursor = text.index("[", cursor)
    depth = 0
    in_string = False
    escaped = False
    for index in range(cursor, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
            if depth == 0:
                return index
    raise ValueError(f"unterminated array {key}")


def _append(text: str, key: str, blocks: list[str], indent: str = "  ") -> str:
    """Append preformatted elements to a JSON array without reformatting the file."""

    if not blocks:
        return text
    close = _array_end(text, key, indent)
    last = text.rindex("}", 0, close) + 1
    return text[:last] + "".join("," + block for block in blocks) + text[last:]


def _row(value: dict[str, Any], indent: str) -> str:
    return "\n" + indent + json.dumps(value, ensure_ascii=False)


def update_inventories() -> None:
    identity_path = ROOT / "schemas" / "public-entity-identity-inventory.json"
    relation_path = ROOT / "schemas" / "public-relation-identity-inventory.json"
    text = identity_path.read_text(encoding="utf-8")
    identity = json.loads(text)
    bindings = identity["identity_bindings"]
    bound = {entity_type: {row["entity_id"] for row in rows} for entity_type, rows in bindings.items()}
    series = present_series(identity)
    has_works = bool(present_numbers(identity))
    project_rows = [
        _row({"source_key": f"assembly-series:{slug}", "entity_id": project}, "      ")
        for project, slug, *_rest in series if project not in bound["PROJECT_OR_SERIES"]
    ]
    organization_rows = [
        _row({"source_key": org["slug"], "entity_id": org["id"]}, "      ")
        for org in ORGANIZATIONS if org["id"] not in bound["ORGANIZATION"]
    ]
    acquisition_rows = [] if ACQUISITION in bound["CURATED_ACQUISITION"] or not has_works else [
        _row({"source_key": ACQUISITION_SLUG, "entity_id": ACQUISITION}, "      ")
    ]
    slugged = {row["entity_id"] for row in identity["public_slug_inventory"]}
    slug_rows = [
        _row({"entity_id": project, "entity_type": "PROJECT_OR_SERIES", "preferred_label": title, "public_slug": slug, "canonical_route": PROJECT_ROUTE + slug}, "    ")
        for project, slug, title, *_rest in series if project not in slugged
    ] + [
        _row({"entity_id": org["id"], "entity_type": "ORGANIZATION", "preferred_label": org["label"], "public_slug": org["slug"], "canonical_route": ORGANIZATION_ROUTE + org["slug"]}, "    ")
        for org in ORGANIZATIONS if org["id"] not in slugged
    ]
    required = {row["entity_id"] for row in identity["required_bootstrap_curated_acquisitions"]}
    required_rows = [] if ACQUISITION in required or not has_works else [_row({
        "entity_id": ACQUISITION, "preferred_label": ACQUISITION_TITLE, "public_slug": ACQUISITION_SLUG,
        "source_aliases": ["6529NM-PG-2026-004", LOT, CERT],
    }, "    ")]
    aliases = {row["alias"] for row in identity["acquisition_aliases"]}
    alias_rows = [
        _row({"alias": alias, "canonical_entity_id": ACQUISITION, "alias_kind": kind}, "    ")
        for alias, kind in (("6529NM-PG-2026-004", "proposal"), (LOT, "accession_lot"), (CERT, "accession_record"))
        if alias not in aliases and has_works
    ]
    source_alias_keys = {(row["alias"], row["alias_type"]) for row in identity["source_aliases"]}
    source_alias_rows = [
        _row({"alias": alias, "alias_type": kind, "canonical_entity_id": ACQUISITION, "route_target": target}, "    ")
        for alias, kind, target in (("6529NM-PG-2026-004", "proposal", True), (LOT, "accession_lot", True), (CERT, "accession_record", False))
        if (alias, kind) not in source_alias_keys and has_works
    ]
    text = _append(text, "required_bootstrap_curated_acquisitions", required_rows)
    text = _append(text, "acquisition_aliases", alias_rows)
    text = _append(text, "source_aliases", source_alias_rows)
    text = _append(text, "public_slug_inventory", slug_rows)
    # The binding types also name the entity_id_patterns keys, so search after identity_bindings.
    head, tail = text.split('\n  "identity_bindings":', 1)
    tail = _append(tail, "ORGANIZATION", organization_rows, "    ")
    tail = _append(tail, "PROJECT_OR_SERIES", project_rows, "    ")
    tail = _append(tail, "CURATED_ACQUISITION", acquisition_rows, "    ")
    text = head + '\n  "identity_bindings":' + tail
    json.loads(text)
    identity_path.write_text(text, encoding="utf-8", newline="\n")

    relation_text = relation_path.read_text(encoding="utf-8")
    relation_inventory = json.loads(relation_text)
    by_id = {row["relation_id"]: row["source_key"] for row in relation_inventory["relation_bindings"]}
    rows = []
    for relation_id, kind, source, target, _qualifier, _n in active_relations(json.loads(text)):
        key = f"{kind}|{source}|{target}"
        if relation_id in by_id:
            if by_id[relation_id] != key:
                raise ValueError(f"{relation_id} is bound to {by_id[relation_id]!r}, not {key!r}")
            continue
        rows.append(_row({"relation_id": relation_id, "source_key": key}, "    "))
    relation_text = _append(relation_text, "relation_bindings", rows, "    ")
    json.loads(relation_text)
    relation_path.write_text(relation_text, encoding="utf-8", newline="\n")
    print(f"Assembly curatorial inventory rows present ({len(rows)} relation rows added)")


# ---------------------------------------------------------------------------
# Records


def _next_version(version: str) -> str:
    major, minor, _patch = (int(part) for part in version.split("."))
    return f"{major}.{minor + 1}.0"


def add_records(m: Any, records: dict[str, dict[str, Any]], relation_indexes: dict[str, str], used_relation_keys: set[str], identity_inventory: dict[str, Any], review_arguments: dict[str, Any] | None = None) -> None:
    """Add the series, platforms and acquisition, and join the Assembly Works to them."""

    args = review_arguments or {"reviewed": False, "reviewer_id": None}
    present = present_numbers(identity_inventory)
    present_works = [work_id(n) for n in present]
    if not present_works:
        # No Assembly Work is in the graph yet: nothing to join.
        return
    for work in present_works:
        if f"records/entities/{work}.json" not in records:
            raise ValueError(f"Assembly curatorial module runs before Work {work} exists; hook it after the object modules")

    ce = m.evidence("Accession certificate 6529NM-ACC-2026-007", CERT_PATH, ACCESSIONED_AT, "B")
    ge = m.evidence("Gift acceptance authorization 6529NM.2026.007.GAA-01", GAA_PATH, ACCEPTED_AT, "B")
    we = m.evidence("Museum Wave WINNER readback of proposal 1623969", WAVE_OBS_PATH, SELECTED_AT, "B")
    ke = m.evidence("Delivery receipts and custody at one finalized block", CUSTODY_PATH, ACCEPTED_AT, "A")
    de = m.evidence("Deed of Gift, signed by the donor", DEED_PATH, ACCESSIONED_AT, "B")
    essay = m.evidence("The Assembly Collection, collection essay", COLLECTION_ESSAY, CONSTRUCTED_AT, "E")
    gift_essay = m.evidence("A Gift of the Assembly Collection, gift narrative", GIFT_ESSAY, CONSTRUCTED_AT, "E")
    lot_refs = [LOT, CERT, GAA]

    def finish(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"Duplicate Assembly curatorial projection path: {relative}")
        payload.update(created_at=CONSTRUCTED_AT, observed_at=CONSTRUCTED_AT, record_version=payload.get("record_version", RECORD_VERSION),
                       constructor={"id": ACTOR, "role": "constructor", "observed_at": CONSTRUCTED_AT})
        if isinstance(payload.get("status_observation"), dict):
            payload["status_observation"]["observed_at"] = CONSTRUCTED_AT
        records[relative] = m.finalize(payload, relative, **args)

    def entity(eid: str, kind: str, label: str, slug: str | None, route: str | None, effective_at: str, profile: dict[str, Any], refs: list[str], evidence: list[dict[str, Any]]) -> None:
        relative, payload = m.entity(eid, kind, label, slug, route, effective_at, profile, refs, evidence, reviewed=args.get("reviewed", False))
        finish(relative, payload)

    def relation(relation_id: str, kind: str, source: str, target: str, qualifier: dict[str, Any], effective_at: str, refs: list[str], evidence: list[dict[str, Any]]) -> None:
        key = m.semantic_relation_key(kind, source, target, qualifier)
        if key in used_relation_keys:
            if relation_indexes.get(key) != relation_id:
                raise ValueError(f"Assembly curatorial relation already asserted under another ID: {key}")
            return
        if relation_indexes.get(key) != relation_id:
            raise ValueError(f"Missing Assembly curatorial relation binding {relation_id}: {key}")
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_id, kind, source, target, qualifier, effective_at, refs, evidence)
        finish(relative, payload)

    def amend(entity_id: str, change: Any, evidence: list[dict[str, Any]], refs: list[str]) -> None:
        """Pop a record built earlier in this run, change it and finalize it again under this module."""

        relative = f"records/entities/{entity_id}.json"
        payload = records.pop(relative)["payload"]
        change(payload)
        payload["references"] = sorted(set(payload["references"]) | set(refs))
        payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | set(refs))
        for item in evidence:
            if item not in payload["evidence_refs"]:
                payload["evidence_refs"].append(item)
        payload["reviewer"] = None
        payload["record_status"] = "review_pending"
        payload["review_status"] = "pending_independent_review"
        payload["entity_status"] = "published" if args.get("reviewed") else "review_pending"
        payload["status_observation"] = {"status_label": payload["entity_status"], "observed_at": CONSTRUCTED_AT, "evidence_refs": evidence}
        finish(relative, payload)

    # Platforms and publishers.
    for org in ORGANIZATIONS:
        sources = [m.evidence(label, uri, CONSTRUCTED_AT, cls) for label, uri, cls in org["sources"]]
        name_variants = [
            {"value": name, "variant_role": "preferred" if index == 0 else "alternate", "source_kind": "published_source", "evidence_refs": sources[:1]}
            for index, name in enumerate(org["names"])
        ]
        profile = {
            "profile_type": "ORGANIZATION", "organization_kind": org["kind"], "history_summary": org["history"], "roles": org["roles"],
            "authority": {"authority_status": "provisional", "authority_record_ids": [], "evidence_refs": sources},
            "name_variants": name_variants,
        }
        refs = [object_id(n) for n in org["works"] if n in present] or lot_refs
        entity(org["id"], "ORGANIZATION", org["label"], org["slug"], ORGANIZATION_ROUTE + org["slug"], CONSTRUCTED_AT, profile, refs, sources)

    # Series.
    makers_by_project: dict[str, list[str]] = {}
    for org in ORGANIZATIONS:
        for project in org["originates"]:
            makers_by_project.setdefault(project, []).append(org["id"])
    for project, slug, title, makers, numbers, basis, scope in present_series(identity_inventory):
        works = [work_id(n) for n in numbers if n in present]
        agents = makers + makers_by_project.get(project, [])
        se = m.evidence(f"{title}, series essay", series_essay(slug), CONSTRUCTED_AT, "E")
        source_ids = [object_id(schedule_number(work)) for work in works]
        profile = {
            "profile_type": "PROJECT_OR_SERIES", "project_type": "series", "project_relation_basis": basis,
            "scope_statement": scope, "agent_entity_ids": agents, "work_entity_ids": works,
            "ownership_boundary": f"{title} exists apart from the Museum. The Museum holds {len(works)} of its works, each a separate Work received in the Assembly Collection.",
            "source_record_ids": source_ids, "evidence_refs": [se, ce],
        }
        entity(project, "PROJECT_OR_SERIES", title, slug, PROJECT_ROUTE + slug, CONSTRUCTED_AT, profile, [*source_ids, *agents, *works, CERT], [se, ce])

    # Magnum Photos 75 takes the five Assembly works by amendment.
    magnum_works = [work_id(n) for n in MAGNUM_WORKS if n in present]
    magnum_evidence = [m.evidence("Magnum Photos 75: Five Photographs from the First Curation", MAGNUM_ESSAY, CONSTRUCTED_AT, "E"), ce]
    magnum_sources = [object_id(n) for n in MAGNUM_WORKS if n in present]

    def extend_magnum(payload: dict[str, Any]) -> None:
        profile = payload["profile"]
        profile["work_entity_ids"] = list(dict.fromkeys([*profile["work_entity_ids"], *magnum_works]))
        profile["source_record_ids"] = list(dict.fromkeys([*profile["source_record_ids"], *magnum_sources, CERT]))
        profile["scope_statement"] = (
            "Magnum Photos 75 was a 2022 anniversary project that brought photographs from the Magnum archive into a tokenized publication context. "
            "The Museum holds five Works accessioned through Conflict at Its Edges and five from the project's first curation received in the Assembly Collection."
        )
        for item in magnum_evidence:
            if item not in profile["evidence_refs"]:
                profile["evidence_refs"].append(item)
        payload["record_version"] = _next_version(payload["record_version"])
        payload["effective_at"] = CONSTRUCTED_AT

    if magnum_works:
        amend(MAGNUM_PROJECT, extend_magnum, magnum_evidence, [*magnum_sources, *magnum_works, CERT])

    # The Curated Acquisition.
    def fact(status: str, at: str, note: str, evidence: list[dict[str, Any]]) -> dict[str, Any]:
        return {"status": status, "as_of": at, "evidence_refs": evidence, "notes": note}

    facts = {
        "mint": fact("not_applicable", ACCESSIONED_AT, "Every token was minted by its artist or publisher before the gift; the gift involved no mint.", [ke]),
        "payment": fact("not_applicable", ACCEPTED_AT, "The 160 works were given without consideration.", [ge]),
        "title": fact("verified", ACCESSIONED_AT, "The donor's Deed of Gift is executed and bound to the 48 delivery transactions.", [de, ce]),
        "custody": fact("verified", ACCEPTED_AT, "The Museum held all 160 tokens at finalized block 26,521,091.", [ke]),
        "rights": fact("verified_with_conditions", ACCESSIONED_AT, "Copyright stays with each holder; each work's rights record states the holder and the terms.", [ce]),
        "technical": fact("verified_with_conditions", ACCESSIONED_AT, "Each work has a technical record. Fifty-two tokens depend on OpenSea's metadata service.", [ce]),
        "preservation": fact("in_progress", ACCESSIONED_AT, "The media of all 160 works are retained with fixity; preservation records continue.", [ce]),
        "display": fact("verified", ACCESSIONED_AT, "The Museum displays every work it holds.", [ce]),
    }
    observations = [
        # The governance record carries the Wave's WINNER readback; the in-memory
        # graph holds no lot Wave observation, so this cites the decision as "selected".
        m.lifecycle_observation("6529NM-CA-OBS-0020", "selected_by_museum_wave_acquisition_review_in_progress", "selected", SELECTED_AT, [GOV, WAVE_OBS],
                                "The Museum Wave selected the 160-token gift in decision 1623969.", [we]),
        m.lifecycle_observation("6529NM-CA-OBS-0021", "acquisition_complete", "accession_review_in_progress", ACCEPTED_AT, [GAA],
                                "The Museum formally accepted the gift after all 160 tokens reached its address.", [ge, ke]),
        m.lifecycle_observation("6529NM-CA-OBS-0022", "accessioned_into_permanent_collection", "accessioned", ACCESSIONED_AT, [CERT],
                                "The gift is accessioned as 6529NM.2026.007 under the donor's Deed of Gift.", [ce, de]),
    ]
    certificate = m.load_json(m.ROOT / CERT_PATH)["payload"]
    source_works = list(certificate["object_ids"])
    profile = {
        "profile_type": "CURATED_ACQUISITION", "title": ACQUISITION_TITLE,
        "thesis": "One hundred and sixty photographic works by more than seventy artists, from Gregory Crewdson's Dream House studies and Cristina de Middel's Afronauts to Alejandro Cartagena's found photographs and the WHO WE ARE portraits of the NFT world, given together and kept together.",
        "acquisition_method": "donation",
        "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [GIFT_PROGRAM], "source_record_ids": [GAA, GOV]},
        "work_entity_ids": present_works, "source_work_record_ids": source_works,
        "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": ACCESSIONED_AT, "evidence_refs": [ce, de]},
        "lifecycle_observations": observations, "collection_effect": "permanent_collection",
        "independent_acquisition_facts": facts, "public_credit": "Gift of punk6529",
        "evidence_refs": [essay, gift_essay, ce, ge],
    }
    entity(ACQUISITION, "CURATED_ACQUISITION", ACQUISITION_TITLE, ACQUISITION_SLUG, ACQUISITION_ROUTE + ACQUISITION_SLUG, ACCESSIONED_AT,
           profile, [*lot_refs, WAVE_OBS, GOV, GIFT_PROGRAM, ACCESSION, *present_works, *source_works], [essay, gift_essay, ce, ge])

    def produce(payload: dict[str, Any]) -> None:
        produced = payload["profile"]["produced_acquisition_entity_ids"]
        if ACQUISITION not in produced:
            produced.append(ACQUISITION)
        payload["record_version"] = _next_version(payload["record_version"])
        payload["effective_at"] = ACCESSIONED_AT

    amend(GIFT_PROGRAM, produce, [ge], [GAA])

    # Each Work names its series and its acquisition.
    projects_by_work: dict[str, list[str]] = {}
    for project, _slug, _title, _makers, numbers, _basis, _scope in present_series(identity_inventory):
        for n in numbers:
            projects_by_work.setdefault(work_id(n), []).append(project)
    for n in MAGNUM_WORKS:
        projects_by_work.setdefault(work_id(n), []).append(MAGNUM_PROJECT)
    for work in present_works:
        relative = f"records/entities/{work}.json"
        payload = records.pop(relative)["payload"]
        profile = payload["profile"]
        profile["project_or_series_entity_ids"] = sorted(set(profile.get("project_or_series_entity_ids", [])) | set(projects_by_work.get(work, [])))
        profile["acquisition_entity_ids"] = sorted(set(profile.get("acquisition_entity_ids", [])) | {ACQUISITION})
        added = [ACQUISITION, *projects_by_work.get(work, [])]
        payload["references"] = sorted(set(payload["references"]) | set(added))
        payload["source_record_ids"] = sorted(set(payload["source_record_ids"]) | set(added))
        payload["payload_sha256"] = "sha256:" + "0" * 64
        records[relative] = m.finalize(payload, relative, **args)

    # Relations.
    for relation_id, kind, source, target, qualifier, n in active_relations(identity_inventory):
        if kind == "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK":
            relation(relation_id, kind, source, target, qualifier, ACCESSIONED_AT, [object_id(n), CERT], [ce])
        elif kind == "PROJECT_CONTEXTUALIZES_WORK":
            slug = next((row[1] for row in SERIES if row[0] == source), None)
            essay_path = series_essay(slug) if slug else MAGNUM_ESSAY
            relation(relation_id, kind, source, target, qualifier, CONSTRUCTED_AT, [object_id(n)],
                     [m.evidence("Series essay", essay_path, CONSTRUCTED_AT, "E")])
        elif kind in {"AGENT_PLAYS_ROLE", "ORGANIZATION_ORIGINATES_PROJECT", "ORGANIZATION_PUBLISHES_PROJECT"} and target.startswith("6529NM-PRJ-"):
            row = next(row for row in SERIES if row[0] == target)
            first = next(n for n in row[4] if n in present)
            # A Project agent relation must carry source records that back the Project.
            relation(relation_id, kind, source, target, qualifier, CONSTRUCTED_AT, [object_id(first)],
                     [m.evidence(f"{row[2]}, series essay", series_essay(row[1]), CONSTRUCTED_AT, "E")])
        elif kind == "AGENT_PLAYS_ROLE":
            org = next(org for org in ORGANIZATIONS if org["id"] == source)
            relation(relation_id, kind, source, target, qualifier, CONSTRUCTED_AT, [object_id(n)],
                     [m.evidence(org["sources"][0][0], org["sources"][0][1], CONSTRUCTED_AT, org["sources"][0][2])])
        elif kind == "ACQUISITION_PROGRAM_PRODUCES_ACQUISITION":
            relation(relation_id, kind, source, target, qualifier, ACCESSIONED_AT, [GAA], [ge])
        else:
            raise ValueError(f"unplanned relation {relation_id}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inventories", action="store_true", help="add this module's rows to the governed inventories")
    args = parser.parse_args(argv)
    if args.inventories:
        update_inventories()
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
