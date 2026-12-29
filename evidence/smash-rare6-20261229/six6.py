"""六階銘文全測。a 現用隊的卡逐張換；b 隊外的卡（位置沿用 six.json 已定出的最佳格）；c 前段加場複驗。six6.py a|b|c"""
from nc import *
from hcs import WG
S6={v+'!':k for k,v in G.INS_NAME.items() if G.INS_RARE.get(k)==6 and k>=2240}
P='outputs/phone-native/inv/six6.json'
D=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {}
def save(): json.dump(D,open(P,'w',encoding='utf-8'),ensure_ascii=False)
fits=lambda k,i:int(get(k)['card']['inscription'] or 0)!=i and can(cid(k),int(get(k)['card']['stars']),i)
FX=170
def go(tag,g,T,n,sd):
    if f'{tag}{g}' in D: return
    t0=time.time();c=tops(g,1)[0];J=[(*c,int(g),FX)]+[(q,s,w,int(g),FX) for _,q,s,w in T];R=sim(J,n,sd);d={}
    for (p,q,s,w),r in zip(T,R[1:]): d.setdefault(json.dumps(p,ensure_ascii=False),[]).append((r,list(q),s,w))
    D[f'{tag}{g}']={'b':R[0],'v':{p:sorted(v,key=lambda a:-a[0]) for p,v in d.items()}};save();print(tag,g,f'原隊{R[0]:.0f}',len(J),f'{time.time()-t0:.0f}秒',bat()[0],flush=True)
def show(tag,top=30,m=1):
    s={}
    for g in WG:
        for p,v in D.get(f'{tag}{g}',{'v':{}})['v'].items(): s.setdefault(p,{})[g]=sum(x[0] for x in v[:m])/len(v[:m])-D[f'{tag}{g}']['b']
    o=sorted(((sum(max(0,x) for x in v.values())/26,p,v) for p,v in s.items()),key=lambda a:-a[0])
    for a,p,v in o[:top]: k,z=json.loads(p);print(f'{lab(k)}→{z} {a:+.2f}｜',' '.join(f'{g}{x:+.0f}' for g,x in sorted(v.items(),key=lambda y:-y[1])[:7]),flush=True)
    return o
if __name__=='__main__':
    print(len(S6),list(S6),WG,flush=True);m=sys.argv[1]
    if m=='a':
        for g in WG:
            T=[]
            for t,s,w in tops(g,2):
                for k in t:
                    if get(k)['tw']=='諸葛恪': continue
                    for z,i in S6.items():
                        if fits(k,i):
                            q=tuple(var(a,ins=i) if a==k else a for a in t)
                            if ok(q): T.append(((k,z),q,s,w))
            go('a',g,T,24,2_100_000_000)
        show('a',40)
    if m=='b':
        O=json.load(open('outputs/phone-native/inv/six.json',encoding='utf-8'))
        for g in ('311','301','304','309','310','317','303','313'):
            c=tops(g,1)[0];have={cid(k) for k in c[0]};B_={}
            for p,v in O['a'+g]['v'].items():
                k,z=json.loads(p)
                if cid(k) in have or get(k)['tw'] in ('馬騰','諸葛恪'): continue
                for r,q,s,w in v: B_.setdefault(k,[]).append((r,tuple(a.split('|')[0] if a.split('|')[0]==k else a for a in q),s,w))
            top=sorted(B_,key=lambda k:-sum(sorted((x[0] for x in B_[k]),reverse=True)[:5])/5)[:18];T=[]
            for k in top:
                L={}
                for r,q,s,w in B_[k]: L.setdefault(q,[]).append(r)
                for q in sorted(L,key=lambda q:-sum(L[q])/len(L[q])-len(L[q]))[:2]:
                    for z,i in S6.items():
                        if fits(k,i):
                            u=tuple(var(a,ins=i) if a==k else a for a in q)
                            if ok(u): T.append(((k,z),u,c[1],c[2]))
            go('b',g,T,16,2_110_000_000)
        show('b',40)
    if m=='c':
        L={}
        for tag,n in (('a',34),('b',22)):
            for a,p,v in show(tag,0)[:n]: L[p]=1
        print('複驗',len(L),'對',flush=True)
        for g in WG:
            T=[]
            for p in L:
                k,z=json.loads(p)
                for tag in 'ab':
                    for r,q,s,w in D.get(f'{tag}{g}',{'v':{}})['v'].get(p,[])[:2]: T.append(((k,z),tuple(q),s,w))
            go('c',g,T,120,2_120_000_000)
        show('c',40)
