"""m1.py：週二早 手操復生第 N 回合 vs 石膚自動／不放兵法"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
import math
b,s0,g0,_=current('1001');print(' '.join(full(i) for i in b),s0,g0,{v:kk for kk,v in INV.items()} if 0 else INV)
S0=SIDN
old=json.load(open(OUTD+'m1old.json')) if os.path.exists(OUTD+'m1old.json') else None
f=lambda n,st,lv,ins:pick(n,st,lv,ins)
caoren=next(i for i in POOL if t2s(nmi(i))=='曹仁' );nh2=next(i for i in POOL if t2s(nmi(i))=='南华' and full(i).endswith('推拿5'))
o=[caoren,b[1],b[2],nh2,b[5],b[6],b[4]]
n=1024;L=[]
for a in (b,o):
    for s,g in [(3,4),(11,3),(0,4) ,(8,29),(8,30),(8,31),(8,32),(8,33),(8,34),(3,31)]: L.append((a,s or 3,g if s else 60))
R=rank('m1',"1001",L,n,470_000_000);D={(tuple(r[1]),r[2],r[3]):r for r in R}
for a in (b,o):
    print(' '.join(full(i) for i in a));c=D[tuple(a),3,4]
    for x,s,g in L:
        if x!=a: continue
        r=D[tuple(a),s,g];d=[p-q for p,q in zip(r[4],c[4])];v=sorted(r[4])
        print(f'  {INV[s]}{g} {statistics.mean(v):.0f} {100*(statistics.mean(v)/statistics.mean(c[4])-1):+.1f}%±{196*statistics.pstdev(d)/n**.5/statistics.mean(c[4]):.1f} P10 {v[n//10]} P50 {v[n//2]} P90 {v[-n//10]} 贏石膚 {sum(q>0 for q in d)/n:.0%}',flush=True)
