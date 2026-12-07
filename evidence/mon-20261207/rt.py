"""逐回合：各卡（含王）位置、攻擊、生命；王每回合受傷。用法：rt.py state.pkl [卡名過濾,...]"""
import pickle,sys,collections,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
st=pickle.load(open(sys.argv[1],'rb'));ev=st['events'];reg=st['registry']
prim=[k for k,r in reg.items() if r.get('role')=='primary']
def nm(i):
    r=reg.get(i) or {};ini=r.get('initial') or {}
    return names.get(str(ini.get('card_id')),str(i))+('' if r.get('origin_side')=='down' else '(敵)')+('王' if i in prim else '')
snap=collections.defaultdict(dict);dmg=collections.Counter();zones=[]
for e in ev:
    if e['kind']=='api_return':
        t=e.get('target_after') or {}
        if t.get('instance'):snap[e['UI_round']][t['instance']]=t
    if e['kind']=='hp_store' and e['target_instance'] in prim and e['hp_after']<e['hp_before'] and e.get('source_store_kind')!='setup_clamp':
        dmg[e['UI_round']]+=max(0,e['hp_before'])-max(0,e['hp_after'])
    if e['kind']=='zone_change':
        a=e['after'] or [];b=e['before'] or []
        zones.append((e['UI_round'],nm(e['instance']),b[0]['zone'] if b else None,a[0]['zone'] if a else None))
for z in zones:print('Z',*z)
cum=0
for r in sorted(snap):
    cum+=dmg[r]
    row=[f"{nm(i)}@{t.get('position')}:攻{t.get('attack_total')}/血{t.get('hp')}" for i,t in sorted(snap[r].items(),key=lambda x:(str(x[1].get('owner_side')),x[1].get('position') if x[1].get('position') is not None else 99)) if (t.get('position') or -1)>=0 or t.get('position')==0]
    print(f"R{r} 王傷{dmg[r]:,} 累{cum:,} |"," ".join(row))
