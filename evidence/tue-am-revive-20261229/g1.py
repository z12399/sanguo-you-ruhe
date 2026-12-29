"""g1.py：週二晚 李儒假死5 × 全排序 × 南華兩種 × 復生第31～37回合"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
b,_,_,_=current('1011');fd=insid[norm('假死5')];li=hyp(b[0],fd);tt=pick2('南華','推拿5')
L=[(b,11,5)]
for N in (b[3],tt):
    r_=[b[1],b[2],N,b[4],b[5]]
    for p in itertools.permutations(r_):
        for q in (0,1): 
            x=list(p);x.insert(q,li)
            if ok('1011',x): L+=[(x,8,g) for g in (31,32,33)]
n=12;print('組',len(L),flush=True);R=multi('g1a','1011',L,n,500_000_000);S1=sorted(R[1:],key=lambda r:-r[0]);c=R[0]
for r in S1[:5]: print('初篩',pr(r,c,n),' '.join(full(i) for i in r[1]),flush=True)
time.sleep(12)
base=[li]+b[1:];V=uniq([(b,11,5),(base,11,5)]+[(base,8,g) for g in range(31,38)]+[r[1:4] for r in S1[:20]]+[(S1[0][1],8,g) for g in range(31,38)]);n=256
R=multi('g1b','1011',V,n,501_000_000);c=R[0];print('複驗256')
for r in sorted(R,key=lambda r:-r[0]): print(pr(r,c,n),' '.join(full(i) for i in r[1]),flush=True)
