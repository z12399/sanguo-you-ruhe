"""把候選陣容的卡名換成持有快照的 card 鍵，並檢查同名與統率上限 166。

輸入 JSON：{"路線": "魏国路线", "陣容": {"名稱": ["童渊", "左慈*3", "南华#2200", ...]}}
  卡名用設定檔簡體名；「*星」指定星級、「#銘文id」指定銘文；不指定時取星級、等級最高的一張。
輸出 JSON（同檔名加 .resolved.json）：{"route":…, "lineups": {名稱: [card 鍵…]}, "labels": {card 鍵: "名 星★等級 銘文"}, "cost": {名稱: 統率}}
用 venv python 執行（PYTHONPATH=src）。
"""
import json
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, 'src')
from sanguo._guild_boss import io  # noqa: E402

C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
COUNTRY = {'魏国路线': '0', '蜀国路线': '1', '吴国路线': '2'}

spec_path = sys.argv[1]
spec = json.load(open(spec_path, encoding='utf-8'))
sc = io.read('models/boss-rotation-special1002-scenario-20261102-v2.json')
_, _, costs, _ = io.load_sources(sc)
base = {int(e.get('ID')): e for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
skill = {e.get('ID'): e.get('Name') for e in ET.parse(C + 'CardSkill.xml').getroot().iter() if e.get('ID')}
allowed = {COUNTRY[spec['路線']], '3'}

owned = {}
for k, v in costs.items():
    c = v['card']
    b = base.get(c['id'])
    if b is None or c['level'] < 60:
        continue
    owned.setdefault(b.get('Name'), []).append((k, c, v['cost'], b.get('shili')))


def pick(token):
    name, stars, ins = token, None, None
    if '#' in name:
        name, ins = name.split('#')
        ins = int(ins)
    if '*' in name:
        name, stars = name.split('*')
        stars = int(stars)
    rows = [r for r in owned.get(name, []) if (stars is None or r[1]['stars'] == stars)
            and (ins is None or r[1]['inscription'] == ins)]
    if not rows:
        raise SystemExit(f'沒有持有：{token}')
    rows.sort(key=lambda r: (r[1]['stars'], r[1]['level']), reverse=True)
    k, c, cost, shili = rows[0]
    if shili not in allowed:
        raise SystemExit(f'{token} 不屬於本路線可用勢力')
    return k, f"{name} {c['stars']}★{c['level']} {skill.get(str(c['inscription']), '無銘文')}", cost


out = {'route': spec['路線'], 'lineups': {}, 'labels': {}, 'cost': {}}
for lname, tokens in spec['陣容'].items():
    keys, total, names = [], 0, set()
    for t in tokens:
        k, label, cost = pick(t)
        n = label.split()[0]
        if n in names:
            raise SystemExit(f'{lname} 同名卡重複：{n}')
        names.add(n)
        keys.append(k)
        out['labels'][k] = label
        total += cost
    if total > 166:
        raise SystemExit(f'{lname} 統率 {total} 超過 166')
    out['lineups'][lname] = keys
    out['cost'][lname] = total
json.dump(out, open(spec_path.replace('.json', '.resolved.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for lname, keys in out['lineups'].items():
    print(lname, out['cost'][lname], '、'.join(out['labels'][k] for k in keys))
