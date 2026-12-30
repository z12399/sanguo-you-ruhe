"""全新種子複驗：python vf.py 關卡 場數 種子起點 '[[隊,兵法,起始回合],...]'（無第 4 參數＝取 pop 前幾名＋起始回合對照）。"""
from cl import *
K,n,s0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); V=[tuple(v) for v in json.loads(sys.argv[4])]
t='vf_%s_%d'%(K,s0); run(t,K,V,s0,n,chunk=8000)
for r in summary(t,show=False): print(r['j'],'%d/%d'%(r['wins'],r['n']),'±%.1f'%(100*r['ci']),fmt(r),'贏%d'%r['anywin'],team(r['team']),r['team'],flush=True)
