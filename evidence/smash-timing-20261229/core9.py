"""206、305、311 新隊裡的文鴦：拿掉、換成每張候選，80 場初篩→最好 4 個用新種子 500 場比。"""
import os;os.environ['MODE']='no'
from core2 import *
if __name__=='__main__':
    A={}
    for p in glob.glob(P+'core6-*.json'): A.update(json.load(open(p,encoding='utf-8')))
    J=[];L=[];GS=['206','305','311'];X_={}
    for g in GS:
        t,s,w=A[g]['隊'];t=tuple(t);i=[cid(k) for k in t].index(38);X_[g]=(t,s,w)
        J.append((t[:i]+t[i+1:],s,w,int(g),180));L.append((g,'空格'))
        for k in dict.fromkeys(POOL_+[f('文鴦','七殺') and var(W,ins=0),var(W,ins=2201)]):
            q=t[:i]+(k,)+t[i+1:]
            if ok(q): J.append((q,s,w,int(g),180));L.append((g,get(k)['tw']+'（'+get(k)['ins_tw']+'）'))
    R=sim(J,80,1_250_000_000)
    for g in GS:
        q=sorted(((r,i) for i,(l,r) in enumerate(zip(L,R)) if l[0]==g and '文鴦' not in l[1]),reverse=True)[:4]
        ex=[i for i,l in enumerate(L) if l[0]==g and ('文鴦' in l[1] or l[1]=='空格')];I=list(dict.fromkeys([i for _,i in q]+ex))
        V=sim([(*X_[g],int(g),180)]+[J[i] for i in I],500,1_251_000_000);print(g,'文鴦七殺!',V[0],'｜',[(L[i][1],v) for i,v in zip(I,V[1:])],flush=True)
    print('對照完成')
