"""逐項升級：up.py 批名。基準配置前4個，在第150／175關各120場同種子；輸出每組取最好配置的勝率。"""
from eng import *
B=json.load(open('outputs/phone-native/inv/base.json',encoding='utf-8'))
GR=[g for g in B if int(g)>=200];FL=(150,175);N=60;SD=920_000_000;TOPN=3
def tops(g,n=TOPN):
    v=B[g];z=sorted(v,key=lambda k:-(v[k].get('145',0)+v[k]['160']+v[k]['175']+v[k]['190']))[:n]
    return [(tuple(q[0]),q[1],q[2]) for q in map(json.loads,z)]
def swap(name,ins,**m):
    k0=find(name,ins)
    return lambda t:[tuple(var(k,**m) if k==k0 else k for k in t)] if k0 in t else []
def multi(L):
    d={find(n,i):m for n,i,m in L}
    return lambda t:[tuple(var(k,**d[k]) if k in d else k for k in t)] if set(t)&set(d) else []
R1={'強軍':6710,'堅甲':6709,'滅吳':6706,'精銳':6761}
U={}
# ---- 等級（覺醒丹／突破丹／經驗）
L70=[('董襲','神速',dict(lv=70)),('曹仁','冥陣',dict(lv=70)),('陳武','城主',dict(lv=70)),('鞠義','衛道',dict(lv=70)),('張郃','勇氣',dict(lv=70)),('蔣幹','推拿4',dict(lv=70))]
if '張郃': L70[4]=('張郃','勇氣5',dict(lv=70))
U['全部練到70']=('T',multi(L70))
for n,i in (('董襲','神速'),('曹仁','冥陣'),('陳武','城主'),('鞠義','衛道')): U[f'{n}→70']=('T',swap(n,i,lv=70))
U['于吉重生→60']=('T',swap('于吉','重生5',lv=60)); U['于吉重生→5★']=('T',swap('于吉','重生5',st=5))
for n,i in (('左慈','幻化'),('于吉','豪氣'),('沙摩柯','冥陣'),('呂布','幻化'),('甄姬','悟法'),('徐庶','神速'),('王越','重生5'),('鮑三娘','緩速')): U[f'{n}→80']=('T',swap(n,i,lv=80))
for n,i in (('董襲','神速'),('鞠義','衛道'),('曹仁','冥陣'),('陳武','城主'),('蔣幹','推拿4')): U[f'{n}→80']=('T',swap(n,i,lv=80))
# ---- 星
for n,i in (('沙摩柯','冥陣'),('呂布','幻化')):
    for s in (3,5): U[f'{n}→{s}★']=('T',swap(n,i,st=s))
# ---- 符文
for r,v in R1.items(): U[f'童淵 {r}']=('T',swap('童淵','貪狼',lv=80,rune=v))
# ---- 玩家等級
for lv,w in ((77,48000),(80,57000),(85,72000)): U[f'玩家{lv}級（只算城牆）']=('W',w)
# ---- 兵法
for n,s in (('修葺',12),('禁言',13),('繳械',14),('封印',15),('暈眩',16)): U[f'{n}60']=('S',s,60)
for l in (30,): U[f'修葺{l}']=('S',12,l)
def jobs(u):
    J=[]
    for g in GR:
        for t,s,w in tops(g):
            if u is None: V=[(t,s,w,45000,60)]
            elif u[0]=='T': V=[(q,s,w,45000,60) for q in u[1](t)]
            elif u[0]=='W': V=[(t,s,w,u[1],60)]
            else: V=[(t,u[1],x,45000,u[2]) for x in (3,4,5)] if (t,)==(t,) else []
            for q,a,b,wall,l in V:
                if not ok(q): continue
                for f in FL: J.append((q,a,b,int(g),f,wall,l))
    return J
def best(J,R):
    d={}
    for j,r in zip(J,R):
        k=(str(j[3]),j[4]);d[k]=max(d.get(k,0),r)
    return d
if __name__=='__main__':
    out='outputs/phone-native/inv/up.json';D=json.load(open(out,encoding='utf-8')) if os.path.exists(out) else {}
    names=['基準']+[n for n in U]
    if len(sys.argv)>1: names=['基準']+[n for n in U if any(a in n for a in sys.argv[1:])]
    for n in names:
        if n in D: continue
        t0=time.time();J=jobs(None if n=='基準' else U[n])
        D[n]=[[list(j[0]),*j[1:],r] for j,r in zip(J,sim(J,N,SD))]
        json.dump(D,open(out,'w',encoding='utf-8'),ensure_ascii=False)
        b=best([d[:-1] for d in D['基準']],[d[-1] for d in D['基準']]);u=dict(b)
        for d in D[n]: k=(str(d[3]),d[4]);u[k]=max(u[k],d[-1])
        m=lambda x,f:sum(v for k,v in x.items() if k[1]==f)/len(GR)
        z=sorted(((u[(g,f)]-b[(g,f)],g,f) for g in GR for f in FL),reverse=True)[:6]
        print(f"{n}｜150關 {m(b,150):.1f}→{m(u,150):.1f}｜175關 {m(b,175):.1f}→{m(u,175):.1f}｜",' '.join(f'{g}@{f}+{d:.0f}' for d,g,f in z),f'｜{len(J)}格 {time.time()-t0:.0f}秒 {bat()[0]}%',flush=True)
