"""魔*孟獲之後再加什麼：同隊換一張。平均（該關數真正的敵陣，30場）。"""
from legal import *
if __name__=='__main__':
    from ladder import HD,SM
    i,s=NM['魔*孟獲'];o=find;C=dict(M=new(i,0,70,s),吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','城主'),合=HD,衛=o('鞠義','衛道'),沙=SM,五=var(SM,st=5),芸=new(NM['徐芸'][0],2201,70,1),蔣=o('蔣幹','推拿4'),授=new(NM['沮授'][0],2201,70,1))
    X=['M吉慈襲甄庶陳','M吉慈襲甄庶合','M合吉慈襲甄庶','M吉慈合甄庶陳','M五吉慈襲甄庶','M吉五慈襲甄庶','M吉慈襲甄庶五','M芸吉慈襲甄庶','芸M吉慈襲甄庶','M吉芸慈襲甄庶','M吉慈襲甄庶芸','M授吉慈襲甄庶','M吉慈襲甄庶授','M芸五吉慈甄庶','M芸合吉慈甄庶','吉M慈襲甄庶芸']
    T=[(n,(tuple(C[a] for a in n),8,3)) for n in X];T=[t for t in T if ok(t[1][0],166)];print('超統率',set(X)-{n for n,_ in T},flush=True)
    for f in (800,1499,2199):
        g=gs(f);r=ev([t for _,t in T],f,30,1_820_000_000+f*100,g)
        base=r[0][2]
        print(f,[(n,round(x[0],1)) for (n,_),x in zip(T,r)],'｜逐組最好合計',round(sum(max(x[2][k] for x in r) for k in range(len(g)))/len(g),1),'｜314/313/307',[(n,[round(x[2][g.index(z)]) for z in ('314','313','307')]) for (n,_),x in zip(T,r)],flush=True)
