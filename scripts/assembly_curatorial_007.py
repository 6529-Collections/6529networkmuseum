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
DEED_PATH = "evidence/title-instruments/punk6529-deed-of-gift-2026-11-29/signature.json"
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
     "Portraits of people in the NFT world by photographers from that world, paid for by Obscura's grant to 100 photographers and issued in two chapters between December 2021 and January 2022. The Museum holds ten, by eight photographers."),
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
    ("6529NM-PRJ-0211", "southern-horror", "A Southern Horror", ["6529NM-ART-0142"], [155, 156, 157], "artist_defined",
     "Kris Graves's photographs of memorials and monuments in the American South, made on a National Geographic commission and issued as numbered NFTs in 2021. The Museum holds three."),
    ("6529NM-PRJ-0212", "serce-matki", "Serce Matki", ["6529NM-ART-0181"], [140, 141, 142], "artist_defined",
     "Claudia Pawlak's 2019 photographs of her mother, made from the papers her mother kept and from portraits, issued as eleven NFTs. The Museum holds three."),
    ("6529NM-PRJ-0215", "bastard-countryside", "Bastard Countryside", ["6529NM-ART-0190"], [21], "artist_defined",
     "Robin Friend's large-format photographs of the margins of the British landscape, begun in 2003 and published by Loose Joints in 2018. The Museum holds one."),
    ("6529NM-PRJ-0216", "privileged-mediocrity", "Privileged Mediocrity", ["6529NM-ART-0142"], [41], "artist_defined",
     "Kris Graves's photographs of Confederate monuments and of protest in American public space, published as a book with Hatje Cantz and Monolith Editions. The Museum holds one, issued by Quantum Art in 2021."),
    ("6529NM-PRJ-0217", "in-translation", "In Translation", ["6529NM-ART-0181"], [54], "artist_defined",
     "Claudia Pawlak's 2022 series of twenty-five plants generated by a machine-learning model and printed as cyanotypes, issued by Obscura Foundry. The Museum holds one."),
    ("6529NM-PRJ-0218", "the-endings", "The Endings", ["6529NM-ART-0156"], [94, 104], "artist_defined",
     "Caitlin Cronenberg and Jessica Ennis's book of twenty-eight staged stories about the end of a relationship, published by Chronicle Books in 2018 and reissued as NFTs in 2022. The Museum holds the single edition Slow Burn and copy 431 of the NFT book."),
    # Releases on platforms: each collection, drop or release is a series made by its artist.
    ("6529NM-PRJ-0203", "guadalupe", "Guadalupe", ["6529NM-ART-0125"], [28, 107], "artist_defined",
     "Amanda Lopez's photographs of the image of Our Lady of Guadalupe in what the people around her wear, released by Quantum Art in January 2022. The Museum holds two: one from that release and a self-portrait Lopez issued herself in January 2023."),
    ("6529NM-PRJ-0206", "carousel-drop-1", "Carousel Drop #1", [], [83, 84, 85, 86], "source_project_record",
     "The first release of Carousel Curated, eighty found colour slides released as NFTs on 21 and 22 March 2022, most of them by photographers whose names are lost. The Museum holds four."),
    ("6529NM-PRJ-0213", "enough", "Enough", ["6529NM-ART-0115"], [29], "artist_defined",
     "Laurent Chevalier's black-and-white photographs of Black life in New York, made between 2014 and 2019 and released by Quantum Art in January 2022. The Museum holds one."),
    ("6529NM-PRJ-0214", "divine", "Divine", ["6529NM-ART-0124"], [30, 31, 32], "artist_defined",
     "Delphine Diallo's painted and adorned portraits of women and her collages of myth and history, released by Quantum Art in December 2021. The Museum holds three."),
    ("6529NM-PRJ-0219", "rumors-of-arctic-belonging", "Rumors of Arctic Belonging", ["6529NM-ART-0144"], [33], "artist_defined",
     "Kiliii Yuyan's photographs of the everyday North he knows from its villages, boats and ice, released by Quantum Art in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0220", "bushes-and-succulents", "Bushes and Succulents", ["6529NM-ART-0121"], [34, 35], "artist_defined",
     "Mona Kuhn's solarized nudes paired with photographs of succulents, released by Quantum Art in December 2021. The Museum holds one of each."),
    ("6529NM-PRJ-0221", "touching-strangers", "Touching Strangers", ["6529NM-ART-0113"], [36], "artist_defined",
     "Richard Renaldi's large-format portraits of strangers posed together as if they knew one another, begun in 2007 and released by Quantum Art in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0222", "homegrown", "Homegrown", ["6529NM-ART-0101"], [37, 38], "artist_defined",
     "Julie Blackmon's staged photographs of family life in Springfield, Missouri, released by Quantum Art in November 2021. The Museum holds two."),
    ("6529NM-PRJ-0223", "ethiopia", "Ethiopia", ["6529NM-ART-0145"], [39], "artist_defined",
     "Joey L's photographs of people from every region of Ethiopia in the places where they live and work, made over thirteen years and released by Quantum Art in November 2021. The Museum holds one."),
    ("6529NM-PRJ-0224", "new-yorkers", "New Yorkers", ["6529NM-ART-0114"], [40], "artist_defined",
     "Sally Davies's portraits of New Yorkers at home among their things, released by Quantum Art in November 2021. The Museum holds one."),
    ("6529NM-PRJ-0225", "rizzo-collection", "Rizzo Collection", ["6529NM-ART-0122"], [42], "artist_defined",
     "One hundred of Alberto Rizzo's works, from fashion pictures to series of street shadows and cut paper, selected by his family and BeetsDAO and released by Quantum Art in November 2021. The Museum holds one."),
    ("6529NM-PRJ-0226", "anxious-pleasures", "Anxious Pleasures", ["6529NM-ART-0123"], [43, 44], "artist_defined",
     "Amy Elkins's daily self-portraits of the first year of the pandemic, printed as cyanotypes and released by Quantum Art in November 2021. The Museum holds two."),
    ("6529NM-PRJ-0227", "tea-soaked-madeleines", "Tea Soaked Madeleines", ["6529NM-ART-0170"], [50], "artist_defined",
     "Josip Artuković's photographs of his family and its house as carriers of an inherited past, commissioned for Obscura Foundry in 2022. The Museum holds one."),
    ("6529NM-PRJ-0228", "point-of-entry", "POINT OF ENTRY", ["6529NM-ART-0183"], [51], "artist_defined",
     "Fernando Gallegos's night photographs of the streets of Monterrey, commissioned for Obscura Foundry in 2022. The Museum holds one."),
    ("6529NM-PRJ-0229", "time-and-again", "TIME & AGAIN", ["6529NM-ART-0151"], [52], "artist_defined",
     "Mickey Smith's photographs of written records passing from paper to microfilm to the screen, commissioned for Obscura Foundry in 2022. The Museum holds one."),
    ("6529NM-PRJ-0230", "hanami-blocks", "Hanami Blocks", ["6529NM-ART-0182"], [53], "artist_defined",
     "Gregory Eddi Jones's images of cherry blossom carried from stock photographs into ink and back, commissioned for Obscura Foundry in 2022. The Museum holds one."),
    ("6529NM-PRJ-0231", "49-23", "49/23", ["6529NM-ART-0182"], [5, 6, 7], "artist_defined",
     "Gregory Eddi Jones's AI-made images laid over the pages of a 1949 photography magazine, released by Assembly in March 2023. The Museum holds three."),
    ("6529NM-PRJ-0232", "buscando-a-bolivar", "Buscando a Bolívar", ["6529NM-ART-0146"], [4], "artist_defined",
     "Pietro Paolini's photographs of Bolivia, Ecuador and Venezuela in the years of Morales, Correa and Chávez, released on Foundation in 2022 in three chapters. The Museum holds one, from the Bolivian chapter."),
    ("6529NM-PRJ-0233", "soul-shapes", "Soul Shapes", ["6529NM-ART-0166"], [8], "artist_defined",
     "Ella Barnes's cameraless cyanotypes paired with short meditations, released on Foundation between December 2021 and February 2023. The Museum holds one."),
    ("6529NM-PRJ-0234", "one-sun-one-shadow", "One Sun, One Shadow", ["6529NM-ART-0191"], [9], "artist_defined",
     "Shane Lavalette's photographs of the American South approached through its traditional music, made for the High Museum of Art and released on Foundation in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0235", "lost-diaries", "Lost Diaries", ["6529NM-ART-0193"], [10], "artist_defined",
     "Ahmet Sel's pictures from his decade as a news photographer in Russia, released on Foundation in July 2022. The Museum holds one."),
    ("6529NM-PRJ-0236", "the-in-between", "The In-Between", ["6529NM-ART-0105"], [13, 14], "artist_defined",
     "Summer Wagner's staged photographs of bodies in the landscapes of one summer, released on Foundation in October 2021. The Museum holds two from its Druid's Prayer group."),
    ("6529NM-PRJ-0237", "city", "City", ["6529NM-ART-0185"], [25], "artist_defined",
     "Omar Z. Robles's street photographs made between 2012 and 2021, released on Foundation from November 2021. The Museum holds one."),
    ("6529NM-PRJ-0238", "imagine-the-earth-is-your-lover", "Imagine The Earth Is Your Lover", [], [23], "source_project_record",
     "A series of twenty-three one-minute videos curated by Annie Sprinkle and Beth Stephens and published by The One Minutes in 2020. The Museum holds Misha de Ridder's contribution."),
    ("6529NM-PRJ-0239", "cape-light", "Cape Light", ["6529NM-ART-0110"], [26, 27], "artist_defined",
     "Joel Meyerowitz's large-format colour photographs of Cape Cod from 1976 and 1977, published as a book in 1978 and released by Fellowship in 2022. The Museum holds two."),
    ("6529NM-PRJ-0240", "a-portrait-study-of-hair", "A Portrait Study of Hair", ["6529NM-ART-0195"], [60], "artist_defined",
     "Eman Ali's portraits of seated women photographed from behind, released on Foundation between February and August 2022. The Museum holds one."),
    ("6529NM-PRJ-0241", "28-hats-for-lamu", "28 Hats for Lamu", ["6529NM-ART-0126"], [61, 62, 63], "artist_defined",
     "Kristin-Lee Moolman's full-length portraits of the entrants of a hat contest on Lamu, styled by Louise Ford, released on Foundation in 2022. The Museum holds three."),
    ("6529NM-PRJ-0242", "behold-the-ocean", "Behold The Ocean", ["6529NM-ART-0165"], [64, 65, 66], "artist_defined",
     "Akosua Viktoria Adu-Sanyah's photographs from a scientific expedition in southern Patagonia, set beside the words of a marine biologist. The Museum holds three."),
    ("6529NM-PRJ-0243", "tv-series", "TV Series", ["6529NM-ART-0186"], [79], "artist_defined",
     "Ryan Struck's photographs of old television sets put out on curbs and roadsides, released in 2022. The Museum holds one."),
    ("6529NM-PRJ-0244", "andromeda-of-aethiopia", "Andromeda of Aethiopia", ["6529NM-ART-0160"], [80], "artist_defined",
     "Yatreda's motion portraits that return the legend of Andromeda to an African coast, released on Nifty Gateway in 2022. The Museum holds one."),
    ("6529NM-PRJ-0245", "selected-people", "Selected People", ["6529NM-ART-0116"], [81], "artist_defined",
     "Pelle Cass's composite photographs of public places assembled from frames taken over time, released on Foundation in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0246", "newsstands", "NEWSSTANDS", ["6529NM-ART-0155"], [82], "artist_defined",
     "Trevor Traynor's frontal photographs of news kiosks and their keepers, one hundred pictures released in May 2022. The Museum holds one."),
    ("6529NM-PRJ-0247", "bruce-gilden-new-york", "Bruce Gilden New York", ["6529NM-ART-0111"], [93], "artist_defined",
     "Fifty of Bruce Gilden's street photographs of New York, made between 1978 and 2001 and released on Foundation in January 2022. The Museum holds one."),
    ("6529NM-PRJ-0248", "guy-bourdin-portfolio-1-2022", "Portfolio #1, 2022", ["6529NM-ART-0120"], [95, 96], "artist_defined",
     "Guy Bourdin's fashion and advertising photographs from the 1950s to the late 1980s, issued as NFTs by Fellowship in 2022 and presented online by Louise Alexander Gallery. The Museum holds two."),
    ("6529NM-PRJ-0249", "bethells", "Bethells", ["6529NM-ART-0103"], [97], "artist_defined",
     "Ben Zank's 2015 photograph of his friend Elena, buried in sand in New Zealand, released by the artist in 2022 as an edition of 101. The Museum holds one copy."),
    ("6529NM-PRJ-0250", "some-kind-of-heavenly-fire", "Some Kind of Heavenly Fire", ["6529NM-ART-0106"], [103], "artist_defined",
     "Maria Lax's photographs reimagining the lights reported over her hometown in northern Finland in the 1960s, released on Foundation in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0251", "polyarnye-nochi", "Polyarnye Nochi", ["6529NM-ART-0135"], [105], "artist_defined",
     "Simon Roberts's photographs of the Kola Peninsula in the polar night, released on Foundation in December 2021. The Museum holds one."),
    ("6529NM-PRJ-0252", "strong-hair", "Strong Hair ጠንካራ ፀጉር", ["6529NM-ART-0160"], [106], "artist_defined",
     "Yatreda's circling motion portraits of one hundred hairstyles from across Ethiopia, released on Foundation in 2022. The Museum holds one."),
    ("6529NM-PRJ-0253", "the-heights", "The Heights", ["6529NM-ART-0104"], [108], "artist_defined",
     "Matthew Porter's composite photographs of cars caught in mid-air over city streets, released on OpenSea in October 2021. The Museum holds one."),
    ("6529NM-PRJ-0254", "color-block-party", "Color Block Party", ["6529NM-ART-0196"], [109], "artist_defined",
     "Yener Torun's photographs of brightly painted buildings flattened into fields of colour, released on OpenSea from September 2021. The Museum holds one."),
    ("6529NM-PRJ-0255", "urban-anomalies", "Urban Anomalies", ["6529NM-ART-0103"], [110], "artist_defined",
     "Ben Zank's staged photographs of a body in an impossible place in the city, released on OpenSea from 2021. The Museum holds one."),
    ("6529NM-PRJ-0256", "centralia", "Centralia", ["6529NM-ART-0141"], [136], "artist_defined",
     "Poulomi Basu's staged and documentary images of the conflict in the forests of central and eastern India, released by Assembly in January 2022. The Museum holds one."),
    ("6529NM-PRJ-0257", "sk876", "SK876", ["6529NM-ART-0171"], [137], "artist_defined",
     "Grayson Lauffenburger's portraits of a skateboarding community near Kingston, Jamaica, released on OpenSea in 2021. The Museum holds one."),
    ("6529NM-PRJ-0258", "from-the-other-side", "From The Other Side", ["6529NM-ART-0184"], [138, 139], "artist_defined",
     "Michelle Viljoen's photographs of strangers seen through windows, released on OpenSea in 2021. The Museum holds two."),
    ("6529NM-PRJ-0259", "ondas", "Ondas", ["6529NM-ART-0143"], [149, 150, 151], "artist_defined",
     "Michael Christopher Brown's photographs of young Cubans who, unable to get visas to leave the island, escape it through electronic music and drugs, released on OpenSea in 2021. The Museum holds three."),
    ("6529NM-PRJ-0260", "bikes-of-burden", "Bikes of Burden", ["6529NM-ART-0153"], [152], "artist_defined",
     "Hans Kemp's photographs of the motorbikes that carry Vietnam's goods, begun in 2000 and published as a book. The Museum holds the cover picture."),
    ("6529NM-PRJ-0261", "amazon-facades", "Amazon Facades", ["6529NM-ART-0154"], [153, 154], "artist_defined",
     "Luiz Braga's frontal photographs of the painted wooden houses of the Amazon, released on OpenSea in 2021. The Museum holds two."),
    ("6529NM-PRJ-0262", "portrait-studio", "Portrait Studio", ["6529NM-ART-0102"], [158, 159], "artist_defined",
     "Daniel Gordon's portraits built from images found online and photographed once, released by Assembly in September 2021. The Museum holds two."),
    ("6529NM-PRJ-0263", "north-korea", "North Korea", ["6529NM-ART-0136"], [160], "artist_defined",
     "Stephan Gladieu's frontal portraits of North Koreans in the places where they study and work, released by Rhapsody Curated in September 2022. The Museum holds one."),
]
MAGNUM_WORKS = [98, 99, 100, 101, 102]
MAGNUM_ESSAY = f"{SERIES_ROOT}/magnum-photos-75-assembly.md"


