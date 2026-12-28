"""魔董卓：定型隊的銘文、升級與回合上限比較。python dz5.py 每組場數"""
from dz4 import *
import nh
ID=lambda w:max((i for i in SK if SK[i]==w and i in rare),key=lambda i:rare[i])
def h(k,x,w=None,lv=None,**kw):
    c=dict(cards[x]['card']); 
    if w: kw['inscription']=2284 if w=='飞军' else ID(w)
    hyp(k,x,**kw); q=H[k]['card']
    q['level']=lv or c['level']; q['attack'],q['hp']=panel(q['id'],q['level']); q['evolve']=max(q['evolve'],6 if lv else 0)
    if kw.get('inscription'):
        if kw['inscription'] in conf.get(q['id'],()): print('衝突',nm[q['id']],w)
    return k
B=[94,188,143,213,189,210,211]; ix={nm[cid(x)]:i for i,x in enumerate(B)}
def r(**kw):
    a=B[:]
    for k,v in kw.items(): a[int(k[1:])]=v
    return a
h('S补',188,'补刀');h('S80',188,lv=80);h('S补80',188,'补刀',80);h('Y雷',189,'雷咒5');h('N飞',210,'飞军',evolve=6)
T=[('基準',B),('王越雷咒5（背包有）',r(p4='Y雷')),('宋朝80級',r(p1='S80')),('宋朝補刀',r(p1='S补')),('宋朝補刀＋80級',r(p1='S补80')),('南華飛軍',r(p5='N飞')),('補刀＋雷咒5',r(p1='S补',p4='Y雷')),('補刀＋飛軍',r(p1='S补',p5='N飞')),('補刀80＋雷咒5＋飛軍',r(p1='S补80',p4='Y雷',p5='N飞'))]
for w in '雷咒5 血咒5 刃甲5 重伤5 神速 不屈 群魂 体魄5 命运! 吴缘! 红瞳! 青龙! 白虎! 神农! 开阳! 麒麟! 明王! 魏缘!'.split():
    for p,x in ((4,189),(0,94),(2,143)):
        if w=='雷咒5' and p==4: continue
        i=ID(w); c=C(x)['card']
        if i in conf.get(c['id'],()) or rare[i]>=6 and c['evolve']<5: continue
        T.append((nm[c['id']]+w,r(**{'p%d'%p:h('%d%s'%(x,w),x,w)})))
if __name__=='__main__':
    n=int(sys.argv[1]); V=[(a,8,5) for _,a in T]; o=ev('dz5',V,1010000000,n)
    for (m,_),q in sorted(zip(T,o),key=lambda z:-z[1]['m'])[:22]+[(T[0],o[0])]: print('%-18s 平均%.0f萬 最高%.0f萬 秒%d/%d'%(m,q['m']/1e4,q['mx']/1e4,q['w'],n))
    for L in (100,120,160):
        nh.FIELDS=[0,500000000,500000000,L]; q=ev('dz5L%d'%L,[V[0]],1020000000,64)[0]; print('上限%d回合：平均%.0f萬 最高%.0f萬 回%.1f 打死%d/64'%(L//2,q['m']/1e4,q['mx']/1e4,q['r'],q['w']))
