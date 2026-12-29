"""三張同隊接近現用的幾組：兵法×首放重選，再用全新種子比現用隊"""
import sys,json;sys.path.insert(0,'outputs/phone-native/inv')
from eng import *
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/six6d.json',encoding='utf-8'))['基準'];W=find('文鴦','七殺');g=sys.argv[1:]
    P={'303':('王越',7),'306':('王越',8),'307':('董襲',6),'309':('徐庶',8),'314':('左慈',6),'317':('徐庶',8)}
    J=[];L=[]
    for q in g:
        t,s,w=Z[q]['j'][:3];n,p=P[q];r=[k for k in t if G.NAME[cid(k)]!=n];u=r[:p-1]+[W]+r[p-1:]
        for sid in sorted({int(x) for x in G.STRATEGY if str(x).isdigit()} if not isinstance(G.STRATEGY,(int,str)) else {s}):
            for gate in (3,4,5,6): J.append((u,sid,gate,int(q),180));L.append((q,sid,gate))
    R=sim(J,40,774000+int(g[0]));K=[]
    for q in g: K+=[i for r,i in sorted(((r,i) for i,(l,r) in enumerate(zip(L,R)) if l[0]==q),reverse=True)[:3]]
    V=sim([J[i] for i in K]+[(*Z[q]['j'][:3],int(q),180) for q in g],500,882000+int(g[0]))
    for i,v in zip(K,V): print(L[i],'三張/換董襲版',v,[lab(k) for k in J[i][0]])
    for q,v in zip(g,V[len(K):]): print(q,'現用',v)
