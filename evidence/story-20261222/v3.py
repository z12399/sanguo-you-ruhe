from lib import *
a=load('f182_2_0a')  # 確認檔案存在
import re,glob
best=[]
for t in sorted(glob.glob('f182_2_*c') or [p.name for p in OUT.glob('f182_2_*c')]):
    for r in summary(t,show=False): best.append((r['wins'],r['team'],r['sid']))
best.sort(key=lambda x:-x[0]); T=[]
for w,b,s in best:
    if (b,s) not in T: T.append((b,s))
T=T[:3]
run('g3','182_2',[(b,s,g) for b,s in T for g in (3,4,5,6)],52000000,384)
o=summary('g3',show=False); print([(r['gate'],r['wins'],r['anywin']) for r in o])
V=[]
for i in range(len(T)):
    m=max(o[i*4:i*4+4],key=lambda r:r['wins']); V.append((m['team'],m['sid'],m['gate']))
run('v3','182_2',V,53000000,2048); 
for r in summary('v3',show=False): print('%.1f%%±%.1f 勝%d 達標%d 兵%d起%d 統%d %s'%(100*r['rate'],100*r['ci'],r['anywin'],r['wins'],r['sid'],r['gate'],cost(r['team']),team(r['team'])))
