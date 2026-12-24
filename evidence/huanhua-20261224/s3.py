"""闖天關定案複驗：指定擺法 × 第 90／120／150／200 關，全新種子 300 場。"""
from hh import *
FL=[100,150,200];N=300
PICK={'馬騰,5,70':{'ins':['幻化','假死5','淨化5'],'at':['108 呂布 2','114 呂布 2','110 王越 2','112 呂布 2','200 呂布 3','307 華佗 2','305 沙摩柯 5','300 龐德 5','111 文鴦 7']},
 '諸葛亮,5,70':{'ins':['幻化','無'],'at':['115 童淵 5','115 童淵 7','111 文鴦 7']}}
DROP=['111 文鴦','305 沙摩柯','300 龐德','115 童淵','306 鞠義']
if __name__=='__main__':
    ex=json.load(open('s3-extra.json',encoding='utf8')) if Path('s3-extra.json').exists() else {}
    P={**PICK,**ex};T=teams();J=[];L=[];gs=[]
    who=lambda z:M.CARDS[z].get('tw') or M.CARDS[z]['name']
    def add(g,lab,q):
        assert ok(q),(g,lab,cost(q))
        for f in FL: J.append((q,T[g][1],T[g][2],int(g),f));L.append((g,lab,f))
    for v in P.values():
        for x in v['at']:
            g=x.split()[0]
            if g not in gs: gs.append(g);add(g,'原隊',T[g][0])
    for x in DROP:
        g,c=x.split();q=[z for z in T[g][0] if who(z)!=c];assert len(q)==len(T[g][0])-1
        if g in gs: add(g,'拿掉'+c,q)
    for spec,v in P.items():
        n,s,l=spec.split(',')
        for x in v['at']:
            g,c,p=x.split();p=int(p);r=[z for z in T[g][0] if who(z)!=c];assert c=='加入' or len(r)==len(T[g][0])-1,(x,)
            for a in v['ins']: add(g,f'{n}{a} 換{c}→{p}',r[:p-1]+[mk(n,int(s),int(l),a)]+r[p-1:])
    print(len(J),'組 ×',N,flush=True);R=batch(J,N,1500_000_000,f'hh-s3-{os.getpid()}');d={}
    for (g,a,f),r in zip(L,R): d.setdefault(g,{}).setdefault(a,[]).append(round(r,1))
    for g,m in d.items():
        print('##',g,'／'.join(map(str,FL)))
        for a,v in m.items(): print('   ',a,'／'.join(f'{x:.0f}' for x in v),flush=True)
    json.dump([[*x,[list(j[0]),*j[1:]],r] for x,j,r in zip(L,J,R)],open('s3.json','w'),ensure_ascii=False)
