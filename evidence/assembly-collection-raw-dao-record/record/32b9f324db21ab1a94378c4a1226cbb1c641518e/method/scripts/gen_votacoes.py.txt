import json,csv,datetime,re,sys
sys.path.insert(0,'.')
import fetch
o=json.load(open('raw/snapshot_proposals_full.json'))
V=json.load(open('raw/snapshot_votes_full.json'))
fpb={x['id']:x['body'] for x in json.load(open('raw/fp_bodies.json'))}
rawb={x['id']:x['body'] for x in json.load(open('../snapshot-rawdao-proposals.json'))['data']['proposals']}
def ts(t): return datetime.datetime.fromtimestamp(t,datetime.UTC).strftime('%Y-%m-%d %H:%M UTC')
# known labels (README of notes/onchain; derived from on-chain RAW implied by the 2023 payout)
LAB={'0x8eCb0232':'EOA, no label; 500,000 $RAW implied by the 2023 payout','0x0bD7ABA6':'Main Vault Safe owner; 400,000 $RAW implied','0xD003115C':'72,000 $RAW implied','0x509A83fD':'Main Vault Safe owner; 87,000 $RAW implied','0x22aF33c9':'Main Vault Safe owner and Fingerprints Safe owner; author of RAW incubation proposals; 14,000 $RAW implied','0x586Bc439':'Finance Safe owner; author of Community Curation proposal; 1,500 $RAW implied','0x6B796Cc1':'10,000 $RAW implied','0x0BC4f582':'7702-delegated contract account; sender of the Carpoolers/Foundation tokens (Apr 2022)','0xbC49de68':'Fingerprints DAO Safe','0x5C06e450':'Finance Safe owner','0x5C2a00d4':'Finance and OPEX Safe owner','0x815883a8':'Finance, OPEX and Fingerprints Safe owner','0xc2Fe2CFf':'Main Vault and Finance Safe owner','0xDbA7Dcbc':'Main Vault Safe owner','0x0371A2B8':'OPEX Safe owner; operator of the 2024-25 liquidation'}
def lab(a):
    for k,v in LAB.items():
        if a.lower().startswith(k.lower()): return v
    return ''
ens={}
def ensname(a):
    if a in ens: return ens[a]
    d=fetch.get(f'{fetch.BS}/addresses/{a}')
    n=d.get('ens_domain_name') if isinstance(d,dict) else None
    ens[a]=n or ''
    return ens[a]
def chlabel(p,c):
    ch=p['choices']
    if isinstance(c,int): return ch[c-1] if 0<c<=len(ch) else str(c)
    if isinstance(c,list): return ' > '.join(ch[i-1] for i in c)
    if isinstance(c,dict): return ', '.join(f"{ch[int(k)-1]}:{v}" for k,v in c.items())
    return str(c)
allv=[]
out=[]
def block(p,space):
    body=(rawb.get(p['id']) if space=='rawdao.eth' else fpb.get(p['id'])) or ''
    votes=V[p['id']]
    link=f"https://snapshot.org/#/{space}/proposal/{p['id']}"
    L=[]
    L.append(f"### {p['title']}")
    L.append(f"- Id: `{p['id']}`")
    L.append(f"- Link: {link}")
    L.append(f"- Author: `{p['author']}`"+(f" ({lab(p['author'])})" if lab(p['author']) else '')+(f" [{ensname(p['author'])}]" if ensname(p['author']) else ''))
    L.append(f"- Created {ts(p['created'])}; voting open {ts(p['start'])} to {ts(p['end'])}; state {p['state']}; type {p['type']}; snapshot block {p['snapshot']}; quorum field {p['quorum']}; strategy {', '.join(s['name'] for s in p['strategies'])}")
    sc=p['scores']; tot=p['scores_total']
    L.append('- Result (final scores, token-weighted voting power): '+'; '.join(f"{c}: {s:,.2f}".rstrip('0').rstrip('.') if False else f"{c}: {s:,.2f}" for c,s in zip(p['choices'],sc))+f" (total {tot:,.2f})")
    L.append(f"- Voters: {p['votes']} (Snapshot count) / {len(votes)} votes retrieved")
    L.append('- Text begins: "'+re.sub(r'\s+',' ',body)[:420].strip().replace('"',"'")+('..."' if len(body)>420 else '"'))
    top=sorted(votes,key=lambda x:-x['vp'])[:10]
    L.append('- Largest voters by voting power:')
    L.append('')
    L.append('| # | Address | ENS | Voting power | Choice | Note |')
    L.append('|---|---|---|---|---|---|')
    for i,v in enumerate(top,1):
        L.append(f"| {i} | `{v['voter']}` | {ensname(v['voter'])} | {v['vp']:,.2f} | {chlabel(p,v['choice'])} | {lab(v['voter'])} |")
    L.append('')
    for v in votes:
        allv.append([space,p['id'],p['title'],v['voter'],v['vp'],chlabel(p,v['choice']),ts(v['created'])])
    return '\n'.join(L)
md=['# Votações — Snapshot rawdao.eth (27 propostas) e propostas relacionadas da Fingerprints DAO','',
'Fonte: Snapshot hub GraphQL (https://hub.snapshot.org/graphql), lido em 7 dez 2026. Ids, datas, escolhas, placares e votos são os do hub; o texto citado é o início verbatim do corpo da proposta. "Voting power" é o peso do voto na data do snapshot (strategy `erc20-balance-of`: saldo do token de governança, $RAW no espaço da RAW; token da Fingerprints no espaço dela). "Note" cita a identificação on-chain do README de `notes/onchain/` (saldo $RAW deduzido do pagamento de 2023; nenhuma é identidade civil). A tabela completa de votos (todos os votantes) está em `votos-todos.csv`.','',
'Leitura dos números: a soma dos votos de um mesmo lado é o poder de voto, não o número de pessoas. As colunas "ENS" vêm do reverse record do Blockscout; vazio = sem nome.','','## Parte A. rawdao.eth (27 propostas, 9 dez 2021 a 31 out 2023)','']
for i,p in enumerate(o['rawdao.eth'],1):
    md.append(f"#### A{i:02d}")
    md.append(block(p,'rawdao.eth')); md.append('')
md+=['## Parte B. Fingerprints DAO (fingerprints.eth): as três propostas que tratam da RAW','',
'Critério: as 40 propostas do espaço fingerprints.eth foram lidas pelo corpo; só estas três mencionam a RAW DAO ou o $RAW (as demais não).','']
fpsel=['QmPjqdJMGBUAVG9khaXjmt17kMfJTUEguFrhj2yz3Rh3jk','QmTsdUfB6f3unx89Ph1uZq2pez6k6LPwYSAqeHNXYLNvC5','0x824d5acba039bffe7e522006a0b5b5d1417bf178116a844e5b6fdbe36587a783']
for i,pid in enumerate(fpsel,1):
    p=[x for x in o['fingerprints.eth'] if x['id']==pid][0]
    md.append(f"#### B{i:02d}"); md.append(block(p,'fingerprints.eth')); md.append('')
open('votacoes.md','w').write('\n'.join(md))
with open('votos-todos.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['space','proposal_id','title','voter','voting_power','choice','voted_at']); w.writerows(allv)
print(len(allv),'votes written')
