"""m2.py 種子…：週二早新隊 復生31 逐步追蹤（第29回合起，盤面有變就印）"""
_src=open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];w=json")[0];exec(_src)
b,_,_,_=current('1001');nn=lambda i:opencc.OpenCC('s2t').convert(CB[i].get('Name')) if i in CB else str(i)
print(' '.join(full(i) for i in b))
for sd in map(int,ARG[1:]):
    sn,_=trace('1001',b,sd,8,int(ARG[0]));p0=None
    if sd==int(ARG[1]): print(list(sn[-1]['players']['down']),list(sn[-1]['players']['down']['field'][0]),len(sn))
    print('-- 種子',sd)
    for x in sn:
        u=x['turn_internal']/2
        if u<29: continue
        P=x['players']['down'];z=lambda q:' '.join(f"{nn(c['card_id'])}{c['hp']/1e4:.1f}萬/{c['attack']}" for c in P.get(q,[]))
        w_=lambda q:' '.join(f"{nn(c['card_id'])}w{c.get('remaining_wait',c.get('wait','?'))}" for c in P.get(q,[]))
        l=f"場[{z('field')}] 手[{w_('hand') or w_('prepare')}] 墓[{w_('grave')}] 城{P.get('wall_hp')} 王{x['players']['up']['field'][0]['hp']/1e4 if x['players']['up']['field'] else 0:.0f}萬"
        if (u,l)!=p0: print(u,l,flush=True)
        p0=(u,l)
