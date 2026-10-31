"""Pure replay of a bounded set of packaged native random helpers.

Evidence: native-mechanics-complete-0433-20261031.json observations
native-complete:random_tape, target_sample, chance_cooldown. The frozen source
SHA256 is 9ebd46afad8454573452166394100ba40fba0dccae979cd06c7bacfa64556e00.
Getter/reset also have executed AArch64 samples (18 cases, 144 reads), SHA256
2a4c29b1afeeda898e20256f991b8153f9fd6b20875bfb6b46a330d7e7bdfc7e.

This replays a supplied tape. It does not generate a native-seed equivalent:
makeRandomValue uses random_device -> mt19937 -> uniform_int_distribution(1,100).
The getter uses ldrsb. Negative bytes are preserved for reads/comparisons, but
sampling them is explicitly unsupported rather than using Python negative
indices. These helpers alone do not reproduce a whole battle's RNG call order.
Follow-up evidence: native-field-selection-0433-20261031.json, SHA256
a1ce40584c539739e700a925f5267f70f55957609d567aaeeb3601fa044e04e7.
getAllCardsInField (0xa0d0bc, 300 bytes) skips null/non-state2 members and
retains deque order; the normal candidate-collection branch also skips null.
"""

from copy import deepcopy
from dataclasses import dataclass


NATIVE_FUNCTIONS = {
    "get_random_value": "0xa52158", "logic_get_random_value": "0x9d8ae4",
    "reset_position": "0xa523d4", "make_random_value": "0xa52198",
    "choose_cards": "0xa0ccac", "choose_cards_in_field": "0xa0ce3c",
    "get_all_cards_in_field": "0xa0d0bc",
    "check_success": "0x9e4c50",
}


class NativeRandomError(ValueError):
    def __init__(self, message, *, diagnostic=None):
        super().__init__(message)
        self.diagnostic = diagnostic


def _int32(value, name):
    if type(value) is not int or not -(1 << 31) <= value < (1 << 31):
        raise NativeRandomError(f"{name} must be a signed 32-bit integer")
    return value


def _position(value):
    _int32(value, "position")
    if value < 0:
        raise NativeRandomError("Negative tape positions are outside this replay scope")
    return value


@dataclass(frozen=True, init=False)
class RandomTape:
    """An immutable snapshot of serialized or explicitly signed byte values."""

    raw_bytes: tuple
    signed_values: tuple
    generated_domain: bool

    def __init__(self, values):
        if isinstance(values, RandomTape):
            raw = values.raw_bytes
        elif isinstance(values, (list, tuple, bytes, bytearray)):
            supplied = tuple(values)
            if any(type(v) is not int or not -128 <= v <= 255 for v in supplied):
                raise NativeRandomError("Tape entries must be bytes or explicit signed8 integers")
            raw = tuple(v & 255 for v in supplied)
        else:
            raise NativeRandomError("Tape must be a byte sequence or RandomTape")
        signed = tuple(v if v < 128 else v - 256 for v in raw)
        object.__setattr__(self, "raw_bytes", raw)
        object.__setattr__(self, "signed_values", signed)
        object.__setattr__(self, "generated_domain", bool(signed) and all(1 <= v <= 100 for v in signed))


class _Cursor:
    """Private mutable working copy; public inputs and RandomTape never mutate."""

    def __init__(self, tape, position):
        self.tape = tape if isinstance(tape, RandomTape) else RandomTape(tape)
        self.start = self.position = _position(position)
        self.consumption = self.read_calls = 0
        self.trace = []

    def read(self, minimum=1, maximum=100):
        _int32(minimum, "minimum")
        _int32(maximum, "maximum")
        self.read_calls += 1
        before = self.position
        if not self.tape.signed_values:
            self.trace.append({"op": "get_random_value", "native_va": NATIVE_FUNCTIONS["get_random_value"],
                               "position_before": before, "position_after": before,
                               "value": 0, "consumption": 0, "empty_tape": True,
                               "scope": "decoder_boundary_not_normal_generated_tape",
                               "ignored_range": [minimum, maximum]})
            return 0
        wrapped = self.position >= len(self.tape.signed_values)
        if wrapped:
            self.position = 0
        index = self.position
        value = self.tape.signed_values[index]
        self.position += 1
        self.consumption += 1
        self.trace.append({"op": "get_random_value", "native_va": NATIVE_FUNCTIONS["get_random_value"],
                           "position_before": before, "read_index": index,
                           "raw_byte": self.tape.raw_bytes[index], "value": value,
                           "position_after": self.position, "wrapped_before_read": wrapped,
                           "consumption": 1, "ignored_range": [minimum, maximum]})
        return value

    def result(self, **fields):
        return {**fields, "position_before": self.start, "position": self.position,
                "consumption": self.consumption, "read_calls": self.read_calls,
                "tape_length": len(self.tape.raw_bytes),
                "normal_generated_tape": self.tape.generated_domain,
                "trace": deepcopy(self.trace)}


