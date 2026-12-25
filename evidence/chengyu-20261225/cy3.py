"""法正 4★ 對 5★（都帶現有的藍瞳!）：各組最好的擺法，300 場新種子，含原隊與拿掉該卡。"""
from hh import *
PL=[('108','徐庶',5),('109','文鴦',7),('110','甄姬',7),('111','文鴦',7),('113','于吉',7),('114','文鴦',6),('115','童淵',5),('202','鞠義',8),('207','鞠義',7),('300','左慈',8),('305','沙摩柯',7),('306','鞠義',7),('307','鮑三娘',7)]
if __name__=='__main__':
    T=teams();F=json.load(open('floors.json'));K={'4★':mk('法正',4,70,'藍瞳'),'5★':mk('法正',5,70,'藍瞳'),'程昱':mk('程昱',1,70,'無')};J=[];L=[]
    for g,x,p in PL:
        t,sid,w=T[g];r=[c for c in t if M.CARDS[c]['tw']!=x];assert len(r)==len(t)-1,(g,x,nm(t))
        for n,q in [('原隊',t),('拿掉',r)]+[(n,r[:p-1]+[k]+r[p-1:]) for n,k in K.items()]:
            if ok(q): J.append((q,sid,w,int(g),F[g]));L.append((g,x,p,n))
    R=batch(J,300,1_800_000_000,'hh-cy3');o={}
    for l,r in zip(L,R): o.setdefault(l[:3],{})[l[3]]=r
    for (g,x,p),m in o.items(): print(g,f'第{F[g]}關 換{x}→{p}｜',' '.join(f'{a} {r:.0f}' for a,r in m.items()),flush=True)
    for a in ('原隊','4★','5★','程昱'): v=[m[a] for m in o.values() if a in m];print(a,'平均 %.1f'%(sum(v)/len(v)),len(v))
    json.dump([[*l,r] for l,r in zip(L,R)],open('cy3.json','w'),ensure_ascii=False)
