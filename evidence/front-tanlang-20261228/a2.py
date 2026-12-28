from fr import *
import sys
fl=150;n=16;A=sys.argv[1];seed=int(sys.argv[2])
T=teams(fl);LVc={'童淵':80,'沙摩柯':77,'諸葛果':80}
B=['童淵','沙摩柯','呂布','諸葛果','董白','趙雲','關羽','曹操','王平','許褚','張飛']
a=own(A,'貪狼!',None,LVc.get(A,70));pd=own('龐德','幻化!',1,80);J=[];K=[]
for g,(t,s,w) in T.items(): J.append((t,s,w,g,fl));K.append(('現用',g))
for nm in B:
    if nm==A: continue
    x=own(nm,'貪狼!',None,LVc.get(nm,70))
    for g,(t,s,w) in T.items():
        rest=[c for c in t if c[2] not in ('童淵','呂布','龐德',A,nm)];u=[a,pd,x]+rest[:5]
        while cost(u)>166: u.pop()
        J.append((u,s,w,g,fl));K.append((nm,g))
r=dict(zip(K,sim(J,n,seed)));m=lambda k:sum(r[k,g] for g in T)/len(T)
print(f"第一格飼料 {A}：現用隊 {m('現用'):.1f}")
for nm in sorted({k for k,_ in K}-{'現用'},key=lambda k:-m(k)):
    d={g:r[nm,g]-r['現用',g] for g in T};print(f"  鏈吞主將 {nm} {m(nm):.1f}",{g:round(v) for g,v in sorted(d.items(),key=lambda z:-z[1])[:4]})
