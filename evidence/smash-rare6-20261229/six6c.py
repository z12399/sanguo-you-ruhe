"""每種六階取最好的去處（隊內3、隊外2）加場複驗；基準＝該組前兩隊各240場取高者。"""
from six6 import *
def base():
    if 'base' not in D:
        J=[(*c,int(g),FX) for g in WG for c in tops(g,2)];R=sim(J,240,2_130_000_000);b={}
        for j,r in zip(J,R): b[str(j[3])]=max(b.get(str(j[3]),0),r)
        D['base']=b;save()
    return D['base']
def rank(tag,B_,m=1,kk=0):
    s={}
    for g in WG:
        for p,v in D.get(f'{tag}{g}',{'v':{}})['v'].items(): s.setdefault(p,{})[g]=sum(x[0] for x in v[:m])/len(v[:m])-B_[g]-kk
    return sorted(((sum(max(0,x) for x in v.values())/26,p,v) for p,v in s.items()),key=lambda a:-a[0])
if __name__=='__main__':
    B_=base();print({g:round(x) for g,x in B_.items()},flush=True);L={}
    for tag,n in (('a',3),('b',2)):
        c={}
        for a,p,v in rank(tag,B_,1,5):
            z=json.loads(p)[1]
            if c.get(z,0)<n: c[z]=c.get(z,0)+1;L[p]=1
    print('複驗',len(L),'對',flush=True)
    for g in WG:
        T=[]
        for p in L:
            k,z=json.loads(p)
            for tag in 'ab':
                for r,q,s,w in D.get(f'{tag}{g}',{'v':{}})['v'].get(p,[])[:2]: T.append(((k,z),tuple(q),s,w))
        go('c',g,T,90,2_140_000_000)
    o=rank('c',B_);seen={}
    for a,p,v in o:
        k,z=json.loads(p);seen.setdefault(z,[]).append(1)
        if len(seen[z])<=2: print(f'{z}｜{lab(k)} {a:+.2f}｜',' '.join(f'{g}{x:+.0f}' for g,x in sorted(v.items(),key=lambda y:-y[1])[:7]),flush=True)
