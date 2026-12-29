"""e4.py：週二晚 單換／移位／加減牌，配復生第31回合手操"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
b,_,_,_=current('1011');n=12;song=b[1]
T=[x for x in singles('1011',b,POOL)+moves(b) if song in x]
nh2=pick2('南華','推拿5');zh=next(i for i in POOL if t2s(nmi(i))=='张郃');li=b[0]
seen=set();T=[x for x in T if not(tuple(x) in seen or seen.add(tuple(x)))]
L=[(b,11,5)]+[(x,8,31) for x in T];print(len(L));R=multi('e4','1011',L,n,482_000_000);c=R[0];S1=sorted(R,key=lambda r:-r[0])
for r in S1[:12]: print(pr(r,c,n),' '.join(full(i) for i in r[1]),flush=True)
top=[r[1] for r in S1 if r[2]==8][:24];m=64
L=[(b,11,5)]+[(x,s,g) for x in top for s,g in ((8,31),(8,32),(11,5))];R=multi('e4v','1011',L,m,483_000_000);c=R[0]
print('複驗64')
for r in sorted(R,key=lambda r:-r[0])[:14]: print(pr(r,c,m),' '.join(full(i) for i in r[1]),flush=True)
