"""Evaluate named lineups on fixed seeds with the fast native main pass."""
import json,sys
sys.path.insert(0,'src')
from sanguo._guild_boss.search import Search
def main():
    spec=json.load(open(sys.argv[1],encoding='utf-8'))
    s=Search(spec['scenario'],spec['out'],processes=spec.get('workers',12),max_size=8,log=lambda *a:print(*a,flush=True))
    names=spec['lineups']
    bad={k:v for k,v in names.items() if not s.valid(tuple(v))}
    for k,v in bad.items():
        print('INVALID',k,sum(s.info(g)['cost'] for g in v),flush=True)
    good={k:v for k,v in names.items() if k not in bad}
    s.evaluate('h',[tuple(v) for v in good.values()],spec['seeds'])
    rep={k:s.report(tuple(v)) for k,v in good.items()}
    for k,v in rep.items():
        v['errors']=s.errors.get(tuple(good[k]))
        print(k,v['cost'],'mean',v['mean'],'p10',v['p10'],'med',v['median'],'max',v['max'],'end',v['mean_end_round'],v['errors'] or '',flush=True)
    (s.out/'summary.json').write_text(json.dumps({'spec':spec,'reports':rep},ensure_ascii=False,indent=1),encoding='utf-8')
    s.stream.close();s.pool.close();s.pool.join()
if __name__=='__main__':main()
