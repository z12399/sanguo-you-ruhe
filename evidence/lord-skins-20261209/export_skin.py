"""實驗用複本（2026-12-09）：tools/phone-native/export_cases.py 改用 12/1 設定快照，並可在 variant 加 "skins": [卡片編號] 套皮膚。
原工具未修改。"""
"""把 Python 端每場戰鬥的完整原生輸入匯出成手機執行器（sgrun）可讀的檔案。

不在這裡推導任何遊戲資料：每場輸入都由現有的 search.compose_case 產生，
兵法覆寫與 scripts/wednesday_morning_score/strat.py 相同，Replay JSON 位元組與
native_replay.parse_replay_json 交給原生 RapidJSON 的位元組相同。

冷啟動呼叫序列（boot.txt）逐一鏡像 NativeBattle.load_combat_config 與其全部
validate_table 原生呼叫，讓手機端堆積配置順序與 Python 完全一致。

用法（在專案根目錄，PYTHONPATH=src）：
  python tools/phone-native/export_cases.py SPEC.json OUTDIR
SPEC 格式與 strat.py 相同：{"variants": {名稱: {"lineup": [...], "sid": 7, "lvl": 60,
"gate": null, "turns": null}}, "seeds": [...]}；可另加 "scenario"（預設週三早場）。
"""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = Path(r'E:/sanguo-you-ruhe')
sys.path.insert(0, str(ROOT / 'src'))
from sanguo._guild_boss import search as S  # noqa: E402
from sanguo.native_replay import validate_replay_json  # noqa: E402
from sanguo.native_boss import parse_boss_initialization  # noqa: E402
from sanguo.native_battle import COMBAT_REQUIRED_TABLES, GETTERS  # noqa: E402

DEFAULT_SCEN = 'models/boss-rotation-special1002-scenario-20261102-v2.json'
# runner.build_battle 使用的設定清單
MANIFEST = 'evidence/client-resources/runtime-cache-google-20261201/manifest.json'


def manifest_entries():
    document = json.loads((ROOT / MANIFEST).read_text(encoding='utf-8'))
    entries = {}
    for item in document['members']:
        name = item['member'].rsplit('/', 1)[1]
        if name in COMBAT_REQUIRED_TABLES:
            raw = (ROOT / item['path']).read_bytes()
            if len(raw) != item['bytes'] or sha256(raw).hexdigest() != item['sha256']:
                raise SystemExit('XML 與清單不符：' + name)
            entries[name] = dict(item, raw=raw)
    if set(entries) != set(COMBAT_REQUIRED_TABLES):
        raise SystemExit('清單缺少戰鬥設定表')
    return entries


