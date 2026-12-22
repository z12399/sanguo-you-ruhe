import sys;sys.path.insert(0,'outputs/smash');from zc2 import *
if __name__=='__main__':
  setup();ok=pickle.load(open('outputs/smash/zc-after20.pkl','rb'));n=512;st0=resample(ok,n,4)
  N6=(T,L,P,D,N,H);paths={'原隊':N6,'鮑第4':(T,L,P,B,D,N,H),'華4':(T,L,P,H,D,N)}
  S={};cum={}
  rs=run('f21',R,21,[(c(*v),76000+i,st0[i]) for v in paths.values() for i in range(n)])
  for j,k in enumerate(paths):
    r=rs[j*n:j*n+n];w,cl,cc,d=score(r,CORE);cum[k]=sum(cc)/n
    a=[after(r[i],st0[i]) for i in range(n) if cc[i]];[x.pop(108,0) for x in a];S[k]=resample(a,n,5)
    print(21,k,f'主隊無陣亡{cum[k]*100:.1f}','殘血',{q:(round(sum(q in x for x in a)/len(a)*100),sorted(x[q][1] for x in a if q in x)[len([1 for x in a if q in x])//2]) for q in CORE if any(q in x for x in a)},flush=True)
  for s in range(22,27):
    arm={'N6':N6,'華4':(T,L,P,H,D,N)}
    cs=[(c(*v),s*4000+i,S[k][i]) for k in paths for v in arm.values() for i in range(n)]
    rs=run(f'f{s}',R,s,cs);j=0
    for k in paths:
      for a in arm:
        r=rs[j*n:j*n+n];j+=1;w,cl,cc,d=score(r,CORE)
        if a=='N6':
          cum[k]*=sum(cc)/n;ok=[after(r[i],S[k][i]) for i in range(n) if cc[i]]
          if ok:S[k]=resample(ok,n,s)
        print(s,f'21用{k}',a,f'勝{w*100:.1f} 主隊無陣亡{sum(cc)/n*100:.1f}',f'累積{cum[k]*100:.1f}' if a=='N6' else '',d,flush=True)
