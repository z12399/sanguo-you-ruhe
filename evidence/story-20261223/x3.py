# 大範圍混種：從已知隊伍兩兩交叉，產生起始族群
from w4 import *
K='193_1'; R=random.Random(5); G=[list(t) for t in T.values()]+[[206,325,145,150,187,220,152,211],[206,325,39,150,187,220,152,211],[145,191,213,208,229,152,82,39],[145,213,229,211,152,82,206,39],[229,187,215,211,103,143,67,90],[5,145,191,213,220,229,100,175],[206,254,187,220,202,325,215,192]]
S=set()
while len(S)<1900:
    a,b=R.sample(G,2); t=[]
    for i in range(8):
        x=R.choice([a,b,a,b,[R.choice(P)]*8]); 
        if i<len(x) and x[i] not in t: t.append(x[i])
    while len(t)<8:
        x=R.choice(R.choice((a,b,P)))
        if x not in t: t.append(x)
    if valid(K,t): S.add((tuple(t),R.choice((8,8,11,3,5,2))))
V=[(list(t),s,3) for t,s in S]
run('x3a',K,V,77200000,12); o=sorted(summary('x3a',show=False),key=lambda r:-(8*r['wins']+0.6*12*(11-r['left'])))[:90]
run('x3b',K,[(r['team'],r['sid'],3) for r in o],77210000,96); o=sorted(summary('x3b',show=False),key=lambda r:(-r['wins'],r['left']))[:10]
for r in o[:8]: print('WIDE %4.1f%% 剩%.1f 兵%d %s'%(100*r['rate'],r['left'],r['sid'],' '.join(nm[cid(x)] for x in r['team'])),flush=True)
Path('outputs/claude-story-1222/x3seeds.json').write_text(json.dumps([(r['team'],r['sid']) for r in o]))
