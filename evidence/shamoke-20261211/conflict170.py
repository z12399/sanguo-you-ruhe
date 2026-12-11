"""沙摩柯（170）各星級 × 全部銘文的原生衝突檢查（同 tools/combo/inscription_conflicts.py 的函式）。"""
import sys, json
from pathlib import Path
ROOT = Path('.').resolve(); sys.path[:0] = [str(ROOT/'src'), str(ROOT/'tools/combo')]
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.loadout_model import LoadoutModel
from sanguo.native_battle import NativeBattle
import combo_graph as g
cat = g.Catalog(); model = LoadoutModel(GameCatalog(RUNTIME_MANIFEST))
b = NativeBattle(sys.argv[1], ROOT, manifest=RUNTIME_MANIFEST); b.load_combat_config()
out = {}
for st in (1, 5):
    out[st] = [cat.skills[i].get('Name') for i in cat.inscriptions if i != '0' and
               model.native_conflict(b, candidate_slot='inscription', card_id=170, stars=st, existing_skill_id=0, candidate_skill_id=int(i))['native_conflict']]
print(json.dumps(out, ensure_ascii=False))
