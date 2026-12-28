"""童淵→龐德→于吉→鞠義→王桃→沙摩柯→左慈→甄姬 的機制變體；170 級排序。"""
from nh import *
from nh_climb import L
B=[145,213,226,224,32,298,229,211]
V=[(B,8,6)];N=['基準'];S={tuple(B)}
def add(n,a,s=8,g=6,force=False):
    if valid(K,a) and (force or tuple(a) not in S): S.add(tuple(a)); V.append((a,s,g)); N.append(n)
def sw(p,x): return B[:p]+[x]+B[p+1:]
for s in range(1,12):
    if s!=8: add('兵法',B,s,3,True)
for g in (3,4,5): add('起始',B,8,g,True)
for x in (321,152,42,103,253,94,231,160,110,39,58,116,187,111,256,61,220,71): add('王桃→',sw(4,x)); add('甄姬→',sw(7,x))
for x in (YJ1,191,189,58,321,152): add('童淵→',sw(0,x)); add('龐德→',sw(1,x))
add('于吉→3★重生',sw(2,YJ1)); add('鞠義→還魂',sw(3,150)); add('鞠義→董襲',sw(3,220))
for p in range(8):
    for q in range(8):
        if p!=q: c=B[:];c.insert(q,c.pop(p)); add('移%d→%d'%(p+1,q+1),c)
print(len(V)); run('a6',K,V,320000000,192,edit=L(170)); o=rep('a6',0,False)
for r in sorted(o,key=key)[:26]: print('%-10s %d/192=%.1f%% 剩%.1f 兵%d起%d 統%d %s'%(N[r['j']],r['wins'],100*r['rate'],r['left'],r['sid'],r['gate'],cost(r['team']),' '.join(T_(x) for x in r['team'])))
r=o[0]; print('基準',r['wins'],r['left']); print('兵法',[(r['sid'],r['gate'],r['wins']) for r in o[1:14]])
