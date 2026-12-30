"""mg.py：一批內每隊各自帶兵法與起始回合"""
_s=open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0];exec(_s)
RUN_SRC=RUN_SRC.replace("['id']=s;","['id']=SIDL[j][0];")
assert 'SIDL' in RUN_SRC
def multi(tag,t,L,n,start):
    out=[];ch=9000//n
    for q in range(0,len(L),ch):
        P_=L[q:q+ch];w.__dict__['SIDL']=[(s,g) for _,s,g in P_];tpl=SC[t][0];SC[t]=(tpl,3,'SIDL[j][1]',P_[0][0])
        import hashlib;h=hashlib.md5(json.dumps([list(map(str,x)) for x in P_]).encode()).hexdigest()[:8]
        bat()
        for (a,s,g),(_,v,e) in zip(P_,go(f'{tag}_{q}_{h}',t,[x[0] for x in P_],n,start)): out.append((statistics.mean(v)*mult(t,a)/100,a,s,g,v,statistics.mean(e)))
    return out
def pick2(name,suf,pool=None): return next(i for i in (pool or POOL) if t2s(nmi(i))==t2s(name) and full(i).endswith(suf))
def pr(r,c,n):
    d=[p-q for p,q in zip(r[4],c[4])];v=sorted(r[4])
    return f'{r[0]:.0f} {100*(r[0]/c[0]-1):+.1f}%±{196*statistics.pstdev(d)/n**.5/statistics.mean(c[4]):.1f} 傷{statistics.mean(v)/1e4:.1f}萬 P10 {v[n//10]/1e4:.0f} 終{r[5]:.1f} {INV[r[2]]}{r[3]}'
