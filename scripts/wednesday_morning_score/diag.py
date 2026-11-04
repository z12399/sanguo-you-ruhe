"""One fast-pass battle; dump damage sources to the boss and our deaths."""
import json,sys,pickle
sys.path.insert(0,'src')
from collections import defaultdict
from sanguo._guild_boss import search as S
def main():
    out,seed,lineup=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(',')
    from pathlib import Path
    o=Path(out);o.mkdir(parents=True,exist_ok=True)
    plan,auth=S.seal_plan('models/boss-rotation-special1002-scenario-20261102-v2.json',o,S.library_path(None))
    S._init(str(plan),str(auth))
    req=S.compose_case('models/boss-rotation-special1002-scenario-20261102-v2.json',lineup,seed,8)
    r=S._WORKER.run(req)
    st=S._WORKER.observer.state
    pickle.dump(st,open(o/'state.pkl','wb'))
    print(r['primary_known'],r['ui_round'])
if __name__=='__main__':main()
