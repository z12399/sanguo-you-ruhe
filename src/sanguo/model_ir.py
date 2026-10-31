"""Strict executable IR contracts, separate from raw client configuration.

An unfamiliar key, trigger, status or numeric expression is an unsupported
mechanism, never a zero value or an unconditional success. Raw catalogue data
may retain arbitrary client fields; only this executable layer is constrained.
"""

from fractions import Fraction


class IRValidationError(ValueError):
    pass


CONDITION_KEYS = {
    "min_allies_faction", "ally_template", "ally_name", "require_allied_summon",
    "hp_below_fraction", "target_hp_below_source_hp", "has_status", "damage_kind",
    "native_requirements",
}
TRIGGERS = {
    "active", "entry", "death", "enemy_death", "ally_death", "after_attack",
    "on_hit", "round_start", "round_end", "aura", "modifier", "constructor",
}
STATUSES = {
    "haoqi", "tiangang", "magic_immune", "stun", "frozen", "skip_turn",
    "sealed", "confused", "soul_lock", "death_protected", "damage_amplification",
}
SELECTORS = {
    "self", "source", "all_enemies", "all_enemy", "all_allies", "all_ally",
    "all_other_allies", "allies_except_self", "random_enemy", "random_enemies",
    "three_random_enemies", "four_random_enemies", "random_enemy_below_self_hp",
    "random_ally", "random_allies", "random_wounded_allies", "lowest_hp_enemy", "highest_hp_enemy",
    "highest_hp_ally", "lowest_hp_ally", "opposite", "opposite_enemy",
    "all_graveyard_allies", "random_graveyard_ally", "random_ally_grave", "dead_ally",
    "slowest_hand_ally", "highest_wait_ally", "slowest_ally_hand", "last_targets",
    "fastest_hand_ally", "lowest_wait_ally",
}
MODIFIER_KEYS = {
    "physical_cap", "physical_damage_cap", "physical_reduction", "flat_physical_reduction",
    "magic_vulnerability_multiplier", "magic_vulnerability", "magic_immune", "evade_chance",
    "ignore_evade", "ignore_physical_cap", "ignore_physical_reduction", "crit_chance",
    "crit_multiplier", "attack_on_hit_bonus", "attack_multiplier_per_faction_ally",
    "attack_per_missing_hp_percent", "attack_chance_multiplier", "extra_attack_chance",
    "extra_attacks", "attack_multiplier_vs_defenses", "on_hit_status",
    "percent_damage_cap_base", "status_immunities", "magic_reduction", "physical_cap_chance",
    "extra_attack_requires_opposite", "critical_bonus_one_turn",
}
COMMON = {"op", "condition", "chance", "target", "count", "exclude_self", "faction", "copyable"}
EFFECT_KEYS = {
    "sequence": {"effects"},
    "damage": {"amount", "kind", "damage_type", "ignore_reduction", "ignore_cap", "percent_coefficient", "cooldown"},
    "heal": {"amount", "even_on_miss"},
    "stat_gain": {"attack", "hp", "max_hp", "hp_per_ally_star", "ally_template", "ratio", "steal_attack_from"},
    "aura": {"attack", "hp", "max_hp"},
    "summon": {"card", "cards", "template_id", "choice", "death_destination", "despawn_with_source", "max_matching_per_source"},
    "copy_card": {"attack", "hp", "copy_skills"},
    "copy_stats": {"multiply", "ratio", "cap_multiple", "self_cap_multiplier"},
    "devour": {"multiply", "ratio", "cap_multiple", "self_cap_multiplier", "gain_cap_mode", "cap_parameter"},
    "execute": {"below_source_hp"},
    "revive": {"destination", "hp_fraction"},
    "return_to_hand": set(),
    "copy_skill": {"targets", "copy_only_trigger", "exclude_categories"},
    "status": {"kind", "status", "duration", "negative", "value", "status_immunities", "percent_damage_cap_base"},
    "cleanse": {"except", "exclude_kinds"},
    "confuse": {"duration"},
    "chain_damage": {"amount", "kind", "damage_type", "chain_mode", "chain_increment", "chain_multiplier", "multiplier", "multiply", "chain_targets", "unique_targets"},
    "sacrifice_damage": {"fraction", "hp_fraction", "ratio", "cap", "multiply", "damage_multiplier", "kind", "damage_type"},
    "prevent_death": {"id", "heal", "amount", "uses", "uses_per_entry", "duration", "immune_until_round_end"},
    "wall_redirect": set(),
    "modifier": MODIFIER_KEYS,
    "lifesteal": {"ratio", "multiply", "basis"},
    "splash": {"radius", "ratio"},
    "extra_attack": {"soul_lock", "require_opposite"},
    "reflect": {"ratio", "multiply", "basis", "kind", "damage_type"},
    "hasten": {"amount"},
    "noop": {"assumption_id", "description", "inactive_semantic_id", "original_effect"},
}


