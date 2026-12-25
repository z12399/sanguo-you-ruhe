"""週六早 1005：呂布第 5 位換到第 3 位，手上神速卡對照 5★ 程昱神速，600 場新種子。"""
import sys;NORUN=1;sys.argv=['x']
exec(open('E:/sanguo-you-ruhe/outputs/claude-hh1224/sg8.py',encoding='utf8').read())
t='1005';b,sid,gate,l=current(t);tpl=SC[t][0];SC[t]=(tpl,sid,gate,b);q=[nmi(i) for i in b].index('吕布');r=b[:q]+b[q+1:]
A=[b];L=['原隊'];S1=insid[norm('神速')]
for s in (1,3,5): A.append(r[:2]+[cyl(S1,s,60)]+r[2:]);L.append(f'程昱{s}★60神速')
for n,lv in (('张郃',70),('陈武',70),('姜维',60),('董袭',60)): A.append(r[:2]+[pick(n,4 if n=='陈武' else 5,lv,'神速')]+r[2:]);L.append(n+'神速')
R=go('g12',t,A,600,150_000_000);m=[statistics.mean(v) for _,v,_ in R]
print('##','｜'.join(f'{n} {x/1e4:.0f}（{100*(x/m[0]-1):+.0f}%±{196*statistics.stdev(v)/len(v)**.5/m[0]:.0f}）' for n,x,(_,v,_) in zip(L,m,R)))
