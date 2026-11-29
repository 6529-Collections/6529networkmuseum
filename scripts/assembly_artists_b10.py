"""Artist authority records for batch B10 of the Assembly Collection (6529NM.2026.007).

Six artists: Robin Friend, Shane Lavalette, Chadwick Tyler, Ahmet Sel, Eman Ali
and Yener Torun. Each has one AGENT record (the person and the evidence for the
name) and one ARTIST record (authority, practice and the public study). Work
records and ARTIST_CREATES_WORK relations belong to the object records of the
lot and are added there.

The reserved pair 6529NM-ART-0194 / 6529NM-AGT-0194 is not used: the Foundation
creator it was held for, 0x269d94e3eae94b5845971d1e2699e8e7b7bd55a7, is Amy
Woodward, whose records belong to batch B09.
"""

ACTOR = 'claude-code-task:assembly-artists-b10-2026-11-29'
LOT = '6529NM.2026.007'
STUDY_ROOT = f'records/accessions/{LOT}/public/artists'
# Construction time of these records. Source observations keep their own times.
CONSTRUCTED_AT = '2026-11-29T14:40:00Z'
RECORD_VERSION = '1.0.0'

# Observation times. Live pages were fetched once at the times recorded in the
# batch notes; archived pages carry their Wayback capture time; chain facts were
# read at finalized block 26,521,443.
CHAIN_AT = '2026-11-29T14:29:12Z'
ENS_AT = '2026-11-29T14:29:17Z'
# Mint receipts and the Lost Diaries supply, re-read for the release dates and count.
RECEIPTS_AT = '2026-11-29T15:56:55Z'
DECISION_AT = '2026-11-04T22:01:14.933Z'
DECISION_URL = 'https://6529.io/waves/5f207393-5418-4a75-8738-e40edb44a94d?drop=0092c0c3-8e89-467d-b890-5995423b5aac'
FOUNDATION_CONTRACT = '0x3b3ee1931dc30c1957379fac9aba94d1c48a5405'


def wayback(stamp, url):
    at = f'{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]}T{stamp[8:10]}:{stamp[10:12]}:{stamp[12:14]}Z'
    return f'https://web.archive.org/web/{stamp}/{url}', at


def etherscan(address):
    return f'https://etherscan.io/address/{address}'


def ens(name):
    return f'https://app.ens.domains/{name}'


