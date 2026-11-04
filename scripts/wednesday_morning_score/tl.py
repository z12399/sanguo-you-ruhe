import pickle,sys,collections,xml.etree.ElementTree as ET
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
want=sys.argv[2].split(',')
last={}
for e in ev:
    if e['kind'] in('api_entry','api_return'):
        tb=e.get('target_before') or e.get('target_after')
        if not tb:continue
        i=tb['instance'];r=reg.get(i)
        if not r:continue
        n=names.get(str(r['initial']['card_id']))
        if n in want and r['role'] in('primary','friendly_original'):
            last[(e['UI_round'],n)]=(tb['attack_total'],tb['hp'],tb['max_hp'],tb['position'],tb['state'])
for ui in range(1,33):
    row=[f"{n}:{last[(ui,n)]}" for n in want if (ui,n) in last]
    if row:print(ui,' | '.join(row))
