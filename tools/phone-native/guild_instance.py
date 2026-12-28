"""軍團副本六關（GuildInstanceLevelInfo 1100～1105）的手機模擬：組隊、匯出、執行、彙整。

編號撞名：這裡的 1100～1105 是軍團副本；網站和魔王程式的 1100／1101 是邪神董白／張遼
（GuildBossLevelInfo），兩者不同。本檔的關卡一律寫 g1～g6。

敵方：設定檔 GuildInstanceLevelInfo.xml 的卡、等級、星、銘文、符文、兵法與城牆。
下列輸入由伺服器下發、客戶端看不到，這裡明示為假設（可用 stage() 的參數覆寫）：
  首領起始血量＝設定檔 baseHP（全新未受傷）；敵方兵法第 7 回合起（設定檔 AI=7，沿用魔王情境的假設）；
  我方城牆 45000（沿用魔王情境，可用 my_wall 覆寫）；回合上限 40（內部 80）。
我方：evidence/roster-20261226/cards.json（要重現 12/22 的報告，設 SG_ROSTER 指到 roster-20261218）。

隊伍寫法（繁體，空白分隔）：'宋朝 豪氣'、'曹衝 天罡'、'陸抗 悟法 ~80'（假設升到 80）、
'文鴛 推拿5 +豪氣'（假設換銘文；會查原生衝突表）、'辛憲英 ^5'（假設升到 5 星）。銘文名不寫驚嘆號。
"""
from contextlib import contextmanager
from functools import lru_cache
from hashlib import md5, sha256
import json
import msvcrt
import os
from pathlib import Path
import random
import re
import shutil
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import opencc

ROOT = Path(__file__).resolve().parents[2]
CFG = ROOT / 'evidence/client-resources/runtime-cache-google-20261031/assets/config'
STAGE_XML = ROOT / 'evidence/client-resources/runtime-cache-google-20261201/assets/config/GuildInstanceLevelInfo.xml'
ROSTER = Path(os.environ.get('SG_ROSTER', ROOT / 'evidence/roster-20261226/cards.json'))  # 12/22 的報告用 roster-20261218
CONFLICTS = ROOT / 'models/inscription-conflicts-owned-20261208.json'
OUT = ROOT / 'outputs/guild-instance'
ADB = os.environ.get('ADB', str(Path.home() / 'AppData/Local/Android/Sdk/platform-tools/adb.exe'))
PHONE = os.environ.get('SG_PHONE', '')  # 手機序號（adb devices 看得到），不寫進程式
SGRUN = Path(os.environ.get('SGRUN', 'E:/sanguo-you-ruhe/outputs/phone-native/sgrun'))
BOOT = Path(os.environ.get('SG_BOOT', 'E:/sanguo-you-ruhe/outputs/phone-native/db-r3'))
DEST = '/data/local/tmp/sg'
STRATEGY = {0: '不裝兵法', 1: '雷暴', 2: '援兵', 3: '石膚', 4: '破魔', 5: '鼓舞', 6: '骨刺', 7: '爆破', 8: '復生',
            9: '毀滅', 10: '術鏡', 11: '淨化'}
SID = {v: k for k, v in STRATEGY.items()}
LEVEL_EVOLVE = {60: 4, 70: 5, 80: 6}
COST_CAP = 166
INS_COST = [0, 0, 1, 1, 2, 2, 3, 3, 0]

_cc = opencc.OpenCC('s2t')
# opencc 會轉出罕用字，改回台灣常用字
_FIX = str.maketrans({'羣': '群', '糉': '粽', '淩': '凌'})


def T(text):
    return _cc.convert(text or '').translate(_FIX)


CARD = {int(c.get('ID')): c for c in ET.parse(CFG / 'CardBaseInfo.xml').getroot().iter('Card')}
NAME = {i: T(c.get('Name')) for i, c in CARD.items()}
SKILL = {}
for _s in ET.parse(CFG / 'CardSkill.xml').getroot().iter('Skill'):
    SKILL.setdefault(int(_s.get('ID')), _s)
INS_RARE = {int(e.get('id')): int(e.get('rare')) for e in ET.parse(CFG / 'Inscription.xml').getroot().iter('Inscription')
            if e.get('rare')}
