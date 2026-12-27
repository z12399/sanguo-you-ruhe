"""探地牢：七階（#）到底值多少？用第 410 關結束時的 108 張牌。
all T：每組敵陣取隊庫前幾隊，比「實際銘文」和「# 全換成最好的五、六階」。
part T：對每個 卡[#]，分別只換銘文、只換卡（銘文跟著走）、把 # 移到別張卡。"""
import sys,os,json,time,collections,re,subprocess
sys.path.insert(0,'E:/sanguo-you-ruhe/.claude/worktrees/beautiful-galileo-9aae89/evidence/dungeon-20261225')
os.chdir('E:/sanguo-you-ruhe/outputs/b27')
import rogsim as R, draft
CF=R.conflicts();own=[tuple(x) for x in json.load(open(R.WORK/'run.json',encoding='utf8'))['owned']];have=dict(own)
enc={n:R.deck([(n,i)])[0] for n,i in own}
S7={i for i,r in R.INS.items() if r==7};S56=[i for i,r in R.INS.items() if r in(5,6) and i in R.INAME]
S56=[i for k,i in {R.INAME[i]:i for i in S56}.items()]
def bat():
    while 1:
        o=subprocess.run([*R.ADB,'shell','dumpsys battery'],capture_output=True,text=True).stdout;v=int(re.search(r'level: (\d+)',o).group(1));t=int(re.search(r'temperature: (\d+)',o).group(1))
        if v>=24 and t<440: return v
        print('電量',v,'溫度',t,'等充電',flush=True);time.sleep(180)
def run(js,n,sd):
    out=[]
    for a in range(0,len(js),4000): bat();out+=R.run(js[a:a+4000],n,seed0=sd,tag='b27')
    return [100*o['win']/o['n'] for o in out]
RT=json.load(open('runteams.json',encoding='utf8'));can=lambda c,i:i not in CF[c[0]]
def teams(l,T,k,n=60):
    rows=[[x[0],x[1]] for x in RT]+draft.own_rows(own,l,k,T);J=[(tuple(enc[x] for x in r[0]),r[1],0,T,l) for r in rows];J=[j for j in J if R.cost(j[0])<=R.cap(T) and not(os.environ.get('NOCARD') and any(R.NAME[c[0]]==os.environ['NOCARD'] for c in j[0]))]
    return J
def strip(js,T,sd,q=(24,120)):
    """逐隊把 # 換成最好的五、六階：先全部拿掉，再一張一張掃（兩輪）。"""
    cur=[tuple((c,s,0) if i in S7 else (c,s,i) for c,s,i in j[0]) for j in js];slots=[[k for k,x in enumerate(j[0]) if x[2] in S7] for j in js]
    for rd in range(1):
        for z in range(max(map(len,slots),default=0)):
            for n in q:
                C=[];L=[]
                for a,j in enumerate(js):
                    if z>=len(slots[a]): continue
                    k=slots[a][z];pool=S56 if n==q[0] else best[a]
                    for i in pool:
                        if can(cur[a][k],i): C.append((cur[a][:k]+((*cur[a][k][:2],i),)+cur[a][k+1:],*j[1:]));L.append((a,i))
                w=run(C,n,sd+rd*10+z);by=collections.defaultdict(list)
                for (a,i),p in zip(L,w): by[a].append((p,i))
                best={a:[i for _,i in sorted(v,reverse=True)[:6]] for a,v in by.items()}
            for a,v in by.items(): k=slots[a][z];cur[a]=cur[a][:k]+((*cur[a][k][:2],max(v)[1]),)+cur[a][k+1:]
    return [(c,*j[1:]) for c,j in zip(cur,js)]
