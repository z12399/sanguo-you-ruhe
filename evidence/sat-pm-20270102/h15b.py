exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
t='1015';_l=json.load(open(OUTD+'h15.json'));T=lambda L:[pick(*x) for x in L]
B5=[('宋朝',5,70,'豪氣'),('鮑三娘',4,70,'緩速'),('于吉',5,70,'豪氣'),('龐德',1,80,'幻化!'),('小喬',5,70,'神速')]
old=T(B5+[('華佗',5,70,'冥陣'),('徐庶',5,70,'神速'),('甄姬',5,70,'悟法!')]);new=T(B5+[('呂布',1,70,'幻化!'),('甄姬',5,70,'悟法!'),('南華',1,70,'推拿5')])
m=1.75
if ARG[0]=='gate':
    for g in (4,5,6):
        v=sim(f'h15g{g}',t,[old],1024,920000000,8,g)[0];print('12/19隊 復生第',g,f'{statistics.mean(v)*m/100:.0f}±{1.96*statistics.stdev(v)*m/100/len(v)**.5:.0f}',flush=True)
else:
    # 12/26 之後升級的卡：沙摩柯80、鞠義衛道70、陳宮祝福4
    import copy
    def up(name,ins,**kw):
        z=[i for i in cards if i<400 and t2s(nmi(i))==t2s(name) and (ins is None or norm(S.get(k(i)['inscription'],''))==norm(ins))];i=z[0];j=96000000+i;c=copy.copy(k(i));c.update(hp=0.,attack=0.,**kw);cards[j]=dict(cards[i],card=c);return j
    N=[up('沙摩柯','冥陣',level=80),up('鞠義','衛道!',level=70)];cg=next((i for i in cards if i<400 and t2s(nmi(i))==t2s('陳宮')),None)
    if cg: N.append(hyp(cg,insid[norm('祝福4')],None))
    N.append(next(i for i in cards if i==92000005))
    A=[new];L=['現用']
    for c in N:
        for q in range(1,8):
            r=new[:q]+new[q+1:]
            for p in {q,7}:
                a=r[:p]+[c]+r[p:]
                if a not in A and ok(t,a): A.append(a);L.append(f'{full(c)} 換{full(new[q])} 排第{p+1}')
    print(len(A),[full(c) for c in N])
    R=sim('h15n',t,A,192,930000000,4,4);M=[statistics.mean(v)*mult(t,a)/100 for v,a in zip(R,A)];o=sorted(range(1,len(A)),key=lambda i:-M[i])[:5];print('初篩 現用',round(M[0]));[print(' ',L[i],round(M[i])) for i in o]
    R=sim('h15n2',t,[new]+[A[i] for i in o],1024,940000000,4,4);b=[x*m/100 for x in R[0]]
    for l,v,a in zip(['現用']+[L[i] for i in o],R,[new]+[A[i] for i in o]):
        d=[x*mult(t,a)/100-y for x,y in zip(v,b)];print('複驗',l,f'{statistics.mean(v)*mult(t,a)/100:.0f} {100*statistics.mean(d)/statistics.mean(b):+.1f}% ±{196*statistics.stdev(d)/len(d)**.5/statistics.mean(b):.1f}')
