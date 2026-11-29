"""Artist authority for The Assembly Collection (lot 6529NM.2026.007), batch B06.

Batch B06 covers seven artists whose works in the gift come from archives,
publications and photobooks. Each artist receives one AGENT record and one
ARTIST record, and the ARTIST record cites the artist-practice study under
records/accessions/6529NM.2026.007/public/artists/. Work records and
ARTIST_CREATES_WORK relations belong to the object records for the lot.

The batch also amends the existing HugoFaz agent (6529NM-AGT-0003), who
submitted Carousel Curated #16, Silomar Godinho's slide, to the Carousel
Curated archive.
"""

from __future__ import annotations

from typing import Any, Callable

ACTOR = "claude-code-task:assembly-artists-b06-2026-11-29"
AT = "2026-11-29T14:30:00Z"
DECISION_AT = "2026-11-06T11:21:57.560Z"
DECISION_URL = "https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac"
DECISION_RECORD = "6529NM-GOV-1623969"
DECISION_RECORD_PATH = "records/governance/6529NM-GOV-1623969.json"
DECISION_OBSERVED_AT = "2026-11-29T13:21:05.128Z"
STUDY_ROOT = "records/accessions/6529NM.2026.007/public/artists"
HUGOFAZ_AGENT = "6529NM-AGT-0003"
HUGOFAZ_SUPERSEDED_COMMIT = "3926d78faacf67a62b8d9b48e15d26c43b52eae9"

# (label, uri, evidence class)
Source = tuple[str, str, str]

