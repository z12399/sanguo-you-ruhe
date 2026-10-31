import contextlib
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sanguo.cli import main
from sanguo.model_analysis import (
    compare_constraints, constraints_from_observation, first_trace_divergence,
    merge_overrides, run_model, search_model,
)


def scenario():
    return {"id": "analysis-fixture", "domain": "hypothesis", "scope": {"mode": "fixture"},
            "assumptions": [{"id": "fixture-order"}], "rules": {},
            "cards": {"a": {"attack": 10}, "b": {"attack": 20}, "c": {"attack": 30}},
            "sides": {"player": {"wall_hp": 100, "deck": ["a", "b"]},
                      "enemy": {"wall_hp": 100, "deck": ["c"]}}}


def fake_simulator(config, *, seed, overrides, trace):
    config = merge_overrides(config, overrides or {})
    deck = config["sides"]["player"]["deck"]
    weights = list(range(len(deck), 0, -1))
    if config["rules"].get("reverse_order_weight"):
        weights.reverse()
    score = sum(config["cards"][card]["attack"] * weight for card, weight in zip(deck, weights)) + seed
    return {"domain": "hypothesis", "status": "completed",
            "outcome": {"rounds": 4, "wall_hp": {"player": 90, "enemy": 40}},
            "metrics": {"sides": {"player": {"damage": score, "boss_damage": 100 - score, "wall_damage": score, "kills": 1}}},
            "unsupported_effects": [], "events": [], "states": []}


