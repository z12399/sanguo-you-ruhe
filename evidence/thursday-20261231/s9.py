"""s9.py i n 場景 '五張主力＋後備' 兵法 起始 seed0 tag：在主力之間插一張（全部持有卡，插入位 0～4）"""
exec(open('E:/sanguo-you-ruhe/outputs/th31/s8.py',encoding='utf8').read().split('\ndef main_')[0])
def main_():
    i0,n0,t=int(ARG[0]),int(ARG[1]),ARG[2];a0=T31(ARG[3]);s=SIDN[ARG[4]];g=int(ARG[5]);sd=int(ARG[6]);tag=ARG[7];t0=time.time();P=pool_(t);L=[(a0,s,g)]
    m=a0[:5];rest=a0[5:]
    for c in P:
        if k(c)['id'] in {k(j)['id'] for j in m}: continue
        for q in range(5):
            a=m[:q]+[c]+m[q:]
            for r_ in rest:
                if cost(a+[r_])<=166 and len(a)<8 and k(r_)['id'] not in {k(j)['id'] for j in a}: a.append(r_)
            L.append((a,s,g))
    L=[x for x in uniq(L) if ok(t,x[0])];N=len(L);L=L[i0::n0];R=rank2(f'{tag}{i0}',t,L,8,sd,6);R=rank2(f'{tag}b{i0}',t,[r[1:4] for r in R[:40]],64,sd+100_000,6)
    dump(f'{tag}-{i0}.json',R);print('池',len(P),'隊',N,f'{time.time()-t0:.0f}秒')
main_()
