import sys,csv,json; sys.path.insert(0,'.')
import fetch
from pull_addr import pages
acq=list(csv.DictReader(open('../notes/onchain/acquisitions_ledger.csv')))
ex=list(csv.DictReader(open('../notes/onchain/exit_ledger.csv')))
cus=json.load(open('raw/museum_repo/evidence/assembly-collection-custody/summary.json'))['objects']
vt={(x['contract'].lower(),str(int(x['token_id']))) for x in acq}
want=set()
# Foundation + all tokens non-museum + 30 non RAW
for x in acq:
    if x['contract'].lower()=='0x3b3ee1931dc30c1957379fac9aba94d1c48a5405': want.add((x['contract'].lower(),str(int(x['token_id']))))
for x in ex:
    if x['in_museum_safe_160']!='YES': want.add((x['contract'].lower(),str(int(x['token_id']))))
for o in cus:
    k=(o['contract'].lower(),str(int(o['token_id'])))
    if k not in vt: want.add(k)
print(len(want),flush=True)
out={}
for i,(c,t) in enumerate(sorted(want)):
    out[c+'/'+t]=pages(f'/tokens/{c}/instances/{t}/transfers')
    if i%5==0: print(i,flush=True)
    json.dump(out,open('raw/instance_transfers.json','w'))
print('done')
