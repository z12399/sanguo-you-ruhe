from fr import *
import sys
fl=150;LVc={'童淵':80,'沙摩柯':77,'諸葛果':80};T=teams(fl);T.update({k:v for k,v in teams(140).items() if k in (111,201,202,303)})
for nm in sys.argv[1:]:
    x=own(nm,'貪狼!',None,LVc.get(nm,70));x[0]['stars']=5;U=[]
    for g,(t,s,w) in T.items():
        i=next(i for i,c in enumerate(t) if c[2]=='童淵');u=[x if k==i else c for k,c in enumerate(t) if k==i or c[2]!=nm]
        if cost(u)>166: u=u[:-1]
        U.append((u,s,w))
    GS=list(T);J=[(*u,g,fl) for g in GS for u in U];r=sim(J,8,5_000_000);n=len(U)
    P=[max(range(n),key=lambda a:r[q*n+a]) for q in range(len(GS))]
    v=sim([(*U[P[q]],g,fl) for q,g in enumerate(GS)],48,6_000_000)
    print(f'{nm} 5★ 每組敵陣挑最合適的隊友：平均 {sum(v)/len(v):.1f}',{g:round(y) for g,y in zip(GS,v)},flush=True)
