"""從一隊出發，逐格換卡＋換位全掃，再逐輪加場：python nb.py 關卡 標籤 '隊[JSON]' 兵法 起始回合"""
from cl import *
K,T,A,s,g=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
P=[x for x in pool(K) if C(x)['card']['level']>=60 or x in (206,) or C(x)['card']['stars']>=5 and C(x)['card']['level']>=45]
S={tuple(A):1}
for j in range(len(A)):
    for h in range(len(A)):
        c=A[:]; c.insert(h,c.pop(j)); S.setdefault(tuple(c),1)
    if len(A)>5: S.setdefault(tuple(A[:j]+A[j+1:]),1)
    for x in P:
        if x not in A: S.setdefault(tuple(A[:j]+[x]+A[j+1:]),1)
V=[(list(a),s,g) for a in S if valid(K,list(a))]; seed=int(hashlib.md5((K+T).encode()).hexdigest()[:6],16)*10+1200000000
for i,(n,keep) in enumerate(((64,120),(192,30),(512,8),(1536,8))):
    run('nb_%s_%s_%d'%(K,T,i),K,V,seed+i*5000,n,chunk=8000); o=sorted(summary('nb_%s_%s_%d'%(K,T,i),show=False),key=lambda r:-r['rate']-.004*(12-r['left']))
    print(NAME[K],T,'輪%d'%i,len(V),'隊',flush=True); [print('  ',fmt(r),r['team'],flush=True) for r in o[:4]]
    V=[(r['team'],r['sid'],r['gate']) for r in o[:keep]]
