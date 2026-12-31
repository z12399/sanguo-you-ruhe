exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0=int(ARG[0]),int(ARG[1]);t='1013';o=T31('關索5 假死3')[0];m=T31('孟獲5 豪氣／周瑜5/60 豪氣／諸葛恪5 鬥魂!／甄姬5 悟法!／于吉5 豪氣');b=T31('馬岱5/60 城衛／張星彩4 還魂');L=[]
    for p in itertools.permutations(m):
        for q in (0,1): L.append((list(p[:q])+[o]+list(p[q:])+b,SIDN['淨化'],5))
    for alt in ('孫尚香5/60 豪氣','孫權5/60 豪氣','左慈5 幻化!'):
        x=T31(alt)[0]
        for j in (0,1): 
            y=list(m);y[j]=x
            for g in (4,5): L.append(([o]+y+b,SIDN['淨化'],g))
    L=[x for x in L if ok(t,x[0])];L=L[i0::n0];R=rank2(f'p1{i0}',t,L,24,642_000_000);R=rank2(f'p1b{i0}',t,[r[1:4] for r in R[:12]],256,642_100_000);dump(f'p1-{i0}.json',R)
main_()
