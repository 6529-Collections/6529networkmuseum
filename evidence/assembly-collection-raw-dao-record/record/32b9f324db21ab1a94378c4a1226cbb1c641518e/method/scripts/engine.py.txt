import csv,json,collections
from payments import legs,VAULT,AGENTS,L
LG=list(csv.DictReader(open('../notes/onchain/acquisitions_ledger.csv')))
PAYERS={VAULT}|{L(a) for a in AGENTS}|{L('0x5b7B71753A81297d3Fa245C7eB46046787099D60')}
EXTRA=[dict(date='2022-08-09',frm=L('0x5b7B71753A81297d3Fa245C7eB46046787099D60'),to=None,eth=e,tx='0x7bf385e0caba9060bbbe197b1272d71454dbb80fe4c6fb85af935e8f3843cf1f',src='Disperse',pref=p) for p,e in [('0xaa3677',1.3),('0xde1fdb',2.5),('0xe53b43',1.1)]]
def senders():
    s=collections.OrderedDict()
    for r in LG: s.setdefault(L(r['from_address']),[]).append(r)
    return s
def engine():
    ls=legs()
    # resolve disperse prefixes
    S=senders()
    for e in EXTRA:
        m=[a for a in S if a.startswith(e['pref'])]
        assert len(m)==1,(e,m)
        e=dict(e);e['to']=m[0];ls.append(e)
    res={}
    for a,rows in S.items():
        paid=[x for x in ls if x['to']==a and x['frm'] in PAYERS]
        ret=[x for x in ls if x['frm']==a and x['to'] in PAYERS]
        res[a]=(paid,ret)
    return S,res
if __name__=='__main__':
    S,res=engine()
    for a,rows in S.items():
        p,r=res[a]
        pe=sum(x['eth'] for x in p);re=sum(x['eth'] for x in r)
        cols=collections.Counter(x['collection'] for x in rows)
        print(a[:10],len(rows),dict(cols),'paid %.4f ret %.4f'%(pe,re),[ (x['date'][:10],round(x['eth'],3),x['frm'][:6]) for x in p][:4],[(x['date'][:10],round(x['eth'],3)) for x in r][:3])
