import sys,pickle,os;sys.path.insert(0,'src')
from pathlib import Path
from sanguo._guild_boss import search as S
SCEN=os.environ['SCEN']
out,seed,lineup=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',')
o=Path(out);o.mkdir(parents=True,exist_ok=True)
plan,auth=S.seal_plan(SCEN,o,S.library_path(None));S._init(str(plan),str(auth))
req=S.compose_case(SCEN,lineup,seed,8)
r=S._WORKER.run(req);pickle.dump(S._WORKER.observer.state,open(o/'state.pkl','wb'));print(r['primary_known'],r['ui_round'])
