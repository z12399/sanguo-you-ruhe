"""純元寶拿得到的卡（寶庫卡魂）練到5★70：放進現用隊任一格。初篩弱組20場→每卡每組最好的，用新種子和原隊各120場比。"""
from ladder2 import *
from deep import NM
NN_='南華 法正 程昱 諸葛果 辛憲英 司馬徽 朱然 王平 諸葛恪'.split()
if __name__=='__main__':
    from nc import can
    Z=json.load(open('outputs/phone-native/inv/ladder.json',encoding='utf-8'))['基準'];W=[g for g in GR if Z[g]['v']['180']<88];print(len(W),'組',W,[n for n in NN_ if n not in NM],flush=True)
    J=[];K=[]
    for n in NN_:
        if n not in NM: continue
        i,s=NM[n];I=[z for z in (2201,2200,2164) if can(i,s,z)][:2]
        for g in W:
            t,sid,w=topn('基準',g,1)[0]
            for z in I:
                c=new(i,z,70,s)
                for p in range(len(t)):
                    q=[k for a,k in enumerate(t) if a!=p and cid(k)!=i];q.insert(min(p,len(q)),c);q=tuple(q)
                    if ok(q): J.append((q,sid,w,int(g),180,45000,60));K.append((n,g))
    print(len(J),'格',flush=True);R=sim(J,16,1_850_000_000);B={}
    for k,j,r in zip(K,J,R):
        if k not in B or r>B[k][1]: B[k]=(j,r)
    ks=list(B);bs=[(*topn('基準',g,1)[0],int(g),180,45000,60) for g in W]
    R=sim([B[k][0] for k in ks]+bs,120,1_851_000_000);b=dict(zip(W,R[len(ks):]));v=dict(zip(ks,R))
    for n in NN_:
        d=sorted(((v[n,g]-b[g],g) for g in W if (n,g) in v),reverse=True)
        print(n,'26組平均最多',f'{sum(max(0,x) for x,_ in d)/26:+.1f}',[(g,round(x)) for x,g in d[:4]],flush=True)
