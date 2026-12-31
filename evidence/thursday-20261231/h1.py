"""h1.py i 場景 seed：諸葛恪＋于吉（或孟獲）＋左慈 定向組合，前 2～4 張常駐"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import random,itertools
def main_():
    i0,t,sd=int(ARG[0]),ARG[1],int(ARG[2]);t0=time.time();rng=random.Random(5)
    KE,YJ,MH,ZJ,ZY,SX,HT,GS=[find(x) for x in('諸葛恪5 鬥魂!','于吉5 豪氣','孟獲5 豪氣','甄姬5 悟法!','周瑜5/60 豪氣','孫尚香5/60 豪氣','華佗5/60 豪氣','高順5/60 還魂')]
    TL=[find(x) for x in('馬岱5/60 城衛','張星彩4 還魂','關索5 假死3','王平5 神農!')]
    Z=[find(x) for x in('左慈5 幻化!','左慈1/1 血咒4','左慈1/70 推拿5')]
    ST=[(SIDN[a],g) for a,g in (('石膚',4),('淨化',5),('破魔',3),('石膚',3))];L=[]
    for S_ in [(KE,YJ),(KE,MH),(KE,YJ,MH),(KE,YJ,ZJ),(KE,MH,ZJ),(KE,YJ,ZY),(KE,YJ,HT),(KE,YJ,MH,ZJ),(KE,YJ,ZJ,ZY),(KE,YJ,GS),(KE,YJ,SX),(KE,MH,HT)]:
        for p in itertools.permutations(S_):
            for z in Z:
                for zi in range(max(2,len(p)-1),len(p)+1):
                    a=list(p[:zi])+[z]+list(p[zi:])
                    for tail in ([],[rng.choice(TL)],rng.sample(TL,2)): L.append((a+tail,)+rng.choice(ST))
    L=[x for x in uniq(L) if ok(t,x[0])];rng.shuffle(L);n0=len(L);off=int(ARG[3]);L=L[off:off+520][i0::4]
    R=rank2(f'h1{i0}',t,L,2,sd,8);dump(f'h1-{t}-{off}-{i0}.json',R)
    json.dump([(max(r[4]),r[2],r[3],[full(i) for i in r[1]],r[1]) for r in sorted(R,key=lambda r:-max(r[4]))[:20]],open(OUT31+f'h1max-{off}-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
    print(n0,len(L),f'{time.time()-t0:.0f}秒')
main_()
