"""節日六種七階 × 所有現有卡（同名取一張）：逐位置放進弱組現用隊。a 粗篩8組→b 前60對12組加場→c 每種前3名進 up.json→conf.py 複驗。"""
from hcs import CC,WG
from up import *
from nc import can
from up3 import show
S={'刻死#':2277,'狂刺#':2278,'誓仇#':2279,'窮奇#':2281,'渾沌#':2282,'饕餮#':2283,'麒麟!':2255,'幻化!':2241}
P='outputs/phone-native/inv/six.json';UP='outputs/phone-native/inv/up.json'
D=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {}
def save(): json.dump(D,open(P,'w',encoding='utf-8'),ensure_ascii=False)
U1={}
for k in sorted(CC,key=lambda k:(CARDS[k]['card']['stars'],CARDS[k]['card']['level'])): U1[cid(k)]=k
PAIR=[(k,z) for k in U1.values() if CARDS[k]['tw']!='諸葛恪' for z,i in S.items() if can(cid(k),int(get(k)['card']['stars']),i)]
def vs(t,k,z):
    old=[a for a in t if cid(a)==cid(k)];o=[]
    if old:
        a=old[0];q=var(a,ins=S[z]);r=tuple(x for x in t if x!=a);o=[r[:p]+(q,)+r[p:] for p in range(len(t))]
    else: o=[t[:i]+(var(k,ins=S[z]),)+t[i+1:] for i in range(len(t))]
    return [q for q in o if ok(q)]
def scan(tag,pairs,groups,n,sd):
    for g in groups:
        if f'{tag}{g}' in D: continue
        t0=time.time();c=tops(g,1)[0];J=[(*c,int(g),165)];K=[None]
        for p in pairs:
            for q in vs(c[0],*p): J.append((q,c[1],c[2],int(g),165));K.append(p)
        R=sim(J,n,sd);d={}
        for p,j,r in zip(K[1:],J[1:],R[1:]): d.setdefault(json.dumps(p,ensure_ascii=False),[]).append((r,list(j[0]),j[1],j[2]))
        D[f'{tag}{g}']={'b':R[0],'v':{p:sorted(v,key=lambda a:-a[0])[:3] for p,v in d.items()}};save()
        print(tag,g,len(J),'隊',f'{time.time()-t0:.0f}秒',flush=True)
def rank(tag,groups,m):
    s={}
    for g in groups:
        v=D[f'{tag}{g}']
        base=max(v['b'],sum(sorted(sum(x[0] for x in y[:m])/len(y[:m]) for y in v['v'].values())[-len(v['v'])//2:])/max(1,len(v['v'])//2)) if tag=='a' else v['b']
        for p,y in v['v'].items(): s.setdefault(p,{})[g]=sum(x[0] for x in y[:m])/len(y[:m])-base
    return sorted(((sum(max(0,x) for x in v.values())/26,p,v) for p,v in s.items()),reverse=True,key=lambda a:a[0])
if __name__=='__main__':
    print(len(PAIR),'對',WG,flush=True);WA=['311','301','304','309','310','317','303','313']
    scan('a',PAIR,WA,8,1_100_000_000);r=rank('a',WA,3);T=[];n={}
    for a,p,v in r:
        z=json.loads(p)[1]
        if len(T)<60 or n.get(z,0)<6: T.append(tuple(json.loads(p)));n[z]=n.get(z,0)+1
    print('入選',len(T),n,flush=True)
    scan('b',T,WG,24,1_110_000_000);r=rank('b',WG,2);n={}
    for a,p,v in r[:40]: k,z=json.loads(p);print(f'{lab(k)} 改 {z} {a:+.2f}｜',' '.join(f'{g}{x:+.0f}' for g,x in sorted(v.items(),key=lambda y:-y[1])[:7]),flush=True)
    UU=json.load(open(UP,encoding='utf-8'));names=[]
    for a,p,v in r:
        k,z=json.loads(p)
        if n.get(z,0)>=3: continue
        n[z]=n.get(z,0)+1;m=f'六種:{lab(k)}改{z}'.replace('+','＋');names.append(m)
        if m in UU: continue
        J=[(tuple(t),s,w,int(g),f,45000,60) for g in WG for _,t,s,w in D[f'b{g}']['v'].get(p,[]) for f in FL]
        UU[m]=[[list(j[0]),*j[1:],x] for j,x in zip(J,sim(J,N,SD))];json.dump(UU,open(UP,'w',encoding='utf-8'),ensure_ascii=False);show(UU,m)
    json.dump(names,open('outputs/phone-native/inv/six-names.json','w',encoding='utf-8'),ensure_ascii=False)
