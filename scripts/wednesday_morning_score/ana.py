import pickle,sys,collections,json,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter() if s.get('ID') and s.get('Name')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry'];bp=st['by_pointer']
byid={e['id']:e for e in ev}
def nm(i):
    r=reg.get(i)
    if not r: return str(i)
    return names.get(str(r['initial']['card_id']),'?')+('' if r['role'] in('friendly_original',) else '['+r['role'][:5]+']')
def src(ent):
    ps=ent['parent_skill_stack']
    if ps: return nm(ps[-1]['owner']['instance'])+':'+str(sk.get(str(ps[-1]['skill_id']),ps[-1]['skill_id']))
    x=ent.get('source_argument_X2_raw')
    if x is not None:
        p=bp.get(int(x,16) if isinstance(x,str) else x)
        return nm(p)+':普攻' if p else 'ptr'+str(x)
    return 'normal?'
dmg=collections.Counter()
for e in ev:
    if e['kind']=='hp_store' and (reg.get(e['target_instance'],{}).get('role')=='primary' or e['target_instance']=='wall-up') and e['hp_after']<e['hp_before']:
        ent=byid.get(e['base_api_entry_id'])
        k=('牆→' if e['target_instance']=='wall-up' else '')+(src(ent) if ent else '?')
        dmg[k]+=e['hp_before']-e['hp_after']
for k,v in dmg.most_common(20):print(v,k)
print('--deaths / wall')
for e in ev:
    if e['kind']=='hp_store' and e['hp_before']>0 and e['hp_after']<=0:
        t=e['target_instance']
        if reg.get(t,{}).get('origin_side')=='down' or t=='wall-down':
            ent=byid.get(e['base_api_entry_id'])
            print(e['UI_round'],nm(t),'<-',src(ent) if ent else '?',e['hp_before'],'->',e['hp_after'])
w=[e for e in ev if e['kind']=='hp_store' and e['target_instance']=='wall-down']
print('wall-down last',w[-1]['UI_round'],w[-1]['hp_after'] if w else None)
