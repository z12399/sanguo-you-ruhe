"""e3.py：週二晚 李儒換任意可裝銘文 × 兵法（含手操時機）"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
b,_,_,_=current('1011');q=int(ARG[0]);G=[tuple(map(int,x.split(','))) for x in ARG[1].split('/')];n=int(ARG[2])
lv={}
for v,r in rare.items():
    if v and r>=4 and 2000<=v<2300 and S.get(v): lv[v]=1
L=[(b,11,5)];sk=0
for v in lv:
    try: x=b[:q]+[hyp(b[q],v)]+b[q+1:]
    except AssertionError: sk+=1;continue
    if ok('1011',x): L+=[(x,s,g) for s,g in G]
print('組',len(L),'不能裝',sk);R=multi(f'e3{q}','1011',L,n,481_000_000);c=R[0]
for r in sorted(R,key=lambda r:-r[0])[:22]: print(pr(r,c,n),f'階{rare[k(r[1][q])["inscription"]]}',full(r[1][q]),flush=True)
