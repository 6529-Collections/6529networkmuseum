import json,urllib.request,time
def gql(q,v=None):
    for i in range(5):
        try:
            req=urllib.request.Request('https://hub.snapshot.org/graphql',data=json.dumps({'query':q,'variables':v or {}}).encode(),headers={'Content-Type':'application/json','User-Agent':'research-bench'})
            with urllib.request.urlopen(req,timeout=60) as r: return json.loads(r.read())
        except Exception as e:
            print('retry',e); time.sleep(3*(i+1))
PQ='''query($space:String!){proposals(first:100,where:{space:$space},orderBy:"created",orderDirection:asc){id title author created start end state type choices scores scores_total votes quorum snapshot network strategies{name} discussion link ipfs}}'''
VQ='''query($id:String!,$skip:Int!){votes(first:1000,skip:$skip,where:{proposal:$id},orderBy:"vp",orderDirection:desc){voter vp choice created}}'''
out={}
for sp in ['rawdao.eth','fingerprints.eth']:
    ps=gql(PQ,{'space':sp})['data']['proposals']
    out[sp]=ps; print(sp,len(ps))
json.dump(out,open('raw/snapshot_proposals_full.json','w'))
votes={}
want=[p for p in out['rawdao.eth']]
fp_ids=['QmPjqdJMGBUAVG9khaXjmt17kMfJTUEguFrhj2yz3Rh3jk','QmTsdUfB6f3unx89Ph1uZq2pez6k6LPwYSAqeHNXYLNvC5','0x824d5acba039bffe7e522006a0b5b5d1417bf178116a844e5b6fdbe36587a783']
want+= [p for p in out['fingerprints.eth'] if p['id'] in fp_ids]
for p in want:
    allv=[];skip=0
    while True:
        r=gql(VQ,{'id':p['id'],'skip':skip})['data']['votes']
        allv+=r
        if len(r)<1000: break
        skip+=1000
    votes[p['id']]=allv
    print(p['id'][:12],p['title'][:40],len(allv),p['votes'])
json.dump(votes,open('raw/snapshot_votes_full.json','w'))
