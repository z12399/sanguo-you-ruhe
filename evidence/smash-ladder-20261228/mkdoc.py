import json,sys
sys.argv=['x'];sys.path.insert(0,'outputs/phone-native/inv')
from lclimb import *
L=lambda f:json.load(open('outputs/phone-native/inv/'+f,encoding='utf-8'))
Z={**L('ladder2.json')};g=L('guo.json');Z.update({k:g[k] for k in ('果1','果2','果3')});Z['果5']=L('guo2-豪氣.json')['果5'];Z.update(L('guo2b.json'))
R={}
for n,P in Z.items():
    t=bestth(P,127,2);a=climb(P,127);s=steady(P);s2=steady(P,2);av=lambda f:sum(v['v'][f] for v in P.values())/26
    R[n]=dict(first=round(a[0]),lo=a[1],hi=a[2],first2=round(climb(P,127,refresh=2,th=t)[0]),steady=round(s[0]),steady2=round(s2[0]),r180=round(av('180')),r250=round(av('250')))
    print(n,R[n],flush=True)
json.dump(R,open('outputs/phone-native/inv/ladder-summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
