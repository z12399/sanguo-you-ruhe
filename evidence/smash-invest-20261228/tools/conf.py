"""複驗：依 up.json 的篩選分數（第150＋175關）替每組選一個配置，再用新種子配對重測 5 個關數，換算平均到達關。conf.py 名稱…（可用 A+B 合併選項池）"""
from up import *
from climb import climb
FF=(130,150,170,190,210);NN=200;SS=970_000_000
PC='outputs/phone-native/inv/conf.json'
def picks(names):
    D=json.load(open('outputs/phone-native/inv/up.json',encoding='utf-8'));s={}
    for n in ['基準',*names]:
        for d in D[n]:
            k=(tuple(d[0]),d[1],d[2],d[5],d[6]);s.setdefault(str(d[3]),{}).setdefault(k,{})[d[4]]=d[-1]
    return {g:max(v,key=lambda k:sum(v[k].values())) for g,v in s.items()}
def curve(P,C):
    J=[(k[0],k[1],k[2],int(g),f,k[3],k[4]) for g,k in P.items() for f in FF];key=lambda j:json.dumps([list(j[0]),*j[1:]])
    T=[j for j in {key(j):j for j in J}.values() if key(j) not in C]
    for j,r in zip(T,sim(T,NN,SS) if T else []): C[key(j)]=r
    return {g:{f:C[key((k[0],k[1],k[2],int(g),f,k[3],k[4]))] for f in FF} for g,k in P.items()}
def score(p):
    p={**p,**{str(g):{130:99.5,150:99.5} for g in range(112,116)}};return climb(p,127,n=6000)
if __name__=='__main__':
    C=json.load(open(PC,encoding='utf-8')) if os.path.exists(PC) else {}
    b=curve(picks([]),C);sb=score(b);av=lambda p,f:sum(v[f] for v in p.values())/len(p)
    print('基準',[round(av(b,f),1) for f in FF],'到達',[round(x,1) for x in sb],flush=True)
    A=sys.argv[1:]
    if A[0]=='auto':
        D=json.load(open('outputs/phone-native/inv/up.json',encoding='utf-8'));b0=best([d[:-1] for d in D['基準']],[d[-1] for d in D['基準']]);G_={}
        for n,L in D.items():
            u=dict(b0)
            for d in L: k=(str(d[3]),d[4]);u[k]=max(u[k],d[-1])
            G_[n]=(sum(u.values())-sum(b0.values()))/52
        must=[n for n in G_ if '#' in n];A=[n for n in sorted(G_,key=lambda n:-G_[n]) if n!='基準' and (G_[n]>=1.0 or n in must)]
        print(len(A),'項',flush=True)
    for a in A:
        p=curve(picks(a.split('+')),C);json.dump(C,open(PC,'w',encoding='utf-8'),ensure_ascii=False);s=score(p)
        z=sorted(((sum(p[g][f]-b[g][f] for f in (150,170,190))/3,g) for g in p),reverse=True)
        print(f'{a}｜',[round(av(p,f)-av(b,f),1) for f in FF],f'到達 {s[0]:.1f}（{s[0]-sb[0]:+.1f}）｜',' '.join(f'{g}{d:+.0f}' for d,g in z[:5]),'…',' '.join(f'{g}{d:+.0f}' for d,g in z[-2:]),flush=True)
