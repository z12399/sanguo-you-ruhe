from w2 import *
R7=[y for y in B if y!=277]
V=[(B,3,3)]
for s in (3,8,11):
    for f in ([65],[5],[65,5],[5,65]):
        for drop in ([],[100],[175],[220],[213]):
            t=[y for y in R7 if y not in drop]
            if len(f)==2 and not drop: continue
            V.append((f+t,s,3))
            if len(f)==1 and drop: V.append((f+t+[277],s,3))
            if len(f)==2: V.append((f[:1]+t[:1]+f[1:]+t[1:],s,3))
V=[v for v in V if valid(K,v[0])]
run('w7',K,V,71300000,192); print(len(V)); show('w7',16)
