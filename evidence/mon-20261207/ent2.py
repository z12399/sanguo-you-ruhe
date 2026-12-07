"""位置變化，並在每次 1 號位陣亡時列出手牌卡的等待與狀態。用法：ent2.py state.pkl"""
import pickle,sys,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));reg=st['registry'];pos={};snap={}
for e in st['events']:
    if e['kind'] not in('api_entry','api_return'):continue
    t=(e.get('target_before') if e['kind']=='api_entry' else e.get('target_after')) or {}
    i=t.get('instance');r=reg.get(i) or {}
    if r.get('origin_side')!='down' or t.get('position') is None:continue
    snap[i]=t;p=t['position']
    if pos.get(i)!=p:
        if i in pos and e['UI_round']>=7:
            extra=''
            if pos[i]==0 and p==-1:
                extra=' 手:'+','.join(f"{names.get(str(s.get('card_id')))}s{s.get('state')}w{s.get('remaining_wait')}" for k,s in snap.items() if s.get('position')==-1 and k!=i)
            print(f"R{e['UI_round']} t{e['turn_internal']} {names.get(str(t.get('card_id')))} {pos[i]}→{p} hp{t.get('hp')}{extra}")
        pos[i]=p
