"""闖天關（客戶端 Smash 模式）關卡紀錄：由 SmashInfo.xml 產生每個區段的候選敵陣、敵卡技能與銘文。

輸出 JSON（全部區段與關卡）與指定區段的 Markdown 表。只讀設定檔，不推論伺服器行為。
用法：python tools/smash_record.py OUT.json [OUT.md 區段起始層...]
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from sanguo._guild_boss import search as S  # noqa: E402

CONFIG = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
SOURCES = {'runtime_cache_20261031': CONFIG + 'SmashInfo.xml',
           'packaged_0.43.3': 'evidence/client-resources/game-google-0.43.3/assets/config/SmashInfo.xml'}
COUNTRY = {'0': '群', '1': '蜀', '2': '吳', '3': '魏'}


def skills():
    table = {}
    for e in ET.parse(ROOT / (CONFIG + 'CardSkill.xml')).getroot().iter('Skill'):
        if e.get('Name'):
            table[int(e.get('ID'))] = (e.get('Name').strip(), re.sub(r'\{/?cg[^}]*\}', '', e.get('Description') or ''))
    return table


def strategies():
    return {int(e.get('ID')): e.get('Name') for e in ET.parse(ROOT / (CONFIG + 'Strategy.xml')).getroot().iter('Strategy')}


def card(cid, star, level, ins, options, sk, cards):
    row = cards[cid]
    node = row.find('Skills_%d' % star)
    names = [sk[int(x.get('ID'))][0] for x in node if x.get('ID') and int(x.get('ID')) in sk] if node is not None else []
    return {'card_id': cid, 'name': row.get('Name'), 'country': COUNTRY.get(row.get('shili'), row.get('shili')),
            'stars': star, 'level': level, 'wait': int(row.get('Pre')),
            'inscription': {'id': ins, 'name': sk[ins][0], 'text': sk[ins][1]} if ins else None,
            'inscription_options': [{'id': i, 'name': sk[i][0], 'rate': r, 'text': sk[i][1]} for i, r in options],
            'skills': names}


def main():
    sk, st = skills(), strategies()
    cards, _, _ = S.catalog()
    path = ROOT / SOURCES['runtime_cache_20261031']
    root = ET.parse(path).getroot()
    levels = {}
    for node in root.findall('Level'):
        if node.find('Battle') is None:
            continue
        slots = []
        for c in node.find('Battle'):
            rc = c.findall('RandomCard')
            if rc:
                slots.append({'random_card': [dict(card(int(x.get('id')), int(x.get('star')), int(x.get('level')),
                                                       int(x.get('ins') or 0), [], sk, cards), rate=int(x.get('rate')))
                                              for x in rc]})
            else:
                options = [(int(x.get('id')), int(x.get('rate'))) for x in c.findall('Inscription')]
                slots.append(card(int(c.get('id')), int(c.get('star')), int(c.get('level')), int(c.get('ins') or 0),
                                  options, sk, cards))
        sid = int(node.get('StrategyID'))
        levels[int(node.get('id'))] = {'level_id': int(node.get('id')), 'name': node.get('name'),
            'player_level': int(node.get('level')), 'hp_attr': int(node.get('HP')),
            'strategy': {'id': sid, 'name': st.get(sid), 'level': int(node.get('StrategyLevel'))},
            'ai': int(node.get('AI')), 'slots': slots}
    sections = []
    for s in root.findall('Section'):
        pool = [int(x.get('id')) for x in s.findall('Level')]
        sections.append({'floors': [int(s.get('start')), int(s.get('end'))], 'hidden_cards': int(s.get('hide')),
                         'pool': pool, 'pool_unique': sorted(set(pool)),
                         'pool_note': '同一 id 在池中重複出現時，客戶端 randSmashId 依清單索引均勻抽，重複者機率加倍'})
    doc = {'kind': 'smash_level_record', 'mode': '闖天關（客戶端內部名 Smash）',
           'source': {k: {'path': v, 'sha256': sha256((ROOT / v).read_bytes()).hexdigest()} for k, v in SOURCES.items()},
           'used': 'runtime_cache_20261031', 'sections': sections, 'levels': levels}
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if len(sys.argv) > 2:
        md = []
        for start in sys.argv[3:]:
            sec = next(s for s in sections if str(s['floors'][0]) == start)
            md.append('### 第 %d～%d 層（隱藏 %d 張；候選 %d 組）\n' % (*sec['floors'], sec['hidden_cards'], len(sec['pool_unique'])))
            for lid in sec['pool_unique']:
                lv = levels[lid]
                md.append('**%d %s**（兵法 %s Lv%d，AI %d）\n' % (lid, lv['name'], lv['strategy']['name'], lv['strategy']['level'], lv['ai']))
                md.append('| 格 | 卡 | 星 | 等級 | 等待 | 銘文 |\n|---|---|---|---|---|---|')
                for i, slot in enumerate(lv['slots'], 1):
                    rows = slot['random_card'] if 'random_card' in slot else [slot]
                    for j, c in enumerate(rows):
                        ins = c['inscription']['name'] if c['inscription'] else '／'.join(o['name'] for o in c['inscription_options']) + '（擇一）' if c['inscription_options'] else '—'
                        tag = '%d%s' % (i, '' if len(rows) == 1 else '（隨機%s，權重 %d）' % ('ABCD'[j], c['rate']))
                        md.append('| %s | %s | %d★ | %d | %d | %s |' % (tag, c['name'], c['stars'], c['level'], c['wait'], ins))
                md.append('')
        Path(sys.argv[2]).write_text('\n'.join(md) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
