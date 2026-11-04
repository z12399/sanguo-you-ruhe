import pickle,sys,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
seen={}
for e in ev:
    tb=e.get('target_before')
    if not tb: continue
    i=tb['instance'];r=reg.get(i)
    if not r or r['origin_side']!=sys.argv[2]: continue
    n=names.get(str(r['initial']['card_id']))+('' if r['role'] in ('friendly_original','primary','add') else '['+r['role'][:6]+']')
    if tb['state']==2 and i not in seen: seen[i]=(e['UI_round'],tb['position'],n)
print(sorted(seen.values()))
