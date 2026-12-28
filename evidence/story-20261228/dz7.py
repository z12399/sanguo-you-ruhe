"""魔董卓：宋朝升 80 級、補刀、二級銳兵之後再搜尋一次（花資源的假設）。python dz7.py 代數 種子"""
from dz5 import *
import dz4; dz4.rg=rg=random.Random(int(sys.argv[2])+77); dz4.P=P=[x for x in P if x!=188]
h('S銳',188,'补刀',80,evolve=7,rune=6759); G,sd=int(sys.argv[1]),int(sys.argv[2]); pf=OUT/'dz7_pop.json'
Q=lambda a:['S銳' if x==188 else x for x in a]
pop=[(Q(B),8,5),(Q([94,188,143,213,210,189,211]),8,5),(Q([94,188,143,213,211,189,210]),8,5),(Q(B),7,3)]
if __name__=='__main__':
    sc=lambda q:-(q['m']+.15*q['mx'])
    for g in range(G):
        S={json.dumps(p):p for p in pop}
        for _ in range(20000):
            if len(S)>=300: break
            p=mut(rg.choice(pop))
            if 'S銳' in p[0] and len({cid(x) for x in p[0]})==len(p[0]) and valid(KK,p[0]): S.setdefault(json.dumps(p),p)
        t='dz7_%d_%d'%(sd,g); o=sorted(ev(t+'a',list(S.values()),1050000000+sd*10**6+g*1000,12),key=sc)[:30]
        o=sorted(ev(t+'b',[q['v'] for q in o],1050000500+sd*10**6+g*1000,64),key=sc); pop=[q['v'] for q in o[:10]]; pf.write_text(json.dumps(pop))
        for q in o[:2]: print('代%d 平均%.0f萬 最高%.0f萬 回%.1f 過33回%d/64 勝%d 兵%d起%d %s'%(g,q['m']/1e4,q['mx']/1e4,q['r'],q['late'],q['w'],q['v'][1],q['v'][2],team(q['v'][0])),flush=True)
