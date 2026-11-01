"""Exact rotation input source locator; no native or saved score rewrite."""
from copy import deepcopy
import unittest
from sanguo._guild_boss import io,scoring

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



def request(name):
    s=io.read(name);r,e,c,refs=io.load_sources(s)
    return io.compose_request(s,r,e,c,refs)

def projected(req):
    return scoring.project(metrics(),req['scoring_assumption'],scoring.eligibility(req),request=req)

class RotationScoringSourceTests(unittest.TestCase):
    def test_real_v1_and_v2_input_locator_and_unchanged_numeric_interval(self):
        for name in ('models/boss-rotation-guild1100-scenario-20261101-v1.json','models/boss-rotation-special1005-scenario-20261102-v2.json'):
            with self.subTest(scenario=name):
                req=request(name);before=deepcopy(req);answer=projected(req)
                self.assertEqual(req,before)
                self.assertEqual(answer['hypothesis_sources']['target_configuration'],req['source_refs']['enemy_index']['file'])
                self.assertEqual(answer['hypothesis_sources']['target_configuration_status'],'declared_request_source')
                self.assertIsNone(answer['hypothesis_sources']['target_configuration_Unknown_reason'])
                self.assertEqual(answer['primary_comparison_interval'],[0,1])
                self.assertIsNone(answer['certified_primary_gross']);self.assertIsNone(answer['server_score_formula'])
    def test_missing_source_is_Unknown_without_legacy_fallback(self):
        req=request('models/boss-rotation-special1005-scenario-20261102-v2.json');req.pop('source_refs')
        answer=projected(req)
        self.assertIsNone(answer['hypothesis_sources']['target_configuration'])
        self.assertEqual(answer['hypothesis_sources']['target_configuration_status'],'Unknown')
        self.assertTrue(answer['hypothesis_sources']['target_configuration_Unknown_reason'])
        self.assertEqual(answer['primary_comparison_interval'],[0,1])

if __name__=='__main__':unittest.main(verbosity=2)
