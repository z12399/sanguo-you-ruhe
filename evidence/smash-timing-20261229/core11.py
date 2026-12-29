"""第 80～149 關那一段：新隊對網站舊隊，同一組敵陣，全新種子每格 500 場；規則同 core7。"""
from core7 import *
if __name__=='__main__':
    R0=json.load(open('evidence/smash-retest-20261226/site-teams.json',encoding='utf-8'));NW={x['id']:x for x in json.load(open('evidence/smash-timing-20261229/site-teams.json',encoding='utf-8'))['teams']}
    def key(m):
        k=[k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['ins_tw']==m['ins'] and (x['card']['level']==m['level'] or m['name']=='沙摩柯')]
        assert k,m;return max(k,key=lambda k:CARDS[k]['card']['level'])
    T=lambda x:(tuple(map(key,x['team'])),x['sid'],x['gate']);OLD={x['id']:x for x in R0['teams'] if x['kind']!='低關' and x['id'] in NW};GS=sorted(OLD)
    FF=(80,100,110,120,130,140,149);V=iter(sim([(*c,int(g),f) for g in GS for c in (T(OLD[g]),T(NW[g])) for f in FF],500,1_280_000_000));o={}
    for g in GS:
        a=[round(next(V),1) for _ in FF];b=[round(next(V),1) for _ in FF];d=[y-x for x,y in zip(a,b)];hi=d[3:];o[g]={'floors':FF,'old':a,'new':b}
        print(g,'舊',a,'新',b,'120關起平均差',round(sum(hi)/4,1),flush=True)
    json.dump(o,open(P+'core11.json','w',encoding='utf-8'),ensure_ascii=False);print('低段完成')
