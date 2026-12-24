"""徐庶上場／陣亡當下的墓地，與八門實際復活到誰。argv: 敵陣 種子起 場數"""
import sys,json,random;sys.path[:0]=['tools/phone-native','src']
import smash_matchup as M, trace_guild as T
from collections import Counter
g=sys.argv[1];s0=int(sys.argv[2]);N=int(sys.argv[3]);X=M.X;G=M.G;XS=61
r=json.load(open('evidence/smash-matchup-20261223/result.json'));W=json.load(open('evidence/smash-weak-20261224/result.json',encoding='utf-8'))['groups']
if g in W: t,sid,w=W[g]['team'],W[g]['sid'],W[g]['gate']
else: c=max(r[g]['curves'],key=lambda c:sum(c['wins'][2:6]));t,sid,w=['card298' if x=='card317' else x for x in c['team']],c['sid'],c['gate']
cards=[M.card(k)[0] for k in t];b=T.engine();cold=b.checkpoint();ent=Counter();die=Counter();first=0
node=X.smash_level(int(g));fl=120;nm=T.name
for s in range(s0,s0+N):
    up,_=X.enemy_cards(node,random.Random(s*1000003+7),{},fl+39,None)
    info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,
     'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
    body=G.payload({'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80},cards,sid,w,s)
    src={'kind':'synthetic','description':'徐庶追蹤'}
    ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(cards),'up':[0]*len(up)},'dialog_id':0,'random_position':0}
    b.restore(cold);p=b.parse_replay_json(body,excluded_fields=ex,input_source=src)
    b.initialize_from_replay(p['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=src)
    sn=b.battle_snapshot();z=lambda q,k:[c['card_id'] for c in q['players']['down'][k]];ev=[];dead=[]
    while not sn['battle_end']:
        q=sn;sn=b.step();a,c=z(q,'grave'),z(sn,'grave')
        for i in set(c)-set(a): dead.append(i)
        if XS in z(sn,'field') and XS not in z(q,'field'): m=('上場',sn['turn_internal'],[nm(i) for i in a if i!=XS],b0:=set(a));ev.append([m[0],m[1],m[2],[]]);pend=(ev[-1],set(a)-{XS},len(ev))
        if XS in c and XS not in a: ev.append(['陣亡',sn['turn_internal'],[nm(i) for i in a],[]]);pend=(ev[-1],set(a)-{XS},0)
        if ev:
            e=ev[-1]
            if sn['turn_internal']<=e[1]:
                e[3]+=[nm(i) for i in set(a)-set(c) if i!=XS]
    print(s,'勝' if sn['player_down_win'] else '敗','首位陣亡',nm(dead[0]) if dead else '',' ; '.join(f"{k} T{(u+1)//2} 墓地{v or '空'} 復活{x or '無'}" for k,u,v,x in ev),flush=True)