def _unknown(value, allowed, where):
    if not isinstance(value, dict):
        raise IRValidationError(f"{where} must be an object")
    extra = set(value) - allowed
    if extra:
        raise IRValidationError(f"Unsupported {where} keys: {sorted(extra)}")


def validate_number(value, where="number"):
    if not isinstance(value, dict):
        if isinstance(value, bool):
            raise IRValidationError(f"{where} cannot be boolean")
        try:
            Fraction(str(value))
        except (ValueError, ZeroDivisionError) as exc:
            raise IRValidationError(f"Invalid {where}: {value!r}") from exc
        return
    _unknown(value, {"stat", "op", "args", "value", "multiply", "add", "cap", "min"}, where)
    forms = [key for key in ("stat", "op", "value") if key in value]
    if len(forms) != 1:
        raise IRValidationError(f"{where} needs exactly one of stat/op/value")
    form_keys = {"stat", "op", "value", "args"}
    expected = {forms[0]} | ({"args"} if forms[0] == "op" else set())
    if (set(value) & form_keys) != expected:
        raise IRValidationError(f"Conflicting numerical expression fields at {where}")
    if "stat" in value:
        path = value["stat"]
        unit_fields = {"attack", "hp", "max_hp", "base_attack", "base_hp", "remaining"}
        allowed = {owner + "." + field for owner in ("source", "target") for field in unit_fields}
        allowed |= {"last.damage", "last.hp_spent"}
        if path not in allowed:
            raise IRValidationError(f"Unsupported stat path {path!r}")
    if "op" in value:
        args = value.get("args")
        if value["op"] not in {"add", "subtract", "multiply", "divide", "min", "max", "truncate", "float32", "int32"} or not isinstance(args, list) or not args:
            raise IRValidationError(f"Invalid arithmetic expression at {where}")
        if value["op"] in {"subtract", "divide"} and len(args) != 2:
            raise IRValidationError("Binary arithmetic requires two operands")
        if value["op"] in {"truncate", "float32", "int32"} and len(args) != 1:
            raise IRValidationError("Numeric cast requires one operand")
        for child in args:
            validate_number(child, where)
    for key in ("value", "multiply", "add", "cap", "min"):
        if key in value:
            validate_number(value[key], where + "." + key)


