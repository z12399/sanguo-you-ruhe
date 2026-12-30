"""各關舊種子（含換上沙摩柯）在實際等級的初篩。"""
from cl import *
for K in sys.argv[1:]:
    B=old(K); P=set(pool(K)); V=[]; seen=set()
    for a,s,g in B:
        L=[a]
        if 298 in P and 298 not in a and need(K)[0]<8 or need(K)[0]==11: L+=[a[:i]+[298]+a[i+1:] for i in range(len(a)) if 298 not in a]
        for c in L:
            if valid(K,c) and tuple(c) not in seen and len(V)<150: seen.add(tuple(c)); V.append((c,s,g))
    if not V: print(NAME[K],'無種子',flush=True); continue
    run('sd_'+K,K,V,990000000,48); o=sorted(summary('sd_'+K,show=False),key=lambda r:-sc(r))
    print('##',NAME[K],len(V)); [print('  ',fmt(r),flush=True) for r in o[:3]]
