"""複驗：指定卡＋符文，新種子。用法 rn2.py 場數 場景:卡=符文[+卡=符文] …；同一場景的放一起跑"""
import sys;_a=sys.argv[1:];NORUN=1
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/rn.py',encoding='utf8').read().replace("_ar=sys.argv[1:];sys.argv","_ar=[];sys.argv"))
R2={v:r for r,v in TW.items()};n=int(_a[0]);J={}
for s in _a[1:]: t,x=s.split(':');J.setdefault(t,[]).append(x)
for t,X in J.items():
    b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);A=[b];nmz=[t2s(nmi(i)) for i in b]
    for x in X:
        a=b[:]
        for y in x.split('+'): c,r=y.split('=');q=nmz.index(t2s(c));assert full(b[q]) and fits(b[q],R2[r]),y;a[q]=withrune(b[q],R2[r])
        A.append(a)
    R=go('rv'+t+str(abs(hash(tuple(X)))%9999),t,A,n,150_000_000);B=R[0][1];m0=statistics.mean(B);O=[]
    for x,(_,v,_) in zip(X,R[1:]): O.append((x,statistics.mean(v),196*statistics.stdev([p-q for p,q in zip(v,B)])/n**.5/m0))
    json.dump([m0,O],open(f'E:/sanguo-you-ruhe/outputs/claude-hh1224/rune/v{t}.json','w',encoding='utf8'),ensure_ascii=False)
    print('##',t,n,f'原隊 {m0/1e4:.1f}萬｜'+'｜'.join(f'{x} {m/1e4:.0f}萬 {100*(m/m0-1):+.0f}±{e:.0f}%' for x,m,e in O),flush=True)
