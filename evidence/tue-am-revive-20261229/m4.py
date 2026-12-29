"""m4.py 隊(new/old) 兵法 起始 種子起 數：吞噬與復生後上場摘要"""
_src=open('E:/sanguo-you-ruhe/outputs/bw28/m2.py',encoding='utf8').read().split("print(' '.join(full(i) for i in b))")[0];exec(_src)
if ARG[0]=='old': b=[next(i for i in POOL if t2s(nmi(i))=='曹仁'),b[1],b[2],next(i for i in POOL if t2s(nmi(i))=='南华' and full(i).endswith('推拿5')),b[5],b[6],b[4]]
if ARG[0]=='best': b=[b[0],b[1],b[2],next(i for i in POOL if t2s(nmi(i))=='南华' and full(i).endswith('推拿5'))]+b[4:]
print(' '.join(full(i) for i in b),ARG)
for sd in range(int(ARG[3]),int(ARG[3])+int(ARG[4])):
    sn,_=trace('1001',b,sd,int(ARG[1]),int(ARG[2]));ev=[];pf=None;ph=0;bh={}
    for x in sn:
        u=x['turn_internal']/2;F=x['players']['down']['field'];A={nn(c['card_id']):(c['hp'],c['attack']) for c in F}
        if x['players']['up']['field']: bh[u]=x['players']['up']['field'][0]['hp']
        if pf is not None and u>=29:
            for q in A.keys()-pf.keys(): ev.append(f'{u}+{q}')
            for q in pf.keys()-A.keys(): ev.append(f"{u}{'吞' if A.get('宋朝',(0,))[0]>pf.get('宋朝',(9e9,))[0] else '亡'}{q}({pf[q][1]})")
        pf=A
    e=x['turn_internal']/2;h=lambda r:next((bh[u] for u in sorted(bh,reverse=True) if u<=r),0)
    print(sd,' '.join(ev),f'｜30.5前{(5e8-h(30.5))/1e4:.0f} 之後{(h(30.5)-h(99))/1e4:.0f} 結束{e} 城{x["players"]["down"]["wall_hp"]}',flush=True)
