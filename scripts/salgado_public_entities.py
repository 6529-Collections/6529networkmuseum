"""Salgado's accession projection within the Museum publication corpus."""
from pathlib import Path

ACTOR = 'codex-task:01a087a1-5e64-7280-b5f8-82d0df4ec066'
LOT = '6529NM.2026.005'
BASE = f'records/accessions/{LOT}'
ARTIST = '6529NM-ART-0024'
PROJECT = '6529NM-PRJ-0008'
GROUP = '6529NM-CA-2026-005'
ACCESSION = '6529NM-ACC-ENT-0004'
PUBLICATION = '6529NM-RP-0004'
CERT = '6529NM-ACC-2026-005'
GAA = LOT + '.GAA-01'
WORKS = [f'6529NM-W-{i:04d}' for i in range(30, 36)]
MEDIA = [f'6529NM-MED-{i:04d}' for i in range(54, 60)]
TITLE = 'Amazônia: Forest, Water, and Community'
# Observed UTC clock at the start of this publication candidate.
# This dates the new documentation, not the September 13 accession events.
PUBLICATION_AT = '2026-11-05T09:08:50Z'
PUBLICATION_VERSION = '1.1.1'
# Public collections holding Salgado's work, in the form of scripts/artist_public_collections.py:
# the label is the line a visitor reads; the note opens "Public collection holding". Pages that
# refused automated reading on 29 November 2026 are marked "check by hand".
HAND = 'check by hand: the page refused automated reading on 29 November 2026'
SALGADO_HOLDINGS = [
    # (institution, city, title, record, url, observed_at)
    ('Amgueddfa Cymru – Museum Wales', 'Cardiff', 'Brasil', 'NMW A 55268',
     'https://museum.wales/collections/online/object/119e432f-599f-3f87-a5f2-e2abc8721d40/Brasil/', '2026-11-29T14:00:38Z'),
    ('The Art Institute of Chicago', None, None, 'object page; ' + HAND,
     'https://www.artic.edu/artworks/118872/serra-pelada-state-of-para-brazil', '2026-11-29T14:00:38Z'),
    ("Centre Pompidou, Musée national d'art moderne", 'Paris', "La Mine d'or de Serra Pelada, Etat de Para, Brésil", 'AM 2014-250',
     'https://www.centrepompidou.fr/en/ressources/oeuvre/ck4jKpe', '2026-11-29T14:00:38Z'),
    ('Chrysler Museum of Art', 'Norfolk, Virginia', None, 'object page; ' + HAND,
     'https://chrysler.emuseum.com/objects/31049/partial-view-of-the-climbing-ladders-and-other-activities-in', '2026-11-29T14:00:38Z'),
    ('The Cleveland Museum of Art', None, 'Gold Serra Pelada, State of Parà, Brazil', '1995.83',
     'https://www.clevelandart.org/art/1995.83', '2026-11-29T14:00:38Z'),
    ('George Eastman Museum', 'Rochester', None, 'collection person page; ' + HAND,
     'https://collections.eastman.org/people/52527/sebastiao-salgado/objects', '2026-11-29T14:00:38Z'),
    ('Hood Museum of Art, Dartmouth College', 'Hanover, New Hampshire', 'Brasil (Hand, Serra Pelada)', 'PH.2002.59',
     'https://hoodmuseum.dartmouth.edu/objects/ph.2002.59', '2026-11-29T13:55:08Z'),
    ('International Center of Photography', 'New York', None, 'collection constituent page, 40 items on 29 November 2026',
     'https://www.icp.org/browse/archive/constituents/sebasti%C3%A3o-salgado', '2026-11-29T13:55:08Z'),
    ('The J. Paul Getty Museum', 'Los Angeles', 'Burundi', '2009.33.6',
     'https://www.getty.edu/art/collection/object/109DZW', '2026-11-29T14:11:45Z'),
    ('The John and Mable Ringling Museum of Art', 'Sarasota', None, 'collection artist page, 8 works on 29 November 2026',
     'https://emuseum.ringling.org/people/7068/sebastiao-salgado/objects', '2026-11-29T13:55:08Z'),
    ('Library of Congress', 'Washington, DC', None, 'catalogue record; ' + HAND,
     'https://www.loc.gov/item/2004681541/', '2026-11-29T14:00:38Z'),
    ('Los Angeles County Museum of Art', None, 'Untitled (Sin título)', 'M.91.78.1',
     'https://collections.lacma.org/object/97030', '2026-11-29T13:55:08Z'),
    ('Lowe Art Museum, University of Miami', 'Coral Gables', 'Cast of Thousands, Serra Pelada, Brazil', 'collection artist page, 1 work on 29 November 2026',
     'https://emuseum.as.miami.edu/people/4590/sebastiao-salgado/objects', '2026-11-29T13:55:08Z'),
    ('Minneapolis Institute of Art', None, 'Serra Pelada Gold Mine, Brazil', '2005.98.5',
     'https://search.artsmia.org/id/97738', '2026-11-29T13:55:08Z'),
    ('The Museum of Fine Arts, Houston', None, None, 'collection artist page; ' + HAND,
     'https://emuseum.mfah.org/people/4596/sebastiao-salgado/objects', '2026-11-29T14:00:38Z'),
    ('The Museum of Modern Art', 'New York', None, 'object page; ' + HAND,
     'https://www.moma.org/collection/works/55635', '2026-11-29T14:00:38Z'),
    ('National Gallery of Art', 'Washington, DC', None, 'collection artist page; ' + HAND,
     'https://www.nga.gov/artists/41514-sebastiao-salgado', '2026-11-29T14:00:38Z'),
    ('The National Museum of Modern Art, Tokyo', None, None, 'collection artist page; ' + HAND,
     'https://www.momat.go.jp/en/artists/bsa002', '2026-11-29T13:55:08Z'),
    ('The Nelson-Atkins Museum of Art', 'Kansas City', 'Serra Pelada, Brasil and Mexico (Dog in Cemetery)', 'collection artist page; 2005.27.2936, 2005.27.2937',
     'https://art.nelson-atkins.org/people/objects/10115', '2026-11-29T13:55:08Z'),
    ('Philadelphia Museum of Art', None, 'Gold Mining, Serra Pelada, Pará, Brazil', 'object page',
     'https://www.philamuseum.org/objects/92978', '2026-11-29T14:00:38Z'),
    ('Raclin Murphy Museum of Art, University of Notre Dame', 'Notre Dame, Indiana', 'Serra Pelada, Brazil', '2009.047.031',
     'https://marble.nd.edu/item/9ec81cc7-d8e8-47ad-94a3-7bfd5829c7fa', '2026-11-29T14:00:38Z'),
    ('RISD Museum', 'Providence', None, 'object page; ' + HAND,
     'https://risdmuseum.org/art-design/collection/moment-rest-serra-pelada-mine-1991103', '2026-11-29T13:55:08Z'),
    ('Samuel P. Harn Museum of Art, University of Florida', 'Gainesville', None, 'object page; ' + HAND,
     'https://harn.emuseum.com/objects/1725/capping-a-wellhead-kuwait', '2026-11-29T14:00:38Z'),
    ('San Francisco Museum of Modern Art', None, 'Untitled, Serra Pelada, Brazil', '90.273',
     'https://www.sfmoma.org/artwork/90.273', '2026-11-29T13:55:08Z'),
    ('Science Museum Group', 'London', 'Clump of jauari palm trees on the banks of the Jaú River. Jaú National Park, State of Amazonas, Brazil', '2026-182',
     'https://collection.sciencemuseumgroup.org.uk/objects/co8913946/clump-of-jauari-palm-trees-on-the-banks-of-the-jau-river-jau-national-park-state-of-amazonas-brazil-2019-by-sebastiao-salgado', '2026-11-29T14:00:38Z'),
    ('Spencer Museum of Art, University of Kansas', 'Lawrence, Kansas', None, 'collection artist page',
     'https://spencerart.ku.edu/art/collections-online/artist/19459', '2026-11-29T13:55:08Z'),
    ('Tate', None, 'The Gold Mine, Brazil and Mining, Brazil', 'collection artist page',
     'https://www.tate.org.uk/art/artists/sebastiao-salgado-12051', '2026-11-29T13:55:08Z'),
    ('Tokyo Photographic Art Museum', None, "Serra Pelada (Climbing man and another's hand)", '20005947',
     'https://collection.topmuseum.jp/Publish/detailPage/40197/', '2026-11-29T14:00:38Z'),
    ('Victoria and Albert Museum', 'London', 'Full view of the Serra Pelada Gold Mine, Brazil', 'PH.747-1987',
     'https://collections.vam.ac.uk/item/O128830/', '2026-11-29T14:00:38Z'),
]


