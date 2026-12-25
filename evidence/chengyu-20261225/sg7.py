"""闖天關有反應的擺法：程昱 1／3／5★70 神速，第 149／200 關，300 場新種子，含「直接拿掉」對照。"""
from hh import *
PL=[('207','鞠義',7),('114','龐德',3),('113','左慈',5),('300','龐德',4),('306','鞠義',7),('307','徐庶',4),('206','文鴦',7),('302','董襲',5)]
if __name__=='__main__':
    T=teams();K={f'{s}★':mk('程昱',s,70,'神速') for s in (1,3,5)};J=[];L=[]
    for g,x,p in PL:
        t,sid,w=T[g];r=[c for c in t if M.CARDS[c]['tw']!=x];assert len(r)==len(t)-1,(g,x)
        for n,q in [('原隊',t),('拿掉',r)]+[(n,r[:p-1]+[k]+r[p-1:]) for n,k in K.items()]:
            if not ok(q): print('統率超過',g,x,n);continue
            for f in (149,200): J.append((q,sid,w,int(g),f));L.append((g,x,p,n))
    R=batch(J,300,2_100_000_000,'hh-sg7');o={}
    for l,r in zip(L,R): o.setdefault(l[:3],{}).setdefault(l[3],[]).append(round(r))
    for (g,x,p),m in o.items(): print(g,f'換{x}→{p}｜','｜'.join(f'{a} '+'／'.join(map(str,r)) for a,r in m.items()),flush=True)
