from c303 import *
def H(ins,st,cst=2):
    k=hyp(169,ins);x=json.loads(json.dumps(M.CARDS[k]));x['cost']=20+cst;x['card']['stars']=st;x['card']['uid']=9169;n=f'L{ins}_{st}';M.CARDS[n]=x;return n
R0=[z for z in T0 if z!='card220'];J=[];L=[]
for st in(1,2,3,4,5):
    J.append(([H(2201,st)]+R0,5,5,303,120));L.append(f'神速{st}★')
for n,i in(('豪氣',2200),('重生5',2164),('假死5',2205),('還魂',2208),('堅韌',2212)): J.append(([H(i,5)]+R0,5,5,303,120));L.append(n+'5★')
J.append(([H(0,5,0)]+R0,5,5,303,120));L.append('無銘文5★');J.append((T0,5,5,303,120));L.append('現用')
R=M.batch(J,150,1_040_000_000)
for l,r in zip(L,R):print(l,round(r[0]/1.5))
J=[];L=[];k=H(2201,5)
for g in('301','302'):
    t,s,w,_=teams()[g];J.append((t,s,w,int(g),120));L.append((g,'現用'))
    for r in [(a,) for a in t]+list(itertools.combinations(t,2)):
        q=[k]+[z for z in t if z not in r]
        if cost(q)<=166:J.append((q,s,w,int(g),120));L.append((g,'-'+'、'.join(M.CARDS[z]['tw'] for z in r)))
R=M.batch(J,40,1_041_000_000)
F=[]
for g in('301','302'):
    v=sorted([(r[0]*2.5,l[1],j) for l,r,j in zip(L,R,J) if l[0]==g and l[1]!='現用'],key=lambda a:-a[0]);print(g,[a[:2] for a in v[:4]]);t,s,w,_=teams()[g];F+=[(g,'現用',(t,s,w)),(g,'凌操'+v[0][1],v[0][2][:3])]
R=M.batch([(*j,int(g),f) for g,_,j in F for f in(80,100,120,150)],200,1_042_000_000)
for i,(g,n,j) in enumerate(F):print(g,n,[r[0]/2 for r in R[i*4:i*4+4]],nm(j[0]),j[1:])
