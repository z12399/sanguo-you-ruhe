"""Execute, compare and search explicit game hypotheses.

Ranking here is conditional on the supplied executable model. It is not a
calibration claim, and failed/unsupported runs never become losses or zeros.
"""

from collections import Counter
from copy import deepcopy
import hashlib
import json
from math import comb, isfinite, sqrt
import random
from statistics import mean, stdev
from typing import Callable


OBJECTIVES = ("damage", "boss_damage", "wall_damage", "kills", "battle_rounds", "remaining_wall_hp")
OBJECTIVE_DEFINITIONS = {
    "damage": "模型側別總damage，包含隨從；不是魔王本體輸出或已核對的UI積分。",
    "boss_damage": "模型對role=boss本體實際扣除的HP總量；排除隨從與城牆，尚未校準為遊戲計分。",
    "wall_damage": "模型側別wall_damage統計；是否對應實際計分仍待校準。",
    "kills": "模型kill事件計數；不是已核對的遊戲積分。",
    "battle_rounds": "模型終止時回合數；回合較長本身不代表勝利或較佳策略。",
    "remaining_wall_hp": "指定側別的模型結束城牆HP。",
}
SIDES = ("player", "enemy")


def merge_overrides(base: dict, update: dict) -> dict:
    """Recursively merge objects, replacing lists and scalar values in full."""
    if not isinstance(base, dict) or not isinstance(update, dict):
        raise ValueError("overrides 必須是 JSON 物件。")
    result = deepcopy(base)
    for key, value in update.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_overrides(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def _simulate(scenario, **kwargs):
    from .battle_model import simulate
    return simulate(scenario, **kwargs)


def _identifier(value) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def run_model(scenario: dict, *, seed=0, overrides=None, trace=True, simulator=None) -> dict:
    if not isinstance(scenario, dict) or scenario.get("domain") != "hypothesis":
        raise ValueError("可執行研究模型必須明確標記 domain=hypothesis。")
    if type(seed) is not int:
        raise ValueError("seed 必須是整數。")
    if overrides is not None and not isinstance(overrides, dict):
        raise ValueError("overrides 必須是 JSON 物件。")
    result = (simulator or _simulate)(deepcopy(scenario), seed=seed,
                                    overrides=deepcopy(overrides), trace=trace)
    if not isinstance(result, dict) or result.get("domain") != "hypothesis":
        raise ValueError("模型執行器必須回傳 hypothesis 結果。")
    result = deepcopy(result)
    result.setdefault("scenario_id", scenario.get("id"))
    result.setdefault("scope", deepcopy(scenario.get("scope")))
    result["scenario_sha256"] = _identifier(scenario)
    result["overrides_sha256"] = _identifier(overrides or {})
    result.setdefault("seed", seed)
    effective = merge_overrides(scenario, overrides or {})
    resolutions = deepcopy(effective.get("semantic_resolutions", {}))
    result["semantic_resolutions"] = resolutions
    result["inactive_ablation_ids"] = sorted(key for key, value in resolutions.items()
                                             if value.get("mode") == "inactive_ablation")
    result["unresolved_semantic_ids"] = [row["id"] for row in effective.get("unresolved_semantics", [])]
    result["game_validated"] = False
    return result


def _unique_decks(pool, size):
    counts = Counter(pool)
    keys = sorted(counts)
    deck = []

    def visit():
        if len(deck) == size:
            yield list(deck)
            return
        for key in keys:
            if counts[key]:
                counts[key] -= 1
                deck.append(key)
                yield from visit()
                deck.pop()
                counts[key] += 1
    yield from visit()


def _candidate_decks(pool, size, baseline):
    eligible = len(baseline) == size and not (Counter(baseline) - Counter(pool))
    if eligible:
        yield list(baseline)
    for deck in _unique_decks(pool, size):
        if not eligible or deck != baseline:
            yield deck


def _space_size(pool, size):
    """Count distinct ordered selections from a multiset without enumerating."""
    counts = Counter(pool)
    ways = [1] + [0] * size
    for copies in counts.values():
        next_ways = [0] * (size + 1)
        for used, previous in enumerate(ways):
            for take in range(min(copies, size - used) + 1):
                next_ways[used + take] += previous * comb(used + take, take)
        ways = next_ways
    return ways[size]


def _unrank_deck(index, pool, size):
    counts, result = Counter(pool), []
    keys = sorted(counts)
    for position in range(size):
        for key in keys:
            if not counts[key]:
                continue
            counts[key] -= 1
            remaining = list(counts.elements())
            ways = _space_size(remaining, size - position - 1)
            if index < ways:
                result.append(key)
                break
            index -= ways
            counts[key] += 1
        else:
            raise ValueError("組合索引超出搜尋空間。")
    return result


def _sampled_decks(pool, size, baseline, count, seed, total):
    """Sample distinct permutation indices; each unique deck has equal chance."""
    rng = random.Random(seed)
    seen_indices, seen_decks = set(), set()
    eligible = len(baseline) == size and not (Counter(baseline) - Counter(pool))
    if eligible:
        seen_decks.add(tuple(baseline))
        yield list(baseline)
    if count >= total:
        # Sampling is only needed when a partial space is requested.
        yield from (deck for deck in _unique_decks(pool, size) if tuple(deck) not in seen_decks)
        return
    while len(seen_decks) < count:
        index = rng.randrange(total)
        if index in seen_indices:
            continue
        seen_indices.add(index)
        deck = _unrank_deck(index, pool, size)
        if tuple(deck) not in seen_decks:
            seen_decks.add(tuple(deck))
            yield deck


def _number(value):
    if type(value) not in (int, float):
        raise ValueError("模型目標數值必須是有限數字。")
    try:
        finite = isfinite(value)
    except OverflowError as exc:
        raise ValueError("模型目標數值超出統計範圍。") from exc
    if not finite:
        raise ValueError("模型目標數值必須是有限數字。")
    return value


def _objective(result, objective, side):
    if objective in ("damage", "boss_damage", "wall_damage", "kills"):
        return _number(result["metrics"]["sides"][side][objective])
    if objective == "battle_rounds":
        return _number(result["outcome"]["rounds"])
    return _number(result["outcome"]["wall_hp"][side])


def _summary(values):
    return {"samples": len(values), "mean": mean(values) if values else None,
            "minimum": min(values) if values else None,
            "maximum": max(values) if values else None,
            "sample_standard_deviation": stdev(values) if len(values) >= 2 else None}


def search_model(scenario: dict, *, side="player", pool=None, deck_size=None,
                 seeds=(0, 1, 2, 3, 4), budget=100, objective="damage",
                 variants=None, top_k=10, candidate_strategy="auto", candidate_seed=0,
                 base_overrides=None, simulator: Callable | None = None) -> dict:
    """Enumerate legal multiset selections/orders under an explicit run budget.

    A candidate is ranked only after every seed and assumption variant finishes
    without unsupported effects. Shared seeds are a variance-control attempt;
    divergent branches can consume different random draws.
    """
    if not isinstance(scenario, dict) or scenario.get("domain") != "hypothesis":
        raise ValueError("搜尋必須提供 domain=hypothesis 的模型。")
    original_scenario = scenario
    if base_overrides is not None:
        scenario = merge_overrides(scenario, base_overrides)
        if scenario.get("domain") != "hypothesis":
            raise ValueError("overrides不能把模型改成已驗證domain。")
    if side not in SIDES or objective not in OBJECTIVES:
        raise ValueError("搜尋 side 或 objective 無效。")
    seeds = list(seeds)
    if not seeds or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError("seeds 必須是非空、互異的整數清單。")
    if type(budget) is not int or not 1 <= budget <= 100_000:
        raise ValueError("budget 必須介於1與100000次執行。")
    if type(top_k) is not int or top_k <= 0:
        raise ValueError("top_k 必須是正整數。")
    if candidate_strategy not in ("auto", "enumerate", "sample") or type(candidate_seed) is not int:
        raise ValueError("candidate_strategy須為auto/enumerate/sample，candidate_seed須為整數。")
    baseline = list(scenario["sides"][side]["deck"])
    pool = list(baseline if pool is None else pool)
    if not pool or any(not isinstance(item, str) or item not in scenario["cards"] for item in pool):
        raise ValueError("pool 必須包含模型中存在的卡牌ID；重複ID代表可用副本數。")
    size = len(baseline) if deck_size is None else deck_size
    if type(size) is not int or not 1 <= size <= len(pool):
        raise ValueError("deck_size 必須介於1與pool副本總數。")
    variants = deepcopy(variants if variants is not None else [{"id": "declared-model", "overrides": {}}])
    if not isinstance(variants, list) or not variants:
        raise ValueError("variants 必須是非空清單。")
    variant_ids = []
    variant_scenarios = {}
    for variant in variants:
        if (not isinstance(variant, dict) or not isinstance(variant.get("id"), str)
                or not variant["id"] or not isinstance(variant.get("overrides", {}), dict)):
            raise ValueError("每個variant需要非空id與JSON overrides物件。")
        variant_ids.append(variant["id"])
        selected = variant.get("hypothesis_variant")
        if selected is not None:
            if not isinstance(selected, str) or not selected:
                raise ValueError("hypothesis_variant 必須是非空的已宣告分支名稱。")
            from .roster_model import apply_variant
            variant_scenarios[variant["id"]] = apply_variant(scenario, selected)
        else:
            variant_scenarios[variant["id"]] = scenario
    if len(set(variant_ids)) != len(variant_ids):
        raise ValueError("variant id 必須互異。")
    block = len(seeds) * len(variants)
    if budget < block:
        raise ValueError("budget 不足以完整評估一組候選的所有seeds與variants。")
    space_size = _space_size(pool, size)
    capacity = min(space_size, budget // block)
    selection = ("sample" if capacity < space_size else "enumerate") if candidate_strategy == "auto" else candidate_strategy
    candidates = (_sampled_decks(pool, size, baseline, capacity, candidate_seed, space_size)
                  if selection == "sample" else _candidate_decks(pool, size, baseline))
    evaluated, used, exhausted = [], 0, False
    while used + block <= budget:
        try:
            deck = next(candidates)
        except StopIteration:
            exhausted = True
            break
        row = {"id": "deck:" + _identifier(deck)[:12], "deck": deck,
               "variants": {}, "eligible_for_ranking": True}
        for variant in variants:
            samples, failures = [], []
            override = merge_overrides(variant.get("overrides", {}), {"sides": {side: {"deck": deck}}})
            effective_variant = merge_overrides(variant_scenarios[variant["id"]], override)
            for seed in seeds:
                used += 1
                try:
                    result = run_model(variant_scenarios[variant["id"]], seed=seed, overrides=override, trace=False,
                                       simulator=simulator)
                    if result.get("status") != "completed" or result.get("unsupported_effects"):
                        failures.append({"seed": seed, "status": result.get("status"),
                                         "reason": result.get("reason", result.get("outcome", {}).get("reason")),
                                         "unsupported_effects": result.get("unsupported_effects", [])})
                        continue
                    samples.append({"seed": seed, "value": _objective(result, objective, side)})
                except (ValueError, TypeError, KeyError, OverflowError) as exc:
                    failures.append({"seed": seed, "status": "error",
                                     "reason": f"{type(exc).__name__}: {exc}", "unsupported_effects": []})
            variant_row = {**_summary([s["value"] for s in samples]), "samples_by_seed": samples,
                           "scenario_sha256": _identifier(variant_scenarios[variant["id"]]),
                           "effective_scenario_sha256": _identifier(effective_variant),
                           "semantic_resolutions": deepcopy(effective_variant.get("semantic_resolutions", {})),
                           "inactive_ablation_ids": sorted(key for key, value in effective_variant.get("semantic_resolutions", {}).items()
                                                           if value.get("mode") == "inactive_ablation"),
                           "failed_runs": failures, "all_runs_usable": not failures and len(samples) == len(seeds)}
            row["variants"][variant["id"]] = variant_row
            row["eligible_for_ranking"] &= variant_row["all_runs_usable"]
        if row["eligible_for_ranking"]:
            variant_means = [row["variants"][vid]["mean"] for vid in variant_ids]
            row["worst_variant_mean"] = min(variant_means)
            row["mean_across_variants"] = mean(variant_means)
        else:
            row["worst_variant_mean"] = row["mean_across_variants"] = None
        evaluated.append(row)
    exhausted = len(evaluated) == space_size
    reference = evaluated[0]
    for row in evaluated:
        for vid in variant_ids:
            current = row["variants"][vid]
            baseline_samples = reference["variants"][vid]
            if not current["all_runs_usable"] or not baseline_samples["all_runs_usable"]:
                current["paired_difference_from_reference"] = None
                continue
            ref = {s["seed"]: s["value"] for s in baseline_samples["samples_by_seed"]}
            diffs = [s["value"] - ref[s["seed"]] for s in current["samples_by_seed"]]
            current["paired_difference_from_reference"] = {
                "mean": mean(diffs), "standard_error": stdev(diffs) / sqrt(len(diffs)) if len(diffs) >= 2 else None,
                "pairs": len(diffs), "confidence_interval": None}
    eligible = [row for row in evaluated if row["eligible_for_ranking"]]
    ranked = sorted(eligible, key=lambda row: (-row["worst_variant_mean"], -row["mean_across_variants"], row["id"]))
    best_by_variant = {}
    for vid in variant_ids:
        usable = [row for row in evaluated if row["variants"][vid]["all_runs_usable"]]
        if not usable:
            best_by_variant[vid] = []
        else:
            best = max(row["variants"][vid]["mean"] for row in usable)
            best_by_variant[vid] = [row["id"] for row in usable if row["variants"][vid]["mean"] == best]
    best_sets = [set(ids) for ids in best_by_variant.values()]
    shared_best = sorted(set.intersection(*best_sets)) if best_sets else []
    return {
        "domain": "hypothesis", "game_validated": False,
        "status": "completed" if ranked else "no_usable_candidates",
        "scenario_id": scenario.get("id"), "scenario_sha256": _identifier(original_scenario),
        "effective_base_scenario_sha256": _identifier(scenario), "base_overrides": deepcopy(base_overrides or {}),
        "scope": deepcopy(scenario.get("scope")), "side": side, "objective": objective,
        "objective_definition": OBJECTIVE_DEFINITIONS[objective],
        "semantic_resolutions": deepcopy(scenario.get("semantic_resolutions", {})),
        "inactive_ablation_ids": sorted(key for key, value in scenario.get("semantic_resolutions", {}).items()
                                        if value.get("mode") == "inactive_ablation"),
        "unresolved_semantic_ids": [row["id"] for row in scenario.get("unresolved_semantics", [])],
        "pool": pool, "deck_size": size, "seeds": seeds,
        "candidate_selection": {"strategy": selection, "seed": candidate_seed,
                                "distinct_candidate_space_size": space_size,
                                "current_deck_included_first": len(baseline) == size and not bool(Counter(baseline) - Counter(pool))},
        "variants": variants, "scenario_assumptions": deepcopy(scenario.get("assumptions", [])),
        "budget": {"maximum_simulations": budget, "used_simulations": used,
                   "simulations_per_candidate": block, "candidates_evaluated": len(evaluated),
                   "candidate_space_exhausted": exhausted},
        "reference": {"candidate_id": reference["id"], "deck": reference["deck"],
                      "kind": "current_deck_order" if reference["deck"] == baseline else "first_eligible_candidate"},
        "ranking_rule": "maximize worst assumption-variant mean, then mean across variants",
        "ranking_informative": len({(row["worst_variant_mean"], row["mean_across_variants"]) for row in ranked}) > 1,
        "ranked_candidate_count": len(ranked), "ranking": ranked[:top_k],
        "excluded_candidates": [row for row in evaluated if not row["eligible_for_ranking"]],
        "sensitivity": {"best_by_variant": best_by_variant, "shared_best_candidate_ids": shared_best,
                        "has_shared_best": bool(shared_best)},
        "limitations": [
            "排名是此模型與假設下的條件性預測，不是已驗證遊戲推薦或勝率。",
            "相同seed用於成對比較；不同分支仍可能消耗不同亂數，不保證逐次抽樣對齊。",
            "候選必須完成全部seed及variant；失敗、未完成或不支援效果不算0分、敗北或平局。",
            "明示pool僅檢查模板存在與副本數；實際持有、模式禁卡與培養合法性仍須由scenario提供。",
            "限定預算可能只檢查部分組合；未完成的搜尋空間不宣稱全域最佳。"],
    }


def _path(value, path):
    for key in path.split("."):
        if not isinstance(value, dict) or key not in value:
            return False, None
        value = value[key]
    return True, value


def _equal(actual, expected, operator="eq"):
    if operator == "eq":
        return type(actual) == type(expected) and actual == expected or (
            type(actual) in (int, float) and type(expected) in (int, float) and actual == expected)
    if operator not in ("ge", "le"):
        raise ValueError("約束operator只支援eq/ge/le。")
    if type(actual) not in (int, float) or type(expected) not in (int, float):
        return False
    return actual >= expected if operator == "ge" else actual <= expected


def _states_for(result, constraint):
    states = [s for s in result.get("states", []) if s.get("round") == constraint.get("round")]
    if constraint.get("phase") is not None:
        states = [s for s in states if s.get("phase") == constraint["phase"]]
    return states


def compare_constraints(result: dict, constraints: dict, *, native_card_label_projection=False) -> dict:
    """Compare modeled trajectories to explicit measurements, keeping alignment limits."""
    if result.get("domain") != "hypothesis" or not isinstance(constraints, dict):
        raise ValueError("比對需要hypothesis結果與約束物件。")
    records = constraints.get("constraints")
    if not isinstance(records, list):
        raise ValueError("constraints 必須含有constraints清單。")
    if not isinstance(result.get("outcome"), dict) or not isinstance(result.get("states", []), list) or not isinstance(result.get("events", []), list):
        raise ValueError("結果需要outcome物件、states及events清單。")
    if any(scope is not None and not isinstance(scope, dict) for scope in (result.get("scope"), constraints.get("scope"))):
        raise ValueError("scope 必須是物件或null。")
    compared, seen_ids = [], set()
    for index, constraint in enumerate(records):
        if (not isinstance(constraint, dict) or not isinstance(constraint.get("id"), str)
                or not constraint["id"] or constraint["id"] in seen_ids):
            raise ValueError("每條約束必須有互異的非空id。")
        seen_ids.add(constraint["id"])
        kind = constraint.get("kind")
        if constraint.get("operator", "eq") not in ("eq", "ge", "le"):
            raise ValueError("約束operator只支援eq/ge/le。")
        if kind in ("snapshot", "unit", "board") and (type(constraint.get("round")) is not int or constraint["round"] < 0):
            raise ValueError("場面約束必須有非負整數round。")
        if constraint.get("phase") is not None and (not isinstance(constraint["phase"], str) or not constraint["phase"]):
            raise ValueError("phase 必須是非空字串或null。")
        if kind in ("snapshot", "outcome") and (not isinstance(constraint.get("path"), str)
                                                 or not constraint["path"] or "expected" not in constraint):
            raise ValueError("數值約束需要非空path及expected。")
        if kind in ("unit", "board") and constraint.get("side") not in SIDES:
            raise ValueError("場面約束side必須是player或enemy。")
        if kind == "unit" and (not isinstance(constraint.get("selector"), dict) or not constraint["selector"]
                                or not isinstance(constraint.get("fields", {}), dict)):
            raise ValueError("卡牌約束需要非空selector與fields物件。")
        if kind == "board" and (not isinstance(constraint.get("names"), list)
                                 or any(not isinstance(name, str) for name in constraint["names"])):
            raise ValueError("牌面約束names必須是字串清單。")
        if kind == "event" and (not isinstance(constraint.get("fields"), dict) or not constraint["fields"]):
            raise ValueError("事件約束需要非空fields物件。")
        row = {"id": constraint["id"], "kind": kind, "round": constraint.get("round"),
               "source_event_id": constraint.get("source_event_id"),
               "source_time_range": constraint.get("source_time_range"),
               "expected": deepcopy(constraint.get("expected", constraint.get("fields", constraint.get("names")))),
               "alignment": "exact_phase" if constraint.get("phase") is not None else "round_only",
               "status": None, "actual_samples": []}
        if kind == "outcome":
            present, actual = _path(result.get("outcome", {}), constraint["path"])
            row["alignment"] = "modeled_outcome"
            row["actual_samples"] = [actual] if present else []
            row["status"] = ("match" if _equal(actual, constraint["expected"], constraint.get("operator", "eq"))
                             else "mismatch") if present else "unmodelled"
        elif kind in ("snapshot", "unit", "board"):
            states = _states_for(result, constraint)
            matches = []
            selected_units_seen, comparable_units_seen = False, False
            for state in states:
                if kind == "snapshot":
                    present, value = _path(state, constraint["path"])
                    if present:
                        row["actual_samples"].append(value)
                        matches.append(_equal(value, constraint["expected"], constraint.get("operator", "eq")))
                else:
                    side = constraint["side"]
                    units = state.get(side, {}).get("board", [])
                    if kind == "board":
                        names = [unit.get("name") for unit in units]
                        row["actual_samples"].append(names)
                        need = Counter(constraint["names"])
                        matches.append(Counter(names) == need if constraint.get("exact", False)
                                       else not (need - Counter(names)))
                    else:
                        selector = constraint.get("selector", {})
                        selected = [unit for unit in units if all(_path(unit, key) == (True, value)
                                                                 for key, value in selector.items())]
                        fields = constraint.get("fields", {})
                        model_fields = {key: ("display_" + key if native_card_label_projection and key in ("hp", "attack") else key)
                                        for key in fields}
                        if native_card_label_projection:
                            row["model_value_projection"] = model_fields
                        for unit in selected:
                            sample = {"id": unit.get("id"), **{key: _path(unit, source)[1] for key, source in model_fields.items()}}
                            if native_card_label_projection:
                                sample["internal_values"] = {key: _path(unit, key)[1] for key in fields}
                            row["actual_samples"].append(sample)
                        selected_units_seen |= bool(selected)
                        comparable = [unit for unit in selected if all(_path(unit, source)[0] for source in model_fields.values())]
                        comparable_units_seen |= bool(comparable)
                        matches.append(any(all(_equal(_path(unit, model_fields[key])[1], value)
                                               for key, value in fields.items()) for unit in comparable))
            if any(matches):
                row["status"] = "match"
            elif kind == "unit" and selected_units_seen and not comparable_units_seen:
                row["status"] = "unmodelled"
            elif states:
                row["status"] = "mismatch" if constraint.get("phase") is not None else "different_at_available_samples"
            elif result.get("outcome", {}).get("rounds", -1) < constraint.get("round", 0):
                row["status"] = "prediction_ended_before_observation"
            else:
                row["status"] = "unobserved"
        elif kind == "event":
            matches = []
            fields = constraint.get("fields", {})
            for event in result.get("events", []):
                if constraint.get("round") is not None and event.get("round") != constraint["round"]:
                    continue
                if all(_path(event, key)[0] and _equal(_path(event, key)[1], value) for key, value in fields.items()):
                    matches.append(event)
            row["status"] = "match" if matches else "mismatch"
            row["actual_samples"] = matches
            row["alignment"] = "declared_event_fields"
        else:
            raise ValueError(f"不支援的約束kind：{kind}")
        row["constraint_index"] = index
        compared.append(row)
    differing = [row for row in compared if row["status"] in (
        "mismatch", "different_at_available_samples", "prediction_ended_before_observation")]
    differing.sort(key=lambda row: (row["round"] if row["round"] is not None else float("inf"), row["constraint_index"]))
    counts = dict(Counter(row["status"] for row in compared))
    observed_scope = constraints.get("scope") or {}
    modeled_scope = result.get("scope") or {}
    scope_differences = {key: {"observation": value, "model": modeled_scope[key]}
                         for key, value in observed_scope.items()
                         if value is not None and modeled_scope.get(key) is not None and modeled_scope[key] != value}
    model_usable = result.get("status") == "completed" and not result.get("unsupported_effects")
    return {"domain": "hypothesis", "game_validated": False,
            "scenario_id": result.get("scenario_id"), "constraints_id": constraints.get("id"),
            "observation_id": constraints.get("observation_id"), "model_status": result.get("status"),
            "model_run_usable": model_usable, "scope_differences": scope_differences,
            "native_card_label_projection": bool(native_card_label_projection),
            "status_counts": counts, "constraints": compared,
            "first_observed_constraint_difference": differing[0] if differing else None,
            "all_constraints_matched": bool(compared) and model_usable and not scope_differences
                and all(row["status"] == "match" for row in compared),
            "unmodelled_displays": deepcopy(constraints.get("unmodelled_displays", {})),
            "mapping_assumptions": deepcopy(constraints.get("mapping_assumptions", [])),
            "limitations": ["回合內畫面與round_end樣本可能未對齊；different_at_available_samples不等同機制已被推翻。",
                            "第一個可見約束差異不是未觀測事件中的第一個引擎偏差。",
                            "match只表示此軌跡與指定測量相容，不驗證完整初始狀態、隱藏機制或隨機分布。"]}


def _round(payload):
    value = payload.get("battle_round_display", payload.get("round_number_visible"))
    if type(value) is int:
        return value
    import re
    match = re.fullmatch(r"第\s*(\d+)\s*回合", str(payload.get("round_label", "")))
    return int(match.group(1)) if match else None


def constraints_from_observation(observation: dict, *, hud_as_wall=False) -> dict:
    """Use readable values only; panels, timestamps and score text are not damage."""
    constraints, unmodelled = [], {}
    for event in observation.get("events", []):
        payload = event.get("payload", {})
        round_number = _round(payload)
        if round_number is None:
            continue
        common = {"round": round_number, "phase": None, "source_event_id": event["id"],
                  "source_time_range": event.get("time_range")}
        if hud_as_wall:
            for side, keys in {"player": ("friendly_bottom_heart_value", "friendly_bottom_hud_hp", "friendly_bottom_hud_hp_displayed"),
                               "enemy": ("enemy_top_heart_value", "enemy_top_hud_hp", "enemy_top_hud_hp_still_displayed")}.items():
                value = next((payload[k] for k in keys if type(payload.get(k)) is int), None)
                if value is not None:
                    constraints.append({**common, "id": event["id"] + ":" + side + "-hud-as-wall",
                                        "kind": "snapshot", "path": side + ".wall_hp", "expected": value})
        for side, field in [("player", "friendly_visible_cards_left_to_right"), ("enemy", "enemy_visible_cards_left_to_right")]:
            if payload.get(field):
                constraints.append({**common, "id": event["id"] + ":" + side + "-presence",
                                    "kind": "board", "side": side, "names": payload[field], "exact": False})
        if event.get("event_type") in ("battle_current_enemy_detail_visible", "unclassified_battle_unit_current_presence",
                                       "unit_moves_to_battlefield_visible"):
            side = "player" if payload.get("side") == "friendly" else "enemy"
            name = payload.get("name_text", payload.get("visible_card"))
            fields = {}
            for dst, names in {"attack": ("sword_icon_value", "displayed_sword_value"),
                               "hp": ("heart_icon_value", "displayed_heart_value")}.items():
                value = next((payload[k] for k in names if type(payload.get(k)) is int), None)
                if value is not None:
                    fields[dst] = value
            if name and fields:
                constraints.append({**common, "id": event["id"] + ":viewed-values", "kind": "unit",
                                    "side": side, "selector": {"name": name}, "fields": fields})
        for values in payload.get("card_values_at_76_227_seconds", []):
            constraints.append({**common, "id": event["id"] + ":" + values["name_text"], "kind": "unit",
                                "side": "player", "selector": {"name": values["name_text"]},
                                "fields": {"attack": values["sword_icon_value"], "hp": values["heart_icon_value"]}})
    outcome = observation.get("outcome", {})
    end_round = outcome.get("displayed_result_round", outcome.get("last_observed_round"))
    complete = outcome.get("start_to_result_captured") or outcome.get("settlement_captured")
    if type(end_round) is int:
        constraints.append({"id": observation["id"] + ":outcome-round", "kind": "outcome", "round": end_round,
                            "path": "rounds", "operator": "eq" if complete else "ge", "expected": end_round,
                            "source_event_id": None, "source_time_range": None})
    if hud_as_wall and type(outcome.get("final_observed_friendly_bottom_heart_value")) is int:
        constraints.append({"id": observation["id"] + ":final-hud-as-wall", "kind": "outcome", "round": end_round,
                            "path": "wall_hp.player", "expected": outcome["final_observed_friendly_bottom_heart_value"]})
    for name in ("this_battle_score_left_display", "multiplier_text", "cumulative_score_display", "personal_total_damage_display"):
        if name in outcome:
            unmodelled[name] = outcome[name]
    return {"id": observation["id"] + ":model-constraints", "observation_id": observation["id"],
            "scope": deepcopy(observation.get("scope")), "constraints": constraints,
            "mapping_assumptions": ([{"id": "hud-as-wall", "status": "Inferred",
                                     "description": "暫將友方/敵方HUD分別映射為模型player/enemy.wall_hp；不是既有Verified規則。"}]
                                    if hud_as_wall else []),
            "unmodelled_displays": unmodelled}


def first_trace_divergence(expected: list[dict], actual: list[dict], *,
                           fields=("round", "phase", "type", "actor", "target", "details")) -> dict | None:
    """Find the first declared field difference for aligned executable traces."""
    for index in range(max(len(expected), len(actual))):
        left = expected[index] if index < len(expected) else None
        right = actual[index] if index < len(actual) else None
        if left is None or right is None:
            return {"index": index, "reason": "trace_length", "expected": left, "actual": right}
        differences = {field: {"expected": _path(left, field), "actual": _path(right, field)}
                       for field in fields if _path(left, field) != _path(right, field)}
        if differences:
            return {"index": index, "reason": "field_difference", "fields": differences,
                    "expected_event_id": left.get("id"), "actual_event_id": right.get("id")}
    return None
