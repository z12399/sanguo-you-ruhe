from st import *
import st
T=dict(T1=[145,213,229,211,152,82,150,39],T2=[145,213,211,152,39,229,82,206],T3=[206,145,150,187,220,152,325,211],T4=[145,191,213,208,229,82],T5=[145,191,213,208,229,152,82],T6=[229,213,145,211,90,226,150,67],T7=[229,213,145,211,152,67,150,98],T8=[145,213,229,211,50,82],T9=[145,191,213,211,32,229,142,82],T10=[152,145,191,213,187,229,82,192],T11=[206,220,150,90,82,187,145,210],T12=[206,187,202,87,215,61,204,192],T13=[82,145,191,213,111,229,122],T14=[145,191,213,208,150,82,100,189])
def sids(k,full=False): return [0] if need(k)[0]==7 else ([8,11,4,2,5] if full else [8,11])
def top(tag,k=8,show=True,seat=True):
    out=summary(tag,show=False)
    out.sort(key=lambda r:(-r['wins'],r['left'],-r['rnd']))
    if show:
        print('##',tag,'n=%d V=%d'%(out[0]['n'],len(out)),'基準',[ (r['wins'],r['anywin']) for r in out if r['j']==0])
        for r in out[:k]: print('  v%d %d/%d=%.1f%% 勝%d 剩敵%.2f 回%.1f 兵%d起%d 統%d %s %s'%(r['j'],r['wins'],r['n'],100*r['rate'],r['anywin'],r['left'],r['rnd'],r['sid'],r['gate'],cost(r['team']),r['team'],' '.join(nm[cid(x)] for x in r['team'])))
        sys.stdout.flush()
    return out
def neigh(b,k,pool,s,g,swaps=True,moves=True):
    V=[(b,s,g)];seen={tuple(b)}
    def add(c):
        if tuple(c) not in seen and valid(k,c): seen.add(tuple(c));V.append((c,s,g))
    if moves:
        for j in range(len(b)):
            for h in range(len(b)):
                if j!=h: c=b[:];c.insert(h,c.pop(j));add(c)
    if swaps:
        for j in range(len(b)):
            for x in pool:
                if x not in b: add(b[:j]+[x]+b[j+1:])
        if len(b)<8:
            for x in pool:
                if x not in b:
                    for j in (0,len(b)//2,len(b)): add(b[:j]+[x]+b[j:])
    return V
