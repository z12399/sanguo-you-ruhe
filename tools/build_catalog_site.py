"""產生網站「圖鑑」頁的資料 site/data/catalog.json：卡片技能、銘文、符文、兵法。

用法：python tools/build_catalog_site.py --config <遊戲現行設定檔資料夾>
  設定檔抓法與版本核對見 docs/catalog-site.md；原始設定檔不進 Git。
只轉字形（簡轉繁）並去掉顏色標記，數值照遊戲原文，不做推算。各星級只差數字的技能合併成 {1★|2★|…}。
"""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import opencc

ROOT = Path(__file__).resolve().parents[1]
CC = opencc.OpenCC('s2t')
FIX = str.maketrans({'羣': '群', '糉': '粽', '淩': '凌', '衆': '眾', '裏': '裡', '啓': '啟', '鈎': '鉤', '爲': '為', '癡': '痴', '衞': '衛', '麪': '麵', '喫': '吃', '鍼': '針'})
WORDS = {'曹衝': '曹沖', '幾率': '機率', '最多隻': '最多只', '複制': '複製', '被複活': '被復活'}
CAMP = {'0': '魏', '1': '蜀', '2': '吳', '3': '群'}
RANK = {'4': 'S', '3': 'A', '2': 'B', '1': 'C', '0': 'D'}
DAY = '一二三四五六'
TIER = ['', '一', '二', '三', '四', '五', '六', '七', '八']
NUM = re.compile(r'\d+(?:\.\d+)?%?')


def T(text):
    out = CC.convert(text or '').translate(FIX)
    for a, b in WORDS.items():
        out = out.replace(a, b)
    return out.strip()


def plain(skill):
    """回傳（類別, 說明）。說明開頭的 [ 主動 ] 拆成類別。"""
    text = T(re.sub(r'\{/?cg[^}]*\}', '', skill.get('Description') or ''))
    text = re.sub(r'\s+', ' ', text)
    m = re.match(r'\[\s*([^\]\s]*)\s*\]?\s*(.*)', text)      # 有一筆原文漏了右括號
    return (m[1], m[2]) if m else ('', text)


def merge(texts):
    """各星級只有數字不同就合併；句型不同則保留清單。"""
    if len(set(texts)) == 1:
        return texts[0]
    if len({NUM.sub('#', t) for t in texts}) > 1:
        return texts
    cols = list(zip(*(NUM.findall(t) for t in texts)))
    it = iter(cols)
    return NUM.sub(lambda m: (lambda c: c[0] if len(set(c)) == 1 else '{' + '|'.join(c) + '}')(next(it)), texts[0])


