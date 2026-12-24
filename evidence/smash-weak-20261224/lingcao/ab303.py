"""呂布 303 敵陣逐張拿掉／拿掉銘文，看哪張是致勝核心。現用隊與朱然隊各測一次。"""
from zr1 import *
X=M.X;o_lv=X.smash_level;o_en=X.enemy_cards
class N:
    def __init__(s,g): s.g=g; s.n=o_lv(303)
    def get(s,*a): return s.n.get(*a)
X.smash_level=lambda g: N(g) if isinstance(g,str) else o_lv(g)
def en(node,*a):
    if not isinstance(node,N): return o_en(node,*a)
    c,p=o_en(node.n,*a);k=node.g[0];i=int(node.g[1:])-1
    if k=='x' and i>=0: c.pop(i)
    if k=='i': c[i]['inscription']=0
    return c,p
X.enemy_cards=en
M.CARDS['ZR']=zr(2241)
if __name__=='__main__':
    z=json.load(open('outputs/phone-native/diag79/zr4.json'))['303'];t,s,w,_=teams()['303']
    E='呂布 貂蟬 王桃 甄姬 小喬 周瑜 孫策 隨機'.split();L=['x0']+[f'x{i}' for i in range(1,9)]+[f'i{i}' for i in range(1,8)]
    J=[(q,a,b,l,150) for q,a,b in((t,s,w),(z['team'],z['sid'],z['gate'])) for l in L]
    R=M.batch(J,150,995_000_000)
    for k,l in enumerate(L):
        a,b=R[k],R[k+16];la,lb=M.LOSS[k],M.LOSS[k+16]
        print({'x':'拿掉','i':'去銘文'}[l[0]]+(E[int(l[1:])-1] if l!='x0' else '（原樣）'),'現用',round(a[0]/1.5),'敗因[牆,其他,回合]',la,'朱然',round(b[0]/1.5),lb)
