from hh import *
if __name__=='__main__':
    T=teams();B=json.load(open('base.json'));easy=[g for g in T if min(B[g])>=96]
    F=json.load(open('floors.json')) if Path('floors.json').exists() else None



    for spec in sys.argv[1:]:
        n,s,l,i=spec.split(',');k=mk(n,int(s),int(l),i);J=[];L=[]
        for g,(t,sid,w) in T.items():
            J.append((t,sid,w,int(g),F[g]));L.append((g,'原隊',0));t0=[x for x in t if M.CARDS[x]['card']['id']!=ID[n]]
            for a in range(len(t0)+1):
                b=t0[:a]+t0[a+1:]
                for p in dict.fromkeys((0,1,4,a,len(b))):
                    q=b[:p]+[k]+b[p:]
                    if p<=len(b) and ok(q) and (a<len(t0) or len(t0)<8): J.append((q,sid,w,int(g),F[g]));L.append((g,'加入' if a==len(t0) else '換'+M.CARDS[t0[a]]['tw'],p+1))
        R=batch(J,30,1226_000_000,'hh-s1');o={}
        for l,j,r in zip(L,J,R): o.setdefault(l[0],[]).append((r,l[1],l[2],j))
        print('##',spec)
        for g,v in o.items():
            z=sorted(v[1:],key=lambda x:-x[0]);print(g,'原',round(v[0][0]),'｜',' '.join(f'{round(a)}({c}→{p})' for a,c,p,_ in z[:4]),'｜第2位最好',round(max([a for a,_,p,_ in z if p==2],default=-1)),'第5位最好',round(max([a for a,_,p,_ in z if p==5],default=-1)),flush=True)
        json.dump({g:[(a,c,p,j) for a,c,p,j in v] for g,v in o.items()},open(f's1-{spec}.json','w'),ensure_ascii=False)
