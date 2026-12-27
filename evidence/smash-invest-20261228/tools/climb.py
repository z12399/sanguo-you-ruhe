"""每週爬關模型：從起點關開始，敵陣等機率抽，輸了原地重打；第7次輸就停（6次重置）。回傳平均最高通過關。"""
import random
def climb(p,start=127,loss=7,n=4000,seed=5,low=None):
    """p[g]={關:勝率%}；g>=200 用於150關後；low=112～115 用於150關前。"""
    r=random.Random(seed);hi=[g for g in p if int(g)>=200];pre=[g for g in hi if int(g)<308]+[g for g in p if int(g)<200]
    def at(g,f):
        c=sorted(p[g].items());f=min(max(f,c[0][0]),260)
        for (a,x),(b,y) in zip(c,c[1:]):
            if f<=b: return x+(y-x)*(f-a)/(b-a)
        (a,x),(b,y)=c[-2:];return max(0.5,y+(y-x)*(f-b)/(b-a))
    o=[]
    for _ in range(n):
        f=start;l=0
        while l<loss and f<500:
            g=r.choice(pre if f<150 else hi);q=at(g,f)/100
            while l<loss:
                if r.random()<q: f+=1;break
                l+=1
        o.append(f-1)
    o.sort();return sum(o)/n,o[n//10],o[n//2],o[9*n//10]
