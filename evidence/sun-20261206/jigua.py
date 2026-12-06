"""王平擊寡逐回合觸發、他人加攻、攻擊；虎豹騎首次受傷／陣亡回合與傷害來源。用法：jigua.py state.pkl ..."""
import pickle,collections,sys,xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
sk={s.get('ID'):s.get('Name') for s in ET.parse(C+'CardSkill.xml').getroot().iter('Skill')}
names={c.get('ID'):c.get('Name') for c in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
for f in sys.argv[1:]:
    st=pickle.load(open(f,'rb'));ev=st['events'];reg=st['registry']
    trig=collections.Counter();att={};other=collections.Counter()
    up=[k for k,r in reg.items() if r.get('origin_side')=='up' and r.get('kind')=='card' and r.get('role')!='primary']
    first={};death={};src=collections.defaultdict(collections.Counter)
    for e in ev:
        if e['kind']=='api_entry' and e['api']=='attackChange':
            t=e.get('target_before') or {}
            if t.get('card_id')==79:
                ps=e.get('parent_skill_stack') or []
                if ps and ps[-1]['skill_id']==3279:trig[e['UI_round']]+=1
                else:other[e['UI_round']]+=(e['raw_arguments'] or {}).get('W1',0)
                att[e['UI_round']]=t.get('attack_stored')
        if e['kind']=='hp_store' and e['target_instance'] in up:
            k=e['target_instance']
            if e['hp_after']<e['hp_before']:
                first.setdefault(k,e['UI_round']);cc=e.get('caller_context') or []
                lab=(names.get(str(cc[-1]['owner']['card_id'])) or '?')+'・'+sk.get(str(cc[-1]['skill_id']),'') if cc else '普攻'
                src[k][lab]+=max(0,e['hp_before'])-max(0,e['hp_after'])
            if e['hp_after']<=0<e['hp_before']:death.setdefault(k,e['UI_round'])
    print('==',f)
    print('  擊寡觸發回合',[r for r in range(1,41) if trig.get(r)])
    print('  王平攻擊（第 4,7,…,40 回合加攻前）',[att.get(r) for r in range(4,41,3)])
    print('  他人加攻合計（第 23 回合前）',sum(v for r,v in other.items() if r<23))
    for k in up:print('  虎豹騎',k,'首次受傷',first.get(k),'陣亡',death.get(k),dict(src[k].most_common(4)))
