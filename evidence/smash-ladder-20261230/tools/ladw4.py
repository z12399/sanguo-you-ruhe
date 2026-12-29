"""收尾：207 新隊在第70～140關（種子 1_396_000_000），以及網站換隊前後、重搜基準的穩定到達關（ladw3 的七個測點）。"""
from lad import *
from lclimb import steady,climb
FL=(150,160,170,180,210,250,320);LO=(70,80,90,100,110,120,130,140);USE=('200','202','207','305','316')
if __name__=='__main__':
    W=json.load(open(P+'ladw3.json',encoding='utf-8'));A,B=[json.load(open(P+f,encoding='utf-8')) for f in ('ladf.json','ladf2.json')]
    def find_(g,*Z): return [next(x for x in W[g] if x['j']==list(z['基準'][g]['j'][:3])) for z in Z]
    best={g:max(find_(g,A,B),key=lambda x:sum(x['v'][:4])) for g in USE}
    x=best['207'];R=list(sim([(tuple(t['j'][0]),t['j'][1],t['j'][2],207,f) for t in (W['207'][0],x) for f in LO],500,1_396_000_000));print('207 低樓',R[:8],'→',R[8:],flush=True)
    def cv(pick): return {g:{'v':dict(zip(map(str,FL),pick(g)['v']))} for g in W}
    for n,pk in (('網站原本',lambda g:W[g][0]),('網站換 5 組',lambda g:best.get(g,W[g][0])),('重搜第一次',lambda g:find_(g,A)[0]),('重搜第二次',lambda g:find_(g,B)[0])):
        Q=cv(pk);s=steady(Q);s2=steady(Q,2);print(n,f'第一週 {climb(Q,127)[0]:.1f}｜穩定 {s[0]:.1f}｜＋刷新 {s2[0]:.1f}',flush=True)
    json.dump({'best':best,'low207':R},open(P+'ladw4.json','w',encoding='utf-8'),ensure_ascii=False)
