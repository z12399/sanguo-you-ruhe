"""q1.py 場景：孟獲虛弱5 定案：兵法 11 種 × 起始 3～6；2048 新種子"""
_h=open('E:/sanguo-you-ruhe/outputs/bw28/p1.py',encoding='utf8').read().split("T=[]\n")[0];exec(_h)
sd=580_000_000+int(t)*100_000;x=mk({'孟獲':'虛弱5'});y=mk({'孟獲':'虛弱5',e:'神農!'})
print('統率',sum(cards[i]['cost'] for i in b),sum(cards[i]['cost'] for i in x),sum(cards[i]['cost'] for i in y))
c,R=run('q1a',[(x,z,r) for z in STR for r in (3,4,5,6)],128,sd);R=[r for r in R if r[1]!=b];R.sort(key=lambda r:-r[0]);[print(pr(r,c,128)) for r in R[:7]];time.sleep(10)
G=[(x,r[2],r[3]) for r in R if r[3] in(3,4,5)][:3]
c,R=run('q1b',[(x,s,g),(y,s,g)]+G,2048,sd+10_000);print('## 複驗2048')
for r in sorted(R,key=lambda r:-r[0]):
    v=sorted(p*mult(t,r[1])/100 for p in r[4]);import random as rd;ten=sorted(sum(rd.sample(v,10)) for _ in range(4000))
    print(pr(r,c,2048),'中位',round(v[1024]),'P10',round(v[204]),'P90',round(v[1843]),'低50萬',f'{sum(q<5e5 for q in r[4])/2048:.0%}','十場',round(ten[400]),round(ten[3600]),df(r[1]),flush=True)
