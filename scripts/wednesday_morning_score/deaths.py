import pickle,sys,collections,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
def nm(i):
    r=reg.get(i);return (names.get(str(r['initial']['card_id'])) if r and r.get('initial') else '?')
dmg=collections.defaultdict(collections.Counter);atk={}
for e in ev:
    if e['kind']=='hp_store':
        r=reg.get(e['target_instance'])
        if not r or r.get('origin_side')!='down':continue
        d=e['hp_before']-e['hp_after']
        cc=e.get('caller_context') or []
        src=(f"{nm_owner}" if False else '')+(' > '.join(f"{names.get(str(c['owner']['card_id']))}{'(敵)' if c['owner']['owner_side']=='up' else ''}:{sk.get(str(c['skill_id'])) or c['skill_id']}" for c in cc) or 'normal')
        if d>0:dmg[nm(e['target_instance'])][src]+=d
        if e['hp_after']<=0 and e['hp_before']>0:print('UI',e['UI_round'],'DEATH',nm(e['target_instance']),'by',src,d)
mx=collections.defaultdict(int)
for e in ev:
    if e['kind'] in('api_entry','api_return'):
        tb=e.get('target_before') or e.get('target_after')
        if tb and tb.get('card_id')==597:mx[e['UI_round']]=max(mx[e['UI_round']],tb['attack_total'])
print('597 max atk',dict(mx))
for k,c in dmg.items():print(' ',k,sum(c.values()),c.most_common(3))
