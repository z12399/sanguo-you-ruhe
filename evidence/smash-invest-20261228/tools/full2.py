"""現況／練滿 在第130～800關同場次比較，並換算多爬幾關（6次與25次重置）。"""
from full import *
from sev import S7
import random
F2=(130,170,250,400,800)
def fl(c): return tuple(var(k,**{**json.loads(mx(k).split('|',1)[1]),**({'ins':S7['合道']} if get(k)['tw']=='鞠義' else {})}) for k in c)
def climb2(p,start,loss,n=3000):
    r=random.Random(5);G_=list(p);o=[]
    def at(g,f):
        c=sorted(p[g].items());f=max(f,c[0][0])
        for (a,x),(b,y) in zip(c,c[1:]):
            if f<=b: return x+(y-x)*(f-a)/(b-a)
        return c[-1][1]
    for _ in range(n):
        f=start;l=0
        while l<loss and f<800:
            q=at(r.choice(G_),f)/100
            while l<loss:
                if r.random()<q: f+=1;break
                l+=1
        o.append(f-1)
    o.sort();return round(sum(o)/n),o[n//10],o[9*n//10]
if __name__=='__main__':
    J=[];K=[]
    for g in GR:
        for c in tops(g,2):
            for z,q,w in (('現況',c[0],45000),('練滿',fl(c[0]),72000)):
                if ok(q,175): J+=[(q,c[1],c[2],int(g),f,w,60) for f in F2];K+=[(z,g,f) for f in F2]
    R=sim(J,40,1_310_000_000,175);d={}
    for (z,g,f),r in zip(K,R): d.setdefault(z,{}).setdefault(g,{});d[z][g][f]=max(d[z][g].get(f,0),r)
    for z,p in d.items():
        print(z,[(f,round(sum(v[f] for v in p.values())/len(p),1)) for f in F2],'從127起輸7次停',climb2(p,127,7),'｜每週從上週八成起、爬到穩定',end=' ',flush=True)
        s=127
        for _ in range(12): s=int(climb2(p,max(1,s),7,600)[0]*.8)
        print(climb2(p,s,7),'；25次重置',end=' ');s=127
        for _ in range(12): s=int(climb2(p,max(1,s),26,600)[0]*.8)
        print(climb2(p,s,26),flush=True)