INS_NAME = {i: T(SKILL[i].get('Name')).rstrip('!') for i in INS_RARE if i in SKILL}
# 同名銘文有原生技能與銘文兩種編號；只收銘文表裡的，取階級最高的一筆。
INS_BY_NAME = {}
for _i, _n in INS_NAME.items():
    if _n not in INS_BY_NAME or INS_RARE[_i] > INS_RARE[INS_BY_NAME[_n]]:
        INS_BY_NAME[_n] = _i
CONFLICT = {(r['card_id'], r['stars']): {c['id'] for c in r['conflicts']}
            for r in json.loads(CONFLICTS.read_text(encoding='utf-8'))['cards']}


def panel(card_id, level):
    c = CARD[card_id]
    return (float(int(c.get('AT')) + (level - 1) * int(c.get('APL'))),
            float(int(c.get('HP')) + (level - 1) * int(c.get('HPL'))))


def _roster():
    rows = []
    for x in json.loads(ROSTER.read_text(encoding='utf-8'))['cards']:
        rows.append({'card': x['card'], 'cost': x['cost'], 'instance': x['instance']})
    return rows


ROWS = _roster()


def ins_text(card):
    return INS_NAME.get(card['inscription'], str(card['inscription'])) if card['inscription'] else '無銘文'


def label(card):
    return '%s %d★%d %s' % (NAME[card['id']], card['stars'], card['level'], ins_text(card))


@lru_cache(maxsize=None)
def _pick(text):
    parts = text.split()
    name, want, level, new_ins, star = parts[0], None, None, None, None
    for p in parts[1:]:
        if p.startswith('~'):
            level = int(p[1:])
        elif p.startswith('+'):
            new_ins = p[1:]
        elif p.startswith('^'):
            star = int(p[1:])
        elif re.fullmatch(r'\d★(\d+)?', p):
            want = (want or {}) | {'star': int(p[0]), 'level': int(p[2:]) if p[2:] else None}
        else:
            want = (want or {}) | {'ins': p}
    want = want or {}
    hits = [r for r in ROWS if NAME[r['card']['id']] == name
            and ('ins' not in want or ins_text(r['card']) == want['ins'])
            and (want.get('star') is None or r['card']['stars'] == want['star'])
            and (want.get('level') is None or r['card']['level'] == want['level'])]
    if not hits:
        raise ValueError('持卡裡找不到：%s（有：%s）' % (text, '、'.join(
            label(r['card']) for r in ROWS if NAME[r['card']['id']] == name)))
    row = max(hits, key=lambda r: (r['card']['level'], r['card']['stars']))
    card, cost = dict(row['card']), row['cost']
    if star is not None:
        if star > int(CARD[card['id']].get('maxstar') or 5):
            raise ValueError('超過最高星級：' + text)
        card['stars'] = star
    if new_ins is not None:
        old = card['inscription']
        ins = 0 if new_ins == '無' else INS_BY_NAME[new_ins]
        table = CONFLICT.get((card['id'], card['stars']))
        if ins and table is None:
            print('警告：衝突表沒有', label(card), file=sys.stderr)
        if ins and ins in (table or ()):
            raise ValueError('銘文衝突：%s 不能裝 %s' % (label(card), new_ins))
        cost += (INS_COST[INS_RARE[ins] - 1] if ins else 0) - (INS_COST[INS_RARE[old] - 1] if old else 0)
        card['inscription'] = ins
    if level is not None:
        card['level'] = level
        card['evolve'] = max(card['evolve'], LEVEL_EVOLVE.get(level, card['evolve']))
        card['attack'], card['hp'] = panel(card['id'], level)
    return card, cost


def pick(text):
    card, cost = _pick(text)
    return dict(card), cost


def team(text):
    """'宋朝 豪氣／王越 重生5' 或清單。回傳 (cards, 統率)，順便檢查規則。"""
    items = [x.strip() for x in (text.split('／') if isinstance(text, str) else text) if x.strip()]
    got = [pick(x) for x in items]
    cards = [c for c, _ in got]
    cost = sum(c for _, c in got)
    if not 1 <= len(cards) <= 8:
        raise ValueError('隊伍張數 %d' % len(cards))
    names = [NAME[c['id']] for c in cards]
    if len(set(names)) != len(names):
        raise ValueError('同名卡重複：' + '、'.join(names))
    if cost > COST_CAP:
        raise ValueError('統率 %d 超過 %d：%s' % (cost, COST_CAP, '、'.join(names)))
    return cards, cost


