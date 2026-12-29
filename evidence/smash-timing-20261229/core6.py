"""把新時機隊交叉套到其他弱組：起點＝26 組現用隊＋四組新隊＋三張核心隊，含不含文鴦都可以，細修2輪，全新種子 500 場對現用隊。core6.py 敵陣…"""
import os;os.environ['MODE']='no'
import core2 as c2
from core2 import *
c2.LOCK=set();c2.core=lambda t:True;c2.POOL_.append(W)
if __name__=='__main__':
    F=180;Z=json.load(open(P+'six6d.json',encoding='utf-8'))['基準'];S=[];GS=sys.argv[1:];t0=time.time()
    for p in glob.glob(P+'core4-*.json'): S+=[v['隊'] for v in json.load(open(p,encoding='utf-8')).values()]
    for p in glob.glob(P+'core2-core-180-*.json'): S+=[v['隊'] for v in json.load(open(p,encoding='utf-8')).values()]
    S=[(tuple(t),s,w) for t,s,w in S]+[(tuple(v['j'][0]),*v['j'][1:3]) for v in Z.values()];S=list(dict.fromkeys(S));sd=1_190_000_000
    a=rnd({g:S for g in GS},40,sd,F);cur={g:[x for _,x in a[g][:4]] for g in GS};print('交叉',{g:round(a[g][0][0]) for g in GS},flush=True)
    for r in range(2):
        H={g:list(dict.fromkeys(cur[g]+[y for c in cur[g][:3] for y in near(c)])) for g in GS};q=sd+(r+1)*100_000
        a=rnd(H,8,q,F);b=rnd({g:[c for _,c in a[g][:24]]+cur[g][:1] for g in GS},40,q+20_000,F);c=rnd({g:[c for _,c in b[g][:6]] for g in GS},150,q+40_000,F)
        cur={g:[x for _,x in c[g][:4]] for g in GS};print('輪',r,round(time.time()-t0),'秒',{g:round(c[g][0][0]) for g in GS},flush=True)
    V=iter(sim([(*x,int(g),F) for g in GS for x in (cur[g][0],(tuple(Z[g]['j'][0]),*Z[g]['j'][1:3]))],500,1_199_000_000));O={}
    for g in GS:
        v=[next(V),next(V)];O[g]={'新':v[0],'現用':v[1],'隊':cur[g][0]};print(g,'新',v[0],'現用',v[1],cur[g][0][1:],cost(cur[g][0][0]),nm(cur[g][0][0]),flush=True)
    json.dump(O,open(P+f'core6-{GS[0]}.json','w',encoding='utf-8'),ensure_ascii=False);print('共完成',round(time.time()-t0))
