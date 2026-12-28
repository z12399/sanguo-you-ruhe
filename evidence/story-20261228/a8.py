"""陳武神速版（第 5 位）周邊：每一格換卡、換位、兵法。"""
from nh import *
import nh
part=sys.argv[1]; B=[226,145,213,224,187,298,229,211]
V=[(B,8,6)];N=['基準'];S={tuple(B)}
def add(n,a):
    if valid(K,a) and tuple(a) not in S: S.add(tuple(a)); V.append((a,8,6)); N.append(n)
def sw(p,x): return B[:p]+[x]+B[p+1:]
P=[32,39,82,103,116,42,110,183,158,58,152,220,61,253,94,189,191,71,160,44,92,122,111,167,208,193,204,256,109,52,304,210,175,90,150,YJ1,203,202,231,69]
for p in ([7,3,2] if part=='a' else [1,0,6]):
    for x in P: add('%s→%s'%(T_(B[p]),T_(x)),sw(p,x))
if part=='a':
    for p in range(8):
        for q in range(8):
            if p!=q: c=B[:];c.insert(q,c.pop(p)); add('移%d→%d'%(p+1,q+1),c)
    for s,g in ((8,4),(8,5),(3,3),(5,3),(2,3),(4,3),(11,3),(10,3),(1,3)): V.append((B,s,g)); N.append('兵%d起%d'%(s,g))
n=int(sys.argv[2]); print(len(V)); run('a8'+part,K,V,(350 if part=='a' else 360)*10**6,n); o=rep('a8'+part,0,False)
for r in sorted(o,key=key)[:20]+[o[0]]: print('%-14s %d/%d=%.1f%% 剩%.1f 統%d'%(N[r['j']],r['wins'],n,100*r['rate'],r['left'],cost(r['team'])))
