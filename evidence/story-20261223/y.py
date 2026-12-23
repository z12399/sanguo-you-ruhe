from w4 import *
from concurrent.futures import ThreadPoolExecutor as TP
K=os.environ['STG']
for kk in ('194','195'):
    a=raw(kk+'_1'); b=raw('193_2')
    a['playerinfoup']['level']=120; a['playerinfoup']['name']='tower-%s-2'%kk
    for c in a['playerinfoup']['card']: c['level']=220
    a['specialinfo']['listvictoryconditon']=b['specialinfo']['listvictoryconditon']; RAW[kk+'_2']=a
ZERO=need(K)[0]==7
R=random.Random(int(sys.argv[1])); TAG='y%s_'%K+sys.argv[1]; G0,G1=int(sys.argv[2]),int(sys.argv[3]); KEEP=int(sys.argv[4]) if len(sys.argv)>4 else 0
bad={'马腾','关羽魔'}
POOL=[x for x in cards if nm[cid(x)] not in bad and (C(x)['card']['level']>=50 or pre(x)<=1)]
q=set(); PL=[]
for x in sorted(POOL,key=lambda x:-C(x)['card']['level']):
    k=(cid(x),C(x)['card']['inscription'])
    if k not in q: q.add(k); PL.append(x)
WALL=[111,175,204,100,232,220,61,71]; FAST=[x for x in PL if pre(x)<=1]; TOP=[x for x in P if x in PL]
def mut(t,s):
    t=list(t)
    for _ in range(R.choice((1,2,2,3))):
        o=R.random()
        if o<.35 and len(t)>1: x=t.pop(R.randrange(len(t))); t.insert(R.randrange(len(t)+1),x)
        elif o<.9:
            x=R.choice(R.choice((PL,TOP,TOP,FAST,WALL))); i=R.randrange(len(t))
            if x not in t: t[i]=x
        elif len(t)<8: t.insert(R.randrange(len(t)+1),R.choice(TOP))
        else: t.pop(R.randrange(len(t)))
    if ZERO: s=0
    elif R.random()<.25: s=R.choice((3,8,11,2,5,4,10))
    return tuple(t),s
def sc(r): return (r['wins']/r['n'])*100+0.6*(11-r['left'])
def par(tag,V,s0,n):
    h=(len(V)+1)//2
    with TP(int(os.environ.get("TH","2"))) as e: list(e.map(lambda a:run(a[0],K,a[1],s0,n),[(tag+'_0',V[:h]),(tag+'_1',V[h:])]))
    return sorted([q for h in ('_0','_1') if (OUT/(tag+h)/'done.json').exists() for q in summary(tag+h,show=False)],key=lambda r:-sc(r))
f=OUT/(TAG+'_pop.json')
pop=[(tuple(a),q) for a,q in json.loads(f.read_text())] if f.exists() else [(tuple(a),q) for a,q in json.loads(os.environ['SEEDS'])]
for g in range(G0,G1):
    t0=time.time(); S=set(pop); 
    while len(S)<int(os.environ.get("NM","1100")):
        a,s=mut(*R.choice(pop[:3]+pop))
        if (a,s) not in S and (not KEEP or KEEP in a[:3]) and valid(K,a): S.add((a,s))
    b=73000000+int(sys.argv[1])*1000000+g*10000
    o=par('%s_%da'%(TAG,g),[(list(a),s,3 if s else 0) for a,s in S],b,16)
    W=list(dict.fromkeys(pop+[(tuple(r['team']),r['sid']) for r in o[:60]]))
    o=par('%s_%db'%(TAG,g),[(list(a),s,3 if s else 0) for a,s in W],b+1000,96)
    o=par('%s_%dc'%(TAG,g),[(r['team'],r['sid'],3 if r['sid'] else 0) for r in o[:12]],b+2000,384)
    pop=[(tuple(r['team']),r['sid']) for r in o[:10]]; f.write_text(json.dumps(pop))
    print('GEN',K,g,'%.0fs'%(time.time()-t0))
    for r in o[:4]: print('  %4.1f%%±%.1f 剩%.1f 回%.1f 兵%d 統%d %s'%(100*r['rate'],100*r['ci'],r['left'],r['rnd'],r['sid'],cost(r['team']),' '.join(nm[cid(x)] for x in r['team'])))
    sys.stdout.flush()
