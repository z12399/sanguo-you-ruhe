from w4 import *
ins={}
for x in cards:
    i=C(x)['card']['inscription']; 
    if i: ins.setdefault(SK.get(i),i)
print({k:v for k,v in ins.items() if k in('神速','假死5','重生5','传送','冥阵','豪气','护盾5','还魂','幻化!','缓速','多重5')}, C(5))
T=[145,191,213,220,229,100,175]
V=[([5]+T,3,3)]
for lv in (1,60):
    if lv>1: V.append(([hyp('YF%d'%lv,5,8,level=lv)]+T,3,3))
    for n in ('神速','假死5','重生5','传送','冥阵','缓速','还魂'):
        if n in ins and ins[n] not in conf.get(cid(5),()): V.append(([hyp('YF%d%s'%(lv,n),5,9,level=lv,inscription=ins[n])]+T,3,3))
run('w8',K,V,71400000,512)
for r in summary('w8',show=False): print('  %4.1f%%±%.1f 回%.1f %s'%(100*r['rate'],100*r['ci'],r['rnd'],desc(r['team'][0])))
