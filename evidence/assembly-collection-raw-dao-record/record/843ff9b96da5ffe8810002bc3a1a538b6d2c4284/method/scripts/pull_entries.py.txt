import sys,csv,json; sys.path.insert(0,'.')
import fetch
r=list(csv.DictReader(open('../notes/onchain/acquisitions_ledger.csv')))
txs=sorted(set(x['tx'] for x in r))
out={}
for i,h in enumerate(txs):
    t=fetch.tx(h); tt=fetch.tt(h)
    out[h]={'tx':t,'tt':tt}
    if i%10==0: print(i,flush=True)
json.dump(out,open('raw/entry_txs.json','w'))
print('done')
