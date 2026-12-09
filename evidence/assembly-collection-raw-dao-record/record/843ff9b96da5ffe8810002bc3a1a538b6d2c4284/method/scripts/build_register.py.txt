import csv,json,re,datetime,collections
from base import *
from engine import engine
import curation as C
STORE='0x495f947276749ce646f68ac8c248420045cb7b5e'
VAULT='0xf9ff406304e9075d93a2328ce4550b87e0757a10'
MUSEUM='0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c'
SPAM={145,146,152,153,154,155,156,165}
IT=json.load(open('raw/instance_transfers.json'))
S_,RES=engine()
from payments import legs
legs_all=legs()
# ---- membership sets --------------------------------------------------------------------------
votes=json.load(open('raw/snapshot_votes_full.json'))
rawid={p['id'] for p in json.load(open('raw/snapshot_proposals_full.json'))['rawdao.eth']}
VOT=set()
for pid,v in votes.items():
    if pid in rawid:
        for x in v: VOT.add(L(x['voter']))
HOLD={L(r['address']) for r in csv.DictReader(open(OC+'raw_holder_eth_distributions.csv'))}
RAWOUT={L(r['to']) for r in csv.DictReader(open(OC+'main_vault_erc20_flows.csv')) if r['token']=='RAW' and L(r['from'])==VAULT}
FLAM={L(r['to']) for r in csv.DictReader(open(OC+'flames_transfers.csv'))}
DISP=set(json.load(open('raw/disperse_recipients.json')))
def wev(a):
    a=L(a);out=[]
    if a in VOT: out.append('voted on a rawdao.eth Snapshot proposal')
    if a in HOLD: out.append('$RAW holder at the 1 Apr 2023 payout')
    if a in RAWOUT: out.append('received $RAW from the Main Vault')
    if a in DISP: out.append('RAW compensation Disperse recipient (2022)')
    if a in FLAM: out.append('received $FLAMES (Nov 2021)')
    return out
def ts(s): return s.replace('T',' ').replace('.000000Z',' UTC').replace('Z',' UTC')
def d10(s): return s[:10]
def creator_of(c,t):
    c=L(c)
    if c==STORE: return '0x'+format(int(t)>>96,'040x'),'derived from the OpenSea Shared Storefront token id (high 160 bits = creator)'
    v=IT.get(c+'/'+str(t))
    if v:
        f=sorted(v,key=lambda x:x['timestamp'])[0]
        if f['from']['hash'].lower()=='0x'+'0'*40: return L(f['to']['hash']),'first mint transfer of the token (Blockscout instance transfers)'
    return '',''
def series_of(title,coll,mus):
    m=re.search(r'from \*(.+?)\*',mus.get('w_title','') or '')
    if m: return m.group(1)
    m=re.match(r'(.*?)\s*[#(]\s*\d',title or '')
    if mus and mus.get('w_artist') and m: return m.group(1).strip(' -')
    if coll and coll not in('OpenSea Shared Storefront','Foundation','Quantum Art','QuantumUnlocked'): return coll
    if m: return m.group(1).strip(' -')
    return coll
def stripst(s): return (s or '').replace('*','')
def edition(r,mt):
    c=L(r['contract'])
    if c==STORE:
        sup=int(r['token_id'])&((1<<40)-1)
        return 'ERC-1155 edition of %d (low 40 bits of token id)'%sup,'ERC-1155'
    t=mt.get('ttype') or ''
    m=re.search(r'#(\d+)/(\d+)',r['title'] or '')
    if m: return 'edition %s of %s (from the title)'%(m.group(1),m.group(2)),t or 'ERC-721'
    return ('1 (one ERC-721 token)' if t=='ERC-721' else ('ERC-1155 token, 1 transferred' if t=='ERC-1155' else 'unknown')),t
cols=['row_id','group','artist','artist_basis','artist_status','title','series','collection_label','contract','token_id','token_standard','edition_qty','opensea_url',
 'date_in_utc','entry_tx','entry_method','from_address','from_ens','acquisition_mechanism',
 'eth_gross_group','eth_returned_group','eth_net_group','group_size','eth_net_per_token','usd_at_day_close','price_basis','payment_dates','payment_tx','return_tx','payment_path','price_status',
 'decision_route','route_status','route_source','framework_vote','vote_tally','artist_member','member_evidence','creator_wallet','creator_wallet_basis',
 'exit_date','exit_tx','exit_recipient','onward_path','sale_price','sale_tx','current_holder','in_museum_160','museum_object_id','museum_schedule_no','museum_delivery_tx','museum_attribution_confidence','status']
