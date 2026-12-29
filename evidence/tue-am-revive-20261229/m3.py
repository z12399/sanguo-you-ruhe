_s=open('E:/sanguo-you-ruhe/outputs/bw28/m1.py',encoding='utf8').read().split("n=1024;L=[]")[0];exec(_s)
c1=b[0];zh,sc=b[1],b[2];nh,zj,pd,lr=b[3],b[4],b[5],b[6]
T=[[c,zh,sc]+list(p) for c in (c1,caoren) for N in (nh,nh2) for p in itertools.permutations([N,zj,pd,lr])]
L=[(x,8,g) for x in T for g in (31,33)]
R=rank('m3a','1001',L,48,471_000_000)
for r in R[:8]: print('初篩',round(r[0]),r[3],' '.join(full(i) for i in r[1]),flush=True)
V=uniq([(b,3,4),(b,8,31),([caoren,zh,sc,nh2,pd,lr,zj],8,31),([c1,zh,sc,nh2,pd,lr,zj],8,31),([c1,zh,sc,nh,pd,lr,zj],8,31),([c1,zh,sc,nh2,zj,pd,lr],8,31)]+[r[1:4] for r in R[:8]])
V=uniq(V+[(x,3,4) for x,_,_ in V]);n=768
Q=rank('m3b','1001',V,n,472_000_000);c=next(r for r in Q if r[1]==b and r[2]==3)
for r in Q:
    d=[p-q for p,q in zip(r[4],c[4])];v=sorted(r[4]);print(f'{r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}%±{196*statistics.pstdev(d)/n**.5/statistics.mean(c[4]):.1f} 傷{statistics.mean(v):.0f} P10 {v[n//10]} {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
