"""s7.py i n：前幾名 × 11 兵法 × 起始 3～6；另加開場小卡"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0=int(ARG[0]),int(ARG[1]);t='1013';t0=time.time()
    c='孫尚香5/60 豪氣／諸葛恪5 鬥魂!／甄姬5 悟法!／于吉5 豪氣'
    c2='周瑜5/60 豪氣／諸葛恪5 鬥魂!／甄姬5 悟法!／于吉5 豪氣'
    m='孟獲5 豪氣';b='馬岱5/60 城衛／張星彩4 還魂'
    TS=[f'童淵 貪狼!／{c}／{m}／{b}',f'童淵 貪狼!／{c2}／{m}／{b}',f'童淵 貪狼!／龐德 幻化!／{c}／{m}',f'{m}／{c2}／{b}',f'{m}／{c}／{b}',f'王悅4 豪氣／{m}／{c}／{b}',f'王悅4 豪氣／{m}／{c2}／{b}',f'張星彩4 還魂／{m}／{c2}／馬岱5/60 城衛',f'左慈5 幻化!／{c}／{m}／{b}',f'左慈5 幻化!／{c2}／{m}／{b}',
        f'左慈5 幻化!／諸葛恪5 鬥魂!／于吉5 豪氣／孫尚香5/60 豪氣／甄姬5 悟法!／{m}／{b}',f'趙雲5/60 推拿5／諸葛恪5 鬥魂!／于吉5 豪氣／孫尚香5/60 豪氣／甄姬5 悟法!／{m}／{b}']
    L=[];CUR=T31('童淵 貪狼!／龐德 幻化!／王悅4 豪氣／甄姬5 悟法!／左慈5 幻化!／司馬徽5 城主／馬岱5/70 推拿5／諸葛亮5/60 刃甲5')
    for x in TS:
        a=T31(x)
        while cost(a)>166: a=a[:-1]
        if not ok(t,a): print('不合法',x);continue
        for s in SIDN.values():
            for g in (3,4,5,6): L.append((a,s,g))
    L=uniq(L);N=len(L);L=sorted(L,key=lambda x:(x[1],x[2]))[i0::1] if n0==1 else [x for j,x in enumerate(sorted(L,key=lambda x:(x[1],x[2]))) if (x[1]*7+x[2])%n0==i0]
    R=rank2(f's7n{i0}',t,L,24,616_000_000);dump(f's7n-{i0}.json',R);print('隊',N,len(SIDN),f'{time.time()-t0:.0f}秒')
main_()
