"""Saved experiments sharing one target must retain their own measurement domain."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from sanguo.target_query import TargetQuery


class ReviewedMechanismQueryTests(unittest.TestCase):
    def test_same_boss_cases_keep_separate_negative_results_and_execution_epoch(self):
        query = TargetQuery(ROOT)
        answer = query.query(1005, manifest=query.profiles['runtime_candidate']['file'])['result']
        cases = {row['case_id']: row for row in answer['cases']}
        historical = cases['special1005-held-six-v7-reviewed']
        self.assertEqual(historical['known_primary']['value'], 8653)
        for label, known, count, points in [('A', 866, 1, [8, 8]), ('B1', 3266, 4, [32, 32])]:
            row = cases['saturday1005-growth-export-' + label + '-v1']
            with self.subTest(case=label):
                self.assertEqual(row['known_primary']['value'], known)
                self.assertEqual(row['D_t']['value'][-1]['known_settled_candidate_cumulative'], known)
                self.assertEqual(row['conditional_points']['value'], points)
                scope = row['accepted_measurement_scope']
                self.assertEqual(scope['BASE']['count'], count)
                self.assertEqual(scope['secondary_attribution'], {
                    'donor_identity': None, 'queued_wall_producer': None,
                    'status': 'Unknown_not_directly_observed'})
                self.assertEqual(scope['case_specific_predicates']['M1'],
                                 False if label == 'A' else 'not_applicable_control_has_no366')
                self.assertIs(row['mechanism']['value']['M1'], False)
                self.assertEqual(row['execution_epoch']['value'], json.loads(
                    (ROOT / 'models/boss-rotation-cli-binding-v8.json').read_bytes()))
                self.assertEqual(len(set(row['lineup']['value'])), 6)
                self.assertIsNone(row['server_score']['value'])
        self.assertEqual(answer['coverage']['global_any_declared_profile'],
                         {'formal': 0, 'conditional': 14, 'total': 14})
