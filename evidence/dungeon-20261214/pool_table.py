"""探地牢選卡池表：CardPool.xml <Rog type=N> × CardBaseInfo × CardSkill（10/31 設定檔快照）。
星級取 maxstar（實戰觀察：S 卡 5★、A/B 卡 4★）；攻／血以 基礎+成長×(等級-1) 計算。
用法: python pool_table.py <等級> > pool.csv
"""
import csv, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'evidence/client-resources/runtime-cache-google-20261031/assets/config'
LV = int(sys.argv[1]) if len(sys.argv) > 1 else 56
FAC = {'0': '魏', '1': '蜀', '2': '吳', '3': '群'}
RAR = {'4': 'S', '3': 'A', '2': 'B', '1': 'C', '0': 'D', '5': 'S+'}
sk = {s.get('ID'): s for s in ET.parse(C / 'CardSkill.xml').getroot().iter('Skill')}
def txt(s):
    d = re.sub(r'\{/?cg[^}]*\}', '', s.get('Description') or '')
    return f"{s.get('Name')}：{d}".strip('：')
cards = {c.get('ID'): c for c in ET.parse(C / 'CardBaseInfo.xml').getroot().iter('Card') if c.get('ID')}
pools = {p.get('type'): [x.get('id') for x in p.iter('Card')] for p in ET.parse(C / 'CardPool.xml').getroot().iter('Rog')}
w = csv.writer(sys.stdout)
w.writerow(['id', '名稱', '稀有', '星', '勢力', '女', '統率', f'攻Lv{LV}', f'血Lv{LV}', '速', '卡池', '技能'])
for cid in sorted({i for v in pools.values() for i in v}, key=int):
    c = cards[cid]; st = int(c.get('maxstar'))
    node = c.find(f'Skills_{st}')
    skills = [sk.get(s.get('ID')) for s in (list(node) if node is not None else [])]
    skills = [txt(s) for s in skills if s is not None and s.get('NE') != '主公' and (s.get('Description') or '')]
    at = int(c.get('AT')) + int(c.get('APL')) * (LV - 1); hp = int(c.get('HP')) + int(c.get('HPL')) * (LV - 1)
    w.writerow([cid, c.get('Name'), RAR.get(c.get('Rare')), st, FAC.get(c.get('shili'), c.get('shili')), c.get('Female') or '',
                c.get('cost'), at, hp, c.get('Pre'), ''.join(t for t in '01234' if cid in pools[t]), ' ／ '.join(skills)])
