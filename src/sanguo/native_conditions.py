"""Ordered native condition checks over an explicit own-field snapshot.

Source: evidence/native-mechanics-complete-0433-20261031.json observations
native-complete:condition_parser/membership/wildcard/factory_common_fields.
This reproduces the inspected packaged helpers, not a calibrated live adapter.
In particular, the fallback is greedy and has no global witness matching.
Inputs must resolve to valid CardConfigs: native gender helpers skip an invalid
CardConfig before checking sex. The caller's catalogue binder owns this check.
The returned aggregate starts at zero, matching checkSkillCondition; the separate
WithoutEffect helper's retained skill-counter side effects are outside this API.
"""

import re


class NativeConditionError(ValueError):
    pass


KINDS = frozenset("abcdef")
_TOKEN = re.compile(r"([a-f])([1-9][0-9]*)\Z", re.ASCII)


def parse_condition(raw):
    """Parse ordered a-f/positive-integer requirements, rejecting bad tokens.

    The raw catalogue keeps its original text. This executable parser rejects
    malformed clauses instead of silently skipping them as a permissive loader
    might. Commas and duplicate clauses retain their order.
    """
    if not isinstance(raw, str):
        raise NativeConditionError("Condition must be a string")
    if not raw.strip():
        return []
    result = []
    for index, token in enumerate(raw.split(",")):
        match = _TOKEN.fullmatch(token.strip())
        if match is None:
            raise NativeConditionError(f"Unsupported condition token at {index}: {token!r}")
        result.append({"kind": match[1], "value": int(match[2])})
    return result


def parse_condition_star(raw):
    """Decode the inspected XML bool flag; effects decide whether to use stars.

    Native factory checks the first character, not an integer percentage. No
    whitespace stripping is applied to this attribute's boolean conversion.
    """
    if not isinstance(raw, str):
        raise NativeConditionError("ConditionStar must be a string")
    return bool(raw) and raw[0] in "TYty1"


def _identity(card):
    if not isinstance(card, dict):
        raise NativeConditionError("Each field card and source must be an object")
    value = card.get("id")
    if type(value) not in (int, str) or value == "":
        raise NativeConditionError("Each card needs a nonempty string or integer id")
    return value


def _integer(card, key):
    value = card.get(key)
    if type(value) is not int:
        raise NativeConditionError(f"Card {_identity(card)!r}.{key} needs a native integer")
    return value


def _card_id(card):
    value = card.get("card_id")
    if type(value) is int and value > 0:
        return value
    if isinstance(value, str) and re.fullmatch(r"[1-9][0-9]*", value, re.ASCII):
        return int(value)
    raise NativeConditionError(f"Card {_identity(card)!r}.card_id needs a positive ID")


def _gender(card):
    value = card.get("gender")
    if type(value) is bool:
        return int(value)
    if type(value) is int and value in (0, 1):
        return value
    if isinstance(value, str) and value in ("male", "female", "0", "1"):
        return 0 if value in ("male", "0") else 1
    raise NativeConditionError(f"Card {_identity(card)!r}.gender needs 0/male or 1/female")


def _bond_values(card, key):
    values = card.get(key, [])
    if not isinstance(values, (list, tuple)) or any(type(v) is not int for v in values):
        raise NativeConditionError(f"Card {_identity(card)!r}.{key} needs an integer sequence")
    return values


def _matches(requirement, source, card):
    kind, value = requirement["kind"], requirement["value"]
    if kind == "a":
        return _card_id(card) == value
    if kind in ("b", "c"):
        wanted = 0 if kind == "b" else 1
        return _gender(card) == wanted or wanted in _bond_values(card, "bond_genders")
    if kind == "d":
        wanted = _integer(source, "faction")
        return _integer(card, "faction") == wanted or wanted in _bond_values(card, "bond_factions")
    return _integer(card, "rarity") == (3 if kind == "e" else 2)


def _requirements(value):
    if isinstance(value, str):
        return parse_condition(value)
    if not isinstance(value, (list, tuple)):
        raise NativeConditionError("Requirements must be a condition string or ordered sequence")
    result = []
    for item in value:
        if (not isinstance(item, dict) or set(item) != {"kind", "value"}
                or not isinstance(item["kind"], str) or item["kind"] not in KINDS
                or type(item["value"]) is not int or item["value"] <= 0):
            raise NativeConditionError("Each requirement needs kind a-f and a positive integer value")
        result.append({"kind": item["kind"], "value": item["value"]})
    return result


