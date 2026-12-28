"""魔*孟獲隊按敵陣選站位：選隊用12場，另用新種子30場計分；沒有他的替代隊同樣各關計分。"""
from legal import *
if __name__=='__main__':
    i,s=NM['魔*孟獲'];o=find;C=dict(M=new(i,0,70,s),吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','城主'),豪=o('于吉','豪氣'),鮑=o('鮑三娘','緩速'))
    mk=lambda n:tuple(C[a] for a in n)
    T=[(n,(mk(n),8,w)) for n,w in (('M吉慈襲甄庶陳',3),('M吉慈襲甄庶陳',4),('吉M慈襲甄庶陳',3),('M豪慈襲甄庶陳',3),('M吉慈襲甄庶鮑',4))]
    D={}
    if os.environ['MODE']=='P':
        for f in (127,300,500,800,1200,1499,1999,2199):
            g=gs(f);r=ev([t for _,t in T],f,12,1_700_000_000+f*100,g);b=[max(range(len(T)),key=lambda a:(r[a][2][k],-a)) for k in range(len(g))]
            J=[(*T[b[k]][1],int(x),f,45000,60) for k,x in enumerate(g)];v=sim(J,30,1_750_000_000+f*100,200);D[f]=dict(zip(g,v))
            print(f,round(sum(v)/len(v),1),sorted(((x,round(y),T[b[k]][0][:2],T[b[k]][1][2]) for k,(x,y) in enumerate(zip(g,v))),key=lambda z:z[1])[:4],flush=True)
            json.dump({'D':{'選站位':D}},open('outputs/phone-native/inv/pick.json','w',encoding='utf-8'),ensure_ascii=False)
        for f in (600,700,900,1000,1100): print('314',f,sim([(*t,314,f,45000,60) for _,t in T],20,1_760_000_000+f*100,200),flush=True)
    else:
        cur=json.load(open('outputs/phone-native/inv/deepn800.json'));t=cur[0];print(nmz(t[0]),t[1:],cost(t[0]),flush=True)
        for f in (127,300,500,800,1200,1499,1999,2199):
            g=gs(f);v=ev([[tuple(t[0]),t[1],t[2]]],f,30,1_770_000_000+f*100,g)[0];D[f]=dict(zip(g,v[2]));print(f,round(v[0],1),flush=True)
        json.dump({'D':{'沒有他':D}},open('outputs/phone-native/inv/pickn.json','w',encoding='utf-8'),ensure_ascii=False)
