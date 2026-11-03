import json
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import luoshen_assist as model
import verify_luoshen_assist as verify


def card(name, position, attack=100, *, state=2, temporary=0):
    return {'id':name,'state':state,'position':position,'attack_stored':attack,'attack_one_turn':temporary}


def snapshot(allies, enemies, tape=None):
    return {'skill_id':1108,'owner':'caster','allies':allies,'enemies':enemies,
            'tape':[1,2,3,4,5,6,7] if tape is None else tape,'cursor':0}


class LuoShenAssistTests(unittest.TestCase):
    def test_owner_exclusion_strict_tie_and_skill_null_source(self):
        scene = snapshot([card('caster',2,1000),card('rear',1,80,temporary=20),card('front',0,100),None,
                          card('dead',3,500,state=3)], [card('guard',0),card('boss',1)])
        original = deepcopy(scene)
        result = model.project_cast(scene)
        self.assertEqual(result['selected_in_position_order'],['front','rear'])
        self.assertEqual((result['donor'],result['target'],result['request']),('front','guard',175))
        self.assertIsNone(result['divine_source_argument'])
        self.assertIsNone(result['actual_HP_subtraction'])
        self.assertEqual(scene,original)

    def test_sample_five_not_global_max_and_first_opposite_only(self):
        scene = snapshot([card('caster',7)] + [card(f'c{i}',i,900 if i==1 else 100+i) for i in range(6)],
                         [card('dead-first',5,state=3),card('later-live',5)],tape=[0])
        result = model.project_cast(scene)
        self.assertNotIn('c1',result['selected_in_position_order'])
        self.assertEqual((result['donor'],result['queue_source'],result['route'],result['target']),('c5','c5','queue_kind2',None))
        scene['enemies'].reverse()
        self.assertEqual(model.project_cast(scene)['target'],'later-live')

    def test_no_candidate_trigger_boundaries_and_repeat_exec_consumption(self):
        only = snapshot([card('caster',0)],[])
        self.assertEqual((model.project_cast(only)['route'],model.project_cast(only)['cursor_after']),('no_donor',0))
        scene = snapshot([card('caster',0),card('friend',-1)],[card('possible',-1)],tape=[1,101,1,100])
        first = model.project_cast(scene)
        self.assertEqual((first['route'],first['cursor_after'],first['counter_reset_by_condition']),('trigger_failed',2,False))
        scene['cursor'] = first['cursor_after']
        second = model.project_cast(scene)
        self.assertEqual((second['route'],second['cursor_after'],second['queue_source']),('queue_kind2',4,'friend'))
        scene['cursor'] = second['cursor_after']
        self.assertEqual(model.project_cast(scene)['route'],'trigger_failed')
        scene['tape'],scene['cursor'] = [],0
        self.assertEqual((model.project_cast(scene)['request'],model.project_cast(scene)['cursor_after']),(175,0))

    def test_float_order_signed_attack_and_unsupported_input(self):
        self.assertEqual((model.damage_request(-3),model.damage_request(16777217)),(-5,29360128))
        with self.assertRaisesRegex(ValueError,'FCVTZS'):
            model.damage_request(2**31-1)
        scene = snapshot([card('caster',0),card('wrap',1,-(2**31),temporary=-(2**31)+2)],[])
        self.assertEqual((model.project_cast(scene)['donor_attack'],model.project_cast(scene)['request']),(2,3))
        scene['tape'] = [-1]
        with self.assertRaisesRegex(ValueError,'Negative signed8'):
            model.project_cast(scene)
        scene['skill_id'] = 1107
        with self.assertRaises(ValueError):
            model.project_cast(scene)

    def test_public_snapshots_and_wangyue_example(self):
        packet = json.loads(verify.REPORT.read_bytes())
        verify.check_packet(packet)
        case = packet['cases']['1014-M-8609']
        row = next(r for r in case['casts'] if r['step']==249)
        example = json.loads((ROOT/'examples/luoshen97-wangyue-ui8.json').read_bytes())
        self.assertEqual(example,verify.make_snapshot(case,row))
        self.assertEqual((row['projection']['donor_attack'],row['projection']['request']),(1400,2450))
        invalid = deepcopy(row)
        invalid['direct_observations'][0]['instance'] = 'other'
        with self.assertRaises(ValueError):
            verify.check_cast(case,invalid)
