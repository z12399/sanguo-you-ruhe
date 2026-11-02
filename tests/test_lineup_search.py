import unittest
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from sanguo._guild_boss import ladder,search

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

    def test_star_gene_changes_only_stars(self):
        self.assertEqual(search.split_gene('new155@3+2253'),('new155',2253))
        self.assertEqual(search.gene_stars('new155@3+2253'),3)
        self.assertIsNone(search.gene_stars('card212+2253'))
        pick=lambda request:request['native_replay_json']['playerinfodown']['card'][1]
        base=['card212','card50','card75','card57','card13']
        plain=pick(search.compose_case(SCENARIO,base,0,8))
        low=pick(search.compose_case(SCENARIO,['card212','card50@1','card75','card57','card13'],0,8))
        self.assertEqual(low['stars'],1)
        self.assertEqual({k:v for k,v in low.items()if k!='stars'},{k:v for k,v in plain.items()if k!='stars'})

    def test_level_gene_follows_panel_formula(self):
        self.assertEqual(search.split_gene('card112@4~70+2253'),('card112',2253))
        self.assertEqual(search.gene_level('card112~70'),70)
        pick=lambda request:request['native_replay_json']['playerinfodown']['card'][1]
        card=pick(search.compose_case(SCENARIO,['card212','card50~80','card75','card57','card13'],0,8))
        row=search.catalog()[0][card['id']]
        self.assertEqual(card['level'],80)
        self.assertEqual(card['attack'],int(row.get('AT'))+79*int(row.get('APL')))
        with self.assertRaises(ValueError):search.compose_case(SCENARIO,['card212','card50~90','card75','card57','card13'],0,8)

    def test_star_gene_rejects_above_maxstar(self):
        with self.assertRaises(ValueError):search.compose_case(SCENARIO,['card212@9','card50','card75','card57','card13'],0,8)

    def test_paired_difference_uses_shared_tapes(self):
        row=ladder.paired({1:10,2:20,3:30},{1:13,2:23,3:33,4:99})
        self.assertEqual((row['n'],row['mean'],row['half_width']),(3,3,0))
        self.assertTrue(ladder.is_real(row))

    def test_star_rungs_follow_user_scope(self):
        self.assertEqual(ladder.star_rungs(216,5,5),[5])
        self.assertEqual(ladder.star_rungs(155,1,5),[1,2,3,4,5])
        self.assertEqual(ladder.star_rungs(131,4,5),[4,5])
        self.assertEqual(ladder.star_rungs(65,5,5),[1,2,3,4,5])
        self.assertEqual(ladder.star_rungs(70,5,5),[5])
        self.assertEqual(ladder.star_rungs(70,0,5),[5])
        self.assertEqual(ladder.star_rungs(300,0,3),[1,2,3])

    def test_breakpoints_find_lowest_holding_star(self):
        rows=[{'stars':1,'mean':100,'reach_round40_rate':.2},{'stars':2,'mean':190,'reach_round40_rate':.5},
            {'stars':3,'mean':198,'reach_round40_rate':.95},{'stars':4,'mean':200,'reach_round40_rate':1}]
        self.assertEqual(ladder.breakpoints(rows),{'survive_star':3,'survive_needs_upgrade':True,'near_best_star':2,'non_monotone':False})
        rows[2]['gain_from_previous']={'n':15,'mean':-90,'half_width':5}
        self.assertTrue(ladder.breakpoints(rows)['non_monotone'])


if __name__=='__main__':unittest.main()
