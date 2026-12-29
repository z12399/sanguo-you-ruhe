"""最後一步：把所有選項找到的隊形合成同一池，每個選項都從同一池（換成自己持有的卡）挑，再用全新種子畫第150～320關曲線並換算每週穩定到達關。ladf.py 選項…"""
from lad import *
from lclimb import steady,climb
import random
FC=(150,180,210,250,320);NC=int(os.environ.get('NC','500'))
def cached(J,n,sd,C):
    T=[j for j in dict.fromkeys(J) if (j,n,sd) not in C]
    for j,r in zip(T,sim(T,n,sd) if T else []): C[j,n,sd]=r
    return [C[j,n,sd] for j in J]
def crate(H,n,sd,C):
    J=[(*c,int(g),x) for g in H for c in H[g] for x in F2];R=iter(cached(J,n//2,sd,C))
    return {g:sorted(((sum(next(R) for _ in F2)/2,c) for c in H[g]),key=lambda x:-x[0]) for g in H}
def structs():
    S=seeds();K={g:list(v[:1]) for g,v in S.items()}
    site={x['id']:x for x in json.load(open('evidence/smash-timing-20261229/site-teams.json',encoding='utf-8'))['teams']}
    def key(m): return [k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['ins_tw']==m['ins'] and x['card']['level']==m['level']][0]
    now={g:(tuple(map(key,site[g]['team'])),site[g]['sid'],site[g]['gate']) if g in site else S[g][0] for g in S}
    B=json.load(open(P+'core10.json',encoding='utf-8'))['新']
    for g in K: K[g]+=[now[g],(tuple(B[g]['j'][0]),*B[g]['j'][1:3])]
    for p in glob.glob(P+'lad-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): K[g]+=[(tuple(x[1]),x[2],x[3]) for x in v[:2]]
    return {g:list(dict.fromkeys(v)) for g,v in K.items()},now
if __name__=='__main__':
    K,now=structs();C={};t0=time.time();names=sys.argv[1:] or [n for n in OPT if os.path.exists(P+f'lad-{n}.json') and n!='基準乙'];Z={'網站現用':{}};pick={'網站現用':now}
    print('隊形',sum(map(len,K.values())),flush=True)
    for name in names:
        o={k:v for k,v in OPT[name].items() if k!='sd'};H={g:list(dict.fromkeys((q,s,w) for t,s,w in K[g] for q in proj(t,o))) for g in K}
        a=crate(H,24,1_370_000_000,C);b=crate({g:[c for _,c in a[g][:8]] for g in a},100,1_371_000_000,C);c=crate({g:[x for _,x in b[g][:3]] for g in b},240,1_372_000_000,C);pick[name]={g:c[g][0][1] for g in c}
        print(name,'選完',round(time.time()-t0),'秒',sum(map(len,H.values())),flush=True)
    for name in pick:
        R=iter(cached([(*pick[name][g],int(g),x) for g in K for x in FC],NC,int(os.environ.get('SD','1390000000')),C));Z[name]={g:{'j':[*pick[name][g],int(g),180,45000,60],'v':{str(x):next(R) for x in FC}} for g in K}
        P_=Z[name];s=steady(P_);s2=steady(P_,2);print(f"{name}｜",[round(sum(v['v'][str(x)] for v in P_.values())/26,1) for x in FC],f'第一週 {climb(P_,127)[0]:.1f}｜穩定 {s[0]:.1f}｜＋刷新 {s2[0]:.1f}',flush=True)
        json.dump(Z,open(P+os.environ.get('OUT','ladf.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print('總結完成',round(time.time()-t0),'秒')
