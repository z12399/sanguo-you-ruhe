"""f1.py：週二早/晚 每張換假死5、或換入現有假死卡 × 兵法時機；複驗"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
t=ARG[0];b,s0,g0,_=current(t);fd=insid[norm('假死5')];tt=pick2('南華','推拿5')
b2=[tt if t2s(nmi(i))=='南华' else i for i in b]
print(t,' '.join(full(i) for i in b),INV[s0],g0)
G=[(s0,g0),(8,31),(8,32),(8,34),(8,35)]+([(3,4),(11,5)])+[(s,g) for s in range(1,12) for g in (3,4,5,6)]
G=list(dict.fromkeys(G));tag={};T=[]
def add(x,nm):
    if ok(t,x) and tuple(x) not in tag: tag[tuple(x)]=nm;T.append(x)
for a,l in ((b,''),(b2,'[南華推拿5] ')):
    add(a,l+'原隊')
    for q,i in enumerate(a):
        c=k(i)
        if fd in conf[c['id']] or c['evolve']<rare[fd]-1: print('不能裝',full(i));continue
        add(a[:q]+[hyp(i,fd)]+a[q+1:],l+full(i)+'→假死5')
    for i in POOL:
        if '假死' in full(i):
            for q in range(len(a)): add(a[:q]+[i]+a[q+1:],l+f'第{q+1}格 {full(a[q])} 換 {full(i)}')
L=[(b,s0,g0)]+[(x,s,g) for x in T for s,g in G if not(x==b and (s,g)==(s0,g0))]
n=24;print('組',len(L));R=multi('f1a'+t,t,L,n,490_000_000);top=sorted(R,key=lambda r:-r[0])
V=[(b,s0,g0)]
if t=='1001': V.append((b2,8,31))
for x in T:
    if '假死5' in tag[tuple(x)]: V.append(max((r for r in R if r[1]==x),key=lambda r:r[0])[1:4])
V=uniq(V+[r[1:4] for r in top[:25]]);n=512
R=multi('f1b'+t,t,V,n,491_000_000);c=R[0]
for r in sorted(R,key=lambda r:-r[0]): print(pr(r,c,n),tag[tuple(r[1])],flush=True)
