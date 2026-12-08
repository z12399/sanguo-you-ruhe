"""用原遊戲的銘文衝突函式（libMyGame.so 0xA3B26C），建立「持有卡 × 可取得銘文」的衝突表。

用法（專案根目錄，PYTHONPATH=src）：
  python tools/combo/inscription_conflicts.py --library <libMyGame.so> --out models/inscription-conflicts-owned-20261208.json

只回答「原遊戲的衝突函式說會不會衝突」，不代表介面或伺服器一定接受（見 loadout_model.native_conflict）。
附帶比對推定規則：銘文與卡上任一技能 Prototype 相同、或同在 Inscription.xml 的 ConflictArray 內。
"""
import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST  # noqa: E402
from sanguo.loadout_model import LoadoutModel  # noqa: E402
from sanguo.native_battle import NativeBattle  # noqa: E402
import combo_graph as g  # noqa: E402


def predicted(cat, groups, card_id, stars, ins_id):
    proto = cat.skills[ins_id].get('Prototype')
    protos = {cat.skills[i].get('Prototype') for i in cat.card_skill_ids(card_id, stars) if i in cat.skills}
    if proto in protos:
        return True
    return any(proto in grp and protos & grp for grp in groups)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--library', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    cat = g.Catalog()
    root = ET.parse(g.CONFIG / 'Inscription.xml').getroot()
    groups = [{s.get('id') for s in arr.iter('Skill')} for arr in root.find('ConflictSkills').iter('ConflictArray')]
    roster = json.load(open(g.ROSTER, encoding='utf-8'))
    cards = sorted({(r['observed_current_Card14']['id'], r['observed_current_Card14']['stars']) for r in roster['cards']})
    model = LoadoutModel(GameCatalog(RUNTIME_MANIFEST))
    backend = NativeBattle(a.library, ROOT, manifest=RUNTIME_MANIFEST)
    backend.load_combat_config()
    mods = [i for i in cat.inscriptions if i != '0']
    rows, mismatch = [], 0
    for card_id, stars in cards:
        bad = []
        for i in mods:
            native = model.native_conflict(backend, candidate_slot='inscription', card_id=card_id, stars=stars,
                                           existing_skill_id=0, candidate_skill_id=int(i))['native_conflict']
            guess = predicted(cat, groups, card_id, stars, i)
            mismatch += native != guess
            if native:
                bad.append({'id': int(i), 'name': cat.skills[i].get('Name'), 'rule_agrees': guess == native})
            elif guess:
                bad.append({'id': int(i), 'name': cat.skills[i].get('Name'), 'native': False, 'rule_agrees': False})
        rows.append({'card_id': card_id, 'name': cat.name(card_id), 'stars': stars,
                     'conflicts': [b for b in bad if b.get('native', True)],
                     'rule_only': [b for b in bad if b.get('native') is False]})
    Path(a.out).write_text(json.dumps({
        'kind': 'native_inscription_conflict_table', 'function_va': '0xa3b26c',
        'scope': '原遊戲衝突函式；不含介面或伺服器其他限制。existing_skill_id=0（未裝符文）。',
        'roster': str(g.ROSTER.relative_to(ROOT)), 'inscriptions_checked': len(mods),
        'rule': '同 Prototype 或同 ConflictArray', 'rule_mismatches': mismatch, 'cards': rows},
        ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(cards)} 張卡 × {len(mods)} 個銘文；推定規則與原生不一致 {mismatch} 組')


if __name__ == '__main__':
    main()
