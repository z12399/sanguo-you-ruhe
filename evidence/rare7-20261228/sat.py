import sys
sys.argv=['x','scan','4']
exec(open('E:/sanguo-you-ruhe/outputs/b27/w7.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:"))
t='1100';X,sid,gate,l=base(t);b=X[0][1];SC[t]=(SC[t][0],sid,gate,b)
v5=lambda n,c,r=None:next(v for v in rare if t2s(S.get(v) or '')==n and v not in conf[k(c)['id']] and (r is None or rare[v]==r))
q=[t2s(nmi(i)) for i in b].index('宋朝');z=[t2s(nmi(i)) for i in b].index('南华');P=lambda q,c:b[:q]+[c]+b[q+1:]
s3=237;G=[('現用（宋朝5★豪氣）',b),('宋朝5★補刀',P(q,hyp(b[q],v5('补刀',b[q]),None))),('宋朝5★雷咒5',P(q,hyp(b[q],v5('雷咒5',b[q]),None)))]
for lv in(60,70): G.append((f'第二張宋朝3★{lv} 補刀',P(q,hyp(s3,v5('补刀',s3),lv))))
G.append(('第二張宋朝3★70 雷咒5',P(q,hyp(s3,v5('雷咒5',s3),70))));G.append(('南華推拿5那張裝飛軍',P(z,hyp(230,v5('飞军#',230),None))))
G=[g for g in G if valid(g[1])];R=go('sat3',t,[a for _,a in G],400,220_000_000);r0=statistics.mean(R[0][1])
for (n,a),(_,v,_) in zip(G,R): d=[x-y for x,y in zip(v,R[0][1])];s=sorted(v);print(f'   {statistics.mean(v)/1e4:.0f} 萬 {100*(statistics.mean(v)/r0-1):+.0f}% ±{196*statistics.stdev(d)/20/r0 if any(d) else 0:.0f} P10 {s[40]/1e4:.0f} {n}')
