"""Pure schema3 composition for two source-bound boss rotations.

No VM is constructed. Source IO/binding validation remains the caller's job;
all executable uncertainty must be an explicit attributed scenario input.
Historical scenario.compose (v1/v2) is not changed or impersonated.
"""
from copy import deepcopy
from hashlib import sha256

from .scenario import (
    ATTRIBUTION_GROUPS, KINDS, need, exact, integer, pin, card, bp,
    canonical, scoring,
)
from sanguo.native_boss import parse_boss_initialization, NativeOracleError

REQUEST_KIND = "conditional_BossRotation_native_request_v1"
ENEMY_SOURCE = {
    "file": "models/boss-rotation-enemy-inputs-20261101-v1.json",
    "bytes": 87989,
    "sha256": "67d3e4d5bb915483b4dfb4bb1b6c6c28c73008814fd0420245f90f10d39be9d8",
}
TARGETS = {
    ("GuildBossLevelInfo", 1100): (
        "guild_boss_start", "guild_boss_response", 8, 585,
    ),
    ("SpecialBossLevelInfo", 1015): (
        "boss_start", "special_boss_response", 7, 592,
    ),
}
TOP = {
    "schema_version", "kind", "scenario_id", "resource", "config_id",
    "enemy_index_source", "lineup", "enemy_card14", "down_bp", "up_bp",
    "response_fields", "expected_primary_card_id", "max_native_turns",
    "random_tape", "replay_time", "weekday_year_day", "excluded_fields",
    "specialinfo", "turnofstrategy", "control", "constraints", "scoring",
    "budgets", "attribution", "initialization_route", "response_producer",
    "mode_context",
}


