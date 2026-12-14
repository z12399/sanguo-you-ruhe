"""通天塔一般對戰匯出器：我方持有陣容（不換銘文）對 TowerInfo.xml 某層的固定敵陣，含 SpecialInfo。

沿用 export_smash.py 的冷啟動與一般對戰路線（sgrun pos<0）。sgrun 的 run_normal 已在 start 前
呼叫原生 setCardBattleSpecialInfo(0x9D70E4)，所以 ExtraCard（開場就在場上的卡）與 VictoryCondition
直接寫進 Replay JSON 的 specialinfo，由原生處理；不在主機端解讀勝利條件。

我方：search.compose_case（持有快照、同名與銘文衝突檢查），只取 playerinfodown。
敵方：TowerInfo.xml <Level Floor=…> 原文：卡、等級、星級、城牆 HP、兵法；SpecialInfo 原樣轉入。

SPEC：{"floor":78, "seeds":[...], "player_wall":45000, "max_turns":80,
       "variants":{名稱:{"lineup":["card146",...], "sid":11, "lvl":60, "gate":0}}}
待驗證假設：我方城牆 45000（闖天關實測主角 Lv76）、敵方兵法起始回合 0、敵卡 evolve 7（Lv99）、回合上限 40。
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import random
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'tools' / 'phone-native'))
from sanguo._guild_boss import search as S  # noqa: E402
from sanguo.native_replay import validate_replay_json  # noqa: E402
import export_cases as E  # noqa: E402

TOWER = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/TowerInfo.xml'
SCEN = 'models/boss-rotation-special1002-scenario-20261102-v2.json'
LEVEL_EVOLVE = {1: 0, 60: 4, 70: 5, 80: 6, 90: 7}
TAPE = 256


def tower_level(floor):
    for node in ET.parse(ROOT / TOWER).getroot().iter('Level'):
        if node.get('Floor') == str(floor):
            return node
    raise SystemExit('TowerInfo 找不到 Floor=%s' % floor)


def flag(v):
    return (v or 'false') in ('true', '1')


def build(spec, name, v, seed):
    request = S.compose_case(SCEN, list(v['lineup']), seed, 8)
    payload = deepcopy(request['native_replay_json'])
    down = payload['playerinfodown']
    down['hp'] = v.get('player_wall', spec.get('player_wall', 45000))
    if 'down_cards' in v:  # 直接指定我方卡（例如他人攻略回放的陣容），uid 依序重編
        down['card'] = [dict(c, uid=i + 1) for i, c in enumerate(v['down_cards'])]
        if 'player_level' in v:
            down['level'] = v['player_level']
    down['strategy'] = dict(down['strategy'], id=v.get('sid', 11), level=v.get('lvl', 60))
    down['strategystartturn'] = v.get('gate', 0)
    node = tower_level(spec['floor'])
    cards = []
    for c in node.find('Battle'):
        level = int(c.get('level'))
        cards.append({'uid': 0, 'id': int(c.get('id')), 'attack': 0.0, 'hp': 0.0, 'level': level, 'exp': 0,
                      'stars': int(c.get('star')), 'locked': 0, 'bless': 0, 'lucky': 0,
                      'evolve': spec.get('enemy_evolve', LEVEL_EVOLVE.get(level, 7)),
                      'inscription': int(c.get('ins') or 0), 'rune': 0, 'skin': 0})
    payload['playerinfoup'] = {'name': 'tower-' + node.get('Floor'), 'playerid': 0, 'level': int(node.get('level')),
                               'icon': int(node.get('icon')), 'hp': int(node.get('HP')),
                               'strategystartturn': spec.get('enemy_gate', 0), 'serverid': 0,
                               'strategy': {'uid': 0, 'id': int(node.get('StrategyID')),
                                            'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0},
                               'card': cards}
    extra, victory = [], []
    special = node.find('SpecialInfo')
    if special is not None:
        for row in special:
            if row.tag == 'ExtraCard':
                extra.append({'downplayer': flag(row.get('down')), 'cardid': int(row.get('id')),
                              'cardlevel': int(row.get('level')), 'cardstar': int(row.get('star')),
                              'cardins': int(row.get('ins') or 0), 'cardrune': int(row.get('rune') or 0),
                              'cardskin': int(row.get('skin') or 0)})
            elif row.tag == 'VictoryCondition':
                victory.append({'downplayer': flag(row.get('down')), 'type': int(row.get('type') or 0),
                                'value': int(row.get('value') or 0)})
            else:
                raise SystemExit('不支援的 SpecialInfo 子節點 %s' % row.tag)
    payload['specialinfo'] = {'listextracard': extra, 'listvictoryconditon': victory}
    tape_rng = random.Random(seed)
    payload['randinfo'] = {'vectorrandom': list(v['tape']) if 'tape' in v else [tape_rng.randint(1, 100) for _ in range(TAPE)]}  # tape：實戰回放的亂數帶，用來對帳
    payload['turnofstrategy'] = []
    excluded = deepcopy(request['excluded_fields'])
    excluded['card_u16_0x3a']['up'] = [0] * len(cards)
    excluded['card_u16_0x3a']['down'] = [0] * len(down['card'])
    payload = validate_replay_json(payload, excluded)
    raw = json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    path = 'attributed/replay/' + sha256(raw.encode('utf-8')).hexdigest() + '.json'
    max_turns = spec.get('max_turns', 80)
    fields = [path, -1, 0, 0, max_turns]
    for side in ('down', 'up'):
        side_cards = payload['playerinfo' + side]['card']
        fields.append(len(side_cards))
        for c in side_cards:
            fields += [c['id'], c['level'], c['stars'], c['inscription'], c['rune'], c['skin']]
    meta = {'variant': name, 'lineup': v['lineup'], 'seed': seed, 'sid': down['strategy']['id'],
            'floor': spec['floor'], 'player_wall': down['hp'], 'enemy_wall': payload['playerinfoup']['hp'],
            'max_turns': max_turns, 'extra': extra, 'victory': victory}
    return fields, raw, meta


def main():
    spec_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    out.mkdir(parents=True, exist_ok=False)
    entries = E.manifest_entries()
    (out / 'config').mkdir()
    for fname, e in entries.items():
        (out / 'config' / fname).write_bytes(e['raw'])
    (out / 'boot.txt').write_text(E.boot_plan(entries), encoding='utf-8', newline='\n')
    E._memoize_file_pins()
    rows, metas, index = [], [], 0
    for name, v in spec['variants'].items():
        for seed in spec['seeds']:
            try:
                fields, raw, meta = build(spec, name, v, seed)
            except ValueError as error:
                print('略過', name, error, flush=True)
                break
            label = E.clean(f'{name}/{seed}')
            rows.append('\t'.join(str(x) for x in [index, label, *fields, raw]))
            metas.append(dict(meta, index=index))
            index += 1
    print('exported', index, flush=True)
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (out / 'meta.jsonl').write_text(''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in metas), encoding='utf-8')
    (out / 'export.json').write_text(json.dumps({'kind': 'tower_normal', 'spec': spec, 'cases': len(rows),
                                                  'tower_source': TOWER, 'manifest': E.MANIFEST},
                                                 ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
