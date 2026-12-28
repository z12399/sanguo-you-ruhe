"""ins.py 場景…：贏家隊裝背包裡現有的備用五、六階銘文。team＝隊內每張×全部備品；swap＝場外 70 級卡裝泛用六階後換入。"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/sweep.py',encoding='utf8').read().split("if __name__=='__main__':")[0])
SPARE='命運! 吳緣! 幻化! 紅瞳! 青龍! 白虎! 神農! 開陽! 麒麟! 明王! 魏緣! 淨化5 花魂 體魄5 推拿5 蜀魂 雷咒5 血咒5 刃甲5 爆破5 護盾5 重傷5 神速 假死5 緩速 不屈 吳魂 群魂'.split()
IV={}
for n in SPARE:
    v=insid.get(norm(n)); 
    if v is None: print('找不到銘文',n)
    else: IV[n]=v
def canput(i,v): c=k(i);return v!=c['inscription'] and v not in conf[c['id']] and c['evolve']>=rare[v]-1
for t0_ in ARG:
    t=t0_[:4];w0=json.load(open(OUTD+f'sw-{t0_}.json',encoding='utf8'))[0];a=[x[0] for x in w0['team']];s,g=w0['sid'],w0['gate'];sd=230_000_000+int(t)*10000
    L=[(a,s,g)];tag={tuple(a):'原隊'}
    def add(x,n):
        if ok(t,x) and tuple(x) not in tag: tag[tuple(x)]=n;L.append((x,s,g))
    for q,i in enumerate(a):
        if i>=80000000 and i<90000000: continue
        for n,v in IV.items():
            if canput(i,v): add(a[:q]+[hyp(i,v)]+a[q+1:],f'{full(i)}→{n}')
    for i in POOL:
        if i in a or k(i)['evolve']<5: continue
        for n in ('幻化!','明王!','麒麟!','紅瞳!'):
            if canput(i,IV[n]):
                for q in range(len(a)): add(a[:q]+[hyp(i,IV[n])]+a[q+1:],f'第{q+1}格 {full(a[q])} 換成 {full(i)}→{n}')
    R=rank('i1'+t0_,t,L,16,sd);R=rank('i2'+t0_,t,uniq([(a,s,g)]+[r[1:4] for r in R[:60]]),96,sd+100);R=rank('i3'+t0_,t,uniq([(a,s,g)]+[r[1:4] for r in R[:12]]),512,sd+300)
    c0=next(r[0] for r in R if r[1]==a);print('##',t0_,'原隊',round(c0),len(L),flush=True)
    for r in R[:8]: print(f'   {r[0]:.0f} {100*(r[0]/c0-1):+.1f}% {tag[tuple(r[1])]}',flush=True)
    json.dump([dict(p=r[0]/c0-1,n=tag[tuple(r[1])]) for r in R],open(OUTD+f'in-{t0_}.json','w',encoding='utf8'),ensure_ascii=False)
