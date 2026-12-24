"""逐半回合：我方城牆變化、雙方場上。argv: 隊(old/zr) 種子起 場數 verbose"""
import sys,random;from ab303 import *
import trace_guild as T
def play(cards,sid,w,s,fl=150,gid=303,drop=None):
    global B
    node=o_lv(gid);up,_=o_en(node,random.Random(s*1000003+7),{},fl+39,None)
    info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(fl-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
    body=M.G.payload({'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80},cards,sid,w,s)
    src={'kind':'synthetic','description':'t'};ex={'side_0x60':{'down':0,'up':0},'card_u16_0x3a':{'down':[0]*len(cards),'up':[0]*len(up)},'dialog_id':0,'random_position':0}
    b.restore(cold);p=b.parse_replay_json(body,excluded_fields=ex,input_source=src)
    b.initialize_from_replay(p['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=src)
    out=[b.battle_snapshot()]
    while not out[-1]['battle_end']: b.step();out.append(b.battle_snapshot())
    return out
b=T.engine();cold=b.checkpoint()
if __name__=='__main__':
    z=json.load(open('outputs/phone-native/diag79/zr4.json'))['303'];t,sid,w,_=teams()['303']
    if sys.argv[1]=='zr': t,sid,w=z['team'],z['sid'],z['gate']
    cards=[M.card(k)[0] for k in t]
    for s in range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3])):
        S=play(cards,sid,w,s)
        if s==int(sys.argv[2]) : print(json.dumps(S[8],ensure_ascii=False,default=str)[:1800])
        print('==',s,'勝' if S[-1]['player_down_win'] else '敗')
        for a in S:
            f=lambda q:' '.join(f"{T.name(c['card_id'])}{c.get('attack','')}/{c.get('hp','')}" for c in a['players'][q]['field'])
            W=lambda q:a['players'][q].get('hp',a['players'][q].get('wall'))
            print(a['turn_internal'],W('down'),W('up'),'我',f('down'),'｜敵',f('up'))
