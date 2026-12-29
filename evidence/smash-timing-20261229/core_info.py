import sys;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
import xml.etree.ElementTree as ET
CF=M.BASE/'config'
CB={int(c.get('ID')):c for c in ET.parse(CF/'CardBaseInfo.xml').getroot().iter() if (c.get('ID') or '').isdigit() and c.get('Pre')}
print({k:v for k,v in list(CB[38].attrib.items())})
SKF=ET.parse(CF/'CardSkill.xml').getroot()
sk={int(e.get('ID')):e for e in SKF.iter('Skill') if (e.get('ID') or '').isdigit()}
print(ET.tostring(sk[2201],encoding='unicode')[:600])
import collections
seen=set()
for k,x in sorted(CARDS.items(),key=lambda z:(-z[1]['card']['stars'],-z[1]['card']['level'])):
    c=x['card'];b=CB[c['id']]
    if c['stars']<3 and c['level']<50 and x['tw'] not in('于吉','董襲','文鴦'): continue
    n=b.find(f"Skills_{c['stars']}");ids=[z.get('ID') for z in (n if n is not None else [])]
    print(k,x['tw'],c['stars'],'★',c['level'],'準',b.get('Pre'),'統',x['cost'],x['ins_tw'],'符',c['rune'],c['attack'],c['hp'],ids)
