import sys,re,json,xml.etree.ElementTree as ET
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
SK={e.get('ID'):e for e in ET.parse(C+'CardSkill.xml').getroot().iter() if e.get('ID')}
desc=lambda i:re.sub(r'\{[^}]*\}','',SK[i].get('Description') or '') if i in SK else ''
CB={c.get('ID'):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
def skills(cid,star):
    c=CB[str(cid)]; n=c.find(f'Skills_{star}')
    return [s.get('ID') for s in n] if n is not None else []
pat=re.compile(r'重伤|恢复效果|治疗效果')
sc=io.read('models/boss-rotation-special1004-scenario-20261102-v2.json')
roster,index,costs,refs=io.load_sources(sc)
for r in roster['cards']:
    c=r['observed_current_Card14']
    ids=skills(c['id'],c['stars'])+[str(c['inscription'])]
    hit=[(i,SK[i].get('Name'),desc(i)[:70]) for i in ids if pat.search(desc(i))]
    if hit: print(r['instance'],CB[str(c['id'])].get('Name'),f"{c['stars']}★{c['level']}",costs[r['instance']]['cost'],hit)
# also: which cards (any) have anti-heal at 5 star
print('--- all cards with anti-heal at max star (rare>=4)')
for cid,c in CB.items():
    if c.get('Rare') not in('4','5') or c.get('type')!='0': continue
    ids=skills(cid,int(c.get('maxstar') or 5))
    hit=[(SK[i].get('Name'),desc(i)[:60]) for i in ids if pat.search(desc(i))]
    if hit: print(cid,c.get('Name'),hit)
