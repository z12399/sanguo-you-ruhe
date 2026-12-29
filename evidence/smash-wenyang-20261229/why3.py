"""三張同隊：文鴦放進現用隊（換掉于吉、董襲以外的一張，或換掉董襲），各位置×七殺!/神速。初篩→全新種子複驗"""
import sys,json;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/six6d.json',encoding='utf-8'))['基準'];a,b=int(sys.argv[1]),int(sys.argv[2])
    D,W=find('董襲','神速'),find('文鴦','七殺');WS=var(W,ins=2201)
    GS=[g for g,v in Z.items() if {'于吉','董襲'}<={G.NAME[cid(k)] for k in v['j'][0]}][a:b]
    J=[];L=[]
    for g in GS:
        t,s,w=Z[g]['j'][:3]
        for x in t:
            if G.NAME[cid(x)]=='于吉': continue
            r=[k for k in t if k!=x]
            for p in range(len(r)+1):
                u=r[:p]+[W]+r[p:]
                if cost(u)<=166: J.append((u,s,w,int(g),180));L.append((g,'換'+G.NAME[cid(x)],p))
    print(len(J),'配置',GS,flush=True);R=sim(J,24,773000+a);best=[]
    for g in GS:
        q=sorted(((r,i) for i,(l,r) in enumerate(zip(L,R)) if l[0]==g),reverse=True);seen={}
        for r,i in q:
            k='換董襲' if L[i][1]=='換董襲' else '三張同隊'
            if len(seen.setdefault(k,[]))<4: seen[k].append(i)
        best.append((g,seen))
    K=[(g,k,i) for g,s in best for k,v in s.items() for i in v]
    V=sim([J[i] for *_,i in K]+[(Z[g]['j'][0],Z[g]['j'][1],Z[g]['j'][2],int(g),180) for g in GS],200,881000+a);base=dict(zip(GS,V[len(K):]));O={}
    for (g,k,i),v in zip(K,V):
        if v>O.get((g,k),(-1,))[0]: O[g,k]=(v,L[i][1],L[i][2]+1)
    for g in GS: print(g,'現用',base[g],'| 三張同隊最好',O.get((g,'三張同隊')),'| 換董襲最好',O.get((g,'換董襲')),flush=True)
    json.dump([(g,base[g],O.get((g,'三張同隊')),O.get((g,'換董襲'))) for g in GS],open(f'outputs/phone-native/inv/why3-{a}.json','w',encoding='utf-8'),ensure_ascii=False)
