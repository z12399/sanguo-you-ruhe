# 電腦端逐回合追蹤（滿血）；南華位置比較
import sys,os;sys.path[:0]=['src','tools/phone-native','evidence/zhengfeng-20261212']
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
from sanguo.native_replay import NativeReplayBattle
from sanguo._guild_boss import search as S
import export_zf as Z, ref_smash as F, json
LV=[y for y in json.load(open('evidence/zhengfeng-20261212/expedition-levels.json',encoding='utf-8')) if y['route']=='蜀国路线' and y['stage']==int('21')][0]
mk=lambda:NativeReplayBattle('E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so',Path('.').resolve(),manifest=Z.E.MANIFEST)
sp={'level_id':int(LV['level_id']),'enemy_wall':int(LV['wall']),'player_wall':45000}

for seed in range(71000,71005):
  b=mk();b.load_combat_config();sp={'level_id':int(LV['level_id']),'enemy_wall':int(LV['wall']),'player_wall':45000}
  _,_,pl,ex,m=Z.build(sp,'v',{'lineup':['card'+x for x in sys.argv[1].split(',')],'sid':11,'lvl':60,'gate':0},seed)
  q=b.parse_replay_json(pl,excluded_fields=ex,input_source=F.SOURCE);b.initialize_from_replay(q['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=F.SOURCE)
  sn=b.run(max_steps=20000)['snapshots'];ent={};joe=None;hand=None;prev=None;nm=S.card_name
  if seed==71000: print({k:v for k,v in (next((c for s in sn for c in s['players']['down']['hand']),{})).items() if not isinstance(v,(list,dict))})
  for s in sn:
    if joe is None and any(nm(c['card_id'])=='小乔' for c in s['players']['up']['field']):
      joe=s['turn_internal'];K=[k for k in prev['players']['down']['hand'][0] if any(w in k for w in('wait','pre','count'))] if prev['players']['down']['hand'] else []
      w=lambda s:[(nm(c['card_id']),*[c[k] for k in K]) for c in s['players']['down']['hand']];hand=(K,w(prev),w(s))
    for c in s['players']['down']['field']: ent.setdefault(nm(c['card_id']),s['turn_internal'])
    prev=s
  print(seed,'小喬上場T',joe,'備戰(前→後)',hand,'首次上場',ent,'win',sn[-1]['player_down_win'],flush=True)