@lru_cache(maxsize=None)
def _stage_node(key):
    number = 1099 + int(key[1:])
    for node in ET.parse(STAGE_XML).getroot().findall('LevelInfo'):
        if node.get('id') == str(number):
            return node
    raise ValueError('沒有關卡 ' + key)


def stage(key, hp=None, wall=None, gate=7, sid=None, level=None, scale=1, my_wall=45000):
    """敵方輸入。hp＝首領剩餘血量（預設滿血）；scale＝把首領血量上限放大幾倍（測餘裕用）；my_wall＝我方城牆。"""
    node = _stage_node(key)
    battle = node.find('Battle')
    base = int(int(node.get('baseHP')) * scale)
    if hp and hp > base:
        raise ValueError('剩餘血量不能超過上限，請改用 scale')
    cards = []
    for c in battle.findall('Card'):
        card_id, lv = int(c.get('id')), level or int(c.get('level'))
        attack, blood = panel(card_id, lv)
        cards.append({'uid': 0, 'id': card_id, 'level': lv, 'exp': 0,
                      'stars': min(int(c.get('star')), int(CARD[card_id].get('maxstar') or 5)), 'bless': 0,
                      'inscription': int(c.get('ins') or 0), 'rune': int(c.get('rune') or 0), 'skin': 0, 'evolve': 0,
                      'lucky': 0, 'locked': 0, 'attack': attack, 'hp': blood})
    info = {'name': 'anonymous-up', 'playerid': 0, 'level': int(battle.get('level')), 'icon': int(battle.get('icon')),
            'hp': wall or int(battle.get('HP')), 'strategystartturn': gate, 'serverid': 0,
            'strategy': {'uid': 0, 'id': int(battle.get('StrategyID')) if sid is None else sid,
                         'level': int(battle.get('StrategyLevel')), 'exp': 0, 'locked': 0}, 'card': cards}
    return {'key': key, 'name': T(node.get('name')), 'info': info, 'pos': int(node.get('bossPos')),
            'hp': hp or base, 'base': base, 'max_turns': int(node.get('limitTurn')) * 2, 'my_wall': my_wall}


def tape(seed):
    rng = random.Random(seed)
    return [rng.randint(1, 100) for _ in range(256)]


def payload(st, cards, sid, gate, seed, lvl=60, wall=45000, turns=None):
    return {'playerinfodown': {'name': 'anonymous-down', 'playerid': 0, 'level': 76, 'icon': 4, 'hp': wall,
                               'strategystartturn': gate, 'serverid': 0,
                               'strategy': {'uid': 1, 'id': sid, 'level': lvl if sid else 0, 'exp': 0, 'locked': 0},
                               'card': [dict(c, uid=i + 1) for i, c in enumerate(cards)]},
            'playerinfoup': st['info'], 'randinfo': {'vectorrandom': tape(seed)},
            'specialinfo': {'listextracard': [], 'listvictoryconditon': []},
            'time': {'year': 0, 'month': 0, 'day': 0, 'hour': 0, 'minute': 0, 'second': 0},
            'turnofstrategy': turns or []}


def case_line(index, name, st, body, down, up):
    raw = json.dumps(body, ensure_ascii=False, separators=(',', ':'))
    fields = [index, name, 'attributed/replay/' + sha256(raw.encode()).hexdigest() + '.json', st['pos'], st['hp'],
              st['base'], st['max_turns']]
    for cards in (down, up):
        fields.append(len(cards))
        for c in cards:
            fields += [c['id'], c['level'], c['stars'], c['inscription'], c['rune'], c['skin']]
    return '\t'.join(str(x) for x in fields + [raw])


def _adb(*args, **kw):
    if not PHONE:
        raise SystemExit('請先用環境變數 SG_PHONE 指定手機序號')
    env = dict(os.environ, MSYS_NO_PATHCONV='1')
    return subprocess.run([ADB, '-s', PHONE, *args], env=env, check=True, **kw)


