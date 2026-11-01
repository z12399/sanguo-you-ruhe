"""Portable pure Story pilot source guards, no native/device/ignored inputs."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from sanguo import story_pilot_rule as rule

class RuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = {profile: rule.StoryPilotRule(profile) for profile in rule.SNAPSHOTS}

    def test_training_XML_prediction_independent_hand_value(self):
        for candidate in self.rules.values():
            result = candidate.predict(story_id=0, difficulty_index=0, opaque_u16=2)
            card = result['primary_NPC_cards'][0]
            self.assertEqual((card['id'], card['level'], card['stars']), (283, 1, 1))
            self.assertEqual(card['raw_Card_prediction_excluding_UID']['attack'], 50.0)
            self.assertEqual(card['raw_Card_prediction_excluding_UID']['hp'], 220.0)
            self.assertEqual(card['input_star_skill_IDs'], [504, 722, 36])
            self.assertEqual([r['id'] for r in card['ordered_effective_skill_candidate']], [36, 504, 722])
            self.assertEqual(result['enemy_BP_predicted_mechanism_fields']['wall_HP'], 1500)

    def test_heldout1_precise_primary_vs_extra_not_flattened(self):
        for candidate in self.rules.values():
            result = candidate.predict(story_id=1, difficulty_index=0, opaque_u16=2)
            self.assertEqual([(r['id'], r['level'], r['stars']) for r in result['primary_NPC_cards']], [(283, 1, 1)])
            extras = result['special_info']['extra_cards']
            self.assertEqual([(r['down'], r['id'], r['level'], r['stars']) for r in extras],
                             [(False, 257, 5, 1), (False, 283, 1, 1), (False, 283, 1, 1)])
            # Independent elementary values:100+4*4,485+44*4.
            self.assertEqual(extras[0]['pre_entry_birth']['normal_false_pre_entry_birth_candidate']['attack'], 116)
            self.assertEqual(extras[0]['pre_entry_birth']['normal_false_pre_entry_birth_candidate']['hp'], 661)
            self.assertEqual(result['special_info']['dialog_id'], 20001)

    def test_heldout2_empty_primary_is_real_with_ordered7_extras(self):
        for candidate in self.rules.values():
            result = candidate.predict(story_id=2, difficulty_index=0, opaque_u16=2)
            self.assertEqual(result['primary_NPC_cards'], [])
            extras = result['special_info']['extra_cards']
            self.assertEqual([r['id'] for r in extras], [256, 257, 281, 283, 9, 11, 12])
            self.assertEqual([r['down'] for r in extras], [False]*4 + [True]*3)
            self.assertEqual(result['enemy_BP_predicted_mechanism_fields']['wall_HP'], 1700)
            self.assertEqual(result['special_info']['dialog_id'], 20002)
            self.assertIsNone(result['phase0_effective_state_prediction'])

    def test_heldout2_pre_entry_hand_values_not_aura_effective(self):
        result = self.rules['runtime_cache_20261031'].predict(story_id=2, difficulty_index=0, opaque_u16=2)
        stats = [(r['pre_entry_birth']['normal_false_pre_entry_birth_candidate']['attack'],
                  r['pre_entry_birth']['normal_false_pre_entry_birth_candidate']['hp'])
                 for r in result['special_info']['extra_cards']]
        self.assertEqual(stats, [(346,3002),(336,3081),(316,1943),(286,1872),(776,6000),(1260,6450),(950,6000)])

    def test_gate_has_unique_BattleField_source_not_magic_constant(self):
        for candidate in self.rules.values():
            for identifier in (0,1,2):
                result = candidate.predict(story_id=identifier, difficulty_index=0, opaque_u16=2)
                self.assertEqual(result['gate_hypothesis_source']['BattleField_attributes']['bfid'], '0')
                self.assertEqual(result['gate_hypothesis_source']['BattleField_attributes']['AI'], '7')
                self.assertEqual(result['enemy_BP_predicted_mechanism_fields']['strategy_round_gate'], 7)
                self.assertIn('training_hypothesis', result['gate_hypothesis_source']['status'])

    def test_no_UID_or_unproved_phase0_filled(self):
        result = self.rules['runtime_cache_20261031'].predict(story_id=0, difficulty_index=0, opaque_u16=2)
        card = result['primary_NPC_cards'][0]
        self.assertNotIn('uid', card['raw_Card_prediction_excluding_UID'])
        self.assertIsNone(card['UID']['predicted_value'])
        self.assertFalse(result['B_or_G_counts_increased'])
        self.assertTrue(result['training_fit_is_not_prospective_acceptance'])

    def test_other_Story_ordinal_or_opaque_rejected(self):
        candidate = self.rules['runtime_cache_20261031']
        for inputs in [(3,0,2),(1,1,2),(1,0,0),(1,0,65536),(-1,0,2)]:
            with self.assertRaises(ValueError):
                candidate.predict(story_id=inputs[0], difficulty_index=inputs[1], opaque_u16=inputs[2])

    def test_types_cannot_be_silently_coerced(self):
        for value in (True, 1.0, '1', None):
            with self.assertRaises(ValueError):
                self.rules['runtime_cache_20261031'].predict(story_id=value, difficulty_index=0, opaque_u16=2)

    def test_two_profile_boundaries_kept(self):
        results = [c.predict(story_id=1, difficulty_index=0, opaque_u16=2) for c in self.rules.values()]
        self.assertNotEqual(results[0]['manifest_sha256'], results[1]['manifest_sha256'])
        self.assertEqual([c['id'] for c in results[0]['primary_NPC_cards']], [c['id'] for c in results[1]['primary_NPC_cards']])

    def test_frozen_full_heldout_expectations_both_profiles(self):
        expected = json.loads((ROOT / "models/story-pilot-heldout-expectations-20261101-v1.json").read_bytes())
        for profile, candidate in self.rules.items():
            for identifier in (1, 2):
                self.assertEqual(candidate.predict(story_id=identifier, difficulty_index=0, opaque_u16=2),
                                 expected["profiles"][profile][str(identifier)])
        self.assertFalse(expected["future_actual_heldout_response_seen_by_this_builder"])
        self.assertFalse(expected["case_or_cohort_accepted"])

    def test_formal_binding_ref_guard_and_historical_exactcopy(self):
        binding = json.loads((ROOT / "models/story-pilot-rule-0433-v1.json").read_bytes())
        self.assertEqual(binding["kind"], "source_frozen_Story_pilot_training_rule_and_heldout_expectation_bindings")
        for item in [binding["implementation"], binding["heldout_expectations"], *binding["runtime_required_implementation_sources"]]:
            self.assertFalse(item["file"].startswith("outputs/"))
            raw = (ROOT / item["file"]).read_bytes()
            self.assertEqual((len(raw), sha256(raw).hexdigest()), (item["bytes"], item["sha256"]))
        for row in binding["historical_source_bindings"]:
            self.assertEqual((row["original_ref"]["bytes"], row["original_ref"]["sha256"]),
                             (row["formal_exactcopy"]["bytes"], row["formal_exactcopy"]["sha256"]))
        self.assertEqual(binding["acceptance"]["sourceprediction_case_increment"], 0)
        self.assertFalse(binding["acceptance"]["G_passed"])
        self.assertIsNone(binding["known_missing"]["heldout2_extra_entry_aura_affected_phase0_effective_state"])

    def test_formal_rule_has_no_ignored_or_native_import(self):
        source = Path(rule.__file__).read_text(encoding="utf8")
        tree = ast.parse(source)
        imports = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        self.assertEqual([name for name in imports if name and name.startswith("sanguo.")],
                         ["sanguo.game_catalog", "sanguo.ordinary_context"])
        self.assertFalse(any(isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.startswith("outputs/") for n in ast.walk(tree)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