def salgado_holding_evidence():
    import artist_public_collections as apc
    items = [apc.holding(*row) for row in SALGADO_HOLDINGS]
    if items != sorted(items, key=apc.sort_key):
        raise ValueError('Salgado public-collection holdings are not in institution order')
    return [apc.holding_evidence(item) for item in items]


CONSTRUCTED_RECORD_IDS = {
    ARTIST, PROJECT, GROUP, ACCESSION, *WORKS, *MEDIA,
    '6529NM-C-0001', '6529NM-AP-ENT-0001',
    *(f'6529NM-REL-{i:04d}' for i in range(240, 277)),
    '6529NM-REL-0279',
}
PUBLIC_DOCUMENT_OBSERVED_AT = dict.fromkeys([
    BASE + '/public/' + name for name in [
        'README.md', 'accession.md', 'acquisition-narrative.md',
        'forest-water-and-community.md', 'sebastiao-salgado.md',
        'amazonia-project.md', 'source-and-chronology.md',
        'display-and-preservation.md', 'technical-and-condition-review.md',
        'web-presentation-authority.md',
        *(LOT + f'.{i:02d}.md' for i in range(1, 7)),
    ]
], PUBLICATION_AT)


def add_records(m, records, relation_indexes, used_relation_keys, identity_inventory, review_arguments=None):
    """Append the Salgado records for the complete publication-candidate review."""
    args = review_arguments or {'reviewed': False, 'reviewer_id': None}
    certificate = m.load_json(m.ROOT / BASE / 'accession-certificate.json')['payload']
    at = certificate['created_at']
    sources = m.load_json(m.ROOT / 'evidence/salgado-amazonia-sources/manifest.json')
    media_path = BASE + '/public/presentation-manifest.json'
    media = m.load_json(m.ROOT / media_path)
    institution = '6529NM-I-0001'
    collection = '6529NM-C-0001'
    program = '6529NM-AP-ENT-0001'
    references = [LOT, CERT, GAA]

    def ev(label, path, kind='B'):
        return {'label': label, 'uri': f'https://github.com/6529-Collections/6529networkmuseum/blob/main/{path}',
                'sha256': m.sha256_file(m.ROOT / path),
                'observed_at': PUBLIC_DOCUMENT_OBSERVED_AT.get(path, at), 'evidence_class': kind}

    # Review-promoted source records are bound by the exact publication catalog.
    # Hashing their full pre-promotion bytes here would introduce a second,
    # mutable dependency into the otherwise review-only A-to-B transition.
    ce = m.evidence('Salgado accession certificate', BASE + '/accession-certificate.json', at, 'B')
    ge = m.evidence('Gift acceptance', BASE + '/gift-acceptance-authorization.json', at, 'B')
    se = ev('Source files and metadata', 'evidence/salgado-amazonia-sources/manifest.json', 'C')
    pe = ev('Archive restoration tests', 'evidence/salgado-amazonia-preservation/restoration-summary.json', 'C')
    re = ev('Title and display record', BASE + '/public/title-rights-and-display.md')
    me = m.evidence('Image sizes and sources', media_path, media['generated_at'], 'C')
    de = ev('Display rule', BASE + '/public/web-presentation-authority.md')
    essay = ev('Collection essay', BASE + '/public/forest-water-and-community.md', 'E')

    def finish(relative, payload):
        if relative in records:
            raise ValueError(f'Duplicate Salgado projection path: {relative}')
        # The represented facts retain their effective/lifecycle dates. The
        # current projection and its source observations were constructed later.
        payload.update(created_at=PUBLICATION_AT, observed_at=PUBLICATION_AT,
                       record_version=PUBLICATION_VERSION,
                       constructor={'id': ACTOR, 'role': 'constructor', 'observed_at': PUBLICATION_AT})
        if isinstance(payload.get('status_observation'), dict):
            payload['status_observation']['observed_at'] = PUBLICATION_AT
        records[relative] = m.finalize(payload, relative, **args)

    def entity(eid, kind, label, slug, route, profile, refs, evidence, media_ids=None):
        relative, payload = m.entity(eid, kind, label, slug, route, at, profile, refs, evidence,
                                    reviewed=args.get('reviewed', False), media_entity_ids=media_ids)
        finish(relative, payload)

    def relation(kind, source, target, evidence, qualifier=None):
        qualifier = qualifier or {}
        key = m.semantic_relation_key(kind, source, target, qualifier)
        if key in used_relation_keys or key not in relation_indexes:
            raise ValueError(f'Missing or repeated Salgado relation binding: {key}')
        used_relation_keys.add(key)
        relative, payload = m.relation(relation_indexes[key], kind, source, target, qualifier, at, references, evidence)
        finish(relative, payload)

    ae = ev('Sebastião Salgado artist study', BASE + '/public/sebastiao-salgado.md', 'E')
    entity(ARTIST, 'ARTIST', 'Sebastião Salgado', 'sebastiao-salgado', '/museum/network/artists/sebastiao-salgado',
        {'profile_type': 'ARTIST', 'authority': {'authority_status': 'established', 'authority_record_ids': [], 'evidence_refs': [ae, se]},
         'name_variants': [{'value': 'Sebastião Salgado', 'variant_role': 'preferred', 'source_kind': 'published_source', 'evidence_refs': [se]}],
         'practice': {'summary': 'Brazilian photographer, born in Aimorés in 1944, died in Paris in 2025. He worked in long black-and-white series published as books, among them Workers (1993), Migrations (2000), Genesis (2013) and Amazônia (2021).',
                      'areas': ['photography', 'documentary photography', 'landscape'], 'evidence_refs': [ae, *salgado_holding_evidence()]}}, references, [ae, se])
    pre = ev('Amazônia project study', BASE + '/public/amazonia-project.md', 'E')
    entity(PROJECT, 'PROJECT_OR_SERIES', 'Amazônia', 'amazonia', '/museum/network/projects/amazonia',
        {'profile_type': 'PROJECT_OR_SERIES', 'project_type': 'project', 'project_relation_basis': 'source_project_record',
         'agent_entity_ids': [ARTIST], 'work_entity_ids': WORKS, 'source_record_ids': references,
         'scope_statement': 'Amazônia is Sebastião Salgado’s series of photographs of the Amazon forest and its inhabitants, published as a book in 2021 and issued as Ethereum tokens in 2022. The Museum holds six.',
         'ownership_boundary': 'punk6529 proposed the six with the gift; the Museum adopted the group and its title.', 'evidence_refs': [pre, se]}, references + [ARTIST], [pre, se])
    facts = {}
    fact_specs = {
        'mint': ('verified', 'Minted in 2022.', ev('Ownership history from mint to Museum', 'evidence/salgado-amazonia-provenance/summary.json', 'A')),
        'payment': ('not_applicable', 'Given at no cost to the Museum.', ge),
        'title': ('verified', 'The gift passed the donor’s interest in the tokens; copyright stays with the rights holders.', ce),
        'custody': ('verified', 'The Museum held all six at Ethereum block 25971024.', ev('Ownership check', 'evidence/salgado-amazonia-custody/summary.json', 'A')),
        'rights': ('verified_with_conditions', 'The Museum may show and publish the photographs with credit. It grants no licence for reuse by others.', re),
        'technical': ('verified_with_conditions', 'The files decode and display. The contract’s owner and admins can change the metadata.', se),
        'preservation': ('in_progress', 'Both archive copies restored; later texts archived separately.', pe),
        'display': ('verified_with_conditions', 'Shown whole, with credit and alt text.', re)}
    for name, (status, note, evidence) in fact_specs.items():
        facts[name] = {'status': status, 'as_of': at, 'notes': note, 'evidence_refs': [evidence]}
    for i, (wid, mid, source, display) in enumerate(zip(WORKS, MEDIA, sources['objects'], media['items']), 1):
        oid = LOT + f'.{i:02d}'
        obj = m.load_json(m.ROOT / BASE / 'objects' / (oid + '.json'))['payload']
        oe = ev('Catalogue entry', BASE + '/public/' + oid + '.md', 'E')
        title = obj['title']
        # The recorded caption year is distinct from the NFT release year.
        import re as regex
        text = (m.ROOT / BASE / 'public' / (oid + '.md')).read_text(encoding='utf8')
        year = regex.search(r'\*, from \*Amazônia\*, (\d{4})', text).group(1)
        entity(wid, 'WORK', title, wid, '/museum/network/works/' + wid,
            {'profile_type': 'WORK', 'title': title, 'creator_entity_ids': [ARTIST],
             'creation_date': {'display': year, 'status': 'established', 'earliest': year + '-01-01', 'latest': year + '-12-31', 'evidence_refs': [oe, se]},
             'medium': obj['medium'], 'work_lifecycle_status': 'accessioned',
             'current_museum_relation': {'museum_entity_id': institution, 'relation_status': 'permanent_collection', 'as_of': at, 'evidence_refs': [ce]},
             'mint_fact': facts['mint'], 'collection_membership': {'status': 'permanent_collection', 'collection_entity_id': collection, 'accession_entity_ids': [ACCESSION], 'source_record_ids': [LOT, CERT], 'evidence_refs': [ce]},
             'project_or_series_entity_ids': [PROJECT], 'acquisition_entity_ids': [GROUP], 'program_entity_ids': [program], 'accession_entity_ids': [ACCESSION],
             'lifecycle_observations': [m.lifecycle_observation(f'6529NM-W-OBS-{39+i:04d}', 'accessioned_into_permanent_collection', 'accessioned', at, [CERT, oid], 'Gift of punk6529, 13 September 2026.', [ce])],
             'component_references': [m.authoritative_typed_reference('component', oid, 'WORK_DESCRIPTION', [ce])],
             'manifestation_references': [m.governed_typed_reference(identity_inventory, 'manifestation', oid + '.TOKEN', oid, [se], source_status='verified')],
             'identity_boundary': f'Sebastião Salgado’s photograph {title}, {year}, issued as token {source["token_id"]} of the Amazônia digital edition, 2022.', 'evidence_refs': [oe, ce, se]},
             references + [oid, ARTIST, PROJECT, GROUP, ACCESSION], [oe, ce, se], [mid])
        if display['work_entity_id'] != wid or display['media_reference_entity_id'] != mid or display['source']['sha256'] != source['image']['sha256']:
            raise ValueError(f'Salgado presentation identity mismatch: {wid}')
        derivative = next(x for x in display['presentation']['derivatives'] if x['width'] == 1280)
        image_path = derivative['repository_path']
        digest = m.sha256_file(m.ROOT / image_path)
        if digest != derivative['sha256']:
            raise ValueError(f'Salgado media fixity mismatch: {image_path}')
        profile = m.media_profile('museum_generated_public_derivative', None, image_path, 'image/webp', True, derivative['width'], derivative['height'],
            display['presentation']['alt_text'], 'provided', wid, obj['credit_line'], 'cleared_with_conditions', 'retrieved', [oid, LOT + f'.RIGHTS.{i:02d}'], PUBLICATION_AT,
            {'status': 'verified', 'algorithm': 'sha256', 'digest': digest, 'verified_at': at, 'basis': 'Rebuilt byte for byte from each archive copy.'},
            ['view', 'thumbnail', 'hero', 'alt_text', 'copy_citation'], source_byte_size=derivative['byte_size'],
            transform='Full-frame Adobe RGB to fixed sRGB; Lanczos resize; WebP quality 82, method 6; EXIF/XMP stripped.',
            token_source_locator={'uri': source['image']['uri'], 'repository_path': None},
            token_source_fixity={'status': 'verified', 'algorithm': 'sha256', 'digest': source['image']['sha256'], 'verified_at': at, 'basis': 'Matches the source JPEG checked in August 2026.'},
            rights_label='Credited Museum display', rights_evidence_refs=[re, de], source_observation_evidence_refs=[se, pe, me], accessibility_evidence_refs=[oe, me])
        profile['media']['rights']['notes'] = 'Credited Museum display.'
        profile['media']['source_observation']['notes'] = 'The source files are kept; the metadata address can change.'
        entity(mid, 'MEDIA_REFERENCE', title, None, None, profile, references + [wid, oid], [se, pe, re, de, me])
        for predicate, source_id, target in [('ARTIST_CREATES_WORK', ARTIST, wid), ('PROJECT_CONTEXTUALIZES_WORK', PROJECT, wid), ('CURATED_ACQUISITION_BRINGS_TOGETHER_WORK', GROUP, wid), ('ACCESSION_ADMITS_WORK', ACCESSION, wid), ('COLLECTION_CONTAINS_WORK', collection, wid), ('ENTITY_HAS_MEDIA', wid, mid)]:
            qualifier = {'CURATED_ACQUISITION_BRINGS_TOGETHER_WORK': {'display_order': i},
                         'ACCESSION_ADMITS_WORK': {'accession_object_id': oid},
                         'COLLECTION_CONTAINS_WORK': {'collection_membership_status': 'permanent_collection'},
                         'ENTITY_HAS_MEDIA': {'media_context': 'primary'}}.get(predicate, {})
            relation(predicate, source_id, target, [ce, oe], qualifier)
    entity(ACCESSION, 'ACCESSION', 'Gift of six photographs by Sebastião Salgado, 2026', None, None,
        {'profile_type': 'ACCESSION', 'accession_number': LOT, 'accession_status': 'complete', 'admitted_work_entity_ids': WORKS, 'source_accession_record_id': LOT, 'evidence_refs': [ce]}, references + WORKS, [ce])
    entity(GROUP, 'CURATED_ACQUISITION', TITLE, 'forest-water-and-community', '/museum/network/acquisitions/forest-water-and-community',
        {'profile_type': 'CURATED_ACQUISITION', 'title': TITLE, 'thesis': 'Six photographs by Sebastião Salgado from Amazônia, made between 2016 and 2019 in Amazonas, Roraima and Acre, given by punk6529 in 2026.',
         'acquisition_method': 'donation', 'program_or_pathway': {'kind': 'acquisition_program', 'entity_ids': [program], 'source_record_ids': [GAA]},
         'work_entity_ids': WORKS, 'source_work_record_ids': certificate['object_ids'], 'collection_effect': 'permanent_collection',
         'lifecycle': {'status': 'accessioned_into_permanent_collection', 'as_of': at, 'evidence_refs': [ce]},
         'lifecycle_observations': [m.lifecycle_observation('6529NM-CA-OBS-0006', 'accessioned_into_permanent_collection', 'accessioned', at, [CERT, GAA], 'In the Collection since 13 September 2026.', [ce])],
         'independent_acquisition_facts': facts, 'public_credit': 'Gift of punk6529, 2026', 'evidence_refs': [essay, ce, ge]}, references + WORKS + [program, ACCESSION], [essay, ce, ge])
    relation('ACQUISITION_PROGRAM_PRODUCES_ACQUISITION', program, GROUP, [ge])
    relation('AGENT_PLAYS_ROLE', ARTIST, PROJECT, [pre], {'role': 'creator'})
    # Membership changes are new assertions in this review scope. The original
    # collection/program projection remains retrievable at the integration base.
    for eid, field, additions in [(collection, 'admitted_work_entity_ids', WORKS),
                                  (program, 'produced_acquisition_entity_ids', [GROUP])]:
        path = f'records/entities/{eid}.json'
        payload = records.pop(path)['payload']
        payload['profile'][field] += additions
        payload['record_version'] = '1.1.0'
        payload['observed_at'] = at
        payload['effective_at'] = at
        payload['evidence_refs'] += [ce, {'label': 'Earlier collection list',
            'uri': f'https://github.com/6529-Collections/6529networkmuseum/blob/3926d78faacf67a62b8d9b48e15d26c43b52eae9/{path}',
            'observed_at': at, 'evidence_class': 'B'}]
        payload['references'] = sorted(set(payload['references'] + references))
        payload['source_record_ids'] = sorted(set(payload['source_record_ids'] + references))
        payload['profile']['evidence_refs'].append(ce)
        payload['reviewer'] = None
        payload['record_status'] = 'review_pending'
        payload['review_status'] = 'pending_independent_review'
        payload['entity_status'] = 'published' if args.get('reviewed') else 'review_pending'
        payload['status_observation'] = {'status_label': payload['entity_status'], 'observed_at': at, 'evidence_refs': [ce]}
        finish(path, payload)
