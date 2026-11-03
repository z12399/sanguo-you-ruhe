import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import boss_research_query_v3 as query


class BossResearchQueryV3Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = query.load_index()

    def test_existing_catalog_and_stage_identity(self):
        old = query.v2.load_index()
        for key in ('records','selected_replays','paired_comparisons'):
            for name, row in old[key].items():
                self.assertEqual(self.index[key][name],row)
        for key,cfg in old['configurations'].items():
            current = self.index['configurations'][key]
            self.assertEqual({k:current[k] for k in cfg},cfg)
        for key,row in old['targets'].items():
            current = self.index['targets'][key]
            self.assertEqual(current.get('previous_catalog_target',current),row)
        self.assertEqual(len(self.index['v3_record_ids']),20)
        self.assertEqual(len(self.index['selected_replays'])-len(old['selected_replays']),9)

    def test_four_heldout_results_have_exact_arms_and_selected_replays(self):
        for target,seed,delta,ui,paired,n_cp in [
                ('1011',11614,65791,0,'1011.dual_haoqi.validation.D_minus_O',2),
                ('1012',10514,-20803,-5,'1012.yuji_second.validation.B_minus_A',2),
                ('1101',10705,61488,0,'1101.level70.validation.ZL_minus_A',2),
                ('1004',7904,50874,-2,'1004.huatuo.validation.B_minus_A',1)]:
            with self.subTest(target=target):
                row = query.seed_query(self.index,target,seed)
                self.assertEqual((row['pairs'][paired]['damage_delta'],row['pairs'][paired]['UI_delta']),(delta,ui))
                replays = [cp for c in row['cases'].values() for cp in c['direct_full_CP']]
                self.assertEqual(len(replays),n_cp)
                self.assertTrue(all(cp['observation']['extra_independent_samples']==0 for cp in replays))
                summary = query.target_query(self.index,target)
                self.assertEqual(len(summary['paired_comparisons_v3'][paired]['paired_seeds']),32)
        old = query.seed_query(self.index,'1011',3000)
        self.assertTrue(all('.prior-eight.' in key for key in old['cases']))
        with self.assertRaises(query.v1.ResearchError):
            query.seed_query(self.index,'1011',7904)

    def test_observed_effective_and_planning_are_separate(self):
        card = query.card_query(self.index,'card227')
        use = next(u for u in card['uses'] if u['record_id']=='1011.dual_haoqi.validation.D')
        self.assertEqual((use['observed']['inscription'],use['tested']['inscription']),(2093,2200))
        config = card['latest_configurations']['dual_haoqi_D']
        item = next(x for x in config['inscription_requirements'] if x['skill_id']==2200)
        self.assertEqual((item['required_count'],item['default_unit_acquisition_cost'],item['consider_lower_tier']),(3,0,False))
        self.assertEqual([w['alias'] for w in item['wearers']],['card227','card48','card87'])
        self.assertIn('1012.yuji_second.validation.B_minus_A',card['paired_comparisons_v3'])
        b = query.card_query(self.index,'card201')
        self.assertIn('1004.huatuo.validation.A',b['latest_records'])
        z = query.card_query(self.index,'card50')
        use = next(u for u in z['uses'] if u['record_id']=='1101.level70.validation.ZL')
        self.assertEqual((use['observed']['level'],use['tested']['level']),(60,70))

    def test_sixth_tier_restrictions_do_not_apply_to_lower_tiers(self):
        policy_file = self.index['sources']['policy']['file']
        tiers = json.loads((ROOT/policy_file).read_bytes())['tiers']
        ids = [2200,2267,2260,9999]
        config = {'cards':[{'name':'test','slot':i,'alias':f'card{i}','inscription':skill} for i,skill in enumerate(ids,1)]}
        rows = query.planning(config,dict(zip(ids,[5,6,6,7])),dict.fromkeys(ids,'test'),tiers)
        self.assertEqual([(r['default_unit_acquisition_cost'],r['consider_lower_tier'],r['obtainable_in_planning_scope'])
                          for r in rows],[(0,False,True),(None,True,False),(None,True,True),(None,False,False)])

    def test_study_acceptance_and_phase_source_must_belong_to_exact_study(self):
        manifest = json.loads((ROOT/query.DEFAULT_INDEX).read_bytes())
        cases = [
            ('1012','accepted_configuration','dual_haoqi_D'),
            ('1004','accepted_configuration','friday_position_B'),
            ('1012','accepted_configuration','yuji_second_A'),
            ('1012','validation',manifest['studies']['1011']['phase_sources']['validation']),
            ('1101','validation',{'source':'liao_result','pointer':''}),
            ('1012','validation',manifest['studies']['1012']['phase_sources']['screening']),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'manifest.json'
            for target,key,value in cases:
                with self.subTest(target=target,key=key,value=value):
                    altered = deepcopy(manifest)
                    study = altered['studies'][target]
                    if key=='accepted_configuration':
                        study[key] = value
                    else:
                        study['phase_sources'][key] = value
                    path.write_text(json.dumps(altered),encoding='utf-8')
                    with self.assertRaises(query.v1.ResearchError):
                        query.load_index(path)

    def test_queries_run_with_only_public_files_and_reject_changed_evidence(self):
        manifest = json.loads((ROOT/query.DEFAULT_INDEX).read_bytes())
        files = [query.DEFAULT_INDEX,query.v2.DEFAULT_INDEX,query.v1.DEFAULT_INDEX,
                 'tools/boss_research_query.py','tools/boss_research_query_v2.py','tools/boss_research_query_v3.py']
        files += [p['file'] for p in self.index['sources'].values()]
        files += [p['file'] for p in manifest['equipment_XML'].values()]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for file in set(files):
                path = folder/file
                path.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/file,path)
            command = [sys.executable,'-I',str(folder/'tools/boss_research_query_v3.py'),'--json','seed','1004','7904']
            result = json.loads(subprocess.check_output(command,cwd=folder))
            self.assertEqual(result['cases']['1004.huatuo.validation.A']['direct_full_CP'],[])
            source = folder/manifest['sources']['friday_heal']['file']
            source.write_bytes(source.read_bytes()+b' ')
            with self.assertRaisesRegex(query.v1.ResearchError,'來源漂移'):
                query.load_index(root=folder)


if __name__=='__main__':
    unittest.main()
