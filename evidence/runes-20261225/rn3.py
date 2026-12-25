"""免費對照：把銘文換成同機制的可洗銘文。用法 rn3.py 場數 場景:卡=銘文ID …"""
import sys;_a=sys.argv[1:];NORUN=1
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/rn.py',encoding='utf8').read().replace("_ar=sys.argv[1:];sys.argv","_ar=[];sys.argv"))
n=int(_a[0]);J={}
for s in _a[1:]: t,x=s.split(':');J.setdefault(t,[]).append(x)
for t,X in J.items():
    b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];nmz=[t2s(nmi(i)) for i in b]
    for x in X: c,v=x.split('=');q=nmz.index(t2s(c));a=b[:];a[q]=hyp(b[q],int(v),None);A.append(a)
    R=go('rw'+t,t,A,n,150_000_000);B=R[0][1];m0=statistics.mean(B)
    print('##',t,n,f'原隊 {m0/1e4:.1f}萬｜'+'｜'.join(f'{x} {100*(statistics.mean(v)/m0-1):+.0f}±{196*statistics.stdev([p-q for p,q in zip(v,B)])/n**.5/m0:.0f}%' for x,(_,v,_) in zip(X,R[1:])),flush=True)