rows=[];spam=[]
cnt_by_sender=collections.Counter(L(r['from_address']) for i,r in enumerate(LG) if i not in SPAM)
SALE={9:('6.5527 ETH','0x72aaa0ca2069821f067ec927d4d90c756633a12abc570e903dfd066e76415a6f','sold 12 Jun 2024 to rockefellercap.eth (Seaport fulfillBasicOrder)'),
      84:('10.00125 ETH','0x494451f6e47837778581e48cb118444fe5b20820bf1f1ab9e703a7347caf38b3','sold 20 Jan 2025 to twinflames.eth (Seaport fulfillBasicOrder)'),
      20:('0.4875 WETH','0xd5be128b7c886d3c32ad8a658a75c3f063cc814a16425439c71abde27858f7f4','sold 10 Jan 2025 to 0x6B67623f (Seaport matchAdvancedOrders)')}
def sale_from_inst(c,t,after):
    v=IT.get(L(c)+'/'+str(t)) or []
    for x in sorted(v,key=lambda x:x['timestamp']):
        if x['timestamp']>after and (x.get('method') or '') in('finalizeReserveAuction','fulfillBasicOrder_efficient_6GL6yc','matchOrders','matchAdvancedOrders','fulfillAdvancedOrder','atomicMatch_'):
            return x
    return None
