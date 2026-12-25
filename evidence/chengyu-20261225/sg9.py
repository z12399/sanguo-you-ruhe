"""拆光環：同位置同等級只換星級。參數：場數 場景:被換卡|加入:位置:等級 …"""
import sys;_n=int(sys.argv[1]);_sp=sys.argv[2:];NORUN=1
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/sg8.py',encoding='utf8').read())
for sp in _sp:
    zt,zq,zp,zl=sp.split(':');zp=int(zp);zl=int(zl);t=zt;b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b)
    q=None if zq=='加入' else [t2s(nmi(i)) for i in b].index(t2s(zq));r=b[:] if q is None else b[:q]+b[q+1:]
    A=[b,r];L=['原隊','不放']
    for s in (1,3,5): A.append(r[:zp-1]+[cyl(0,s,zl)]+r[zp-1:]);L.append(f'{s}★')
    R=go(f'g9{t}{zq}{zp}{zl}',t,A,_n,131_000_000);m=[statistics.mean(v) for _,v,_ in R]
    print('##',sp,_n,'｜'.join(f'{n} {x/1e4:.0f}（{100*(x/m[0]-1):+.0f}%±{196*statistics.stdev(v)/len(v)**.5/m[0]:.0f}）' for n,x,(_,v,_) in zip(L,m,R)),flush=True)
