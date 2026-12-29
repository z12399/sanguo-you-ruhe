"""上網站前的複驗：新隊對網站現用隊，第150/160/170/180關，全新種子每格500場。只有四關平均多 3 點以上、且沒有任何一關少超過 2 點才換。"""
from core2 import *
FF=(150,160,170,180);SN={1:'雷暴',3:'石膚',4:'破魔',5:'鼓舞',7:'爆破',8:'復生',9:'毀滅',11:'淨化'}
if __name__=='__main__':
    HI=json.load(open('evidence/smash-invest-20261228/high-floors.json',encoding='utf-8'))['teams'];N={}
    for p in glob.glob(P+'core4-*.json')+glob.glob(P+'core6-*.json'):
        for g,v in json.load(open(p,encoding='utf-8')).items(): N[g]=(tuple(v['隊'][0]),*v['隊'][1:])
    def key(m):
        k=[k for k,x in CARDS.items() if x['tw']==m['name'] and x['card']['stars']==m['star'] and x['card']['level']==m['level'] and x['ins_tw']==m['ins']]
        assert k,m;return k[0]
    OLD={t['id']:(tuple(map(key,t['team'])),t['sid'],t['gate']) for t in HI};GS=sorted(N)
    V=iter(sim([(*c,int(g),f) for g in GS for c in (OLD[g],N[g]) for f in FF],500,1_210_000_000));o=[]
    for g in GS:
        a=[round(next(V),1) for _ in FF];b=[round(next(V),1) for _ in FF];d=[y-x for x,y in zip(a,b)];use=sum(d)/4>=3 and min(d)>=-2
        c=N[g];print(g,'舊',a,'新',b,'換' if use else '不換',SN.get(c[1],c[1]),c[2],cost(c[0]),nm(c[0]),flush=True)
        o.append({'id':g,'use':use,'old_rates':a,'sid':c[1],'gate':c[2],'rates':b,'cost':cost(c[0]),'team':[{'name':get(k)['tw'],'star':get(k)['card']['stars'],'level':get(k)['card']['level'],'ins':get(k)['ins_tw']} for k in c[0]]})
    json.dump({'roster':'2026-12-26（沙摩柯 Lv77）','samples':500,'floors':list(FF),'teams':o},open(P+'core7.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print('複驗完成')
