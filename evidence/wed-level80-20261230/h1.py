"""h1.py：週三早/晚 沙摩柯 Lv70 對 Lv80；不洗版對照；2048 新種子"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/mg.py',encoding='utf8').read())
t=ARG[0];b,s,g,_=current(t);q=next(j for j,i in enumerate(b) if '沙摩柯' in full(i))
x=hyp(b[q],insid[norm('冥陣')],80);print(cards[x]['card'] if x in cards else x)
L=[(b,s,g),(b[:q]+[x]+b[q+1:],s,g)];n=2048
if t=='1002':
    old=hyp(b[q],insid[norm('冥陣')],70);y=hyp(b[q],0,70);hua=[i for i in POOL if t2s(nmi(i))=='华佗'];print([full(i) for i in hua])
    for h in hua[:2]:
        z=b[:];z[q]=y;z[3]=h;L.append((z,s,g))
R=multi('h1'+t,t,L,n,510_000_000);c=R[0];m=mult(t,b)
for r in R:
    v=sorted(p*mult(t,r[1])/100 for p in r[4]);k_=lambda f:round(v[int(f*n)])
    import random as rd;ten=sorted(sum(rd.sample(v,10)) for _ in range(4000))
    print(pr(r,c,n),'| 單場分 平均',round(statistics.mean(v)),'P10',k_(.1),'P25',k_(.25),'中位',k_(.5),'P75',k_(.75),'P90',k_(.9),'| 十場總分 80%區間',round(ten[400]),round(ten[3600]),'|',' '.join(full(i) for i in r[1]),flush=True)
