import sys,re,json,xml.etree.ElementTree as ET
sys.path.insert(0,'src');sys.stdout.reconfigure(encoding='utf-8')
from sanguo._guild_boss import io
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
SK={e.get('ID'):e for e in ET.parse(C+'CardSkill.xml').getroot().iter() if e.get('ID')}
CB={c.get('ID'):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
d=lambda i:re.sub(r'\{[^}]*\}','',SK[i].get('Description') or '') if i in SK else ''
sc=io.read('models/boss-rotation-special1005-scenario-20261102-v2.json')
roster,index,costs,refs=io.load_sources(sc)
pat=re.compile(sys.argv[1])
for r in roster['cards']:
    c=r['observed_current_Card14'];b=CB[str(c['id'])]
    if b.get('Rare') not in ('3','4','5') or c['level']<50: continue
    n=b.find(f"Skills_{c['stars']}");ids=[s.get('ID') for s in n] if n is not None else []
    ids.append(str(c['inscription']))
    hit=[f"{SK[i].get('Name')}:{d(i)}" for i in ids if i in SK and pat.search(d(i))]
    if hit: print(r['instance'],b.get('Name'),f"{c['stars']}★{c['level']}",'統',costs[r['instance']]['cost'],'攻',c.get('attack'),' | '.join(hit))
