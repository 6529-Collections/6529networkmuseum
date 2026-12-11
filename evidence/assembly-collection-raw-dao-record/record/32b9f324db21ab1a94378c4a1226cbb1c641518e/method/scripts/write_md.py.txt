import json,collections
import curation as C
R=json.load(open('raw/register_rows.json'))
names={v:k for k,v in C.ROUTES.items()}
by=collections.OrderedDict((k,[]) for k in C.ROUTES)
for b in R: by[names[b['decision_route']]].append(b)
o=[]
w=o.append
w('# Register by work: the Assembly Collection and the RAW DAO Main Vault\n')
w('Sources: the chain (Blockscout, Safe Transaction Service, Snapshot hub), the 6529 Network Museum records (`6529networkmuseum`, accession 6529NM.2026.007) and the `notes/` folder of the bench. Every column, the method and the gaps are in `METODO.md`. The full table is `registro-por-obra.csv` (one row per token); spam is in `spam-airdrops.csv`; the votes are in `votacoes.md` (written in Portuguese).\n')
w('Tags: **PROVEN** = an on-chain record or a public statement by RAW itself closes the point. **INFERRED** = deduced from date, payer, name match or pattern; the reason is written. **UNKNOWN** = the record does not say. The tag on each work is the weakest of its decision route and its price.\n')
tot=collections.Counter(b['status'] for b in R)
w('Count: %d rows (%d distinct tokens that entered the Main Vault, plus %d museum works that never passed through it). PROVEN %d, INFERRED %d, UNKNOWN %d. A further 8 spam tokens are in `spam-airdrops.csv`.\n'%(len(R),len(R)-30,30,tot['PROVEN'],tot['INFERRED'],tot['UNKNOWN']))
for rk,lst in by.items():
    if not lst: continue
    lst.sort(key=lambda b:(b['date_in_utc'],b['row_id']))
    sts=collections.Counter(b['route_status'] for b in lst)
    w('\n## %s\n'%C.ROUTES[rk])
    w('%d works; route status: %s. First entry %s, last %s.\n'%(len(lst),', '.join('%s %d'%(k,v) for k,v in sts.items()),lst[0]['date_in_utc'][:10],lst[-1]['date_in_utc'][:10]))
    srcs=[]
    for b in lst:
        if b['route_source'] not in srcs: srcs.append(b['route_source'])
    w('**Public source for the route.** '+' / '.join(srcs[:3])+('' if len(srcs)<=3 else ' (+ %d more seller-specific sources in the CSV)'%(len(srcs)-3))+'\n')
    fws=[]
    for b in lst:
        if b['framework_vote'] and b['framework_vote'] not in fws: fws.append(b['framework_vote'])
    if fws: w('**Vote that created the route.** '+' | '.join(fws)+'\n')
    for b in lst:
        w('\n**%s** — %s, *%s*  `[%s]`'%(b['row_id'],b['artist'],b['title'],b['status']))
        w('- Series/collection: %s. Contract `%s`, token `%s` (%s; %s). [OpenSea](%s)'%(b['series'] or b['collection_label'],b['contract'],b['token_id'][:30]+('…' if len(b['token_id'])>30 else ''),b['token_standard'],b['edition_qty'],b['opensea_url']))
        w('- In: %s, tx `%s`, method `%s`, from `%s`%s. %s'%(b['date_in_utc'],b['entry_tx'],b['entry_method'],b['from_address'],' ('+b['from_ens']+')' if b['from_ens'] else '',b['acquisition_mechanism']))
        if b['eth_net_per_token']:
            w('- Price (%s): paid %s ETH, returned by the seller %s ETH, net %s ETH for %s token(s); **%s ETH per token** in this register. Paid on %s, tx `%s`%s. Path: %s. Basis: %s.'%(b['price_status'],b['eth_gross_group'],b['eth_returned_group'],b['eth_net_group'],b['group_size'],b['eth_net_per_token'],b['payment_dates'],b['payment_tx'].replace('; ','`, `'),(', return tx `'+b['return_tx'].replace('; ','`, `')+'`') if b['return_tx'] else '',b['payment_path'],b['price_basis']))
        else:
            w('- Price (%s): no payment attributed. %s'%(b['price_status'],b['price_basis']))
        w('- Route (%s): %s Vote: %s'%(b['route_status'],b['route_source'],(b['vote_tally'] if len(b['vote_tally'])<80 else 'see the vote above')))
        w('- Artist (%s): %s. RAW member? **%s**%s'%(b['artist_status'],b['artist_basis'],b['artist_member'],(' — '+b['member_evidence']) if b['member_evidence'] else ''))
        if b['exit_date']:
            w('- Out of the vault: %s, tx `%s`, to `%s`. Path: %s'%(b['exit_date'],b['exit_tx'],b['exit_recipient'],b['onward_path'] or '—'))
            if b['sale_price']: w('- Sale: %s%s'%(b['sale_price'],(', tx `'+b['sale_tx']+'`') if b['sale_tx'] else ''))
        elif b['group'].startswith('non'):
            w('- Path: %s'%b['onward_path'])
        w('- Now: %s. In museum 160: %s%s.'%(b['current_holder'],b['in_museum_160'],(' (object %s, delivery tx `%s`)'%(b['museum_object_id'],b['museum_delivery_tx'])) if b['museum_object_id'] else ''))
open('registro-por-obra.md','w',encoding='utf-8').write('\n'.join(o)+'\n')
print(len('\n'.join(o)))
