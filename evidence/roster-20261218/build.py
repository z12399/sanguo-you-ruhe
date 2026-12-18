"""由本機唯讀快照產生公開持卡表與 12/13 差異。uid 只是快照內序號。"""
import json, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / 'outputs/player-current-cost-source-20261101/v2-with-ui-limits'
C = ROOT / 'outputs/live-config-20261201/config'
names = {e.get('ID'): e.get('Name') for e in ET.parse(C / 'CardBaseInfo.xml').getroot().iter() if e.get('ID') and e.get('Name')}
skills = {}
for e in ET.parse(C / 'CardSkill.xml').getroot().iter():
    if e.get('ID') and e.get('Name'):
        skills.setdefault(e.get('ID'), e.get('Name'))
def load(tag):
    s = json.loads((D / tag / 'snapshot.public.json').read_text('utf8'))['snapshot']['state']
    return s['cost_source']['owned_card_costs'], s['player_UI_limits']
old, _ = load('capture20261213')
new, limits = load('capture20261218')
def row(r):
    c = r['card']
    return {'instance': r['instance'], 'name': names.get(str(c['id'])), 'inscription_name': skills.get(str(c['inscription'])) if c['inscription'] else None,
            'cost': r['cost'], 'card': c}
out = {'captured': '2026-12-18', 'source': 'emulator-5582 唯讀記憶體快照（capture20261218，本機 outputs，不入 Git）',
       'limits': limits, 'count': len(new), 'cards': [row(r) for r in new]}
(Path(__file__).parent / 'cards.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', 'utf8')
key = lambda r: (r['card']['id'], r['card']['level'], r['card']['stars'], r['card']['evolve'], r['card']['inscription'])
fmt = lambda k: f"{names.get(str(k[0]), k[0])} {k[2]}★ Lv{k[1]} 進化{k[3]} {skills.get(str(k[4]), '無銘文') if k[4] else '無銘文'}"
a, b = Counter(map(key, old)), Counter(map(key, new))
print(len(old), len(new))
print('removed'); [print(' ', fmt(k), f'×{n}') for k, n in sorted((a - b).items())]
print('added'); [print(' ', fmt(k), f'×{n}') for k, n in sorted((b - a).items())]
