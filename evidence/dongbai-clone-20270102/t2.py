import sys
sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/ev0102')
from tr import *

T=sys.argv[1].split(',');sg=(sys.argv[2],int(sys.argv[3]))
H_,S_=tr('六',T,sg,int(sys.argv[4]),out=lambda *a:None)
nm=lambda c:tw(CBE[c['card_id']].get('Name') or '')[:3]
last={}
for h in H_: last[h['turn_internal']]=h
print('##',sys.argv[1:])
for q,h in sorted(last.items()):
    if q>20 and q%4 not in(0,1): continue
    p=h['players'];f=lambda c:f"{nm(c)}{c.get('hp',0)}/{c['attack']}"
    print(q/2,' '.join(map(f,p['down']['field'])),'城',p['down'].get('wall_hp'),'‖',' '.join(map(f,p['up']['field'])))
