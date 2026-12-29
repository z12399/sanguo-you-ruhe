exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
b,s0,g0,_=current('1011');print(' '.join(full(i) for i in b),INV[s0],g0);n=22;tt=pick2('南華','推拿5')
for lab_,a in (('豪氣',b),('推拿',[tt if t2s(nmi(i))=='南华' else i for i in b])):
    L=[(a,11,5),(b,11,5),(a,3,60)]+[(a,s,g) for s in range(1,12) for g in range(3,40)]
    R=multi('e1'+('a' if a==b else 'b'),'1011',L,n,480_000_000);c=R[1];print('##',lab_);print(' 本隊淨化5',pr(R[0],c,n));print(' 不放',pr(R[2],c,n))
    for r in sorted(R[3:],key=lambda r:-r[0])[:14]: print('  ',pr(r,c,n),flush=True)
    for s in (8,11): print(INV[s],' '.join(f'{r[3]}:{100*(r[0]/c[0]-1):+.0f}' for r in R[3:] if r[2]==s))