def compose_rotation(scenario, roster, enemy_index, costs, source_refs):
    """Resolve full338 owned instances and explicit Guild1100/Special1015 inputs."""
    exact(scenario, TOP, "rotation_schema3")
    need(type(scenario["schema_version"]) is int and scenario["schema_version"] == 3,
         "rotation_schema_version3")
    need(scenario["kind"] == "conditional_boss_offline_scenario", "rotation_scenario_kind")
    # Same strict scenario-id domain as the historical composer.
    import re
    need(type(scenario["scenario_id"]) is str and
         re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", scenario["scenario_id"]) is not None,
         "bounded_scenario_id")
    integer(scenario["config_id"], "config_id", 1)
    need(type(scenario["resource"]) is str, "rotation_resource")
    target_key = (scenario["resource"], scenario["config_id"])
    need(target_key in TARGETS, "supported_rotation_resource_config_pair")
    route, producer, mode, primary_id = TARGETS[target_key]
    need(scenario["initialization_route"] == route and
         scenario["response_producer"] == producer,
         "source_bound_rotation_route_producer")

    need(type(source_refs) is dict and {"roster", "costs", "enemy_index"} <= set(source_refs),
         "complete_rotation_source_refs")
    for key, value in source_refs.items():
        need(type(key) is str and key, "rotation_source_ref_key")
        pin(value, "rotation_source." + key)
    pin(scenario["enemy_index_source"], "enemy_index_source")
    need(scenario["enemy_index_source"] == source_refs["enemy_index"] == ENEMY_SOURCE,
         "exact_rotation_enemy_source_pin")
    need(type(enemy_index) is dict and type(enemy_index.get("targets")) is list,
         "rotation_enemy_targets")
    selected = [row for row in enemy_index["targets"]
                if type(row) is dict and row.get("namespace") == target_key[0]
                and type(row.get("config_id")) is int and row["config_id"] == target_key[1]]
    need(len(selected) == 1, "one_rotation_source_target")
    selected = selected[0]
    source_cards = selected.get("Card14")
    need(type(source_cards) is list and source_cards, "complete_rotation_source_cards")

    need(type(roster) is dict and type(roster.get("cards")) is list and
         len(roster["cards"]) == 338, "full_actual338_profile_required")
    inventory = {}
    for row in roster["cards"]:
        need(type(row) is dict and type(row.get("instance")) is str and row["instance"],
             "owned_alias_source_row")
        need(row["instance"] not in inventory, "unique_actual338_aliases")
        inventory[row["instance"]] = row
    need(type(costs) is dict, "owned_cost_join_required")
    order = scenario["lineup"]
    need(type(order) is list and 1 <= len(order) <= 338 and
         all(type(alias) is str and alias in inventory for alias in order),
         "owned_instance_lineup_required")
    need(len(set(order)) == len(order), "same_owned_instance_cannot_be_duplicated")
    own, total = [], 0
    for alias in order:
        row = inventory[alias]
        value = row.get("observed_current_Card14")
        card(value, alias)
        need(alias in costs and type(costs[alias]) is dict and
             costs[alias].get("card") == value, "source_cost_full_Card14_join:" + alias)
        total += integer(costs[alias].get("cost"), "cost." + alias, 0)
        opaque = row.get("current_unnamed_u16_at_0x3a")
        need(type(opaque) is dict and type(opaque.get("value")) is int and opaque["value"] == 0,
             "nonzero_or_unknown_owned3a_not_representable:" + alias)
        own.append(deepcopy(value))

    enemy = scenario["enemy_card14"]
    need(type(enemy) is list and len(enemy) == len(source_cards), "complete_enemy_vector_required")
    for index, (value, source_card) in enumerate(zip(enemy, source_cards)):
        card(value, "enemy_slot" + str(index))
        card(source_card, "source_enemy_slot" + str(index))
        need(tuple(value[k] for k in ("id", "level", "stars")) ==
             tuple(source_card[k] for k in ("id", "level", "stars")),
             "enemy_slot_identity_level_star_mismatch:" + str(index))
    for side in ("down", "up"):
        bp(scenario[side + "_bp"], side)

    # Original pure producer validator enforces exact2/3field shape and signed ABI.
    input_source = {
        "kind": "synthetic", "identifiers_anonymized": True,
        "description": "Explicit conditional boss rotation; actual owned Card14 retained; "
                       "tuple/BP/enemy/RNG/clock are attributed inputs, not authenticated server state.",
    }
    need(type(scenario["expected_primary_card_id"]) is int and
         scenario["expected_primary_card_id"] == primary_id,
         "source_bound_rotation_primary_CardID")
    boss = {"producer": producer, "response_fields": deepcopy(scenario["response_fields"]),
            "expected_card_id": primary_id, "input_source": deepcopy(input_source)}
    try:
        prepared = parse_boss_initialization(boss, enemy_count=len(enemy))
    except NativeOracleError as exc:
        raise ValueError("rotation_boss_tuple_invalid:" + str(exc)) from exc
    position = prepared["native_tuple"]["position"]
    # Both selected source descriptors identify slot0; do not move the boss by renaming a request.
    need(position == 0 and enemy[position]["id"] == primary_id,
         "source_primary_slot_and_identity")
    integer(scenario["max_native_turns"], "max_native_turns", 1, 180)
    mode_context = scenario["mode_context"]
    exact(mode_context, {"value", "direct_BattleLogic_argument", "label", "source",
                         "authenticated_current_server_context"}, "rotation_mode_context")
    need(type(mode_context["value"]) is int and mode_context["value"] == mode and
         mode_context["direct_BattleLogic_argument"] is False and
         mode_context["authenticated_current_server_context"] is False and
         type(mode_context["label"]) is str and mode_context["label"].strip(),
         "source_bound_rotation_mode_context")
    pin(mode_context["source"], "rotation_mode_source")
    need(mode_context["source"] in list(source_refs.values()), "unapproved_rotation_mode_source")

    tape = scenario["random_tape"]
    need(type(tape) is list and 1 <= len(tape) <= 262144 and
         all(type(x) is int and 1 <= x <= 100 for x in tape),
         "explicit_battle_tape_1_to100_required")
    exact(scenario["replay_time"], {"year", "month", "day", "hour", "minute", "second"}, "time6")
    for key, value in scenario["replay_time"].items():
        integer(value, "time." + key, -32768, 32767)
    exact(scenario["weekday_year_day"], {"weekday", "year_day"}, "time_unrepresented2")
    need(all(type(x) is int and x == 0 for x in scenario["weekday_year_day"].values()),
         "nonzero_weekday_yday_not_Replay_JSON_representable")
    excluded = scenario["excluded_fields"]
    exact(excluded, {"side_0x60", "card_u16_0x3a", "dialog_id", "random_position"}, "excluded")
    exact(excluded["side_0x60"], {"down", "up"}, "side60")
    exact(excluded["card_u16_0x3a"], {"down", "up"}, "card3a")
    need(all(type(x) is int and x == 0 for x in excluded["side_0x60"].values()),
         "nonzero_BP60_not_representable")
    for side, cards in (("down", own), ("up", enemy)):
        values = excluded["card_u16_0x3a"][side]
        need(type(values) is list and len(values) == len(cards) and
             all(type(x) is int and x == 0 for x in values),
             "explicit_all_zero3a_vector:" + side)
    need(type(excluded["dialog_id"]) is int and excluded["dialog_id"] == 0,
         "nonzero_dialog_not_representable")
    need(type(excluded["random_position"]) is int and excluded["random_position"] == 0,
         "nonzero_RNG_position_not_representable")
    need(scenario["specialinfo"] == {"listextracard": [], "listvictoryconditon": []},
         "rotation_empty_SpecialInfo_only")
    need(type(scenario["turnofstrategy"]) is list and scenario["turnofstrategy"] == [],
         "Auto_empty_commands_only")
    need(scenario["control"] == "Auto-from-original-ctor-start", "explicit_Auto_from_start_required")
    exact(scenario["constraints"], {"cost_cap", "max_lineup_size"}, "constraints")
    for key, value in scenario["constraints"].items():
        if value is not None:
            integer(value, "constraints." + key, 1, 1000000)
    cap, size = (scenario["constraints"][k] for k in ("cost_cap", "max_lineup_size"))
    need(cap is None or total <= cap, "declared_cost_cap_exceeded")
    need(size is None or len(order) <= size, "declared_lineup_size_exceeded")
    scoring(scenario["scoring"])
    need(all(h["bonus_multiplier"] == 1 for h in scenario["scoring"]),
         "rotation_unbonused_100_hypothesis_only")
    budget = scenario["budgets"]
    exact(budget, {"wall_seconds", "microsteps", "events", "checkpoint_replays"}, "budgets")
    for key, maximum in (("wall_seconds", 600), ("microsteps", 20000), ("events", 200000)):
        integer(budget[key], key, 1, maximum)
    integer(budget["checkpoint_replays"], "checkpoint_replays", 1, 1)

    exact(scenario["attribution"], ATTRIBUTION_GROUPS, "rotation_attribution_groups")
    for group, row in scenario["attribution"].items():
        exact(row, {"kind", "note", "source_refs"}, "attribution." + group)
        need(type(row["kind"]) is str and row["kind"] in KINDS and
             type(row["note"]) is str and row["note"].strip(),
             "attribution_kind_note:" + group)
        need(type(row["source_refs"]) is list, "attribution_source_refs:" + group)
        for value in row["source_refs"]:
            pin(value, "attribution." + group)
            need(value in list(source_refs.values()), "unapproved_rotation_attribution_source:" + group)
        need(row["kind"] != "source_derived" or bool(row["source_refs"]),
             "derived_claim_needs_source_pin:" + group)
    # Alternate enemy raw stats/gear remain possible, with an explicit hypothesis.
    need(enemy == source_cards or scenario["attribution"]["enemy_cards"]["kind"] in
         {"scenario_assumption", "user_provided"}, "changed_enemy_Card14_requires_explicit_assumption")

    payload = {
        "playerinfodown": {**deepcopy(scenario["down_bp"]), "card": own},
        "playerinfoup": {**deepcopy(scenario["up_bp"]), "card": deepcopy(enemy)},
        "randinfo": {"vectorrandom": deepcopy(tape)},
        "specialinfo": deepcopy(scenario["specialinfo"]),
        "time": deepcopy(scenario["replay_time"]),
        "turnofstrategy": deepcopy(scenario["turnofstrategy"]),
    }
    return {
        "kind": REQUEST_KIND, "schema_version": 3,
        "scenario_id": scenario["scenario_id"],
        "scenario_sha256": sha256(canonical(scenario)).hexdigest(),
        "resource": target_key[0], "config_id": target_key[1],
        "initialization_route": route, "response_producer": producer,
        "mode_context": deepcopy(mode_context), "source_refs": deepcopy(source_refs),
        "owned_instance_order": deepcopy(order), "cost": total,
        "native_replay_json": payload, "excluded_fields": deepcopy(excluded),
        "input_source": input_source, "boss_initialization": boss,
        "max_native_turns": scenario["max_native_turns"],
        "weekday_year_day": deepcopy(scenario["weekday_year_day"]),
        "control": scenario["control"],
        "control_profile": "arbitrary_owned_Auto_from_start_hypothesis",
        "controls": {"down": [1, 1, 0], "up": [1, 1, 0]},
        "budgets": deepcopy(budget), "maximum_native_ends": 2,
        "attribution": deepcopy(scenario["attribution"]),
        "scoring_assumption": deepcopy(scenario["scoring"]),
        "rotation_score_policy": "unbonused_100_only_rule_unverified",
        "constraints": deepcopy(scenario["constraints"]),
        "enemy_source_descriptors_retained": deepcopy(selected),
        "native_initializer_contract": "Original C1 -> initPlayers(explicit producer tuple) -> "
            "explicit setMaxTurn -> initPlayerInfos(parsed BP) -> Rand -> original start; "
            "Auto constructor controls; no old manual milestone or new Begin dependency.",
        "server_equivalence": None, "server_legality": None,
        "server_score_formula_verified": None, "new_native_runs": 0,
        "runtime_backend_integrated": False,
        "limitations": [
            "Concrete attributed hypotheses are executable inputs, not observed server facts.",
            "This pure composer validates no native effect, terminal, scoring rule or live legality.",
            "SpecialSex/SpecialCard/SpecialForce/effectParam metadata is retained, not converted to country bonus.",
            "Native stage must preserve complete Card14/gear and source-check every parse/initialization readback.",
        ],
    }