@contextmanager
def _my_turn():
    """自己開的多個批次輪流用手機；行程被結束時鎖會自動放掉。"""
    with (OUT / 'phone.lock').open('a+') as fh:
        while True:
            try:
                fh.seek(0)
                msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(1)
        try:
            yield
        finally:
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)


def _push_sgrun():
    want = md5(SGRUN.read_bytes()).hexdigest()
    have = _adb('shell', 'md5sum %s/gi_sgrun 2>/dev/null || true' % DEST, stdout=subprocess.PIPE).stdout.decode()
    if want not in have:
        _adb('push', str(SGRUN), DEST + '/gi_sgrun', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _adb('shell', 'chmod 755 %s/gi_sgrun' % DEST)


# 手機和其他工作共用：在手機端等到沒有別人的 sgrun 才開始，只排隊、不停別人的程式。
WAIT_IDLE = 'while ps -A -o NAME | grep sgrun | grep -qv gi_sgrun; do sleep 0.3; done'


def _power(low=24, high=28):
    """手機絕不能沒電：開跑前電量不足或太熱就等它回充；讀不到電量當成不能跑。"""
    need = low
    while True:
        text = _adb('shell', 'dumpsys battery', stdout=subprocess.PIPE).stdout.decode('utf-8', 'ignore')
        level, heat = re.search(r'level: (\d+)', text), re.search(r'temperature: (\d+)', text)
        if level and heat and int(level[1]) >= need and int(heat[1]) < 440:
            return int(level[1])
        need = high
        print('手機電量 %s%%、溫度 %s，等它回充' % (level and level[1], heat and int(heat[1]) / 10), flush=True)
        time.sleep(120)


def _run_on_phone(tag, folder, jobs):
    _power()
    if not str(folder).isascii():  # Windows 版 adb 上傳含中文的路徑會整個卡住
        raise SystemExit('批次名稱和路徑只能用英數字：' + str(folder))
    remote = 'gi_%s_%d' % (re.sub(r'\W', '_', tag), time.time_ns() % 10**9)
    _push_sgrun()
    _adb('push', str(folder), DEST + '/' + remote, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        _adb('shell', WAIT_IDLE, timeout=3600)
        started = time.time()
        with (folder / 'result.jsonl').open('wb') as fh:
            _adb('shell', 'cd %s && ./gi_sgrun libMyGame.so %s -j %d' % (DEST, remote, jobs), stdout=fh,
                 stderr=subprocess.DEVNULL, timeout=3000)
    finally:
        _adb('shell', 'rm -r %s/%s' % (DEST, remote), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return started


def run(tag, variants, n, seed0, jobs=6, keep=False, quiet=False):
    """variants＝[(名稱, 關卡 key 或 stage(), 隊伍, 兵法名, 起始回合)]。回傳每個變體的彙整 dict（含逐場）。

    快取：outputs/guild-instance/<tag>.json；輸入相同直接讀，不同則報錯，避免混到舊結果。
    """
    OUT.mkdir(parents=True, exist_ok=True)
    built = []
    for name, st, line, sname, gate in variants:
        st = stage(st) if isinstance(st, str) else st
        cards, cost = team(line)
        built.append((name, st, cards, cost, SID[sname], gate))
    key = [[st['key'], st['hp'], st['info']['strategystartturn'], st['info']['strategy'], st['info']['hp'],
            [[c[f] for f in ('id', 'level', 'stars', 'evolve', 'inscription')] for c in cards], sid, gate]
           + ([st['my_wall']] if st['my_wall'] != 45000 else []) for _, st, cards, _, sid, gate in built]
    cache = OUT / (tag + '.json')
    if cache.exists():
        old = json.loads(cache.read_text(encoding='utf-8'))
        if old['key'] == json.loads(json.dumps(key)) and (old['n'], old['seed0']) == (n, seed0):
            return old['results']
        raise SystemExit('快取輸入不同，換一個 tag：' + tag)
    folder = OUT / ('_' + tag)
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir()
    shutil.copytree(BOOT / 'config', folder / 'config')
    shutil.copy(BOOT / 'boot.txt', folder)
    with (folder / 'cases.tsv').open('w', encoding='utf-8', newline='\n') as fh:
        for j, (_, st, cards, _, sid, gate) in enumerate(built):
            for q in range(n):
                body = payload(st, cards, sid, gate, seed0 + q, wall=st['my_wall'])
                print(case_line(j * n + q, 'v%d/%d' % (j, seed0 + q), st, body, cards, st['info']['card']), file=fh)
    with _my_turn():
        started = _run_on_phone(tag, folder, jobs)
    rows = [json.loads(x) for x in (folder / 'result.jsonl').open(encoding='utf-8', errors='ignore') if x.startswith('{')]
    rows.sort(key=lambda r: r['index'])
    if [r['index'] for r in rows] != list(range(n * len(built))):
        raise SystemExit('%s：結果缺場次 %d／%d' % (tag, len(rows), n * len(built)))
    bad = [r for r in rows if 'error' in r]
    if bad:
        raise SystemExit('%s：%d 場執行錯誤，例：%s' % (tag, len(bad), bad[0]))
    results = []
    for j, (name, st, cards, cost, sid, gate) in enumerate(built):
        z = rows[j * n:(j + 1) * n]
        results.append({'name': name, 'stage': st['key'], 'hp': st['hp'], 'team': [label(c) for c in cards],
                        'cost': cost, 'strategy': '%s 第%d回合起' % (STRATEGY[sid], gate),
                        'damage': [st['hp'] - max(r['primary_hp_end'], 0) for r in z],
                        'round': [r['ui_round'] for r in z],
                        'extra': [[r.get('wall_down'), r.get('down_win')] for r in z] if 'wall_down' in z[0] else None})
    cache.write_text(json.dumps({'key': key, 'n': n, 'seed0': seed0, 'results': results}, ensure_ascii=False),
                     encoding='utf-8')
    if not keep:
        shutil.rmtree(folder)
    if not quiet:
        print('執行 %s：%d 場 %.0f 秒' % (tag, len(rows), time.time() - started), flush=True)
    return results


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * (p * (1 - p) / n + z * z / (4 * n * n)) ** .5 / d
    return max(0., mid - half), min(1., mid + half)


def summary(r):
    d, n = r['damage'], len(r['damage'])
    kill = sum(x >= r['hp'] for x in d)
    miss = [x for x in d if x < r['hp']]
    s = sorted(d)
    krounds = [e for x, e in zip(d, r['round']) if x >= r['hp']]
    return {'n': n, 'kill': kill / n, 'kill_ci': wilson(kill, n), 'mean': statistics.mean(d), 'p10': s[n // 10],
            'median': s[n // 2], 'miss_mean': statistics.mean(miss) if miss else None,
            'miss_round': statistics.mean(e for x, e in zip(d, r['round']) if x < r['hp']) if miss else None,
            'kill_round': statistics.mean(krounds) if krounds else None}


def show(results, sort=True, top=None):
    rows = [(summary(r), r) for r in results]
    if sort:
        rows.sort(key=lambda x: (x[0]['kill'], x[0]['mean']), reverse=True)
    for s, r in rows[:top]:
        print('%s 打死%5.1f%% [%.0f–%.0f] 平均%8.1f萬(%4.1f%%) P10%8.1f萬 沒死時%s 回合 死%s/沒死%s 統%d %s｜%s｜%s' % (
            r['stage'], 100 * s['kill'], 100 * s['kill_ci'][0], 100 * s['kill_ci'][1], s['mean'] / 1e4,
            100 * s['mean'] / r['hp'], s['p10'] / 1e4,
            '%.1f萬' % (s['miss_mean'] / 1e4) if s['miss_mean'] is not None else '－',
            '%.1f' % s['kill_round'] if s['kill_round'] else '－', '%.1f' % s['miss_round'] if s['miss_round'] else '－',
            r['cost'], r['strategy'], r['name'], '／'.join(r['team'])), flush=True)


DONGBAI = '曹衝 天罡／張郃 神速／宋朝 豪氣／文鴛 推拿5／王越 重生5／南華 豪氣'

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    show(run('base-dongbai-v1', [('現用董白隊', 'g%d' % i, DONGBAI, '復生', 3) for i in range(1, 7)], 256, 90000000), sort=False)