def validate_condition(value, where="condition"):
    if value is None:
        return
    if isinstance(value, list):
        for child in value:
            validate_condition(child, where)
        return
    _unknown(value, CONDITION_KEYS, where)
    if "min_allies_faction" in value:
        req = value["min_allies_faction"]
        _unknown(req, {"faction", "count"}, where + ".min_allies_faction")
        if not isinstance(req.get("faction"), str) or type(req.get("count")) is not int or req["count"] < 0:
            raise IRValidationError("Faction condition needs faction and nonnegative count")
    if "has_status" in value and value["has_status"] not in STATUSES:
        raise IRValidationError("Unsupported condition status " + str(value["has_status"]))
    if "hp_below_fraction" in value:
        validate_number(value["hp_below_fraction"], where + ".hp_below_fraction")
    if value.get("damage_kind") not in {None, "physical", "magical", "true"}:
        raise IRValidationError("Unsupported condition damage kind")
    if "native_requirements" in value:
        from .native_conditions import NativeConditionError, parse_condition
        native = value["native_requirements"]
        try:
            if isinstance(native, str):
                parse_condition(native)
            elif not isinstance(native, list) or any(
                not isinstance(req, dict) or set(req) != {"kind", "value"}
                or req["kind"] not in "abcdef" or type(req["value"]) is not int or req["value"] <= 0
                for req in native
            ):
                raise IRValidationError("Invalid native condition requirements")
        except NativeConditionError as exc:
            raise IRValidationError(str(exc)) from exc


def validate_selector(value, where="target"):
    if isinstance(value, dict):
        _unknown(value, {"kind", "type", "count", "exclude_self", "faction"}, where)
        if "kind" in value and "type" in value:
            raise IRValidationError("Selector has conflicting kind/type")
        validate_selector(value.get("kind", value.get("type")), where)
    elif value not in SELECTORS:
        raise IRValidationError(f"Unsupported target selector {value!r}")


def validate_effect(effect, where="effect"):
    if not isinstance(effect, dict) or effect.get("op") not in EFFECT_KEYS:
        raise IRValidationError(f"Unsupported operation at {where}")
    op = effect["op"]
    _unknown(effect, COMMON | EFFECT_KEYS[op], where + "." + op)
    validate_condition(effect.get("condition"), where + ".condition")
    if "target" in effect:
        validate_selector(effect["target"], where + ".target")
    if "count" in effect and (type(effect["count"]) is not int or effect["count"] < 0):
        raise IRValidationError("Effect count must be a nonnegative integer")
    if op == "sequence":
        if not isinstance(effect.get("effects"), list):
            raise IRValidationError("Sequence needs effects list")
        for i, child in enumerate(effect["effects"]):
            validate_effect(child, f"{where}.effects[{i}]")
    if op == "status":
        kind = effect.get("kind", effect.get("status"))
        if kind not in STATUSES:
            raise IRValidationError(f"Unsupported executable status {kind!r}")
    if op == "modifier" and effect.get("on_hit_status") not in {None, "soul_lock"}:
        raise IRValidationError("Only soul_lock on-hit status is implemented")
    if op == "modifier" and "critical_bonus_one_turn" in effect:
        critical = effect["critical_bonus_one_turn"]
        _unknown(critical, {"chance", "ratio"}, where + ".critical_bonus_one_turn")
        for key in ("chance", "ratio"):
            if key not in critical:
                raise IRValidationError("Critical bonus needs chance and ratio")
            validate_number(critical[key], where + ".critical_bonus_one_turn." + key)
    if op == "copy_skill":
        for selector in effect.get("targets", []):
            validate_selector(selector, where + ".targets")
    for key in ("amount", "attack", "hp", "max_hp", "heal", "chance"):
        if key in effect:
            validate_number(effect[key], where + "." + key)
    if op == "noop" and not effect.get("assumption_id"):
        raise IRValidationError("Inactive effects require a named assumption")


def validate_skill(skill, where="skill"):
    if not isinstance(skill, dict) or not skill.get("id"):
        raise IRValidationError("Executable skill requires an ID")
    triggers = skill.get("trigger")
    triggers = triggers if isinstance(triggers, list) else [triggers]
    if not triggers or any(trigger not in TRIGGERS for trigger in triggers):
        raise IRValidationError(f"Unsupported trigger at {where}: {triggers!r}")
    validate_condition(skill.get("condition"), where + ".condition")
    validate_effect(skill.get("effect"), where + ".effect")
