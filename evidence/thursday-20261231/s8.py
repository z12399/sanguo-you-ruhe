"""s8.py i n 場景 '隊伍' 兵法 起始 seed0 tag：五張主力逐格換（持有卡＋五階可洗豪氣版），全排列也比"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/lib31.py',encoding='utf8').read())
def pool_(t):
    hq=insid[norm('豪氣')];nat={'左慈','赵云','严颜','辛宪英','南华','童渊','卢植','诸葛恪','马腾'};P=[];seen=set()
    for i in list(POOL)+[_sm]:
        c=k(i);v=[i]
        if c['inscription']!=hq and hq not in conf.get(c['id'],set()) and c['evolve']>=4 and t2s(nmi(i)) not in nat and '!' not in S.get(c['inscription'],''): v.append(hyp(i,hq))
        for j in v:
            q=(k(j)['id'],k(j)['stars'],k(j)['level'],k(j)['inscription'])
            if q not in seen and t2s(nmi(j))!='马腾': seen.add(q);P.append(j)
    return P
def main_():
    i0,n0,t=int(ARG[0]),int(ARG[1]),ARG[2];a0=T31(ARG[3]);s=SIDN[ARG[4]];g=int(ARG[5]);sd=int(ARG[6]);tag=ARG[7];t0=time.time();P=pool_(t);L=[(a0,s,g)]
    main=a0[:5];rest=a0[5:]
    def fit(m):
        a=list(m)
        for r_ in rest:
            if cost(a+[r_])<=166 and k(r_)['id'] not in {k(j)['id'] for j in a}: a.append(r_)
        return a
    for p in itertools.permutations(main): L.append((fit(p),s,g))
    for q in range(5):
        for c in P:
            m=list(main);m[q]=c;L.append((fit(m),s,g))
    L=[x for x in uniq(L) if ok(t,x[0])];N=len(L);L=L[i0::n0];R=rank2(f'{tag}{i0}',t,L,8,sd,5);R=rank2(f'{tag}b{i0}',t,[r[1:4] for r in R[:40]],64,sd+100_000,5)
    dump(f'{tag}-{i0}.json',R);print('池',len(P),'隊',N,f'{time.time()-t0:.0f}秒')
if __name__=='__main__': main_()