ARTISTS: list[dict[str, Any]] = [
    {
        "key": "alejandro-cartagena",
        "artist_id": "6529NM-ART-0150",
        "agent_id": "6529NM-AGT-0150",
        "label": "Alejandro Cartagena",
        "authority_status": "established",
        "role_contexts": ["photographer", "collector and publisher of found photographs", "photobook publisher"],
        "summary": "Alejandro Cartagena photographs the housing estates and highways of Monterrey's expansion and collects, republishes and recuts found Mexican photographs. The twenty-five archive prints in the Assembly gift come from that collection of vernacular photographs.",
        "areas": ["documentary photography", "found and vernacular photographs", "photobooks and publishing", "archive practice"],
        "primary": [
            ("Artist biography", "https://alejandrocartagena.com/about", "B"),
            ("SFMOMA artist collection record", "https://www.sfmoma.org/artist/Alejandro_Cartagena/", "B"),
        ],
        "authority": [
            ("Wikidata Q107193024", "https://www.wikidata.org/wiki/Q107193024", "D"),
        ],
        "token": ("Siblings #14 token metadata, The Alejandro Cartagena Archive", "https://api.opensea.io/api/v1/metadata/0x495f947276749Ce646f68AC8c248420045cb7b5e/0xbcd11037513c18cc56f22b1da6263d344a237b1a000000000001600000000001", "B"),
        "extra_names": [],
    },
    {
        "key": "mickey-smith",
        "artist_id": "6529NM-ART-0151",
        "agent_id": "6529NM-AGT-0151",
        "label": "Mickey Smith",
        "authority_status": "established",
        "role_contexts": ["artist", "photographer"],
        "summary": "Mickey Smith photographs bound periodicals and books on library shelves as the last reader left them, without touching or relighting them. The Assembly gift holds both Library of Obsolescence triptychs, EBONY and LOOK, and TIME & AGAIN #24 from her 2022 Obscura Foundry commission.",
        "areas": ["photography", "conceptual art", "libraries and archives", "installation"],
        "primary": [
            ("Artist biography", "https://www.mickeysmith.com/biography", "B"),
            ("Obscura, TIME & AGAIN collection", "https://www.obscura.io/collections/mickey-smith", "B"),
        ],
        "authority": [
            ("Wikidata Q6838790", "https://www.wikidata.org/wiki/Q6838790", "D"),
        ],
        "token": ("TIME & AGAIN #24 token metadata, Artist attribute", "https://etherscan.io/nft/0x4f47eb80e0c6b47766fae58be5fbeafe9505e134/100074", "B"),
        "extra_names": [],
    },
    {
        "key": "silomar-godinho",
        "artist_id": "6529NM-ART-0152",
        "agent_id": "6529NM-AGT-0152",
        "label": "Silomar Godinho",
        "authority_status": "source_label_only",
        "role_contexts": ["amateur photographer", "original photographer of a found colour slide"],
        "summary": "Silomar Godinho made colour slides as an amateur photographer in Brazil in the 1970s. Carousel Curated #16, his portrait of his future wife on the coast at Natal, processed in December 1975, was submitted to the Carousel Curated slide archive by his son, Hugo Faz.",
        "areas": ["amateur photography", "colour slide film", "family photography"],
        "primary": [
            ("Carousel Curated, Obscura community project", "https://broken-fisher-2f4.notion.site/Carousel-Curated-4d8fa5c7c1b041f8a5a67972e24c0e80", "B"),
        ],
        "authority": [],
        "token": ("Carousel Curated #16 token metadata, Original Artist and Artist attribute", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/16", "B"),
        "extra_names": [],
    },
    {
        "key": "hans-kemp",
        "artist_id": "6529NM-ART-0153",
        "agent_id": "6529NM-AGT-0153",
        "label": "Hans Kemp",
        "authority_status": "established",
        "role_contexts": ["photographer", "publisher"],
        "summary": "Hans Kemp is a Dutch photographer and publisher who has worked in Asia since 1986. His book Bikes of Burden records loads carried on motorbikes in Vietnam, and the Assembly gift holds Bikes of Burden #1, the image he chose for the book's cover.",
        "areas": ["documentary photography", "street photography", "photobooks and publishing", "Southeast Asia"],
        "primary": [
            ("Artist biography", "https://www.hanskemp.com/about/", "B"),
            ("Bikes of Burden, artist's project page", "https://www.hanskemp.com/bikes-of-burden/", "B"),
        ],
        "authority": [
            ("Library of Congress Name Authority File nr99029762", "https://id.loc.gov/authorities/names/nr99029762.html", "D"),
            ("Wikidata Q94296259", "https://www.wikidata.org/wiki/Q94296259", "D"),
        ],
        "token": ("Bikes of Burden #1. Chicken and Ducks. token metadata", "https://etherscan.io/nft/0x495f947276749ce646f68ac8c248420045cb7b5e/24110165408155573398908987562152031273205884089304227586706331057776777756673", "B"),
        "extra_names": [
            ("Kemp, Hans, 1962-", "alternate", "authority_record", [("Library of Congress Name Authority File nr99029762", "https://id.loc.gov/authorities/names/nr99029762.html", "D")]),
        ],
    },
    {
        "key": "luiz-braga",
        "artist_id": "6529NM-ART-0154",
        "agent_id": "6529NM-AGT-0154",
        "label": "Luiz Braga",
        "authority_status": "established",
        "role_contexts": ["photographer"],
        "summary": "Luiz Braga has photographed Belém and the Amazon riverside since the 1970s, taking his colour from painted houses and boats, from artificial light at night and, since 2004, from a night-vision technique he now calls Mapa do Éden. Amazon Facades #31 and #23 return to the painted house fronts where his colour work began.",
        "areas": ["colour photography", "documentary photography", "Amazonian popular culture", "portraiture"],
        "primary": [
            ("Artist's site", "https://www.luizbraga.com.br/", "B"),
            ("Instituto Tomie Ohtake, Luiz Braga: Máscara, espelho e escudo", "https://www.institutotomieohtake.org.br/exposicoes/interna/luiz-braga-mascara-espelho-e-escudo", "B"),
        ],
        "authority": [
            ("Getty ULAN 500337689", "https://vocab.getty.edu/page/ulan/500337689", "D"),
            ("Wikidata Q99493098", "https://www.wikidata.org/wiki/Q99493098", "D"),
        ],
        "token": ("Amazon Facades #31 token metadata, Artist field", "https://eth.blockscout.com/api/v2/tokens/0x495f947276749ce646f68ac8c248420045cb7b5e/instances/15826926224869239857655383558262259138198887829202176581703316097017644580865", "B"),
        "extra_names": [
            ("Luiz Otávio Salameh Braga", "alternate", "authority_record", [("Getty ULAN 500337689", "https://vocab.getty.edu/page/ulan/500337689", "D")]),
        ],
    },
    {
        "key": "trevor-traynor",
        "artist_id": "6529NM-ART-0155",
        "agent_id": "6529NM-AGT-0155",
        "label": "Trevor Traynor",
        "authority_status": "established",
        "role_contexts": ["photographer", "director"],
        "summary": "Trevor Traynor is an American photographer and director who works in long series on hip-hop culture, transit architecture and the city. NEWSSTANDS photographs news kiosks and their operators from one frontal position in more than twenty cities; the Assembly gift holds Newsstand 068, made in Barcelona in 2012.",
        "areas": ["photography", "street photography", "serial photography", "print culture"],
        "primary": [
            ("NEWSSTANDS, artist's project page", "https://www.trevortraynor.com/newsstandsxyz", "B"),
            ("Made You Look, artist's biography and exhibitions", "https://www.trevortraynor.com/madeyoulookphotos", "B"),
        ],
        "authority": [],
        "token": ("Newsstand 068 token metadata, Photographer attribute", "https://etherscan.io/nft/0xb40d894215584dbf1577207762ef161e12db630d/67", "B"),
        "extra_names": [],
    },
    {
        "key": "caitlin-cronenberg",
        "artist_id": "6529NM-ART-0156",
        "agent_id": "6529NM-AGT-0156",
        "label": "Caitlin Cronenberg",
        "authority_status": "established",
        "role_contexts": ["photographer", "film director"],
        "summary": "Caitlin Cronenberg is a Canadian photographer and film director known for celebrity and editorial portraiture. The Endings, made with the art director Jessica Ennis, stages the ends of relationships as single cinematic photographs; the Assembly gift holds a unique work from the series and a copy of its interactive NFT book.",
        "areas": ["portrait photography", "staged photography", "photobooks", "film direction"],
        "primary": [
            ("Library of Congress catalogue record, The Endings (2018)", "https://www.loc.gov/item/2017055969/", "B"),
        ],
        "authority": [
            ("Library of Congress Name Authority File n2017069866", "https://id.loc.gov/authorities/names/n2017069866.html", "D"),
            ("Wikidata Q56855485", "https://www.wikidata.org/wiki/Q56855485", "D"),
        ],
        "token": ("The Endings 431 token metadata, artist credit", "https://etherscan.io/nft/0xea232fa18ec871df1caa0a7068d7b5127942f86e/431", "B"),
        "extra_names": [
            ("Cronenberg, Caitlin, 1984-", "alternate", "authority_record", [("Library of Congress Name Authority File n2017069866", "https://id.loc.gov/authorities/names/n2017069866.html", "D")]),
        ],
    },
]


def study_path(key: str) -> str:
    return f"{STUDY_ROOT}/{key}-artist-practice.md"


def identity_rows() -> dict[str, list[dict[str, str]]]:
    """The identity bindings and public slugs this batch adds to the inventory."""
    return {
        "AGENT": [{"source_key": f"6529NM.2026.007:artist:{row['key']}", "entity_id": row["agent_id"]} for row in ARTISTS],
        "ARTIST": [{"source_key": f"6529NM.2026.007:artist:{row['key']}", "entity_id": row["artist_id"]} for row in ARTISTS],
        "public_slug_inventory": [
            {
                "entity_id": row["artist_id"],
                "entity_type": "ARTIST",
                "preferred_label": row["label"],
                "public_slug": row["key"],
                "canonical_route": f"/museum/network/artists/{row['key']}",
            }
            for row in ARTISTS
        ],
    }


def add_records(
    m: Any,
    records: dict[str, dict[str, Any]],
    finish: Callable[[dict[str, Any], str], dict[str, Any]],
    reviewed: bool,
) -> None:
    """Add the batch's AGENT and ARTIST records and amend the HugoFaz agent."""

    def ev(source: Source, observed_at: str = AT) -> dict[str, Any]:
        label, uri, evidence_class = source
        return m.evidence(label, uri, observed_at, evidence_class)

    def construct(relative: str, payload: dict[str, Any]) -> None:
        if relative in records:
            raise ValueError(f"duplicate Assembly B06 record {relative}")
        payload["created_at"] = AT
        payload["constructor"] = {"id": ACTOR, "role": "constructor", "observed_at": AT}
        records[relative] = finish(payload, relative)

    decision = ("Assembly gift schedule, Museum Wave decision 1623969", DECISION_URL, "B")
    decision_record = m.evidence("Museum Wave decision record 6529NM-GOV-1623969", DECISION_RECORD_PATH, DECISION_OBSERVED_AT, "B")
    for row in ARTISTS:
        study = m.evidence(f"{row['label']} artist-practice study", study_path(row["key"]), AT, "E")
        primary = [ev(item) for item in row["primary"]]
        authority = [ev(item) for item in row["authority"]]
        token = ev(row["token"])
        name_variants = [
            {"value": row["label"], "variant_role": "preferred", "source_kind": "published_source", "evidence_refs": [*primary, *authority] or [token]},
            {"value": row["label"], "variant_role": "source_label", "source_kind": "published_source", "evidence_refs": [token, ev(decision, DECISION_AT)]},
        ]
        for value, role, source_kind, sources in row["extra_names"]:
            name_variants.append({"value": value, "variant_role": role, "source_kind": source_kind, "evidence_refs": [ev(item) for item in sources]})
        authority_refs = [*authority, *primary, token, ev(decision, DECISION_AT), decision_record]

        agent_relative, agent_payload = m.entity(
            row["agent_id"], "AGENT", row["label"], None, None, AT,
            {
                "profile_type": "AGENT",
                "agent_kind": "PERSON",
                "authority": {"authority_status": row["authority_status"], "authority_record_ids": [], "evidence_refs": authority_refs},
                "name_variants": name_variants,
                "role_contexts": row["role_contexts"],
            },
            [row["artist_id"], DECISION_RECORD],
            [*authority_refs, study],
            reviewed=reviewed,
        )
        construct(agent_relative, agent_payload)

        artist_relative, artist_payload = m.entity(
            row["artist_id"], "ARTIST", row["label"], row["key"], f"/museum/network/artists/{row['key']}", AT,
            {
                "profile_type": "ARTIST",
                "authority": {"authority_status": row["authority_status"], "authority_record_ids": [row["agent_id"]], "evidence_refs": authority_refs},
                "practice": {"summary": row["summary"], "areas": row["areas"], "evidence_refs": [study, *primary]},
                "name_variants": name_variants,
            },
            [row["agent_id"], DECISION_RECORD],
            [study, *authority_refs],
            reviewed=reviewed,
        )
        construct(artist_relative, artist_payload)

    # HugoFaz submitted Carousel Curated #16. The amendment adds that role and
    # the name form he uses in his own Keys and Gates statements; the earlier
    # projection stays retrievable at the commit before this batch.
    relative = f"records/entities/{HUGOFAZ_AGENT}.json"
    payload = records.pop(relative)["payload"]
    carousel = ev(("Carousel Curated #16 token metadata, Submitter attribute", "https://etherscan.io/nft/0xbce5cefbe4bb8b7fe1a42a0694f498bdfe68aaa7/16", "B"))
    godinho_study = m.evidence("Silomar Godinho artist-practice study", study_path("silomar-godinho"), AT, "E")
    own_name = m.source_evidence("Name in the artist's Keys and Gates statement", "6529NM-AP-01-OUT-002", AT)
    superseded = {
        "label": "Superseded HugoFaz agent projection",
        "uri": f"https://github.com/6529-Collections/6529networkmuseum/blob/{HUGOFAZ_SUPERSEDED_COMMIT}/{relative}",
        "observed_at": AT,
        "evidence_class": "B",
    }
    profile = payload["profile"]
    profile["role_contexts"] = [*profile["role_contexts"], "Carousel Curated slide submitter"]
    profile["name_variants"] = [
        *profile["name_variants"],
        {"value": "Hugo Faz", "variant_role": "alternate", "source_kind": "artist_statement", "evidence_refs": [own_name, carousel]},
    ]
    payload["record_version"] = "1.1.0"
    payload["observed_at"] = AT
    payload["effective_at"] = AT
    payload["evidence_refs"] = [*payload["evidence_refs"], carousel, godinho_study, superseded]
    payload["reviewer"] = None
    payload["record_status"] = "review_pending"
    payload["review_status"] = "pending_independent_review"
    payload["entity_status"] = "published" if reviewed else "review_pending"
    payload["status_observation"] = {"status_label": payload["entity_status"], "observed_at": AT, "evidence_refs": [carousel, godinho_study]}
    construct(relative, payload)