def series_essay(slug: str) -> str:
    return f"{SERIES_ROOT}/{slug}.md"


# Platforms and publishers. Each entry: ORG, slug, label, kind, roles, history, name variants, sources,
# series it published (PRJ), series it originated (PRJ), works outside those series it issued (n), role.
# A platform's works outside a series stay in the organization's references. Their
# AGENT_PLAYS_ROLE relations keep their places in the relation plan, but a relation the
# relation identity inventory has retired is not asserted (see retired_relation_ids()).
ORGANIZATIONS: list[dict[str, Any]] = [
    {
        "id": "6529NM-ORG-0120", "slug": "quantum-art", "label": "Quantum Art", "kind": "platform",
        "roles": ["photography NFT platform", "issuer of Quantum Curated"],
        "history": "Quantum Art presented itself in August 2021 as a platform for photographs issued as NFTs. From November 2021 it released photographers' series under the name Quantum Curated, among them work by Julie Blackmon, Joey L and Sally Davies, from a contract deployed on 2 November 2021.",
        "names": ["Quantum Art"],
        "sources": [("Quantum Art home page, archived 13 August 2021", "https://web.archive.org/web/20210813004813/https://quantum.art/", "B"),
                    ("Quantum Art home page, archived 28 November 2021", "https://web.archive.org/web/20211128003334/https://www.quantum.art/", "B"),
                    ("Quantum Art contract", "https://etherscan.io/address/0x46ac8540d698167fcbb9e846511beb8cf8af9bd8", "A")],
        "publishes": ["6529NM-PRJ-0216", "6529NM-PRJ-0203", "6529NM-PRJ-0213", "6529NM-PRJ-0214", "6529NM-PRJ-0219", "6529NM-PRJ-0220", "6529NM-PRJ-0221", "6529NM-PRJ-0222", "6529NM-PRJ-0223", "6529NM-PRJ-0224", "6529NM-PRJ-0225", "6529NM-PRJ-0226"], "originates": [],
        "works": [], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0121", "slug": "obscura", "label": "Obscura", "kind": "platform",
        "roles": ["photography NFT platform", "commissioner of Obscura Curated and Obscura Foundry", "commissioner of WHO WE ARE"],
        "history": "Obscura is a platform for photographers working with NFTs, founded in October 2021 by Alejandro Cartagena, Cooper Ray, Tony Herrera and Wim Van Cappellen. It commissioned photographers in seasons, as Obscura Curated and Obscura Foundry, paid 100 photographers through its WHO WE ARE grant, and ran community projects such as Carousel Curated.",
        "names": ["Obscura", "Obscura DAO"],
        "sources": [("Obscura, About", "https://obscura.io/about", "B"),
                    ("Obscura, Curated commission", "https://obscura.io/commissions/curated", "B"),
                    ("Obscura, Foundry commission", "https://obscura.io/commissions/foundry", "B"),
                    ("Obscura, Community Projects", "https://obscura.io/community-projects", "B")],
        "publishes": ["6529NM-PRJ-0208", "6529NM-PRJ-0217", "6529NM-PRJ-0227", "6529NM-PRJ-0228", "6529NM-PRJ-0229", "6529NM-PRJ-0230", "6529NM-PRJ-0206"], "originates": ["6529NM-PRJ-0204"],
        "works": [], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0122", "slug": "carousel-curated", "label": "Carousel Curated", "kind": "archive",
        "roles": ["archive of found slide film", "Obscura community project"],
        "history": "Carousel Curated is an archive of found colour slides issued as NFTs under Obscura, which describes it as an ongoing catalogue that aims to become the world's largest archive of found slide film. Each token reproduces one recovered slide and names the person who submitted it. Its first season, Carousel Drop #1, was issued from March 2022.",
        "names": ["Carousel Curated"],
        "sources": [("Obscura, Community Projects", "https://obscura.io/community-projects", "B"),
                    ("Carousel Curated contract, token instances and transfers", "https://eth.blockscout.com/token/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7", "A")],
        "publishes": [], "originates": ["6529NM-PRJ-0206"],
        "works": [], "work_role": "publisher",
    },
    {
        "id": "6529NM-ORG-0123", "slug": "foundation", "label": "Foundation", "kind": "platform",
        "roles": ["NFT marketplace", "issuing platform"],
        "history": "Foundation was a marketplace on Ethereum where artists issued their own works as NFTs and sold them at auction. Its shared contract dates from 13 January 2021, and it also let artists issue works from contracts of their own. On 27 April 2026 Foundation announced that the platform would remain offline.",
        "names": ["Foundation"],
        "sources": [("Foundation home page, read 29 November 2026", "https://foundation.app/", "B"),
                    ("Foundation shared contract", "https://etherscan.io/address/0x3b3ee1931dc30c1957379fac9aba94d1c48a5405", "A")],
        "publishes": ["6529NM-PRJ-0209", "6529NM-PRJ-0210", "6529NM-PRJ-0215", "6529NM-PRJ-0218", "6529NM-PRJ-0232", "6529NM-PRJ-0233", "6529NM-PRJ-0234", "6529NM-PRJ-0235", "6529NM-PRJ-0236", "6529NM-PRJ-0237", "6529NM-PRJ-0240", "6529NM-PRJ-0241", "6529NM-PRJ-0245", "6529NM-PRJ-0247", "6529NM-PRJ-0250", "6529NM-PRJ-0251", "6529NM-PRJ-0252"], "originates": [],
        "works": [11, 12, 17, 19, 22, 23, 24], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0124", "slug": "opensea", "label": "OpenSea", "kind": "platform",
        "roles": ["NFT marketplace", "operator of the OpenSea Shared Storefront"],
        "history": "OpenSea is a marketplace for NFTs, founded in 2017. Many artists issued works through its Shared Storefront, a single contract that holds tokens by many makers and creates each token at its first transfer. OpenSea's own servers hold the descriptions and images of those tokens.",
        "names": ["OpenSea", "OpenSea Shared Storefront"],
        "sources": [("Y Combinator, OpenSea", "https://www.ycombinator.com/companies/opensea", "D"),
                    ("OpenSea, Creator FAQ", "https://support.opensea.io/en/articles/8867028-creator-faq", "B"),
                    ("OpenSea Shared Storefront, verified contract source", "https://eth.blockscout.com/address/0x495f947276749Ce646f68AC8c248420045cb7b5e?tab=contract", "A")],
        "publishes": ["6529NM-PRJ-0205", "6529NM-PRJ-0207", "6529NM-PRJ-0211", "6529NM-PRJ-0212", "6529NM-PRJ-0253", "6529NM-PRJ-0254", "6529NM-PRJ-0255", "6529NM-PRJ-0256", "6529NM-PRJ-0257", "6529NM-PRJ-0258", "6529NM-PRJ-0259", "6529NM-PRJ-0260", "6529NM-PRJ-0261", "6529NM-PRJ-0262"], "originates": [],
        "works": [], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0125", "slug": "nifty-gateway", "label": "Nifty Gateway", "kind": "platform",
        "roles": ["NFT marketplace", "issuing platform"],
        "history": "Nifty Gateway was an NFT marketplace founded in 2018 by Duncan and Griffin Cock Foster and bought by the exchange Gemini in November 2019. It sold NFTs in releases called drops. It closed on 23 April 2026.",
        "names": ["Nifty Gateway"],
        "sources": [("Nifty Gateway home page, read 29 November 2026", "https://niftygateway.com/", "B"),
                    ("CoinDesk, Nifty Gateway NFT marketplace guide", "https://www.coindesk.com/learn/nifty-gateway-nft-marketplace-a-beginners-guide", "D")],
        "publishes": ["6529NM-PRJ-0244"], "originates": [],
        "works": [], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0126", "slug": "assembly", "label": "Assembly", "kind": "publisher",
        "roles": ["gallery and agency for photography", "publisher of NFT releases"],
        "history": "Assembly was a gallery and agency for photography and lens-based art, founded by Ashlyn Davis Burns and Shane Lavalette. It launched online in March 2021 and opened a gallery in Houston in May 2022. Its NFT releases, among them Alec Soth's Dog Days, Bogotá, open with the words “Assembly presents”. Assembly later held the 160 works of the Assembly Collection; punk6529 bought them from it as it was winding down and gave them to the Museum in 2026.",
        "names": ["Assembly"],
        "sources": [("Maxwell Rabb, “How Assembly Propels Mid-Career Artists to New Heights,” Artsy, 22 December 2023", "https://www.artsy.net/article/artsy-editorial-assembly-propels-mid-career-artists-new-heights", "D"),
                    ("Artsy, Assembly", "https://www.artsy.net/partner/assembly", "D"),
                    ("Lavalette, studio site", "https://www.lavalette.com/", "B")],
        "publishes": ["6529NM-PRJ-0201", "6529NM-PRJ-0231", "6529NM-PRJ-0256", "6529NM-PRJ-0262"], "originates": [],
        "works": [], "work_role": "publisher",
    },
    {
        "id": "6529NM-ORG-0127", "slug": "fellowship", "label": "Fellowship", "kind": "publisher",
        "roles": ["gallery for digital art", "publisher of NFT releases"],
        "history": "Fellowship describes itself as a contemporary art gallery for digital art. It presented Gregory Crewdson's Dream House as an online exhibition from 15 August to 15 September 2022 and issued its tokens on a contract deployed on 19 April 2022.",
        "names": ["Fellowship"],
        "sources": [("Fellowship, About", "https://fellowship.xyz/about-us", "B"),
                    ("Fellowship, Dream House by Gregory Crewdson", "https://fellowship.xyz/exhibition/dream-house-by-gregory-crewdson", "B")],
        "publishes": ["6529NM-PRJ-0200", "6529NM-PRJ-0239", "6529NM-PRJ-0248"], "originates": [],
        "works": [], "work_role": "publisher",
    },
    {
        "id": "6529NM-ORG-0128", "slug": "rhapsody-curated", "label": "Rhapsody Curated", "kind": "platform",
        "roles": ["photography NFT platform", "publisher of seasons of photographic series"],
        "history": "Rhapsody Curated is a platform for photography NFTs based at the Initial Labo photography hub in Boulogne-Billancourt. It releases photographic series in what it calls curated seasons. Its first season, Humanities, presented Bruno Mouron and Pascal Rostain's Autopsy, Floriane de Lass\u00e9e's How Much Can You Carry? and Stephan Gladieu's North Korea, and it released seventy-three photographs from North Korea on 28 September 2022.",
        "names": ["Rhapsody Curated", "Rhapsody"],
        "sources": [("Rhapsody Curated, home page, archived 27 September 2022", "https://web.archive.org/web/20220927180636/https://rhapsodycurated.com/", "B"),
                    ("Rhapsody Curated, About, archived 9 December 2023", "https://web.archive.org/web/20231209173905/https://www.rhapsodycurated.com/about", "B"),
                    ("Rhapsody Curated, North Korea by Stephan Gladieu, archived 9 December 2023", "https://web.archive.org/web/20231209173613/https://www.rhapsodycurated.com/curated-collections/north-korea", "B")],
        "publishes": ["6529NM-PRJ-0263"], "originates": [],
        "works": [], "work_role": "platform",
    },
    {
        "id": "6529NM-ORG-0129", "slug": "the-one-minutes", "label": "The One Minutes", "kind": "publisher",
        "roles": ["publisher of series of one-minute videos", "archive of one-minute videos"],
        "history": "The One Minutes began in 1998 among students of the Sandberg Instituut in Amsterdam and has run since 2017 as The One Minutes Foundation, which produces series of sixty-second videos, each curated by an invited artist, curator or collective, for museums and cultural organisations. Its archive holds more than 19,000 videos. In 2020 it published Imagine The Earth Is Your Lover, curated by Annie Sprinkle and Beth Stephens.",
        "names": ["The One Minutes", "The One Minutes Foundation"],
        "sources": [("The One Minutes, About", "https://theoneminutes.org/about", "B"),
                    ("The One Minutes, Imagine The Earth Is Your Lover", "https://theoneminutes.org/series/imagine-the-earth-is-your-lover", "B"),
                    ("Nieuwe Instituut, Imagine The Earth Is Your Lover, online premiere, 30 October 2020", "https://nieuweinstituut.nl/en/events/imagine-earth-your-lover", "D")],
        "publishes": [], "originates": ["6529NM-PRJ-0238"],
        "works": [], "work_role": "publisher",
    },
]