def nm(d): return R.show(d)
if __name__=='__main__':
    W,T=sys.argv[1],int(sys.argv[2]);ids=R.level_ids(T);t0=time.time();print('##',W,'第',T,'關',len(ids),'組敵陣 統率',R.cap(T),'電量',bat(),flush=True)
    J=[j for l in ids for j in teams(l,T,14)];p=run(J,100,7);G=collections.defaultdict(list)
    for j,x in zip(J,p): G[j[4]].append((x,j))
    if W=='all':
        P=[j for l in ids for _,j in sorted(G[l],key=lambda z:-z[0])[:3]]
        # 沒有 # 的隊也列入候選，免得低估「不用七階」的打法
        N=[j for l in ids for _,j in sorted([z for z in G[l] if not any(c[2] in S7 for c in z[1][0])],key=lambda z:-z[0])[:2]]
        H=[j for j in P if any(c[2] in S7 for c in j[0])];Q=strip(H,T,50);a=run(P,400,91);b=run(Q+N,400,91);o={}
        for l in ids:
            x=max((v,j[0]) for v,j in zip(a,P) if j[4]==l);y=max((v,j[0]) for v,j in zip(b,Q+N) if j[4]==l);o[l]=(x[0],y[0],nm(x[1]),nm(y[1]))
        m=lambda k:sum(v[k] for v in o.values())/len(o);use=lambda k:sum(min((100-v[k])/max(v[k],.1),1.2) for v in o.values())/len(o)
        print(f'平均最好勝率 有# {m(0):.1f} 沒有# {m(1):.1f}｜每關平均要用掉的重置/刷新 {use(0):.2f} → {use(1):.2f}｜{time.time()-t0:.0f} 秒',flush=True)
        for l,v in sorted(o.items(),key=lambda z:z[1][1]-z[1][0]): print(f'  {R.ROG[l].get("name")}{l} {v[0]:.0f}→{v[1]:.0f}｜{v[2]}｜{v[3]}')
        json.dump({str(l):v for l,v in o.items()},open(f'rg7b-all-{T}{os.environ.get("NOCARD","")[:0]}{"-no" if os.environ.get("NOCARD") else ""}.json','w',encoding='utf8'),ensure_ascii=False)
    if W=='part':
        P=[sorted(G[l],key=lambda z:-z[0])[0][1] for l in ids if G[l]];A=[]
        for j in P:
            for k,c in enumerate(j[0]):
                if c[2] in S7: A.append((j,k))
        C=[];L=[];rep=lambda t,k,x:t[:k]+(x,)+t[k+1:]
        for a,(j,k) in enumerate(A):
            t=j[0];c=t[k];inn={x[0] for x in t}
            for i in S56:
                if can(c,i): C.append((rep(t,k,(*c[:2],i)),*j[1:]));L.append((a,'銘'))
            for n,e in enc.items():
                if n==os.environ.get('NOCARD'): continue
                if e[0] in inn: continue
                u=rep(t,k,e)
                if R.cost(u)<=R.cap(T): C.append((u,*j[1:]));L.append((a,'卡'))
                u=rep(t,k,(*e[:2],c[2]))
                if can(e,c[2]) and R.cost(u)<=R.cap(T): C.append((u,*j[1:]));L.append((a,'移'))
        w=run(C,30,60);by=collections.defaultdict(list)
        for x,p,c in zip(L,w,C): by[x].append((p,c))
        F=[];M=[]
        for x,v in by.items():
            for _,c in sorted(v,key=lambda z:-z[0])[:5]: F.append(c);M.append(x)
        F2=[j for j,_ in A];w=run(F2+F,400,92);res=[]
        for a,(j,k) in enumerate(A):
            r={'原':w[a]}
            for z in('銘','卡','移'):
                v=[(p,c[0][k]) for p,c,x in zip(w[len(F2):],F,M) if x==(a,z)];r[z]=max(v) if v else (0,None)
            res.append((R.NAME[j[0][k][0]]+'['+R.INAME[j[0][k][2]]+']',R.ROG[j[4]].get('name')+str(j[4]),r))
        by=collections.defaultdict(list)
        for n,l,r in res: by[n].append((l,r))
        for n,v in sorted(by.items(),key=lambda z:-len(z[1])):
            f=lambda z:sum((r[z][0] if z!='原' else r[z]) for _,r in v)/len(v)
            print(f'{n} 用在 {len(v)} 組｜原本 {f("原"):.0f}｜換最好的五六階 {f("銘"):.0f}｜換成別張卡 {f("卡"):.0f}｜同一顆 # 給別張卡 {f("移"):.0f}',flush=True)
            for l,r in v: print('     ',l,round(r['原']),*[f'{z} {r[z][0]:.0f} {R.show((r[z][1],)) if r[z][1] else ""}' for z in('銘','卡','移')])
        print(f'{time.time()-t0:.0f} 秒')
