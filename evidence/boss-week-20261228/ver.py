"""ver.py 場景[F]…：全新種子 2,048 場複驗：現用隊 vs 掃描前三名，成對比較"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
import math
for t0_ in ARG:
    t=t0_[:4];b,s,g,l=current(t);W=json.load(open(OUTD+f'sw-{t0_}.json',encoding='utf8'));L=[(b,s,g)];seen=set()
    for w_ in W:
        a=[x[0] for x in w_['team']];q=(tuple(a),w_['sid'])
        if q in seen: continue
        seen.add(q);L.append((a,w_['sid'],w_['gate']))
        if len(L)==4: break
    L=uniq(L);R=rank('v'+t0_,t,L,2048,320_000_000+int(t)*10000);c=next(r for r in R if r[1]==b and r[2:4]==(s,g));mc=mult(t,b)
    print(f'## {t0_} 現用 {c[0]:.0f} 分 {INV[s]}{g}',flush=True);o=[]
    for r in R:
        d=[x*mult(t,r[1])/100-y*mc/100 for x,y in zip(r[4],c[4])];ci=1.96*statistics.stdev(d)/math.sqrt(len(d)) if any(d) else 0;v=sorted(r[4])
        print(f'   {r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}%±{100*ci/c[0]:.1f} 傷{statistics.mean(v)/1e4:.1f}萬 P10 {v[204]/1e4:.0f} 中位 {v[1024]/1e4:.0f} x{mult(t,r[1]):.2f} 統率{sum(cards[i]["cost"] for i in r[1])} {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
        o.append(dict(score=r[0],pct=100*(r[0]/c[0]-1),ci=100*ci/c[0],dmg=statistics.mean(v),p10=v[204],med=v[1024],mult=mult(t,r[1]),cost=sum(cards[i]["cost"] for i in r[1]),sid=r[2],gate=r[3],team=[[i,full(i)] for i in r[1]]))
    json.dump(o,open(OUTD+f'ver-{t0_}.json','w',encoding='utf8'),ensure_ascii=False)
