"""Source-bounded enemy instances and native battle input specifications.

An encounter is an identity plus local overrides, never a new global Card row.
The two XML producer paths deliberately remain distinct.  The legacy
CardLevelInfo parser is understood, but its conversion to a runtime Card/server
response has not been found; that gap cannot be replaced with level/HP defaults.
"""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from .game_catalog import GameCatalog, RUNTIME_MANIFEST, _node


PRODUCER_EVIDENCE = Path("evidence/encounter-producers-0433-20261031.json")
RUNTIME_COVERAGE = Path("models/encounter-coverage-runtime-20261031.json")
LIBRARY_SHA256 = "31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a"
DIRECT_PRODUCERS = {
    "VipLevelInfo": "VipLevelBaseInfo::load",
    "GuildInstanceLevelInfo": "GuildInstanceDetailConfig::load",
    "SpecialBossLevelInfo": "BossShowInfo::load",
    "GuildBossLevelInfo": "BossShowInfo::load",
}
GENERIC_PRODUCERS = {
    "LevelInfo": "LevelDifficulty::load",
    "RogInfo": "RogLevel::load -> LevelDifficulty::load",
    "SmashInfo": "SmashLevel::load -> LevelDifficulty::load",
    "TowerInfo": "TowerInfo::load -> LevelDifficulty::load",
    "ExpeditionInfo": "ExpeditionLevelInfo::load",
}
CARD_KEYS = ("id", "level", "star", "ins", "rune", "skin")
REPLAY_CARD_KEYS = ("id", "level", "star", "inscription", "rune", "skin")
ARG_NAMES = ("card_id", "level", "stars", "inscription", "rune", "skin")


class EncounterModelError(ValueError):
    pass


def _int(raw, key, *, default=None):
    value = raw.get(key)
    if value is None:
        return default
    # No emulation of tinyxml malformed-string coercion: preserve and block.
    try:
        result = int(value)
    except (ValueError, TypeError):
        raise EncounterModelError(f"Invalid integer attribute {key}: {value!r}") from None
    if str(result) != str(value).strip() or not -(1 << 31) <= result < 1 << 31:
        raise EncounterModelError(f"Noncanonical/out-of-range integer {key}: {value!r}")
    return result


def _bool(raw, key, *, default=False):
    value = raw.get(key)
    if value is None:
        return default
    if value in ("1", "true", "True", "TRUE"):
        return True
    if value in ("0", "false", "False", "FALSE"):
        return False
    raise EncounterModelError(f"Unsupported native Boolean attribute {key}: {value!r}")


def native_weighted_index(weights, rand_value):
    """Exact observed getCard cumulative boundary, given an explicit libc draw.

    This is *not* battle tape RNG. Native compares rand()%total <= cumulative;
    e.g. weights [10,10] give residues 0..10 to the first candidate, 11..19 to
    the second. No distribution for libc rand(), nor caller/seed, is invented.
    """
    if type(rand_value) is not int or not 0 <= rand_value < 1 << 31:
        raise EncounterModelError("An explicit nonnegative signed-int libc rand value is required")
    if not weights or any(type(w) is not int or w < 0 for w in weights):
        raise EncounterModelError("Weights must be a nonempty sequence of nonnegative integers")
    total = sum(weights)
    if not 1 <= total < 1 << 31:
        raise EncounterModelError("Zero or overflowing native rate sum is unsupported")
    residue, cumulative = rand_value % total, 0
    for index, weight in enumerate(weights):
        cumulative += weight
        if residue <= cumulative:
            return index
    raise EncounterModelError("Native weighted selection did not select a candidate")


