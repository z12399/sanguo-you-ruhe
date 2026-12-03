"""export_cases.py 的符文版：基因尾端可加 `#符文ID`，只在匯出時改記憶體內的卡，不改核心程式。

用法與 export_cases.py 相同：
  python tools/phone-native/export_cases_rune.py SPEC.json OUTDIR --workers 3
基因例：`card212+2253#6756`（持有的甄姬，銘文悟法、符文豪氣）、
`new174~80+2200#6758`（假設伏皇后 Lv80，銘文豪氣、符文假死）。

做法（search.apply_hypothetical 本身不支援符文）：
- 先把 `#符文ID` 拆掉，照原流程解出卡與銘文。
- 再把符文寫入該卡 Card14 的 `rune` 欄；Replay JSON 的 `rune`（原生 makeInfo 的 blessing2）就會帶上。
- 統率照 deck_constraints.card_cost：加 CommonConfig RuneCost[稀有度-1]，原型 507（撫眾、御下）再減其參數。
- 符文要求卡為滿星（與 search.py 的 rune_requires_maxstar 相同）。
符文表讀 10/31 執行期設定（與模擬器同一份）。
"""
import os
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'src'))
import export_cases as E  # noqa: E402
from sanguo._guild_boss import search as S  # noqa: E402

CONFIG = HERE.parents[1] / S.CONFIG


def _rune_tables():
    rares = {int(r.get('id')): int(r.get('rare')) for r in ET.parse(CONFIG / 'Rune.xml').getroot().iter('Rune')}
    common = ET.parse(CONFIG / 'CommonConfig.xml').getroot()
    node = common.find('RuneCost')
    fees = [int(node.get(f'L{i}')) for i in (1, 2, 3)]
    skills = {}
    for s in ET.parse(CONFIG / 'CardSkill.xml').getroot().iter('Skill'):
        if s.get('ID') and int(s.get('ID')) in rares:
            skills[int(s.get('ID'))] = (int(s.get('Prototype')), [int(p.get('Value')) for p in s if p.tag.startswith('param')])
    return rares, fees, skills


RUNE_RARE, RUNE_FEE, RUNE_SKILL = _rune_tables()
_original = S.apply_hypothetical


def rune_delta(rune):
    rare = RUNE_RARE[rune]
    add = RUNE_FEE[rare - 1] if 1 <= rare <= 3 else 0
    proto, params = RUNE_SKILL[rune]
    return add - (params[0] if proto == 507 else 0)


def apply_hypothetical_with_rune(lineup, roster, costs):
    stripped, runes = [], []
    for gene in lineup:
        m = re.fullmatch(r'(.*?)(?:#(\d+))?', gene)
        stripped.append(m.group(1))
        runes.append(int(m.group(2)) if m.group(2) else None)
    resolved = _original(stripped, roster, costs)
    cards, _, _ = S.catalog()
    rows = {r['instance']: r for r in roster['cards']}
    for gene, alias, rune in zip(lineup, resolved, runes):
        if rune is None:
            continue
        if rune not in RUNE_RARE:
            raise ValueError('unknown_rune:' + gene)
        card = rows[alias]['observed_current_Card14']
        if card['stars'] != int(cards[card['id']].get('maxstar')):
            raise ValueError('rune_requires_maxstar:' + gene)
        card['rune'] = rune
        row = costs[alias]
        delta = rune_delta(rune)
        costs[alias] = dict(row, card=card, cost=row['cost'] - row.get('rune_delta', 0) + delta, rune_delta=delta)
    return resolved


S.apply_hypothetical = apply_hypothetical_with_rune

# 上限模式（使用者 2026-12-03：最優解線不管持有、等級、統率）：
# 環境變數 SANGUO_CEILING_COST_CAP=數字 時，改寫情境統率上限並允許 Lv90。
# Lv90 對應進化 7（CommonConfig MaxEvolveTimes=7；docs/native-card-evolve.md 原生 getMaxLevel evolve7→90）。
CEILING_CAP = os.environ.get('SANGUO_CEILING_COST_CAP')
if CEILING_CAP:
    S.LEVEL_EVOLVE = {**S.LEVEL_EVOLVE, 90: 7}
    _read = S.io.read

    def read_with_cap(name):
        value = _read(name)
        if isinstance(value, dict) and 'constraints' in value:
            value['constraints']['cost_cap'] = int(CEILING_CAP)
        return value
    S.io.read = read_with_cap

if __name__ == '__main__':
    E.main()
