"""洛神5（1108／P97）單次已入施放本體的選卡、傷害請求與派送。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
sys.path.insert(0, str(ROOT/'tools'))
from sanguo.native_random import RandomTape, choose_cards_in_field, get_random_value
from songchao_devour import f32, s32, signed_input

FIELDS = {'id', 'position', 'state', 'attack_stored', 'attack_one_turn'}
INPUTS = {'skill_id', 'owner', 'allies', 'enemies', 'tape', 'cursor'}


def _check_field(field):
    if not isinstance(field, list):
        raise ValueError('field 必須按原容器順序提供陣列')
    for card in field:
        if card is None:
            continue
        if not isinstance(card, dict) or set(card) != FIELDS:
            raise ValueError('每個 field 物件須提供 id、position、state、attack_stored、attack_one_turn')
        if not isinstance(card['id'], str) or not card['id']:
            raise ValueError('id 必須為非空實例字串')
        for key in FIELDS - {'id'}:
            signed_input(card[key])


def _attack(card):
    return s32(card['attack_stored'] + card['attack_one_turn'])


def damage_request(attack):
    signed_input(attack)
    ratio = f32(f32(175) / f32(100))
    scaled = f32(ratio * f32(attack))
    if not -(1 << 31) <= scaled < (1 << 31):
        raise ValueError('FCVTZS 超出此工具的已驗可表示範圍')
    return int(scaled)


def project_cast(snapshot):
    if not isinstance(snapshot, dict) or set(snapshot) != INPUTS or type(snapshot['skill_id']) is not int or snapshot['skill_id'] != 1108:
        raise ValueError('僅接受洛神5（1108）原配置與完整已入施放的快照')
    owner = snapshot['owner']
    if not isinstance(owner,str) or not owner:
        raise ValueError('owner 須是有效施者實例識別')
    allies, enemies = snapshot['allies'], snapshot['enemies']
    for field in (allies,enemies):
        _check_field(field)
    ids = [c['id'] for c in allies+enemies if c is not None]
    if len(ids) != len(set(ids)):
        raise ValueError('同場不同卡必須有不同實例識別')
    tape = RandomTape(snapshot['tape'])
    selection = choose_cards_in_field(allies,5,tape,snapshot['cursor'],exclude=owner)
    selected = selection['cards']
    out = {'skill_id':1108,'caster':owner,'selected_in_position_order':[c['id'] for c in selected],
           'selection_rolls':[e['value'] for e in selection['trace'] if e['op']=='get_random_value'],
           'cursor_before':snapshot['cursor'],'cursor_after':selection['position'],'trigger_roll':None,
           'donor':None,'donor_attack':None,'target':None,'request':None,'queue_source':None,
           'divine_source_argument':None,'actual_HP_subtraction':None,'counter_reset_by_condition':False}
    if not selected:
        return {**out,'route':'no_donor'}
    # chooseOneCardAttackHighest replaces the current pointer only on a signed strict increase.
    donor = max(selected,key=_attack)
    out['donor'] = donor['id']
    roll = get_random_value(tape,selection['position'])
    out.update(trigger_roll=roll['value'],cursor_after=roll['position'])
    if roll['value'] > 100:
        return {**out,'route':'trigger_failed'}
    out['counter_reset_by_condition'] = True  # 1108 的 Condition 為空。
    out['donor_attack'] = _attack(donor)
    out['request'] = damage_request(out['donor_attack'])
    opposite = None
    if donor['position'] >= 0:
        opposite = next((c for c in enemies if c is not None and c['position']==donor['position']),None)
    if opposite is None or opposite['state'] != 2:
        return {**out,'route':'queue_kind2','queue_source':donor['id']}
    return {**out,'route':'direct_divine','target':opposite['id']}


def main(argv=None):
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    args = parser.parse_args(argv)
    try:
        result = project_cast(json.loads(args.snapshot.read_bytes()))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (OSError,UnicodeError,ValueError,TypeError) as error:
        print(f'無法重算：{error}',file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
