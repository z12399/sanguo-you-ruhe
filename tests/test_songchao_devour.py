"""以研究中實際的原生觀測、取整差一及不可達分支界定 2401 計算。"""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from songchao_devour import compute, read_inputs, stat_gain


def card(position,card_id,attack,hp=100,state=2):
    return dict(position=position,card_id=card_id,attack=attack,hp=hp,state=state)


class SongChaoTests(unittest.TestCase):
    def test_all_recorded_invocations_and_observed_outputs(self):
        fixture=json.loads((ROOT/'evidence/songchao-devour-reconstruction-20261103.json').read_bytes())
        calls=observed_targets=successes=0
        for case in fixture['cases'].values():
            for event in case['records']:
                with self.subTest(event=event['event_id']):
                    result=compute(event['input']);calls+=1
                    self.assertEqual(result['reaches_common_condition_check'],event['observed_gate_called'])
                    if event['observed_gate_called']:
                        observed_targets+=1
                        self.assertEqual([result['selected_position'],result['selected_card_id']],event['observed_target'][:2])
                        self.assertEqual(result['cooldown_after_condition'],event['observed_cooldown_after'])
                        gains=[result.get('hp_max_request'),result.get('attack_request')]
                        self.assertEqual(gains,event['observed_growth_requests'])
                        successes+=result['resolution']=='transferred'
        self.assertEqual((calls,observed_targets,successes),(141,65,61))

    def test_container_order_breaks_zero_attack_tie_and_does_not_retry(self):
        field=[card(0,70,0),card(3,64,0,hp=0),card(1,8,0),card(2,12,300,state=3)]
        scene={'field':field,'owner_position':0,'cooldown_counter':2,
               'resolution':{'condition_passed':True,'magic_allowed':False}}
        result=compute(scene)
        self.assertEqual((result['selected_card_id'],result['resolution'],result['cooldown_after_condition']),
                         (64,'magic_rejected',0))
        scene.pop('resolution');scene['cooldown_counter']=1
        self.assertFalse(compute(scene)['reaches_common_condition_check'])

    def test_float_rounding_and_per_cast_cap(self):
        # Actual 7413-A event 882: binary64-only or a single final f32 conversion gives 3354.
        self.assertEqual(stat_gain(4300,6300,2),3353)
        self.assertEqual(stat_gain(100000,10,3),9980)

    def test_only_states_three_and_four_transfer(self):
        scene={'field':[card(0,70,5),card(1,8,30)],'owner_position':0,'cooldown_counter':2,
               'resolution':{'condition_passed':True,'magic_allowed':True,'target_state_after_execution':2}}
        result=compute(scene);self.assertEqual(result['resolution'],'target_state_not_3_or_4')
        self.assertNotIn('hp_max_request',result)
        scene['resolution']={'condition_passed':False};self.assertEqual(compute(scene)['resolution'],'condition_rejected')

    def test_unobserved_numeric_domain_and_inconsistent_inputs_rejected(self):
        for args in [(1,2151788,0),(2**31-1,100,1000),(1,100,2**31-1)]:
            with self.assertRaises(ValueError):stat_gain(*args)
        empty={'field':[card(0,70,12)],'owner_position':0,'cooldown_counter':1}
        for wrong in [dict(empty,cooldown_counter='x'),dict(empty,unexpected=True),dict(empty,resolution={}),
                      dict(empty,field=[card(0,12,12)]),dict(empty,field=[card(0,70,12),card(0,64,12)])]:
            with self.assertRaises((ValueError,TypeError)):compute(wrong)

    def test_cli_json_does_not_hide_duplicate_or_nonfinite_values(self):
        for data in (b'{"cooldown_counter":"bad","cooldown_counter":2}',b'{"field":[{"hp":NaN}]}',b'Infinity'):
            with self.assertRaises(ValueError):read_inputs(data)


if __name__=='__main__':unittest.main()
