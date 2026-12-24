"""幻化/無銘文：上場回合、上場後攻血、在場回合數。參數：卡,星,級,銘文 位置(1起) 組…"""
from hh import *
import trace_guild as T, statistics as S
spec,pos=sys.argv[1],int(sys.argv[2]);gs=sys.argv[3].split(',');N=int(sys.argv[4]) if len(sys.argv)>4 else 8
n,s,l,i=spec.split(',');k=mk(n,int(s),int(l),i);mk(n,int(s),int(l),'幻化');cid=ID[n];TT=teams();b=T.engine();cold=b.checkpoint();F=json.load(open('floors.json'))
D=json.load(open(f's1-{n},{s},{l},幻化.json',encoding='utf8')) if Path(f's1-{n},{s},{l},幻化.json').exists() else {}
for g in gs:
    t,sid,w=TT[g];z=[x for x in D.get(g,[])[1:] if x[2]==pos]
    if z: b0=max(z,key=lambda x:x[0]);q=[k if M.CARDS[x]['card']['id']==cid else x for x in b0[3][0]];how=b0[1]
    else: continue
    cards=[M.card(x)[0] for x in q];node=X.smash_level(int(g));fl=F[g];rows=[]
    for sd in range(500,500+N):
        up,_=X.enemy_cards(node,random.Random(sd*1000003+7),{},fl+39,None)
        info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
        body=G.payload({'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80},cards,sid,w,sd);src={'kind':'synthetic','description':'幻化追蹤'}
        ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(cards),'up':[0]*len(up)},'dialog_id':0,'random_position':0}
        b.restore(cold);p=b.parse_replay_json(body,excluded_fields=ex,input_source=src);b.initialize_from_replay(p['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=src)
        sn=b.battle_snapshot();seen=[]
        while not sn['battle_end']:
            sn=b.step();c=[c for c in sn['players']['down']['field'] if c['card_id']==cid]
            if c: seen.append((sn['turn_internal'],c[0]['attack'],c[0]['hp']))
        r=sorted({(x[0]+1)//2 for x in seen});rows.append((r[0] if r else None,max((x[1] for x in seen),default=0),max((x[2] for x in seen),default=0),len(r),(sn['turn_internal']+1)//2,sn['player_down_win']))
    m=lambda j:round(S.mean(x[j] for x in rows if x[0]),1) if any(x[0] for x in rows) else None
    print(f"{spec} 第{pos}位 {g}關{fl} {how}｜上場第{m(0)}回合 最高攻{m(1)} 最高血{m(2)} 在場{m(3)}回合／全場{m(4)}｜沒上場{sum(1 for x in rows if not x[0])}/{N}｜勝{sum(x[5] for x in rows)}",flush=True)
