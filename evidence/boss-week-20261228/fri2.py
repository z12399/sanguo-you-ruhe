"""sweep.py 場景…：從現用隊出發兩輪爬坡。每輪 單換/移位/少帶 → 成對 → 兵法×起始回合 → 複選。結果 bw28/sw-場景.json"""
exec(open('E:/sanguo-you-ruhe/outputs/bw28/core.py',encoding='utf8').read())
STR=[1,2,3,4,5,6,7,8,9,10,11];INV={v:n for n,v in SIDN.items()}
SP1=[i for i in cards if i<400 and k(i)['level']<50 and (k(i)['stars']>=4 or k(i)['level']>=16 or k(i)['inscription'])]
def rank(tag,t,L,n,start):
    """L: [(隊,兵法,起始)]，按積分排序"""
    by={}
    for a,s,g in L: by.setdefault((s,g),[]).append(a)
    out=[]
    for (s,g),A in by.items():
        for a,v in zip(A,sim(f'{tag}_{s}_{g}',t,A,n,start,s,g)): out.append((statistics.mean(v)*mult(t,a)/100,a,s,g,v))
    return sorted(out,key=lambda x:-x[0])
def uniq(L):
    seen=set();o=[]
    for a,s,g in L:
        q=(tuple(a),s,g)
        if q not in seen: seen.add(q);o.append((a,s,g))
    return o
def moves(a): 
    r=[]
    for i in range(len(a)):
        for h in range(len(a)):
            if h!=i: x=a[:];y=x.pop(i);x.insert(h,y);r.append(x)
    return r
def singles(t,a,pool):
    r=[]
    for q in range(len(a)):
        for i in pool:
            if i not in a:
                x=a[:q]+[i]+a[q+1:]
                if ok(t,x): r.append(x)
        r.append(a[:q]+a[q+1:])
    if len(a)<8:
        for i in pool:
            for q in range(len(a)+1):
                x=a[:q]+[i]+a[q:]
                if ok(t,x): r.append(x)
    return r
def mods(a,b):
    """b 相對 a 的同格差異"""
    return [(q,y) for q,(x,y) in enumerate(zip(a,b)) if x!=y] if len(a)==len(b) else None
def climb(t0_):
    t,alt=t0_[:4],t0_[4:];b,sid,gate,l=current(t);cur=(b,sid,gate)
    if alt=='F':
        w=json.load(open(OUTD+f'st-{t}.json',encoding='utf8'));cur=([x[0] for x in w['team']],w['sid'],w['gate'])
    elif alt=='G':
        w=json.load(open(OUTD+f'sw-{t}F.json',encoding='utf8'))[0];cur=([x[0] for x in w['team']],w['sid'],w['gate'])
    elif alt: cur=next((x[0],x[1],x[2]) for x in json.load(open(OUTD+f'cr-{t}.json')) if any(t2s(nmi(i))=='于吉' for i in x[0]) and t2s(nmi(x[0][0]))=='童渊')
    sd=210_000_000+int(t)*10000+5000*(alt=='F')+50_000_000*(alt=='G');t0=time.time()
    for rd in (1,2,3):
        a,s,g=cur;pool=POOL+(SP1 )
        L=uniq([cur]+[(x,s,g) for x in moves(a)+singles(t,a,pool)])
        R=rank(alt+f'a{rd}{t}',t,L,24,sd+rd*1000)
        keep=uniq([cur]+[r[1:4] for r in R[:70]]);R=rank(alt+f'b{rd}{t}',t,keep,96,sd+rd*1000+100)
        top=[r[1:4] for r in R[:18]]
        # 成對：兩個同格替換合併；最好的幾隊再各自移位
        P=[]
        ms=[m for x,_,_ in top for m in [mods(a,x)] if m]
        for m1,m2 in itertools.combinations(ms,2):
            x=a[:];
            for q,y in m1+m2: x[q]=y
            if ok(t,x): P.append((x,s,g))
        for x,_,_ in top[:5]: P+=[(y,s,g) for y in moves(x)]
        Q=rank(alt+f'c{rd}{t}',t,uniq([cur]+[r for r in top]+P),64,sd+rd*1000+300)
        C=[r[1:4] for r in Q[:4]]+[cur]
        D=rank(alt+f'd{rd}{t}',t,uniq([(x,s2,g2) for x,_,_ in C for s2 in STR for g2 in (3,4,5,6)]),64,sd+rd*1000+400)
        F=rank(alt+f'e{rd}{t}',t,uniq([cur]+[r[1:4] for r in Q[:14]]+[r[1:4] for r in D[:14]]+top[:4]),384,sd+rd*1000+500)
        c0=next(r for r in F if tuple(r[1])==tuple(cur[0]) and r[2:4]==cur[1:])
        print(f'## {t}{alt} 第{rd}輪 起點 {c0[0]:.0f} 分 {INV[c0[2]]}{c0[3]}｜{time.time()-t0:.0f}秒 電量{bat()}',flush=True)
        for r in F[:6]: print(f'   {r[0]:.0f} {100*(r[0]/c0[0]-1):+.1f}% 傷{statistics.mean(r[4])/1e4:.1f}萬 P10 {sorted(r[4])[len(r[4])//10]/1e4:.0f} x{mult(t,r[1]):.2f} {INV[r[2]]}{r[3]} {" ".join(full(i) for i in r[1])}',flush=True)
        if F[0][0]<=c0[0]*1.02: break
        cur=F[0][1:4];json.dump([dict(score=r[0],team=[[i,full(i)] for i in r[1]],sid=r[2],gate=r[3]) for r in F[:12]],open(OUTD+f'sw-{t}{alt}.json','w',encoding='utf8'),ensure_ascii=False)
    json.dump([dict(score=r[0],team=[[i,full(i)] for i in r[1]],sid=r[2],gate=r[3]) for r in F[:12]],open(OUTD+f'sw-{t}{alt}.json','w',encoding='utf8'),ensure_ascii=False)
if __name__=='__main__':
    print('池',len(POOL),len(SP1),INV)
    for t in ARG:
        try: climb(t)
        except Exception as e: import traceback;traceback.print_exc();print('失敗',t,flush=True)
