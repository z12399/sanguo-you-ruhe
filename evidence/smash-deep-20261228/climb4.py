import json,random
Z=json.load(open(''+__import__('sys').argv[1]+'',encoding='utf-8'))['D']
def run(p,start,loss,n=1500,cap=2500):
    F=sorted(map(int,p));r=random.Random(7);o=[]
    P={f:list(p[str(f)].values()) for f in F}
    def q(f):  # 抽一組敵陣：用上下兩個測點各抽同名次近似
        if f<=F[0]: return r.choice(P[F[0]])
        for a,b in zip(F,F[1:]):
            if f<=b:
                u=r.random();x=sorted(P[a]);y=sorted(P[b]);t=(f-a)/(b-a);return x[int(u*len(x))]*(1-t)+y[int(u*len(y))]*t
        return r.choice(P[F[-1]])
    for _ in range(n):
        f=start;l=0
        while l<loss and f<cap:
            w=max(q(f),1)/100
            while l<loss:
                if r.random()<w: f+=1;break
                l+=1
        o.append(f-1)
    o.sort();return round(sum(o)/n),o[n//10],o[9*n//10]
for n,p in Z.items():
    print(n,{f:round(sum(v.values())/len(v),1) for f,v in p.items()});s=127;h=[]
    for w in range(12): a=run(p,s,7,500);h.append(a[0]);s=int(a[0]*.8)
    print('  第1週',run(p,127,7),'逐週平均',h,'｜25次重置第1週',run(p,127,26))
