import sys,re,json,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
SK={e.get('ID'):e for e in ET.parse(C+'CardSkill.xml').getroot().iter() if e.get('ID')}
CB={c.get('ID'):c for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
for f in sys.argv[1:]:
    s=json.load(open(f,encoding='utf-8'))
    print('==',f)
    for e in s['enemy_card14']:
        c=CB[str(e['id'])]; n=c.find(f"Skills_{e['stars']}")
        print(e['id'],c.get('Name'),e['stars'],'★',e['level'],'攻',e['attack'],'血',e['hp'])
        for sk in (n if n is not None else []):
            i=sk.get('ID'); x=SK.get(i)
            if x is None: continue
            print('   ',i,x.get('Name'),re.sub(r'\{[^}]*\}','',x.get('Description') or ''))
    print('up strategy',s['up_bp']['strategy'],'start',s['up_bp']['strategystartturn'])
