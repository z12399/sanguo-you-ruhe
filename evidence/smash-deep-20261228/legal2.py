"""新種子複驗：滿星魔*孟獲（無銘文）＋現有卡，各段真正敵陣，每組 30 場。"""
from legal import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];o=find;M=new(i,0,70,s)
    C=dict(M=M,吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','城主'),蔣=o('蔣幹','推拿4'),鞠=o('鞠義','衛道'),沙=o('沙摩柯','冥陣'))
    B4=[(n,(tuple(C[a] for a in n),8,3)) for n in ('M吉慈襲甄庶蔣陳','M吉慈襲甄庶陳','吉沙慈襲鞠甄庶陳')];D={}
    for f in (127,150,300,500,800,1200,1499,1500,1999,2000,2199):
        g=gs(f)
        for (n,t),e in zip(B4,ev([t for _,t in B4],f,30,1_600_000_000+f*100,g)): D.setdefault(n,{})[f]=dict(zip(g,e[2]))
        json.dump({'D':D},open('outputs/phone-native/inv/legal.json','w',encoding='utf-8'),ensure_ascii=False)
        print(f,len(g),[round(sum(D[n][f].values())/len(g),1) for n,_ in B4],'最差3',[(a,round(b)) for a,b in sorted(D[B4[1][0]][f].items(),key=lambda x:x[1])[:3]],flush=True)
