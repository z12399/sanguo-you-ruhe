"""Local refinement around mechanism-designed seed lineups (owned cards only)."""
import json,sys,random
sys.path.insert(0,'src')
from sanguo._guild_boss.search import Search
def main():
    spec=json.load(open(sys.argv[1],encoding='utf-8'))
    s=Search(spec['scenario'],spec['out'],processes=12,max_size=8,inscriptions=spec.get('inscriptions',False),log=lambda *a:print(*a,flush=True))
    g=random.Random(spec.get('rng',7));names=sorted(s.candidates)
    screen=spec['screen_seeds'];pop=[tuple(l) for l in spec['seed_lineups']]
    s.evaluate('seed',pop,screen)
    for gen in range(spec['generations']):
        parents=sorted(pop,key=s.mean,reverse=True)[:spec['keep']]
        kids=[tuple(s.mutate(g,list(g.choice(parents)),names)) for _ in range(spec['children'])]
        s.evaluate('gen%d'%gen,kids,screen)
        pop=sorted(set(parents)|set(kids),key=s.mean,reverse=True)[:spec['keep']]
        print('gen',gen,round(s.mean(pop[0])),pop[0],flush=True)
    top=sorted((l for l,v in s.scores.items() if len(v)>=len(screen)),key=s.mean,reverse=True)[:spec['final']]
    s.evaluate('final',top,spec['final_seeds'])
    top=sorted(top,key=s.mean,reverse=True)
    rep=[s.report(l) for l in top]
    for r in rep:print(r['mean'],r['p10'],r['median'],r['mean_end_round'],r['cost'],r['lineup'],flush=True)
    (s.out/'summary.json').write_text(json.dumps({'spec':spec,'finalists':rep},ensure_ascii=False,indent=1),encoding='utf-8')
    s.stream.close();s.pool.close();s.pool.join()
if __name__=='__main__':main()
