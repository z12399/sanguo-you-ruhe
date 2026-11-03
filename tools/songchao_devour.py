"""宋朝 2401 的選定計算，可用 Python 標準庫重算場上選擇與吞噬收益。"""
from __future__ import annotations

from dataclasses import dataclass
import argparse
import json
import math
from pathlib import Path
import struct
import sys


def s32(value: int) -> int:
    return ((value + 2**31) % 2**32) - 2**31


def f32(value: float) -> float:
    return struct.unpack('<f', struct.pack('<f', value))[0]


def signed_input(value: int) -> int:
    if type(value) is not int or value != s32(value):
        raise ValueError('輸入必須是有號 32 位整數')
    return value


@dataclass(frozen=True)
class FieldCard:
    position: int
    card_id: int
    state: int
    hp: int
    attack: int

    def __post_init__(self):
        for value in (self.position, self.card_id, self.state, self.hp, self.attack):
            signed_input(value)


def select_target(field: list[FieldCard], owner_position: int) -> FieldCard | None:
    """輸入是同側 field 容器原順序。位置只辨認施術者，不用來排序。"""
    signed_input(owner_position)
    positions = [c.position for c in field]
    if (not 1 <= len(field) <= 5 or any(p not in range(5) for p in positions)
            or len(positions) != len(set(positions)) or owner_position not in positions):
        raise ValueError('需要施術者在場、位置唯一的同側場上容器')
    owner = field[positions.index(owner_position)]
    if owner.card_id != 70 or owner.state != 2:
        raise ValueError('本選定路徑需要場上的宋朝 Card 70')
    eligible = (card for card in field if card.position != owner_position and card.state == 2
                and card.hp >= 0 and card.attack >= 0)
    return max(eligible, key=lambda card: card.attack, default=None)


def ready_for_condition(target: FieldCard | None, cooldown_counter: int) -> bool:
    counter = signed_input(cooldown_counter)
    return target is not None and counter > 1


def stat_gain(target_stat: int, owner_base: int, prior_successes: int) -> int:
    """2401 已成功處決後的單項增益請求。基底是施術者該項基底。"""
    for value in (target_stat, owner_base, prior_successes):
        signed_input(value)
    if min(target_stat, owner_base, prior_successes) < 0:
        raise ValueError('本模型接受非負目標屬性、施者基底與成功次數')
    cap = 998 * owner_base
    if cap > 2**31 - 1 or prior_successes == 2**31 - 1:
        raise ValueError('超出已採用的正常整數範圍：原 W 乘法或成功計數會繞回')
    # 0x9f6224..0x9f6264: each of fdiv/fmul/fadd is a separate S register instruction.
    bonus = f32(f32(f32(15) / f32(100)) * f32(prior_successes))
    factor = f32(bonus + f32(1))
    converted = f32(f32(f32(60) / f32(100)) * f32(target_stat))
    requested = f32(factor * converted)
    if requested >= 2**31:
        raise ValueError('FCVTZS 飽和值超出本次六份離線原生重播的普通數值範圍')
    return min(math.trunc(requested), cap)


def check_keys(value: dict, required: set[str], optional: set[str] = frozenset()) -> None:
    if not isinstance(value, dict) or not required <= value.keys() <= required | optional:
        raise ValueError('欄位與當前分支不符，需要 ' + '、'.join(sorted(required)))


def compute(record: dict) -> dict:
    """先以場面預測目標與冷卻；若提供外部判定，再計算成功處決的收益。"""
    check_keys(record, {'field','owner_position','cooldown_counter'}, {'resolution'})
    if not isinstance(record['field'], list):
        raise ValueError('需要含同側場面清單 field 的 JSON 物件')
    field = [FieldCard(**item) for item in record['field']]
    target = select_target(field, record['owner_position'])
    ready = ready_for_condition(target, record['cooldown_counter'])
    result = {'selected_position': target.position if target else None,
              'selected_card_id': target.card_id if target else None,
              'reaches_common_condition_check': ready}
    if 'resolution' not in record:
        return result
    if not ready:
        raise ValueError('尚未到共用條件檢查，不接受後續外部判定')
    conditions = record['resolution']
    if not isinstance(conditions, dict) or 'condition_passed' not in conditions:
        raise ValueError('需要共用條件的外部判定')
    if type(conditions['condition_passed']) is not bool:
        raise ValueError('共用條件需要已知布林值')
    if not conditions['condition_passed']:
        check_keys(conditions, {'condition_passed'})
        result['resolution'] = 'condition_rejected'
        return result
    result['cooldown_after_condition'] = 0
    if type(conditions.get('magic_allowed')) is not bool:
        raise ValueError('魔法准入需要已知布林值')
    if not conditions['magic_allowed']:
        check_keys(conditions, {'condition_passed','magic_allowed'})
        result['resolution'] = 'magic_rejected'
        return result
    after_state = signed_input(conditions['target_state_after_execution'])
    if after_state not in (3, 4):
        check_keys(conditions, {'condition_passed','magic_allowed','target_state_after_execution'})
        result['resolution'] = 'target_state_not_3_or_4'
        return result
    check_keys(conditions, {'condition_passed','magic_allowed','target_state_after_execution',
                            'owner_hp_base','owner_attack_base','prior_successes'})
    n = conditions['prior_successes']
    result.update(resolution='transferred',
                  hp_max_request=stat_gain(target.hp, conditions['owner_hp_base'], n),
                  attack_request=stat_gain(target.attack, conditions['owner_attack_base'], n),
                  successes_after=s32(n + 1))
    return result


def read_inputs(data: bytes):
    def unique(pairs):
        value = {}
        for key,item in pairs:
            if key in value:
                raise ValueError(f'JSON 欄位重覆：{key}')
            value[key] = item
        return value

    def reject_constant(token):
        raise ValueError(f'不是有限 JSON 數值：{token}')

    return json.loads(data, object_pairs_hook=unique, parse_constant=reject_constant)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='單個場面 JSON 或場面清單')
    args = parser.parse_args(argv)
    value = read_inputs(args.input.read_bytes())
    answer = [compute(row) for row in value] if isinstance(value, list) else compute(value)
    print(json.dumps(answer, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        main()
    except (OSError, TypeError, ValueError, KeyError) as error:
        raise SystemExit(str(error)) from error
