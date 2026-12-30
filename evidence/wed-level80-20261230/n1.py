"""n1.py 場景：沙摩柯80級為基礎，逐格×全部可取得銘文（四～六階），兩種底：沙摩柯冥陣／孟獲冥陣；再做組合、複驗"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
import pickle
t=ARG[0];sd=520_000_000+int(t)*100_000;cards[298]['card'].update(level=80,hp=0.,attack=0.)
b,s,g,_=current(t);b=[298 if k(i)['id']==170 else i for i in b];assert '80' in full(298);print(' '.join(full(i) for i in b),INV[s],g,flush=True)
BAD={2267,2268,2269,2272,2273};mz=insid[norm('冥陣')];fj=insid[norm('反擊5')]
VS=[v for v,r in rare.items() if v and 4<=r<=6 and 2000<=v<2300 and S.get(v) and v not in BAD]
def P(nm_): return next((q for q,i in enumerate(b) if nm_ in full(i)),None)
N={x:P(x) for x in ('沙摩柯','孟獲','陳宮','祝融','馬騰','諸葛果','鞠義','王悅')};N={a:q for a,q in N.items() if q is not None}
def put(a,q,v):
    if v==k(a[q])['inscription']: return a
    if rare[v]>k(a[q])['evolve']+1: return None
    try:
        x=a[:q]+[hyp(a[q],v)]+a[q+1:];return x if ok(t,x) else None
    except AssertionError: return None
b1=put(put(b,N['孟獲'],mz),N['沙摩柯'],fj);assert b1
def desc(x): return ' '.join(f'{full(i)}' for i in x)
def run(tag,T,n,st):
    L=uniq([(b,s,g)]+[(x,s,g) for x in T]);R=multi(tag+t,t,L,n,st);return R[0],R
SL={};T=[]
for bi,a in enumerate((b,b1)):
    for nm_,q in N.items():
        for v in VS:
            x=put(a,q,v)
            if x and x!=a: SL.setdefault((bi,nm_),[]).append((v,x));T.append(x)
print('單格',len(T),flush=True);c,R=run('n1a',T,48,sd);time.sleep(10)
V=[]
for key,l in SL.items():
    d={tuple(r[1]):r[0] for r in R};l.sort(key=lambda z:-d[tuple(z[1])]);V+=[x for _,x in l[:9]]
c,R=run('n1b',V+[b1],320,sd+10_000);d={tuple(r[1]):r for r in R};top={}
for key,l in SL.items():
    l2=sorted([z for z in l if tuple(z[1]) in d],key=lambda z:-d[tuple(z[1])][0]);top[key]=[v for v,_ in l2]
    print('##',('沙摩柯冥陣底' if key[0]==0 else '孟獲冥陣＋沙反擊底'),key[1],' | '.join(f"{INV2.get(v,v) if 'INV2' in globals() else opencc.OpenCC('s2t').convert(S[v])}{100*(d[tuple(x)][0]/c[0]-1):+.1f}" for v,x in l2[:7]),flush=True)
time.sleep(10)
T=[]
keys=[x for x in N if x not in('諸葛果',)]
for bi,a in enumerate((b,b1)):
    opt=[[k(a[N[x]])['inscription']]+[v for v in top[(bi,x)] if v!=k(a[N[x]])['inscription']][:2 if x in('沙摩柯','陳宮','祝融','馬騰') else 1] for x in keys]
    for cb in itertools.product(*opt):
        x=a
        for nm_,v in zip(keys,cb):
            x=put(x,N[nm_],v)
            if not x: break
        if x: T.append(x)
print('組合',len(T),flush=True);c,R=run('n1c',T,96,sd+20_000);time.sleep(10)
F=[r[1] for r in sorted(R,key=lambda r:-r[0])[:24]]
one=[l[1] for key,_ in SL.items() for l in [next(z for z in SL[key] if z[0]==top[key][0])]]
c,R=run('n1d',F+one+[b1],2048,sd+30_000)
pickle.dump([(r[0],r[1],[full(i) for i in r[1]],r[4]) for r in R],open(OUTD+f'n1-{t}.pkl','wb'))
print('複驗2048')
for r in sorted(R,key=lambda r:-r[0]):
    ch=' '.join(f'{full(p)}→{opencc.OpenCC("s2t").convert(S[k(q)["inscription"]])}' for p,q in zip(b,r[1]) if p!=q);print(pr(r,c,2048),'低於50萬',f'{sum(v<5e5 for v in r[4])/2048:.0%}','換',sum(p!=q for p,q in zip(b,r[1])),ch or '現用隊',flush=True)
