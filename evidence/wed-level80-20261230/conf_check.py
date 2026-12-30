"""孟獲、沙摩柯、南華：各星級 × 全部銘文，直接問原生衝突函式（0xA3B26C）"""
import sys,json
from pathlib import Path
ROOT=Path('.').resolve();sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools/combo')]
from sanguo.game_catalog import GameCatalog,RUNTIME_MANIFEST
from sanguo.loadout_model import LoadoutModel
from sanguo.native_battle import NativeBattle
import combo_graph as g
cat=g.Catalog();model=LoadoutModel(GameCatalog(RUNTIME_MANIFEST))
b=NativeBattle(sys.argv[1],ROOT,manifest=RUNTIME_MANIFEST);b.load_combat_config();out={}
for a in sys.argv[2:]:
    c,s=map(int,a.split(':'))
    out[a]=[int(i) for i in cat.inscriptions if i!='0' and model.native_conflict(b,candidate_slot='inscription',card_id=c,stars=s,existing_skill_id=0,candidate_skill_id=int(i))['native_conflict']]
    print(cat.name(c),s,[cat.skills[str(i)].get('Name') for i in out[a]],flush=True)
json.dump(out,open('outputs/bw28/conf_check.json','w'))
