"""補充：升星中間檔（star）與銘文替換（ins：備用六階＋可洗五階，弱組第160／180關）。"""
from up import *
from nc import can
X={}
def sst(n,i,s,**m): X[f'{n}→{s}★'+('80' if m else '')]=('T',swap(n,i,st=s,**m))
sst('沙摩柯','冥陣',2);sst('沙摩柯','冥陣',4);sst('沙摩柯','冥陣',2,lv=80);sst('沙摩柯','冥陣',3,lv=80);sst('呂布','幻化',2)
S6={'命運!':2251,'吳緣!':2264,'幻化!':2241,'紅瞳!':2242,'青龍!':2247,'白虎!':2248,'開陽!':2254,'麒麟!':2255,'明王!':2258,'魏緣!':2262,'神農!':2252}
S5={'神速':2201,'假死5':2205,'重生5':2164,'冥陣':2203,'還魂':2208,'緩速':2211,'淨化5':2154,'刃甲5':2079,'豪氣':2200,'堅韌':2212,'不屈':2215,'護盾5':2144}
CORE=[('董襲','神速'),('沙摩柯','冥陣'),('甄姬','悟法'),('徐庶','神速'),('曹仁','冥陣'),('陳武','城主'),('鮑三娘','緩速'),('鞠義','衛道'),('于吉','豪氣'),('王越','重生5'),('左慈','幻化'),('童淵','貪狼')]
if __name__=='__main__':
    m=lambda x,f:sum(v for k,v in x.items() if k[1]==f)/len(GR)
    if sys.argv[1]=='star':
        out='outputs/phone-native/inv/up.json';D=json.load(open(out,encoding='utf-8'))
        b=best([d[:-1] for d in D['基準']],[d[-1] for d in D['基準']])
        for n in X:
            if n in D: continue
            J=jobs(X[n]);D[n]=[[list(j[0]),*j[1:],r] for j,r in zip(J,sim(J,N,SD))];json.dump(D,open(out,'w',encoding='utf-8'),ensure_ascii=False)
            u=dict(b)
            for d in D[n]: k=(str(d[3]),d[4]);u[k]=max(u[k],d[-1])
            print(f"{n}｜150關 {m(b,150):.1f}→{m(u,150):.1f}｜175關 {m(b,175):.1f}→{m(u,175):.1f}",flush=True)
    else:
        W=[g for g in GR if max(v['160'] for v in B[g].values())<92];J=[];K=[]
        for g in W:
            for c in tops(g,2):
                J.append((*c,int(g),170));K.append(('基準','',g))
                for n,i in CORE:
                    k0=find(n,i)
                    if k0 not in c[0]: continue
                    cid=get(k0)['card']['id'] if 'id' in get(k0)['card'] else get(k0)['cid'];star=int(get(k0)['card']['stars'])
                    for z,iid in {**S6,**S5}.items():
                        if not can(int(cid),star,iid): continue
                        J.append((tuple(var(k,ins=iid) if k==k0 else k for k in c[0]),*c[1:],int(g),170));K.append((n,z,g))
        print(len(J),'格',W,flush=True);R=sim(J,60,960_000_000);b={};d={}
        for k,r in zip(K,R):
            if k[0]=='基準': b[k[2]]=max(b.get(k[2],0),r)
            else: d.setdefault(k[:2],{});d[k[:2]][k[2]]=max(d[k[:2]].get(k[2],0),r)
        o=sorted(((sum(max(0,x-b[g]) for g,x in v.items())/26,k,v) for k,v in d.items()),key=lambda a:-a[0])
        json.dump([[a,k,v] for a,k,v in o],open('outputs/phone-native/inv/ins.json','w',encoding='utf-8'),ensure_ascii=False)
        for a,k,v in o[:40]: print(f'{k[0]} 改 {k[1]} 全組平均+{a:.2f}｜',' '.join(f'{g}{x-b[g]:+.0f}' for g,x in sorted(v.items(),key=lambda z:b[z[0]]-z[1])[:6]),flush=True)
