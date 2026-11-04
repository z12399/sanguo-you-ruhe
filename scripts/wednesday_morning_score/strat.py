"""Run lineups with a patched player strategy (id, level, start gate, manual turns)."""
import json,sys,multiprocessing
sys.path.insert(0,'src')
from sanguo._guild_boss import search as S
import os
SCEN=os.environ.get('SCEN','models/boss-rotation-special1002-scenario-20261102-v2.json')
def case(job):
    lineup,seed,sid,lvl,gate,turns=job
    try:
        req=S.compose_case(SCEN,lineup,seed,8)
        p=req['native_replay_json']['playerinfodown']
        if sid is not None:p['strategy']=dict(p['strategy'],id=sid,level=lvl)
        if gate is not None:p['strategystartturn']=gate
        if turns is not None:req['native_replay_json']['turnofstrategy']=turns
        e=S._WORKER.engine;n0=len(e.strategy_emissions)
        r=S._WORKER.run(req)
        em=e.strategy_emissions[n0:]
        return {'lineup':lineup,'seed':seed,'sid':sid,'lvl':lvl,'gate':gate,'turns':turns,**{k:r[k] for k in('primary_known','ui_round')},
                'strategy_turns':[(x['strategy_id'],x['turn_internal'],x['current_player'])for x in em]}
    except Exception as err:
        if S._WORKER.engine.failure is not None:S._init(*S._PATHS)
        return {'lineup':lineup,'seed':seed,'sid':sid,'error':repr(err)}
def main():
    spec=json.load(open(sys.argv[1],encoding='utf-8'))
    from pathlib import Path
    out=Path(spec['out']);out.mkdir(parents=True,exist_ok=False)
    plan,auth=S.seal_plan(SCEN,out,S.library_path(None))
    jobs=[(tuple(v['lineup']),s,v.get('sid'),v.get('lvl',60),v.get('gate'),v.get('turns')) for v in spec['variants'].values() for s in spec['seeds']]
    names={(tuple(v['lineup']),v.get('sid'),v.get('lvl',60),v.get('gate'),json.dumps(v.get('turns'))):k for k,v in spec['variants'].items()}
    res={}
    with multiprocessing.Pool(spec.get('workers',12),S._init,(str(plan),str(auth))) as pool, open(out/'results.jsonl','x',encoding='utf-8') as f:
        for r in pool.imap_unordered(case,jobs):
            k=names.get((tuple(r['lineup']),r.get('sid'),r.get('lvl'),r.get('gate'),json.dumps(r.get('turns'))),'?')
            r['variant']=k;f.write(json.dumps(r,ensure_ascii=False)+'\n');res.setdefault(k,[]).append(r)
    base=spec.get('control')
    bmap={r['seed']:r.get('primary_known',0) for r in res.get(base,[])}
    for k,rows in res.items():
        v=sorted(r.get('primary_known',0) for r in rows);n=len(v)
        d=[r.get('primary_known',0)-bmap[r['seed']] for r in rows if r['seed'] in bmap]
        import statistics as st
        dd=f"diff {round(st.mean(d))} ±{round(1.96*st.stdev(d)/len(d)**.5)} win {sum(x>0 for x in d)}/{len(d)}" if base and k!=base and len(d)>1 else ''
        err=[r['error'] for r in rows if 'error' in r][:1]
        print(k,'mean',round(sum(v)/n),'p10',v[n//10],'med',v[n//2],'end',round(sum(r.get('ui_round',0) for r in rows)/n,1),dd,err,flush=True)
if __name__=='__main__':main()