class ModelSearchTests(unittest.TestCase):
    def test_boss_objective_excludes_other_damage_and_can_reverse_order_ranking(self):
        total = search_model(scenario(), seeds=[0], budget=2, simulator=fake_simulator)
        boss = search_model(scenario(), seeds=[0], budget=2, objective="boss_damage", simulator=fake_simulator)
        self.assertEqual(total["ranking"][0]["deck"], ["b", "a"])
        self.assertEqual(boss["ranking"][0]["deck"], ["a", "b"])
        self.assertEqual(boss["ranking"][0]["worst_variant_mean"], 60)
        self.assertIn("role=boss", boss["objective_definition"])

    def test_order_ranking_and_paired_seed_difference(self):
        result = search_model(scenario(), seeds=[2, 9], budget=4, simulator=fake_simulator)
        self.assertEqual(result["ranking"][0]["deck"], ["b", "a"])
        self.assertEqual(result["budget"]["used_simulations"], 4)
        self.assertTrue(result["budget"]["candidate_space_exhausted"])
        self.assertFalse(result["game_validated"])
        diff = result["ranking"][0]["variants"]["declared-model"]["paired_difference_from_reference"]
        self.assertEqual(diff, {"mean": 10, "standard_error": 0.0, "pairs": 2, "confidence_interval": None})

    def test_budget_counts_every_seed_and_variant_without_partial_candidate(self):
        variants = [{"id": "left", "overrides": {}}, {"id": "right", "overrides": {"rules": {"reverse_order_weight": True}}}]
        result = search_model(scenario(), seeds=[0, 1], variants=variants, budget=7, simulator=fake_simulator)
        self.assertEqual(result["budget"]["candidates_evaluated"], 1)
        self.assertEqual(result["budget"]["used_simulations"], 4)
        self.assertFalse(result["budget"]["candidate_space_exhausted"])
        with self.assertRaises(ValueError):
            search_model(scenario(), seeds=[0, 1], variants=variants, budget=3, simulator=fake_simulator)

    def test_assumption_sensitivity_exposes_reversed_ranking(self):
        result = search_model(scenario(), seeds=[0], budget=4, simulator=fake_simulator,
                              variants=[{"id": "left", "overrides": {}},
                                        {"id": "right", "overrides": {"rules": {"reverse_order_weight": True}}}])
        self.assertFalse(result["sensitivity"]["has_shared_best"])
        self.assertNotEqual(result["sensitivity"]["best_by_variant"]["left"],
                            result["sensitivity"]["best_by_variant"]["right"])

    def test_named_declared_scenario_variant_changes_simulated_cards(self):
        config = scenario()
        for card in config["cards"].values():
            card["skills"] = []
        config["hypothesis_variants"] = {"strong-a": {"description": "fixture only", "card_overrides": {"a": {"attack": 100}}}}
        result = search_model(config, seeds=[0], budget=4, simulator=fake_simulator,
                              variants=[{"id": "base", "overrides": {}},
                                        {"id": "variant", "hypothesis_variant": "strong-a"}])
        self.assertFalse(result["sensitivity"]["has_shared_best"])
        self.assertNotEqual(result["ranking"][0]["variants"]["base"]["scenario_sha256"],
                            result["ranking"][0]["variants"]["variant"]["scenario_sha256"])

    def test_incomplete_seed_excludes_entire_candidate_not_just_bad_seed(self):
        def incomplete(config, **kwargs):
            result = fake_simulator(config, **kwargs)
            if kwargs["seed"] == 1 and kwargs["overrides"]["sides"]["player"]["deck"][0] == "b":
                result["status"] = "incomplete"
            return result
        result = search_model(scenario(), seeds=[0, 1], budget=4, simulator=incomplete)
        self.assertEqual(result["ranked_candidate_count"], 1)
        self.assertEqual(result["ranking"][0]["deck"], ["a", "b"])
        failed = result["excluded_candidates"][0]["variants"]["declared-model"]
        self.assertFalse(failed["all_runs_usable"])
        self.assertEqual(failed["samples"], 1)
        self.assertEqual(len(failed["failed_runs"]), 1)

    def test_completed_but_unsupported_effects_cannot_be_ranked(self):
        def unsupported(config, **kwargs):
            result = fake_simulator(config, **kwargs)
            result["unsupported_effects"] = ["unimplemented-summon"]
            return result
        result = search_model(scenario(), seeds=[0], budget=2, simulator=unsupported)
        self.assertEqual(result["status"], "no_usable_candidates")
        self.assertEqual(result["ranking"], [])
        self.assertEqual(len(result["excluded_candidates"]), 2)

    def test_multiset_pool_honors_copy_count_without_duplicate_permutations(self):
        config = scenario()
        config["sides"]["player"]["deck"] = ["a", "a", "b"]
        result = search_model(config, seeds=[0], budget=10, simulator=fake_simulator, top_k=10)
        self.assertEqual(result["budget"]["candidates_evaluated"], 3)
        self.assertEqual(len({tuple(row["deck"]) for row in result["ranking"]}), 3)
        self.assertTrue(all(row["deck"].count("a") == 2 for row in result["ranking"]))

    def test_selection_and_order_can_use_explicit_pool(self):
        result = search_model(scenario(), pool=["a", "b", "c"], deck_size=2, seeds=[0], budget=6,
                              simulator=fake_simulator)
        self.assertEqual(result["ranking"][0]["deck"], ["c", "b"])
        self.assertEqual(result["budget"]["candidates_evaluated"], 6)

    def test_limited_budget_samples_whole_space_not_only_lexicographic_prefix(self):
        config = scenario()
        config["cards"] = {str(i): {"attack": i + 1} for i in range(6)}
        config["sides"]["player"]["deck"] = list(config["cards"])
        result = search_model(config, seeds=[0], budget=10, top_k=10, simulator=fake_simulator)
        self.assertEqual(result["candidate_selection"]["distinct_candidate_space_size"], 720)
        self.assertEqual(result["candidate_selection"]["strategy"], "sample")
        self.assertGreaterEqual(len({row["deck"][0] for row in result["ranking"]}), 3)
        replay = search_model(config, seeds=[0], budget=10, top_k=10, simulator=fake_simulator)
        self.assertEqual(result, replay)
        self.assertFalse(result["budget"]["candidate_space_exhausted"])

    def test_bad_budget_seed_variant_and_objective_rejected(self):
        for kwargs in [{"budget": True}, {"seeds": [1, 1]}, {"seeds": [True]},
                       {"objective": "score"}, {"pool": ["not-a-card"]},
                       {"variants": [{"id": "a"}, {"id": "a"}]}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                search_model(scenario(), simulator=fake_simulator, **kwargs)

    def test_input_is_not_mutated_even_by_executor(self):
        config = scenario()
        before = deepcopy(config)
        def mutate(value, **kwargs):
            result = fake_simulator(value, **kwargs)
            value["cards"].clear()
            return result
        run_model(config, simulator=mutate)
        self.assertEqual(config, before)

    def test_explicit_ablation_profile_is_retained_in_run_and_search_output(self):
        profile = {"semantic_resolutions": {"unknown": {"mode": "inactive_ablation", "assumption_id": "test-only"}},
                   "unresolved_semantics": [{"id": "unknown"}]}
        run = run_model(scenario(), overrides=profile, simulator=fake_simulator)
        search = search_model(scenario(), base_overrides=profile, seeds=[0], budget=2, simulator=fake_simulator)
        self.assertEqual(run["inactive_ablation_ids"], ["unknown"])
        self.assertEqual(search["inactive_ablation_ids"], ["unknown"])
        self.assertEqual(search["base_overrides"], profile)
        self.assertEqual(search["ranking"][0]["variants"]["declared-model"]["inactive_ablation_ids"], ["unknown"])
        self.assertNotEqual(search["scenario_sha256"], search["effective_base_scenario_sha256"])


class ConstraintTests(unittest.TestCase):
    def result(self):
        return {"domain": "hypothesis", "status": "completed", "scope": {"mode": "fixture"},
                "outcome": {"rounds": 3, "wall_hp": {"player": 80, "enemy": 0}},
                "unsupported_effects": [], "events": [],
                "states": [{"round": 2, "phase": "entry", "player": {"wall_hp": 100, "board": [
                    {"id": "p1", "name": "甲", "attack": 20, "hp": 90}]}, "enemy": {"board": []}},
                           {"round": 2, "phase": "round_end", "player": {"wall_hp": 80, "board": [
                               {"id": "p1", "name": "甲", "attack": 20, "hp": 60}]}, "enemy": {"board": []}}]}

    def test_round_window_match_and_phase_locked_difference(self):
        constraints = {"constraints": [
            {"id": "during", "kind": "snapshot", "round": 2, "path": "player.wall_hp", "expected": 100},
            {"id": "end", "kind": "snapshot", "round": 2, "phase": "round_end", "path": "player.wall_hp", "expected": 100}]}
        result = compare_constraints(self.result(), constraints)
        self.assertEqual([c["status"] for c in result["constraints"]], ["match", "mismatch"])
        self.assertEqual(result["first_observed_constraint_difference"]["id"], "end")

    def test_unphased_missing_value_is_limited_difference_not_strict_failure(self):
        result = compare_constraints(self.result(), {"constraints": [
            {"id": "window", "kind": "snapshot", "round": 2, "path": "player.wall_hp", "expected": 90}]})
        self.assertEqual(result["constraints"][0]["status"], "different_at_available_samples")

    def test_duplicate_name_presence_requires_two_distinct_board_entries(self):
        result = compare_constraints(self.result(), {"constraints": [
            {"id": "two", "kind": "board", "round": 2, "side": "player", "names": ["甲", "甲"]}]})
        self.assertNotEqual(result["constraints"][0]["status"], "match")

    def test_unit_stats_must_match_on_same_instance_and_same_state(self):
        result = compare_constraints(self.result(), {"constraints": [
            {"id": "unit", "kind": "unit", "round": 2, "side": "player", "selector": {"name": "甲"},
             "fields": {"attack": 20, "hp": 90}}]})
        self.assertTrue(result["all_constraints_matched"])

    def test_card_label_projection_keeps_measured_constraint_and_internal_hp(self):
        result = self.result()
        unit = result["states"][0]["player"]["board"][0]
        unit.update(hp=1000001000, display_hp=1000001024, display_attack=20)
        constraints = {"constraints": [{"id": "label", "kind": "unit", "round": 2, "phase": "entry",
                       "side": "player", "selector": {"name": "甲"}, "fields": {"attack": 20, "hp": 1000001024}}]}
        original = deepcopy(constraints)
        internal = compare_constraints(result, constraints)
        projected = compare_constraints(result, constraints, native_card_label_projection=True)
        self.assertEqual(internal["constraints"][0]["status"], "mismatch")
        self.assertEqual(projected["constraints"][0]["status"], "match")
        self.assertTrue(projected["native_card_label_projection"])
        self.assertEqual(projected["constraints"][0]["actual_samples"][0]["internal_values"]["hp"], 1000001000)
        self.assertEqual(projected["constraints"][0]["expected"]["hp"], 1000001024)
        self.assertEqual(constraints, original)
        self.assertEqual(unit["hp"], 1000001000)

    def test_missing_projected_label_is_unmodelled_without_internal_value_fallback(self):
        constraints = {"constraints": [{"id": "label", "kind": "unit", "round": 2, "phase": "entry",
                       "side": "player", "selector": {"name": "甲"}, "fields": {"hp": 90}}]}
        result = compare_constraints(self.result(), constraints, native_card_label_projection=True)
        self.assertEqual(result["constraints"][0]["status"], "unmodelled")
        self.assertFalse(result["all_constraints_matched"])

    def test_missing_round_after_predicted_termination_is_visible_difference(self):
        result = compare_constraints(self.result(), {"constraints": [
            {"id": "alive-later", "kind": "board", "round": 8, "side": "player", "names": ["甲"]}]})
        self.assertEqual(result["constraints"][0]["status"], "prediction_ended_before_observation")

    def test_failed_model_or_scope_mismatch_cannot_pass_all_constraints(self):
        constraints = {"scope": {"mode": "other"}, "constraints": [
            {"id": "round", "kind": "outcome", "path": "rounds", "expected": 3}]}
        result = compare_constraints(self.result(), constraints)
        self.assertFalse(result["all_constraints_matched"])
        self.assertIn("mode", result["scope_differences"])
        config = self.result()
        config["status"] = "failed"
        constraints.pop("scope")
        self.assertFalse(compare_constraints(config, constraints)["all_constraints_matched"])

    def test_formal_observation_hud_mapping_is_explicit_and_partial_end_not_final(self):
        observation = {"id": "o", "events": [{"id": "e", "event_type": "round_label_and_hud_visible",
                         "payload": {"round_label": "第2回合", "friendly_bottom_heart_value": 100},
                         "time_range": [1.2, 1.3]}],
                       "outcome": {"last_observed_round": 4, "settlement_captured": False,
                                   "this_battle_score_left_display": 5689}}
        plain = constraints_from_observation(observation)
        self.assertEqual(len(plain["constraints"]), 1)
        self.assertEqual(plain["constraints"][0]["operator"], "ge")
        mapped = constraints_from_observation(observation, hud_as_wall=True)
        self.assertEqual(len(mapped["constraints"]), 2)
        self.assertEqual(mapped["mapping_assumptions"][0]["status"], "Inferred")
        self.assertEqual(mapped["unmodelled_displays"]["this_battle_score_left_display"], 5689)

    def test_malformed_or_duplicate_constraint_is_rejected(self):
        valid = {"id": "one", "kind": "outcome", "path": "rounds", "expected": 3}
        for records in [[valid, valid], [{"id": "x", "kind": "snapshot", "round": True, "path": "player.wall_hp", "expected": 1}],
                        [{"id": "x", "kind": "event", "fields": {}}]]:
            with self.subTest(records=records), self.assertRaises(ValueError):
                compare_constraints(self.result(), {"constraints": records})

    def test_first_trace_difference_returns_first_event_not_only_final_total(self):
        expected = [{"id": "e1", "round": 1, "type": "hit", "details": {"damage": 10}},
                    {"id": "e2", "round": 2, "type": "hit", "details": {"damage": 20}}]
        actual = deepcopy(expected)
        actual[0]["details"]["damage"] = 11
        actual[1]["details"]["damage"] = 19
        self.assertEqual(first_trace_divergence(expected, actual)["index"], 0)
        self.assertIsNone(first_trace_divergence(expected, deepcopy(expected)))


class ModelCliTests(unittest.TestCase):
    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = main(list(args))
        return code, json.loads(output.getvalue())

    def test_model_run_is_executable_and_output_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "scenario.json"
            target = Path(temp) / "result.json"
            config.write_text(json.dumps(scenario()), encoding="utf-8")
            with patch("sanguo.model_analysis._simulate", side_effect=fake_simulator):
                code, result = self.invoke("model-run", "--scenario", str(config), "--output", str(target))
                self.assertEqual(code, 0)
                self.assertEqual(result["domain"], "hypothesis")
                original = target.read_bytes()
                code, error = self.invoke("model-run", "--scenario", str(config), "--output", str(target))
            self.assertEqual(code, 1)
            self.assertEqual(error["status"], "error")
            self.assertEqual(target.read_bytes(), original)

    def test_model_search_cli_and_reused_result_comparison(self):
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "scenario.json"
            config.write_text(json.dumps(scenario()), encoding="utf-8")
            with patch("sanguo.model_analysis._simulate", side_effect=fake_simulator):
                code, result = self.invoke("model-search", "--scenario", str(config), "--seeds", "0", "--budget", "2", "--objective", "boss_damage")
            self.assertEqual(code, 0)
            self.assertEqual(result["objective"], "boss_damage")
            self.assertEqual(result["ranking"][0]["deck"], ["a", "b"])
            stored = Path(temp) / "run.json"
            stored.write_text(json.dumps(run_model(scenario(), simulator=fake_simulator)), encoding="utf-8")
            constraints = Path(temp) / "constraints.json"
            constraints.write_text(json.dumps({"constraints": [{"id": "round", "kind": "outcome", "path": "rounds", "expected": 3}]}), encoding="utf-8")
            code, result = self.invoke("model-compare", "--result", str(stored), "--constraints", str(constraints), "--ui-float32")
            self.assertEqual(code, 2)
            self.assertTrue(result["native_card_label_projection"])
            self.assertEqual(result["first_observed_constraint_difference"]["id"], "round")

    def test_readiness_distinguishes_executable_candidate_from_game_validation(self):
        data = Path(__file__).resolve().parents[1] / "data"
        code, result = self.invoke("readiness", "--data", str(data))
        self.assertEqual(code, 0)
        self.assertTrue(result["executable_model_available"])
        self.assertTrue(result["conditional_search"])
        self.assertFalse(result["real_game_ready"])
        self.assertTrue(result["native_combat_backend"])
        self.assertIn("native-run", result["executable_model_command"])


if __name__ == "__main__":
    unittest.main()
