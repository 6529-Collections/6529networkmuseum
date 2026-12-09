import json,os,time,urllib.request,hashlib,sys
BASE=os.path.dirname(os.path.abspath(__file__))
CACHE=os.path.join(BASE,'cache')
def get(url,tries=5,sleep=0.25):
    h=hashlib.md5(url.encode()).hexdigest()
    p=os.path.join(CACHE,h+'.json')
    if os.path.exists(p):
        return json.load(open(p))
    for i in range(tries):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'research-bench','Accept':'application/json'})
            with urllib.request.urlopen(req,timeout=40) as r:
                d=json.loads(r.read())
            json.dump(d,open(p,'w'))
            time.sleep(sleep)
            return d
        except Exception as e:
            err=str(e)
            if '404' in err:
                json.dump({'_error':404},open(p,'w')); return {'_error':404}
            time.sleep(2+i*3)
    return {'_error':err}
BS='https://eth.blockscout.com/api/v2'
def tx(h): return get(f'{BS}/transactions/{h}')
def itx(h): return get(f'{BS}/transactions/{h}/internal-transactions')
def tt(h):
    out=[];d=get(f'{BS}/transactions/{h}/token-transfers')
    return d
