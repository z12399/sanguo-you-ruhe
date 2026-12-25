"""趣味寶箱：每開金禮券 1，機率取自 12/25 遊戲畫面（權重 29）。精確計算花光機率與元寶分布，另用隨機模擬核對。
假設：每次開箱互相獨立，畫面寫的機率就是實際機率。"""
import random
from fractions import Fraction as F
from collections import defaultdict
W=29; P={2:6/W,4:2/W,8:1/W}; MISS=20/W; YB=10/W; SV=10/W
E=sum(k*p for k,p in P.items()); V=sum(k*k*p for k,p in P.items())-E*E
def exact(g0,cap):
    """回傳：花光機率（沒開滿就沒券）、平均開箱數、結束時金券平均、元寶千數分布"""
    S={(g0,0):1.0}; end=defaultdict(float); boxes=0.0; bust=0.0
    for n in range(cap):
        T=defaultdict(float)
        for (g,y),p in S.items():
            boxes+=p
            for k,q in P.items(): T[(g-1+k,y)]+=p*q
            for y2,q in ((y+1,YB),(y,SV)):
                if g>1: T[(g-1,y2)]+=p*q
                elif n<cap-1: end[(0,y2)]+=p*q; bust+=p*q
                else: end[(0,y2)]+=p*q
        S=T
    for k,p in S.items(): end[k]+=p
    assert abs(sum(end.values())-1)<1e-9
    y=defaultdict(float); g=defaultdict(float)
    for (a,b),p in end.items(): y[b]+=p; g[a]+=p
    return bust,boxes,y,g
def pct(d,q):
    c=0
    for k in sorted(d):
        c+=d[k]
        if c>=q-1e-12: return k
mean=lambda d:sum(k*p for k,p in d.items())
def sd(d): m=mean(d); return sum((k-m)**2*p for k,p in d.items())**.5
def streak(n,L):
    """n 箱裡出現至少一次連續 L 箱沒金券的機率"""
    a=[0.0]*L; a[0]=1; hit=0
    for _ in range(n):
        b=[0.0]*L; b[0]=sum(a)*(1-MISS)
        for i,x in enumerate(a):
            if i+1<L: b[i+1]+=x*MISS
            else: hit+=x*MISS
        a=b
    return hit
def mc(g0,cap,N,seed):
    r=random.Random(seed); bust=yb=left=0
    for _ in range(N):
        g=g0
        for n in range(cap):
            x=r.randrange(W); g-=1
            if x<6: g+=2
            elif x<8: g+=4
            elif x<9: g+=8
            elif x<19: yb+=1
            if g==0 and n<cap-1: bust+=1; break
        left+=g
    return bust/N,yb/N*1000,left/N
if __name__=='__main__':
    print(f'每箱拿回金券平均 {E:.4f}，淨 {E-1:+.4f}，標準差 {V**.5:.2f}；開到金券 {1-MISS:.2%}，元寶平均 {1000*YB:.1f}，標準差 {1000*(YB*(1-YB))**.5:.0f}')
    print('連續 L 箱都沒金券：',{L:f'{MISS**L:.2%}' for L in (3,5,8,10,12,13,15,18)})
    for n in (26,49): print(n,'箱內至少一次連 L 箱沒金券',{L:f'{streak(n,L):.1%}' for L in (5,8,10,12,15)})
    for cap in (26,49):
        print(f'\n上限 {cap} 箱｜起始金券：花光機率｜平均開箱｜元寶平均 標準差｜最差一成 中位 最好一成｜元寶 0 機率｜剩券平均 中位｜剩券≥起始')
        for g0 in (1,3,5,6,8,10,12,15,20,30):
            b,x,y,g=exact(g0,cap)
            print(f'{g0:>3}：{b:6.1%}｜{x:4.1f}｜{1000*mean(y):6.0f} ±{1000*sd(y):.0f}｜{pct(y,.1)}k {pct(y,.5)}k {pct(y,.9)}k｜{y[0]:.1%}｜{mean(g):.2f} {pct(g,.5)}｜{sum(p for k,p in g.items() if k>=g0):.0%}')
    print('\n花光的那些情況，手上的元寶（隨機 20 萬次）：起始券、上限、平均、最差一成、中位')
    for g0,cap in ((6,26),(10,26),(12,26),(15,26),(6,49),(10,49),(12,49),(15,49)):
        r=random.Random(g0*100+cap); Z=[]
        for _ in range(200000):
            g=g0; y=0
            for n in range(cap):
                x=r.randrange(W); g+=(2 if x<6 else 4 if x<8 else 8 if x<9 else 0)-1; y+=9<=x<19
                if g==0:
                    if n<cap-1: Z.append(y)
                    break
        Z.sort(); print(g0,cap,f'{1000*sum(Z)/len(Z):.0f}',f'{Z[len(Z)//10]}k',f'{Z[len(Z)//2]}k')
