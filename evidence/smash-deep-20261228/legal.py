"""統率 166 內：滿星魔*孟獲（無銘文/冥陣）＋現有卡，各關用該段真正的敵陣。"""
from deep import *
import xml.etree.ElementTree as ET,re
SEC={}
c_=None
for l in open('docs/smash-levels.md',encoding='utf-8'):
    m=re.match(r'## 第 (\d+)～',l)
    if m: c_=int(m[1])
    m=re.match(r'\| (\d+) \|',l)
    if m and c_: SEC.setdefault(c_,[]).append(m[1])
def gs(f): return list(dict.fromkeys(SEC[max(k for k in SEC if k<=f)]))
if __name__=='__main__':
    i,s=NM['魔*孟獲'];M=lambda z=0:new(i,z,70,s);o=find
    C=dict(吉=o('于吉','重生5'),慈=o('左慈','幻化'),襲=o('董襲','神速'),鞠=o('鞠義','衛道'),甄=o('甄姬','悟法'),庶=o('徐庶','神速'),陳=o('陳武','城主'),沙=o('沙摩柯','冥陣'),鮑=o('鮑三娘','緩速'),豪=o('于吉','豪氣'),蔣=o('蔣幹','推拿4'),仁=o('曹仁','冥陣'),沖=o('曹沖','天罡'))
    X=['M吉慈襲鞠甄庶','M吉慈襲鞠甄庶蔣','M吉慈襲鞠甄陳','M吉慈襲甄庶陳','M吉慈鞠甄庶陳','M慈襲鞠甄庶陳蔣','M吉慈襲甄陳鮑蔣','M豪慈襲甄庶陳','M豪慈鞠甄庶陳','M吉慈襲鞠庶陳','M吉襲鞠甄庶陳','M吉慈襲甄庶鮑','庶M豪慈襲甄陳','吉M慈襲甄庶陳','M吉沙慈襲甄陳','M吉慈襲甄庶蔣陳','M吉慈甄庶陳鮑']
    T=[(n+z[0],(tuple(M(z[1]) if a=='M' else C[a] for a in n),8,3)) for n in X for z in (('',0),('+冥陣',2203))];T=[t for t in T if ok(t[1][0],166)]
    print([k for k in SEC],[len(gs(f)) for f in (200,800,1500,2000,2300)],[n for n in X if n not in [t[0] for t in T]],flush=True)
    A=ev([t for _,t in T],800,12,1_510_000_000);r=sorted(zip([a[0] for a in A],T),key=lambda x:-x[0])
    for a,(n,t) in r[:12]: print(n,'統率',cost(t[0]),round(a,1),flush=True)
    B4=[x[1] for x in r[:3]]+[('現有核心沒有他',((C['吉'],C['沙'],C['慈'],C['襲'],C['鞠'],C['甄'],C['庶'],C['陳']),8,3))];D={}
    for f in (150,300,500,800,1200,1499,1600,2000,2300):
        g=gs(f)
        for (n,t),e in zip(B4,ev([t for _,t in B4],f,24,1_520_000_000+f,g)): D.setdefault(n,{})[f]=dict(zip(g,e[2]));
        print(f,len(g),[round(sum(D[n][f].values())/len(g),1) for n,_ in B4],'最差',[min(D[n][f].items(),key=lambda x:x[1]) for n,_ in B4[:1]],flush=True)
    json.dump({'teams':[[n,t] for n,t in B4],'D':D},open('outputs/phone-native/inv/legal.json','w',encoding='utf-8'),ensure_ascii=False)