for i,r in enumerate(LG):
    if i==102: continue
    k=key(r['contract'],r['token_id']);mus=MUS.get(k,{});mt=meta(r['tx'],r['contract'],r['token_id']);et=ENT.get(r['tx'])
    snd=L(r['from_address']);sp='0x'+snd[2:10]
    base=dict.fromkeys(cols,'')
    base['row_id']='R%03d'%(i+1);base['group']='RAW Main Vault'
    ttl=C.TITLE.get(i) or stripst(mus.get('w_title')) or r['title'] or mt.get('name') or ''
    base['title']=ttl
    if mus:
        base['artist']=mus['w_artist'];base['artist_basis']='museum list-of-works (attribution_confidence=%s)'%mus['w_conf'];base['artist_status']='PROVEN' if mus['w_conf']=='certain' else ('INFERRED' if mus['w_conf']=='high' else 'UNKNOWN')
        if mus['w_conf']=='unidentified': base['artist']='UNKNOWN (museum: unidentified photographer)'
    elif i in C.ART:
        a,s,b=C.ART[i];base['artist']=a;base['artist_status']=s;base['artist_basis']=b
    elif r['artist_field']:
        base['artist']=r['artist_field'];base['artist_status']='PROVEN';base['artist_basis']='artist field in the token metadata'
    else:
        base['artist']='UNKNOWN';base['artist_status']='UNKNOWN';base['artist_basis']='no source names the artist'
    base['series']=series_of(ttl,r['collection'],mus) if i not in(0,1,102) else r['collection']
    base['collection_label']=r['collection'];base['contract']=r['contract'];base['token_id']=r['token_id']
    ed,std=edition(r,mt);base['edition_qty']=ed;base['token_standard']=std
    base['opensea_url']='https://opensea.io/assets/ethereum/%s/%s'%(r['contract'],r['token_id'])
    base['date_in_utc']=ts(et['tx']['timestamp']) if et else r['date'];base['entry_tx']=r['tx'];base['entry_method']=(et['tx']['method'] if et else '') or ''
    base['from_address']=r['from_address']
    ens=r['from_ens']
    if not ens and et:
        for it in et['tt']['items']:
            if L(it['from']['hash'])==snd and it['from'].get('ens_domain_name'): ens=it['from']['ens_domain_name']
    base['from_ens']=ens
    m=base['entry_method']
    if snd==('0x'+'0'*40): mech='mint from the zero address into the Safe (%s)'%m
    elif m in('airdrop','Airdrop'): mech='airdrop to the Safe (%s)'%m
    elif m=='proxyAssert': mech='transfer into the Safe called by the sender through OpenSea\'s OwnableDelegateProxy (proxyAssert); the Safe\'s own transactions contain no marketplace call'
    else: mech='transfer into the Safe called by the sender on the NFT contract (%s); the Safe\'s own transactions contain no marketplace call'%m
    base['acquisition_mechanism']=mech
    # --- price
    paid,ret=RES[snd]
    nopr=sp in('0x41f02460','0x5c2a00d4','0xdba7dcbc','0x0bc4f582','0x00000000')
    n=cnt_by_sender[snd]
    pt=sum(x['eth'] for x in paid);rt=sum(x['eth'] for x in ret)
    pr_status='UNKNOWN'
    if pt>0 and not nopr:
        net=pt-rt
        base['eth_gross_group']='%.4f'%pt;base['eth_returned_group']='%.4f'%rt;base['eth_net_group']='%.4f'%net;base['group_size']=n
        base['eth_net_per_token']='%.4f'%(net/n)
        base['payment_dates']='; '.join(sorted({d10(x['date']) for x in paid}))
        base['payment_tx']='; '.join(sorted({x['tx'] for x in paid}))
        base['return_tx']='; '.join(sorted({x['tx'] for x in ret}))
        agents=sorted({x['frm'] for x in paid if x['frm']!=VAULT})
        path=[]
        if agents:
            for ag in agents:
                fund=[x for x in legs_all if x['frm']==VAULT and x['to']==ag]
                path.append('Safe -> agent wallet %s (%s) -> seller'%(ag,', '.join('%.4f ETH on %s tx %s'%(f['eth'],d10(f['date']),f['tx']) for f in fund)))
        else: path.append('Safe -> seller (direct)')
        if rt>0: path.append('seller returned %.4f ETH to %s'%(rt,', '.join(sorted({x['to'] for x in ret}))))
        base['payment_path']=' | '.join(path)
        base['price_basis']=('single price; ' if n==1 else 'group price: one payment to this seller for %d tokens, split equally here; the record shows no per-token price; '%n)+('net of the seller return shown; ' if rt>0 else '')+'the payment is a plain ETH transfer, the Safe has no marketplace call to prove what it bought'
        gap=min(abs((datetime.date.fromisoformat(d10(x['date']))-datetime.date.fromisoformat(d10(base['date_in_utc']))).days) for x in paid)
        pr_status='PROVEN' if (n==1 and not agents and gap<=45) else 'INFERRED'
        if gap>45: base['price_basis']+='; payment %d days apart from the delivery date'%gap
    else:
        base['price_basis']='no payment found from the Safe or its payment agents to this sender' if not nopr else {'0x41f02460':'sender is itself a payment agent (see route)','0x0bc4f582':'no payment found','0x5c2a00d4':'sender is a Safe owner; no payment found','0xdba7dcbc':'sender is a Safe owner; no payment found','0x00000000':'mint; no payment'}[sp]
    if i in(136,137,138,139):
        base['price_basis']='no payment to this sender; announced by RAW as one set with the Untitled (the 25 ETH went to 0xB69189 for its 5 tokens)'
    # --- route
    rt_=C.RO.get(i) or C.S.get(sp)
    if not rt_: rt_=('UNCLEAR','UNKNOWN','no source','none',None)
    route,rstat,rsrc,vk,fw=rt_
    base['decision_route']=C.ROUTES[route];base['route_status']=rstat;base['route_source']=rsrc
    base['framework_vote']=C.FW.get(fw,'') if fw else ''
    base['vote_tally']={'discord':'tally not preserved (Discord poll)','none':'no vote recorded','vote':C.FW.get(fw,'')}[vk]
    if route in('DONATION_DTLUIZ','DONATION_DAMICO','GIFT','AIRDROP_ARTIST','MINT_6529','FOUND_TF49','FOUND_OWNER') and pr_status=='UNKNOWN': pr_status='NONE-EXPECTED' if rstat!='UNKNOWN' else 'UNKNOWN'
    base['price_status']=pr_status
    # --- membership
    cw,cb=creator_of(r['contract'],r['token_id']);base['creator_wallet']=cw;base['creator_wallet_basis']=cb
    ev=wev(cw) if cw else []
    art=base['artist']
    if art in C.MY: base['artist_member']='yes';base['member_evidence']=C.MY[art]+('; artist attribution is INFERRED so this is too' if base['artist_status']=='INFERRED' else '')
    elif ev: base['artist_member']='wallet-evidence';base['member_evidence']='the wallet that created the token (%s) %s; the record does not say the wallet belongs to the artist'%(cw,'; '.join(ev))
    else: base['artist_member']='not shown';base['member_evidence']=''
    # --- exit
    x=EXK.get(k)
    if x:
        base['exit_date']=x['date'];base['exit_tx']=x['tx'];base['exit_recipient']=x['vault_sent_to'];base['onward_path']=x['onward_path']
    if mus:
        base['current_holder']='Museum Safe %s (networkmuseum.6529.eth); custody read at finalized block 26521091'%MC['museum_address']
        base['in_museum_160']='yes';base['museum_object_id']=mus['object_id'];base['museum_schedule_no']=mus['schedule_number'];base['museum_delivery_tx']=mus['transaction_hash'];base['museum_attribution_confidence']=mus['w_conf']
    else:
        base['in_museum_160']='no'
        v=IT.get(L(r['contract'])+'/'+r['token_id'])
        if x and v:
            last=sorted(v,key=lambda y:y['timestamp'])[-1]
            base['current_holder']='%s%s (last transfer %s, %s, tx %s; read from Blockscout in Dec 2026)'%(last['to']['hash'],' / '+last['to']['ens_domain_name'] if last['to'].get('ens_domain_name') else '',last['timestamp'][:10],last.get('method'),last['transaction_hash'])
        elif x: base['current_holder']='not re-read; last recipient in the exit ledger path: '+(x['onward_path'] or x['vault_sent_to'])
        else: base['current_holder']='Main Vault (no exit in the exit ledger)'
    if i==0:
        v=sorted(IT[L(r['contract'])+'/'+r['token_id']],key=lambda y:y['timestamp'])
        base['onward_path']='; '.join('%s %s>%s %s tx %s'%(y['timestamp'][:10],y['from']['hash'][:10],y['to']['hash'][:10],y.get('method'),y['transaction_hash']) for y in v if y['timestamp']>'2022')
        base['acquisition_mechanism']+='. The ledger lists this token twice (14 Oct 2021 and 19 May 2022): it left the Safe on 17 May 2022 to 0x586Bc439 and came back on 19 May 2022 through 0x1506EC8A; one token, one row here. The name was registered on 2 Sep 2021 by the sender 0xDbA7Dc (registerWithConfig)'
    if i in SALE:
        p,stx,desc=SALE[i];base['sale_price']=p+' ('+desc+'; price from the earlier on-chain pass, verify at the tx)';base['sale_tx']=stx
    elif route=='DONATION_DTLUIZ' and 'Carpoolers' in ttl:
        sx=sale_from_inst(r['contract'],r['token_id'],'2024-05-05')
        base['sale_price']='group of five Carpoolers sold on Foundation 13 May 2024: 0.771 + 0.771 + 0.85 + 1.018 + 1.131 = 4.54 ETH (mapping of amounts to tokens not resolved)'
        if sx: base['sale_tx']=sx['transaction_hash']+' (buyer '+sx['to']['hash']+(' / '+sx['to']['ens_domain_name'] if sx['to'].get('ens_domain_name') else '')+')'
    if not base['sale_price'] and x and '2025-01-22 -> 0xfEaE88b979ec76FF83F96dfBb5CFca42b92B6A1F' in (x['onward_path'] or ''):
        base['sale_price']='part of a lot: the notes/onchain README records 5.0 ETH (three payments of 2 + 2 + 1) from 0x267be1C1D684F78cb4F6a176C4911b741E4Ffdc0 on 22 Jan 2025 for the 143 tokens sent to 0xfEaE88 that day; no per-token price on the record (not re-verified here)'
    # overall status
    ps=pr_status
    if rstat=='UNKNOWN' or ps=='UNKNOWN': st='UNKNOWN'
    elif rstat=='PROVEN' and ps in('PROVEN','NONE-EXPECTED'): st='PROVEN'
    else: st='INFERRED'
    base['status']=st
    (spam if i in SPAM else rows).append(base)
