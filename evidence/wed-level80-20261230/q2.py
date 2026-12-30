"""q2.py 場景：背包現有銘文（虛弱4、推拿5、神農!）對洗虛弱5；2048 新種子"""
_h=open('E:/sanguo-you-ruhe/outputs/bw28/p1.py',encoding='utf8').read().split("T=[]\n")[0];exec(_h)
sd=590_000_000+int(t)*100_000
T=[mk(d) for d in ({'孟獲':'虛弱4'},{'孟獲':'虛弱4',e:'推拿5'},{'孟獲':'虛弱4',e:'神農!'},{e:'推拿5'},{'孟獲':'虛弱5'},{'孟獲':'虛弱5',e:'推拿5'},{'孟獲':'虛弱5',e:'神農!'})]
c,R=run('q2',[(x,s,g) for x in T],2048,sd)
for r in sorted(R,key=lambda r:-r[0]):
    v=sorted(p*mult(t,r[1])/100 for p in r[4]);print(pr(r,c,2048),'中位',round(v[1024]),'P10',round(v[204]),'P90',round(v[1843]),'統率',sum(cards[i]['cost'] for i in r[1]),df(r[1]),flush=True)
