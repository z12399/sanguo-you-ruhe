from w4 import *
import w2
part=int(sys.argv[1]); K='193_1'
TT=[([206,325,145,150,187,220,152,211],8),([206,325,39,150,187,220,152,211],8),([206,187,82,145,220,150,229,90],8)]
V=[(t,s,3) for t,s in TT]; seen=set()
for t,s in TT[:2] if part==0 else TT[2:]+TT[:1]:
    for f in (5,65):
        for d in range(8):
            c=t[:d]+t[d+1:]
            for p in range(8):
                q=c[:p]+[f]+c[p:]
                if tuple(q) not in seen and valid(K,q): seen.add(tuple(q)); V.append((q,s,3))
run('x2_%d'%part,K,V,77000000,40)
o=sorted(summary('x2_%d'%part,show=False),key=lambda r:(-r['wins'],r['left']))[:14]
W=[(t,s,3) for t,s in TT[:1]]+[(r['team'],r['sid'],3) for r in o]
run('x2b_%d'%part,K,W,77100000,320)
for r in sorted(summary('x2b_%d'%part,show=False),key=lambda r:-r['wins'])[:7]: print('  %4.1f%%±%.1f 剩%.1f 回%.1f 統%d %s'%(100*r['rate'],100*r['ci'],r['left'],r['rnd'],cost(r['team']),' '.join(nm[cid(x)] for x in r['team'])))
