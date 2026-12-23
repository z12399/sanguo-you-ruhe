from climb import *
import time
K='192_1'
ZY=[x for x in cards if desc(x).startswith('周瑜') and cards[x]['card']['level']==60 and SK.get(cards[x]['card']['inscription'])=='豪气'][0]
B=[145,191,213,220,229,100,175,ZY]
def mv(b,x,p): c=[y for y in b if y!=x]; c.insert(p,x); return c
def show(tag,k=12,all_=False):
    o=summary(tag,show=False); q=o if all_ else sorted(o,key=lambda r:(-r['wins'],r['left']))[:k]
    for r in q: print('  %4.1f%%±%.1f 破牆%.0f%% 回%.1f 兵%d 統%d %s'%(100*r['rate'],100*r['ci'],100*r['wallbreak']/r['n'],r['rnd'],r['sid'],cost(r['team']),' '.join(nm[cid(x)] for x in r['team'])))
    sys.stdout.flush(); return o
if __name__=='__main__':
    print(ZY,cost(B)); t=time.time()
    V=[(B,3,3)]
    V+=[(mv(B,175,p),3,3) for p in range(6)]
    V+=[(mv(B,100,p),3,3) for p in range(5)]
    V+=[(mv(mv(B,100,p),175,p+1),3,3) for p in range(5)]+[(mv(mv(B,175,p),100,p+1),3,3) for p in range(5)]
    run('w2a',K,V,71000000,512); print('A 秒',time.time()-t); show('w2a',all_=True)
