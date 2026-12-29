"""e6.py 場景 回合清單(逗號) 種子…：電腦端精確指定手操復生回合（週二早南華推拿版）"""
_src=open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];w=json")[0];exec(_src)
b,_,_,_=current('1001');nh2=next(i for i in POOL if t2s(nmi(i))=='南华' and full(i).endswith('推拿5'));b[3]=nh2
_c=case;TS=[2*int(x)-1 for x in ARG[0].split(',')]
def case(t,a,seed,sid=None,gate=None):
    raw,z=_c(t,a,seed,sid,gate);raw['turnofstrategy']=TS;return raw,z
nn=lambda i:opencc.OpenCC('s2t').convert(CB[i].get('Name')) if i in CB else str(i)
for sd in map(int,ARG[1:]):
    sn,_=trace('1001',b,sd,8,3);p=None;ev=[];pg=None
    for x in sn:
        r=-(-x['turn_internal']//2) if 0 else int((x['turn_internal']+1)//2);F=[nn(c['card_id']) for c in x['players']['down']['field']]
        if p is not None and r>=3:
            for q in set(F)-set(p): ev.append(f'{r}+{q}')
            for q in set(p)-set(F): ev.append(f'{r}-{q}')
        p=F
        if x['players']['up']['field']: boss=x['players']['up']['field'][0]['hp']
    print(TS,sd,f'淨扣 {(5e8-boss)/1e4:.1f}萬 結束{sn[-1]["turn_internal"]/2}',' '.join(ev),flush=True)
