import sys,pickle;sys.path.insert(0,'src')
from pathlib import Path
from sanguo._guild_boss import search as S
out,seed,lineup,sid=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','),int(sys.argv[4])
o=Path(out);o.mkdir(parents=True,exist_ok=True)
plan,auth=S.seal_plan('models/boss-rotation-special1002-scenario-20261102-v2.json',o,S.library_path(None));S._init(str(plan),str(auth))
req=S.compose_case('models/boss-rotation-special1002-scenario-20261102-v2.json',lineup,seed,8)
p=req['native_replay_json']['playerinfodown'];p['strategy']=dict(p['strategy'],id=sid,level=60)
r=S._WORKER.run(req);pickle.dump(S._WORKER.observer.state,open(o/'state.pkl','wb'));print(r['primary_known'],r['ui_round'])
