import unittest
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from sanguo._guild_boss import search

SCENARIO='models/guild-boss1101-mainline-growth-scenario-v1.json'


class LineupSearchPureTests(unittest.TestCase):
    def test_tape_seed_zero_keeps_scenario_and_others_repeat(self):
        self.assertIsNone(search.tape(0))
        self.assertEqual(search.tape(5),search.tape(5))
        self.assertNotEqual(search.tape(5),search.tape(6))
        self.assertTrue(all(1<=x<=100 for x in search.tape(5)))

    def test_legal_rejects_duplicate_id_cost_and_size(self):
        pool={'a':{'id':1,'cost':10},'b':{'id':1,'cost':10},'c':{'id':2,'cost':10}}
        self.assertTrue(search.legal(['a','c'],pool,20,8))
        self.assertFalse(search.legal(['a','b'],pool,20,8))
        self.assertFalse(search.legal(['a','c'],pool,19,8))
        self.assertFalse(search.legal(['a','c'],pool,20,1))

    def test_compose_case_only_changes_lineup_and_tape(self):
        lineup=['card212','card50','card75','card57','card13']
        base=search.compose_case(SCENARIO,lineup,0,8)
        other=search.compose_case(SCENARIO,lineup,3,8)
        self.assertEqual(base['owned_instance_order'],lineup)
        self.assertNotEqual(base['native_replay_json']['randinfo'],other['native_replay_json']['randinfo'])
        self.assertEqual(base['native_replay_json']['playerinfoup'],other['native_replay_json']['playerinfoup'])

    def test_candidates_keep_only_owned_instances_with_real_costs(self):
        pool=search.candidates(SCENARIO)
        self.assertIn('card212',pool)
        self.assertTrue(all(row['cost']>0 for row in pool.values()))
        self.assertEqual(len({row['id']for row in pool.values()}),171)


if __name__=='__main__':unittest.main()
