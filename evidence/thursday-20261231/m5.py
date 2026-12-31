"""m4.py i 場景 seed 種子glob|- tag：左慈＋諸葛恪必帶"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import random,glob
def rk(tag,t,L,n,start,nf):
    R=rank2(tag,t,L,n,start,nf)
    if R: print('單場最高',max((max(r[4]),' '.join(full(i) for i in r[1]),r[2],r[3]) for r in R))
    return sorted([((r[0]+max(r[4])*r[0]/max(1,statistics.mean(r[4])))/2,)+tuple(r[1:]) for r in R],key=lambda r:-r[0])
def main_():
    i0,t,sd,sg0,tag=int(ARG[0]),ARG[1],int(ARG[2]),ARG[3],ARG[4];t0=time.time();rng=random.Random(sd+i0)
    Z=[find(x) for x in('左慈5 幻化!','左慈1/1 血咒4','左慈1/70 推拿5')];KE=find('諸葛恪5 鬥魂!')
    print('陸遜勢力',CB[597].get('shili'),'諸葛恪',CB[k(KE)['id']].get('shili'))
    P=[find(x) for x in '于吉5 豪氣,孟獲5 豪氣,甄姬5 悟法!,周瑜5/60 豪氣,孫尚香5/60 豪氣,王越5 重生5,童淵 貪狼!,董襲5 淨化5,華佗5/60 豪氣,高順5/60 還魂,陸抗5/60 豪氣,夏侯霸1 無,馬岱5/60 城衛,宋朝5 豪氣,孫堅5/70 豪氣,司馬徽5 城主,賈詡5 神速,關索5 假死3,王平5 補刀,王悅4 豪氣,諸葛果1 推拿5,王平5 神農!,廖化5/70 還魂,夏侯涓4 多重5,張星彩4 還魂,步練師4,大喬5/60 推拿3,郭嘉5/60 花魂'.split(',')]
    ST=[(SIDN[a],g) for a,g in (('石膚',3),('石膚',4),('復生',3),('復生',4),('淨化',4),('淨化',5),('破魔',3),('術鏡',3),('鼓舞',3),('骨刺',4))]
    zid=k(Z[0])['id'];ids=lambda a:[k(j)['id'] for j in a]
    def fix(a):
        o=[];s=set()
        for j in a:
            if k(j)['id'] not in s and len(o)<8 and cost(o+[j])<=166: o.append(j);s.add(k(j)['id'])
        return o
    good=lambda a: len(a)>2 and ok(t,a) and zid in ids(a) and KE in a
    def rnd():
        n=rng.randint(1,5);a=rng.sample(P,n);a.insert(rng.randint(0,len(a)),KE);a.insert(rng.randint(0,len(a)),rng.choice(Z));return fix(a)
    def mut(a):
        a=list(a);r=rng.random()
        if r<.3: a[rng.randrange(len(a))]=rng.choice(P)
        elif r<.6: j=a.pop(rng.randrange(len(a)));a.insert(rng.randint(0,len(a)),j)
        elif r<.75 and len(a)<8: a.insert(rng.randint(0,len(a)),rng.choice(P))
        elif r<.88 and len(a)>3: a.pop(rng.randrange(len(a)))
        else: a=[rng.choice(Z) if k(j)['id']==zid else j for j in a]
        return fix(a)
    if sg0=='-':
        L=[]
        while len(L)<330:
            a=rnd()
            if good(a): L.append((a,)+ST[rng.randrange(len(ST))])
        best=rk(f'{tag}{i0}a',t,uniq(L),2,sd,8)[:24];G=1
    else:
        E0=sorted(sum((json.load(open(f,encoding='utf8')) for x in sg0.split(',') for f in glob.glob(OUT31+x)),[]),key=lambda r:-r[0]);E0=[r for r in E0 if good(r[1])][:40];best=[(r[0],r[1],r[2],r[3]) for r in E0];G=5
    for gen in range(G):
        L=[tuple(r[1:4]) for r in best[:10]]
        while len(L)<110:
            r=best[min(int(rng.expovariate(.15)),len(best)-1)];a=r[1];sg=(r[2],r[3])
            for _ in range(rng.choice((1,1,2))): a=mut(a)
            if rng.random()<.2: sg=ST[rng.randrange(len(ST))]
            if good(a): L.append((list(a),)+sg)
        best=rk(f'{tag}{i0}g{gen}',t,uniq([(list(a),s,g) for a,s,g in L]),4,sd+1000*(gen+1),8)[:24]
        dump(f'{tag}-{t}-{i0}.json',best)
        if time.time()-t0>70: break
    print(f'{time.time()-t0:.0f}秒')
main_()
