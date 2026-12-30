"""s1.py：週三早 陳宮祝福2 對祝福4：崩盤率、結束回合、十場總分分布；4096 新種子"""
_h=open('E:/sanguo-you-ruhe/outputs/bw28/p1.py',encoding='utf8').read().split("T=[]\n")[0];exec(_h)
import random as rd
n=4096;L=[(b,s,g),(mk({'陳宮':'祝福4'}),s,g),(mk({'陳宮':'血咒4'}),s,g)]
R=multi('s1',t,L,n,630_000_000);c=R[0];P=[]
for r,l in zip(R,('祝福2','祝福4','血咒4')):
    v=[p*1.45/100 for p in r[4]];P.append(v);z=sorted(v);ten=sorted(sum(rd.sample(v,10)) for _ in range(20000))
    print(l,pr(r,c,n),'統率',sum(cards[i]['cost'] for i in r[1]),'中位',round(z[n//2]),'低於1萬分',f'{sum(x<1e4 for x in v)/n:.1%}','低於2萬',f'{sum(x<2e4 for x in v)/n:.1%}','低於3萬',f'{sum(x<3e4 for x in v)/n:.1%}','| 十場 10/50/90%',*(round(ten[int(q*20000)]) for q in(.1,.5,.9)),'十場≤41萬',f'{sum(x<=4.1e5 for x in ten)/20000:.0%}','十場中<2萬 平均場數',round(10*sum(x<2e4 for x in v)/n,1),flush=True)
print('祝福4好/壞各多少場',sum(y>x+1 for x,y in zip(*P[:2])),sum(y<x-1 for x,y in zip(*P[:2])))
pickle.dump((L,[r[4] for r in R]),open(OUTD+'s1.pkl','wb'))
