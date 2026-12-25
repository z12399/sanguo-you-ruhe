"""只看實際會出現的層段（第 80～149 關）：程昱 1★70 最有機會的五個擺法，第 100／120／149 關，300 場新種子。"""
from hh import *
PL=[('114','龐德',3),('207','曹仁',6),('207','鞠義',7),('200','徐庶',5),('306','鞠義',7),('115','童淵',5)]
FL=(100,120,149)
if __name__=='__main__':
    T=teams();K={'程昱神速':mk('程昱',1,70,'神速'),'程昱無':mk('程昱',1,70,'無'),'法正4★藍瞳':mk('法正',4,70,'藍瞳'),'法正5★藍瞳':mk('法正',5,70,'藍瞳')};J=[];L=[]
    for g,x,p in PL:
        t,sid,w=T[g];r=[c for c in t if M.CARDS[c]['tw']!=x];assert len(r)==len(t)-1
        for n,q in [('原隊',t),('拿掉',r)]+[(n,r[:p-1]+[k]+r[p-1:]) for n,k in K.items()]:
            for f in FL:
                if ok(q): J.append((q,sid,w,int(g),f));L.append((g,x,p,n))
    R=batch(J,300,2_000_000_000,'hh-cy5');o={}
    for l,r in zip(L,R): o.setdefault(l[:3],{}).setdefault(l[3],[]).append(round(r))
    for (g,x,p),m in o.items(): print(g,f'換{x}→{p}｜','｜'.join(f'{a} '+'／'.join(map(str,r)) for a,r in m.items()),flush=True)
    json.dump([[*l,j[4],r] for l,j,r in zip(L,J,R)],open('cy5.json','w'),ensure_ascii=False)
