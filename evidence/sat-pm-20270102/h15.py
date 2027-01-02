exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
import random
t='1015'
T=lambda L:[pick(*x) for x in L]
sc,bs,yj,pd,xq=('宋朝',5,70,'豪氣'),('鮑三娘',4,70,'緩速'),('于吉',5,70,'豪氣'),('龐德',1,80,'幻化!'),('小喬',5,70,'神速')
new=T([sc,bs,yj,pd,xq,('呂布',1,70,'幻化!'),('甄姬',5,70,'悟法!'),('南華',1,70,'推拿5')])
old=T([sc,bs,yj,pd,xq,('華佗',5,70,'冥陣'),('徐庶',5,70,'神速'),('甄姬',5,70,'悟法!')])
for n,a in(('現用',new),('12/19',old)): print(n,' '.join(map(full,a)),ok(t,a),mult(t,a),sum(cards[i]['cost'] for i in a))
R={};S0=910000000
for n,a,s,g,e in(('現用隊＋破魔4',new,4,4,0),('12/19隊＋復生3',old,8,3,0),('現用隊＋復生3（兵法沒換）',new,8,3,1),('12/19隊＋破魔4',old,4,4,1)):
    N=1536 if e else 5120
    v=sim(f'h15_{s}{g}{len(R)}',t,[a],N,S0,s,g)[0];R[n]=v;m=mult(t,a)
    p=[x*m/100 for x in v];q=sorted(p);r=random.Random(1);z=sorted(sum(r.choices(p,k=10)) for _ in range(40000));f=lambda x:z[int(x*40000)]
    print(f'{n} n={len(v)} 平均{statistics.mean(p):.0f}±{1.96*statistics.stdev(p)/len(p)**.5:.0f} 中位{statistics.median(p):.0f} SD{statistics.stdev(p):.0f} P10 {q[len(q)//10]:.0f} P90 {q[len(q)*9//10]:.0f}｜十場 P5 {f(.05):.0f} P10 {f(.1):.0f} 中位 {f(.5):.0f} P90 {f(.9):.0f} P95 {f(.95):.0f} ≥997476 {100*sum(x>=997476 for x in z)/40000:.1f}% ≤883459 {100*sum(x<=883459 for x in z)/40000:.1f}%',flush=True)
json.dump(R,open(OUTD+'h15.json','w'))
