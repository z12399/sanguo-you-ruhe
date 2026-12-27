"""把掃描最好的項目補進 up.json（全 26 組、前 3 配置、第150／175關），供 conf.py 複驗。up3.py sev [每類幾個]｜nc [幾張卡]"""
from up import *
from sev import ALL
OUT='outputs/phone-native/inv/up.json'
def show(D,n):
    b=best([d[:-1] for d in D['基準']],[d[-1] for d in D['基準']]);u=dict(b)
    for d in D[n]: k=(str(d[3]),d[4]);u[k]=max(u[k],d[-1])
    m=lambda x,f:sum(v for k,v in x.items() if k[1]==f)/len(GR)
    print(f'{n}｜150關 {m(u,150)-m(b,150):+.1f}｜175關 {m(u,175)-m(b,175):+.1f}｜{len(D[n])}格',flush=True)
if __name__=='__main__':
    D=json.load(open(OUT,encoding='utf-8'));w=sys.argv[1];q=int(sys.argv[2]);TODO={}
    if w=='sev':
        S=json.load(open('outputs/phone-native/inv/sev.json',encoding='utf-8'));P=[]
        for t in '#!':P+=[x for x in S if x[2][-1]==t][:q]
        P+=[x for x in S if x[2][-1] not in '#!'][:q//2]
        P+=[next(x for x in S if x[2]==z) for z in ('刻死#','狂刺#','誓仇#','窮奇#','渾沌#','饕餮#') ]     # 節日 6 選 1 每種都要有代表
        for a,k,z,v in P:
            def f(t,k=k,i=ALL[z]): return [tuple(var(x,ins=i) if x==k else x for x in t)] if k in t else []
            TODO[f'{lab(k)}改{z}']=jobs(('T',f))
    else:
        S=json.load(open('outputs/phone-native/inv/nc.json',encoding='utf-8'));b=S.pop('基準')
        r=sorted(S,key=lambda n:-sum(max(0,sum(x[0] for x in v)/len(v)-b[g]) for g,v in S[n].items()))[:q]
        for n in r:
            TODO[n]=[(tuple(t),s,w_,int(g),f,45000,60) for g,v in S[n].items() for _,t,s,w_ in v for s,w_ in {(s,w_),(8,5),(8,3)} for f in FL]
    for n,J in TODO.items():
        if n not in D and J:
            D[n]=[[list(j[0]),*j[1:],r] for j,r in zip(J,sim(J,N,SD))];json.dump(D,open(OUT,'w',encoding='utf-8'),ensure_ascii=False)
        if n in D: show(D,n)
