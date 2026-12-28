"""逐級爬升搜尋：python nh_climb.py 島號 代數。敵方等級由 LV 起，最佳隊勝率 ≥25% 就升 20 級，到 200 為止。"""
from nh import *
isl=int(sys.argv[1]); GN=int(sys.argv[2]); R=random.Random(9000+isl)
f=OUT/('s1_%d.json'%isl)
q=set(); PL=[]
for x in sorted(cards,key=lambda x:(-C(x)['card']['level'],-C(x)['card']['stars'])):
    c=C(x)['card']
    if nm[c['id']]=='马腾' or not (c['level']>=50 or int(CB[c['id']].get('Pre'))<=2 and c['stars']>=3 or x==YJ1): continue
    k=(c['id'],c['inscription'])
    if k not in q: q.add(k); PL.append(x)
CORE=[YJ,YJ1,CW,MO,JY,DX,ZC,XS,ZJ,TY,PD,LB,BS,WY,LR,HT,CR,71,103,160,165,167,44,92,122,227,116,58,175,271,188,256,52,304,205,193,82,42,110,183,158,204,231,45,217,203,202,94,195,212,32]
S0={0:[[YJ,CW,MO,JY,DX,ZC,XS,ZJ],[CW,YJ1,MO,ZC,JY,DX,ZJ,XS],[MO,TY,HT,PD,ZJ,ZC,YJ1],[YJ,92,MO,DX,ZC,XS,JY]],
 1:[[PD,TY,LB,188,ZC,XS,58],[TY,PD,271,188,MO,ZC,58],[TY,LB,PD,DX,ZC,MO,CW,JY],[58,TY,LB,PD,DX,ZC,122]],
 2:[[YJ,122,71,160,ZC,XS,DX],[YJ,CR,71,160,103,ZC,XS],[YJ,44,160,71,MO,XS,ZC],[YJ,MO,165,160,ZC,XS,71]]}
lv,g0,pop=json.loads(f.read_text()) if f.exists() else (80,0,[(a,s,g) for a in S0[isl] for s,g in ((8,3),(5,3),(3,3),(11,5))])
def L(l):
    def e(r):
        for c in r['playerinfoup']['card']: c['level']=l
    return e
def mut(t):
    a,s,g=t; a=list(a)
    for _ in range(R.choice((1,1,2,2,3))):
        o=R.random()
        if o<.3: x=a.pop(R.randrange(len(a))); a.insert(R.randrange(len(a)+1),x)
        elif o<.85:
            x=R.choice(R.choice((PL,CORE,CORE)))
            if x not in a: a[R.randrange(len(a))]=x
        elif len(a)<8:
            x=R.choice(CORE)
            if x not in a: a.insert(R.randrange(len(a)+1),x)
        elif len(a)>5: a.pop(R.randrange(len(a)))
    if R.random()<.3: s,g=R.choice((1,2,3,4,5,6,7,8,8,9,10,11)),R.choice((3,4,5,6))
    return a,s,g
def cross(p,q):
    k=R.randrange(2,6); a=list(p[0][:k])
    for x in q[0]:
        if len(a)<8 and nm[cid(x)] not in [nm[cid(y)] for y in a]: a.append(x)
    return a,p[1],p[2]
def sc(r): return 100*r['rate']+3*(12-r['left'])+.3*r['rnd']
def ev(tag,V,s0,n): run(tag,K,V,s0,n,chunk=8000,edit=L(lv)); return sorted(summary(tag,show=False),key=lambda r:-sc(r))
for g in range(g0,g0+GN):
    t0=time.time(); S={json.dumps(p):p for p in pop}
    while len(S)<600:
        p=cross(R.choice(pop),R.choice(pop)) if R.random()<.15 else mut(R.choice(pop[:4]+pop))
        if valid(K,p[0]): S.setdefault(json.dumps(p),p)
    b=100000000+isl*10000000+g*10000
    o=ev('s1_%d_%da'%(isl,g),[tuple(p) for p in S.values()],b,12)
    W={json.dumps(p):p for p in [list(p) for p in pop]+[[r['team'],r['sid'],r['gate']] for r in o[:50]]}
    o=ev('s1_%d_%db'%(isl,g),list(W.values()),b+1000,64)
    o=ev('s1_%d_%dc'%(isl,g),[(r['team'],r['sid'],r['gate']) for r in o[:12]],b+2000,192)
    pop=[(r['team'],r['sid'],r['gate']) for r in o]
    print('島%d 代%d 敵%d %.0fs'%(isl,g,lv,time.time()-t0),' ‖ '.join('%.1f%% 剩%.1f 回%.1f 破%d%% 兵%d起%d %s'%(100*r['rate'],r['left'],r['rnd'],100*r['wallbreak']/r['n'],r['sid'],r['gate'],' '.join(T_(x) for x in r['team'])) for r in o[:2]),flush=True)
    if o[0]['rate']>=.25 and lv<200: lv+=20
    f.write_text(json.dumps((lv,g+1,pop)))
