exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    t=ARG[0];m=T31('孟獲5 豪氣／周瑜5/60 豪氣／諸葛恪5 鬥魂!／甄姬5 悟法!／于吉5 豪氣');b=T31('馬岱5/60 城衛／張星彩4 還魂');o=T31('關索5 假死3')
    f=(lambda y:y+b+o) if t=='1003' else (lambda y:o+y+b);s,g=(SIDN['破魔'],3) if t=='1003' else (SIDN['淨化'],5);L=[(f(m),s,g)]
    for j in range(5):
        for lv in (70,80):
            if k(m[j])['level']<lv: y=list(m);y[j]=hyp(m[j],k(m[j])['inscription'],lv);L.append((f(y),s,g))
    y=[hyp(x,k(x)['inscription'],80) for x in m];L.append((f(y),s,g));y=[hyp(x,k(x)['inscription'],70) if k(x)['level']<70 else x for x in m];L.append((f(y),s,g))
    dump(f'u1-{t}.json',rank2(f'u1{t}',t,L,768,561_000_000))
main_()
