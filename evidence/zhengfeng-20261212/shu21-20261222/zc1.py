import sys,json,pickle;sys.path.insert(0,'evidence/zhengfeng-20261212')
from chain_mc import *
sys.stdout.reconfigure(encoding='utf-8')
R='蜀国路线';c=lambda *a:[f'card{i}' for i in a]
N6=c(146,192,214,209,211,82);BAO=c(146,192,214)+['card39']+c(209,211,82);CORE={62,25,157,27,75,26}
n=512;setup();st=[{27:[663,4897]}]*n
for s in range(14,21):
  r=run(f'pre{s}',R,s,[(N6,40000+s*1000+i,st[i]) for i in range(n)])
  w,cl,cc,d=score(r,CORE);print(s,f'勝{w*100:.1f} 無陣亡{sum(cl)/n*100:.1f}',d,flush=True)
  ok=[after(r[i],st[i]) for i in range(n) if cl[i]];st=resample(ok,n,s)
pickle.dump(ok,open('outputs/smash/zc-after20.pkl','wb'))
import collections
for cid in CORE:
  h=sorted(x.get(cid,[None,10**9])[1] for x in ok);print(cid,'受傷比例',round(sum(cid in x for x in ok)/len(ok),3),'最低',h[0],'5%',h[len(h)//20],'中位',h[len(h)//2])
