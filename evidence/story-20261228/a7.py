"""200 級直接比：于吉先手隊的換卡換位，以及背包備用銘文／升星（假設卡標 *，查原生衝突表）。"""
from nh import *
import nh
part=sys.argv[1]; B=[226,145,213,224,32,298,229,211]
V=[(B,8,6)];N=['基準'];S={tuple(B)}
def add(n,a):
    if valid(K,a) and tuple(a) not in S: S.add(tuple(a)); V.append((a,8,6)); N.append(n)
def sw(p,x): return B[:p]+[x]+B[p+1:]
if part=='a':
    for x in (187,58,152,220,253,94,42,110,183,158,103,39,167,208): add('王桃→'+T_(x),sw(4,x))
    for x in (321,103,82,39,94,42,110,116,58,256,71,189,253,175,220,208,160): add('甄姬→'+T_(x),sw(7,x))
    for x in (191,58,189,103): add('童淵→'+T_(x),sw(1,x)); add('龐德→'+T_(x),sw(2,x))
    for p in range(8):
        for q in range(8):
            if p!=q: c=B[:];c.insert(q,c.pop(p)); add('移%d→%d'%(p+1,q+1),c)
else:
    NI={}
    for i,r in rare.items():
        if i in SK: NI[SK[i]]=max(NI.get(SK[i],0),i,key=lambda z:rare.get(z,0))
    want='命运! 吴缘! 幻化! 红瞳! 青龙! 白虎! 神农! 开阳! 麒麟! 明王! 魏缘! 净化5 花魂 体魄5 推拿5 雷咒5 血咒5 刃甲5 爆破5 护盾5 重伤5 神速 假死5 缓速 不屈 群魂 蜀魂 吴魂'.split()
    miss=[w for w in want if w not in NI]; print('缺',miss)
    IC=[0,0,1,1,2,2,3,3,0]
    for p,x in enumerate(B):
        c=C(x)['card']; old=c['inscription']
        for w in want:
            if w not in NI: continue
            i=NI[w]
            if i==old or i in conf.get(c['id'],()): continue
            if rare[i]>=6 and c['evolve']<5: continue
            k='%d|%s'%(x,w); hyp(k,x,cost=C(x)['cost']+IC[rare[i]-1]-(IC[rare[old]-1] if old else 0),inscription=i); add(nm[c['id']]+'裝'+w,sw(p,k))
    for st_ in (2,3,5): hyp('M%d'%st_,298,stars=st_); H['M%d'%st_]['card'].update(level=77,attack=cards[298]['card']['attack'],hp=cards[298]['card']['hp']); add('沙摩柯%d星'%st_,sw(5,'M%d'%st_))
n=int(sys.argv[2]); print(len(V)); run('a7'+part,K,V,(330 if part=='a' else 340)*10**6,n); o=rep('a7'+part,0,False)
for r in sorted(o,key=key)[:24]+[o[0]]: print('%-14s %d/%d=%.1f%% 剩%.1f 統%d'%(N[r['j']],r['wins'],n,100*r['rate'],r['left'],cost(r['team'])))
