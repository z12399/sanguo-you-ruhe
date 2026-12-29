"""高樓層公平對照：在第 FL 關，「一定含文鴦」和「一定不含文鴦」各用同樣流程（起點複選→細修2輪→全新種子300場）找最好的隊。core5.py 敵陣…"""
import os;os.environ['MODE']='no'
import core2 as c2
from core2 import *
if __name__=='__main__':
    F=int(os.environ.get('FL','400'));Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];C={};C1={};GS=sys.argv[1:];t0=time.time()
    for p in glob.glob(P+'core2-core-180-*.json'): C.update(json.load(open(p,encoding='utf-8')))
    for p in glob.glob(P+'core1-*.json')+glob.glob(P+'core1b-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): C1.setdefault(g,[]).extend(tuple(x[2]) for x in v['前'])
    O={g:{} for g in GS};FIN={}
    for m,sd in (('含文鴦',1_160_000_000),('不含文鴦',1_170_000_000)):
        sd+=F*1000
        if m=='含文鴦': c2.LOCK={38};c2.core=lambda t:38 in set(map(cid,t))
        else: c2.LOCK=set();c2.core=lambda t:38 not in set(map(cid,t))
        cur={}
        for g in GS:
            t,s,w=C[g]['隊'];t=tuple(t);z=(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3]);i=[cid(k) for k in t].index(38)
            L=[(t,s,w),z]+([(x,8,3) for x in dict.fromkeys(C1[g])] if m=='含文鴦' else [(t[:i]+t[i+1:],s,w)]+[(q,s,w) for k in POOL_ for q in [t[:i]+(k,)+t[i+1:]] if ok(q)]+[(tuple(Z[h]['j'][0]),*Z[h]['j'][1:3]) for h in Z])
            cur[g]=[x for x in dict.fromkeys(L) if c2.core(x[0])]
        a=rnd(cur,40,sd,F);cur={g:[x for _,x in a[g][:4]] for g in GS}
        for r in range(2):
            H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:3] for y in near(c)])) for g in GS};q=sd+(r+1)*100_000
            a=rnd(H,8,q,F);b=rnd({g:[c for _,c in a[g][:24]]+cur[g][:1] for g in GS},40,q+20_000,F);c=rnd({g:[c for _,c in b[g][:6]] for g in GS},150,q+40_000,F)
            cur={g:[x for _,x in c[g][:4]] for g in GS};print(m,'輪',r,round(time.time()-t0),'秒',{g:round(c[g][0][0]) for g in GS},flush=True)
        FIN[m]={g:cur[g][0] for g in GS}
    V=iter(sim([(*FIN[m][g],int(g),F) for g in GS for m in FIN],300,1_180_000_000+F*1000))
    for g in GS:
        for m in FIN: O[g][m]=next(V);O[g][m+'隊']=FIN[m][g]
        print(g,'含',O[g]['含文鴦'],'不含',O[g]['不含文鴦'],'｜含',FIN['含文鴦'][g][1:],nm(FIN['含文鴦'][g][0]),'｜不含',FIN['不含文鴦'][g][1:],nm(FIN['不含文鴦'][g][0]),flush=True)
    json.dump(O,open(P+f'core5-{F}-{GS[0]}.json','w',encoding='utf-8'),ensure_ascii=False);print('共完成',round(time.time()-t0))
