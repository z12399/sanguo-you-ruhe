"""s6.py i n 分批：核心 諸葛恪 甄姬 ＋兩張吳國 W1 W2 ＋第五張 X"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def main_():
    i0,n0,b=int(ARG[0]),int(ARG[1]),ARG[2];t='1003';t0=time.time()
    ke,zj,mh=find('諸葛恪5 鬥魂!'),find('甄姬5 悟法!'),find('孟獲5 豪氣');hq=insid[norm('豪氣')]
    W=[find(x) for x in ['于吉5 豪氣','孫尚香5/60 豪氣','孫權5/60 豪氣','周瑜5/60 豪氣','太史慈5/60 豪氣','孫堅5/70 豪氣','陸抗5/70 悟法!','陸抗5/60 豪氣','魯肅5/70 蜀緣!','孫尚香5/70 橫掃5','周瑜5/70 爆破5']]
    XA=['左慈5 幻化!','孟獲5 豪氣','曹沖4 藍瞳!','王悅4 豪氣','南華1 豪氣','趙雲5/60 推拿5','司馬徽5 城主','童淵 貪狼!']
    XB=['辛憲英3 自愈5','樂進5/60 豪氣','法正4 藍瞳!','張飛5/70 豪氣','華佗5/60 豪氣','花曼5 豪氣','貂蟬5/60 豪氣','左慈1/70 推拿5','諸葛果1 推拿5']
    X=[find(x) for x in (XA if b=='a' else XB)]+([_sm] if b=='b' else [])
    res=[find('馬岱5/60 城衛'),find('張星彩4 還魂')];L=[]
    for w1,w2 in itertools.permutations(W,2):
        if k(w1)['id']==k(w2)['id']: continue
        for x in X:
            for a in ([x,w2,ke,zj,w1],[x,ke,w1,w2,zj],[x,ke,w2,zj,w1],[x,w2,ke,w1,zj],[ke,w1,x,w2,zj]):
                for r_ in [mh]+res:
                    if cost(a+[r_])<=166 and len(a)<8 and k(r_)['id'] not in {k(j)['id'] for j in a}: a=a+[r_]
                if ok(t,a): L.append((a,3,4))
    N=len(L);L=L[i0::n0];R=rank2(f's6{b}{i0}',t,L,4,515_000_000,5);R=rank2(f's6b{b}{i0}',t,[r[1:4] for r in R[:30]],48,515_100_000,5)
    dump(f's6-{b}{i0}.json',R);print('隊',N,f'{time.time()-t0:.0f}秒')
main_()
