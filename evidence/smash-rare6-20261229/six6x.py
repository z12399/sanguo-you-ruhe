from six6 import *
import statistics as st
E={};
for g in WG:
    d=D[f'a{g}'];T=tops(g,2);c={}
    for p,v in d['v'].items():
        k,z=json.loads(p)
        for r,q,s,w in v:
            i=0 if [a.split('|')[0] for a in q]==list(T[0][0]) and (s,w)==T[0][1:] else 1
            c.setdefault((k,i),{})[z]=r
    for (k,i),v in c.items(): E.setdefault(k,[]).append((g,i,v,d['b'] if i==0 else None))
for k,L in sorted(E.items(),key=lambda a:-len(a[1])):
    X=[(st.mean(v.values())-b) for g,i,v,b in L if b is not None]
    z={}
    for g,i,v,b in L:
        m=st.mean(v.values())
        for n,r in v.items(): z.setdefault(n,[]).append(r-m)
    o=sorted(((sum(x)/len(L),n) for n,x in z.items() if len(x)>=len(L)*.6),reverse=True)
    print(f'{lab(k)}｜{len(L)}隊｜六階平均 對 原銘文 {st.mean(X) if X else 0:+.1f}｜同位最好',' '.join(f'{n}{a:+.1f}' for a,n in o[:5]),'最差',' '.join(f'{n}{a:+.1f}' for a,n in o[-2:]))
