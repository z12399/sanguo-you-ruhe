"""程昱 1★70 對照複驗：初篩不輸現用隊的擺法，加上「拿掉該卡」與同位置放法正。200 場新種子。"""
from hh import *
PL=[('108','徐庶',5),('109','文鴦',6),('109','徐庶',7),('111','文鴦',7),('114','龐德',3),('115','童淵',7),('202','鞠義',8),('206','文鴦',7),('304','于吉',8),('306','鞠義',7),('307','鮑三娘',7),('300','龐德',4)]
IN=['無','假死5','冥陣','淨化5','神速','豪氣','多重5']
if __name__=='__main__':
    T=teams();F=json.load(open('floors.json'));K={}
    for i in IN:
        try: K['程昱'+i]=mk('程昱',1,70,i)
        except AssertionError as e: print('不能裝',i,e)
    K['法正4★藍瞳']=mk('法正',4,70,'藍瞳');K['法正5★藍瞳']=mk('法正',5,70,'藍瞳');K['法正5★假死5']=mk('法正',5,70,'假死5');J=[];L=[]
    for g,x,p in PL:
        t,sid,w=T[g];r=[c for c in t if M.CARDS[c]['tw']!=x];assert len(r)==len(t)-1,(g,x,[M.CARDS[c]['tw'] for c in t])
        J.append((t,sid,w,int(g),F[g]));L.append((g,x,p,'原隊'));J.append((r,sid,w,int(g),F[g]));L.append((g,x,p,'拿掉'))
        for n,k in K.items():
            q=[c for c in r if M.CARDS[c]['card']['id']!=M.CARDS[k]['card']['id']];q=q[:p-1]+[k]+q[p-1:]
            if ok(q): J.append((q,sid,w,int(g),F[g]));L.append((g,x,p,n))
    R=batch(J,200,1_700_000_000,'hh-cy2');o={}
    for l,r in zip(L,R): o.setdefault(l[:3],{})[l[3]]=r
    for (g,x,p),m in o.items(): print(g,f'第{F[g]}關 換{x}→{p}｜原隊 {m.pop("原隊"):.0f} 拿掉 {m.pop("拿掉"):.0f}｜',' '.join(f'{a}{r:.0f}' for a,r in sorted(m.items(),key=lambda z:-z[1])),flush=True)
    json.dump([[*l,r] for l,r in zip(L,R)],open('cy2.json','w'),ensure_ascii=False)
