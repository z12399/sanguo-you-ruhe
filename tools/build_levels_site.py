"""產生網站「關卡資料」頁的 JSON：爭鋒（ExpeditionInfo.xml）與闖天關（SmashInfo.xml）。

用法：python tools/build_levels_site.py
輸出：site/data/levels-zhengfeng.json、site/data/levels-smash.json
設定檔是簡體，名稱以 opencc s2t 轉繁體（只轉字形，不換用詞）。
"""
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import opencc

ROOT = Path(__file__).resolve().parents[1]
RT = ROOT / 'evidence/client-resources/runtime-cache-google-20261031/assets/config'
PKG = ROOT / 'evidence/client-resources/game-google-0.43.3/assets/config'
cc = opencc.OpenCC('s2t')


def T(text):
    """簡轉繁；「曹冲」的正體是曹沖，opencc 會轉成曹衝。"""
    return cc.convert(text).replace('曹衝', '曹沖')


CARD = {int(e.get('ID')): T(e.get('Name')) for e in ET.parse(RT / 'CardBaseInfo.xml').getroot().iter('Card')}
SKILL = {}
for e in ET.parse(RT / 'CardSkill.xml').getroot().iter():
    if e.get('ID') and e.get('Name'):
        SKILL.setdefault(e.get('ID'), T(e.get('Name')))
# 兵法名取自 Strategy.xml（實機核對：1 雷暴＝爭鋒劉禪關、5 鼓舞、8 復生、11 淨化）。
STRAT = {e.get('ID'): T(e.get('Name')) for e in ET.parse(RT / 'Strategy.xml').getroot().iter('Strategy')}


def strat(sid, lvl):
    if not sid:
        return '無'
    return f"{STRAT.get(sid, '兵法#' + sid)} Lv{lvl}"


def card_list(battle):
    out = []
    if battle is None:
        return out
    for c in battle.findall('Card'):
        rc = c.findall('RandomCard')
        if rc:
            names = '／'.join(CARD.get(int(x.get('id')), x.get('id')) for x in rc)
            out.append({'name': f'隨機：{names}', 'star': int(rc[0].get('star')), 'level': int(rc[0].get('level')),
                        'ins': SKILL.get(rc[0].get('ins'), '無'), 'random': True})
            continue
        ins = c.findall('Inscription')
        it = '／'.join(SKILL.get(x.get('id'), x.get('id')) for x in ins) if ins else SKILL.get(c.get('ins'), '無')
        out.append({'name': CARD.get(int(c.get('id')), c.get('id')), 'star': int(c.get('star')),
                    'level': int(c.get('level')), 'ins': it})
    return out


def zhengfeng():
    root = ET.parse(RT / 'ExpeditionInfo.xml').getroot()
    lv = {l.get('id'): l for l in root.iter('Level')}
    routes = []
    for bf in root.iter('BattleField'):
        stages = []
        for i, b in enumerate(bf.iter('BattleId'), 1):
            l = lv.get(b.get('id'))
            if l is None:
                continue
            stages.append({'stage': i, 'name': T(l.get('name')), 'level': int(l.get('level')), 'wall': int(l.get('HP')),
                           'strategy': strat(l.get('StrategyID'), l.get('StrategyLevel')), 'star': int(l.get('star')),
                           'cards': card_list(l.find('Battle'))})
        routes.append({'name': T(bf.get('name')).replace('国', '國').replace('路线', '路線'), 'stages': stages})
    live = json.loads((ROOT / 'site/data/levels-zhengfeng-live.json').read_text(encoding='utf-8'))
    return {'source': 'ExpeditionInfo.xml（runtime 快取 2026-10-31；魏線第 3 關實機核對相同）', 'routes': routes, **live}


def smash():
    root = ET.parse(PKG / 'SmashInfo.xml').getroot()
    cache = {l.get('id'): l for l in ET.parse(RT / 'SmashInfo.xml').getroot().findall('Level')}
    lv = {l.get('id'): l for l in root.findall('Level')}
    sections = []
    for s in root.findall('Section'):
        lineups = []
        for x in s:
            i = x.get('id')
            l = lv.get(i)
            if l is None:
                lineups.append({'id': i, 'name': '設定檔缺', 'cards': []})
                continue
            c = cache.get(i)
            note = '' if c is not None and ET.tostring(c) == ET.tostring(l) else ('快取版本不同' if c is not None else '快取無此組')
            lineups.append({'id': i, 'name': T(l.get('name')), 'strategy': strat(l.get('StrategyID'), l.get('StrategyLevel')),
                            'cards': card_list(l.find('Battle')), 'note': note})
        sections.append({'start': int(s.get('start')), 'end': int(s.get('end')), 'hide': int(s.get('hide')), 'lineups': lineups})
    live = []
    for p in ('smash-43-20261210/live-20261211', 'smash-20261223', 'smash-20261227', 'smash-20261230'):
        with open(ROOT / 'evidence' / p / 'floors.tsv', encoding='utf-8') as f:
            live += csv.DictReader(f, delimiter='\t')
    return {'source': 'SmashInfo.xml（遊戲包 0.43.3）', 'sections': sections, 'live': live}