# ---------------------------------------------------------------------------
# Relation identities. Every relation keeps the ID of its fixed position in the
# plan below, so a Work that arrives later takes the ID reserved for it.
#   2500-2659  CURATED_ACQUISITION_BRINGS_TOGETHER_WORK, by schedule number
#   2660-      PROJECT_CONTEXTUALIZES_WORK in SERIES order then Magnum; series
#              makers; originators; publishers; platform to Work; and last the
#              Gift Acquisitions production relation.
# 2500-2699 is the curatorial block and 2700-2799 came with the acquisition
# from the lot shell. The plan runs past 2799; no other stream holds REL
# 2800-2999 (docs/implementation-roadmap.md, identifier blocks).
RELATION_CEILING = 2999


def relation_plan() -> list[tuple[str, str, str, str, dict[str, Any], int | None]]:
    """(relation ID, type, source, target, qualifier, schedule number the relation depends on)."""

    rows: list[tuple[str, str, str, str, dict[str, Any], int | None]] = []
    for n in SCHEDULE:
        rows.append((f"6529NM-REL-{2499 + n:04d}", "CURATED_ACQUISITION_BRINGS_TOGETHER_WORK", ACQUISITION, work_id(n), {"display_order": n}, n))
    next_id = 2660
    planned: list[tuple[str, str, str, dict[str, Any], int | None]] = []
    for project, _slug, _title, _makers, numbers, _basis, _scope in SERIES:
        planned += [("PROJECT_CONTEXTUALIZES_WORK", project, work_id(n), {}, n) for n in numbers]
    planned += [("PROJECT_CONTEXTUALIZES_WORK", MAGNUM_PROJECT, work_id(n), {}, n) for n in MAGNUM_WORKS]
    for project, _slug, _title, makers, _numbers, _basis, _scope in SERIES:
        planned += [("AGENT_PLAYS_ROLE", maker, project, {"role": "creator"}, None) for maker in makers]
    for org in ORGANIZATIONS:
        planned += [("ORGANIZATION_ORIGINATES_PROJECT", org["id"], project, {"role": "originator"}, None) for project in org["originates"]]
    for org in ORGANIZATIONS:
        planned += [("ORGANIZATION_PUBLISHES_PROJECT", org["id"], project, {"role": "publisher"}, None) for project in org["publishes"]]
    for org in ORGANIZATIONS:
        planned += [("AGENT_PLAYS_ROLE", org["id"], work_id(n), {"role": org["work_role"]}, n) for n in org["works"]]
    planned.append(("ACQUISITION_PROGRAM_PRODUCES_ACQUISITION", GIFT_PROGRAM, ACQUISITION, {}, None))
    for kind, source, target, qualifier, n in planned:
        rows.append((f"6529NM-REL-{next_id:04d}", kind, source, target, qualifier, n))
        next_id += 1
    if next_id - 1 > RELATION_CEILING:
        raise ValueError(f"Assembly curatorial relations run past REL-{RELATION_CEILING}")
    return rows


