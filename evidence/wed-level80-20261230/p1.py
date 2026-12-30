"""p1.py 場景：孟獲衝突表補上後的合法組合；含『冥陣改給別人＋沙摩柯換白虎等』；兵法；2048 新種子"""
_h=open('E:/sanguo-you-ruhe/outputs/bw28/n1.py',encoding='utf8').read().split("b1=put(")[0];exec(_h)
sd=560_000_000+int(t)*100_000;I=lambda n:insid[norm(n)]
assert put(b,N['孟獲'],I('冥陣')) is None and put(b,N['孟獲'],I('白虎!')) is None
def mk(d):
    a=b
    for n,v in d.items():
        a=put(a,N[n],I(v))
        if a is None: return None
    return a
def run(tag,L,n,st): R=multi(tag+t,t,uniq([(b,s,g)]+L),n,st);return R[0],R
def df(a): return ' '.join(f'{full(p)}→{opencc.OpenCC("s2t").convert(S[k(q)["inscription"]])}' for p,q in zip(b,a) if p!=q) or '現用隊'
e='鞠義' if t=='1002' else '王悅';h='祝融' if t=='1002' else '馬騰'
T=[]
for z in ('陳宮',h,'諸葛果',e):
    for v in ('白虎!','戰意','反擊5','麒麟!','虛弱5'):
        for m in ('豪氣','看破5'): T.append(mk({z:'冥陣','沙摩柯':v,'孟獲':m}))
for m in ('豪氣','看破5','看破4','虛弱5','反擊4','假死5','堅韌'):
    for c_ in ('祝福2','祝福5','刃甲5','血咒4','修葺4'):
        for x in ({},{e:'神農!'},{'諸葛果':'神農!'},{e:'推拿5'}): T.append(mk({'孟獲':m,'陳宮':c_,**x}))
T=[(x,s,g) for x in T if x];print('組合',len(T),flush=True)
c,R=run('p1a',T,160,sd);print('## 初篩');R.sort(key=lambda r:-r[0]);[print(pr(r,c,160),df(r[1])) for r in R[:12]]
print('## 冥陣換人帶最好的');[print(pr(r,c,160),df(r[1])) for r in [r for r in R if any(x in df(r[1]) for x in('陳宮5★60祝福2→冥陣','→冥陣'))][:4]]
F=[(r[1],s,g) for r in R[:10] if r[1]!=b];time.sleep(10)
kp=mk({'孟獲':'看破5'});kp2=mk({'孟獲':'看破5',e:'神農!'})
c,R=run('p1b',[(kp,x,r) for x in STR for r in (3,4,5,6)],160,sd+10_000);R=[r for r in R if r[1]!=b];R.sort(key=lambda r:-r[0])
print('## 孟獲看破5 的兵法');[print(pr(r,c,160)) for r in R[:6]];G=[(kp,r[2],r[3]) for r in R[:3]];time.sleep(10)
c,R=run('p1c',[(kp,s,g),(kp2,s,g),(mk({e:'神農!'}),s,g)]+F+G,2048,sd+20_000)
print('## 複驗2048')
for r in sorted(R,key=lambda r:-r[0]):
    v=sorted(p*mult(t,r[1])/100 for p in r[4]);print(pr(r,c,2048),'中位',round(v[1024]),'P10',round(v[204]),'低50萬',f'{sum(x<5e5 for x in r[4])/2048:.0%}',df(r[1]),flush=True)
pickle.dump([(r[0],r[1],[full(i) for i in r[1]],r[2],r[3],r[4]) for r in R],open(OUTD+f'p1-{t}.pkl','wb'))
