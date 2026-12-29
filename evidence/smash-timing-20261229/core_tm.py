"""電腦端時機追蹤。stdin 每行 json: {"g":敵陣,"cfg":[隊,兵法,首放],"seeds":[..],"tag":""}；輸出每張我方卡首次上場回合、敵方首波回合、文鴦上場時的狀態。"""
import sys,os,json
os.environ.setdefault('SANGUO_NATIVE_LIBRARY','E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so')
F=int(os.environ.get('F','180'));L=[json.loads(x) for x in sys.stdin if x.strip()];sys.argv=['x']
sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
import ref_smash as R
from sanguo.native_replay import NativeReplayBattle
from copy import deepcopy
YJ=next(a for a,b in G.NAME.items() if b=='于吉' and a<400);WY=38
SAFE=['card206','card229','card220','card224','card152','card211','card187'];rd=lambda T:(T+1)//2
for q in L:
    g=q['g'];t,s,w=q['cfg'];cs=[dict(get(k)['card']) for k in t]
    for seed in q['seeds']:
        node=X.smash_level(g);up,_=X.enemy_cards(node,random.Random(seed*1000003+7),{},F+39,None)
        info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(F-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
        b=G.payload({'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80},cs,s,w,seed,lvl=60,wall=45000)
        B=NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'],Path('.').resolve(),manifest=X.E.MANIFEST);B.load_combat_config()
        ex=deepcopy(X.S.compose_case(X.SCEN,SAFE,seed,8)['excluded_fields']);ex['card_u16_0x3a']={'down':[0]*len(cs),'up':[0]*len(up)}
        p=B.parse_replay_json(b,excluded_fields=ex,input_source=R.SOURCE)
        B.initialize_from_replay(p['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=R.SOURCE)
        S=B.run(max_steps=int(os.environ.get('MS','20000')))['snapshots'];ent={};fe=None;W=[];pw=0
        for i,x in enumerate(S):
            T=x['turn_internal'];d=x['players']['down']['field'];u=x['players']['up']['field']
            if u and fe is None: fe=rd(T)
            for c in d: ent.setdefault(G.NAME.get(c['card_id'],str(c['card_id'])),rd(T))
            n=sum(c['card_id']==WY for c in d)
            if n>pw:
                pre=next((y for y in reversed(S[:i]) if y['turn_internal']<T),S[0])['players'];z=[y for y in S if y['turn_internal']==T][-1]['players']
                me=[c for c in z['down']['field'] if c['card_id']==WY]
                W.append({'回':rd(T),'我方回合':T%2==1,'于吉在':any(c['card_id']==YJ for c in d),'敵場前':len(pre['up']['field']),'敵場後':len(z['up']['field']),'敵血前':sum(c['hp'] for c in pre['up']['field']),'敵血後':sum(c['hp'] for c in z['up']['field']),'文鴦血攻':[me[0]['hp'],me[0]['attack']] if me else None})
            pw=n
        print(json.dumps({'tag':q.get('tag',''),'g':g,'seed':seed,'勝':bool(S[-1]['player_down_win']),'終':rd(S[-1]['turn_internal']),'敵首波':fe,'首次上場':ent,'文鴦':W},ensure_ascii=False),flush=True)