def present_numbers(identity_inventory: dict[str, Any]) -> list[int]:
    """Schedule numbers whose Work the governed inventory binds."""

    bound = {row["entity_id"] for row in identity_inventory["identity_bindings"]["WORK"]}
    return [n for n in SCHEDULE if work_id(n) in bound]


def present_series(identity_inventory: dict[str, Any]) -> list[tuple[str, str, str, list[str], list[int], str, str]]:
    """Series with at least one Work in the graph. A series without Works cannot exist."""

    present = set(present_numbers(identity_inventory))
    return [row for row in SERIES if present.intersection(row[4])]


def retired_relation_ids() -> set[str]:
    """Relation IDs the relation identity inventory has retired.

    A retired relation keeps its place in relation_plan(), so the IDs after it do
    not move, and is never asserted again. On 3 December 2026 the inventory retired
    REL-2937 to REL-2943: Foundation issued those seven works and did not make
    them. Each Work's medium and mint fact name Foundation, as the mint fact of
    MAX PAIN #4188/7394 names Nifty Gateway.
    """

    inventory = json.loads((ROOT / "schemas" / "public-relation-identity-inventory.json").read_text(encoding="utf-8"))
    return {row["relation_id"] for row in inventory.get("retired_relation_ids", [])}


def active_relations(identity_inventory: dict[str, Any]) -> list[tuple[str, str, str, str, dict[str, Any], int | None]]:
    present = set(present_numbers(identity_inventory))
    projects = {row[0] for row in present_series(identity_inventory)}
    if present.intersection(MAGNUM_WORKS):
        projects.add(MAGNUM_PROJECT)
    retired = retired_relation_ids()
    rows = []
    for row in relation_plan():
        relation_id, kind, source, target, _qualifier, n = row
        if relation_id in retired:
            continue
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


NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def holding(count: int) -> str:
    if count == 1:
        return "one of its works"
    word = NUMBER_WORDS[count] if count < len(NUMBER_WORDS) else ("twenty-five" if count == 25 else str(count))
    return f"{word} of its works"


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

    ce = m.evidence("Accession certificate, The Assembly Collection, 29 November 2026", CERT_PATH, ACCESSIONED_AT, "B")
    ge = m.evidence("The Museum's acceptance of the gift, 29 November 2026", GAA_PATH, ACCEPTED_AT, "B")
    we = m.evidence("The 6529 Network's vote of 6 November 2026 for the gift of The Assembly Collection", WAVE_OBS_PATH, SELECTED_AT, "B")
    ke = m.evidence("Delivery of the 160 works to the Museum, and its holding of them, 29 November 2026", CUSTODY_PATH, ACCEPTED_AT, "A")
    de = m.evidence("Deed of Gift, signed by the donor", DEED_PATH, ACCESSIONED_AT, "B")
    essay = m.evidence("The Assembly Collection, acquisition essay", COLLECTION_ESSAY, CONSTRUCTED_AT, "E")
    gift_essay = m.evidence("The Assembly Collection: 160 photographic works, acquisition narrative", GIFT_ESSAY, CONSTRUCTED_AT, "E")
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
        series_numbers = [n for row in SERIES if row[0] in org["publishes"] or row[0] in org["originates"] for n in row[4]]
        refs = [object_id(n) for n in sorted(set(org["works"]) | set(series_numbers)) if n in present] or lot_refs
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
            "ownership_boundary": f"The Museum holds {holding(len(works))}, given by punk6529 in 2026 with the Assembly Collection.",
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
            "Magnum Photos 75 was the NFT release with which Magnum Photos marked its seventy-fifth anniversary in 2022, drawing photographs from the agency's archive in curated drops. "
            "The Museum holds ten: five acquired in August 2026 as Conflict at Its Edges, and five from Alejandro Cartagena's first curation that came with the Assembly Collection in 2026."
        )
        profile["ownership_boundary"] = (
            "The Museum holds ten of its photographs: five acquired in August 2026 as Conflict at Its Edges "
            "and five given by punk6529 in 2026 with the Assembly Collection."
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
        "title": fact("verified", ACCESSIONED_AT, "punk6529 signed the Deed of Gift on 29 November 2026; the accession certificate ties it to each of the forty-eight transactions that delivered the works.", [de, ce]),
        "custody": fact("verified", ACCEPTED_AT, "On 29 November 2026 the Museum's address held all 160 tokens (Ethereum block 26,521,091).", [ke]),
        # The certificate cited here records rights, technical and preservation records as pending.
        "rights": fact("pending", ACCESSIONED_AT, "Copyright stays with each holder. The rights records for the works are pending.", [ce]),
        "technical": fact("pending", ACCESSIONED_AT, "Technical records for the works are pending. Fifty-two of the tokens depend on OpenSea's servers for their descriptions and images.", [ce]),
        "preservation": fact("pending", ACCESSIONED_AT, "Preservation records for the works are pending.", [ce]),
        "display": fact("verified", ACCESSIONED_AT, "The Museum displays every work it holds.", [ce]),
    }
    observations = [
        # The governance record carries the Wave's WINNER readback; the in-memory
        # graph holds no lot Wave observation, so this cites the decision as "selected".
        m.lifecycle_observation("6529NM-CA-OBS-0020", "selected_by_museum_wave_acquisition_review_in_progress", "selected", SELECTED_AT, [GOV, WAVE_OBS],
                                "On 6 November 2026 the 6529 Network voted for the gift in the Museum Wave.", [we]),
        m.lifecycle_observation("6529NM-CA-OBS-0021", "acquisition_complete", "accession_review_in_progress", ACCEPTED_AT, [GAA],
                                "The Museum formally accepted the gift after all 160 tokens reached its address.", [ge, ke]),
        m.lifecycle_observation("6529NM-CA-OBS-0022", "accessioned_into_permanent_collection", "accessioned", ACCESSIONED_AT, [CERT],
                                "The gift is accessioned as 6529NM.2026.007 under the donor's Deed of Gift.", [ce, de]),
    ]
    certificate = m.load_json(m.ROOT / CERT_PATH)["payload"]
    source_works = list(certificate["object_ids"])
    profile = {
        "profile_type": "CURATED_ACQUISITION", "title": ACQUISITION_TITLE,
        "thesis": "The 160 photographic works in this gift from punk6529, by more than seventy artists, show photography entering the NFT market from every direction: a Gregory Crewdson picture with four of its studies, Cristina de Middel's staged The Afronauts, found snapshots from Alejandro Cartagena's archive and Obscura's portraits of the people of the NFT world.",
        "acquisition_method": "donation",
        "program_or_pathway": {"kind": "acquisition_program", "entity_ids": [GIFT_PROGRAM], "source_record_ids": [GAA, GOV]},
        "work_entity_ids": present_works, "source_work_record_ids": source_works,
        "lifecycle": {"status": "accessioned_into_permanent_collection", "as_of": ACCESSIONED_AT, "evidence_refs": [ce, de]},
        "lifecycle_observations": observations, "collection_effect": "permanent_collection",
        "independent_acquisition_facts": facts, "public_credit": "Gift of punk6529, 2026",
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
