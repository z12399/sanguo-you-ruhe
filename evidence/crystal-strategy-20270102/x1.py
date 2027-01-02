"""選卡模式：零成本召喚隊只換兵法（四種水晶兵法 Lv60），對七支頂配、各兩種兵法"""
import sys;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/th31/w0102/pvp/gi');sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/th31/w0102')
from d9 import *
import pvp as PV,json
from yld import yield_phone
PV.ready=lambda:yield_phone()
PV.G.STRATEGY.update({12:'修葺',13:'禁言',14:'繳械',15:'封印'});PV.G.SID.update({'修葺':12,'禁言':13,'繳械':14,'封印':15})
S=[('復生',4),('復生',5)]+[(s,g) for s in('修葺','禁言','繳械','封印') for g in(4,5)];J=[];n=40
for s,g in S:
    A=legal(team(O['零成本'],s,g),'選卡')
    for b in TOP:
        for us in US: U=legal(team(P[b],*us),'選卡');J+=[(('攻',s,g,b),A,U,'選卡'),(('守',s,g,b),U,A,'選卡')]
R=fight(J,n,1_209_500_000,'x1');av=lambda q:sum(v[0] for v in q)/len(q);o=[]
for s,g in S: o.append([s,g,av([R['攻',s,g,b] for b in TOP]),100-av([R['守',s,g,b] for b in TOP])]);print('選卡 %s%d 進攻%3.0f 守住%3.0f'%tuple(o[-1]))
json.dump(o,open('E:/sanguo-you-ruhe/outputs/th31/w0102/x1.json','w',encoding='utf8'),ensure_ascii=False)
