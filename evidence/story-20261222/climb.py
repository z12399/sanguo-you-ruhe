from lib import *
P=[145,213,191,208,229,152,82,211,150,39,206,187,220,61,325,90,67,98,32,210,192,202,215,204,111,122,203,193,189,188,277,52,103,232,81,144,45,73,69,149,140,49,175,87,8,100,109,119,226,142,44,57,231,94,95,115,143]
FAC={0:[211,217,229,158,122,203,58,64,86,103,109,114,118,174,196,42,110,35,51,59,66,71,81,95,194,231,74],1:[],
2:[119,151,179,187,192,202,204,215,226,47,92,94,101,104,125,139,220,254,258,277,325,27,52,54,57,61,76,87,8,113,206,176,46,75],
3:[145,213,111,120,13,144,150,188,189,191,193,208,210,212,219,45,60,82,224,317,100,106,116,163,165,190,200,221,280,55,73,78,83,90,230]}
def pool(k):
    t=need(k)[0]; return FAC[t-8] if t in(8,10,11) else ([68,115,154,1]+[x for x in cards if fac[cid(x)]==1 and cards[x]['card']['level']>=58 and x not in(91,)] if t==9 else P)
def ev(tag,k,V,start,n,keep):
    run(tag,k,V,start,n); o=summary(tag,show=False)
    o.sort(key=lambda r:(-r['wins'],r['left'],-r['rnd'])); return o[:keep]
def line(r): return '%d/%d=%.1f%% 勝%d 剩敵%.2f 回%.1f 兵%d起%d 統%d %s %s'%(r['wins'],r['n'],100*r['rate'],r['anywin'],r['left'],r['rnd'],r['sid'],r['gate'],cost(r['team']),r['team'],' '.join(nm[cid(x)] for x in r['team']))
def climb(name,k,seeds,sid,rounds=3,s0=42000000):
    g=3
    ss=sids(k) if sid is None else sid
    V=[(b,s,g if s else 0) for b in seeds for s in ss if valid(k,b)]
    o=ev(name+'_s',k,V,s0,64,4); print('##',name,k,need(k)); 
    for r in o: print('  種子',line(r),flush=True)
    c=o[0]
    for q in range(rounds):
        V=[(c['team'],c['sid'],c['gate'])]
        for r in o[:1]: V=neigh(r['team'],k,pool(k),r['sid'],r['gate'])
        a=ev('%s_%da'%(name,q),k,V,s0+1000*(q*3+1),16,40)
        W=[(c['team'],c['sid'],c['gate'])]+[(r['team'],r['sid'],r['gate']) for r in a if r['team']!=c['team']]
        a=ev('%s_%db'%(name,q),k,W,s0+1000*(q*3+2),48,10)
        W=[(c['team'],c['sid'],c['gate'])]+[(r['team'],r['sid'],r['gate']) for r in a if r['team']!=c['team']]
        o=ev('%s_%dc'%(name,q),k,W,s0+1000*(q*3+3),256,4)
        print(' 輪%d'%q,len(V))
        for r in o[:3]: print('   ',line(r),flush=True)
        if o[0]['team']==c['team']: break
        c=o[0]
