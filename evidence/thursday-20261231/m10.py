"""m10.py：累積樣本、保守排序；原（加結構限制：左慈第 8 回合進場、後面的牌第 9 回合起才進）m6.py i 場景 seed 種子glob tag 秒數：左慈必帶；蜀國加成＋反傷＋重生池；分島演化"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
import random,glob
def main_():
    i0,t,sd,sg0,tag,lim=int(ARG[0]),ARG[1],int(ARG[2]),ARG[3],ARG[4],float(ARG[5]);t0=time.time();rng=random.Random(sd+i0)
    Z=[find(x) for x in('左慈5 幻化!','左慈1/1 血咒4','左慈1/70 推拿5')];zid=k(Z[0])['id']
    P=[];nm=set()
    for i in cards:
        if i<400 and k(i)['level']>=1 and t2s(nmi(i)) not in('左慈','马腾') and full(i) not in nm:
            sh=int(CB[k(i)['id']].get('shili') or 0);lv,st=k(i)['level'],k(i)['stars']
            if (isb(t,i) and lv>=40) or lv>=60 and st>=4 or t2s(nmi(i)) in('步练师','刘封','马良','夏侯霸','周仓','田丰','张昭','王元姬','张让','虞翻','猪队友','马云禄','诸葛果','南华'): P.append(i);nm.add(full(i))
    core=[find(x) for x in '夏侯霸1 無,高順5/60 還魂,陸抗5/60 豪氣,馬岱5/60 城衛,張星彩4 還魂,王平5 補刀,王平5 神農!,關索5 假死3,步練師4,賈詡5 神速,宋朝5 豪氣,諸葛果1 推拿5,董襲5 淨化5,孫尚香5/60 豪氣,諸葛恪5 鬥魂!,徐庶5 神速,姜維5 神速,郭嘉5/60 花魂,荀彧5 修葺4,田豐1,王悅4 豪氣,鮑三娘4 緩速,法正4 藍瞳!,曹沖4 藍瞳!,祝融5/60 淨化5,嚴顏5/60 神速,司馬徽5 城主'.split(',')]
    if i0==0: print('池',len(P))
    ST=[(SIDN[a],g) for a in ('石膚','復生','淨化','破魔','術鏡','骨刺','援兵','雷暴','爆破','鼓舞','毀滅') for g in (3,4,5,6)]
    ids=lambda a:[k(j)['id'] for j in a]
    def fix(a):
        o=[];s=set()
        for j in a:
            if k(j)['id'] not in s and len(o)<8 and cost(o+[j])<=166: o.append(j);s.add(k(j)['id'])
        return o
    Zs=set(Z);pre=lambda j:int(CB[k(j)['id']].get('Pre') or 0)
    def zi(a): return next(n for n,j in enumerate(a) if k(j)['id']==zid)
    def struct(a):
        z=zi(a);p=z+1
        if p not in((2,4,6) if a[z]==Z[1] else (4,6)): return False
        return all(n+1+pre(a[n])>=9 for n in range(z+1,len(a)))
    good=lambda a: len(a)>2 and ok(t,a) and zid in ids(a) and struct(a)
    def rk(tg,t,L,n,start):
        R=rank(tg,t,L,n,start);return sorted([(statistics.mean(r[4])*emul(t,r[1],zi(r[1])+1)/100,)+tuple(r[1:]) for r in R],key=lambda r:-r[0])
    EL=[]
    pick=lambda: rng.choice(EL) if EL and rng.random()<.35 else rng.choice(core) if rng.random()<.6 else rng.choice(P)
    def mut(a):
        a=list(a);r=rng.random()
        if r<.35: a[rng.randrange(len(a))]=pick()
        elif r<.55: j=a.pop(rng.randrange(len(a)));a.insert(rng.randint(0,len(a)),j)
        elif r<.78 and len(a)<8: a.insert(rng.randint(0,len(a)),pick())
        elif r<.88 and len(a)>3: a.pop(rng.randrange(len(a)))
        else: a=[rng.choice(Z) if k(j)['id']==zid else j for j in a]
        return fix(a)
    core+=[find(x) for x in '花曼5/60 豪氣,周泰5 斬殺5,周倉1,夏侯涓4 多重5,黃忠5/60,廖化5/60 冥陣,甘寧5/60 冥陣,王桃4 神速,劉封4,黃月英4,魏延5/60 天罡,趙雲5/60,龐統5/60,劉備5/60'.split(',')]
    memo={}
    def nf_(x):
        if x not in memo:
            m=re.match(r'(.+?)(\d)★(\d+)(.*)$',x)
            try: j=find(f'{m[1]}{m[2]}/{m[3]} {m[4]}')
            except Exception: j=None
            memo[x]=j
        return memo[x]
    E0=[]
    for x in sg0.split(','):
        for f in glob.glob(OUT31+x):
            for r in json.load(open(f,encoding='utf8')):
                a=[nf_(q) for q in r[6]]
                if None not in a and zid in ids(a) and good(a): E0.append((r[0]*(1 if len(r)>8 else .93),a,r[2],r[3]))
    E0.sort(key=lambda r:-r[0]);NG=int(ARG[6]) if len(ARG)>6 else 12
    H={};key=lambda a,s,g:(tuple(a),s,g);todo=uniq([(a,s,g) for _,a,s,g in E0])[:80][i0%2::2];gen=0
    def sc(q):
        v=H[q];m=statistics.mean(v);sdv=statistics.pstdev(v) if len(v)>1 else 0
        return (m-.7*max(sdv,1e5)/len(v)**.5)*emul(t,q[0],zi(q[0])+1)/100
    while time.time()-t0<lim:
        R=rank(f'{tag}{i0}g{gen}',t,todo,NG,sd+1000*(gen+1));gen+=1
        for r in R: H.setdefault(key(r[1],r[2],r[3]),[]).extend(r[4])
        B=sorted(H,key=lambda q:-sc(q))[:24];EL[:]=[j for q in B[:12] for j in q[0] if k(j)['id']!=zid]
        dumpH=[(statistics.mean(H[q])*emul(t,q[0],zi(q[0])+1)/100,None,q[1],q[2],statistics.mean(H[q]),0,[full(j) for j in q[0]],sum(v<5e5 for v in H[q])/len(H[q]),H[q]) for q in B]
        json.dump(dumpH,open(OUT31+f'{tag}-{t}-{i0}.json','w',encoding='utf8'),ensure_ascii=False)
        todo=[(list(q[0]),q[1],q[2]) for q in B[:10] if len(H[q])<10*NG]
        while len(todo)<64:
            q=B[min(int(rng.expovariate(.16)),len(B)-1)];a=list(q[0]);sg=(q[1],q[2])
            r_=rng.random()
            if r_<.2: sg=ST[rng.randrange(len(ST))]
            else:
                for _ in range(rng.choice((1,1,2))): a=mut(a)
            if good(a) and key(a,*sg) not in H: todo.append((list(a),)+sg)
        todo=uniq(todo)
    print(gen,len(H),f'{time.time()-t0:.0f}秒')
main_()
