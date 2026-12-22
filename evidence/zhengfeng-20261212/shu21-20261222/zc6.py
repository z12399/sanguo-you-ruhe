import sys;sys.path.insert(0,'outputs/smash');from zc2 import *
if __name__=='__main__':
  n=256;st=[{}]*n;A={'原順序':(T,L,P,D,N,H),'華佗第4':(T,L,P,H,D,N)}
  for s in range(26,33):
    rs=run(f'g{s}',R,s,[(c(*v),s*5000+i,st[i]) for v in A.values() for i in range(n)]);best=None
    for j,k in enumerate(A):
      r=rs[j*n:j*n+n];w,cl,cc,d=score(r,CORE);print(s,k,f'勝{w*100:.1f} 無陣亡{sum(cc)/n*100:.1f}±{ci(sum(cc)/n,n):.1f}',d,flush=True)
      if best is None or sum(cc)>best[0]:best=(sum(cc),[after(r[i],st[i]) for i in range(n) if cc[i]])
    if best[0]<n*.1:break
    st=resample(best[1],n,s)
