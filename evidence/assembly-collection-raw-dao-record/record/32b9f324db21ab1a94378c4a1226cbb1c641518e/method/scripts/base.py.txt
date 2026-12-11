import csv,json,collections
from payments import L
OC='../notes/onchain/'
LG=list(csv.DictReader(open(OC+'acquisitions_ledger.csv')))
EX=list(csv.DictReader(open(OC+'exit_ledger.csv')))
ENT=json.load(open('raw/entry_txs.json'))
MC=json.load(open('raw/museum_repo/evidence/assembly-collection-custody/summary.json'))
MW=json.load(open('raw/museum_repo/evidence/assembly-collection-catalogue/list-of-works.json'))
def key(c,t): return (L(c),str(t))
MUS={}
for o in MC['objects']:
    MUS[key(o['contract'],o['token_id'])]=dict(o)
for w in MW['works']:
    for k,o in MUS.items():
        if o['object_id']==w['object_id']: o.update(w_artist=w['artist'],w_conf=w['attribution_confidence'],w_title=w['title'],w_date=w['date'],w_medium=w['medium'],w_tokname=w['token_name'])
EXK={key(r['contract'],r['token_id']):r for r in EX}
def meta(tx,c,t):
    d=ENT.get(tx)
    if not d: return {}
    for it in d['tt']['items']:
        if L(it['token']['address_hash'])==L(c) and str(it['total'].get('token_id'))==str(t):
            ti=it['total'].get('token_instance') or {}
            md=ti.get('metadata') or {}
            return dict(name=md.get('name'),desc=(md.get('description') or '')[:120],tname=it['token'].get('name'),ttype=it.get('token_type'),sym=it['token'].get('symbol'),ts=None)
    return {}
if __name__=='__main__':
    n=0
    for i,r in enumerate(LG):
        k=key(r['contract'],r['token_id']);m=MUS.get(k,{});mt=meta(r['tx'],r['contract'],r['token_id'])
        print(i,r['date'],r['from_address'][:8],r['collection'][:22],'|',(r['title'] or mt.get('name') or '')[:30],'|',m.get('w_artist'),'|',m.get('w_title'),'|',r['qty'],mt.get('ttype'),'M' if m else '-', 'X' if k in EXK else '-')
