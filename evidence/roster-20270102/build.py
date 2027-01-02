"""由本機唯讀快照產生公開持卡表（2027/1/2）與 12/25 差異。uid 只是快照內序號，不含帳號資料。

用法：python evidence/roster-20270102/build.py   （要有本機 outputs/ 的快照與現行設定檔）
欄位沿用 12/23 版（instance、name、inscription_name、cost、card），另加繁體的 tw、ins_tw。
"""
import json, os, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
import opencc
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(os.environ.get('SG_ROOT', Path(__file__).resolve().parents[2]))
D = ROOT / 'outputs/player-current-cost-source-20261101/v2-with-ui-limits'
C = ROOT / 'outputs/live-config-20261225/config'          # 12/17 改版後的現行設定
CC = opencc.OpenCC('s2t')
FIX = str.maketrans({'羣': '群', '糉': '粽', '淩': '凌', '衆': '眾', '裏': '裡'})
T = lambda s: CC.convert(s or '').translate(FIX).replace('曹衝', '曹沖')
names = {e.get('ID'): e.get('Name') for e in ET.parse(C / 'CardBaseInfo.xml').getroot().iter() if e.get('ID') and e.get('Name')}
skills = {}
for e in ET.parse(C / 'CardSkill.xml').getroot().iter():
    if e.get('ID') and e.get('Name'):
        skills.setdefault(e.get('ID'), e.get('Name'))


def load(tag):
    s = json.loads((D / tag / 'snapshot.public.json').read_text('utf8'))['snapshot']['state']
    return s['cost_source']['owned_card_costs'], s['player_UI_limits']


def row(r):
    c = r['card']; n = names.get(str(c['id'])); i = skills.get(str(c['inscription'])) if c['inscription'] else None
    return {'instance': r['instance'], 'name': n, 'tw': T(n), 'inscription_name': i, 'ins_tw': T(i) if i else '無', 'cost': r['cost'], 'card': c}


old, _ = load('capture20261225')
new, limits = load('capture20270102')
out = {'captured': '2027-01-02', 'source': 'emulator-5582 唯讀記憶體快照（capture20270102，本機 outputs，不入 Git）',
       'limits': limits, 'count': len(new), 'cards': [row(r) for r in new]}
(Path(__file__).parent / 'cards.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', 'utf8')
key = lambda r: (r['card']['id'], r['card']['level'], r['card']['stars'], r['card']['evolve'], r['card']['inscription'])
fmt = lambda k: f"{T(names.get(str(k[0]), str(k[0])))} {k[2]}★ Lv{k[1]} 進化{k[3]} {T(skills.get(str(k[4]), '無')) if k[4] else '無'}"
a, b = Counter(map(key, old)), Counter(map(key, new))
print(len(old), len(new))
print('少了'); [print(' ', fmt(k), f'×{n}') for k, n in sorted((a - b).items())]
print('多了'); [print(' ', fmt(k), f'×{n}') for k, n in sorted((b - a).items())]
