from nh import *
T0=[(([YJ,CW,MO,JY,DX,ZC,XS,ZJ]),8,3),([CW,YJ1,MO,ZC,JY,DX,ZJ,XS],8,5),([MO,TY,HT,PD,ZJ,ZC,YJ1],8,3),([MO,YJ,JY,DX,ZC,WY,XS],8,5),([TY,LB,PD,DX,ZC,MO,CW,JY],8,5)]
def lv(L):
    def f(r):
        for c in r['playerinfoup']['card']: c['level']=L
    return f
for L in (80,100,120,140,160,180):
    run('a2L%d'%L,K,T0,80100000,64,edit=lv(L)); print('敵等級',L,[ '%d%%/剩%.1f'%(100*r['rate'],r['left']) for r in rep('a2L%d'%L,0,False)],flush=True)
ids=[c['id'] for c in raw(K)['playerinfoup']['card']]
def rm(S):
    def f(r): r['playerinfoup']['card']=[c for c in r['playerinfoup']['card'] if c['id'] not in S]
    return f
for i in ids:
    run('a2R%d'%i,K,T0,80100000,64,edit=rm({i})); print('拿掉',nm[i],[ '%d%%/剩%.1f'%(100*r['rate'],r['left']) for r in rep('a2R%d'%i,0,False)],flush=True)
