"""逐回合我方每張卡最後快照：位置/狀態/攻/血。用法：pos.py state.pkl R起 R迄"""
import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));reg=st['registry'];a,b=int(sys.argv[2]),int(sys.argv[3])
last={};out=collections.OrderedDict()
for e in st['events']:
    if e['kind']=='api_return':
        t=e.get('target_after') or {}
        if t.get('instance'):last[t['instance']]=t
    if e['kind'] in('api_return','hp_store') and e['UI_round']>b:break
    r=e.get('UI_round',0)
    if a<=r<=b:out[r]=dict(last)
for r,snap in out.items():
    row=[]
    for i,t in snap.items():
        rg=reg.get(i) or {}
        if rg.get('origin_side')!='down':
            if rg.get('role')=='primary':row.append(f"[王 攻{t.get('attack_total')}]")
            continue
        row.append(f"{names.get(str(t.get('card_id')),'?')}:p{t.get('position')}s{t.get('state')}w{t.get('remaining_wait')}攻{t.get('attack_total')}血{t.get('hp')}")
    print(f'R{r}',' '.join(row))
