"""要 8 張魏國卡的三關：程昱指定星級逐格換入現用魏隊，每個位置。用法 cy8.py 關 場數 星級…"""
import sys;K,N,ST=sys.argv[1],int(sys.argv[2]),[int(x) for x in sys.argv[3:]]
sys.argv=['x']
from cy6 import *
def cys(i,s): return hyp(f'程昱{s}★{i}',B[6],cost=20+(0 if i=='无' else 2),id=166,stars=s,level=70,evolve=5,inscription=0 if i=='无' else NM[i])
if __name__=='__main__':
    V=[(B,11,4)]
    for s in ST:
        for i in ('无','神速'):
            k=cys(i,s)
            for a in range(8):
                r=B[:a]+B[a+1:]
                for p in range(8):
                    q=r[:p]+[k]+r[p:]
                    if valid(K,q): V.append((q,11,4))
    t=f'cy8_{K}_'+''.join(map(str,ST));run(t,K,V,97_000_000,N);top(t,8)
