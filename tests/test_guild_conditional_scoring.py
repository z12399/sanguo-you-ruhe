"""Pure scoring/source regressions, no native execution or allowed=true files."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import gzip
import importlib.util
import json
import os
import sys
import unittest
import uuid
sys.dont_write_bytecode=True
ROOT=next(p for p in Path(__file__).resolve().parents if(p/'pyproject.toml').is_file()and(p/'src/sanguo').is_dir())
CAND=Path(__file__).resolve().parents[1]
if not(CAND/'src/sanguo/_guild_boss/scoring.py').is_file():CAND=ROOT
sys.path.insert(0,str(CAND/'src'))
# Preserve the isolated scoring module while resolving its pure registry dependency.
spec=importlib.util.spec_from_file_location('sanguo._guild_boss._pure_conditional_scoring_candidate',CAND/'src/sanguo/_guild_boss/scoring.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)

def read(path):return json.loads(Path(path).read_bytes())
def gz(path):return json.loads(gzip.decompress(Path(path).read_bytes()))
def hypotheses():return read(ROOT/'models/guild-boss1101-score-hypotheses-v1.json')
def request(profile):
    package=gz(ROOT/('evidence/guild-boss1101-cli-runs-20261101/'+profile+'-inputs-and-results.json.gz'))
    return json.loads(next(x for x in package['files']if x['key']=='request')['text'])
def data(profile):
    folder=ROOT/('evidence/native-guild-boss1101-'+('baseline'if profile=='recorded'else'conditional')+'-20261101')
    return request(profile),gz(folder/'metrics.json.gz'),gz(folder/'main.json.gz')
def context(n=2,k=(0,0)):
    return {'starting_card_count':n,'k_range':list(k),'evidence_kind':'explicit_test_assumption',
            'counting_point_assumption':'all_starting_roster_Card_occurrences_including_reserves_no_summons'}
def toy(amounts=(199,199),returns=None,candidates=None,role='primary'):
    returns=list(amounts)if returns is None else returns;candidates=list(amounts)if candidates is None else candidates
    ps=[{'api_entry_id':i*2+1,'api_return_id':i*2+2,'api':'receiveDamage'if role!='enemy_wall'else'wallDamage','target_role':role,
         'request_signed32':a,'native_return_signed32':r,'direct_store_settled_available_HP_loss_candidate':c}for i,(a,r,c)in enumerate(zip(amounts,returns,candidates))]
    return {'API_pairs':ps,'by_role':{role:{'known_settled_candidate_subtotal':sum(x for x in candidates if x is not None),
            'known_positive_native_return_lower_bound':sum(max(0,x)for x in returns if x is not None),'nonnegative_requests':sum(max(0,x)for x in amounts)}},
            'original_primary_gross_available_HP_damage':None,'server_score_formula':None,
            'setup_and_other_stores':[{'source_store_kind':'setup_clamp','hp_before':500000000,'hp_after':131274920}]}
def one_h(scope='primary',basis='gross_hp_debits'):
    return [{'label':'test','damage_per_point':100,'rounding':'floor_total','targets':scope,'amount_basis':basis,'bonus_multiplier':1}]
def selected(result,basis='known_settled_candidate',rounding='floor_total',bonus='none',stage='before_floor'):
    return next(x for x in result['hypothesis_projections']if x['quantity']['quantity_semantics']==basis and x['projection_rounding']==rounding and x['bonus_model']==bonus and x['bonus_application_stage']==stage)

class ConditionalScoringTests(unittest.TestCase):
    def test_4498_numeric_comparison_and_old_unknown_fields_unchanged(self):
        r,m,main=data('conditional');original=deepcopy((r,m,main));result=s.project(m,hypotheses(),s.eligibility(r,main),request=r)
        self.assertEqual(selected(result)['quantity']['amount'],4498)
        self.assertEqual(selected(result)['per_k'][0]['conditional_points'],44)
        self.assertIsNotNone(result['primary_comparison_interval'])
        self.assertFalse(result['training_comparison']['enabled'])
        self.assertIsNone(result['training_comparison']['observed_points'])
        self.assertIsNone(result['certified_primary_gross']);self.assertIsNone(result['server_score_formula'])
        self.assertEqual((r,m,main),original)
    def test_recorded_144051_same_training_2116_residual_not_fitted(self):
        r,m,main=data('recorded');ctx=s.eligibility(r,main);self.assertEqual(ctx['starting_card_count'],6);self.assertEqual(ctx['k_range'],[4,4])
        result=s.project(m,hypotheses(),ctx,request=r)
        self.assertTrue(result['training_comparison']['enabled'])
        row=selected(result);self.assertEqual(row['quantity']['amount'],144051)
        self.assertEqual(row['per_k'][0]['conditional_points'],1440)
        self.assertEqual(row['per_k'][0]['training_residual_estimate_minus_2116'],-676)
        b=selected(result,bonus='decimal_additive_3pct');self.assertEqual(b['per_k'][0]['conditional_points'],1613)
        self.assertEqual(b['per_k'][0]['training_residual_estimate_minus_2116'],-503)
        self.assertFalse(result['training_comparison']['multiplier_fitted'])
    def test_no_training_residual_for_changed_metrics_or_roster(self):
        r,m,main=data('recorded');bad=deepcopy(m);bad['by_role']['primary']['base_calls']+=1
        self.assertFalse(s.training_comparison(r,bad)['enabled'])
        changed=deepcopy(r);changed['recorded_inputs_exact']['bridge']['native_replay_json']['playerinfodown']['card'][0]['attack']+=1
        self.assertFalse(s.training_comparison(changed,m)['enabled'])
        conditional,cm,cmain=data('conditional');projection=s.project(cm,hypotheses(),s.eligibility(conditional,cmain),request=conditional)
        self.assertTrue(all('training_residual_estimate_minus_2116'not in v for row in projection['hypothesis_projections']for v in row['per_k']))
    def test_total_each_and_bonus_stage_are_separate(self):
        result=s.project(toy(),one_h(),context(k=(1,1)))
        self.assertEqual(selected(result)['per_k'][0]['conditional_points'],3)
        self.assertEqual(selected(result,rounding='floor_each_call')['per_k'][0]['conditional_points'],2)
        self.assertEqual(selected(result,bonus='decimal_additive_3pct')['per_k'][0]['conditional_points'],4)
        self.assertEqual(selected(result,bonus='decimal_additive_3pct',stage='after_base_floor')['per_k'][0]['conditional_points'],3)
    def test_client_F32_coefficient_not_assumed_decimal_or_validated_caller(self):
        result=s.project(toy((10000,)),one_h(),context(k=(1,1)))
        decimal=selected(result,bonus='decimal_additive_3pct');client=selected(result,bonus='client_F32_additions_3pct')
        self.assertEqual(decimal['per_k'][0]['conditional_points'],103)
        self.assertEqual(client['per_k'][0]['conditional_points'],102)
        self.assertTrue(client['client_F32_coefficient_application_by_caller_is_unverified'])
    def test_low_return_and_candidate_are_distinct_not_forced_equal(self):
        result=s.project(toy((199,),returns=[25],candidates=[199]),one_h(),context())
        a=selected(result);b=selected(result,basis='known_positive_return_lower_bound')
        self.assertEqual((a['quantity']['amount'],b['quantity']['amount']),(199,25))
        self.assertEqual((a['per_k'][0]['conditional_points'],b['per_k'][0]['conditional_points']),(1,0))
    def test_scope_setup_and_outer_divine_do_not_become_primary(self):
        m=toy((100,));m['API_pairs'] += [dict(m['API_pairs'][0],api_entry_id=10,api='receiveDivineDamage',request_signed32=999999,native_return_signed32=999999),
            {'api_entry_id':20,'api_return_id':21,'api':'wallDamage','target_role':'enemy_wall','request_signed32':300,'native_return_signed32':300,'direct_store_settled_available_HP_loss_candidate':300}]
        m['by_role']['enemy_wall']={'known_settled_candidate_subtotal':300,'known_positive_native_return_lower_bound':300,'nonnegative_requests':300}
        self.assertEqual(s.quantities(m,'primary')['known_settled_candidate']['amount'],100)
        self.assertEqual(s.quantities(m,'all_enemy_cards')['known_settled_candidate']['amount'],100)
        self.assertEqual(s.quantities(m,'all_enemy_including_wall')['known_settled_candidate']['amount'],400)
    def test_unknown_terms_stay_listed_not_factual_zero_or_server_upper_bound(self):
        m=toy((199,100),returns=[199,None],candidates=[199,None]);m['API_pairs'][1]['api_return_id']=None
        result=s.project(m,one_h(),context(k=(0,2)));row=selected(result)
        self.assertEqual(row['quantity']['unknown_entry_ids'],[3]);self.assertEqual(row['quantity']['amount'],199)
        self.assertIsNone(row['quantity']['unmeasured_remainder_upper_bound'])
        self.assertIn('unknown contributions are not factual zero',row['quantity']['projection_assumption'])
        self.assertIsNotNone(result['primary_comparison_interval'])
    def test_bad_unknown_missing_and_bool_numeric_inputs_rejected(self):
        for field,value in [('request_signed32',True),('native_return_signed32',False),('direct_store_settled_available_HP_loss_candidate',True),('request_signed32',1.0)]:
            m=toy();m['API_pairs'][0][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(ValueError):s.project(m,one_h(),context())
        m=toy();m['API_pairs'][0].pop('native_return_signed32')
        with self.assertRaises(ValueError):s.project(m,one_h(),context())
        for metrics in [None,{}, {'API_pairs':None,'by_role':{}}]:
            with self.assertRaises(ValueError):s.project(metrics,one_h(),context())
        for c in [{},context(k=(True,1)),context(k=(-1,1)),context(k=(0,3))]:
            with self.assertRaises(ValueError):s.project(toy(),one_h(),c)
        for value in [True,None,float('nan'),0,-1]:
            h=one_h();h[0]['bonus_multiplier']=value
            with self.assertRaises(ValueError):s.project(toy(),h,context())
    def test_source_country_Rune503_and_unknown_range(self):
        self.assertEqual(s.get_country(10,0,{10:0},{}),0)
        self.assertEqual(s.get_country(10,8,{10:0},{8:{'prototype':503,'params':[3]}}),3)
        self.assertEqual(s.get_country(10,8,{10:1},{8:{'prototype':500,'params':[3]}}),1)
        self.assertIsNone(s.get_country(10,8,{10:1},{}))
        self.assertIsNone(s.get_country(10,8,{10:1},{8:{'prototype':503,'params':[]}}))
        with self.assertRaises(ValueError):s.get_country(10,True,{10:1},{})
        r,_,main=data('conditional');unknown=s.eligibility(r,None)
        self.assertEqual(unknown['k_range'],[0,2]);self.assertIn('assumption',unknown['evidence_kind'])
        changed=deepcopy(main);changed['full_views'][0]['metadata'][next(iter(changed['full_views'][0]['metadata']))].pop('runtime_current_country_raw')
        self.assertEqual(s.eligibility(r,changed)['k_range'],[0,2])
    def test_aggregate_conflict_is_rejected(self):
        m=toy();m['by_role']['primary']['known_positive_native_return_lower_bound']+=1
        with self.assertRaisesRegex(ValueError,'aggregate_disagrees'):s.project(m,one_h(),context())
    def test_rational_and_nonunit_explicit_multiplier_not_stacked_again(self):
        h=one_h();h[0].update(rounding='rational_only',bonus_multiplier=1.5)
        result=s.project(toy((100,)),h,context(k=(2,2)))
        self.assertEqual(len(result['hypothesis_projections']),2)
        for row in result['hypothesis_projections']:
            self.assertEqual(row['bonus_model'],'none');self.assertEqual(row['per_k'][0]['conditional_points'],1.5)
            self.assertTrue(row['existing_nonunit_multiplier_not_stacked_with_another_3pct_model'])
    def test_three_and_ten_starting_occurrences_compare_without_fixed_two_count(self):
        original,_,_=data('conditional')
        for n,expected_max in [(3,109),(10,130)]:
            r=deepcopy(original);card=r['native_replay_json']['playerinfodown']['card'][0]
            r['native_replay_json']['playerinfodown']['card']=[dict(card,uid=i+1)for i in range(n)]
            ctx=s.eligibility(r,None);self.assertEqual(ctx['k_range'],[0,n])
            result=s.project(toy((10000,)),one_h(),ctx,request=r)
            self.assertEqual(result['primary_comparison_interval'],[100,expected_max])
            self.assertFalse(result['training_comparison']['enabled'])
        wrong=deepcopy(original);wrong['config_id']=1100
        with self.assertRaisesRegex(ValueError,'today1101'):s.project(toy(),one_h(),context(),request=wrong)
    def test_report_integration_numeric_and_old_fields_preserved(self):
        sys.path.insert(0,str(ROOT/'src'))
        import sanguo._guild_boss.runtime
        sys.modules['sanguo._guild_boss.scoring']=s
        spec=importlib.util.spec_from_file_location('sanguo._guild_boss.conditional_report_candidate',CAND/'src/sanguo/_guild_boss/report.py')
        report=importlib.util.module_from_spec(spec);spec.loader.exec_module(report)
        out=Path(os.environ.get('SANGUO_SCORE_HOST_OUTPUT',str(ROOT/'outputs'/('guild-score-host-'+uuid.uuid4().hex)))).resolve()
        self.assertTrue(out.is_relative_to(ROOT/'outputs'));out.mkdir(exist_ok=False);(out/'native').mkdir()
        source=ROOT/'evidence/native-guild-boss1101-conditional-20261101'
        for a,b in [('main.json.gz','main.raw.json.gz'),('metrics.json.gz','metrics.public.json'),('result.json','result.public.json')]:
            raw=(source/a).read_bytes();raw=gzip.decompress(raw)if a=='metrics.json.gz'else raw
            with(out/'native'/b).open('xb')as stream:stream.write(raw)
        r,m,_=data('conditional');summary=report.publish(out,r)
        self.assertEqual(summary['conditional_score_hypotheses'],m['conditional_score_hypotheses'])
        self.assertEqual(summary['primary_known_quantities'],m['by_role']['primary'])
        self.assertIsNone(summary['certified_primary_gross']);self.assertIsNone(summary['server_score_formula'])
        self.assertIsNotNone(summary['conditional_score_projection']['primary_comparison_interval'])
        self.assertTrue((out/'conditional-score.json').is_file());self.assertFalse(list(out.rglob('*authorization*')))

if __name__=='__main__':unittest.main(verbosity=2)
