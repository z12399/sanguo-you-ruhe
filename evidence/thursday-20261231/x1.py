"""m2.py i 場景 seed0 種子檔glob 輸出tag：從前一輪菁英續跑。左慈複製魔陸遜路線，隨機組隊＋演化。左慈必帶，位置 1～7，其餘從機制候選池抽"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import random
def main_():
    i0,t,sd=int(ARG[0]),ARG[1],int(ARG[2]);t0=time.time();rng=random.Random(sd+i0)
    ZC=['左慈5 幻化!','左慈1/1 血咒4','左慈1/70 推拿5']
    N_=['童淵 貪狼!', '龐德 幻化!', '王悅4 豪氣', '趙雲5/60 推拿5', '王越5 重生5', '曹沖4 藍瞳!', '甄姬5 悟法!', '華佗5/60 豪氣', '華佗5/70 冥陣', '法正4 藍瞳!', '孟獲5 豪氣', '諸葛果1 推拿5', '南華1 豪氣', '南華1 推拿5', '陸抗5/70 悟法!', '陸抗5/60 豪氣', '于吉5 豪氣', '張星彩4 還魂', '高順5/60 還魂', '姜維5 神速', '司馬徽5 城主', '呂布1 幻化!', '周泰5 斬殺5', '步練師4', '賈詡5 神速', '荀彧5 修葺4', '鞠義5 衛道!', '董襲5 淨化5', '孫堅5/70 豪氣', '關索5 假死3', '馬岱5/70 推拿5', '馬岱5/60 城衛', '諸葛恪5 鬥魂!', '周瑜5/60 豪氣', '孫尚香5/60 豪氣', '張昭4', '黃金粽1', '王平5 補刀', '夏侯霸1 無', '徐庶5 神速', '祝融5/60 淨化5', '鮑三娘4 緩速', '宋朝5 豪氣', '魯肅5/70 蜀緣!', '馬騰5 淨化5', '王桃4 神速', '廖化5/70 還魂', '夏侯涓4 多重5', '周倉1', '陳武4 神速', '孟優5 淨化5', '大喬5/60 推拿3', '陸遜5/60 推拿1', '韓當5/60 體魄2', '郭嘉5/60 花魂', '田豐1', '孫魯班4', '曹操5/70 推拿5', '嚴顏5/60 神速', '劉封4', '馬良4', '諸葛瑾4', '豬隊友1 神速', '孔融4 自愈4', '甘氏3 體魄3', '高順5/60 神農!', '陸抗5/60 神農!', '宋朝5 神農!', '馬岱5/60 神農!', '賈詡5 神農!', '王平5 神農!', '司馬徽5 神農!', '華佗5/60 神農!', '徐庶5 神農!']
    P=[];bad=[]
    for x in N_:
        try:
            j=find(x);P.append(j)
        except Exception as e: bad.append((x,repr(e)[:90]))
    Z=[find(x) for x in ZC]
    print('找不到',bad)
    ST=[(SIDN[a],g) for a in ('雷暴','援兵','石膚','破魔','鼓舞','骨刺','爆破','復生','毀滅','術鏡','淨化') for g in (3,4,5,6)]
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
    good=lambda a: ok(t,a) and sum('神農' in full(j) or '神农' in full(j) for j in a)<2 and any(k(j)['id']==zid for j in a)
    core=T31('夏侯霸1 無／高順5/60 還魂／陸抗5/60 豪氣／左慈1/1 血咒4');L=[]
    if i0==0: L=[(core,)+g for g in ST]
    else:
        for j in P[i0-1::4]:
            for p in range(5):
                a=core[:p]+[j]+core[p:]
                if len({k(q)['id'] for q in a})==5 and good(a): L.append((a,SIDN['復生'],3))
    R=rank2(f'x1{i0}',t,uniq(L),(8 if i0==0 else 4),sd,8);dump(f'x1-{t}-{i0}.json',R);print(len(L),f'{time.time()-t0:.0f}秒')
main_()
