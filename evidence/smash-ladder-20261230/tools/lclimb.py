"""階梯→到達關。refresh=每週可付費刷新次數（挑戰前重抽敵陣）；門檻取最好的一個。第一週從127起；穩定＝每週從上週八成起反覆。"""
import json,random,sys
def at(c,f):
    if f<=c[0][0]: return c[0][1]
    for (a,x),(b,y) in zip(c,c[1:]):
        if f<=b: return x+(y-x)*(f-a)/(b-a)
    (a,x),(b,y)=c[-2:];return max(.5,min(y,y+(y-x)*(f-b)/(b-a)))
def climb(P,start,loss=7,refresh=0,th=0,n=4000,seed=5,cap=1200):
    r=random.Random(seed);G=[sorted((int(a),b) for a,b in v['v'].items()) for v in P.values()];pre=[c for g,c in zip(P,G) if int(g)<308]+[[(100,99.5),(200,99.5)]]*4;o=[];used=0
    for _ in range(n):
        f=start;l=0;R=refresh
        while l<loss and f<cap:
            c=r.choice(pre if f<150 else G);q=at(c,f)
            while R and q<th: R-=1;used+=1;q=at(r.choice(pre if f<150 else G),f)
            while l<loss:
                if r.random()*100<q: f+=1;break
                l+=1
        o.append(f-1)
    o.sort();return sum(o)/n,o[n//10],o[9*n//10],used/n
def bestth(P,start,refresh,loss=7): return max((climb(P,start,loss,refresh,t,1500),t) for t in (20,30,40,50,60))[1]
def steady(P,refresh=0,loss=7):
    s=127;t=bestth(P,150,refresh) if refresh else 0
    for _ in range(12): s=max(1,int(climb(P,s,loss,refresh,t,800)[0]*.8))
    return climb(P,s,loss,refresh,t)
if __name__=='__main__':
    Z=json.load(open('outputs/phone-native/inv/'+(sys.argv[1] if len(sys.argv)>1 else 'ladder.json')+'',encoding='utf-8'));b=None
    for n,P in Z.items():
        t=bestth(P,127,2);a=climb(P,127);c=climb(P,127,refresh=2,th=t);s=steady(P);s2=steady(P,2);b=b or (a[0],s[0])
        print(f'{n}｜第一週 {a[0]:.1f}（{a[0]-b[0]:+.1f}；{a[1]}～{a[2]}）｜＋2刷新 {c[0]:.1f}（{c[0]-a[0]:+.1f}，門檻{t}）｜穩定 {s[0]:.1f}（{s[0]-b[1]:+.1f}）｜穩定＋刷新 {s2[0]:.1f}',flush=True)
