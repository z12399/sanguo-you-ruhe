exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
import math
t0_,frm,to=ARG[0],ARG[1],ARG[2];sw=ARG[3] if len(ARG)>3 else None
t=t0_[:4];w_=json.load(open(OUTD+f'sw-{t0_}.json',encoding='utf8'))[0];a=[x[0] for x in w_['team']];s,g=w_['sid'],w_['gate']
q=next(j for j,i in enumerate(a) if full(i).startswith(frm))
src=a[q] if not sw else next(i for i in POOL if full(i)==sw)
x=a[:q]+[hyp(src,insid[norm(to)])]+a[q+1:]
A=[(a,s,g),(x,s,g)];b,s0,g0,_=current(t);A=uniq([(b,s0,g0)]+A);n=2048
R=rank('q6'+t0_+str(q),t,A,n,450_000_000+int(t)*10000);c=next(r for r in R if r[1]==a);mc=mult(t,a)
for r in R:
    d=[p*mult(t,r[1])/100-y*mc/100 for p,y in zip(r[4],c[4])];print(t0_,f'{r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}%±{196*statistics.pstdev(d)/n**.5/c[0]:.1f} 傷{statistics.mean(r[4])/1e4:.0f}萬 P10 {sorted(r[4])[204]/1e4:.0f} x{mult(t,r[1]):.2f} {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
