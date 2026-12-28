exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
N=lambda i:t2s(nmi(i));lu=next(i for i in cards if i<400 and N(i)=='鲁肃' and '多重' in S.get(k(i)['inscription'],''));tn=insid[norm('推拿5')]
print(full(lu),'可裝推拿5' if tn not in conf[k(lu)['id']] else '不能裝',full(hyp(lu,tn)))
t=ARG[0];w_=json.load(open(OUTD+f'ver-{t}.json',encoding='utf8'))[0];a=[x[0] for x in w_['team']];s,g=w_['sid'],w_['gate'];lt=hyp(lu,tn)
L=[(a,s,g)]
if t=='1010':
    b=a[:-1]
    for c in (lu,lt):
        for q in (5,6,7):
            for s2,g2 in((2,5),(2,4),(7,4),(7,3),(11,5)): x=b[:];x.insert(q,c);L.append((x,s2,g2))
else:
    q=a.index(lu)
    for s2,g2 in((7,4),(7,3),(2,5),(2,4),(11,5)): L.append((a[:q]+[lt]+a[q+1:],s2,g2));x=a[:q]+a[q+1:];L.append((x+[lt],s2,g2))
L=uniq(L);R=rank('q3a'+t,t,L,128,430_000_000);F=[(a,s,g)]
for c in((lu,lt) if t=='1010' else (lt,)): F+=[r[1:4] for r in R if c in r[1]][:2]
R=rank('q3b'+t,t,uniq(F),2048,431_000_000);c=next(r for r in R if r[1]==a and r[2:4]==(s,g))
for r in R: print(f'{t} {r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}% 傷{statistics.mean(r[4])/1e4:.0f}萬 x{mult(t,r[1]):.2f} {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
