import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='E:/sanguo-you-ruhe/evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
who=sys.argv[2] if len(sys.argv)>2 else '董白'
def nm(i):
    r=reg.get(i);return (names.get(str(r['initial']['card_id'])) if r and r.get('initial') else '?')
rows=collections.defaultdict(collections.Counter)
for e in ev:
    if e['kind']!='hp_store':continue
    r=reg.get(e['target_instance'])
    if not r or r.get('origin_side')!='down' or nm(e['target_instance'])!=who:continue
    d=e['hp_before']-e['hp_after']
    cc=e.get('caller_context') or []
    src=' > '.join(f"{names.get(str(c['owner']['card_id']))}{'(敵)' if c['owner']['owner_side']=='up' else ''}:{sk.get(str(c['skill_id'])) or c['skill_id']}" for c in cc) or 'normal'
    rows[e['UI_round']][src]+=d
for k in sorted(rows):print(k,dict(rows[k]))
