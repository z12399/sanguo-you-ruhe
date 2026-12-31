"""tr31.py 場景 '隊伍' 兵法 起始 種子,種子 [every] [ev 起-迄]：逐回合追蹤＋原王傷害來源"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
sys.path.append('E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages')
from pathlib import Path
_s=open('E:/sanguo-you-ruhe/outputs/claude-hh-alt/trb.py',encoding='utf8').read().split("if __name__=='__main__':")[0];exec(_s[_s.index('import random,hashlib'):])
sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/ev28/tg');import trace_guild as TG
SKE={int(c.get('ID')):c for c in ET.parse(CFG+'CardSkill.xml').getroot().iter('Skill')}
TG.name=lambda i:s2t(CB[i].get('Name')) if i in CB else str(i)
TG.skill=lambda i:s2t(SKE[i].get('Name') or SKE[i].get('NE') or str(i)) if i in SKE else str(i)
_B=None
def eng():
    global _B,_C
    if _B is None:
        _B=NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'],Path('E:/sanguo-you-ruhe'),manifest=E.MANIFEST);_B.load_combat_config();_C=_B.checkpoint()
    else:
        _B.restore(_C)
        for l in(_B.skill_emissions,_B.damage_entries,_B.strategy_emissions): l.clear()
    return _B
def tr(t,a,seed,sid,gate,events=None,every=1,out=print,until=99):
    raw,(pos,g,hp,mt)=case(t,a,seed,sid,gate);B=eng();n=len(a);m=len(raw['playerinfoup']['card']);srcs={'kind':'synthetic','description':'週四追蹤'}
    ex=dict(side_0x60=dict(down=0,up=0),card_u16_0x3a=dict(down=[0]*n,up=[0]*m),dialog_id=0,random_position=0)
    def start(battle,*_):
        q=battle.parse_replay_json(raw,excluded_fields=ex,input_source=srcs)
        battle.initialize_from_replay(q['id'],route='boss_start',max_turns=mt,boss_initialization=dict(producer='special_boss_response',response_fields={'0x14':pos,'0x18':g},expected_card_id=raw['playerinfoup']['card'][pos]['id'],input_source=srcs),input_source=srcs)
    TG.start=start
    H,S_,last=TG.trace({'info':{'card':raw['playerinfoup']['card']},'pos':pos,'name':t},[],0,0,seed,events,every,out=out,battle=B,until=until)
    tot=sum(x[1] for x in S_.values());out(f'  總 {tot/1e4:.1f}萬 結束R{(last["turn_internal"]+1)//2}：'+'｜'.join(f'{k_} {n}次 {v/1e4:.1f}' for k_,(n,v) in sorted(S_.items(),key=lambda x:-x[1][1])[:14]))
    return H,S_,last
if __name__=='__main__':
    t,line,sn,gt,seeds=ARG[:5];ev=int(ARG[5]) if len(ARG)>5 else 1;evs=tuple(map(int,ARG[6].split('-'))) if len(ARG)>6 else None
    a=T31(line);print(' '.join(full(i) for i in a),'統率',cost(a),'x%.2f'%mult(t,a),'合法' if ok(t,a) else '不合法')
    for sd in seeds.split(','): print('--種子',sd,flush=True);tr(t,a,int(sd),SIDN[sn],int(gt),evs,ev)
