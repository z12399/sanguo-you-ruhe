"""合併後直攻 200 級：170 級初篩（勝率較高、雜訊小），200 級定名次。python nh_200.py 島號 代數 種子島,…"""
import sys
from nh import *
A=sys.argv[1:]; sys.argv=['s1','0','0']      # 借用 s1 的卡池、變異與評分（代數 0＝不搜尋）
import nh_climb as s1
from nh_climb import *
isl,GN=int(A[0]),int(A[1]); src=A[2].split(',')
R=s1.R=random.Random(7000+isl); f=OUT/('s2_%d.json'%isl); LVP=int(os.environ.get('LVP','170'))
if f.exists(): g0,pop=json.loads(f.read_text())
else:
    g0=0; pop=[]
    for q in src:
        for t in json.loads((OUT/('s1_%s.json'%q)).read_text())[2][:int(os.environ.get('TOPK','6'))]:
            if t[:1] not in [p[:1] for p in pop]: pop.append(t)
def ev2(tag,V,s0,n,l): run(tag,K,[tuple(v) for v in V],s0,n,chunk=8000,edit=L(l) if l!=200 else None); return sorted(summary(tag,show=False),key=lambda r:-sc(r))
T3=lambda r:[r['team'],r['sid'],r['gate']]
for g in range(g0,g0+GN):
    t0=time.time(); S={json.dumps(p[0]):p for p in pop}
    while len(S)<500:
        p=cross(R.choice(pop),R.choice(pop)) if R.random()<.2 else mut(R.choice(pop[:4]+pop))
        if valid(K,p[0]): S.setdefault(json.dumps(p[0]),p)
    b=400000000+isl*1000000+g*10000
    o=ev2('s2_%d_%da'%(isl,g),S.values(),b,16,LVP)
    W={json.dumps(p[0]):list(p) for p in list(pop)+[T3(r) for r in o[:40]]}
    o=ev2('s2_%d_%db'%(isl,g),W.values(),b+1000,96,LVP); t170={json.dumps(r['team']):r['rate'] for r in o}
    o=ev2('s2_%d_%dc'%(isl,g),[T3(r) for r in o[:12]],b+2000,384,200)
    o.sort(key=lambda r:-(3*r['rate']+t170[json.dumps(r['team'])]))
    pop=[T3(r) for r in o]; f.write_text(json.dumps((g+1,pop)))
    print('S2島%d 代%d %.0fs'%(isl,g,time.time()-t0),' ‖ '.join('%.1f%%(170級%.0f%%) 剩%.1f 兵%d起%d 統%d %s'%(100*r['rate'],100*t170[json.dumps(r['team'])],r['left'],r['sid'],r['gate'],cost(r['team']),' '.join(T_(x) for x in r['team'])) for r in o[:3]),flush=True)
