"""爭鋒（ExpeditionInfo）實驗版：複製自 tools/phone-native/export_smash.py，只換敵陣來源；HP 繼承未模擬（假設全滿）。

與 export_cases.py 共用冷啟動（boot.txt、config/），但每場走一般對戰路線（sgrun pos<0：
initPlayers(-1,-1,-1)，見 sgrun.c run_normal），手機輸出原生 isDownWin／isTimeOver 與雙方城牆。

我方：沿用 search.compose_case（持有快照、銘文覆寫、同名與銘文衝突檢查），只取 playerinfodown。
敵方：SmashInfo.xml 的 <Level id=…> 原文；RandomCard 與巢狀 Inscription 依 rate 以種子抽一次
（模擬「刷新」前不知道抽到哪個），也可在 SPEC 的 "pick" 固定。

下列輸入不在客戶端設定檔中，全部由 SPEC 明示並寫進 meta（預設值都是待驗證假設）：
  enemy_level / enemy_evolve：伺服器下發的敵卡等級與進化（設定檔寫 70；每層面板成長未知）
  enemy_wall：敵方城牆（CommonConfig SmashEnemyHP=3000，是否即城牆待驗證）
  player_wall：我方城牆（預設沿用魔王情境的 45000）
  enemy_gate：敵方兵法起始回合（預設 0＝原生自第 3 回合起每 3 回合）
  max_turns：原生回合上限（預設 80＝40 回合，待驗證）

SPEC（level_ids 給多組敵陣時逐一展開）：
{"level_id": 204, "level_ids": [107, 204], "seeds": [...], "enemy_level": null, "enemy_evolve": null, "pick": {"7": 0},
 "variants": {名稱: {"lineup": ["card146", ...], "sid": 11, "lvl": 60, "gate": 0}}}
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

SMASH = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/ExpeditionInfo.xml'
SCEN = 'models/boss-rotation-special1002-scenario-20261102-v2.json'  # 只借用我方持有快照與檢查
LEVEL_EVOLVE = {1: 0, 60: 4, 70: 5, 80: 6, 90: 7}
TAPE = 256


def smash_level(level_id):
    root = ET.parse(ROOT / SMASH).getroot()
    for node in root.iter('Level'):
        if node.get('id') == str(level_id) and node.find('Battle') is not None:
            return node
    raise SystemExit('ExpeditionInfo 找不到 Level id=%s' % level_id)


def enemy_cards(node, rng, pick, level_override, evolve_override):
    """回傳 (cards, 抽選紀錄)。pick 以「第幾格(1 起)」指定 RandomCard 或銘文候選的索引。"""
    cards, picks = [], []
    for slot, c in enumerate(node.find('Battle'), 1):
        random_cards = c.findall('RandomCard')
        if random_cards:
            index = pick.get(str(slot))
            if index is None:
                index = rng.choices(range(len(random_cards)), [int(x.get('rate')) for x in random_cards])[0]
            src = random_cards[index]
            inscription = int(src.get('ins') or 0)
            picks.append({'slot': slot, 'random_card': index})
        else:
            src = c
            inscription = int(c.get('ins') or 0)
            options = c.findall('Inscription')
            if options:
                index = pick.get(str(slot))
                if index is None:
                    index = rng.choices(range(len(options)), [int(x.get('rate')) for x in options])[0]
                inscription = int(options[index].get('id'))
                picks.append({'slot': slot, 'inscription': index})
        level = int(src.get('level'))
        if level_override is not None and level > 1:
            level = level_override
        evolve = evolve_override if evolve_override is not None else LEVEL_EVOLVE.get(level, 7)
        cards.append({'uid': 0, 'id': int(src.get('id')), 'attack': 0.0, 'hp': 0.0, 'level': level, 'exp': 0,
                      'stars': int(src.get('star')), 'locked': 0, 'bless': 0, 'lucky': 0, 'evolve': evolve,
                      'inscription': inscription, 'rune': 0, 'skin': 0})
    return cards, picks


def build(spec, name, v, seed, level_id=None):
    level_id = spec['level_id'] if level_id is None else level_id
    request = S.compose_case(SCEN, list(v['lineup']), seed, 8)
    payload = deepcopy(request['native_replay_json'])
    down = payload['playerinfodown']
    down['hp'] = spec.get('player_wall', 45000)
    if v.get('sid') is not None:
        down['strategy'] = dict(down['strategy'], id=v['sid'], level=v.get('lvl', 60))
    down['strategystartturn'] = v.get('gate', 0)
    # 爭鋒延續：SPEC "expedition": true 走 sgrun_zf 的 pos=-2（原生 initPlayersExpedition，true-stats）。
    # 變體 "carry": {"卡牌id": [攻擊, 血量]} 覆寫上一場留下的值；沒寫的卡用持有快照的滿值。
    for c in down['card']:
        carry = (v.get('carry') or {}).get(str(c['id']))
        if carry:
            c['attack'], c['hp'] = float(carry[0]), float(carry[1])
    node = smash_level(level_id)
    rng = random.Random(seed * 1000003 + 7)
    cards, picks = enemy_cards(node, rng, spec.get('pick', {}), spec.get('enemy_level'), spec.get('enemy_evolve'))
    sid, slv = int(node.get('StrategyID')), int(node.get('StrategyLevel'))
    payload['playerinfoup'] = {'name': 'zf-' + node.get('id'), 'playerid': 0, 'level': int(node.get('level')),
                               'icon': int(node.get('icon')), 'hp': spec.get('enemy_wall', 3000),
                               'strategystartturn': spec.get('enemy_gate', 0), 'serverid': 0,
                               'strategy': {'uid': 0, 'id': sid, 'level': slv, 'exp': 0, 'locked': 0}, 'card': cards}
    tape_rng = random.Random(seed)
    payload['randinfo'] = {'vectorrandom': [tape_rng.randint(1, 100) for _ in range(TAPE)]}
    payload['turnofstrategy'] = []
    excluded = deepcopy(request['excluded_fields'])
    excluded['card_u16_0x3a']['up'] = [0] * len(cards)
    payload = validate_replay_json(payload, excluded)
    if payload['specialinfo'] != {'listextracard': [], 'listvictoryconditon': []}:
        raise ValueError('SpecialInfo 非空：執行器尚未支援')
    raw = json.dumps(payload, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    path = 'attributed/replay/' + sha256(raw.encode('utf-8')).hexdigest() + '.json'
    max_turns = spec.get('max_turns', 80)
    fields = [path, -2 if spec.get('expedition') else -1, 0, 0, max_turns]
    for side in ('down', 'up'):
        side_cards = payload['playerinfo' + side]['card']
        fields.append(len(side_cards))
        for c in side_cards:
            fields += [c['id'], c['level'], c['stars'], c['inscription'], c['rune'], c['skin']]
    meta = {'variant': name, 'lineup': v['lineup'], 'seed': seed, 'sid': down['strategy']['id'],
            'lvl': down['strategy']['level'], 'gate': down['strategystartturn'], 'level_id': level_id,
            'enemy_picks': picks, 'enemy': [[c['id'], c['level'], c['stars'], c['evolve'], c['inscription']] for c in cards],
            'player_wall': down['hp'], 'enemy_wall': payload['playerinfoup']['hp'], 'max_turns': max_turns,
            'enemy_gate': payload['playerinfoup']['strategystartturn'], 'expedition': bool(spec.get('expedition')),
            'down_start': [[c['id'], c['attack'], c['hp']] for c in down['card']]}
    return fields, raw, payload, excluded, meta


def main():
    spec_path, out = Path(sys.argv[1]), Path(sys.argv[2])
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    out.mkdir(parents=True, exist_ok=False)
    entries = E.manifest_entries()
    (out / 'config').mkdir()
    for name, e in entries.items():
        (out / 'config' / name).write_bytes(e['raw'])
    (out / 'boot.txt').write_text(E.boot_plan(entries), encoding='utf-8', newline='\n')
    E._memoize_file_pins()
    rows, metas, index = [], [], 0
    levels = spec.get('level_ids') or [spec['level_id']]
    for name, v in spec['variants'].items():
      for level_id in levels:
        for seed in spec['seeds']:
            try:
                fields, raw, _, _, meta = build(spec, name, v, seed, level_id)
            except ValueError as error:
                raise SystemExit('%s/%s/%s：%s' % (name, level_id, seed, error))
            label = E.clean(f'{name}/{level_id}/{seed}')
            rows.append('\t'.join(str(x) for x in [index, label, *fields, raw]))
            metas.append(dict(meta, index=index))
            index += 1
      print('exported', name, index, flush=True)
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (out / 'meta.jsonl').write_text(''.join(json.dumps(m, ensure_ascii=False) + '\n' for m in metas), encoding='utf-8')
    (out / 'export.json').write_text(json.dumps({'kind': 'expedition_normal', 'spec': spec, 'cases': len(rows),
                                                  'smash_source': SMASH, 'manifest': E.MANIFEST},
                                                 ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
