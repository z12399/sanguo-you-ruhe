"""第 80～149 關換隊：看第 130/140/149 關（每週約從第 127 關重爬），平均多 3 點以上且沒有一關少超過 2 點才換；補測網站要的 70～140 關。"""
from core11 import *
if __name__=='__main__':
    L=json.load(open(P+'core11.json',encoding='utf-8'));S='evidence/smash-timing-20261229/site-teams.json';D_=json.load(open(S,encoding='utf-8'));NW={x['id']:x for x in D_['teams']}
    def key(m):
        k=[k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['ins_tw']==m['ins'] and x['card']['level']==m['level']];assert k,m;return k[0]
    US=[]
    for g,v in L.items():
        d=[v['new'][i]-v['old'][i] for i in (4,5,6)]
        if sum(d)/3>=3 and min(d)>=-2: US.append(g)
    FF=[70,80,90,100,110,120,130,140];V=iter(sim([(tuple(map(key,NW[g]['team'])),NW[g]['sid'],NW[g]['gate'],int(g),f) for g in US for f in FF],500,1_290_000_000));o=[]
    for g in US:
        r=[round(next(V),1) for _ in FF];o.append({k:NW[g][k] for k in ('id','sid','gate','team')}|{'rates':r});print(g,r,flush=True)
    D_['low']={'note':'第 149 關以前那一段也換的敵陣；勝率為第 70～140 關','floors':FF,'teams':o,'check':L};json.dump(D_,open(S,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print('完成')
