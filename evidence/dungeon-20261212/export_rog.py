"""探地牢一般對戰匯出器：自訂我方卡（探地牢卡池，等級固定）對 RogInfo.xml 的一組敵陣。

沿用 tools/phone-native/export_smash.py 的冷啟動與一般對戰路線（sgrun pos<0）。
我方不讀帳號持有，直接寫入卡牌 id／等級／星級／銘文；敵方取 RogInfo.xml <Level id=…> 原文。

實測校準（2026-12-13，第 34 關張遼）：
  我方卡：攻／血 = 基礎 + 成長 ×（等級−1），Lv56 與佈陣畫面逐張相符。
  敵方卡：張遼 7570、徐晃 7520 血 → 等級 73，等於敵方玩家等級。
  城牆：我方 22400（Lv56），敵方 34481（張遼關，Lv73）。
待驗證假設：evolve（我方 4、敵方 5）、敵方兵法起始回合、回合上限。

SPEC：
{"level_id":108, "seeds":[1,...], "enemy_level":73, "enemy_wall":34481, "player_wall":22400,
 "player_level":56, "variants":{名稱:{"cards":[[id,stars,ins],...], "sid":1, "lvl":60, "gate":0}}}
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

ROG = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/RogInfo.xml'
SCEN = 'models/boss-rotation-special1002-scenario-20261102-v2.json'  # 只借用 Replay JSON 骨架
TAPE = 256


def rog_level(level_id):
    for node in ET.parse(ROOT / ROG).getroot().iter('Level'):
        if node.get('id') == str(level_id) and node.find('Battle') is not None:
            return node
    raise SystemExit('RogInfo 找不到 Level id=%s' % level_id)


def card(cid, level, stars, ins, evolve):
    return {'uid': 0, 'id': int(cid), 'attack': 0.0, 'hp': 0.0, 'level': level, 'exp': 0, 'stars': int(stars),
            'locked': 0, 'bless': 0, 'lucky': 0, 'evolve': evolve, 'inscription': int(ins or 0), 'rune': 0, 'skin': 0}


def build(spec, name, v, seed, skeleton):
    request = deepcopy(skeleton)
    payload = request['native_replay_json']
    down = payload['playerinfodown']
    plv = spec.get('player_level', 56)
    down['level'] = plv
    down['hp'] = spec.get('player_wall', 22400)
    down['card'] = [card(c[0], plv, c[1], c[2] if len(c) > 2 else 0, spec.get('player_evolve', 4)) for c in v['cards']]
    down['strategy'] = dict(down['strategy'], id=v.get('sid', 1), level=v.get('lvl', 60))
    down['strategystartturn'] = v.get('gate', 0)
    node = rog_level(spec['level_id'])
    elv = spec.get('enemy_level', 73)
    ups = [card(c.get('id'), elv, c.get('star'), c.get('ins'), spec.get('enemy_evolve', 5)) for c in node.find('Battle')]
    payload['playerinfoup'] = {'name': 'rog-' + node.get('id'), 'playerid': 0, 'level': elv,
                               'icon': int(node.get('icon')), 'hp': spec.get('enemy_wall', 34481),
                               'strategystartturn': spec.get('enemy_gate', 0), 'serverid': 0,
                               'strategy': {'uid': 0, 'id': int(node.get('StrategyID')),
                                            'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0},
                               'card': ups}
    tape_rng = random.Random(seed)
    payload['randinfo'] = {'vectorrandom': [tape_rng.randint(1, 100) for _ in range(TAPE)]}
    payload['turnofstrategy'] = []
    excluded = deepcopy(request['excluded_fields'])
    excluded['card_u16_0x3a']['up'] = [0] * len(ups)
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
    meta = {'variant': name, 'cards': v['cards'], 'seed': seed, 'sid': v.get('sid', 1), 'lvl': v.get('lvl', 60),
            'gate': v.get('gate', 0), 'level_id': spec['level_id'], 'enemy_level': elv,
            'player_wall': down['hp'], 'enemy_wall': payload['playerinfoup']['hp'], 'max_turns': max_turns}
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
    skeleton = S.compose_case(SCEN, ['card146'], 1, 8)
    rows, metas, index = [], [], 0
    for name, v in spec['variants'].items():
        for seed in spec['seeds']:
            fields, raw, meta = build(spec, name, v, seed, skeleton)
            label = E.clean(f'{name}/{seed}')
            rows.append('\t'.join(str(x) for x in [index, label, *fields, raw]))
            metas.append(dict(meta, index=index))
            index += 1
        print('exported', name, index, flush=True)
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (out / 'meta.jsonl').write_text(''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in metas), encoding='utf-8')
    (out / 'export.json').write_text(json.dumps({'kind': 'rog_normal', 'spec': spec, 'cases': len(rows),
                                                  'rog_source': ROG, 'manifest': E.MANIFEST},
                                                 ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