# ---- the 30 museum works that never entered the Main Vault ----------------------------------------
ra={L(r['contract'])+'/'+r['token_id'] for r in LG}
EOA_PRIOR='0xef5245d9'
nr=[]
for k,o in sorted(MUS.items(),key=lambda kv:kv[1]['schedule_number']):
    if k[0]+'/'+k[1] in ra: continue
    v=sorted(IT[k[0]+'/'+k[1]],key=lambda x:x['timestamp'])
    base=dict.fromkeys(cols,'');base['group']='non-RAW museum work (never in the Main Vault)'
    base['row_id']='N%03d'%o['schedule_number']
    base['artist']=o['w_artist'];base['artist_basis']='museum list-of-works (attribution_confidence=%s)'%o['w_conf'];base['artist_status']='PROVEN' if o['w_conf']=='certain' else 'INFERRED'
    base['title']=stripst(o['w_title']);m=re.search(r'from \*(.+?)\*',o['w_title']);base['series']=m.group(1) if m else ('49/23' if 'Eddi' in o['w_artist'] else '')
    base['collection_label']={'0x18b9dcf27425da53b83848cfa2c760c9156aaa0b':'49/23 (contract 0x18b9dcf2)','0x3b3ee1931dc30c1957379fac9aba94d1c48a5405':'Foundation',STORE:'OpenSea Shared Storefront'}.get(k[0],k[0])
    base['contract']=o['contract'];base['token_id']=o['token_id'];base['token_standard']=o.get('token_standard','') or ('ERC-1155' if k[0]==STORE else 'ERC-721')
    base['edition_qty']=('ERC-1155 edition of %d (low 40 bits of token id)'%(int(k[1])&((1<<40)-1))) if k[0]==STORE else '1 (one ERC-721 token)'
    base['opensea_url']='https://opensea.io/assets/ethereum/%s/%s'%(o['contract'],o['token_id'])
    # entry: first transfer into the assembly wallet 0xfEaE88
    ent=[x for x in v if L(x['to']['hash']).startswith('0xfeae88')]
    e=ent[0] if ent else v[0]
    base['date_in_utc']=ts(e['timestamp']);base['entry_tx']=e['transaction_hash'];base['entry_method']=e.get('method') or ''
    base['from_address']=e['from']['hash'];base['from_ens']=e['from'].get('ens_domain_name') or ''
    base['acquisition_mechanism']='into wallet 0xfEaE88b979ec76FF83F96dfBb5CFca42b92B6A1F (it received 143 RAW works on 22 Jan 2025 and sent the 160 works to social.6529.eth on 4 Nov 2026; the earlier notes infer it is Assembly\'s wallet, which is not proven): '+('minted straight to it (multicall)' if e['from']['hash'].lower().startswith('0x0000') else 'transfer (%s) from %s'%(e.get('method'),e['from']['hash']))
    base['price_basis']='not determined: the transfer carries no ETH and the earlier legs (Foundation auction, OpenSea Shared Storefront transfers) were not priced here'
    base['price_status']='UNKNOWN'
    base['decision_route']=C.ROUTES['NOT_RAW'];base['route_status']='PROVEN'
    base['route_source']='Blockscout instance transfers (Dec 2026): none of the %d transfers of this token involves the Main Vault; custody summary of the museum (6529NM.2026.007)'%len(v)
    base['vote_tally']='no vote recorded'
    cw,cb=creator_of(k[0],k[1]);base['creator_wallet']=cw;base['creator_wallet_basis']=cb
    art=o['w_artist']
    if art in C.MY: base['artist_member']='yes';base['member_evidence']=C.MY[art]
    elif art=='Misha de Ridder':
        base['artist_member']='not shown';base['member_evidence']='forum handle mishaderidder (a Dutch member) and mishaderidder.eth (0xC304Eef1...) voted on A16 and A19; the record does not say they are the artist, and the Foundation creator wallet is %s'%cw
    else:
        ev=wev(cw) if cw else [];base['artist_member']='wallet-evidence' if ev else 'not shown'
        base['member_evidence']=('creator wallet %s %s'%(cw,'; '.join(ev))) if ev else ''
    base['in_museum_160']='yes';base['museum_object_id']=o['object_id'];base['museum_schedule_no']=o['schedule_number'];base['museum_delivery_tx']=o['transaction_hash'];base['museum_attribution_confidence']=o['w_conf']
    base['current_holder']='Museum Safe %s (networkmuseum.6529.eth); custody read at finalized block 26521091'%MC['museum_address']
    base['onward_path']=' -> '.join('%s %s>%s'%(x['timestamp'][:10],x['from']['hash'][:8],x['to']['hash'][:8]) for x in v)
    base['status']='UNKNOWN'
    nr.append(base)
