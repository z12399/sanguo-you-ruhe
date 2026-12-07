"""列出指定卡（名）在回合區間內的生命變動與來源技能。用法：hpl.py state.pkl 卡名 R起 R迄"""
import pickle,sys,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
st=pickle.load(open(sys.argv[1],'rb'));reg=st['registry'];who=sys.argv[2];a,b=int(sys.argv[3]),int(sys.argv[4])
prim=[k for k,r in reg.items() if r.get('role')=='primary']
def nm(i):
    r=reg.get(i) or {};return names.get(str((r.get('initial') or {}).get('card_id')),str(i))+('' if r.get('origin_side')=='down' else '(敵)')
for e in st['events']:
    if e['kind']=='hp_store' and a<=e['UI_round']<=b and (nm(e['target_instance'])==who or (who=='王' and e['target_instance'] in prim)):
        cc=e.get('caller_context') or []
        chain='>'.join(f"{nm(c['owner']['instance'])}.{sk.get(str(c['skill_id']),c['skill_id'])}" for c in cc[-3:]) or '-'
        print(f"R{e['UI_round']} {nm(e['target_instance'])} {e['hp_before']}->{e['hp_after']} ({e['hp_after']-e['hp_before']:+}) {e.get('source_store_kind')} {chain}")
