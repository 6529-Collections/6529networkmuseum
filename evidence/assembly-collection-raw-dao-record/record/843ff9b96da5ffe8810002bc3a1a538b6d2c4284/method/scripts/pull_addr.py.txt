import sys,json,urllib.parse; sys.path.insert(0,'.')
import fetch
BS=fetch.BS
def pages(path,params=''):
    items=[];nxt=None;n=0
    while True:
        url=f'{BS}{path}?{params}'
        if nxt: url+='&'+urllib.parse.urlencode(nxt)
        d=fetch.get(url)
        if '_error' in d: print('ERR',url,d); break
        items+=d.get('items',[]); nxt=d.get('next_page_params'); n+=1
        if not nxt: break
    return items
if __name__=='__main__':
    SAFES={'main':'0xF9FF406304e9075d93A2328cE4550b87e0757A10','finance':'0xc2428eb30a09E1f32dA0240747b1931F2Ce35b19','opex':'0xBFA8502b56E7732d9Bc201d6576d1a3a31C0f7f1'}
    for k,a in SAFES.items():
        for kind,path in [('itx',f'/addresses/{a}/internal-transactions'),('tt',f'/addresses/{a}/token-transfers'),('tx',f'/addresses/{a}/transactions')]:
            it=pages(path)
            json.dump(it,open(f'raw/{k}_{kind}.json','w'))
            print(k,kind,len(it),flush=True)
