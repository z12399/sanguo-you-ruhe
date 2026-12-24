"""敗場的城牆傷害：依半回合彙整（場上人數、來源）。argv: old/zr 起 數"""
from tr303 import *
from collections import Counter
z=json.load(open('outputs/phone-native/diag79/zr4.json'))['303'];t,sid,w,_=teams()['303']
if sys.argv[1]=='zr': t,sid,w=z['team'],z['sid'],z['gate']
cards=[M.card(k)[0] for k in t]
N8=T.name
orig=b.step;log=[]
def step():
    p=b.battle_snapshot();m=len(b.skill_emissions);r=orig();q=b.battle_snapshot()
    d=p['players']['down']['wall_hp']-q['players']['down']['wall_hp']
    if d>0:
        e=b.skill_emissions[m:];w_=e[-1] if e else None
        log.append(((p['turn_internal']+1)//2,d,len(p['players']['down']['field']),len(p['players']['up']['field']),'+'.join(dict.fromkeys(N8(x['source_card_id'])+':'+T.skill(x['skill_id']) for x in e[-3:])) or '普攻'))
    return r
b.step=step
src=Counter();n=0
for s in range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3])):
    log.clear();S=play(cards,sid,w,s)
    if S[-1]['player_down_win']: continue
    n+=1;P=[];last=None
    for a in S:
        if a['turn_internal']!=last and last: P.append(prev)
        last=a['turn_internal'];prev=a
    P.append(S[-1])
    print('== 敗',s)
    for a in P:
        f=lambda q:' '.join(f"{N8(c['card_id'])}{c['attack']}/{c['hp']}" for c in a['players'][q]['field']);r=(a['turn_internal']+1)//2
        if a['turn_internal']%2==0 or a is P[-1]: print(f"R{r} 牆{a['players']['down']['wall_hp']} 敵牆{a['players']['up']['wall_hp']}｜我 {f('down')}｜手 {' '.join(N8(c['card_id']) for c in a['players']['down']['hand'])}｜敵 {f('up')}")
    for r,d,x,y,e in log: src[e]+=d;print('   ',r,d,x,'對',y,e)
print('敗',n,src.most_common(12))
