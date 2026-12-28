"""高關到達：各測點依名次內插（敵陣組數隨段落變）；可付費刷新。"""
import json,random
def mk(p):
    F=sorted(map(int,p));P={f:sorted(p[str(f)].values()) for f in F}
    def q(f,r):
        u=r.random();h=lambda a:P[a][int(u*len(P[a]))]
        if f<=F[0]: return 99.8 if f<150 else h(F[0])
        for a,b in zip(F,F[1:]):
            if f<=b: t=(f-a)/(b-a);return h(a)*(1-t)+h(b)*t
        return h(F[-1])
    return q
def climb(q,start,loss=7,R0=0,th=0,n=600,seed=7,cap=2200):
    r=random.Random(seed);o=[];hit=0
    for _ in range(n):
        f=start;l=0;R=R0
        while l<loss and f<cap:
            w=max(q(f,r),1)
            while R and w<th: R-=1;w=max(q(f,r),1)
            while l<loss:
                if r.random()*100<w: f+=1;break
                l+=1
        hit+=f>=cap;o.append(f-1)
    o.sort();return round(sum(o)/n),o[n//10],o[9*n//10],round(hit/n,2)
if __name__=='__main__':
    D=json.load(open('outputs/phone-native/inv/pick2.json',encoding='utf-8'))['D']
    for n,p in D.items():
        q=mk(p);print(n,{f:round(sum(v.values())/len(v),1) for f,v in p.items()});s=127;h=[]
        for w in range(12): a=climb(q,s,n=300);h.append(a[0]);s=int(a[0]*.8)
        print('  第1週',climb(q,127),'＋2刷新',max(climb(q,127,R0=2,th=t) for t in (60,75,90)),'逐週',h,'穩定',climb(q,s))
