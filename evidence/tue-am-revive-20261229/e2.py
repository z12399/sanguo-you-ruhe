"""e2.py 兵法 起始 種子：晚場每半回合末盤面（第27回合起）"""
_src=open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];w=json")[0];exec(_src)
b,_,_,_=current('1011');nn=lambda i:opencc.OpenCC('s2t').convert(CB[i].get('Name')) if i in CB else str(i)
sn,_=trace('1011',b,int(ARG[2]),int(ARG[0]),int(ARG[1]));p=None;ev=[];last={}
for x in sn:
    u=x['turn_internal']/2;last[u]=x;F=[nn(c['card_id']) for c in x['players']['down']['field']]
    if p is not None and u>=5:
        for q in set(F)-set(p): ev.append(f'{u}+{q}')
        for q in set(p)-set(F): ev.append(f'{u}-{q}')
    p=F
print(ARG,' '.join(ev))
f=lambda c:f"{nn(c['card_id'])}{c['hp']/1e4:.1f}/{c['attack']}"
for u,x in sorted(last.items()):
    if u>=27 or u in(8,12,16,20,24): P=x['players'];print(u,' '.join(map(f,P['down']['field'])),'手',' '.join(nn(c['card_id']) for c in P['down']['hand']),'城',P['down']['wall_hp'],'‖',' '.join(map(f,P['up']['field'])))