def base(name):
    return re.sub(r'\d+$', '', name.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    ap.add_argument('--version', required=True, help='設定檔日期，例如 2026-12-25')
    a = ap.parse_args()
    cfg = Path(a.config)
    root = lambda f: ET.parse(cfg / f).getroot()
    skills = {}
    for s in root('CardSkill.xml').iter('Skill'):
        if s.get('Name') is not None:
            skills.setdefault(s.get('ID'), s)
    cards = {c.get('ID'): c for c in root('CardBaseInfo.xml').iter('Card')}
    conflicts = json.loads((ROOT / 'models/inscription-conflicts-guide-20261226.json').read_text('utf8'))
    roster_path = max((ROOT / 'evidence').glob('roster-20??????/cards.json'))
    roster = json.loads(roster_path.read_text('utf8'))
    items_path = max((ROOT / 'evidence').glob('roster-20??????/items.json'))
    items = json.loads(items_path.read_text('utf8'))

    owned = {}
    for r in roster['cards']:
        c = r['card']
        owned.setdefault(str(c['id']), []).append((c['stars'], c['level'], r['ins_tw']))

    def skill_rows(card, stars):
        """每個星級的有效技能（有名字、有說明的），依位置合併各星級。"""
        per = []
        for st in stars:
            node = card.find(f'Skills_{st}')
            row = []
            for y in node if node is not None else []:
                s = skills.get(y.get('ID'))
                if s is None or not s.get('Name').strip():
                    continue            # 沒有名字的是輔助用技能，遊戲畫面也不顯示
                kind, text = plain(s)
                if text:
                    row.append((T(base(s.get('Name'))), kind, text))
            per.append(row)
        if len({tuple(n for n, _, _ in r) for r in per}) == 1:
            out = []
            for i in range(len(per[0])):
                kinds = [r[i][1] for r in per]
                texts = [r[i][2] for r in per]
                # 南華、鄧艾、張寧有一招在低星是別的類別，那幾星把類別寫在說明前面
                texts = [t if k == kinds[-1] else f'〔{k}〕{t}' for k, t in zip(kinds, texts)]
                out.append({'n': per[0][i][0], 'k': kinds[-1], 't': merge(texts)})
            return out
        names = []                           # 高星才多出來的技能
        for r in per:
            names += [x[0] for x in r if x[0] not in names]
        out = []
        for n in names:
            got = [next((x for x in r if x[0] == n), None) for r in per]
            out.append({'n': n, 'k': next(x[1] for x in reversed(got) if x), 't': [x[2] if x else '' for x in got]})
        return out

    def no_list(cid):
        ids = conflicts['cards'].get(cid)
        if ids is None:
            return None
        names, tiers = [], {}
        for i in ids:
            raw = skills[str(i)].get('Name').strip()
            if '缘' in raw or raw.endswith('+'):   # 自己國家與性別的緣、探地牢限定銘文不列
                continue
            n = T(base(raw))
            tiers.setdefault(n, []).append(raw)
            if n not in names:
                names.append(n)
        return names

    out_cards = []

    def add(cid, star_max, extra=None):
        c = cards[cid]
        sk = skill_rows(c, range(1, star_max + 1) if extra is None else [star_max])
        row = {'n': T(c.get('Name')), 'c': CAMP.get(c.get('shili'), ''), 'g': '女' if c.get('Female') == '1' else '男',
               'r': RANK.get(c.get('Rare'), ''), 'm': star_max, 'a': [int(c.get('AT')), int(c.get('APL'))],
               'h': [int(c.get('HP')), int(c.get('HPL'))], 'p': int(c.get('Pre')), 'cost': int(c.get('cost')), 'sk': sk}
        if c.get('Name') != row['n']:
            row['s'] = c.get('Name')
        note = re.findall(r'（(无法[^（）]*|阵亡[^（）]*)）', c.get('desc') or '')
        if note:
            row['note'] = T(note[0])
        if extra:
            row.update(extra)
        else:
            no = no_list(cid)
            if no:
                row['no'] = no
            if cid in owned:
                row['own'] = [[s, l, i] for s, l, i in sorted(owned[cid], reverse=True)]
        out_cards.append(row)
        return row

    guide = [x.get('id') for x in root('CardGuide.xml').iter('Card')]
    skipped = []
    for cid in guide:
        c = cards[cid]
        name = c.get('Name')
        if '*' in name and any(plain(skills[y.get('ID')])[1].count('%') == 0 and T(base(skills[y.get('ID')].get('Name'))) in ('封印', '解印')
                               for y in c.find('Skills_1') if y.get('ID') in skills):
            skipped.append(T(name))          # 遊戲圖鑑裡技能顯示為「封印」的魔王卡，沒有內容可看
            continue
        if any((skills.get(y.get('ID')).get('Name') if y.get('ID') in skills else '') == '食材' for y in c.find('Skills_1')):
            continue                         # 餵經驗用的食物卡
        add(cid, int(c.get('maxstar')))

    # 魔王與邪神：用現行輪替的主王卡
    bosses = {}
    for f in ('SpecialBossLevelInfo.xml', 'GuildBossLevelInfo.xml'):
        if not (cfg / f).exists():
            continue
        for b in root(f).iter('BossInfo'):
            i = int(b.get('id'))
            when = (f'週{DAY[i % 10]}' + ('早' if i < 1010 else '晚')) if i < 1100 else ''
            for y in b.iter('Card'):
                if when and y.get('id') in cards and re.match(r'[魔邪]\*', cards[y.get('id')].get('Name')) and \
                        cards[y.get('id')].get('Name').strip() == b.get('name').strip():
                    bosses.setdefault(y.get('id'), []).append(when)
    bosses['585'] = ['週六邪神']
    bosses['586'] = ['週日邪神']
    for cid, when in bosses.items():
        if cid in cards:
            w = '、'.join(when).replace('早、', '早、')
            m = re.match(r'(週.)早、\1晚$', w)
            add(cid, 5, {'boss': f'{m[1]}早晚' if m else w})

    skins = []
    for s in root('Skin.xml').iter('Skin'):
        c = next(x for x in out_cards if x['n'] == T(cards[s.get('cardid')].get('Name')) and 'boss' not in x)
        sk = [(T(base(skills[y.get('ID')].get('Name'))), *plain(skills[y.get('ID')])) for y in s if y.get('ID') in skills]
        c['skin'] = {'n': T(s.get('name')), 'a': int(s.get('attack')), 'h': int(s.get('hp')),
                     'sk': [{'n': n, 'k': k, 't': t} for n, k, t in sk if n and t]}
        skins.append(c['skin']['n'])

    def plate(guide_file, table_file, tag):
        rare = {x.get('id'): int(x.get('rare')) for x in root(table_file).iter(tag)}
        rows, series = [], {}
        for x in root(guide_file).iter(tag):
            i = x.get('id')
            s = skills[i]
            raw = s.get('Name').strip()
            kind, text = plain(s)
            key = base(raw)
            row = {'n': T(key), 'k': kind, 'tier': rare[i], 'txt': [text]}
            if key != T(key):
                row['s'] = key
            if raw != key:                   # 雷咒1～5 併成一列
                if key in series:
                    series[key]['txt'].append(text)
                    series[key]['tier'] = rare[i]
                    continue
                series[key] = row
                row['lv'] = 1
            rows.append(row)
        for r in rows:
            r['t'] = merge(r.pop('txt'))
        return rows

    ins = plate('InscriptionGuide.xml', 'Inscription.xml', 'Inscription')
    spare = {re.sub(r'\d+$', '', x['name']) if re.search(r'\d$', x['name']) else x['name']: 0 for x in items['inscriptions']}
    for x in items['inscriptions']:
        if x['tier'] >= 5:
            spare[re.sub(r'\d+$', '', x['name'])] += x['count']
    for r in ins:
        if spare.get(r['n']):
            r['bag'] = spare[r['n']]
    runes = plate('RuneGuide.xml', 'Rune.xml', 'Rune')

    grow = {t.get('type'): [int(x.get('Value')) for x in t.iter('Level')] for t in
            ET.parse(ROOT / 'evidence/client-resources/game-google-0.43.3/assets/config/NumberConfig.xml').getroot().iter('GrowType')}
    level = {s['name']: s['level'] for s in items['strategies']}
    strategies = []
    for s in root('Strategy.xml').iter('Strategy'):
        v = grow[s.get('param')]
        text = T(re.sub(r'\{/?cg[^}]*\}', '', s.get('Description'))).replace('%%', '%')
        row = {'n': T(s.get('Name')), 't': text, 'v': v, 'lv': level.get(T(s.get('Name')), 0)}
        if s.get('Name') != row['n']:
            row['s'] = s.get('Name')
        strategies.append(row)

    data = {'version': a.version, 'roster': roster['captured'], 'bag': items['captured'], 'conflicts': conflicts['date'],
            'cards': out_cards, 'ins': ins, 'runes': runes, 'strategies': strategies}
    dst = ROOT / 'site/data/catalog.json'
    dst.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', 'utf8', newline='\n')
    lists = [(r['n'], s['n']) for r in out_cards for s in r['sk'] if isinstance(s['t'], list)]
    print(f"卡 {len(out_cards)}（魔王 {sum('boss' in r for r in out_cards)}）、銘文 {len(ins)}、符文 {len(runes)}、兵法 {len(strategies)}、"
          f"皮膚 {skins}；{dst.stat().st_size:,} bytes")
    print('沒收錄（遊戲圖鑑技能封印中）：', '、'.join(skipped))
    print('各星句型不同、逐星列出：', lists)
    print('沒有技能：', [r['n'] for r in out_cards if not r['sk']])


if __name__ == '__main__':
    main()
