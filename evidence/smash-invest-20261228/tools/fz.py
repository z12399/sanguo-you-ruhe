"""法正 4★／5★（藍瞳!）放進弱組：換一張各位置 → 兵法 → 新種子複驗。"""
from up import *
from nc import variants,weak
FZ={s:var(find('法正','藍瞳'),st=s) if s==5 else find('法正','藍瞳') for s in (4,5)}
ST=((8,5),(8,3),(8,4),(5,5),(5,3),(3,5),(3,3),(4,5),(11,3))
if __name__=='__main__':
    W=weak();print(W,flush=True);J=[];K=[]
    for g in W:
        for c in tops(g,2):
            for s,k in FZ.items():
                for q in variants(c[0],k): J.append((q,*c[1:],int(g),165));K.append((g,s))
    R=sim(J,30,1_000_000_000);T={}
    for k,j,r in zip(K,J,R): T.setdefault(k,[]).append((r,j[:3]))
    J=[];K=[]
    for k,v in T.items():
        v.sort(key=lambda a:-a[0])
        for _,c in v[:4]:
            for z in {c[1:],*ST}: J.append((c[0],*z,int(k[0]),165));K.append(k)
    print('兵法批',len(J),flush=True);R=sim(J,50,1_001_000_000);T={}
    for k,j,r in zip(K,J,R): T.setdefault(k,[]).append((r,j[:3]))
    J=[];K=[]
    for g in W:
        for c in tops(g,3): J+=[(*c,int(g),f) for f in FL];K+=[(g,0)]*2
        for s in (4,5):
            for _,c in sorted(T[(g,s)],key=lambda a:-a[0])[:3]: J+=[(*c,int(g),f) for f in FL];K+=[(g,s)]*2
    R=sim(J,250,1_002_000_000);o={}
    for i in range(0,len(J),2): o.setdefault(K[i],[]).append((R[i],R[i+1],J[i][:3]))
    json.dump({f'{g}|{s}':v for (g,s),v in o.items()},open('outputs/phone-native/inv/fz.json','w'))
    for g in W:
        b,x4,x5=[max(o[(g,s)],key=lambda a:a[0]+a[1]) for s in (0,4,5)]
        print(f'{g}｜現用 {b[0]:.0f}/{b[1]:.0f}｜4★ {x4[0]:.0f}/{x4[1]:.0f}｜5★ {x5[0]:.0f}/{x5[1]:.0f}｜',x5[2][1:],'、'.join(map(lab,x5[2][0])),flush=True)