def ctext(cards):
    return '、'.join(f"{c['name']} {c['star']}★{c['level']} {c['ins']}" for c in cards)


def md_zhengfeng(d):
    L = ['# 亂世爭鋒：關卡敵陣與進度', '', f"> 本檔由 `tools/build_levels_site.py` 產生，網頁版見 `site/levels.html`。資料來源：{d['source']}。", '',
         f"## 進度（{d['updated']}）", '']
    L += [f"- {p['route']}：{p['stars']}（{p['note']}）" for p in d['progress']]
    L += ['', '## 規則', ''] + [f'- {x}' for x in d['rules']]
    L += ['', '## 用過的陣容', ''] + [f"- {x['route']} {x['stages']}：{x['cards']}；兵法 {x['strategy']}（{x['sim']}）" for x in d['lineups']]
    L += ['', '## 已陣亡（本次活動不能再用）', ''] + [f"- {x['card']}：{x['when']}" for x in d['deaths']]
    L += ['', '## 心得', ''] + [f'- {x}' for x in d['lessons']]
    for r in d['routes']:
        L += ['', f"## {r['name']}", '', '| 關 | 主將 | 主將等級 | 城牆 | 兵法 | 星 | 敵卡（名 星★等級 銘文） |', '|---|---|---|---|---|---|---|']
        L += [f"| {s['stage']} | {s['name']} | {s['level']} | {s['wall']} | {s['strategy']} | {s['star']} | {ctext(s['cards'])} |" for s in r['stages']]
    return '\n'.join(L) + '\n'


def md_smash(d):
    L = ['# 闖天關（Smash）全部層段與敵陣候選', '', f"> 本檔由 `tools/build_levels_site.py` 產生，網頁版見 `site/levels.html#smash`。資料來源：{d['source']}；與 2026-10-31 runtime 快取不同的敵陣在備註標出。", '',
         '- 每一層從該層段的候選敵陣抽一組；「隱藏」是開戰前看不到的卡張數。',
         '- 已確認（第 43～162 層實戰）：設定檔寫 70 的敵卡，實戰等級＝層數＋39；敵方城牆＝3000×（層數−22）；我方城牆 45,000。第 163 層以上未驗證。',
         '- 表中等級是設定檔寫的值，不是實戰等級：大部分寫 70（佔位值），最後兩個層段有幾組寫 220～400。第 163 層以上實戰等級未知（公式是否一路適用、有無上限、寫 220～400 的卡會不會被覆蓋都未驗證）。',
         '- 實戰逐層紀錄：`evidence/smash-43-20261210/live-20261211/floors.tsv`、`evidence/smash-20261223/floors.tsv`、`evidence/smash-20261227/floors.tsv`、`evidence/smash-20261230/floors.tsv`。']
    for s in d['sections']:
        end = '∞' if s['end'] >= 100000 else s['end']
        L += ['', f"## 第 {s['start']}～{end} 層（隱藏 {s['hide']} 張）", '', '| 敵陣 id | 主將 | 兵法 | 敵卡（名 星★等級 銘文） | 備註 |', '|---|---|---|---|---|']
        L += [f"| {l['id']} | {l['name']} | {l.get('strategy', '')} | {ctext(l.get('cards', []))} | {l.get('note', '')} |" for l in s['lineups']]
    return '\n'.join(L) + '\n'


def main():
    out = ROOT / 'site/data'
    zf, sm = zhengfeng(), smash()
    for name, data in (('levels-zhengfeng.json', zf), ('levels-smash.json', sm)):
        (out / name).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        print('寫出', name)
    (ROOT / 'docs/zhengfeng-levels.md').write_text(md_zhengfeng(zf), encoding='utf-8')
    (ROOT / 'docs/smash-levels.md').write_text(md_smash(sm), encoding='utf-8')
    print('寫出 docs/zhengfeng-levels.md、docs/smash-levels.md')


if __name__ == '__main__':
    main()