def boot_plan(entries):
    """逐一鏡像 load_combat_config（load_config + validate_table）的原生呼叫。"""
    lines = ['# 由 export_cases.py 產生；順序即 Python 冷啟動的原生呼叫順序']
    for name in COMBAT_REQUIRED_TABLES:
        e = entries[name]
        lines.append(f'XML {name} {e["bytes"]} {e["sha256"]}')
    roots = {name: ET.fromstring(entries[name]['raw']) for name in COMBAT_REQUIRED_TABLES}
    lines.append('INIT')
    for name in COMBAT_REQUIRED_TABLES:
        lines.append('LOAD ' + name)
        if name == 'Strategy.xml':
            rows = list(roots[name].iter('Strategy'))
            ids = [int(r.attrib['ID']) for r in rows]
            if ids != list(range(1, len(rows) + 1)):
                raise SystemExit('Strategy.xml ID 不連續')
            for r in rows:
                lines.append(f'SG {int(r.attrib["ID"])} {int(r.attrib["param"])}')
    for name in COMBAT_REQUIRED_TABLES:
        root = roots[name]
        if name == 'Inscription.xml':
            for row in root.findall('InscriptionList/Inscription'):
                lines.append(f'CG A3B18C {int(row.attrib["id"])}')
            for cand in (2080, 2065, 2000):
                lines.append(f'CG A3B26C 4 5 0 {cand}')
        elif name == 'CardPool.xml':
            for row in root:
                group = int(row.attrib['type']) if 'type' in row.attrib else None
                expected = [int(card.attrib['id']) for card in row]
                if group is not None:
                    getter = {'Conjure': 0x9D5900, 'Rog': 0x9D59F4, 'EntireCompete': 0x9D5AE8}[row.tag]
                    lines.append(f'POOL {getter:X} {group}')
                else:
                    contains = {'Abandon': 0x9D5870, 'NotCopyable': 0x9D58A0, 'Broadcast': 0x9D58D0}[row.tag]
                    for identifier in set(expected) | {-1, (1 << 31) - 1}:
                        lines.append(f'PC {contains:X} {identifier} {int(identifier in expected)}')
        elif name in ('NumberConfig.xml', 'StrategyExpConfig.xml'):
            attribute = 'Value' if name == 'NumberConfig.xml' else 'exp'
            getter = 0xA3C7F0 if name == 'NumberConfig.xml' else 0xA3C974
            for row in root.iter('GrowType'):
                group = int(row.attrib['type'])
                values = [int(level.attrib[attribute]) for level in row]
                for index in range(len(values)):
                    if name == 'StrategyExpConfig.xml':
                        if index == 0:
                            continue
                        lines.append(f'CG {getter:X} {group} {index}')
                    else:
                        lines.append(f'CG {getter:X} {group} {index + 1}')
        else:
            tag, attribute = ('Skin', 'id') if name == 'Skin.xml' else (
                ('Card', 'ID') if name == 'CardBaseInfo.xml' else (
                    ('Strategy', 'ID') if name == 'Strategy.xml' else ('Skill', 'ID')))
            identifiers = [int(node.attrib[attribute]) for node in root.iter(tag)]
            for identifier in dict.fromkeys(identifiers):
                lines.append(f'CGNZ {GETTERS[name]:X} {identifier}')
            duplicates = [i for i, c in Counter(identifiers).items() if c > 1]
            if name == 'CardSkill.xml':
                for identifier in duplicates:
                    lines.append(f'CGNZ {GETTERS[name]:X} {identifier}')
    return '\n'.join(lines) + '\n'


def clean(text):
    return ''.join(ch for ch in str(text) if ch not in '"\\\t\n\r')


# 輪替魔王與軍團邪神（條件情境）走同一條原生初始化：C1 → initPlayers(tuple) → setMaxTurn → initPlayerInfos → Rand → start。
# 邪神請求的 tuple 來自 guild_boss_response 欄位；2026-12-06 起逐場與 Python 比對（見 README）。
KINDS = ('conditional_BossRotation_native_request_v1', 'conditional_Guild_native_request_draft')


_GATE0_WARNED = []


def _warn_gate0():
    # README 2026-12-01 更正：起始回合 0 時原生仍自第 3 回合起每 3 回合施放，不等於「不帶兵法」。
    if not _GATE0_WARNED:
        _GATE0_WARNED.append(True)
        print('警告：gate=0 不會關掉兵法；原生仍從第 3 回合起每 3 回合施放。要比較「不帶兵法」請先查施放紀錄。',
              file=sys.stderr, flush=True)


def export_case(scenario, lineup, seed, sid, lvl, gate, turns, skins=()):
    """與 strat.py 的 case() 相同的輸入覆寫，回傳 sgrun 的一行與說明。另把 skins 指定卡套上皮膚。"""
    request = S.compose_case(scenario, list(lineup), seed, 8)
    for c in request['native_replay_json']['playerinfodown']['card']:
        if c['id'] in SKIN_OF and c['id'] in skins:
            c['skin'] = SKIN_OF[c['id']]
    if request['kind'] not in KINDS:
        raise ValueError('只支援 ' + '、'.join(KINDS))
    p = request['native_replay_json']['playerinfodown']
    if sid is not None:
        p['strategy'] = dict(p['strategy'], id=sid, level=lvl)
    if gate is not None:
        if gate == 0:
            _warn_gate0()
        p['strategystartturn'] = gate
    if turns is not None:
        request['native_replay_json']['turnofstrategy'] = turns
    payload = validate_replay_json(deepcopy(request['native_replay_json']), deepcopy(request['excluded_fields']))
    if payload['specialinfo'] != {'listextracard': [], 'listvictoryconditon': []}:
        raise ValueError('SpecialInfo 非空：執行器尚未支援')
    raw = json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    if '\t' in raw or '\n' in raw:
        raise ValueError('JSON 含分隔字元')
    path = 'attributed/replay/' + sha256(raw.encode('utf-8')).hexdigest() + '.json'
    boss = parse_boss_initialization(request['boss_initialization'], enemy_count=len(payload['playerinfoup']['card']))
    t = boss['native_tuple']
    fields = [path, t['position'], t['nonnegative_gate'], t['card_hp'], request['max_native_turns']]
    for side in ('down', 'up'):
        cards = payload['playerinfo' + side]['card']
        fields.append(len(cards))
        for c in cards:
            fields += [c['id'], c['level'], c['stars'], c['inscription'], c['rune'], c['skin']]
    return fields, raw