class EncounterModel:
    """All encounters, raw XML, typed local descriptors and strict native specs."""

    def __init__(self, catalog=None, *, producer_evidence=PRODUCER_EVIDENCE):
        self.catalog = catalog or GameCatalog(RUNTIME_MANIFEST)
        path = Path(producer_evidence)
        path = path if path.is_absolute() else self.catalog.repo / path
        raw = path.read_bytes()
        self.producers = json.loads(raw.decode("utf-8"))
        if (self.producers.get("kind") != "native_encounter_producer_bindings"
                or self.producers.get("library", {}).get("sha256") != LIBRARY_SHA256):
            raise EncounterModelError("Unexpected native producer evidence")
        self.provenance = {"file": path.relative_to(self.catalog.repo).as_posix(),
                           "sha256": hashlib.sha256(raw).hexdigest()}
        self.nodes = {(member, xpath): node for member, rows in self.catalog.locations.items()
                      for node, xpath, _ancestors in rows}
        self.encounters = {key: self._compile(value) for key, value in self.catalog.encounters.items()}

    def _source_node(self, source):
        try:
            return self.nodes[(source["member"], source["node_path"])]
        except KeyError:
            raise EncounterModelError("Encounter source node is absent from the frozen catalog") from None

    def _skill_link(self, identifier):
        identifier = str(identifier)
        if identifier == "0":
            return {"skill_id": "0", "status": "native_nonpositive_slot_not_appended"}
        if identifier not in self.catalog.skills:
            return {"skill_id": identifier, "status": "unresolved_skill_id"}
        skill = self.catalog.skill(identifier)
        return {"skill_id": identifier, "status": "linked_uncompiled",
                "prototype": skill["prototype"], "params": deepcopy(skill["params"]),
                "source": deepcopy(skill["source"])}

    def _card(self, node, source, instance_id, producer, role="encounter_participant"):
        raw = dict(node.attrib)
        direct = producer in set(DIRECT_PRODUCERS.values()) | {"BattleReplay::loadPlayerInfo", "BattleSpecialInfo::load"}
        keys = REPLAY_CARD_KEYS if producer == "BattleReplay::loadPlayerInfo" else CARD_KEYS
        consumed = set(keys) if direct else {"id", "level", "star", "ins"}
        if producer == "BattleSpecialInfo::load":
            consumed.add("down")
        issues = []
        fields = {key: _int(raw, key, default=0) for key in (keys if direct else ("id", "level", "star", "ins"))}
        choices = []
        if not direct and "id" not in raw:
            for index, child in enumerate(node.findall("RandomCard")):
                candidate = {key: _int(child.attrib, key, default=0)
                             for key in ("id", "level", "star", "ins", "rate")}
                choices.append({"index": index, "raw": _node(child), "fields": candidate,
                                "template_resolved": str(candidate["id"]) in self.catalog.cards})
            if choices:
                mode = "random_card"
                issues.append("initialization_libc_rand_required")
            else:
                mode = "empty_unresolved"
                issues.append("card_id_missing_without_random_candidates")
        else:
            mode = "fixed"
        inscription_choices = []
        if not direct and "id" in raw:
            for index, child in enumerate(node.findall("Inscription")):
                inscription_choices.append({"index": index, "raw": _node(child),
                    "fields": {key: _int(child.attrib, key, default=0) for key in ("id", "rate")}})
            if inscription_choices:
                mode = "random_inscription"
                issues.append("initialization_libc_rand_required")
        unconsumed = sorted(set(raw) - consumed)
        if unconsumed:
            issues.append("attributes_not_consumed_by_this_native_producer")
        if not direct:
            issues.append("cardlevelinfo_to_runtime_card_producer_unresolved")
        identifier = str(fields["id"]) if "id" in raw else None
        if identifier is not None and identifier not in self.catalog.cards:
            issues.append("unknown_global_card_id")
        if direct and (identifier is None or fields["id"] <= 0):
            issues.append("positive_card_id_required")
        native_args = dict(zip(ARG_NAMES, (fields[key] for key in keys))) if direct else None
        if native_args and any(value < 0 for value in native_args.values()):
            issues.append("negative_makeinfo_field")
        recognized_children = {"RandomCard", "Inscription"} if not direct else set()
        unknown_children = [child.tag for child in node if child.tag not in recognized_children]
        if unknown_children:
            issues.append("unconsumed_card_child_nodes")
        links = {}
        for field, key in (("inscription", keys[3]), ("rune", "rune")):
            if key in fields:
                links[field] = self._skill_link(fields[key])
                if links[field]["status"] == "unresolved_skill_id":
                    issues.append("unresolved_" + field + "_skill_id")
        if native_args and native_args["skin"] > 0 and str(native_args["skin"]) not in self.catalog.skins:
            issues.append("unresolved_skin_id")
        return {"instance_id": instance_id, "role": role, "template_id": identifier,
            "template_source": deepcopy(self.catalog.cards[identifier]["source"]) if identifier in self.catalog.cards else None,
            "raw": _node(node), "raw_overrides": raw, "source": deepcopy(source),
            "producer": producer, "selection_mode": mode, "typed_fields": fields,
            "random_card_candidates": choices, "random_inscription_candidates": inscription_choices,
            "unconsumed_attributes": unconsumed, "unconsumed_children": unknown_children,
            "native_card_args": native_args, "native_card_args_status": "bound" if direct and not issues else "blocked",
            "argument_defaults": {key: {"value": 0, "source": "native_IntAttribute_default_0"}
                                  for key in keys if direct and key not in raw},
            "skill_links": links, "blockers": sorted(set(issues))}

    def _side(self, node, source, producer):
        raw = dict(node.attrib)
        strategy_id = _int(raw, "StrategyID", default=0)
        strategy = {"id": strategy_id, "level": _int(raw, "StrategyLevel", default=0),
                    "ai": _int(raw, "AI", default=0)}
        strategy["source"] = deepcopy(source)
        strategy["status"] = "native_no_strategy" if strategy_id <= 0 else "linked_native_strategy"
        strategy["config"] = deepcopy(self.catalog.strategies.get(str(strategy_id)))
        if strategy_id > 0 and strategy["config"] is None:
            strategy["status"] = "unknown_strategy_id"
        return {"raw_attributes": raw, "source": deepcopy(source), "producer": producer,
                "level": _int(raw, "level", default=0), "wall_hp": _int(raw, "HP", default=0),
                "strategy": strategy, "hp_interpretation": "native_player_hp_argument",
                "zero_hp": _int(raw, "HP", default=0) == 0,
                "defaults": {key: 0 for key in ("level", "HP", "StrategyID", "StrategyLevel", "AI") if key not in raw}}

    def _special(self, node, member, path, encounter_id):
        result = {"raw": _node(node), "xml": ET.tostring(node, encoding="unicode"),
                  "source": {"member": member, "node_path": path},
                  "extra_cards": [], "victory_conditions": [], "dialog_ids": [], "blockers": []}
        indices = Counter()
        for child in node:
            indices[child.tag] += 1
            source = {"member": member, "node_path": f"{path}/{child.tag}[{indices[child.tag]}]"}
            if child.tag == "ExtraCard":
                card = self._card(child, source, f"{encounter_id}/extra/{len(result['extra_cards'])}",
                                  "BattleSpecialInfo::load", role="special_extra_card")
                card["side"] = "player_down" if _bool(child.attrib, "down") else "player_up"
                result["extra_cards"].append(card)
                result["blockers"].extend(card["blockers"])
            elif child.tag == "VictoryCondition":
                result["victory_conditions"].append({"down": _bool(child.attrib, "down"),
                    "type": _int(child.attrib, "type", default=0),
                    "value": _int(child.attrib, "value", default=0), "raw": _node(child), "source": source,
                    "interpretation": "native_VictoryCondition_check_not_reimplemented"})
            elif child.tag == "Dialog":
                result["dialog_ids"].append(_int(child.attrib, "id", default=0))
            else:
                result["blockers"].append("unconsumed_special_info_child:" + child.tag)
        result["blockers"] = sorted(set(result["blockers"]))
        if len(result["dialog_ids"]) > 1:
            result["blockers"].append("multiple_special_info_dialog_nodes")
        return result

    def _compile(self, raw):
        identifier = raw["id"]
        stem = identifier.split(":", 2)[1]
        source = raw["source"]
        node = self._source_node(source)
        replay = stem == "FirstBattle"
        direct = stem in DIRECT_PRODUCERS or replay
        producer = "BattleReplay::loadPlayerInfo" if replay else DIRECT_PRODUCERS.get(stem, "CardLevelInfo::load")
        cards = [self._card(self._source_node(card["source"]), card["source"], card["instance_id"],
                            producer, card["role"]) for card in raw["cards"]]
        if direct and not replay:
            side_source, side_node = source, node
        elif replay:
            side_source = {"member": source["member"], "node_path": source["node_path"] + "/Player2[1]"}
            side_node = self._source_node(side_source)
        else:
            if not raw["context"]:
                raise EncounterModelError("Generic encounter has no native parent context")
            side_source = {"member": source["member"], "node_path": raw["context"][-1]["node_path"]}
            side_node = self._source_node(side_source)
        side = self._side(side_node, side_source,
                          "BattleReplay::loadPlayerInfo" if replay else DIRECT_PRODUCERS.get(stem, GENERIC_PRODUCERS.get(stem)))
        side["binding_status"] = "native_BattlePlayerInfo" if direct else "native_config_structure_runtime_conversion_unresolved"
        special_nodes = []
        for context in raw["context"]:
            parent_source = {"member": source["member"], "node_path": context["node_path"]}
            parent = self._source_node(parent_source)
            for i, special in enumerate(parent.findall("SpecialInfo"), 1):
                special_nodes.append(self._special(special, source["member"],
                    context["node_path"] + f"/SpecialInfo[{i}]", identifier))
        if replay:
            for i, special in enumerate(node.findall("SpecialInfo"), 1):
                special_nodes.append(self._special(special, source["member"], source["node_path"] + f"/SpecialInfo[{i}]", identifier))
        mode_fields = []
        for context in raw["context"]:
            values = {key: _int(context["attributes"], key) for key in ("limitTurn", "baseHP", "bossPos", "effectParam")
                      if key in context["attributes"]}
            if values:
                mode_fields.append({"values": values, "source": {"member": source["member"], "node_path": context["node_path"]},
                                    "status": "native_config_fields_runtime_response_binding_unresolved"})
        blockers = set(issue for card in cards for issue in card["blockers"])
        if not direct:
            blockers.add("config_side_to_BattlePlayerInfo_producer_unresolved")
        if side["wall_hp"] <= 0:
            blockers.add("nonpositive_config_HP_requires_mode_or_response_binding")
        if side["strategy"]["status"] == "unknown_strategy_id":
            blockers.add("unknown_strategy_id")
        if not cards and not any(s["extra_cards"] for s in special_nodes):
            blockers.add("empty_deck_without_extra_cards")
        for special in special_nodes:
            blockers.update(special["blockers"])
        return {"id": identifier, "kind": "enemy_encounter_instance_model", "domain": "code_derived_config_candidate",
            "scope": deepcopy(self.catalog.scope), "resource": stem, "source": deepcopy(source),
            "producer": producer, "raw": deepcopy(raw), "raw_battle_node": _node(node),
            "enemy_side": side, "cards": cards, "special_info": special_nodes,
            "mode_fields": mode_fields, "card_parameter_binding": "direct_native_makeinfo" if direct else "legacy_level_descriptor",
            "blockers": sorted(blockers), "execution_ready": False,
            "limits": ["配置候選並非伺服器戰報或現行生效證明。", "城池HP、魔王卡HP與卡牌基底HP分開。",
                       "模式limitTurn/baseHP/bossPos只保留原生配置欄；未以欄位名稱補runtime參數。"]}

    def encounter(self, identifier, *, initialization_rand=None):
        """Return an isolated instance; optional libc values resolve legacy draws."""
        if identifier not in self.encounters:
            raise EncounterModelError("Unknown encounter identity")
        result = deepcopy(self.encounters[identifier])
        draws = initialization_rand or {}
        valid = {card["instance_id"] for card in result["cards"] if card["selection_mode"].startswith("random_")}
        if set(draws) - valid:
            raise EncounterModelError("Initialization draw is not addressed to a random encounter slot")
        for card in result["cards"]:
            if card["instance_id"] not in draws:
                continue
            mode = card["selection_mode"]
            choices = card["random_card_candidates"] if mode == "random_card" else card["random_inscription_candidates"]
            index = native_weighted_index([v["fields"]["rate"] for v in choices], draws[card["instance_id"]])
            chosen = choices[index]["fields"]
            if mode == "random_card":
                card["typed_fields"] = {key: chosen[key] for key in ("id", "level", "star", "ins")}
                card["template_id"] = str(chosen["id"])
                card["template_source"] = deepcopy(self.catalog.cards.get(str(chosen["id"]), {}).get("source"))
            else:
                card["typed_fields"]["ins"] = chosen["id"]
            card["skill_links"]["inscription"] = self._skill_link(card["typed_fields"]["ins"])
            card["initialization_selection"] = {"index": index, "rand_value": draws[card["instance_id"]],
                "algorithm": "libc_rand_mod_sum_le_cumulative", "status": "explicit_draw_not_observed_live"}
            card["blockers"].remove("initialization_libc_rand_required")
        # Other paths still block even after a candidate is selected.
        if valid and all("initialization_libc_rand_required" not in c["blockers"] for c in result["cards"]):
            result["blockers"] = [b for b in result["blockers"] if b != "initialization_libc_rand_required"]
        return result

    def parameterize_slot(self, encounter_id, slot_index):
        """Connect a *bound* six-field instance to the all-card template model."""
        card = self.encounter(encounter_id)["cards"][slot_index]
        if card["blockers"] or card["native_card_args"] is None:
            raise EncounterModelError("Slot conversion is blocked: " + ", ".join(card["blockers"]))
        args = card["native_card_args"]
        template = self.catalog.parameterize_card(str(args["card_id"]), level=args["level"], star=args["stars"],
            skin_id=str(args["skin"]) if args["skin"] else None,
            blessing_skill_ids=[str(args[key]) for key in ("inscription", "rune") if args[key] > 0])
        return {"instance_id": card["instance_id"], "role": card["role"], "template": template,
                "native_card_args": deepcopy(args), "encounter_source": deepcopy(card["source"]),
                "native_producer_evidence": deepcopy(self.provenance)}

    def instantiate_cards(self, native_backend, encounter_id):
        """Create local native Card objects only after checking the entire deck.

        No battle, resources or account operations occur here.  Six-field input
        conversion uses the existing backend's historical blessing1/2 aliases.
        """
        self._check_backend(native_backend)
        cards = self.encounter(encounter_id)["cards"]
        if any(card["blockers"] or card["native_card_args"] is None for card in cards):
            raise EncounterModelError("Encounter contains an unbound card; no native objects were created")
        result = []
        for card in cards:
            args = card["native_card_args"]
            result.append(native_backend.create_card(args["card_id"], args["level"], args["stars"],
                blessing1=args["inscription"], blessing2=args["rune"], skin=args["skin"]))
        return result

    def _check_backend(self, native_backend):
        provider = getattr(native_backend, "provider", None)
        if getattr(provider, "manifest_sha256", None) != self.catalog.provenance["manifest_sha256"]:
            raise EncounterModelError("Native backend and encounter model use different/unidentified config manifests")

    def instantiate_extra_cards(self, native_backend, encounter_id):
        """Create standalone ExtraCard objects, preserving per-side order.

        start_native uses the original SpecialInfo source instead; callers must
        not pass these objects again with that same source reference.
        """
        self._check_backend(native_backend)
        specials = self.encounter(encounter_id)["special_info"]
        descriptors = [card for special in specials for card in special["extra_cards"]]
        if any(card["blockers"] or card["native_card_args"] is None for card in descriptors):
            raise EncounterModelError("SpecialInfo contains an unbound extra card")
        if any(sum(card["side"] == side for card in descriptors) > 5 for side in ("player_down", "player_up")):
            raise EncounterModelError("Native extra-card field capacity is five per side")
        sides = ([], [])
        for card in descriptors:
            args = card["native_card_args"]
            sides[0 if card["side"] == "player_down" else 1].append(native_backend.create_card(
                args["card_id"], args["level"], args["stars"],
                blessing1=args["inscription"], blessing2=args["rune"], skin=args["skin"]))
        return sides

    def _adapter_blockers(self, encounter):
        blockers = set(encounter["blockers"])
        if encounter["mode_fields"]:
            blockers.add("mode_runtime_override_binding_required")
        specials = encounter["special_info"]
        if len(specials) > 1:
            blockers.add("multiple_special_info_sections_no_native_merge")
        extras = [card for special in specials for card in special["extra_cards"]]
        if not encounter["cards"] and not any(card["side"] == "player_up" for card in extras):
            blockers.add("native_enemy_primary_or_extra_cards_required")
        if any(sum(card["side"] == side for card in extras) > 5 for side in ("player_down", "player_up")):
            blockers.add("native_extra_card_capacity_exceeded")
        return sorted(blockers)

    def start_native(self, native_backend, encounter_id, *, player_cards, player_hp,
                     player_strategy, max_turns, tape, input_source):
        """Start a fully bound local encounter in the existing native backend.

        Player Card objects, HP, strategy (including explicit None), tape and
        max_turns must be supplied; source attribution is mandatory. Boss/mode
        overrides, legacy producers and multiple SpecialInfo sections cannot sneak
        through this adapter. No account, network or game resources are used.
        """
        self._check_backend(native_backend)
        encounter = self.encounter(encounter_id)
        blockers = self._adapter_blockers(encounter)
        if not isinstance(input_source, dict) or not input_source:
            blockers.append("explicit_input_source_required")
        if type(player_hp) is not int or not 1 <= player_hp < 1 << 31:
            blockers.append("explicit_positive_player_hp_required")
        if type(max_turns) is not int or not 1 <= max_turns <= 180:
            blockers.append("explicit_native_max_turns_required")
        if not isinstance(tape, (bytes, bytearray)) or not tape or any(value > 127 for value in tape):
            blockers.append("explicit_native_battle_tape_required")
        extras = [card for special in encounter["special_info"] for card in special["extra_cards"]]
        if not isinstance(player_cards, (list, tuple)) or (not player_cards and not any(c["side"] == "player_down" for c in extras)):
            blockers.append("explicit_native_player_cards_required")
        if player_strategy is not None and (not isinstance(player_strategy, dict)
                or set(player_strategy) != {"id", "level", "round_gate"}):
            blockers.append("explicit_native_player_strategy_required")
        if blockers:
            raise EncounterModelError("Native encounter start blocked: " + ", ".join(sorted(set(blockers))))
        strategy = encounter["enemy_side"]["strategy"]
        enemy_strategy = {"id": strategy["id"], "level": strategy["level"], "round_gate": strategy["ai"]} if strategy["id"] > 0 else None
        enemy_cards = self.instantiate_cards(native_backend, encounter_id)
        # The original loader constructs/places extras and victory rules once.
        # Do not also create or supply those same extras through extra_cards.
        specials = encounter["special_info"]
        special_source = deepcopy(specials[0]["source"]) if specials else None
        result = native_backend.initialize_battle(player_cards, enemy_cards, tape=tape,
            max_turns=max_turns, wall_hp=(player_hp, encounter["enemy_side"]["wall_hp"]),
            strategies=(player_strategy, enemy_strategy), special_info=special_source)
        return {"kind": "native_encounter_start", "encounter_id": encounter_id,
                "scope": deepcopy(self.catalog.scope), "input_source": deepcopy(input_source),
                "enemy_source": deepcopy(encounter["source"]),
                "native_producer_evidence": deepcopy(self.provenance), "native_initialization": result}

    def native_spec(self, encounter_id):
        """Complete adapter contract without silently supplying absent inputs."""
        encounter = self.encounter(encounter_id)
        specials = encounter["special_info"]
        requirements = ["explicit_player_side_with_provenance", "explicit_max_turns_with_provenance",
                        "explicit_battle_random_tape"]
        if encounter["mode_fields"]:
            requirements.append("mode_fields_to_boss_runtime_override_binding")
        extensions, native_features = [], []
        if encounter["enemy_side"]["strategy"]["id"] > 0:
            native_features.append("side_strategy_initStrategy_id_level_AI")
        if specials:
            native_features.append("native_BattleSpecialInfo_source_parse_and_victory_check")
        if len(specials) > 1:
            extensions.append("multiple_SpecialInfo_merge_undefined")
        extra_cards = [card for special in specials for card in special["extra_cards"]]
        if encounter["resource"] == "ExpeditionInfo":
            requirements.append("expedition_carryover_state_and_initPlayersExpedition")
        return {"kind": "native_encounter_adapter_spec", "encounter_id": encounter_id,
            "scope": deepcopy(self.catalog.scope), "provenance": deepcopy(self.provenance),
            "enemy_side": deepcopy(encounter["enemy_side"]),
            "cards": [{key: deepcopy(card[key]) for key in ("instance_id", "role", "source", "native_card_args", "blockers")}
                      for card in encounter["cards"]],
            "special_info": deepcopy(specials), "mode_fields": deepcopy(encounter["mode_fields"]),
            "special_info_source": deepcopy(specials[0]["source"]) if len(specials) == 1 else None,
            "special_info_source_status": "unique_native_source" if len(specials) == 1 else ("absent" if not specials else "blocked_multiple_sections"),
            "extra_cards": {side: [deepcopy(card["native_card_args"]) for card in extra_cards if card["side"] == side]
                            for side in ("player_down", "player_up")},
            "requirements": requirements, "adapter_extensions": sorted(set(extensions)),
            "native_features": sorted(set(native_features)),
            "blockers": deepcopy(encounter["blockers"]),
            "adapter_blockers": self._adapter_blockers(encounter),
            "native_startable_with_explicit_inputs": not self._adapter_blockers(encounter),
            "card_inputs_ready": all(not card["blockers"] and card["native_card_args"] is not None for card in encounter["cards"]),
            "execution_ready": False}

    def parameter_graph(self):
        """IDs to exact skill configurations, without interpreting effects."""
        result = {"kind": "card_argument_parameter_graph", "scope": deepcopy(self.catalog.scope),
                  "inscriptions": {}, "runes": {}, "skins": {}, "strategies": {}}
        for table_name, records in (("inscriptions", self.catalog.inscriptions), ("runes", self.catalog.runes)):
            for identifier, row in records.items():
                result[table_name][identifier] = {"raw": deepcopy(row), "skill": self._skill_link(identifier),
                    "binding": "positive_native_slot_id_appended_as_SkillID_by_Card_getSkills",
                    "effect_semantics": "uncompiled"}
        for identifier, row in self.catalog.skins.items():
            ids = [child["attributes"]["ID"] for child in row["children"] if child["tag"] == "Skill"]
            result["skins"][identifier] = {"raw": deepcopy(row), "card_id": row["attributes"].get("cardid"),
                "skills": [self._skill_link(skill) for skill in ids],
                "binding": "native_Card_getSkills_skin_replaces_base_then_appends_positive_slots",
                "stat_fields": {key: row["attributes"].get(key) for key in ("attack", "hp")},
                "stat_interpretation": "not_derived_here"}
        for identifier, row in self.catalog.strategies.items():
            skill = row["attributes"].get("SkillID", "")
            result["strategies"][identifier] = {"raw": deepcopy(row),
                "explicit_skill_reference": self._skill_link(skill) if skill else None,
                "native_factory_prototype": row["attributes"].get("Prototype"),
                "binding": "native_initStrategy_ID_level_AI_to_createPrototypeStrategy_ID_level",
                "blank_SkillID_semantics": "not_a_noop_native_strategy_has_separate_factory"}
        return result

    def coverage(self):
        counts, attrs, shapes, blockers = Counter(), Counter(), Counter(), Counter()
        battle_attrs, context_attrs, context_tags = Counter(), Counter(), Counter()
        no_fixed_id_slots = []
        by_resource = defaultdict(Counter)
        ids_by_blocker = defaultdict(list)
        adapter_blockers = Counter()
        for identifier, encounter in self.encounters.items():
            resource = encounter["resource"]
            by_resource[resource]["encounters"] += 1
            by_resource[resource]["slots"] += len(encounter["cards"])
            runtime_gaps = self._adapter_blockers(encounter)
            adapter_blockers.update(runtime_gaps)
            if not runtime_gaps:
                counts["native_startable_encounters_with_explicit_inputs"] += 1
                by_resource[resource]["native_startable_with_explicit_inputs"] += 1
                if any(s["victory_conditions"] for s in encounter["special_info"]):
                    counts["native_startable_victory_encounters_with_explicit_inputs"] += 1
            battle_attrs.update(encounter["raw"]["battle_attributes"].keys())
            for context in encounter["raw"]["context"]:
                context_attrs.update(context["attributes"].keys())
                context_tags[context["tag"]] += 1
            for blocker in encounter["blockers"]:
                blockers[blocker] += 1
                ids_by_blocker[blocker].append(identifier)
            for card in encounter["cards"]:
                counts["slots"] += 1
                attrs.update(card["raw_overrides"].keys())
                shapes[",".join(sorted(card["raw_overrides"])) or "<no_attributes>"] += 1
                counts[card["selection_mode"] + "_slots"] += 1
                counts["native_bound_slots" if not card["blockers"] and card["native_card_args"] else "blocked_slots"] += 1
                counts["random_card_candidates"] += len(card["random_card_candidates"])
                if card["template_id"] is None:
                    no_fixed_id_slots.append(card["instance_id"])
                if "rune" in card["unconsumed_attributes"]:
                    counts["rune_attributes_not_consumed_by_legacy_parser"] += 1
            for special in encounter["special_info"]:
                counts["special_info_nodes"] += 1
                counts["extra_card_instances"] += len(special["extra_cards"])
                counts["native_bound_extra_card_instances"] += sum(not card["blockers"] for card in special["extra_cards"])
                counts["victory_conditions"] += len(special["victory_conditions"])
                if len(encounter["special_info"]) == 1 and not special["blockers"]:
                    counts["native_source_bound_victory_conditions"] += len(special["victory_conditions"])
                counts["dialog_nodes"] += len(special["dialog_ids"])
            counts["native_direct_encounters" if encounter["card_parameter_binding"] == "direct_native_makeinfo" else "legacy_descriptor_encounters"] += 1
            if not encounter["cards"]:
                counts["empty_primary_decks"] += 1
            if encounter["enemy_side"]["wall_hp"] == 0:
                counts["zero_HP_encounters"] += 1
        counts["encounters"] = len(self.encounters)
        counts.setdefault("native_startable_victory_encounters_with_explicit_inputs", 0)
        graph = self.parameter_graph()
        return {"schema_version": "1.0", "kind": "encounter_model_coverage", "acquired_at": "2026-10-31",
            "scope": deepcopy(self.catalog.scope), "source": deepcopy(self.catalog.provenance),
            "native_producer_evidence": deepcopy(self.provenance),
            "counts": dict(sorted(counts.items())), "slot_override_field_counts": dict(sorted(attrs.items())),
            "battle_override_field_counts": dict(sorted(battle_attrs.items())),
            "context_override_field_counts": dict(sorted(context_attrs.items())),
            "context_tags": dict(sorted(context_tags.items())),
            "slots_without_fixed_card_id": no_fixed_id_slots,
            "slot_override_shapes": dict(sorted(shapes.items())),
            "by_resource": {key: dict(value) for key, value in sorted(by_resource.items())},
            "blocker_encounter_counts": dict(sorted(blockers.items())),
            "adapter_blocker_encounter_counts": dict(sorted(adapter_blockers.items())),
            "encounter_ids_by_blocker": dict(sorted(ids_by_blocker.items())),
            "parameter_graph_counts": {key: len(graph[key]) for key in ("inscriptions", "runes", "skins", "strategies")},
            "rebuild": "PYTHONPATH=src python -m sanguo.encounter_model coverage --output models/encounter-coverage-runtime-20261031.json",
            "coverage_policy": {"raw_preserved": True, "global_cards_mutated": False,
                "empty_attribute_slots_are_empty_cards": False, "native_direct_inputs_are_live_server_verified": False,
                "full_encounters_executable": False, "unresolved_fields_defaulted": False},
            "adapter_contract": {"card": list(ARG_NAMES), "side": ["wall_hp", "strategy.id", "strategy.level", "strategy.ai"],
                "special_info": "唯一{member,node_path}交原生BattleSpecialInfo::load及setCardBattleSpecialInfo；勝利條件由原生判定，不另重複傳ExtraCard。",
                "boss_overrides": "原生initPlayers三int：position、nonnegative_gate、HP；XML/server到後兩欄未閉合。",
                "required_inputs": ["有來源的玩家方參數", "已閉合的回合限制", "明示battle tape", "模式狀態／原始response覆寫"]},
            "limits": ["runtime cache是候選overlay，未證實實際搜尋路徑或伺服器等價。",
                "一般關卡已綁原生CardLevelInfo結構，最終runtime Card producer未找到，保持blocked。",
                "212個無Card屬性節點是RandomCard池，逐列保存；不虛構模板。",
                "RandomCard使用libc rand，與BattleRandom tape分開；選定後仍不解除未知producer。",
                "449條勝利條件可傳原生source-ref；其所屬關卡均為legacy producer，仍未因此解除整場初始化阻擋。",
                "銘文／符文ID連到SkillID與原參數不代表技能效果已編譯。"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="關卡敵方實例、原生參數與覆蓋底帳")
    parser.add_argument("--manifest", default=str(RUNTIME_MANIFEST))
    sub = parser.add_subparsers(dest="command", required=True)
    coverage = sub.add_parser("coverage")
    coverage.add_argument("--output", type=Path, default=RUNTIME_COVERAGE)
    encounter = sub.add_parser("encounter")
    encounter.add_argument("id")
    spec = sub.add_parser("native-spec")
    spec.add_argument("id")
    sub.add_parser("parameter-graph")
    args = parser.parse_args(argv)
    model = EncounterModel(GameCatalog(args.manifest))
    if args.command == "coverage":
        result = model.coverage()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        print(json.dumps(result["counts"], ensure_ascii=False))
    else:
        result = model.encounter(args.id) if args.command == "encounter" else (
            model.native_spec(args.id) if args.command == "native-spec" else model.parameter_graph())
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