# One row per artist. Evidence tuples are (label, uri, observed_at, class, notes).
ARTISTS = [
    {
        'slug': 'robin-friend',
        'name': 'Robin Friend',
        'art': '6529NM-ART-0190',
        'agt': '6529NM-AGT-0190',
        'role_contexts': ['photographer'],
        'summary': 'Robin Friend, a British-Australian photographer born in London in 1983, spent fifteen years on Bastard Countryside, fifty large-format photographs of land marked by industry and debris, and then photographed the crowds and firelight of Bonfire Night in Lewes for Apiary. The Museum holds Bastard Countryside #13 Skull and four photographs from Apiary.',
        'areas': ['landscape photography', 'large-format photography', 'documentary photography', 'photobooks'],
        'variants': [
            ('Robin Friend', 'preferred', 'artist_statement', ('Robin Friend, About', 'https://robinfriend.co.uk/about', '2026-11-29T14:28:07Z', 'B', None)),
            ('Robin Friend', 'source_label', 'proposal', ('Assembly Collection proposal names Robin Friend', DECISION_URL, DECISION_AT, 'B', 'Museum Wave decision 1623969.')),
            ('robinfriend', 'alternate', 'published_source', ('Foundation profile robinfriend',) + wayback('20210714201113', 'https://foundation.app/@robinfriend') + ('B', 'Profile of wallet 0x66a31e7e5753331472af2a62383ac8508a47dfc1, verified by Twitter post https://twitter.com/Robin__Friend/status/1405492181373235203; website robinfriend.co.uk.')),
            ('robinfriend.eth', 'alternate', 'published_source', ('robinfriend.eth, the Ethereum name of the address that issued the works', ens('robinfriend.eth'), ENS_AT, 'A', 'Reverse resolution of 0x66a31e7e5753331472af2a62383ac8508a47dfc1.')),
        ],
        'identity': [
            ('Ethereum record: robinfriend.eth issued Bastard Countryside #13 Skull and owns the APIARY contract', etherscan('0x66a31e7e5753331472af2a62383ac8508a47dfc1'), CHAIN_AT, 'A', 'Read at finalized block 26521443: Foundation contract tokenCreator(65252) and APIARY 0x96a851a8318ec8183067953f68eaeabff7b4ec38 owner() both return 0x66a31e7e5753331472af2a62383ac8508a47dfc1 (robinfriend.eth).'),
            ("Ethereum record: the Museum's four Apiary works were minted on 25 November 2021", 'https://etherscan.io/tx/0xde805b93833df85b0fce22efd27a20bd09cbb6f57a49697b2cedfb4b24c686e2', RECEIPTS_AT, 'A', 'APIARY tokens 3, 20, 32 and 43 were minted to robinfriend.eth in transactions 0xde805b93833df85b0fce22efd27a20bd09cbb6f57a49697b2cedfb4b24c686e2 (block 13683480), 0xd48c874b40e315f9b9af68a0e5be000cb95e5fb8106905f1f26f99d62cb81a56 (13684275), 0x580311cf495ed967d708543394104207a3789b59774a68f20ef95d05b2a5baef (13684868) and 0x1bdf239a649510d97b795d40c44433a7abc6101ff50e0e1980a456c6ae17011e (13685102), between 12:32 and 18:37 UTC on 25 November 2021.'),
            ('Foundation, Bastard Countryside #13 Skull',) + wayback('20210811111645', 'https://foundation.app/@robinfriend/bastard-countryside-13-skull-65252') + ('B', 'Creator robinfriend; mint transaction 0x9cd101ec480d444313505a91226ed09ca773c7d94bdd6d2e7fcdc61e80aaa31e.'),
            ('Wikidata, Robin Friend (Q109442608)', 'https://www.wikidata.org/wiki/Q109442608', '2026-11-29T14:28:08Z', 'D', 'British-Australian photographer, born 1983 in London; matches the artist\'s own description as a British Australian photographer.'),
        ],
        'holdings': [
            ('Victoria and Albert Museum, London: Bastard Countryside (book, Loose Joints, 2018), National Art Library', 'https://collections.vam.ac.uk/item/O1611591/', '2026-11-29T14:28:08Z', 'D', 'Public collection holding; National Art Library 38041019007707; object page; book, Loose Joints, London, 2018'),
        ],
    },
    {
        'slug': 'shane-lavalette',
        'name': 'Shane Lavalette',
        'art': '6529NM-ART-0191',
        'agt': '6529NM-AGT-0191',
        'role_contexts': ['photographer'],
        'summary': 'Shane Lavalette, an American photographer born in 1987, makes long projects that end as books, among them commissions from the High Museum of Art in Atlanta and the Fotostiftung Schweiz. The Museum holds One Sun, One Shadow #28, a girl hanging upside down from a rope swing, which the High Museum holds as Kaylen Swinging (2010).',
        'areas': ['documentary photography', 'landscape photography', 'photobooks', 'commissioned photography'],
        'variants': [
            ('Shane Lavalette', 'preferred', 'artist_statement', ('Shane Lavalette, Bio', 'https://www.shanelavalette.com/bio/', '2026-11-29T14:28:08Z', 'B', None)),
            ('Lavalette, Shane', 'alternate', 'authority_record', ('Getty ULAN 500457514', 'https://vocab.getty.edu/page/ulan/500457514', '2026-11-29T14:28:15Z', 'D', 'American photographer, born 1987.')),
            ('shanelavalette', 'alternate', 'published_source', ('Foundation profile shanelavalette',) + wayback('20210805093223', 'https://foundation.app/@shanelavalette') + ('B', 'Profile of wallet 0x4ad06a01c14cb8cf20e49fc53c647b882c1628e9, verified by Twitter post https://twitter.com/shanelavalette/status/1381645539557703686; website shanelavalette.com.')),
            ('shanelavalette.eth', 'alternate', 'published_source', ('shanelavalette.eth, the Ethereum name of the address that issued the work', ens('shanelavalette.eth'), ENS_AT, 'A', 'Reverse resolution of 0x4ad06a01c14cb8cf20e49fc53c647b882c1628e9.')),
        ],
        'identity': [
            ('Ethereum record: shanelavalette.eth owns the One Sun, One Shadow contract', etherscan('0x20da3edddcf7db344eff8d7ebbdb26ae2f6978c8'), CHAIN_AT, 'A', 'Read at finalized block 26521443: owner() returns 0x4ad06a01c14cb8cf20e49fc53c647b882c1628e9 (shanelavalette.eth).'),
            ('Foundation, One Sun, One Shadow #28',) + wayback('20220111165929', 'https://foundation.app/@shanelavalette/osos/34') + ('B', 'Creator shanelavalette; mint transaction 0xb4ce30d3cfdd2d8c5a8999bb3af61a9911cf9ba81313fdb850949f6fee93bd0a.'),
            ('Getty ULAN, Lavalette, Shane (500457514)', 'https://vocab.getty.edu/page/ulan/500457514', '2026-11-29T14:28:15Z', 'D', 'American photographer, born 1987. Matched to Wikidata Q15428870 by birth year and nationality.'),
            ('Wikidata, Shane Lavalette (Q15428870)', 'https://www.wikidata.org/wiki/Q15428870', '2026-11-29T14:28:15Z', 'D', 'American photographer, born 1987 in Burlington, Vermont; official website shanelavalette.com.'),
            ('High Museum of Art, Kaylen Swinging, 2012.27.18', 'https://high.org/collection/kaylen-swinging/', '2026-11-29T14:16:48Z', 'D', 'Collection record: Shane Lavalette (American, born 1987), 2010, pigmented inkjet print, commissioned for the Picturing the South series. Observed in a browser.'),
        ],
        'holdings': [
            ('High Museum of Art, Atlanta: Kaylen Swinging', 'https://high.org/collection/kaylen-swinging/', '2026-11-29T14:16:48Z', 'D', 'Public collection holding; 2012.27.18; object page, observed in a browser; pigmented inkjet print, 2010, the photograph of One Sun, One Shadow #28'),
            ('High Museum of Art, Atlanta: One Sun, One Shadow (book, 2016)', 'https://high.org/collection/one-sun-one-shadow/', '2026-11-29T14:16:48Z', 'D', 'Public collection holding; 2021.105.1; object page, observed in a browser; offset printed book in wood slipcase, 2016, gift of the artist'),
        ],
    },
    {
        'slug': 'chadwick-tyler',
        'name': 'Chadwick Tyler',
        'art': '6529NM-ART-0192',
        'agt': '6529NM-AGT-0192',
        'role_contexts': ['photographer'],
        'summary': "Chadwick Tyler, a fashion and editorial photographer based between Brooklyn and Tampa, has made God's People, an open series of portraits, landscapes and still lifes from the American South, since 2013. The Museum holds four photographs from it, made between 2015 and 2021, among them a majorette on a parade route and three children climbing in the mud.",
        'areas': ['portrait photography', 'documentary photography', 'fashion photography'],
        'variants': [
            ('Chadwick Tyler', 'preferred', 'artist_statement', ('Chadwick Tyler, About',) + wayback('20240920071527', 'https://www.chadwicktyler.com/about') + ('B', None)),
            ('chadwicktyler', 'alternate', 'published_source', ('Foundation profile chadwicktyler',) + wayback('20210822014824', 'https://foundation.app/@chadwicktyler') + ('B', 'Profile of wallet 0x3d66c6ba3ce3fdc988654d72ed83a478851fde49, verified by Twitter post https://twitter.com/chadwicktyler/status/1382833798824534017; website chadwicktyler.com.')),
            ('chadwicktyler.eth', 'alternate', 'published_source', ('chadwicktyler.eth, the Ethereum name of the address that issued the works', ens('chadwicktyler.eth'), ENS_AT, 'A', 'Reverse resolution of 0x3d66c6ba3ce3fdc988654d72ed83a478851fde49.')),
        ],
        'identity': [
            ("Ethereum record: chadwicktyler.eth issued the four God's People works", etherscan('0x3d66c6ba3ce3fdc988654d72ed83a478851fde49'), CHAIN_AT, 'A', 'Read at finalized block 26521443: tokenCreator(71439), (72018), (77388) and (78183) on the Foundation contract return 0x3d66c6ba3ce3fdc988654d72ed83a478851fde49 (chadwicktyler.eth).'),
            ("Foundation, God's People 0067 (2015)",) + wayback('20210915014311', 'https://foundation.app/@chadwicktyler/god-s-people-0067-2015-72018') + ('B', 'Creator chadwicktyler; mint transaction 0xb3214b552263ebfe49c91e5e1a0407586d301172f00cca2fa3f88fc9aa3c6094.'),
        ],
    },
    {
        'slug': 'ahmet-sel',
        'name': 'Ahmet Sel',
        'art': '6529NM-ART-0193',
        'agt': '6529NM-AGT-0193',
        'role_contexts': ['photographer'],
        'summary': 'Ahmet Sel is a Turkish documentary and portrait photographer who was Sipa Press correspondent and bureau chief in Moscow from 1990 to 2000. Lost Diaries publishes photographs from that decade, from Karabash, St Petersburg, Dagestan and Chechnya, each with his account of how it was made.',
        'areas': ['photojournalism', 'documentary photography', 'portrait photography'],
        'variants': [
            ('Ahmet Sel', 'preferred', 'artist_statement', ('Ahmet Sel, About', 'https://ahmetsel.com/about/', '2026-11-29T14:28:15Z', 'B', None)),
            ('AhmetSel', 'alternate', 'published_source', ('Foundation profile AhmetSel',) + wayback('20220907211623', 'https://foundation.app/@AhmetSel/diaries-d8a8/5') + ('B', 'Creator of Children of the poisoned pond; profile of wallet 0xfef9a7f3f72ecb79bebed4d017ce4287f5d9e02a with website www.ahmetsel.com.')),
        ],
        'identity': [
            ('Ethereum record: the address that owns the Lost Diaries contract', etherscan('0x2aad4a68336b4200483354ea91602cb9c14d9b98'), CHAIN_AT, 'A', 'Read at finalized block 26521443: owner() returns 0xfef9a7f3f72ecb79bebed4d017ce4287f5d9e02a. The contract and token metadata carry no artist name.'),
            ('Ethereum record: Lost Diaries holds four works', etherscan('0x2aad4a68336b4200483354ea91602cb9c14d9b98'), RECEIPTS_AT, 'A', 'totalSupply() returns 4; tokenURI(4) reverts with "CollectionContract: URI query for nonexistent token"; tokens 1, 2, 3 and 5 hold Operating room, Air attack in the Caucasus, Widows and Children of the poisoned pond.'),
            ('Foundation, Children of the poisoned pond',) + wayback('20220907211623', 'https://foundation.app/@AhmetSel/diaries-d8a8/5') + ('B', 'Attribution fact 1: Foundation names the creator AhmetSel, publicKey 0xFef9a7F3f72eCb79bEBeD4d017Ce4287F5D9e02a, the Lost Diaries owner; the profile links to www.ahmetsel.com. Mint transaction 0x06d92929fb2c121db2ddb2d022106290a7e3e03fbefed61a33ff037b0a6d27f5.'),
            ('Ahmet Sel, About', 'https://ahmetsel.com/about/', '2026-11-29T14:28:15Z', 'B', 'Attribution fact 2: the linked website is Ahmet Sel\'s and records his years in Moscow as Sipa Press correspondent and bureau chief, 1990 to 2000, the decade the Lost Diaries captions describe.'),
            ('Wikidata, Ahmet Sel (Q94371644)', 'https://www.wikidata.org/wiki/Q94371644', '2026-11-29T14:28:18Z', 'D', 'Born 1956, citizen of Turkey; the artist\'s website (https://ahmetsel.com/about/) gives "born in Turkey in 1956", the birth the study states.'),
        ],
    },
    {
        'slug': 'eman-ali',
        'name': 'Eman Ali',
        'art': '6529NM-ART-0195',
        'agt': '6529NM-AGT-0195',
        'role_contexts': ['photographer', 'visual artist'],
        'summary': 'Eman Ali, an Omani-Bahraini artist trained in photography at the Royal College of Art, makes portraits of women and photobooks from archives, among them Succession (2019), built from an Omani embassy newsletter her father kept. The Museum holds Luna, from A Portrait Study of Hair: a seated woman, her face in shadow, whose dark hair falls past the seat.',
        'areas': ['portrait photography', 'photobooks', 'sculpture and installation', 'AI-generated images'],
        'variants': [
            ('Eman Ali', 'preferred', 'artist_statement', ('Eman Ali, Info', 'https://www.emanali.com/Info', '2026-11-29T14:28:18Z', 'B', None)),
            ('CryptoSultana', 'alternate', 'published_source', ('Foundation profile CryptoSultana',) + wayback('20211020075716', 'https://foundation.app/0x3aE33A926a69aeb1Ca977CEC976b9e53FA84fc25') + ('B', 'Profile name Eman Ali, wallet 0x3ae33a926a69aeb1ca977cec976b9e53fa84fc25, website www.emanali.com.')),
            ('EmanAli', 'alternate', 'published_source', ('Foundation collection A Portrait Study of Hair',) + wayback('20220923164306', 'https://foundation.app/collection/hairportraits?sortOrder=DEFAULT') + ('B', 'Later username of the same Foundation account.')),
        ],
        'identity': [
            ('Ethereum record: the address that owns the A Portrait Study of Hair contract', etherscan('0x55fd148b0b0df020b5cc49d00bc9b1464afd85dd'), CHAIN_AT, 'A', 'Read at finalized block 26521443: owner() returns 0x3ae33a926a69aeb1ca977cec976b9e53fa84fc25. The contract and token metadata carry no artist name.'),
            ("Ethereum record: the first work of A Portrait Study of Hair was minted on 18 February 2022", 'https://etherscan.io/tx/0x87abd6c552d2788841637ee51eaeeaa96253566678525a2fe7782dc91b61ab56', RECEIPTS_AT, 'A', "Token 1, Anna's curls, minted in transaction 0x87abd6c552d2788841637ee51eaeeaa96253566678525a2fe7782dc91b61ab56, block 14230138, 12:37:32 UTC on 18 February 2022."),
            ('Foundation collection A Portrait Study of Hair',) + wayback('20220923164306', 'https://foundation.app/collection/hairportraits?sortOrder=DEFAULT') + ('B', 'Attribution fact 1: Foundation lists the HAIR collection, contract 0x55FD148b0B0df020b5cc49d00BC9B1464aFd85dD, under Eman Ali (EmanAli); the token page of Anna\'s curls, archived 18 February 2022, names the creator CryptoSultana, the same account.'),
            ('Foundation profile CryptoSultana (Eman Ali)',) + wayback('20211020075716', 'https://foundation.app/0x3aE33A926a69aeb1Ca977CEC976b9e53FA84fc25') + ('B', 'Attribution fact 2: the profile of the owning wallet carries the name Eman Ali, describes an Omani visual artist and links to www.emanali.com, which is Eman Ali\'s own website.'),
        ],
    },
    {
        'slug': 'yener-torun',
        'name': 'Yener Torun',
        'art': '6529NM-ART-0196',
        'agt': '6529NM-AGT-0196',
        'role_contexts': ['photographer'],
        'summary': 'Yener Torun, a Turkish photographer trained as an architect, has photographed the lesser-known buildings of Istanbul since 2014, cutting each façade from its street until only line and colour remain. The Museum holds COMMUNICATION BREAKDOWN from Color Block Party: the top of a brick building clad in diagonal bands of colour, cut in two by a utility pole.',
        'areas': ['architectural photography', 'colour photography', 'abstraction'],
        'variants': [
            ('Yener Torun', 'preferred', 'artist_statement', ('Yener Torun, About', 'https://www.yenertorun.com/about', '2026-11-29T14:28:21Z', 'B', None)),
            ('cimkedi', 'alternate', 'artist_statement', ('Yener Torun, About', 'https://www.yenertorun.com/about', '2026-11-29T14:28:21Z', 'B', 'Instagram handle named on the artist\'s website and on the Color Block Party collection page.')),
        ],
        'identity': [
            ('Ethereum record: samedixs.eth, the address that issued COMMUNICATION BREAKDOWN', etherscan('0xef068c931c82ee36a2a13331f204cf758ca1658e'), ENS_AT, 'A', 'The token identifier 108114342104392653736314500859474189257367411327069604905681252831391247237121 encodes creator 0xef068c931c82ee36a2a13331f204cf758ca1658e (samedixs.eth), index 36, supply 1. The wallet belongs to Samedixs, a project that minted series by several artists; the token carries no artist name.'),
            ('OpenSea, COMMUNICATION BREAKDOWN in Color Block Party',) + wayback('20220219060757', 'https://opensea.io/assets/0x495f947276749ce646f68ac8c248420045cb7b5e/108114342104392653736314500859474189257367411327069604905681252831391247237121') + ('B', 'Attribution fact 1: the token sits in the Color Block Party collection, whose description is Yener Torun\'s first-person statement (born in Turhal in 1982, architecture at Istanbul Technical University, Instagram @cimkedi from 2014) and whose links are www.yenertorun.net and Instagram cimkedi.'),
            ('Yener Torun, About', 'https://www.yenertorun.com/about', '2026-11-29T14:28:21Z', 'B', 'Attribution fact 2: the artist\'s website gives the same biography and names @cimkedi as his Instagram account; www.yenertorun.net redirects to it.'),
            ('Foundation profile samedixs',) + wayback('20211026133559', 'https://foundation.app/@samedixs') + ('B', 'Samedixs describes itself as an NFT-Photo Combination project that introduces series of photographs and drawings by various artists; wallet 0xef068c931c82ee36a2a13331f204cf758ca1658e.'),
        ],
    },
]