# 卡片編號 → 皮膚編號（Skin.xml 12/1）：曹操 1→2 曹孟德、劉備 9→3 劉玄德、孫權 17→4 孫仲謀
SKIN_OF = {1: 2, 9: 3, 17: 4}


def _nocap():
    """環境變數 NOCAP=1：只在程序內把情境的統率上限設為無（上限線用，不代表實際可帶）。"""
    if os.environ.get('NOCAP'):
        from sanguo._guild_boss import io as gio
        orig = gio.read
        def read(name):
            d = orig(name)
            if isinstance(d, dict) and isinstance(d.get('constraints'), dict) and 'cost_cap' in d['constraints']:
                d = deepcopy(d); d['constraints']['cost_cap'] = None
            return d
        gio.read = read


def _memoize_file_pins():
    """匯出期間來源檔不變：快取 io.ref（檔案雜湊），每次回傳複本。只加速，不改輸出。"""
    from sanguo._guild_boss import io as gio
    _nocap()
    original, cache = gio.ref, {}

    def ref(name):
        if name not in cache:
            cache[name] = original(name)
        return deepcopy(cache[name])
    gio.ref = ref


def _job(job):
    scenario, index, name, v, seed = job
    sid, lvl, gate, turns = v.get('sid'), v.get('lvl', 60), v.get('gate'), v.get('turns')
    fields, raw = export_case(scenario, v['lineup'], seed, sid, lvl, gate, turns, tuple(v.get('skins', ())))
    label = clean(f'{name}/{seed}')
    meta = {'index': index, 'variant': name, 'lineup': v['lineup'], 'seed': seed, 'sid': sid,
            'lvl': lvl, 'gate': gate, 'turns': turns, 'skins': v.get('skins', [])}
    return '\t'.join(str(x) for x in [index, label, *fields, raw]), meta


def main():
    args = sys.argv[1:]
    workers = 1
    if '--workers' in args:
        i = args.index('--workers')
        workers = int(args[i + 1])
        del args[i:i + 2]
    if not 1 <= workers <= 3:
        raise SystemExit('--workers 限 1～3（電腦端最多 3 個程序）')
    spec_path, out = Path(args[0]), Path(args[1])
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    scenario = spec.get('scenario') or os.environ.get('SCEN') or DEFAULT_SCEN
    out.mkdir(parents=True, exist_ok=False)
    entries = manifest_entries()
    (out / 'config').mkdir()
    for name, e in entries.items():
        (out / 'config' / name).write_bytes(e['raw'])
    (out / 'boot.txt').write_text(boot_plan(entries), encoding='utf-8', newline='\n')
    jobs = [(scenario, i, name, v, seed) for i, (name, v, seed) in
            enumerate((n, v, s) for n, v in spec['variants'].items() for s in spec['seeds'])]
    _memoize_file_pins()
    if workers == 1:
        results = map(_job, jobs)
    else:
        import multiprocessing
        pool = multiprocessing.Pool(workers, _memoize_file_pins)
        results = pool.imap(_job, jobs, chunksize=8)
    rows, meta = [], []
    for row, m in results:
        rows.append(row)
        meta.append(m)
        if len(rows) % 100 == 0:
            print('exported', len(rows), '/', len(jobs), flush=True)
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (out / 'meta.jsonl').write_text(''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in meta), encoding='utf-8')
    (out / 'export.json').write_text(json.dumps({'scenario': scenario, 'spec': str(spec_path), 'cases': len(rows),
                                                  'manifest': MANIFEST}, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
