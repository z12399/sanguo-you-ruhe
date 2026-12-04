import sys,re,xml.etree.ElementTree as ET
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
SK={e.get('ID'):e for e in ET.parse(C+'CardSkill.xml').getroot().iter() if e.get('ID')}
desc=lambda i:re.sub(r'\{[^}]*\}','',SK[i].get('Description') or '') if i in SK else ''
CB={c.get('ID'):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
def skills(cid,star):
    n=CB[str(cid)].find(f'Skills_{star}'); return [s.get('ID') for s in n] if n is not None else []
sc=io.read('models/boss-rotation-special1004-scenario-20261102-v2.json')
roster,index,costs,refs=io.load_sources(sc)
pat=re.compile(r'敌人阵亡|敌方.*阵亡时|召唤物|召唤的|击杀')
for r in roster['cards']:
    c=r['observed_current_Card14']; nm=CB[str(c['id'])].get('Name')
    if CB[str(c['id'])].get('Rare') not in ('3','4','5') or c['level']<50: continue
    ids=skills(c['id'],c['stars'])+[str(c['inscription'])]
    if nm=='辛宪英': print('辛宪英',r['instance'],f"{c['stars']}★{c['level']}",costs[r['instance']]['cost'],[(SK[i].get('Name'),desc(i)) for i in ids if i in SK])
    hit=[(SK[i].get('Name'),desc(i)[:80]) for i in ids if pat.search(desc(i))]
    if hit and nm!='辛宪英': print(r['instance'],nm,f"{c['stars']}★{c['level']}",costs[r['instance']]['cost'],hit)
