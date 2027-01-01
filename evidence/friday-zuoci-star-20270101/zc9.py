"""trc.py 場景 sw檔 名次 種子…：電腦端逐回合追蹤（同一支遊戲程式庫）"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
sys.path.append('E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages')
from pathlib import Path
_s=open('E:/sanguo-you-ruhe/outputs/claude-hh-alt/trb.py',encoding='utf8').read().split("if __name__=='__main__':")[0]
exec(_s[_s.index('import random,hashlib'):])
t=ARG[0];w=json.load(open(OUTD+f'sw-{ARG[1]}.json',encoding='utf8'))[int(ARG[2])];a=[x[0] for x in w['team']]
import copy
_c=copy.copy(k(197));_c.update(stars=5,level=int(ARG.pop()),hp=0.,attack=0.);cards[95000002]=dict(cards[197],card=_c);a=[95000002 if i==197 else i for i in a]
if __name__=='__main__':
  print(' '.join(full(i) for i in a),w['sid'],w['gate'])
  for sd in map(int,ARG[3:]):
    sn,raw=trace(t,a,sd,w['sid'],w['gate']);last={}
    for x in sn: last[x['turn_internal']]=x
    f=lambda c:f"{t2s(nmi2(c['card_id']))}{c['hp']/1e4:.2f}/{c['attack']}"
    nmi2=lambda i:CB[i].get('Name') if i in CB else str(i)
    print('--種子',sd)
    for q,x in sorted(last.items()):
        p=x['players'];print(q/2,'我',' '.join(map(f,p['down']['field'])),'墓',len(p['down']['grave']),'城',p['down'].get('wall_hp'),'‖',' '.join(map(f,p['up']['field'])),flush=True)
