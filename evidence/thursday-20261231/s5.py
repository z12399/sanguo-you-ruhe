"""s5.py i n：不帶童淵。核心 孟獲 諸葛恪 于吉 甄姬 ＋吳國第二張 W，前面放一張墊場 F"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0=int(ARG[0]),int(ARG[1]);t='1003';t0=time.time()
    core=[find(x) for x in ['孟獲5 豪氣','諸葛恪5 鬥魂!','于吉5 豪氣','甄姬5 悟法!']]
    W=[None]+[find(x) for x in ['陸抗5/70 悟法!','陸抗5/60 豪氣','孫尚香5/60 豪氣','魯肅5/70 蜀緣!','太史慈5/60 豪氣']]
    F=[None]+[find(x) for x in ['龐德 幻化!','王悅4 豪氣','張昭4','司馬徽5 城主','曹沖4 藍瞳!','左慈5 幻化!','趙雲5/60 推拿5','王平5 補刀','南華1 豪氣','徐庶5 神速','李儒5 修葺5','孫尚香5/70 橫掃5','呂布1 幻化!','宋朝5 豪氣','樂進5/60 豪氣','高順5/60 還魂']]
    res=[find('馬岱5/60 城衛'),find('張星彩4 還魂')];L=[]
    for w in W:
        for f in F:
            c=core+([w] if w else [])
            for p in itertools.permutations(c):
                a=([f] if f else [])+list(p)
                for r_ in res:
                    if cost(a+[r_])<=166 and len(a)<8: a=a+[r_]
                if ok(t,a): L.append((a,3,4))
    N=len(L);L=L[i0::n0];R=rank(f's5{i0}',t,L,4,514_000_000);R=rank(f's5b{i0}',t,[r[1:4] for r in R[:40]],48,514_100_000)
    json.dump([(r[0],r[1],r[2],r[3],statistics.mean(r[4]),sorted(r[4])[len(r[4])//10],[full(i) for i in r[1]]) for r in R],open(OUT31+f's5-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
    print('隊',N,f'{time.time()-t0:.0f}秒')
main_()
