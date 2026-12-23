from w2 import *
# 李儒取代任一張 × 任一位置；兵法分兩批
s=int(sys.argv[1]); V=[(B,s,3)]
for x in B[2:] :
    c=[y for y in B if y!=x]
    for p in range(8):
        t=c[:p]+[111]+c[p:]
        if valid(K,t): V.append((t,s,3))
run('w3_%d'%s,K,V,71100000,96); print('兵',s,len(V)); show('w3_%d'%s,10)
