import json,os,sys
sys.path[:0]=['src','tools/phone-native']
import export_smash as X, ref_smash as R
from pathlib import Path
from sanguo.native_replay import NativeReplayBattle
from sanguo._guild_boss import search as S
f,seed=sys.argv[1],int(sys.argv[2])
spec=json.load(open(f,encoding='utf-8'))
b=NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'],X.ROOT,manifest=X.E.MANIFEST);b.load_combat_config()
_,_,p,ex,m=X.build(spec,'real',spec['variants']['real'],seed,114)
q=b.parse_replay_json(p,excluded_fields=ex,input_source=R.SOURCE)
b.initialize_from_replay(q['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=R.SOURCE)
r=b.run(max_steps=20000);sn=r['snapshots']
print('emit',json.dumps(b.strategy_emissions,default=str)[:1500])
N=S.card_name;last=None
def fmt(pl):
    s=pl.get('strategy') or {}
    n=lambda z:','.join(N(c['card_id']) for c in pl[z])
    return '牆%d cd%s 手[%s] 場[%s] 墓[%s]'%(pl['wall_hp'],s.get('cooldown'),n('hand'),' '.join('%s%d/%d'%(N(c['card_id']),c['hp'],c['attack']) for c in pl['field']),n('grave'))
prev=None
for s in sn+[None]:
    if prev is not None and (s is None or s['turn_internal']!=prev['turn_internal']):
        print('R%.1f T%d 我'%((prev['turn_internal']+1)/2,prev['turn_internal']),fmt(prev['players']['down']),'\n      敵',fmt(prev['players']['up']))
    prev=s
print('win',sn[-1]['player_down_win'])
