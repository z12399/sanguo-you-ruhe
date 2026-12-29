"""電腦端逐回合追蹤：why_tr.py 敵陣 種子 配置(json: 隊,兵法,首放)"""
import sys,os,json
g,seed,f,cfg=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),json.loads(sys.argv[4]);sys.argv=['x']
os.environ.setdefault('SANGUO_NATIVE_LIBRARY','E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so')
sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
from eng import _rows
import ref_smash as R
from sanguo.native_replay import NativeReplayBattle
t,s,w=cfg;node=X.smash_level(g);up,_=X.enemy_cards(node,random.Random(seed*1000003+7),{},f+39,None);cs=[dict(get(k)['card']) for k in t]
info={'name':'smash','playerid':0,'level':70,'icon':int(node.get('icon')),'hp':3000*(f-22),'strategystartturn':int(node.get('AI')),'serverid':0,'card':up,'strategy':{'uid':0,'id':int(node.get('StrategyID')),'level':int(node.get('StrategyLevel')),'exp':0,'locked':0}}
b=G.payload({'info':info,'pos':-1,'hp':0,'base':0,'max_turns':80},cs,s,w,seed,lvl=60,wall=45000)
B=NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'],Path('.').resolve(),manifest=X.E.MANIFEST);B.load_combat_config()
from copy import deepcopy
q=X.S.compose_case(X.SCEN,[find('文鴦','七殺')]*0+list(json.loads(os.environ.get('LU','null')) or t),seed,8)
ex=deepcopy(q['excluded_fields']);ex['card_u16_0x3a']={'down':[0]*len(cs),'up':[0]*len(up)}
try: p=B.parse_replay_json(b,excluded_fields=ex,input_source=R.SOURCE)
except Exception as e: print('ERR',repr(e)[:600]);raise SystemExit
B.initialize_from_replay(p['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=R.SOURCE)
last=None;S=B.run(max_steps=20000)['snapshots'];pv=None;N=int(os.environ.get('N','10'))
def sh(p):
    o=[f"T{p['turn_internal']}"]
    for sd in ('down','up'):
        q=p['players'][sd];o.append(f"{'我' if sd=='down' else '敵'} 牆{q['wall_hp']} 手{len(q['hand'])} 墓{len(q['grave'])} ["+' '.join(f"{G.NAME.get(c['card_id'],c['card_id'])}({c['hp']}/{c['attack']})" for c in q['field'])+']')
    print(' | '.join(o))
for x in S+[None]:
    if x is not None and x['turn_internal']==last: pv=x;continue
    if last is not None and last<=N: sh(pv)
    if x is None: break
    last,pv=x['turn_internal'],x
print('我方勝',S[-1]['player_down_win'],'共',last,'內部回合')
