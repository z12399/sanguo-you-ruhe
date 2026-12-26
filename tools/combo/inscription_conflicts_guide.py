"""圖鑑用：遊戲圖鑑內可養的卡（滿星）× 全部銘文，跑原遊戲的銘文衝突函式。

用法（專案根目錄，需要 unicorn 環境）：
  python tools/combo/inscription_conflicts_guide.py --library <libMyGame.so> --part 0 --parts 4 --out part0.json
212 張分 4 段平行跑，各約 26 秒；各段合併後存成 models/inscription-conflicts-guide-*.json。
只回答原遊戲的衝突函式怎麼說，不代表介面或伺服器一定接受。
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'src'), str(Path(__file__).resolve().parent)]
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST  # noqa: E402
from sanguo.loadout_model import LoadoutModel  # noqa: E402
from sanguo.native_battle import NativeBattle  # noqa: E402
import combo_graph as g  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--library', required=True)
ap.add_argument('--part', type=int, default=0)
ap.add_argument('--parts', type=int, default=1)
ap.add_argument('--out', required=True)
a = ap.parse_args()
cat = g.Catalog()
ids = [int(x.get('id')) for x in ET.parse(g.CONFIG / 'CardGuide.xml').getroot().iter('Card')]
ids = [i for i in ids if '*' not in cat.name(i)][a.part::a.parts]
model = LoadoutModel(GameCatalog(RUNTIME_MANIFEST))
backend = NativeBattle(a.library, ROOT, manifest=RUNTIME_MANIFEST)
backend.load_combat_config()
mods = [int(i) for i in cat.inscriptions if i not in ('0', '10000')]
out = {str(i): [x for x in mods if model.native_conflict(
    backend, candidate_slot='inscription', card_id=i, stars=int(cat.cards[i].get('maxstar')),
    existing_skill_id=0, candidate_skill_id=x)['native_conflict']] for i in ids}
Path(a.out).write_text(json.dumps(out), encoding='utf-8')
print('完成', len(out))
