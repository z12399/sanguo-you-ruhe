"""Compile complete parameterized configuration vectors into Battle scenarios.

One unsupported component blocks the complete scenario.  No hidden skill is
omitted and no partial binding is executable.  This is a hypothesis compiler,
not evidence that these cards form a legal player roster on the live server.
"""

from copy import deepcopy
import hashlib
import json

from .battle_model import DEFAULT_RULES
from .game_catalog import GameCatalog, GameCatalogError
from .skill_registry import SkillRegistry


CARD_SPEC_KEYS = {"card_id", "level", "star", "skin_id", "blessing_skill_ids", "extra_skill_ids",
                  "stat_overrides", "faction_override", "source", "role"}


class ScenarioCompilationError(ValueError):
    pass


class ScenarioCompiler:
    def __init__(self, catalog=None, registry=None):
        self.catalog = catalog or GameCatalog()
        self.registry = registry or SkillRegistry(self.catalog)
        self.templates = {}
        self.bindings = {}
        self.blockers = []
        self.assumptions = {}

    def _block(self, code, description, **details):
        self.blockers.append({"code": code, "description": description, **details})

    def _dependencies(self, bound):
        result = []
        for dependency in bound["dependencies"]:
            if dependency["kind"] == "summoned_template":
                result.append(dependency)
            elif dependency["kind"] == "skill_component":
                result.extend(self._dependencies(dependency["binding"]))
        return result

    def _rewrite_dependencies(self, value, replacements):
        if isinstance(value, dict):
            return {k: self._rewrite_dependencies(v, replacements) for k, v in value.items()}
        if isinstance(value, list):
            return [self._rewrite_dependencies(v, replacements) for v in value]
        return replacements.get(value, value) if isinstance(value, str) else value

    def compile_card(self, specification):
        spec = deepcopy(specification)
        if not isinstance(spec, dict) or set(spec) - CARD_SPEC_KEYS:
            self._block("unparsed_card_specification", "卡片spec含未解讀欄位", specification=spec)
            return None
        if not {"card_id", "level", "star"} <= set(spec):
            self._block("missing_card_parameters", "卡片必須指定card_id/level/star", specification=spec)
            return None
        key_payload = json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        key = "config-template:" + hashlib.sha256(key_payload.encode("utf-8")).hexdigest()[:20]
        if key in self.templates:
            return key  # Graph cycles retain the same template; units get new identities in Battle.
        try:
            source = self.catalog.parameterize_card(spec["card_id"], level=spec["level"], star=spec["star"],
                skin_id=spec.get("skin_id"), blessing_skill_ids=spec.get("blessing_skill_ids", ()),
                extra_skill_ids=spec.get("extra_skill_ids", ()))
        except (GameCatalogError, KeyError) as exc:
            self._block("invalid_parameterized_template", str(exc), specification=spec)
            return None
        unresolved = deepcopy(source["unresolved"])
        overrides = spec.get("stat_overrides", {})
        if not isinstance(overrides, dict) or set(overrides) - {"attack", "hp", "wait"}:
            self._block("unparsed_stat_override", "只接受明示attack/hp/wait覆寫", specification=spec)
            return None
        if {"attack", "hp", "wait"} <= set(overrides):
            unresolved = [u for u in unresolved if u["kind"] != "skin_stat_composition"]
        for gap in unresolved:
            self._block("template_initialization_gap", "參數化模板仍有未解部分", template_id=key, gap=gap)
        stats = {**source["base_stats_without_skin_or_blessings"], **overrides}
        if any(type(stats[s]) is not int or stats[s] < (1 if s == "hp" else 0) for s in ("attack", "hp", "wait")):
            self._block("invalid_battle_stats", "Battle初始化需要有效整數AT/HP/wait", template_id=key, stats=stats)
            return None
        raw = self.catalog.cards[str(spec["card_id"])]
        faction = str(spec.get("faction_override", raw["attributes"]["shili"]))
        template = {"name": source["name"], "faction": faction, **stats, "stars": source["effective_star"],
            "level": spec["level"], "skills": [], "configuration_source": source["source"],
            "configuration_specification": spec, "configuration_input_skill_ids": source["input_skill_ids"],
            "player_usable_status": "Unknown"}
        try:
            template["native_identity"] = {"card_id": str(spec["card_id"]), "faction": int(faction),
                "gender": int(bool(raw["attributes"]["Female"]) and raw["attributes"]["Female"][0] in "TYty1"),
                "rarity": int(raw["attributes"]["Rare"]), "stars": source["effective_star"]}
        except (ValueError, KeyError) as exc:
            self._block("native_identity_unresolved", "原生條件需要明確勢力/性別/稀有度元資料", template_id=key, detail=str(exc))
        if "role" in spec:
            if spec["role"] != "boss":
                self._block("unknown_role_override", "角色覆寫目前只接受明示boss", template_id=key)
            else:
                template["role"] = "boss"
        self.templates[key] = template
        self.bindings[key] = []
        for occurrence, identifier in enumerate(source["input_skill_ids"]):
            if identifier not in self.catalog.skills:
                self._block("unresolved_skill_id", "卡片完整skill vector含未解析SkillID", template_id=key, skill_id=identifier)
                continue
            bound = self.registry.bind(identifier, owner_faction=faction)
            self.bindings[key].append(bound)
            if bound["status"] != "supported":
                self._block("skill_not_supported", "卡片技能元件尚未完整可執行", template_id=key,
                    skill_id=identifier, status=bound["status"], reasons=bound["reasons"])
                continue
            replacements = {}
            for dependency in self._dependencies(bound):
                child_spec = {"card_id": dependency["card_id"], "level": spec["level"],
                    "star": dependency["requested_star"], "skin_id": dependency.get("skin_id"),
                    "blessing_skill_ids": dependency.get("blessing_skill_ids", [])}
                child = self.compile_card(child_spec)
                if child is not None:
                    replacements[dependency["placeholder"]] = child
            skills = self._rewrite_dependencies(deepcopy(bound["executable_skills"]), replacements)
            for executable in skills:
                # Repeated configured IDs are separate native skill objects;
                # they cannot share cooldown/counter identity in Battle.
                executable["id"] += f":input:{occurrence}"
            template["skills"].extend(skills)
            for assumption in bound["required_assumptions"]:
                self.assumptions[assumption["id"]] = {"status": "Inferred", **assumption,
                    "value": "selected_configuration_candidate", "source_claim_ids": []}
        scalar_components = {}
        for executable in template["skills"]:
            effect = executable["effect"]
            if effect["op"] == "prevent_death":
                fields = ["fake_die_shared_counter"]
            elif effect["op"] == "modifier":
                fields = [f for f in ("evade_chance", "extra_attack_chance", "percent_damage_cap_base",
                                      "magic_vulnerability_multiplier") if f in effect]
            else:
                fields = []
            for field in fields:
                if field in scalar_components:
                    self._block("modifier_stacking_uncompiled", "多個原生元件的此欄疊加尚未完整還原；不能直接加算",
                        template_id=key, field=field, component_ids=[scalar_components[field], executable["id"]])
                scalar_components[field] = executable["id"]
        return key

    def compile(self, *, player, enemy, player_wall_hp, enemy_wall_hp, rules=None,
                scenario_id="scenario:global-configuration-experiment"):
        if self.templates:
            raise ScenarioCompilationError("Use a new compiler for each scenario")
        for side, value in (("player", player_wall_hp), ("enemy", enemy_wall_hp)):
            if type(value) is not int or value <= 0:
                raise ScenarioCompilationError(f"{side}_wall_hp must be a positive integer")
        decks = {"player": [self.compile_card(s) for s in player], "enemy": [self.compile_card(s) for s in enemy]}
        coverage = {"templates": len(self.templates), "skill_components": sum(len(x) for x in self.bindings.values()),
            "blocked_components": sum(b["status"] != "supported" for x in self.bindings.values() for b in x)}
        if self.blockers:
            return {"status": "blocked", "scenario": None, "blockers": deepcopy(self.blockers), "coverage": coverage}
        model_rules = {**deepcopy(DEFAULT_RULES), **deepcopy(rules or {})}
        assumptions = [{"id": "configuration_base_stats_candidate", "status": "Inferred",
            "description": "使用指定版本包內卡片基值與成長；配置與當前伺服器、實卡skin/額外向量及玩家合法性未自動確認。",
            "value": "packaged_base_stats_and_explicit_overrides", "source_claim_ids": []},
            {"id": "configuration_rule_policy", "status": "Inferred", "description": "全部結算政策顯式保存在rules，完成計算不代表實戰校準通過。",
             "value": deepcopy(model_rules), "source_claim_ids": []},
            {"id": "rational_numeric_candidate", "status": "Inferred", "description": "IR使用有理式與rules取整；不宣稱已逐bit重現所有native float32中間值。",
             "value": model_rules["rounding"], "source_claim_ids": []}, *self.assumptions.values()]
        scenario = {"schema_version": "1.0", "id": scenario_id, "domain": "hypothesis",
            "scope": deepcopy(self.catalog.scope), "assumptions": assumptions, "rules": model_rules,
            "cards": deepcopy(self.templates), "sides": {
                "player": {"wall_hp": player_wall_hp, "deck": decks["player"]},
                "enemy": {"wall_hp": enemy_wall_hp, "deck": decks["enemy"]}},
            "provenance": deepcopy(self.registry.provenance),
            "warnings": ["配置實驗；玩家可用性與現行熱更新等價未確認，不能直接作遊戲牌組推薦。"]}
        return {"status": "supported", "scenario": scenario, "blockers": [], "coverage": coverage}


def compile_scenario(*, player, enemy, player_wall_hp, enemy_wall_hp, rules=None, catalog=None):
    return ScenarioCompiler(catalog).compile(player=player, enemy=enemy, player_wall_hp=player_wall_hp,
        enemy_wall_hp=enemy_wall_hp, rules=rules)
