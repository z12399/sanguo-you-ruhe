"""A 卡競賽：兵法含等級的複驗。c8.py 名稱 a|d 起始種子 場數 隊伍鍵 兵法:起始:等級,…"""
import sys;sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/th31/w0102/pvp/gi');sys.path.insert(0,'E:/sanguo-you-ruhe/outputs/th31/w0102')
_z,sys.argv=sys.argv,sys.argv[:1]
from c6 import *
import pvp as PV,json
from yld import yield_phone
sys.argv=_z;PV.ready=lambda:yield_phone()
PV.G.STRATEGY.update({12:'修葺',13:'禁言',14:'繳械',15:'封印'});PV.G.SID.update({'修葺':12,'禁言':13,'繳械':14,'封印':15})
TM={'現有':'一 現有卡 王悅2★','4星':'三 王悅4★','80':'二 夏侯霸華雄80'}
tag,k,sd,n,tk,ss=sys.argv[1:7];J,K=[],[]
for w in tk.split('+'):
    for x in ss.split(','):
        s,g,l=x.split(':');a=dict(team(L[TM[w]],s,int(g)),lvl=int(l))
        for r in(1,2,3):
            for eg in(3,4,5,6): u=real(r,eg);J.append((u,a,'arena') if k=='d' else (a,u,'arena'));K.append((w,x,r))
R=PV.run(J,int(n),int(sd),tag,procs=4);S={}
for q,r in zip(K,R): v=r['win']/int(n)*100;S.setdefault(q[:2],{}).setdefault(q[2],[]).append(100-v if k=='d' else v)
O=[[*q,*(sum(d[r])/4 for r in(1,2,3))] for q,d in S.items()];json.dump(dict(k=k,seed=int(sd),n=int(n)*4,rows=O),open(f'E:/sanguo-you-ruhe/outputs/th31/w0102/c8-{tag}.json','w',encoding='utf8'),ensure_ascii=False)
print(tag,'守' if k=='d' else '攻','每格',int(n)*4,'場')
for o in sorted(O,key=lambda o:-sum(o[2:])): print(f'{sum(o[2:])/3:.0f}｜'+' '.join(f'{v:.0f}' for v in o[2:]),*o[:2])
