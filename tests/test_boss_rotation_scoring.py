"""Host-only rotation reporting; synthetic metrics are not native evidence."""
from copy import deepcopy
from pathlib import Path
import gzip
import json
import tempfile
import unittest

from sanguo._guild_boss import context, report, scoring


def request(special=False):
    resource, config, route, producer, mode = (
        ("SpecialBossLevelInfo", 1015, "boss_start", "special_boss_response", 7)
        if special else
        ("GuildBossLevelInfo", 1100, "guild_boss_start", "guild_boss_response", 8)
    )
    return {
        "kind": scoring.ROTATION_REQUEST, "resource": resource, "config_id": config,
        "rotation_score_policy": scoring.ROTATION_POLICY,
        "initialization_route": route, "response_producer": producer,
        "boss_initialization": {"producer": producer}, "mode_context": {"value": mode},
        "native_replay_json": {"playerinfodown": {"card": [
            {"id": 24, "level": 70, "stars": 5, "rune": 0, "inscription": 2114, "skin": 0}
        ]}},
        "control_profile": "arbitrary_owned_Auto_from_start_hypothesis",
        "attribution": {}, "constraints": {"cost_cap": 166, "max_lineup_size": 6},
        "scoring_assumption": [{"label": "unbonused-100-hypothesis", "damage_per_point": 100,
            "rounding": "floor_total", "targets": "primary",
            "amount_basis": "gross_hp_debits", "bonus_multiplier": 1}],
    }


def metrics():
    return {
        "API_pairs": [{"api_entry_id": 1, "api_return_id": 2, "api": "receiveDamage",
            "target_role": "primary", "request_signed32": 199, "native_return_signed32": 25,
            "direct_store_settled_available_HP_loss_candidate": 199, "UI_round": 1}],
        "by_role": {"primary": {"known_settled_candidate_subtotal": 199,
            "known_positive_native_return_lower_bound": 25, "nonnegative_requests": 199,
            "incomplete_candidate_instances": []}},
        "UI_curve_candidates": [{"UI_round": 1,
            "settled_available_loss_candidates_by_role": {"primary": 199},
            "candidate_cumulative_by_role": {"primary": 199}}],
        "original_primary_gross_available_HP_damage": None,
        "all_enemy_gross_available_HP_damage": None,
        "interval_nets_not_damage": [], "conditional_score_hypotheses": [],
    }


