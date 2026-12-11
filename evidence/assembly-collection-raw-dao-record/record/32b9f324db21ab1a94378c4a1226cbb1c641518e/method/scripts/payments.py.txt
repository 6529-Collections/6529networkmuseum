import json,csv,collections,datetime
VAULT='0xf9ff406304e9075d93a2328ce4550b87e0757a10'
def L(a): return a.lower()
def ts(s): return datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
S=json.load(open('raw/safe_main.json'))
AGENTS=['0x78055C4F09ca575Ef45c6c88C365C1343F36E5CE','0x35DBc695B2237808b03fe38c2BEAaD2Ea067830B','0x147DEe2bb5c74245B65465cfBf484c2a0452Cb0c','0x8B1458405Ba8aCC96be6e909D364EDc26765f190','0x41f02460981E09B228F7b7FbBA4A8668028EB343']
flows=list(csv.DictReader(open('../notes/onchain/main_vault_eth_flows.csv')))
def legs():
    """list of dict(date,from,to,eth,tx,kind) for all ETH movements that could be art payments or returns"""
    out=[]
    # Safe main outgoing ETH (via Safe API: tx hash = execution tx)
    for t in S:
        if t['dataDecoded'] is None and int(t['value'])>0:
            out.append(dict(date=t['executionDate'],frm=VAULT,to=L(t['to']),eth=int(t['value'])/1e18,tx=t['transactionHash'],src='safe nonce %d'%t['nonce']))
    # inbound to Safe (flows file IN rows)
    for f in flows:
        if f['direction']=='IN':
            out.append(dict(date=f['date'],frm=L(f['counterparty']),to=VAULT,eth=float(f['eth']),tx=f['tx'],src='vault inbound'))
    # agents' own txs (normal)
    for a in AGENTS:
        d=json.load(open(f'raw/addr_{a.lower()}.json'))
        for t in d['tx']:
            v=int(t['value'])/1e18
            if v>0 and t['status']=='ok' and t.get('to'):
                if L(t['to']['hash'])==VAULT or L(t['from']['hash'])==L(a) or L(t['to']['hash'])==L(a):
                    out.append(dict(date=t['timestamp'],frm=L(t['from']['hash']),to=L(t['to']['hash']),eth=v,tx=t['hash'],src='agent tx'))
    # dedupe by (tx,frm,to,eth)
    seen=set();res=[]
    for o in out:
        k=(o['tx'],o['frm'],o['to'],round(o['eth'],8))
        if k in seen: continue
        seen.add(k);res.append(o)
    return res
if __name__=='__main__':
    ls=legs(); print(len(ls))
