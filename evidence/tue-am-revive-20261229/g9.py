exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
b,_,_,_=current('1011');n=512;tt=pick2('南華','推拿5');b2=[tt if t2s(nmi(i))=='南华' else i for i in b]
R=multi('g9','1011',[(b,11,5),(b,8,31),(b,8,34),(b,3,60),(b2,8,31)],n,503_000_000);c=R[0]
for r in R:
    v=r[4];print(pr(r,c,n),f'中位{statistics.median(v)/1e4:.0f} 低於500萬 {sum(x<5e6 for x in v)/n:.0%}',full(r[1][3]))
    if r[2]==8: print('   逐場差%',[round(100*(p/q-1)) for p,q in zip(v[:20],c[4])])
