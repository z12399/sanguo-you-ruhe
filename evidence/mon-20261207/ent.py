"""我方卡上場（位置 -1→k）與陣亡（k→-1）事件，附 turn_internal。用法：ent.py state.pkl"""
import pickle,sys,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));reg=st['registry'];pos={}
for e in st['events']:
    if e['kind'] not in('api_entry','api_return'):continue
    t=(e.get('target_before') if e['kind']=='api_entry' else e.get('target_after')) or {}
    i=t.get('instance');r=reg.get(i) or {}
    if r.get('origin_side')!='down' or t.get('position') is None:continue
    p=t['position']
    if pos.get(i)!=p:
        if i in pos:print(f"R{e['UI_round']} t{e['turn_internal']} {names.get(str(t.get('card_id')))}{i[-2:]} {pos[i]}→{p} hp{t.get('hp')} w{t.get('remaining_wait')} {e['api']}")
        pos[i]=p
