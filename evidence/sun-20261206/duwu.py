"""黷武獻祭：逐施放者統計成功獻祭次數與獻祭量（hp_store 由黷武呼叫）。用法：duwu.py state.pkl ..."""
import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
for f in sys.argv[1:]:
    st=pickle.load(open(f,'rb'));reg=st['registry']
    def nm(i):
        r=reg.get(i) or {};c=(r.get('initial') or {}).get('card_id');return names.get(str(c),'?')
    n=collections.Counter();amt=collections.Counter();rounds=collections.defaultdict(list)
    for e in st['events']:
        if e['kind']!='hp_store':continue
        cc=e.get('caller_context') or []
        if not cc or not sk.get(str(cc[-1]['skill_id']),'').startswith('黩武'):continue
        o=cc[-1]['owner']['instance']
        if e['target_instance']!=o:continue
        d=e['hp_before']-e['hp_after']
        if d<=0:continue
        n[nm(o)]+=1;amt[nm(o)]+=d;rounds[nm(o)].append(e['UI_round'])
    print('==',f)
    for k in n:print(f'  {k} 獻祭 {n[k]} 次 共 {amt[k]:,}（平均 {amt[k]//n[k]:,}，可加攻 {min(1800,0.3*amt[k]/n[k]):.0f}/次） 回合 {rounds[k][0]}..{rounds[k][-1]}')
