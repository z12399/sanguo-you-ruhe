from fr import *
import sys
fl=int(sys.argv[1]);n=int(sys.argv[2])
T=teams(fl);print(fl,'關 隊數',len(T))
CAND=[('童淵',80),('沙摩柯',77),('呂布',70),('曹操',70),('諸葛果',80),('關羽',70),('關索',70),('張郃',70),('辛憲英',70),('董白',70),('趙雲',70),('陳到',70),('張飛',70),('馬超',70),('王平',70),('許褚',70)]
J=[];K=[]
for nm,lv in CAND:
    x=own(nm,'貪狼!',None,lv)
    if not x: print('衝突',nm);continue
    for g,(t,s,a) in T.items():
        i=next(i for i,c in enumerate(t) if c[2]=='童淵');u=[x if k==i else c for k,c in enumerate(t)]
        if len({c[0]['id'] for c in u})<len(u) or cost(u)>166: continue
        J.append((u,s,a,g,fl));K.append((nm,g))
r=dict(zip(K,sim(J,n,3_000_000+fl)));b={g:r['童淵',g] for g in T}
print('童淵平均',round(sum(b.values())/len(b),1))
for nm,_ in CAND[1:]:
    d={g:r[nm,g]-b[g] for g in T if (nm,g) in r}
    if d: print(f"{nm} 比了{len(d)}組 平均差 {sum(d.values())/len(d):+.1f}  贏過的：",{g:round(v) for g,v in sorted(d.items(),key=lambda z:-z[1])[:4]})
