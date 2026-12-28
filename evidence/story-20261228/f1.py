"""粗測代天宣化（Story 197）：女性卡 8 張。python f1.py 代數。敵方名單照 LevelInfo；7 張＋5 張額外卡。"""
from nh import *
base=raw(K)
def stage197():
    r=json.loads(json.dumps(base)); u=r['playerinfoup']; t=u['card'][0]
    u['card']=[dict(t,id=i,level=l,stars=s,inscription=n) for i,l,s,n in ((75,200,5,2207),(2,200,5,2252),(16,200,5,2291),(19,200,5,2203),(140,1,4,2164),(64,200,5,2252),(15,200,5,2184))]
    u['level']=140; u['name']='tower-197-1'
    ex=lambda i,l,s,n: dict(downplayer=False,cardid=i,cardlevel=l,cardstar=s,cardins=n,cardrune=0,cardskin=0)
    r['specialinfo']={'listextracard':[ex(47,200,5,2154),ex(125,200,4,2255),ex(108,200,4,2184),ex(124,200,4,2149),ex(703,200,5,0)],'listvictoryconditon':[dict(downplayer=False,type=12,value=8)]}
    return r
RAW['197_1']=stage197(); KK='197_1'
if __name__=='__main__':
    F=[x for x in cards if cid(x) in female and C(x)['card']['level']>=45]; print(len(F),' '.join(sorted(desc(x) for x in F)))
    R=random.Random(5); bn=json.loads(os.environ.get('SEED','null'))
    ids={nm[cid(x)]:x for x in F}; 
    A=[211,193,256,192,94,231,39,32]; pop=[(A,s,3) for s in (8,5,3,11)]
    def mut(t):
        a,s,g=t; a=list(a)
        for _ in range(R.choice((1,2,2,3))):
            if R.random()<.35: x=a.pop(R.randrange(8)); a.insert(R.randrange(8),x)
            else:
                x=R.choice(F)
                if x not in a: a[R.randrange(8)]=x
        if R.random()<.3: s,g=R.choice(range(1,12)),R.choice((3,4,5,6))
        return a,s,g
    sc=lambda r:100*r['rate']+3*(12-r['left'])+.3*r['rnd']
    for lv in (80,120,200):
        def ed(r):
            for c in r['playerinfoup']['card']:
                if c['level']>1: c['level']=lv
            for c in r['specialinfo']['listextracard']: c['cardlevel']=lv
        for g in range(int(sys.argv[1])):
            S={json.dumps(p):p for p in pop}
            for _ in range(20000):
                if len(S)>=350: break
                p=mut(R.choice(pop))
                if valid(KK,p[0]): S.setdefault(json.dumps(p),p)
            t='f1_%d_%d'%(lv,g); b=960000000+lv*10000+g*1000
            run(t+'a',KK,list(S.values()),b,12,edit=ed); o=sorted(summary(t+'a',show=False),key=lambda r:-sc(r))[:30]
            run(t+'b',KK,[(r['team'],r['sid'],r['gate']) for r in o],b+500,96,edit=ed); o=sorted(summary(t+'b',show=False),key=lambda r:-sc(r))
            pop=[(r['team'],r['sid'],r['gate']) for r in o[:10]]; r=o[0]
            print('敵%d 代%d %.1f%% 剩%.1f 回%.1f 破牆%d/96 兵%d起%d %s'%(lv,g,100*r['rate'],r['left'],r['rnd'],r['wallbreak'],r['sid'],r['gate'],team(r['team'])),flush=True)
    (OUT/'f1_pop.json').write_text(json.dumps(pop))
