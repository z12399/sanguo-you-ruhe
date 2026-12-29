"""g5.py 變體 兵法 回合清單 種子：李儒假死5，精確回合"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/trc.py',encoding='utf8').read().split("t=ARG[0];w=json")[0])
b,_,_,_=current('1011');b[0]=hyp(b[0],insid[norm('假死5')]) if ARG[0]!='orig' else b[0]
_c=case;TS=[2*int(x)-1 for x in ARG[2].split(',')];RU=int(ARG[4]) if len(ARG)>4 else 0
def case(t,a,seed,sid=None,gate=None):
    raw,z=_c(t,a,seed,sid,gate);raw['turnofstrategy']=TS
    if RU: raw['playerinfodown']['card'][0]['rune']=RU
    return raw,z
nn=lambda i:opencc.OpenCC('s2t').convert(CB[i].get('Name')) if i in CB else str(i)
sn,raw=trace('1011',b,int(ARG[3]),int(ARG[1]),3);last={}
for s in sn:
    last[s['turn_internal']]=s;U=s['players']['up']['field']
    for z in U:
        if z['card_id']==596: hp=z['hp']
bh={q:next((z['hp'] for z in s['players']['up']['field'] if z['card_id']==596),None) for q,s in last.items()}
print(ARG,f'淨扣 {(5e8-hp)/1e4:.1f}萬 結束 {sn[-1]["turn_internal"]/2}')
for q in list(range(8,61,8))+list(range(60,82)):
    if q in last: P=last[q]['players'];print('  ',q/2,f"累計{(5e8-(bh[q] or hp))/1e4:.0f}萬",' '.join(f"{nn(c['card_id'])}{c['hp']}/{c['attack']}" for c in P['down']['field']),'城',P['down']['wall_hp'],f"王異{[z['hp'] for z in P['up']['field'] if z['card_id']==616]}")
