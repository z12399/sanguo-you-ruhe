"""Historical v7 cohort: current pure native guards over exact base32 real IO.

This does not initialize the current TargetQuery with a historical v2 binding.
The current provider/registry is covered separately by test_target_query.py.
"""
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
    # Only the historical data closure is needed, not its obsolete code pins.
    binding=read(FINAL/BINDING);index=read(FINAL/INDEX)
    needed=[{'file':BINDING},{'file':INDEX}]
    for key in ('ledger','profiles','cases','library','successor'):
        needed.extend(refs(index[key]))
    for p in needed:
        name=p['file'];source=(FINAL/name)if(FINAL/name).is_file()else(ROOT/name)
        destination=root/name;destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,destination)

class HistoricalNativeContext:
    """Real current reader/slot methods + unchanged native_successor; no mocks.

    The count assertion is the same final typed metadata invariant as the
    current provider. It is kept here because native_successor returns the
    verified union; the constructor itself deliberately is not invoked.
    """
    _bytes=m.TargetQuery._bytes
    _json=m.TargetQuery._json
    _slot=m.TargetQuery._slot

    def __init__(self,root):
        self.root=Path(root).resolve();self.cache={}
        self.binding=m.strict_json((self.root/BINDING).read_bytes())
        self.index=self._json(self.binding['index'])
        m.require(self.index['schema_version']==2 and self.index['kind']=='boss_target_query_index','historical_base32_index_required')
        self.ledger=self._json(self.index['ledger'])
        conditional=m._native_successor(self,self.index)
        rows=self.ledger['targets']
        counts={'formal':sum(r['formal_focused_input_accepted']for r in rows),
                'conditional':sum(r['conditional_CLI_reproducible']for r in rows),'total':len(rows)}
        m.require(type(self.index['counts'])is dict and all(type(v)is int for v in self.index['counts'].values())
                  and counts==self.index['counts']=={'formal':0,'conditional':conditional,'total':14},'target_count_epoch_mismatch')
        self.profiles={p['profile']:p['manifest']for p in self.index['profiles']}
        self.cases=[(deepcopy(case),{k:self._slot(v)for k,v in case['slots'].items()})for case in self.index['cases']]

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
            q=HistoricalNativeContext(root);old=read(root/m.PREVIOUS_LEDGER['file'])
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
                    # Historical native projection closes those seven conditional
                    # fields while preserving the explicit formal/score gaps.
                    self.assertIs(row['formal_focused_input_accepted'],False)
                    self.assertTrue(row['input_fields']['score']['missing'])
                    self.assertFalse(any(row['input_fields'][field]['missing']for field in fields))
            self.assertEqual(q.ledger['next_targets_pending_not_counted'],[])
            self.assertEqual(q.ledger['prepared_update']['prepared_pending_acceptance'],0)
            self.assertEqual(q.ledger['inherited_v2_scope_not_current'],{k:old[k]for k in ('status','next_targets_pending_not_counted','prepared_update','root_acceptance_scope')})
    def test_actual_all32_cases_all14_targets_and_old21_exact(self):
        with fixture()as(root,index):
            q=HistoricalNativeContext(root)
            self.assertEqual(index['cases'][:21],read(root/m.PREVIOUS_INDEX['file'])['cases'])
            self.assertEqual(index['counts'],{'formal':0,'conditional':14,'total':14})
            self.assertEqual(len(q.cases),32)
            for row in q.ledger['targets']:
                self.assertFalse(row['formal_focused_input_accepted'])
                self.assertTrue(row['conditional_CLI_reproducible'])
            self.assertFalse((root/'models/boss-rotation-cli-binding-v8.json').exists())
    def test_index_tamper_without_repin_rejected(self):
        with fixture()as(root,index):
            index['limits'].append('tamper');write(root/INDEX,index)
            with self.assertRaisesRegex(NativeEvidenceError,'source_fingerprint_mismatch'):HistoricalNativeContext(root)
    def test_old_case_prefix_cannot_drift(self):
        with fixture()as(root,index):
            index['cases'][0]['kind']='comparison';rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_case_prefix_or_materialization_changed'):HistoricalNativeContext(root)
    def test_raw_profile_or_formal_boolean_cannot_drift(self):
        for field in ('profile','formal'):
            with self.subTest(field=field),fixture()as(root,index):
                ledger=read(root/LEDGER)
                if field=='profile':ledger['targets'][0]['name_by_source_profile']['packaged']='changed'
                else:ledger['targets'][0]['formal_focused_input_accepted']=True
                rebind(root,index,ledger)
                with self.assertRaisesRegex(NativeEvidenceError,'native_ledger_drift_outside_accepted_projection'):HistoricalNativeContext(root)
    def test_root_peer_set_mismatch_rejected(self):
        with fixture()as(root,index):
            adoption=read(root/ADOPTION);adoption['accepted_target_keys'].pop();write(root/ADOPTION,adoption)
            index['successor']['root_adoption']=ref(root,ADOPTION);rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_root_peer_accepted_set_mismatch'):HistoricalNativeContext(root)
    def test_exit0_alone_and_integer_true_axis_rejected(self):
        for value,reason in ((False,'native_acceptance_requires_all_axes'),(1,'native_axes_exact_typed_bools')):
            with self.subTest(value=value),fixture()as(root,index):
                peer=read(root/PEER);peer['targets'][0]['acceptance_axes']['review_complete']=value;write(root/PEER,peer)
                index['successor']['reviewed_cohort']=ref(root,PEER);rebind(root,index)
                with self.assertRaisesRegex(NativeEvidenceError,reason):HistoricalNativeContext(root)
    def test_native_execution_cannot_be_relabelled_v8(self):
        with fixture()as(root,index):
            peer=read(root/PEER);peer['targets'][0]['execution_binding']['file']='models/boss-rotation-cli-binding-v8.json';write(root/PEER,peer)
            index['successor']['reviewed_cohort']=ref(root,PEER);rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_execution_epoch_must_be_exact_v7'):HistoricalNativeContext(root)
    def test_result_curve_tamper_rejected_without_ignored_IO(self):
        with fixture()as(root,index):
            change_public(root,index,lambda d:d['curve_data']['rows'][-1].update(known_settled_candidate_cumulative=999999999))
            with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_fingerprint_mismatch:curve'):HistoricalNativeContext(root)
    def test_assumptions_and_formula_tamper_rejected(self):
        for name,change,reason in [('assumptions',lambda d:d['assumptions_data'].update(server_legality=True),'assumptions'),
                                   ('formula',lambda d:d.update(server_score_formula='invented-formula'),'summary')]:
            with self.subTest(name=name),fixture()as(root,index):
                change_public(root,index,change)
                with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_fingerprint_mismatch:'+reason):HistoricalNativeContext(root)
    def test_embedded_plus_provenance_ref_paired_tamper_rejected(self):
        def change(d):
            d['curve_data']['rows'][-1]['known_settled_candidate_cumulative']=999999999
            d['provenance']['original_artifacts']['curve']=metadata_ref('curve.json',d['curve_data'])
        with fixture()as(root,index):
            change_public(root,index,change)
            with self.assertRaisesRegex(NativeEvidenceError,'native_embedded_source_ref_not_original_summary_bound'):HistoricalNativeContext(root)
    def test_empty_BASE_host_fixture_is_Unknown_without_fake_pointer(self):
        with fixture()as(root,index):
            make_synthetic_empty(root,index);q=HistoricalNativeContext(root)
            case,slots=next((c,v)for c,v in q.cases if c['case_id']=='special1000-held-six-v7-reviewed')
            self.assertEqual(case['known_primary_quantity_semantics'],'Unknown')
            self.assertIn(case['case_id'],q.native_empty_case_ids)
            self.assertIsNone(slots['known_primary']['value']);self.assertIsNone(slots['conditional_points']['value'])
            self.assertNotIn('source',slots['known_primary'])
    def test_empty_BASE_cannot_add_zero_or_fake_pointer(self):
        with fixture()as(root,index):
            make_synthetic_empty(root,index);index=read(root/INDEX)
            case=next(c for c in index['cases']if c['case_id']=='special1000-held-six-v7-reviewed')
            case['slots']['known_primary']={'status':'Unknown','value':0,'reason':'fake zero'};rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'native_case_prefix_or_materialization_changed'):HistoricalNativeContext(root)
    def test_count_cannot_exceed_verified_union(self):
        with fixture()as(root,index):
            index['counts']['conditional']=15;rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'target_count_epoch_mismatch'):HistoricalNativeContext(root)
    def test_SourceRef_remains_exact_three_keys(self):
        with fixture()as(root,index):
            index['successor']['results'][0]['source']['pointer']='';rebind(root,index)
            with self.assertRaisesRegex(NativeEvidenceError,'exact_target_SourceRef_required'):HistoricalNativeContext(root)


if __name__=='__main__':unittest.main(verbosity=2)
