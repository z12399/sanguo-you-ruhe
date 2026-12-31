"""m2.py i 場景 seed0 種子檔glob 輸出tag：從前一輪菁英續跑。左慈複製魔陸遜路線，隨機組隊＋演化。左慈必帶，位置 1～7，其餘從機制候選池抽"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import random
def main_():
    i0,t,sd=int(ARG[0]),ARG[1],int(ARG[2]);t0=time.time();rng=random.Random(sd+i0)
    ZC=['左慈5 幻化!','左慈1/1 血咒4','左慈1/70 推拿5']
    N_=['童淵 貪狼!','龐德 幻化!','王悅4 豪氣','趙雲5/60 推拿5','王越5 重生5','曹沖4 藍瞳!','曹沖4 天罡','甄姬5 悟法!','華佗5/60 豪氣','法正4 藍瞳!','孟獲5 豪氣','諸葛果1 推拿5','南華1 豪氣','南華1 推拿5','陸抗5/70 悟法!','陸抗5/60 豪氣','于吉5 豪氣','張星彩4 還魂','高順5/60 還魂','姜維5 神速','司馬徽5 城主','嚴顏5 自愈5','呂布1 幻化!','周泰5 斬殺5','步練師4','賈詡5 神速','荀彧5 修葺4','鞠義5 衛道!','董襲5 淨化5','孫堅5/70 豪氣','張飛5/70 豪氣','關索5 假死3','馬岱5/70 推拿5','馬岱5/60 城衛','李儒5 修葺5','諸葛恪5 鬥魂!','周瑜5/60 豪氣','孫尚香5/60 豪氣','張昭4','黃金粽1','王平5 補刀','夏侯霸1 無','徐庶5 神速','祝融5/60 淨化5','鮑三娘4 緩速','文鴛5 推拿5','宋朝5 豪氣','小喬5/60 淨化5','龐統5/60 還魂','魯肅5/70 蜀緣!']
    P=[];bad=[]
    for x in N_:
        try:
            j=find(x);P.append(j)
        except Exception as e: bad.append(x)
    Z=[find(x) for x in ZC]
    if i0==0: print('找不到',bad)
    ST=[(SIDN[a],g) for a,g in (('石膚',4),('復生',3),('復生',4),('淨化',5),('破魔',3))]
    def fix(a):
        o=[];s=set()
        for j in a:
            if k(j)['id'] not in s and len(o)<8 and cost(o+[j])<=166: o.append(j);s.add(k(j)['id'])
        return o
    def rnd():
        n=rng.randint(4,8);a=rng.sample(P,n-1);a.insert(rng.randint(0,min(6,n-1)),rng.choice(Z));return fix(a)
    zid=k(Z[0])['id']
    def mut(a):
        a=list(a);r=rng.random()
        if r<.35: a[rng.randrange(len(a))]=rng.choice(P)
        elif r<.6: j=a.pop(rng.randrange(len(a)));a.insert(rng.randint(0,len(a)),j)
        elif r<.75 and len(a)<8: a.insert(rng.randint(0,len(a)),rng.choice(P))
        elif r<.88 and len(a)>3: a.pop(rng.randrange(len(a)))
        else: a=[rng.choice(Z) if k(j)['id']==zid else j for j in a]
        return fix(a)
    good=lambda a: ok(t,a) and any(k(j)['id']==zid for j in a)
    import glob
    E0=sorted(sum((json.load(open(f,encoding='utf8')) for x in ARG[3].split(',') for f in glob.glob(OUT31+x)),[]),key=lambda r:-r[0])[:48];tag=ARG[4]
    best=[(r[0],r[1],r[2],r[3]) for r in E0]
    for gen in range(5):
        L=[tuple(r[1:4]) for r in best[:12]]
        while len(L)<200:
            r=best[min(int(rng.expovariate(.12)),len(best)-1)];a=r[1];sg=(r[2],r[3])
            for _ in range(rng.choice((1,1,2))): a=mut(a)
            if rng.random()<.12: sg=ST[rng.randrange(5)]
            if good(a): L.append((list(a),)+sg)
        best=rank2(f'{tag}{i0}g{gen}',t,uniq([(list(a),s,g) for a,s,g in L]),8,sd+1000*(gen+1),8)[:28]
    R=rank2(f'{tag}{i0}f',t,[tuple(r[1:4]) for r in best[:14]],32,sd+90_000,8);dump(f'{tag}-{t}-{i0}.json',R);print(f'{time.time()-t0:.0f}秒')
main_()
