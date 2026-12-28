"""魔董卓：宋朝成長隊的搜尋（換卡、換位、兵法），用現有卡；看平均、最高與撐過俱滅的場次。python dz4.py 代數 種子"""
import os; os.environ['PROCS']='3'
from dz3 import *
import nh
G,sd=int(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 1; rg=random.Random(sd); KK='198_1'
P=[188,183,58,143,189,210,230,226,YJ1,39,211,191,254,94,152,213,145,229,150,224,90,187,321,220,61,111,175,82,103,298,32,160,67,98,231,215,202,151,193,42,110,158,223,109,203,145,165,71,256,208,60,95,18,13,219]
A=[183,58,188,143,189,210]; pop=[(A,s,3) for s in (8,11,1,7)]+[([183,58,188,143,189,230],8,3),(A+[211],8,3),(A+[254],8,3),(A+[226],8,3),([189,58,188,143,213,210,211],7,3),([189,58,188,143,210,213,211],4,5),([256,58,188,143,210,211,189],8,3),(A+[211],8,3)]
pf=OUT/('dz4_pop.json'); pop=[tuple(x) for x in json.loads(pf.read_text())] if pf.exists() and len(sys.argv)>3 else pop
def mut(t):
    a,s,g=t; a=list(a)
    for _ in range(rg.choice((1,1,2,3))):
        u=rg.random()
        if u<.3: x=a.pop(rg.randrange(len(a))); a.insert(rg.randrange(len(a)+1),x)
        elif u<.5 and len(a)<8: a.insert(rg.randrange(len(a)+1),rg.choice(P))
        elif u<.6 and len(a)>4: a.pop(rg.randrange(len(a)))
        else: a[rg.randrange(len(a))]=rg.choice(P)
    if rg.random()<.3: s,g=rg.choice(range(1,12)),rg.choice((3,4,5,6))
    return a,s,g
def ev(tag,V,b,n):
    run(tag,KK,V,b,n); _,n,R=load(tag); o=[]
    for (v,rs) in R:
        d=[5e8-max(0,x['primary_hp_end']) for x in rs]; o.append(dict(v=tuple(v),m=statistics.mean(d),mx=max(d),r=statistics.mean(x['ui_round'] for x in rs),late=sum(x['ui_round']>=33 for x in rs),w=sum(x>=5e8 for x in d)))
    return o
if __name__=='__main__':
    sc=lambda q:-(q['m']+.15*q['mx'])
    for g in range(G):
        S={json.dumps(p):p for p in pop}
        for _ in range(20000):
            if len(S)>=300: break
            p=mut(rg.choice(pop))
            if 188 in p[0] and len({cid(x) for x in p[0]})==len(p[0]) and valid(KK,p[0]): S.setdefault(json.dumps(p),p)
        t='dz4_%d_%d'%(sd,g); o=sorted(ev(t+'a',list(S.values()),980000000+sd*10**6+g*1000,12),key=sc)[:30]
        o=sorted(ev(t+'b',[q['v'] for q in o],980000500+sd*10**6+g*1000,64),key=sc); pop=[q['v'] for q in o[:10]]; pf.write_text(json.dumps(pop))
        for q in o[:2]: print('代%d 平均%.0f萬 最高%.0f萬 回%.1f 過33回%d/64 勝%d 兵%d起%d %s'%(g,q['m']/1e4,q['mx']/1e4,q['r'],q['late'],q['w'],q['v'][1],q['v'][2],team(q['v'][0])),flush=True)
