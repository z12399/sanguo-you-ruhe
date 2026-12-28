"""短線：王平（補刀／麒麟!／豪氣）換進闖天關第165關弱組現用隊的每一格。"""
import sys;sys.path.insert(0,'outputs/phone-native/inv')
from hcs import WG
from up import *
k0=find('王平','補刀');V={'補刀':k0,'麒麟!':var(k0,ins=2255),'豪氣':var(k0,ins=2200)}
if __name__=='__main__':
    J=[];K=[]
    for g in WG:
        c=tops(g,1)[0];J.append((*c,int(g),165));K.append((g,'現用',0))
        for z,k in V.items():
            for i in range(len(c[0])):
                if k0 in c[0]: continue
                q=c[0][:i]+(k,)+c[0][i+1:]
                if ok(q): J.append((q,*c[1:],int(g),165));K.append((g,z,i+1))
    R=sim(J,40,1_200_000_000);d={}
    for (g,z,i),r in zip(K,R): d.setdefault(g,{}).setdefault(z,[]).append((r,i))
    for g,v in d.items(): print(g,' '.join(f'{z} {max(x)[0]:.0f}（第{max(x)[1]}格）' for z,x in v.items()))
    for z in ('現用',*V): print(z,round(sum(max(v[z])[0] for v in d.values() if z in v)/len(d),1))
    a={}
    for v in d.values():
        for z in V:
            for r,i in v.get(z,[]): a.setdefault((z,i),[]).append(r)
    for z in V: print(z,'各格平均',[round(sum(a[z,i])/len(a[z,i])) for i in range(1,9) if (z,i) in a])
