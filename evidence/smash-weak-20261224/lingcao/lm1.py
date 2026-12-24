"""使用者提案：呂蒙→一速神速→孫堅。前三格×後排，第150關。"""
from c303 import *
BK={'左慈龐德董襲甄姬于吉':['card229','card213','card220','card211','card206'],'童淵左慈龐德董襲陳武':['card145','card229','card213','card220','card321'],
'左慈龐德童淵呂布甄姬':['card229','card213','card145','card191','card211'],'左慈龐德董襲陳武小喬':['card229','card213','card220','card321','card94'],
'于吉左慈龐德童淵甄姬':['card206','card229','card213','card145','card211'],'左慈龐德董襲沙摩柯甄姬':['card229','card213','card220','card298','card211']}
LM=['card101',hyp(42,2201),hyp(42,2241)];XX=['card187','card58','card152','card220','card32'];SJ=['card119','card204']
J=[(T0,S0,W0,303,150)];L=['原隊']
for l in LM:
  for x in XX:
    for s in SJ:
      for n,bk in BK.items():
        for f,nn in (((l,x,s),'呂-X-堅'),((x,l,s),'X-呂-堅')):
            q=list(f)
            for z in bk:
                if idn(z) not in map(idn,q) and cost(q)+M.CARDS[z]['cost']<=166 and len(q)<8:q.append(z)
            J.append((q,S0,W0,303,150));L.append(nn)
if __name__=='__main__':
    print(len(J),flush=True);R=M.batch(J,30,1_010_000_000);print('原',R[0][0]/.3)
    z=sorted(range(1,len(J)),key=lambda i:-R[i][0])
    d=lambda q:'、'.join(M.CARDS[c]['tw']+'('+M.CARDS[c]['ins_tw']+')' for c in q)
    for i in z[:14]: print(round(R[i][0]/.3),L[i],round(R[i][1],1),d(J[i][0]))
    from collections import defaultdict
    a=defaultdict(list)
    for i in z:
        q=J[i][0];a['順序'+L[i]].append(R[i][0]/.3)
        lk=[c for c in q[:2] if idn(c)==42][0];xk=[c for c in q[:2] if idn(c)!=42][0];a['呂蒙'+M.CARDS[lk]['ins_tw']].append(R[i][0]/.3);a['X'+M.CARDS[xk]['tw']].append(R[i][0]/.3);a['堅'+M.CARDS[q[2]]['ins_tw']].append(R[i][0]/.3)
    print({k:(round(sum(v)/len(v)),round(max(v))) for k,v in a.items()})
    json.dump([J[i] for i in z[:12]],open('outputs/phone-native/diag79/lm1.json','w'))
