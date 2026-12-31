"""s4.py 分片i n：童淵 龐德 ＋{諸葛恪,甄姬,X,Y} 全排列；甄姬洛神＝激活攻擊最高隊友 175% 真傷，恪加攻"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0=int(ARG[0]),int(ARG[1]);t='1003';t0=time.time()
    N_=['于吉5 豪氣','陸抗5/70 悟法!','陸抗5/60 豪氣','孫尚香5/60 豪氣','孫權5/60 豪氣','太史慈5/60 豪氣','周瑜5/60 豪氣','孫堅5/70 豪氣','魯肅5/70 蜀緣!','孟獲5 豪氣','曹沖4 藍瞳!','王悅4 豪氣','左慈5 幻化!','左慈1/70 推拿5','司馬徽5 城主','南華1 豪氣','小喬5/60 淨化5','華佗5/60 豪氣','李儒5 修葺5','諸葛果1 推拿5','徐庶5 神速','祝融5/60 淨化5','辛憲英3 自愈5','小喬5/70 神速']
    P=[find(x) for x in N_]
    ty,pd,ke,zj=find('童淵 貪狼!'),find('龐德 幻化!'),find('諸葛恪5 鬥魂!'),find('甄姬5 悟法!');res=[find('張星彩4 還魂'),find('馬岱5/60 城衛')]
    L=[]
    for x,y in itertools.combinations(P,2):
        if k(x)['id']==k(y)['id']: continue
        for p in itertools.permutations((ke,zj,x,y)):
            a=[ty,pd]+list(p)
            for r_ in res:
                if cost(a+[r_])<=166: a=a+[r_]
            if ok(t,a): L.append((a,3,4))
    N=len(L);L=L[i0::n0];R=rank(f's4{i0}',t,L,6,513_000_000);R=rank(f's4b{i0}',t,[r[1:4] for r in R[:40]],48,513_100_000)
    json.dump([(r[0],r[1],r[2],r[3],statistics.mean(r[4]),sorted(r[4])[len(r[4])//10],[full(i) for i in r[1]]) for r in R],open(OUT31+f's4-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
    print('隊',N,f'{time.time()-t0:.0f}秒')
main_()