class RotationScoringTests(unittest.TestCase):
    def test_eligibility_explicitly_disables_all_country_bonus(self):
        for special in [False, True]:
            value = scoring.eligibility(request(special), {"full_views": [{"corrupt": True}]})
            self.assertEqual(value["k_range"], [0, 0])
            self.assertEqual(value["eligible_country_ids"], [])
            self.assertEqual(value["eligible_labels_reported"], [])
            self.assertIsNone(value["country_values"])
            self.assertIn("Unknown", value["Unknown_reason"])
            self.assertFalse(value["bonus_rule_verified"])

    def test_only_none_multiplier_and_no_training_calibration(self):
        req = request()
        original = deepcopy(req)
        answer = scoring.project(metrics(), req["scoring_assumption"], scoring.eligibility(req), request=req)
        self.assertEqual(req, original)
        self.assertEqual(answer["kind"], "BossRotation_conditional_score_projection_envelope")
        self.assertEqual({row["bonus_model"] for row in answer["hypothesis_projections"]}, {"none"})
        self.assertTrue(all(v["coefficient"] == {"numerator": 1, "denominator": 1}
                            for row in answer["hypothesis_projections"] for v in row["per_k"]))
        self.assertFalse(answer["training_comparison"]["enabled"])
        self.assertIsNone(answer["training_comparison"]["observed_points"])
        self.assertIsNone(answer["reported_rule_sources"])
        self.assertTrue(all(row["source_hypothesis_namespace"] == "BossRotation"
                            for row in answer["hypothesis_projections"]))
        self.assertNotIn("2116", json.dumps(answer))
        self.assertIsNone(answer["certified_primary_gross"])
        self.assertIsNone(answer["server_score_formula"])
        self.assertEqual(answer["primary_comparison_interval"], [0, 1])

    def test_wrong_missing_policy_scope_or_country_context_rejected(self):
        for change in [lambda r: r.pop("rotation_score_policy"),
                       lambda r: r.update(rotation_score_policy="country-3pct"),
                       lambda r: r.update(config_id=1101)]:
            req = request(); change(req)
            with self.assertRaises(ValueError):
                scoring.eligibility(req)
        req = request(); ctx = scoring.eligibility(req)
        for key, value in [("k_range", [0, 1]), ("eligible_country_ids", [1, 3])]:
            bad = deepcopy(ctx); bad[key] = value
            with self.assertRaises(ValueError):
                scoring.project(metrics(), req["scoring_assumption"], bad, request=req)

    def test_nonunit_bool_multiplier_and_changed_damage_per_point_rejected(self):
        req = request()
        for value in [1.03, True, 0, -1]:
            hypotheses = deepcopy(req["scoring_assumption"])
            hypotheses[0]["bonus_multiplier"] = value
            with self.assertRaises(ValueError):
                scoring.project(metrics(), hypotheses, scoring.eligibility(req), request=req)
        hypotheses = deepcopy(req["scoring_assumption"]); hypotheses[0]["damage_per_point"] = 99
        with self.assertRaises(ValueError):
            scoring.project(metrics(), hypotheses, scoring.eligibility(req), request=req)

    def test_explicit_alternative_scope_rounding_and_base_still_supported(self):
        req = request(True)
        h = deepcopy(req["scoring_assumption"])
        h[0].update(label="all-returns-rational", targets="all_enemy_cards",
                    amount_basis="positive_native_returns", rounding="rational_only", bonus_multiplier=1.0)
        answer = scoring.project(metrics(), h, scoring.eligibility(req), request=req)
        self.assertEqual(answer["projection_envelope_by_scope"]["all_enemy_cards"], [0.25, 0.25])
        self.assertIsNone(answer["primary_comparison_interval"])

    def test_legacy_country_branch_still_uses_declared_country_models(self):
        req = request()
        req.update(kind="conditional_Guild_native_request_draft", resource="GuildBossLevelInfo", config_id=1101)
        ctx = scoring.eligibility(req)
        self.assertEqual(ctx["k_range"], [0, 1])
        self.assertEqual(ctx["eligible_country_ids"], [1, 3])
        answer = scoring.project(metrics(), req["scoring_assumption"], ctx, request=req)
        self.assertEqual(answer["kind"], "Guild1101_conditional_score_projection_envelope")
        self.assertIn("decimal_additive_3pct", {row["bonus_model"] for row in answer["hypothesis_projections"]})
        self.assertIsNotNone(answer["reported_rule_sources"])

    def test_publish_both_targets_reports_explicit_route_without_gross_upgrade(self):
        for special in [False, True]:
            with self.subTest(special=special), tempfile.TemporaryDirectory(prefix="rotation-score-", dir=context.ROOT / "outputs") as name:
                out = Path(name); (out / "native").mkdir()
                (out / "native/result.public.json").write_text(json.dumps({
                    "whole_checkpoint_replay_observed_semantics_equal": True}), encoding="utf8")
                m = metrics()
                # Even synthetic contaminated certified fields must not upgrade a rotation.
                m["original_primary_gross_available_HP_damage"] = 199
                m["all_enemy_gross_available_HP_damage"] = 199
                (out / "native/metrics.public.json").write_text(json.dumps(m), encoding="utf8")
                main = {"readonly_observer": {"registry": {"original": {"role": "primary"}},
                    "curve": [{"UI_round": 1, "cards": [{"instance": "original", "hp": 1000}]}]}}
                (out / "native/main.raw.json.gz").write_bytes(gzip.compress(json.dumps(main).encode("utf8"), mtime=0))
                req = request(special); summary = report.publish(out, req)
                assumptions = json.loads((out / "assumptions.json").read_bytes())
                for output in [summary, assumptions]:
                    self.assertEqual(output["resource"], req["resource"])
                    self.assertEqual(output["config_id"], req["config_id"])
                    self.assertEqual(output["initialization_route"], req["initialization_route"])
                    self.assertEqual(output["response_producer"], req["response_producer"])
                    self.assertEqual(output["mode"], req["mode_context"]["value"])
                    self.assertIsNone(output["server_score_formula"])
                self.assertEqual(summary["kind"], "BossRotation_native_terminal_summary")
                self.assertIsNone(summary["certified_primary_gross"])
                self.assertIsNone(summary["certified_all_enemy_gross"])
                self.assertEqual(assumptions["kind"], "BossRotation_explicit_scenario_assumptions")
                self.assertFalse(assumptions["recorded_profile_is_posthoc_training"])

    def test_report_mode_and_producer_must_match_the_target(self):
        req = request(); req["mode_context"]["value"] = 7
        with self.assertRaises(ValueError):
            report.rotation_metadata(req)
        self.assertIsNone(report.rotation_metadata({"kind": "conditional_Guild_native_request_draft"}))


if __name__ == "__main__":
    unittest.main()
