"""魯肅 207：鞠義那格放手上每一張卡（第 7 位），第 200 關，對照程昱；再複驗。"""
from hh import *
if __name__=='__main__':
    for z in list(M.CARDS):
        y=json.loads(json.dumps(M.CARDS[z]));y['card']['skin']=0;M.CARDS['o'+z]=y
    T=teams();t,sid,w=T['207'];r=[c for c in t if M.CARDS[c]['tw']!='鞠義'];print(nm(t),sid,w,[M.CARDS[c]['card']['level'] for c in t],'統率',cost(t))
    c1={f'程昱1★{i}':mk('程昱',1,70,i) for i in ('神速','無','冥陣','豪氣')}
    d=lambda k:f"{M.CARDS[k].get('tw')} {M.CARDS[k]['card']['stars']}★{M.CARDS[k]['card']['level']} {M.CARDS[k].get('ins_tw') or M.CARDS[k].get('inscription_name') or M.CARDS[k]['card']['inscription']}"
    J=[(t,sid,w,207,200),(r,sid,w,207,200)];L=['原隊','拿掉鞠義'];seen=set()
    for n,k in c1.items(): J.append((r[:6]+[k]+r[6:],sid,w,207,200));L.append('*'+n)
    for k in list(M.CARDS):
        if not k.startswith('ocard') or k[1:] in t or M.CARDS[k]['card']['level']<50: continue
        c=M.CARDS[k]['card'];s=(c['id'],c['stars'],c['level'],c['inscription'])
        if s in seen or c['id']==166: continue
        seen.add(s);q=r[:6]+[k]+r[6:]
        if ok(q): J.append((q,sid,w,207,200));L.append(d(k))
    R=batch(J,60,2_200_000_000,'hh-sg11');z=sorted(zip(R,range(len(J))),reverse=True);print('｜'.join(f'{a:.0f} {L[i]}' for a,i in z[:24]),flush=True);print('｜'.join(f'{a:.0f} {L[i]}' for a,i in z if i<6))
    top=[i for _,i in z if i>5][:10];pick=[0,1,2,3]+top;F=(120,149,200);J2=[(*J[i][:4],f) for i in pick for f in F]
    t3,s3,w3=T['300'];r3=[c for c in t3 if M.CARDS[c]['tw']!='龐德'];J2+=[(q,s3,w3,300,f) for q in (t3,r3) for f in F]
    R=batch(J2,300,2_300_000_000,'hh-sg11')
    for n,i in enumerate(pick): print(L[i],'／'.join(f'{x:.0f}' for x in R[3*n:3*n+3]),flush=True)
    k=3*len(pick);print('呂布300 原隊',R[k:k+3],'拿掉龐德',R[k+3:k+6])