allrows=rows+nr
# ---- outputs --------------------------------------------------------------------------------------
with open('registro-por-obra.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(allrows)
scols=['row_id','title','collection_label','contract','token_id','opensea_url','date_in_utc','entry_tx','entry_method','from_address','sender_note']
with open('spam-airdrops.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=scols);w.writeheader()
    for b in spam:
        b=dict(b);b['sender_note']='unsolicited token; no payment; '+('Seaport fulfillAdvancedOrder entry' if b['entry_method']=='fulfillAdvancedOrder' else 'entry method '+b['entry_method']);w.writerow({c:b.get(c,'') for c in scols})
json.dump(allrows,open('raw/register_rows.json','w'))
pr=[b for b in rows if b['eth_net_per_token']]
print('RAW rows',len(rows),'spam',len(spam),'non-RAW',len(nr),'total',len(allrows))
print('priced rows',len(pr),'(ledger before: 45)')
print(collections.Counter(b['status'] for b in allrows))
print(collections.Counter(b['route_status'] for b in allrows))
print(collections.Counter(b['price_status'] for b in rows))
print(collections.Counter(b['artist_member'] for b in allrows))
print(collections.Counter(b['decision_route'][:40] for b in allrows))
print(collections.Counter(b['in_museum_160'] for b in allrows))
print('sum net',sum(float(b['eth_net_per_token']) for b in pr))
