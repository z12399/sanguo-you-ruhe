"""Strict parameter-case binders for global configuration SkillIDs.

A handler's existence is not coverage.  Every row is checked for its exact
parameter shape, submode, condition and current executable IR capabilities.
Partial bindings never expose runnable skills.  Names/descriptions are evidence
only; they are not parsed into executable effects.
"""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re

from .game_catalog import DEFAULT_MANIFEST, GameCatalog, _write_json
from .model_ir import IRValidationError, MODIFIER_KEYS, SELECTORS, EFFECT_KEYS, validate_skill
from .native_conditions import NativeConditionError, parse_condition, parse_condition_star


DEFAULT_COVERAGE = Path("models/skill-coverage-0433.json")
RUNTIME_COVERAGE = Path("models/skill-coverage-runtime-20261031.json")
COMPLETE_NATIVE = Path("evidence/native-mechanics-complete-0433-20261031.json")
HAOQI_IMMUNITIES = ["dot", "execute", "return", "attack_down", "slow", "devour",
                    "silence", "stun", "sealed", "seal", "disarm"]
TIANGANG_IMMUNITIES = ["stun", "execute", "return", "devour", "silence"]
SEMANTIC_OBSERVATIONS = {
    "40": ["native-complete:critical_40"], "52": ["native-complete:heal_self_52"],
    "60": ["native-complete:multi_damage_60", "native:percent_damage_basis"],
    "61": ["native-complete:multi_heal_61"], "203": ["native-complete:dodge_203"],
    "206": ["native-complete:normal_fixed_limit"], "207": ["native-complete:normal_fixed_limit"],
    "250": ["native-complete:lifesteal_250"], "261": ["native-complete:heal_after_attack_261"],
    "300": ["native-complete:aura_300_301"], "301": ["native-complete:aura_300_301"],
}


class SkillBindingError(ValueError):
    def __init__(self, code, description, *, status="partial"):
        super().__init__(description)
        self.code, self.description, self.status = code, description, status


def _ratio(value, divisor=100):
    f = Fraction(value, divisor)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def _expr(stat, multiplier="1", add=0, **kw):
    return {"stat": stat, "multiply": multiplier, "add": add, **kw}


def _normalized(record):
    row = deepcopy(record)
    row.setdefault("prototype", row["attributes"].get("Prototype"))
    row.setdefault("params", {n["tag"]: n["attributes"].get("Value") for n in row.get("children", [])})
    return row


def _params(row, *accepted_shapes):
    expected = [{f"param{i}" for i in shape} for shape in accepted_shapes]
    if set(row["params"]) not in expected:
        raise SkillBindingError("unparsed_parameter_shape", f"未完整解讀參數鍵：{sorted(row['params'])}")
    result = {}
    for key, raw in row["params"].items():
        if not isinstance(raw, str) or not re.fullmatch(r"-?\d+", raw):
            raise SkillBindingError("noninteger_parameter", f"{key}不是已支援整數：{raw!r}")
        result[int(key.removeprefix("param"))] = int(raw)
    return result


def _require(test, code, description):
    if not test:
        raise SkillBindingError(code, description)


def _probability(value, *, cooldown=True):
    if 0 <= value <= 100:
        return {"chance": _ratio(value)}
    if cooldown and 100 < value < 200:
        return {"chance": "1", "cooldown": value - 100}
    raise SkillBindingError("unknown_probability_control", f"機率/控制碼{value}分支未還原")


