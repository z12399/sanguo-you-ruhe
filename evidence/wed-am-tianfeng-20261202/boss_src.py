import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='E:/sanguo-you-ruhe/evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
def nm(i):
    r=reg.get(i);return (names.get(str(r['initial']['card_id'])) if r and r.get('initial') else '?')
def side(i):
    r=reg.get(i);return r.get('origin_side') if r else '?'
src_tot=collections.Counter();per_round=collections.Counter();tgt=collections.defaultdict(collections.Counter)
for e in ev:
    if e['kind']!='hp_store':continue
    d=e['hp_before']-e['hp_after']
    if d<=0:continue
    t=nm(e['target_instance']);cc=e.get('caller_context') or []
    src=' > '.join(f"{names.get(str(c['owner']['card_id']))}{'(敵)' if c['owner']['owner_side']=='up' else ''}:{sk.get(str(c['skill_id'])) or c['skill_id']}" for c in cc) or 'normal'
    if side(e['target_instance'])=='up':
        tgt[t][src]+=d
        if t=='魔*花曼':src_tot[src]+=d;per_round[e['UI_round']]+=d
print('花曼 total',sum(src_tot.values()))
for s,v in src_tot.most_common(15):print('  ',v,s)
print('per round',sorted(per_round.items()))
for t,c in tgt.items():
    if t!='魔*花曼':print(t,sum(c.values()),c.most_common(4))