def get_random_value(tape, position=0, *, minimum=1, maximum=100):
    """Read signed8; ranges are ignored, end wrapping happens before a read.

    Empty tapes return zero without changing position or consuming a byte.
    A last-element read leaves position==len until the next getter call.
    """
    cursor = _Cursor(tape, position)
    return cursor.result(value=cursor.read(minimum, maximum))


def reset_position(tape, position=0):
    """Return position zero without consuming a tape value (native 0xa523d4)."""
    cursor = _Cursor(tape, position)
    cursor.position = 0
    cursor.trace.append({"op": "reset_position", "native_va": NATIVE_FUNCTIONS["reset_position"],
                         "position_before": cursor.start, "position_after": 0, "consumption": 0})
    return cursor.result()


def _card_id(card):
    if not isinstance(card, dict) or type(card.get("id")) not in (int, str) or card["id"] == "":
        raise NativeRandomError("Each card needs a nonempty string or integer id")
    return card["id"]


def _cards(cards):
    if not isinstance(cards, (list, tuple)):
        raise NativeRandomError("Cards must be an ordered sequence")
    result = list(cards)
    for card in result:
        _card_id(card)
        _int32(card.get("position"), "card.position")
    return result


def _sample(cursor, cards, requested):
    pool, selected = list(cards), []
    for _ in range(max(0, min(requested, len(pool)))):
        before = [_card_id(card) for card in pool]
        value = cursor.read()
        if value < 0:
            # AArch64 sdiv/msub keeps the numerator's sign. A negative
            # remainder could address memory before the candidate vector.
            quotient = -(abs(value) // len(pool))
            signed_remainder = value - quotient * len(pool)
            cursor.trace.append({"op": "unsupported_negative_sampling_byte", "value": value,
                                 "remaining_count": len(pool), "native_signed_remainder": signed_remainder,
                                 "python_negative_index_used": False})
            raise NativeRandomError("Negative signed8 sampling bytes are outside the supported domain",
                                    diagnostic=cursor.result(status="unsupported", selected_partial_ids=[_card_id(c) for c in selected]))
        index = value % len(pool)
        chosen = pool[index]
        selected.append(chosen)
        pool[index] = pool[-1]
        pool.pop()
        ordered = sorted(selected, key=lambda card: card["position"])
        cursor.trace.append({"op": "sample_without_replacement", "native_va": NATIVE_FUNCTIONS["choose_cards"],
                             "pool_ids_before": before, "random_value": value, "selected_index": index,
                             "selected_id": _card_id(chosen), "pool_ids_after_swap_last": [_card_id(c) for c in pool],
                             "output_ids_after_position_insert": [_card_id(c) for c in ordered]})
    # Native inserts before an existing element only for a strictly smaller
    # position, so equal positions retain the extraction order.
    return sorted(selected, key=lambda card: card["position"])


def choose_cards(cards, requested, tape, position=0):
    """Sample by byte % remaining, swap-last removal, then stable position order.

    Nonpositive requests draw nothing; oversized requests stop when the pool is
    empty. Selecting the whole generic vector still draws once per member.
    """
    _int32(requested, "requested")
    pool = _cards(cards)
    cursor = _Cursor(tape, position)
    selected = _sample(cursor, pool, requested)
    cursor.trace.append({"op": "choose_cards", "native_va": NATIVE_FUNCTIONS["choose_cards"],
                         "requested": requested, "selected_ids": [_card_id(c) for c in selected]})
    return cursor.result(cards=deepcopy(selected))


def choose_cards_in_field(field, requested, tape, position=0, *, exclude=None):
    """Replay the field fast path or state2/exclusion-filtered sampling path.

    ``field`` is the raw ordered field container of card objects or None/null.
    With exclude=None and len(field)<=requested, getAllCardsInField retains
    state2 cards in original field order without RNG. Other branches filter
    state2 and exclude first, then sample even if all candidates are selected.
    An absent non-null exclude ID still forces the filtered/sampling branch.
    """
    _int32(requested, "requested")
    if not isinstance(field, (list, tuple)):
        raise NativeRandomError("Field must be an ordered sequence")
    field = list(field)
    _cards([card for card in field if card is not None])
    cursor = _Cursor(tape, position)
    active = [card for card in field if card is not None and _int32(card.get("state"), "card.state") == 2]
    if exclude is None and len(field) <= requested:
        cursor.trace.append({"op": "field_all_fast_path", "native_va": NATIVE_FUNCTIONS["choose_cards_in_field"],
                             "get_all_cards_native_va": NATIVE_FUNCTIONS["get_all_cards_in_field"],
                             "requested": requested, "raw_field_count": len(field),
                             "selected_ids": [_card_id(c) for c in active],
                             "retained_original_field_order": True})
        return cursor.result(cards=deepcopy(active))
    if isinstance(exclude, dict):
        excluded_id = _card_id(exclude)
    elif exclude is None or type(exclude) in (int, str) and exclude != "":
        excluded_id = exclude
    else:
        raise NativeRandomError("exclude must be None, a card object or a card instance ID")
    pool = []
    for card in active:
        if _card_id(card) != excluded_id:
            pool.append(card)
    cursor.trace.append({"op": "field_filter", "native_va": NATIVE_FUNCTIONS["choose_cards_in_field"],
                         "requested": requested, "exclude_id": excluded_id,
                         "candidate_ids": [_card_id(c) for c in pool]})
    return cursor.result(cards=deepcopy(_sample(cursor, pool, requested)))


def check_success(parameter, tape, position=0, *, turn_count=99999, sticky=False):
    """Replay the common checkSuccess helper, preserving its counter side effects.

    <=100 always calls the getter, even for 100/0/negative thresholds.
    101..199 uses count>p-100. 200+ subtracts 99998 once if count>99998;
    200..299 uses count>p-200, while 300+ latches/returns the sticky flag.
    Successful checks do not reset count here: checkSkillCondition owns that
    separate operation. Individual effect classes may bypass this helper.
    """
    _int32(parameter, "parameter")
    _int32(turn_count, "turn_count")
    if type(sticky) is not bool:
        raise NativeRandomError("sticky must be boolean")
    cursor = _Cursor(tape, position)
    before_count, before_sticky = turn_count, sticky
    normalized = False
    if parameter <= 100:
        random_value = cursor.read()
        success, branch = random_value <= parameter, "byte_compare"
    elif parameter <= 199:
        random_value = None
        success, branch = turn_count > parameter - 100, "cooldown_101_199"
    else:
        random_value = None
        if turn_count > 99998:
            turn_count -= 99998
            normalized = True
        if parameter <= 299:
            success, branch = turn_count > parameter - 200, "normalized_200_299"
        else:
            if turn_count > parameter - 300:
                sticky = True
            success, branch = sticky, "sticky_300_plus"
    cursor.trace.append({"op": "check_success", "native_va": NATIVE_FUNCTIONS["check_success"],
                         "parameter": parameter, "branch": branch, "random_value": random_value,
                         "turn_count_before": before_count, "turn_count_after": turn_count,
                         "normalized_once": normalized, "sticky_before": before_sticky,
                         "sticky_after": sticky, "success": success,
                         "empty_tape_zero_threshold_success_is_not_normal_generation":
                             not cursor.tape.raw_bytes and parameter == 0 and success})
    return cursor.result(success=success, turn_count=turn_count, sticky=sticky, branch=branch)
