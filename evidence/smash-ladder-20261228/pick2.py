"""魔*孟獲（現有卡）與 ＋徐芸1★：各敵陣從同一批排法選（20場），新種子40場計分。"""
from legal import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];o=find;C=dict(M=new(i,0,70,s),吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','神速'),桃=o('王桃','神速'),郃=o('張郃','神速'),豪=o('于吉','豪氣'),鮑=o('鮑三娘','緩速'),芸=new(NM['徐芸'][0],2201,70,1),鞠=o('鞠義','衛道'))
    A=['M吉慈襲甄庶陳','吉M慈襲甄庶陳','M豪慈襲甄庶陳','庶M吉慈襲甄陳','郃M吉慈襲甄庶','襲M吉慈甄庶陳','桃M吉慈襲甄庶','桃M吉慈鞠甄庶','M桃吉慈襲甄庶','M吉慈襲甄庶桃','庶M豪慈襲甄陳','M吉慈襲甄庶鮑']
    Y=['芸M吉慈襲甄庶','M芸吉慈襲甄庶','M吉慈襲甄庶芸']
    D={'魔孟獲':{},'魔孟獲＋徐芸':{}}
    for f in (300,500,800,1200,1499,1999,2199):
        g=gs(f)
        TT=[(n,(tuple(C[a] for a in n),8,w)) for n in A+Y for w in ((3,) if n not in A[:3] else (3,4))]
        r=ev([t for _,t in TT],f,20,1_870_000_000+f*100,g);J=[];B=[]
        for nm in D:
            I=[a for a,(n,_) in enumerate(TT) if nm!='魔孟獲' or '芸' not in n]
            for k,x in enumerate(g): b=max(I,key=lambda a:(r[a][2][k],-a));B.append(TT[b][0]);J.append((*TT[b][1],int(x),f,45000,60))
        v=sim(J,40,1_875_000_000+f*100,200)
        for h,nm in enumerate(D):
            u=v[h*len(g):(h+1)*len(g)];D[nm][f]=dict(zip(g,u))
            print(f,nm,round(sum(u)/len(g),1),sorted([(x,round(y),b) for x,y,b in zip(g,u,B[h*len(g):])],key=lambda z:z[1])[:4],flush=True)
        json.dump({'D':D},open('outputs/phone-native/inv/pick2.json','w',encoding='utf-8'),ensure_ascii=False)