AGENT_IDS = [a['agt'] for a in ARTISTS]
ARTIST_IDS = [a['art'] for a in ARTISTS]
CONSTRUCTED_RECORD_IDS = frozenset(AGENT_IDS + ARTIST_IDS)
PUBLIC_DOCUMENTS = [f"{STUDY_ROOT}/{a['slug']}-artist-practice.md" for a in ARTISTS]


def add_records(m, records, relation_indexes, used_relation_keys, identity_inventory, review_arguments=None):
    """Append the B10 AGENT and ARTIST records."""
    args = review_arguments or {'reviewed': False, 'reviewer_id': None}

    def ev(label, uri, observed_at, evidence_class, notes=None):
        ref = {'label': label, 'uri': uri, 'observed_at': observed_at, 'evidence_class': evidence_class}
        if notes:
            ref['notes'] = notes
        return ref

    def finish(relative, payload):
        if relative in records:
            raise ValueError(f'Duplicate Assembly B10 projection path: {relative}')
        payload.update(created_at=CONSTRUCTED_AT, record_version=RECORD_VERSION,
                       constructor={'id': ACTOR, 'role': 'constructor', 'observed_at': CONSTRUCTED_AT})
        records[relative] = m.finalize(payload, relative, **args)

    for artist in ARTISTS:
        study_path = f"{STUDY_ROOT}/{artist['slug']}-artist-practice.md"
        if not (m.ROOT / study_path).is_file():
            raise ValueError(f'Missing Assembly B10 artist study: {study_path}')
        study_title = (m.ROOT / study_path).read_text(encoding='utf-8').splitlines()[0].removeprefix('# ').strip()
        study = ev(study_title, m.github_uri(study_path), CONSTRUCTED_AT, 'E')
        variants = [
            {'value': value, 'variant_role': role, 'source_kind': kind, 'evidence_refs': [ev(*source)]}
            for value, role, kind, source in artist['variants']
        ]
        identity = [ev(*source) for source in artist['identity']]
        preferred = ev(*artist['variants'][0][3])

        relative, payload = m.entity(
            artist['agt'], 'AGENT', artist['name'], None, None, CONSTRUCTED_AT,
            {'profile_type': 'AGENT', 'agent_kind': 'PERSON',
             'authority': {'authority_status': 'established', 'authority_record_ids': [], 'evidence_refs': [preferred, *identity]},
             'name_variants': variants, 'role_contexts': artist['role_contexts']},
            [artist['art']], [preferred, *identity], reviewed=args.get('reviewed', False))
        finish(relative, payload)

        relative, payload = m.entity(
            artist['art'], 'ARTIST', artist['name'], artist['slug'], f"/museum/network/artists/{artist['slug']}", CONSTRUCTED_AT,
            {'profile_type': 'ARTIST',
             'authority': {'authority_status': 'established', 'authority_record_ids': [artist['agt']], 'evidence_refs': [study, preferred, *identity]},
             'practice': {'summary': artist['summary'], 'areas': artist['areas'],
                          'evidence_refs': [study, preferred, *(ev(*source) for source in artist.get('holdings', []))]},
             'name_variants': [v for v in variants if v['source_kind'] in ('artist_statement', 'authority_record', 'proposal') and v['value'] != 'cimkedi']},
            [artist['agt']], [study, preferred], reviewed=args.get('reviewed', False))
        finish(relative, payload)