def evaluate(requirements, source, cards):
    """Return passed/witnesses/trace plus native return code and star aggregate.

    ``cards`` is the full own-field list in native order. The source counts if
    present; this function never appends a source that is in hand or dead.
    IDs represent instance identity. gender is native Female bool (0 male,
    1 female); faction/rarity are native integer codes. Optional bond_factions
    and bond_genders are Proto500/501 p1 values. ``arbitrarily`` is the first
    Proto502 p1, with omission meaning no such skill (-1).

    Helpers always accumulate witness stars, independently of ConditionStar.
    Missing stars yield None, preserving an unknown aggregate instead of zero.
    The effect binder must reject that unknown if it needs the star multiplier.
    """
    requirements = _requirements(requirements)
    source_id = _identity(source)
    if not isinstance(cards, (list, tuple)):
        raise NativeConditionError("Field cards must be an ordered sequence")
    field = list(cards)
    ids = [_identity(card) for card in field]
    if len(set(ids)) != len(ids):
        raise NativeConditionError("Field card instance IDs must be unique")
    # Preflight the fields whose interpretation is independent of a clause.
    for card in field:
        if "stars" in card and card["stars"] is not None and (
                type(card["stars"]) is not int or card["stars"] < 0):
            raise NativeConditionError("Known stars must be a nonnegative integer")
        if "arbitrarily" in card and type(card["arbitrarily"]) is not int:
            raise NativeConditionError("arbitrarily must be the first Proto502 integer param1")
    used, witnesses, trace = set(), [], []
    aggregate_stars, aggregate_unknown = 0, []

    def insert(card_id):
        if card_id not in used:
            used.add(card_id)
            witnesses.append(card_id)

    def result(passed, code, reason):
        return {"passed": passed, "native_return_code": code, "reason": reason,
                "witnesses": list(witnesses), "aggregate_stars": aggregate_stars,
                "aggregate_unknown_star_ids": list(aggregate_unknown), "trace": trace,
                "processed_requirements": len(trace),
                "unprocessed_requirements": len(requirements) - len(trace),
                "source_present_in_field": source_id in ids}

    for index, requirement in enumerate(requirements):
        kind, value = requirement["kind"], requirement["value"]
        needed = 1 if kind == "a" else value
        clause_stars, unknown = 0, []
        row = {"index": index, "requirement": dict(requirement), "needed": needed,
               "witnesses_before": list(witnesses), "direct_matches": [],
               "fallback_attempts": [], "aggregate_stars_before": aggregate_stars}

        def add_stars(card):
            nonlocal clause_stars
            stars = card.get("stars")
            if stars is None:
                clause_stars = None
                if _identity(card) not in unknown:
                    unknown.append(_identity(card))
            elif clause_stars is not None:
                clause_stars += stars

        # Ordinary helpers count a matching instance again even when another
        # clause already inserted that pointer into the shared witness set.
        direct_count = 0
        for card in field:
            if not _matches(requirement, source, card):
                continue
            card_id = _identity(card)
            add_stars(card)
            insert(card_id)
            row["direct_matches"].append(card_id)
            direct_count += 1
            if direct_count >= needed:
                break
        row["direct_count"] = direct_count
        code = 0 if direct_count >= needed else -1
        path = "direct" if code == 0 else "fallback_insufficient"

        if code == -1:
            for card in field:
                arbitrary = card.get("arbitrarily", -1)
                if arbitrary < 0:
                    continue
                card_id = _identity(card)
                # getArbitrarily fallback adds stars before either the global
                # shortcut or the repeated-witness rejection.
                add_stars(card)
                attempt = {"id": card_id, "arbitrarily": arbitrary,
                           "stars": card.get("stars"), "already_used": card_id in used}
                row["fallback_attempts"].append(attempt)
                if arbitrary == 1 and card_id != source_id:
                    code, path = 1, "universal_wildcard"
                    attempt["action"] = "short_circuit_without_insert"
                    break
                if card_id in used:
                    code, path = -1, "fallback_reused_witness"
                    attempt["action"] = "fail_immediately"
                    break
                insert(card_id)
                attempt["action"] = "insert"
                # The native fallback uses the whole shared set's size,
                # rather than a fresh per-clause count or its missing amount.
                if kind == "a" or len(used) >= value:
                    code, path = 0, "fallback"
                    break

        row.update(helper_return_code=code, path=path, condition_stars=clause_stars,
                   unknown_star_ids=unknown, witnesses_after=list(witnesses))
        if code != -1:
            aggregate_stars = (None if aggregate_stars is None or clause_stars is None
                               else aggregate_stars + clause_stars)
            for card_id in unknown:
                if card_id not in aggregate_unknown:
                    aggregate_unknown.append(card_id)
        row["aggregate_stars_after"] = aggregate_stars
        trace.append(row)
        if code == -1:
            return result(False, -1, path)
        if code == 1:
            return result(True, 1, path)
    return result(True, 0, "all_conditions_passed")
