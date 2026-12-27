"""七階贏的那一格，換成 1～6 階裡最好的會怎樣（拿得到的才算）。alt.py 目標 卡名,卡名 場數"""
import sys
ARG_=sys.argv[1:];sys.argv=['x','scan','4']
exec(open('E:/sanguo-you-ruhe/outputs/b27/w7.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
t,who,n=ARG_[0],ARG_[1].split(','),int(ARG_[2]);seven=ARG_[3].split(',') if len(ARG_)>3 else []
X,sid,gate,l=base(t);b=X[-1][1];SC[t]=(SC[t][0],sid,gate,b);NO=(2267,2268,2269,2272,2273);G=[('現用',b)]
for q,c in enumerate(b):
    if t2s(nmi(c)) not in who: continue
    for v in rare:
        if rare[v]<int(os.environ.get('LOW','1')) or v in conf[k(c)['id']] or v in NO or rare[v]==8 or v==k(c)['inscription'] or rare[v]==7 and t2s(S.get(v,'')).rstrip('#') not in seven: continue
        a=b[:q]+[hyp(c,v,None if k(c)['evolve']>=5 or rare[v]<6 else 70)]+b[q+1:]
        if valid(a): G.append((f'{nmi(c)}→{S.get(v)} {rare[v]}階',a))
bat();R=go('alt'+t+str(len(G)),t,[a for _,a in G],n,170_000_000+int(t)*1000);v0=R[0][1];r0=statistics.mean(v0);print('##',t,l['name'],f'{len(G)} 種 現用 {r0/1e4:.1f} 萬')
for x,g,v in sorted([(statistics.mean(v),g[0],v) for g,(_,v,_) in zip(G,R)],reverse=True)[:14]:
    d=[p-o for p,o in zip(v,v0)];print(f'   {x/1e4:.1f} 萬 {100*(x/r0-1):+.1f}% ±{100*1.96*statistics.stdev(d)/len(d)**.5/r0 if any(d) else 0:.1f} {g}')
