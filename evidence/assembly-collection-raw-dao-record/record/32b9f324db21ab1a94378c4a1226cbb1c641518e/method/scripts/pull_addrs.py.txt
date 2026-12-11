import sys,json,csv; sys.path.insert(0,'.')
from pull_addr import pages
import os
addrs=sys.argv[1:]
for a in addrs:
    out={}
    for kind,path,par in [('tx',f'/addresses/{a}/transactions',''),('itx',f'/addresses/{a}/internal-transactions',''),('erc20',f'/addresses/{a}/token-transfers','type=ERC-20')]:
        it=pages(path,par)
        out[kind]=it
    json.dump(out,open(f'raw/addr_{a.lower()}.json','w'))
    print(a,{k:len(v) for k,v in out.items()},flush=True)