class SkillRegistry:
    def __init__(self, catalog=None):
        self.catalog = catalog or GameCatalog()
        self.native_routes = {}
        self.native_classes = {}
        self.provenance = deepcopy(self.catalog.provenance)
        if COMPLETE_NATIVE.exists():
            raw = COMPLETE_NATIVE.read_bytes()
            complete = json.loads(raw.decode("utf-8"))
            self.native_routes = {str(r["prototype"]): r for r in complete["factory_routes"]}
            self.native_classes = {str(r["prototype"]): r for r in complete["classes"]}
            self.provenance[COMPLETE_NATIVE.as_posix()] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        self._cache = {}

    def bind(self, skill, *, owner_faction=None, trigger_override=None, _stack=()):
        row = _normalized(self.catalog.skill(skill) if not isinstance(skill, dict) else skill)
        identifier, prototype = str(row["id"]), str(row["prototype"])
        result = {"skill_id": identifier, "prototype": prototype, "status": "unsupported",
            "unit": "configuration_component", "reasons": [], "executable_skills": [],
            "raw_parameters": deepcopy(row["params"]), "source": deepcopy(row.get("source")),
            "required_assumptions": [], "required_context": [], "dependencies": [],
            "scope": "configuration_candidate_not_live_verified"}
        if row.get("duplicate_resolution"):
            result["duplicate_definition_resolution"] = deepcopy(row["duplicate_resolution"])
        try:
            if row.get("ambiguous"):
                raise SkillBindingError("ambiguous_skill_definition", "同SkillID多個原定義未經native loader規則解決；不任選覆蓋", status="unsupported")
            _require(bool(re.fullmatch(r"[1-9][0-9]*", identifier)), "invalid_skill_identifier", "SkillID必須是配置正整數ID")
            if identifier in _stack:
                raise SkillBindingError("recursive_skill_reference", "技能引用形成循環", status="unsupported")
            route = self.native_routes.get(prototype)
            if route and route["default_null_case"]:
                raise SkillBindingError("native_factory_null", "配置存在，但此包factory走null分支；不是可用空效果", status="unsupported")
            handler = getattr(self, "_p" + prototype, None)
            if handler is None:
                raise SkillBindingError("prototype_unimplemented", "此Prototype尚無已驗參數case binder", status="unsupported")
            if parse_condition_star(row["attributes"].get("ConditionStar", "")):
                raise SkillBindingError("condition_star_multiplier_uncompiled", "ConditionStar聚合星數的各族用法尚未接入，不能忽略")
            requirements = parse_condition(row["attributes"].get("Condition", ""))
            if row["attributes"].get("Summon") not in {None, "", "0", "1"}:
                raise SkillBindingError("unknown_summon_flag", "未知Summon旗標")
            skills = handler(row, result, owner_faction, _stack + (identifier,))
            for executable in skills:
                if requirements:
                    executable["condition"] = {**executable.get("condition", {}), "native_requirements": requirements}
                if trigger_override is not None:
                    executable["trigger"] = trigger_override
                validate_skill(executable)
            result.update(status="supported", executable_skills=skills)
        except SkillBindingError as exc:
            result.update(status=exc.status, reasons=[{"code": exc.code, "description": exc.description}])
        except IRValidationError as exc:
            result.update(status="partial", reasons=[{"code": "engine_ir_extension_required", "description": str(exc)}])
        except NativeConditionError as exc:
            result.update(status="partial", reasons=[{"code": "condition_parse_unsupported", "description": str(exc)}])
        return result

    def _emit(self, row, effect, *, trigger=None, control=None, native_observations=()):
        native = row.get("native_binding", {})
        if not native or native.get("status") == "Unknown":
            native = self.catalog.skill(row["id"])["native_binding"]
        refs = list(dict.fromkeys([*native_observations, *SEMANTIC_OBSERVATIONS.get(str(row["prototype"]), [])]))
        native_flags = deepcopy(self.native_classes.get(str(row["prototype"]), {}).get("constant_fields", {}))
        # Native ordinary-magic copying also excludes conditional/Summon skills
        # and Config.ID8000..8999.  Do not infer this from visible skill names.
        copyable = (native_flags.get("is_magic_at_14") == 1
            and native_flags.get("exclude_copy_at_16") == 0
            and native_flags.get("copy_eligible_at_20") == 1
            and not (8000 <= int(row["id"]) <= 8999)
            and not row["attributes"].get("Condition")
            and row["attributes"].get("Summon") != "1")
        return [{"id": "config-skill:" + row["id"], "name": row["attributes"].get("Name", ""),
            "trigger": trigger or ("entry" if row["attributes"].get("Summon") == "1" else "active"),
            "effect": effect, "priority": native.get("priority", row.get("priority", 0)),
            "copyable": copyable, "native_flags": native_flags,
            **(control or {}), "definition_source": {"configuration": deepcopy(row.get("source")),
                "skill_id": row["id"], "prototype": row["prototype"],
                "parameters": deepcopy(row["params"]), "native": deepcopy(native),
                "native_observation_refs": refs,
                "semantic_evidence_files": list(dict.fromkeys(
                    COMPLETE_NATIVE.as_posix() if r.startswith("native-complete:") else "evidence/native-mechanics-0433-20261031.json" for r in refs)),
                "raw_description": row["attributes"].get("Description", "")},
            "translation_status": "Inferred", "translation_unit": "configuration_component"}]

    # Fixed/native constructor modifiers.  Empty descriptions are deliberately
    # irrelevant: their actual native component remains executable.
    def _p240(self, row, result, faction, stack):
        _params(row, ())
        return self._emit(row, {"op": "modifier", "status_immunities": HAOQI_IMMUNITIES},
            trigger="modifier", native_observations=["native:anti_magic_240"])

    def _p340(self, row, result, faction, stack):
        p = _params(row, (1,))
        _require(p[1] > 0, "nonpositive_percent_defence", "非正數Proto340基數/旗標分支未支援")
        return self._emit(row, {"op": "modifier", "percent_damage_cap_base": p[1],
            "status_immunities": TIANGANG_IMMUNITIES}, trigger="modifier",
            native_observations=["native:percent_defence_execute_gate", "native:percent_damage_basis"])

    def _p334(self, row, result, faction, stack):
        _params(row, ())
        return self._emit(row, {"op": "modifier", "ignore_evade": True,
            "ignore_physical_reduction": True, "ignore_physical_cap": True}, trigger="modifier",
            native_observations=["native:ignore_reduction_crosses_normal_cap"])

    def _p336(self, row, result, faction, stack):
        _params(row, ())
        return self._emit(row, {"op": "modifier", "on_hit_status": "soul_lock"}, trigger="modifier")

    def _p203(self, row, result, faction, stack):
        p = _params(row, (1,))
        _require(0 <= p[1] <= 100, "dodge_probability_outside_range", "閃避機率超出已解範圍")
        return self._emit(row, {"op": "modifier", "evade_chance": _ratio(p[1])}, trigger="modifier")

    def _p206(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p[2] == 100, "probabilistic_block_ir_required", "此引擎尚未逐row擲機率格擋")
        _require(p[1] >= 0, "negative_block", "負數格擋分支未支援")
        return self._emit(row, {"op": "modifier", "physical_reduction": p[1]}, trigger="modifier")

    def _p207(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p[1] >= 0 and 0 <= p[2] <= 100, "physical_cap_parameter_range", "物理上限參數不在已解範圍")
        effect = {"op": "modifier", "physical_cap": p[1]}
        if p[2] != 100:
            _require("physical_cap_chance" in MODIFIER_KEYS, "probabilistic_cap_ir_required", "機率物理上限需要引擎擴展")
            effect["physical_cap_chance"] = _ratio(p[2])
        return self._emit(row, effect, trigger="modifier", native_observations=["native:ignore_reduction_crosses_normal_cap"])

    def _p233(self, row, result, faction, stack):
        p = _params(row, (1,))
        _require("magic_reduction" in MODIFIER_KEYS, "magic_reduction_ir_required", "固定法減需要引擎擴展；大數值不等於法免")
        _require(p[1] >= 0, "negative_magic_reduction", "負數魔減未支援")
        return self._emit(row, {"op": "modifier", "magic_reduction": p[1]}, trigger="modifier")

    def _p235(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p[2] == 2, "magic_vulnerability_mode", "未解非加成型法術易傷")
        return self._emit(row, {"op": "modifier", "magic_vulnerability_multiplier": _ratio(100 + p[1])}, trigger="modifier")

    def _p338(self, row, result, faction, stack):
        p = _params(row, (1,))
        result["required_assumptions"].append({"id": "fake_die_counter_lifecycle_candidate",
            "description": "native確認回復目標HP；每次上場一次與回合內不死採假死明文候選，counter所有reset路徑仍待核。"})
        return self._emit(row, {"op": "prevent_death", "heal": p[1] if p[1] > 0 else _expr("source.max_hp"),
            "uses_per_entry": 1, "duration": 1, "immune_until_round_end": True}, trigger="modifier",
            native_observations=["native:fake_die_338"])

    def _p342(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p == {1: 100, 2: 0}, "wall_cover_reduction_unimplemented", "城牆代承受的機率/減傷分支尚未支援")
        return self._emit(row, {"op": "wall_redirect"}, trigger="modifier")

    def _p40(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require("critical_bonus_one_turn" in MODIFIER_KEYS, "critical_one_turn_ir_required", "原生暴擊累加當回合AT，不能當本次固定倍率")
        _require(0 <= p[1] <= 100, "critical_cooldown_unimplemented", "被動暴擊冷卻碼未支援")
        return self._emit(row, {"op": "modifier", "critical_bonus_one_turn": {
            "chance": _ratio(p[1]), "ratio": _ratio(p[2])}}, trigger="modifier")

    def _p260(self, row, result, faction, stack):
        p = _params(row, (1,))
        _require("extra_attack_requires_opposite" in MODIFIER_KEYS, "extra_attack_opposite_gate_required", "原生連擊須有正對敵；攻城牆不額外攻擊")
        _require(0 <= p[1] <= 100, "extra_attack_probability", "額外攻擊機率未解")
        return self._emit(row, {"op": "modifier", "extra_attack_chance": _ratio(p[1]),
            "extra_attacks": 1, "extra_attack_requires_opposite": True}, trigger="modifier",
            native_observations=["native:combo_and_double_attack"])

    def _p261(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        control = _probability(p[1], cooldown=False)
        return self._emit(row, {"op": "heal", "target": "self",
            "amount": _expr("source.attack", _ratio(p[2]))}, trigger="after_attack", control=control)

    def _p250(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3))
        _require(p[2] == 100, "lifesteal_probability_unimplemented", "此引擎lifesteal尚未逐row擲機率")
        _require(p[3] == 0, "lifesteal_distribution_unimplemented", "全友分攤吸血尚未支援")
        return self._emit(row, {"op": "lifesteal", "ratio": _ratio(p[1]),
            "basis": "damage_dealt"}, trigger="modifier")

    def _p270(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p[2] == 0 and 0 <= p[1] <= 100, "splash_mode_unimplemented", "橫掃非普通兩側傷害分支未支援")
        return self._emit(row, {"op": "splash", "chance": _ratio(p[1]), "ratio": "1", "radius": 1}, trigger="modifier")

    def _p52(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3))
        _require(p[3] in {0, 1}, "self_heal_basis_unimplemented", "自療基數分支未解")
        amount = _expr("source.max_hp", _ratio(p[1])) if p[3] == 1 else p[1]
        return self._emit(row, {"op": "heal", "target": "self", "amount": amount}, control=_probability(p[2]))

    def _p2(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4))
        # This exact component already has an independently reviewed
        # translation in the summoned Zhuge Liang model.  It is deliberately
        # not generalized to the other 57 MultiDamage parameter cases.
        _require(row["id"] == "135" and p == {1: 750, 2: 18, 3: 4, 4: 100},
                 "multi_damage_legacy_case_only", "Proto2只保留已精讀Skill135固定子case，其餘未還原")
        result["required_assumptions"].append({"id": "known_zhuge_skill135_translation_candidate",
            "description": "沿用包內Card10 Skill135既有精讀翻譯；不是Proto2整族native參數解碼已完成。"})
        return self._emit(row, {"op": "damage", "target": "random_enemies", "count": p[3],
            "kind": "magic", "amount": _expr("source.attack", _ratio(p[2]), p[1])}, control=_probability(p[4]))

    def _p71(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4))
        _require(p[1] == 100 and p[2] == 1 and p[4] == 2,
                 "combo_multihit_or_selector_uncompiled", "Proto71僅編已知仙指型單目標最低HP分支，不合併亂舞多段為一擊")
        return self._emit(row, {"op": "damage", "target": "lowest_hp_enemy", "count": 1,
            "kind": "true", "amount": _expr("source.attack", _ratio(p[3]))},
            native_observations=["native:combo_and_double_attack"])

    def _p60(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(1 <= p[2] <= 5 and p[4] in {0, 1} and p[5] in {0, 1}, "multi_damage_submode", "多目標傷害參數子模式未完整解讀")
        effect = {"op": "damage", "target": "all_enemies" if p[2] == 5 else "random_enemies",
            "count": p[2], "kind": "true" if p[5] else "magic"}
        if p[4]:
            effect.update(amount=_expr("target.max_hp", _ratio(p[1])), percent_coefficient=_ratio(p[1]))
        else:
            effect["amount"] = _expr("source.attack", _ratio(p[6]), p[1])
        return self._emit(row, effect, control=_probability(p[3]),
            native_observations=["native:percent_damage_basis", "native:cooldown_101"])

    def _p61(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(1 <= p[2] <= 5 and p[4] in {0, 1}, "multi_heal_submode", "多目標治療子模式未完整解讀")
        target = "all_allies" if p[2] == 5 else "random_wounded_allies"
        _require(target in SELECTORS, "wounded_ally_selector_required", "選擇非滿血隊友需要引擎選擇器")
        amount = _expr("target.max_hp", _ratio(p[1]), cap=p[5]) if p[4] else _expr("source.attack", _ratio(p[6]), p[1])
        return self._emit(row, {"op": "heal", "target": target, "count": p[2], "amount": amount}, control=_probability(p[3]))

    def _p62(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3))
        _require(p[3] in {0, 1}, "haste_selector_unimplemented", "神速目標模式未解")
        target = "slowest_hand_ally" if p[3] else "fastest_hand_ally"
        _require(target in SELECTORS, "fastest_hand_selector_required", "最快準備卡選擇器尚未接入")
        return self._emit(row, {"op": "hasten", "target": target, "amount": p[2]},
            control=_probability(p[1]), native_observations=["native:haste_special_summon"])

    def _p68(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(p[4] == 1 and p[5] in {0, 1}, "chain_seed_mode_unimplemented", "目前只支持隨機首敵連閃，其餘首敵模式未接入")
        return self._emit(row, {"op": "chain_damage", "target": "random_enemy",
            "kind": "true" if p[5] else "magic", "amount": _expr("source.attack", _ratio(p[6]), p[2]),
            "chain_mode": "linear_increment", "chain_increment": _ratio(p[3]),
            "chain_targets": "longer_contiguous_side", "unique_targets": True},
            control=_probability(p[1]), native_observations=["native:chain_lightning_68"])

    def _p91(self, row, result, faction, stack):
        p = _params(row, (1, 2))
        _require(p[2] == 0, "execute_selector_unimplemented", "生命比較斬殺非普通目標模式未解")
        return self._emit(row, {"op": "execute", "target": "random_enemy_below_self_hp", "count": 1,
            "below_source_hp": True}, control=_probability(p[1]))

    def _aura(self, row, result, faction, stat):
        p = _params(row, (1, 2, 3), (1, 2, 3, 4))
        amount = p[1]
        if p[2] != 0:
            if stat == "attack":
                product = {"op": "int32", "args": [{"op": "multiply", "args": [_expr("target.base_attack"), p[1]]}]}
                amount = {"op": "truncate", "args": [{"op": "divide", "args": [product, 100]}]}
            else:
                divided = {"op": "truncate", "args": [{"op": "divide", "args": [_expr("target.base_hp"), 100]}]}
                amount = {"op": "int32", "args": [{"op": "multiply", "args": [p[1], divided]}]}
        if 4 in p:
            amount = {"value": amount, "cap": p[4]} if not isinstance(amount, dict) else {**amount, "cap": p[4]}
        effect = {"op": "aura", stat: amount, "exclude_self": False}
        if p[3] == -1:
            effect["target"] = "self"
        elif p[3] != 0:
            if faction is None:
                result["required_context"].append("owner_current_faction")
                raise SkillBindingError("owner_faction_context_required", "同勢力光環需template明示owner勢力")
            effect["faction"] = str(faction)
        return self._emit(row, effect, trigger="aura")

    def _p300(self, row, result, faction, stack):
        return self._aura(row, result, faction, "attack")

    def _p301(self, row, result, faction, stack):
        return self._aura(row, result, faction, "hp")

    def _p202(self, row, result, faction, stack):
        p = _params(row, (1,))
        return self._emit(row, {"op": "return_to_hand", "target": "self"},
            trigger="death", control=_probability(p[1], cooldown=False), native_observations=["native:revive"])

    def _p53(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3))
        _require(p[2] == 0 and p[3] in {1, 2}, "revive_destination_mode_unimplemented", "復活param2非手牌/準備區普通分支尚未解")
        return self._emit(row, {"op": "revive", "target": "random_ally_grave", "count": p[3],
            "destination": "hand_or_deck"}, control=_probability(p[1]), native_observations=["native:revive"])

    def _p64(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4))
        _require(p[2] == 2 and p[4] == 2 and p[3] > 0, "copy_attribute_mode_unimplemented", "目前只支持幻化型最高HP友方且同時複製AT/HP")
        result["required_assumptions"].append({"id": "copy_stats_cap_and_max_candidate",
            "description": "沿用已精讀幻化翻譯：以自身base為上限且不降低既有值；其他Native64分支未冒充已還原。"})
        return self._emit(row, {"op": "copy_stats", "target": "highest_hp_ally", "exclude_self": True,
            "self_cap_multiplier": str(p[3])}, control=_probability(p[1]))

    def _p96(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(p[3] in {1, 2} and p[5] == 0 and p[6] == 0, "devour_growth_or_selector_unimplemented", "累次吞噬係數或特定友方排序尚未接入")
        _require(p[2] >= 0 and p[4] >= 1, "devour_negative_gain", "非正吞噬增益/上限分支未解")
        return self._emit(row, {"op": "devour", "target": "random_enemy" if p[3] == 1 else "random_ally",
            "ratio": _ratio(p[2]), "gain_cap_mode": "per_gain", "cap_parameter": p[4]},
            control=_probability(p[1]), native_observations=["native:eat_96"])

    def _p94(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(p[6] == 0, "summon_blessing_inheritance_uncompiled", "召喚祝福繼承分支尚未支援")
        _require("max_matching_per_source" in EFFECT_KEYS["summon"], "summon_source_capacity_ir_required", "召喚需要同source同template場上上限，不能只發count")
        template = str(p[2])
        _require(template in self.catalog.cards, "summon_template_missing", "召喚CardID在凍結配置不存在")
        placeholder = f"dependency:skill:{row['id']}:card:{template}:star:{p[3]}"
        dependency = {"kind": "summoned_template", "card_id": template, "requested_star": p[3], "placeholder": placeholder,
            "level": "source.level", "skin_id": None, "blessing_skill_ids": [], "p4_unused_in_native_exec": p[4]}
        result["dependencies"].append(dependency)
        return self._emit(row, {"op": "summon", "cards": [placeholder],
            "count": p[5] % 10, "max_matching_per_source": p[5] // 10,
            "death_destination": "dissipated"}, control=_probability(p[1]),
            native_observations=["native:summon_card_construction", "native:summon94_capacity"])

    def _p98(self, row, result, faction, stack):
        p = _params(row, (1, 2, 3, 4, 5, 6))
        _require(p[2] > 9 and p[3] == 0 and p[4] == 2 and p[6] == 0,
                 "random_summon_filter_uncompiled", "只支持明示Conjure pool的已知子case，勢力/稀有度篩選分支未還原")
        pool = next((n for n in self.catalog.document("CardPool")
                     if n.tag == "Conjure" and n.get("type") == str(p[2])), None)
        _require(pool is not None and len(pool) > 0, "summon_pool_missing", "召喚池未在原始CardPool找到")
        references = []
        for child in pool:
            template = child.get("id")
            _require(child.tag == "Card" and template in self.catalog.cards,
                     "summon_pool_card_unresolved", "召喚池含未解析節點/卡片")
            placeholder = f"dependency:skill:{row['id']}:card:{template}:star:{p[5]}"
            references.append(placeholder)
            result["dependencies"].append({"kind": "summoned_template", "card_id": template,
                "requested_star": p[5], "placeholder": placeholder, "level": "source.level",
                "skin_id": None, "blessing_skill_ids": [],
                "source_pool": {"member": "assets/config/CardPool.xml", "type": p[2]},
                "p3_p4_filters_inactive_in_explicit_pool_branch": [p[3], p[4]]})
        return self._emit(row, {"op": "summon", "cards": references, "count": 1,
            "choice": "uniform", "death_destination": "dissipated"}, control=_probability(p[1]),
            native_observations=["native:summon_card_construction", "native:conjure_pool11"])

    def _wrapper(self, row, result, faction, stack, trigger):
        p = _params(row, (1, 2))
        child = str(p[2])
        _require(child in self.catalog.skills, "wrapper_child_missing", "隱藏wrapper引用不存在的SkillID")
        _require(self.catalog.skill(child)["native_binding"].get("family") == "active_class",
                 "wrapper_nonactive_child_uncompiled", "wrapper引用非主動class時不能把常駐modifier當即時效果執行")
        bound = self.bind(child, owner_faction=faction, trigger_override=trigger, _stack=stack)
        result["dependencies"].append({"kind": "skill_component", "skill_id": child, "binding": deepcopy(bound)})
        if bound["status"] != "supported":
            raise SkillBindingError("wrapper_child_not_supported", f"子技能{child}尚未完整支援：" + ",".join(x["code"] for x in bound["reasons"]))
        _require(all(not s.get("cooldown") for s in bound["executable_skills"]), "wrapper_child_cooldown_unimplemented", "wrapper子技能獨立冷卻狀態未支援")
        effects = []
        for executable in bound["executable_skills"]:
            effect = deepcopy(executable["effect"])
            if executable.get("condition"):
                effect = {"op": "sequence", "condition": deepcopy(executable["condition"]), "effects": [effect]}
            if executable.get("chance", "1") != "1":
                effect = {"op": "sequence", "chance": executable["chance"], "effects": [effect]}
            effects.append(effect)
        result["required_assumptions"].extend(bound["required_assumptions"])
        executable = self._emit(row, {"op": "sequence", "effects": effects}, trigger=trigger,
            control=_probability(p[1], cooldown=False))
        if trigger == "on_hit":
            executable[0]["condition"] = {"damage_kind": "physical"}
        return executable

    def _p346(self, row, result, faction, stack):
        return self._wrapper(row, result, faction, stack, "death")

    def _p347(self, row, result, faction, stack):
        return self._wrapper(row, result, faction, stack, "on_hit")

    def coverage(self):
        statuses = defaultdict(list)
        reasons = defaultdict(list)
        assumptions = defaultdict(list)
        by_prototype = defaultdict(Counter)
        record_statuses = Counter()
        ambiguities = {}
        shadowed_records = []
        for identifier in self.catalog.skills:
            bound = self.bind(identifier)
            statuses[bound["status"]].append(identifier)
            raw = self.catalog.skills[identifier]
            variants = raw.get("variants", [raw])
            for index, variant in enumerate(variants):
                shadowed = "duplicate_resolution" in raw and index + 1 != raw["duplicate_resolution"]["selected_source_order"]
                record_status = "unsupported" if shadowed else bound["status"]
                record_statuses[record_status] += 1
                by_prototype[str(variant["attributes"].get("Prototype"))][record_status] += 1
                if shadowed:
                    shadowed_records.append({"skill_id": identifier, "source_order": index + 1,
                        "prototype": variant["attributes"].get("Prototype"), "source": deepcopy(variant["source"]),
                        "reason": "native_first_wins_shadowed_definition", "resolution": deepcopy(raw["duplicate_resolution"])})
            if raw.get("ambiguous"):
                ambiguities[identifier] = {"record_count": len(variants),
                    "prototype_candidates": [v["attributes"].get("Prototype") for v in variants],
                    "sources": [deepcopy(v["source"]) for v in variants], "selected_variant": None}
            for reason in bound["reasons"]:
                reasons[reason["code"]].append(identifier)
            if bound["status"] == "supported":
                for assumption in bound["required_assumptions"]:
                    assumptions[assumption["id"]].append(identifier)
        return {"schema_version": "1.0", "kind": "strict_global_skill_binding_coverage",
            "scope": deepcopy(self.catalog.scope), "provenance": deepcopy(self.provenance),
            "total_skill_records": len(self.catalog.skill_records), "distinct_skill_ids": len(self.catalog.skills),
            "status_counts": dict(record_statuses), "distinct_skill_status_counts": {k: len(v) for k, v in statuses.items()},
            "skill_ids_by_status": dict(statuses), "skill_ids_by_blocker": dict(reasons),
            "supported_skill_ids_by_required_assumption": dict(assumptions),
            "ambiguous_skill_ids": ambiguities,
            "shadowed_raw_records": shadowed_records,
            "prototype_cases": {p: dict(by_prototype[p]) for p in sorted(by_prototype, key=int)},
            "coverage_unit": "單一SkillID配置元件；完整卡必須全部skill vector及依賴均可編譯。",
            "policy": {"unknown_is_not_noop": True, "partial_is_not_runnable": True,
                "condition_calls_not_inferred": True, "text_umbrellas_not_auto_expanded": True,
                "full_game_executable": False, "supported_is_not_live_verified": True}}

    def write_coverage(self, path=None):
        report = self.coverage()
        _write_json(path or (RUNTIME_COVERAGE if self.catalog.is_runtime_overlay else DEFAULT_COVERAGE), report)
        return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="逐SkillID嚴格編譯已支援的參數分支，未知不當空效果。")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("skill").add_argument("id")
    coverage = subs.add_parser("coverage")
    coverage.add_argument("--output")
    args = parser.parse_args(argv)
    registry = SkillRegistry(GameCatalog(args.manifest))
    result = registry.bind(args.id) if args.command == "skill" else registry.write_coverage(args.output)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
