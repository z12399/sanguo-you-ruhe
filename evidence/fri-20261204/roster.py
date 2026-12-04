import sys,json,xml.etree.ElementTree as ET
sys.path.insert(0,'src')
from sanguo._guild_boss import io, search as S
sc=io.read(sys.argv[1])
roster,index,costs,refs=io.load_sources(sc)
cards,_,_=S.catalog()
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
ins={}
for f in ['Inscription.xml','CardInscription.xml']:
    try:
        for e in ET.parse(C+f).getroot().iter():
            if e.get('ID') or e.get('id'): ins[int(e.get('ID') or e.get('id'))]=e.get('Name') or e.get('name')
    except Exception as ex: pass
for r in roster['cards']:
    c=r['observed_current_Card14'];row=cards.get(c['id'],{})
    if c['stars']<3 and c['level']<60: continue
    print(r['instance'],c['id'],row.get('Name'),'R'+str(row.get('Rare')),f"{c['stars']}★{c['level']}",c['inscription'],ins.get(c['inscription'],'?'),'cost',costs[r['instance']]['cost'],'AT',c['attack'],'HP',c['hp'])
