"""A：滿星魔*孟獲隊逐張拿掉、他的等級；B：弱組 304/311/314/313/307 換兵法與換隊。MODE=A|B"""
from legal import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];o=find;M=lambda lv=70:new(i,0,lv,s)
    C=dict(M=M(),吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','城主'),蔣=o('蔣幹','推拿4'),鞠=o('鞠義','衛道'),沙=o('沙摩柯','冥陣'),鮑=o('鮑三娘','緩速'),豪=o('于吉','豪氣'),仁=o('曹仁','冥陣'),沖=o('曹沖','天罡'))
    base='M吉慈襲甄庶陳';mk=lambda n,lv=70:tuple(M(lv) if a=='M' else C[a] for a in n)
    if os.environ['MODE']=='A':
        T=[('完整',(mk(base),8,3))]+[('拿掉'+a,(mk(base.replace(a,'')),8,3)) for a in base]+[('只有他',(mk('M'),8,3))]+[(f'他{lv}級',(mk(base,lv),8,3)) for lv in (1,20,40,60,80)]
        for f in (200,800):
            g=gs(f);r=ev([t for _,t in T],f,12,1_610_000_000+f*100,g);print(f,[(n,round(x[0],1)) for (n,_),x in zip(T,r)],flush=True)
    else:
        X=[base,'M吉慈襲甄庶蔣陳','M吉慈鞠甄庶陳','M吉慈襲甄庶鮑','M豪慈襲甄庶陳','吉M慈襲甄庶陳','M吉襲甄庶陳鞠','M慈吉甄庶陳襲','M吉沙慈襲甄陳','M吉慈襲甄鮑蔣','M吉慈仁甄庶陳','M吉慈襲甄庶仁']
        T=[(n,(mk(n),s2,w)) for n in X if ok(mk(n),166) for s2,w in ((8,3),(8,4),(1,3),(5,3),(11,3),(13,3),(16,3))]
        for f in (800,1500):
            G5=['304','311','314','313','307'];r=ev([t for _,t in T],f,8,1_620_000_000+f*100,G5)
            for k,g in enumerate(G5): print(f,g,[(T[a][0],T[a][1][1:],round(r[a][2][k])) for a in sorted(range(len(T)),key=lambda a:-r[a][2][k])[:4]],flush=True)
