from lib import *
import glob
for kk in ('194','195'):
    a=raw(kk+'_1'); b=raw('193_2'); a['playerinfoup']['level']=120; a['playerinfoup']['name']='tower-%s-2'%kk
    for c in a['playerinfoup']['card']: c['level']=220
    a['specialinfo']['listvictoryconditon']=b['specialinfo']['listvictoryconditon']; RAW[kk+'_2']=a
def pops(k,i,n): return [(a,s,3 if s else 0) for a,s in json.loads((OUT/('y%s_%s_pop.json'%(k,i))).read_text())[:n]]
part=int(sys.argv[1])
if part==0:
    A=[206,325,145,150,187,220,152,211]; J=[('193_1',pops('193_1','3',1)+pops('193_1','1',1)+[(A,8,3)]+[([206,325,39,150,187,220,152,211],8,3)],2048)]
    a,s,g=pops('193_1','3',1)[0]; J.append(('193_1',[(t,8,g) for t in (a,A) for g in (4,5,6)],512))
else: J=[('194_2',pops('194_2','1',2),2048),('195_2',pops('195_2','1',2),2048)]
for i,(k,V,n) in enumerate(J):
    t='x5_%s_%d'%(k,i); run(t,k,V,79000000,n)
    for r in summary(t,show=False): print('VER',k,'%d/%d=%.1f%%±%.1f 起%d 兵%d 統%d %s %s'%(r['wins'],r['n'],100*r['rate'],100*r['ci'],r['gate'],r['sid'],cost(r['team']),r['team'],team(r['team'])),flush=True)
