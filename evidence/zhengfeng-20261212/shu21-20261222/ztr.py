# 電腦端逐回合追蹤（滿血）；南華位置比較
import sys,os;sys.path[:0]=['src','tools/phone-native','evidence/zhengfeng-20261212']
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
from sanguo.native_replay import NativeReplayBattle
from sanguo._guild_boss import search as S
import export_zf as Z, ref_smash as F, json
LV=[y for y in json.load(open('evidence/zhengfeng-20261212/expedition-levels.json',encoding='utf-8')) if y['route']=='蜀国路线' and y['stage']==int(sys.argv[1])][0]
b=NativeReplayBattle('E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so',Path('.').resolve(),manifest=Z.E.MANIFEST);b.load_combat_config()
sp={'level_id':int(LV['level_id']),'enemy_wall':int(LV['wall']),'player_wall':45000}
_,_,pl,ex,m=Z.build(sp,'v',{'lineup':['card'+x for x in sys.argv[3].split(',')],'sid':11,'lvl':60,'gate':0},int(sys.argv[2]))
q=b.parse_replay_json(pl,excluded_fields=ex,input_source=F.SOURCE);b.initialize_from_replay(q['id'],route='smash_start',max_turns=80,boss_initialization=None,input_source=F.SOURCE)
sn=b.run(max_steps=20000)['snapshots'];lt=None
f=lambda c:'%s(%d/%d)'%(S.card_name(c['card_id']),c.get('hp',-1),c.get('attack',-1))
def show(s):
  o=[]
  for side in('down','up'):
    p=s['players'][side];o.append(f"{side}牆{p['wall_hp']} 場[{' '.join(map(f,p['field']))}] 備[{' '.join(S.card_name(c['card_id']) for c in p['hand'])}] 墓[{' '.join(S.card_name(c['card_id']) for c in p['grave'])}]")
  print('T%d'%s['turn_internal'],' || '.join(o))
for i,s in enumerate(sn):
  if i+1==len(sn) or sn[i+1]['turn_internal']!=s['turn_internal']: show(s)
print('win',sn[-1]['player_down_win'])
