"""Successor query: typed peer/root acceptance, immutable history and real IO."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
from contextlib import contextmanager
import json
import shutil
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
FINAL=ROOT
sys.path.insert(0,str(ROOT/'src'))
from sanguo import target_query as m
from sanguo.native_evidence import NativeEvidenceError
BINDING='models/boss-target-query-binding-20261102-v2.json'
INDEX='models/boss-target-query-index-20261102-v2.json'
LEDGER='models/boss-focus-conditional-ledger-20261102-v3.json'
PEER='evidence/boss-target-native-20261102/independent-cohort-review.json'
ADOPTION='models/boss-target-native-cohort-acceptance-20261102-v1.json'

def read(p):return json.loads(p.read_bytes())
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(encoded(v))
def ref(root,name):
    b=(root/name).read_bytes();return {'file':name,'bytes':len(b),'sha256':sha256(b).hexdigest()}
def refs(v):
    if isinstance(v,dict):
        if set(v)=={'file','bytes','sha256'}:yield v
        else:
            for child in v.values():yield from refs(child)
    elif isinstance(v,list):
        for child in v:yield from refs(child)
def materialize(root):
    binding=read(FINAL/BINDING);index=read(FINAL/INDEX)
    legacy=read(ROOT/binding['legacy_application_binding']['file'])
    needed=[{'file':BINDING},*refs(binding),*refs(index),*legacy['implementation_sources']]
    for p in needed:
        name=p['file'];source=(FINAL/name)if(FINAL/name).is_file()else(ROOT/name)
        destination=root/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,destination)
def rebind(root,index,ledger=None):
    if ledger is not None:write(root/LEDGER,ledger);index['ledger']=ref(root,LEDGER)
    write(root/INDEX,index);binding=read(root/BINDING);binding['index']=ref(root,INDEX);write(root/BINDING,binding)
@contextmanager
def fixture():
    with tempfile.TemporaryDirectory()as temporary:
        root=Path(temporary);materialize(root);yield root,read(root/INDEX)
def change_public(root,index,change):
    p=next(r for r in index['successor']['results']if r['target_key']=='SpecialBossLevelInfo:1000')
    value=read(root/p['source']['file']);change(value);write(root/p['source']['file'],value)
    p['source']=ref(root,p['source']['file'])
    adoption=read(root/ADOPTION)
    next(r for r in adoption['targets']if r['target_key']==p['target_key'])['public_result']=p['source']
    write(root/ADOPTION,adoption);index['successor']['root_adoption']=ref(root,ADOPTION)
    rebind(root,index)
def metadata_ref(name,value):
    b=encoded(value);return {'file':'outputs/host-only-synthetic-empty/'+name,'bytes':len(b),'sha256':sha256(b).hexdigest()}
def make_synthetic_empty(root,index):
    """Host type-contract only; not a new actual/peer/root acceptance artifact."""
    peer=read(root/PEER);i=next(i for i,r in enumerate(peer['targets'])if r['target_key']=='SpecialBossLevelInfo:1000');row=peer['targets'][i]
    entry=next(r for r in index['successor']['results']if r['target_key']==row['target_key']);result=read(root/entry['source']['file'])
    result['primary_known_quantities']=None
    result['curve_data']={'kind':'host_only_empty_domain_fixture','rows':[{'UI_round':0,'known_settled_candidate_cumulative':None}]}
    result['conditional_score_data']={'kind':'host_only_empty_domain_fixture','primary_comparison_interval':None}
    result['conditional_score_projection']=deepcopy(result['conditional_score_data'])
    original=result['provenance']['original_artifacts']
    original['curve']=metadata_ref('curve.json',result['curve_data']);result['curve']=original['curve']
    original['conditional_score']=metadata_ref('conditional-score.json',result['conditional_score_data']);result['conditional_score_file']=original['conditional_score']
    summary={k:v for k,v in result.items()if k not in {'curve_data','conditional_score_data','assumptions_data','provenance'}}
    original['summary']=metadata_ref('summary.json',summary)
    row['BASE'].update(observation='empty',count=0,known_settled_candidate=None)
    row['conditional_points_hypothesis_interval']=None;row['derived']['summary']=original['summary'];row['host_fixture_only_not_actual']=True
    write(root/entry['source']['file'],result);entry['source']=ref(root,entry['source']['file'])
    write(root/PEER,peer);peer_ref=ref(root,PEER)
    adoption=read(root/ADOPTION);adoption['peer_review']=peer_ref
    for r in adoption['targets']:
        pi=next(i for i,p in enumerate(peer['targets'])if p['target_key']==r['target_key'])
        r['peer_selection']={'source':peer_ref,'pointer':f'/targets/{pi}/classification'}
        # Root's real contract selects the row, not only the classification leaf.
        r['peer_selection']['pointer']=f'/targets/{pi}'
        if r['target_key']==row['target_key']:
            r.update(public_result=entry['source'],primary_BASE_observation='empty',known_primary_quantities=None,conditional_points_hypothesis_interval=None)
    write(root/ADOPTION,adoption);root_ref=ref(root,ADOPTION)
    results={r['target_key']:(r['source'],read(root/r['source']['file']))for r in index['successor']['results']}
    old_index=read(root/m.PREVIOUS_INDEX['file']);old_ledger=read(root/m.PREVIOUS_LEDGER['file'])
    m.root_acceptance_contract(adoption,peer_ref,m.accepted_native_rows(peer),results)
    ledger,cases,_=m.successor_projection(old_index,old_ledger,peer,peer_ref,results,root_ref,adoption)
    index.update(cases=old_index['cases']+cases)
    index['successor'].update(reviewed_cohort=peer_ref,root_adoption=root_ref)
    rebind(root,index,ledger)

class SuccessorTests(unittest.TestCase):
    def test_current_native_gaps_close_without_score_or_formal_promotion(self):
        with fixture()as(root,index):
            q=m.TargetQuery(root);old=read(root/m.PREVIOUS_LEDGER['file'])
            old_rows={r['target_key']:r for r in old['targets']}
            fields=('enemy_Card14','enemy_BP_strategy','tuple','limit','route','RNG_clock_control_own_input','special_cards_summons')
            for row in q.ledger['targets']:
                before=old_rows[row['target_key']]
                self.assertEqual(row['source_profiles'],before['source_profiles'])
                self.assertIs(row['formal_focused_input_accepted'],False)
                self.assertEqual(row['input_fields']['score'],before['input_fields']['score'])
                if row['target_key']in m.NATIVE_TARGETS:
                    for field in fields:
                        value=row['input_fields'][field]
                        self.assertEqual(value['historical_before_native_acceptance'],before['input_fields'][field])
                        self.assertEqual(value['missing'],[]);self.assertNotIn('shared_pending_group',value)
                    gaps=q.query(row['config_id'],manifest=q.profiles['runtime_candidate']['file'])['result']['input_gaps']
                    self.assertTrue(any(g['blocking_axis']=='formal'for g in gaps))
                    self.assertTrue(any(g['blocking_axis']=='score_calibration'for g in gaps))
                    self.assertFalse(any(g['blocking_axis']=='conditional'for g in gaps))
            self.assertEqual(q.ledger['next_targets_pending_not_counted'],[])
            self.assertEqual(q.ledger['prepared_update']['prepared_pending_acceptance'],0)
            self.assertEqual(q.ledger['inherited_v2_scope_not_current'],{k:old[k]for k in ('status','next_targets_pending_not_counted','prepared_update','root_acceptance_scope')})
    def test_actual_all32_cases_all14_targets_and_old21_exact(self):
        with fixture()as(root,index):
            q=m.TargetQuery(root)
            self.assertEqual(index['cases'][:21],read(root/m.PREVIOUS_INDEX['file'])['cases'])
            self.assertEqual(index['counts'],{'formal':0,'conditional':14,'total':14})
            self.assertEqual(len(q.cases),32)
            for row in q.ledger['targets']:
                answer=q.query(row['config_id'],manifest=q.profiles['runtime_candidate']['file'])
                self.assertFalse(answer['result']['coverage']['formal_input_accepted'])
                self.assertTrue(answer['result']['coverage']['conditional_reproducible_any_profile'])
            self.assertFalse((root/'models/boss-rotation-cli-binding-v8.json').exists())
    def test_index_tamper_without_repin_rejected(self):
        with fixture()as(root,index):
            index['limits'].append('tamper');write(root/INDEX,index)
            with self.assertRaisesRegex(NativeEvidenceError,'source_fingerprint_mismatch'):m.TargetQuery(root)
    def test_old_case_prefix_cannot_drift(self):
        with fixture()as(root,index):
            index['cases'][0]['kind']='comparison';rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_case_prefix_or_materialization_changed'):m.TargetQuery(root)
    def test_raw_profile_or_formal_boolean_cannot_drift(self):
        for field in ('profile','formal'):
            with self.subTest(field=field),fixture()as(root,index):
                ledger=read(root/LEDGER)
                if field=='profile':ledger['targets'][0]['name_by_source_profile']['packaged']='changed'
                else:ledger['targets'][0]['formal_focused_input_accepted']=True
                rebind(root,index,ledger)
                with self.assertRaisesRegex(NativeEvidenceError,'native_ledger_drift_outside_accepted_projection'):m.TargetQuery(root)
    def test_root_peer_set_mismatch_rejected(self):
        with fixture()as(root,index):
            adoption=read(root/ADOPTION);adoption['accepted_target_keys'].pop();write(root/ADOPTION,adoption)
            index['successor']['root_adoption']=ref(root,ADOPTION);rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_root_peer_accepted_set_mismatch'):m.TargetQuery(root)
    def test_exit0_alone_and_integer_true_axis_rejected(self):
        for value,reason in ((False,'native_acceptance_requires_all_axes'),(1,'native_axes_exact_typed_bools')):
            with self.subTest(value=value),fixture()as(root,index):
                peer=read(root/PEER);peer['targets'][0]['acceptance_axes']['review_complete']=value;write(root/PEER,peer)
                index['successor']['reviewed_cohort']=ref(root,PEER);rebind(root,index)
                with self.assertRaisesRegex(NativeEvidenceError,reason):m.TargetQuery(root)
    def test_native_execution_cannot_be_relabelled_v8(self):
        with fixture()as(root,index):
            peer=read(root/PEER);peer['targets'][0]['execution_binding']['file']='models/boss-rotation-cli-binding-v8.json';write(root/PEER,peer)
            index['successor']['reviewed_cohort']=ref(root,PEER);rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_execution_epoch_must_be_exact_v7'):m.TargetQuery(root)
    def test_result_curve_tamper_rejected_without_ignored_IO(self):
        with fixture()as(root,index):
            change_public(root,index,lambda d:d['curve_data']['rows'][-1].update(known_settled_candidate_cumulative=999999999))
            with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_fingerprint_mismatch:curve'):m.TargetQuery(root)
    def test_assumptions_and_formula_tamper_rejected(self):
        for name,change,reason in [('assumptions',lambda d:d['assumptions_data'].update(server_legality=True),'assumptions'),
                                   ('formula',lambda d:d.update(server_score_formula='invented-formula'),'summary')]:
            with self.subTest(name=name),fixture()as(root,index):
                change_public(root,index,change)
                with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_fingerprint_mismatch:'+reason):m.TargetQuery(root)
    def test_embedded_plus_provenance_ref_paired_tamper_rejected(self):
        def change(d):
            d['curve_data']['rows'][-1]['known_settled_candidate_cumulative']=999999999
            d['provenance']['original_artifacts']['curve']=metadata_ref('curve.json',d['curve_data'])
        with fixture()as(root,index):
            change_public(root,index,change)
            with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_ref_not_original_summary_bound'):m.TargetQuery(root)
    def test_empty_BASE_host_fixture_is_Unknown_without_fake_pointer(self):
        with fixture()as(root,index):
            make_synthetic_empty(root,index);q=m.TargetQuery(root)
            case=next(c for c in q.query(1000,manifest=q.profiles['runtime_candidate']['file'])['result']['cases']if c['execution_status']=='reviewed_main_full_CP')
            self.assertEqual(case['known_primary_quantity_semantics'],'Unknown')
            self.assertIsNone(case['known_primary']['value']);self.assertIsNone(case['conditional_points']['value'])
            self.assertNotIn('source',case['known_primary'])
    def test_empty_BASE_cannot_add_zero_or_fake_pointer(self):
        with fixture()as(root,index):
            make_synthetic_empty(root,index);index=read(root/INDEX)
            case=next(c for c in index['cases']if c['case_id']=='special1000-held-six-v7-reviewed')
            case['slots']['known_primary']={'status':'Unknown','value':0,'reason':'fake zero'};rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_case_prefix_or_materialization_changed'):m.TargetQuery(root)
    def test_count_cannot_exceed_verified_union(self):
        with fixture()as(root,index):
            index['counts']['conditional']=15;rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'target_count_epoch_mismatch'):m.TargetQuery(root)
    def test_SourceRef_remains_exact_three_keys(self):
        with fixture()as(root,index):
            index['successor']['results'][0]['source']['pointer']='';rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'exact_target_SourceRef_required'):m.TargetQuery(root)


if __name__=='__main__':unittest.main(verbosity=2)
