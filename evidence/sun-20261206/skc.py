"""逐卡×技能 統計技能觸發次數（skill_entry）。用法：skc.py state.pkl ..."""
import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
fs=sys.argv[1:];tabs=[]
for f in fs:
    st=pickle.load(open(f,'rb'));reg=st['registry'];cnt=collections.Counter();first={}
    for e in st['events']:
        if e['kind']!='skill_entry':continue
        s=e.get('skill') or {};o=s.get('owner') or {};i=o.get('instance');r=reg.get(i) or {}
        if o.get('owner_side')!='down':continue
        n=names.get(str(o.get('card_id')),'?')+('' if r.get('role')=='friendly_original' else '*')
        k=(n,sk.get(str(s.get('skill_id')),str(s.get('skill_id')))+(' ['+s.get('method','').split('::')[0]+']' if 0 else ''));cnt[k]+=1;first.setdefault(k,e.get('UI_round'))
    tabs.append((cnt,first))
keys=sorted(set().union(*[t[0] for t in tabs]))
print('卡・技能',*[f.split('/')[-2] for f in fs],sep='\t')
for k in keys:print(f'{k[0]}・{k[1]}',*[f"{t[0][k]}(R{t[1].get(k,'-')})" for t in tabs],sep='\t')
