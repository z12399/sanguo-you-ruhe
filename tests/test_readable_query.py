"""Pure regression of accepted-row scope and observed reward source joins."""
from copy import deepcopy,copy
from hashlib import sha256
from pathlib import Path
import io,json,tempfile,unittest
from contextlib import redirect_stdout
import sys
R=Path(__file__).resolve().parents[1];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'src'))
from sanguo.game_catalog import GameCatalog,RUNTIME_MANIFEST,DEFAULT_MANIFEST
from sanguo.data import load_dataset
from sanguo.native_evidence import NativeEvidenceError
from sanguo.readable_query import ReadableGameQuery,ReadableEvidenceIndex
from sanguo import query as cli
BIND='models/native-readable-query-bindings-20261101-v1.json'

class ExtensionTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.catalog=GameCatalog(RUNTIME_MANIFEST,repo_root=R);cls.base=GameCatalog(DEFAULT_MANIFEST,repo_root=R)
  cls.q=ReadableGameQuery(cls.catalog,R,BIND);cls.bq=ReadableGameQuery(cls.base,R,BIND)
  cls.binding=json.loads((R/BIND).read_bytes())
  cls.data_hash={str(p):sha256(p.read_bytes()).hexdigest()for p in (R/'data').rglob('*.json')}
  cls.formal_query_hash={str(R/p):sha256((R/p).read_bytes()).hexdigest()for p in ['src/sanguo/native_evidence.py','src/sanguo/query_facade.py','src/sanguo/query.py','models/native-rule-subclauses-0433-20261101-v1.json','models/native-query-bindings-20261101-v1.json','tests/test_evidence_query.py','docs/evidence-query.md']}
 @classmethod
 def tearDownClass(cls):
  assert cls.data_hash=={str(p):sha256(p.read_bytes()).hexdigest()for p in (R/'data').rglob('*.json')}
  assert all(sha256(Path(p).read_bytes()).hexdigest()==h for p,h in cls.formal_query_hash.items())
 def test_two_families_complete_spec_exact_on_both_versions(self):
  for q in [self.q,self.bq]:
   for prototype,count in [(55,18),(206,11)]:
    a=q.query('prototype',prototype);r=a['result'];self.assertEqual(r['status'],'accepted_readable');self.assertEqual(r['specification']['scope']['selected_skill_count'],count)
    self.assertEqual(r['specification'],json.loads((R/r['source']['file']).read_bytes()));self.assertFalse(a['whole_game_verified']);self.assertEqual(a['source_resolution']['accepted_readable_family_count'],2)
 def test_selected_exact_skills_on_two_versions(self):
  for q in [self.q,self.bq]:
   for identifier,prototype in [(2063,55),(514,206),(2084,206)]:
    a=q.query('skill',identifier)['result'];self.assertEqual(a['accepted_readable']['status'],'accepted_readable');self.assertEqual(a['accepted_readable']['prototype'],prototype);self.assertFalse(a['all_effect_branches_validated']);self.assertFalse(a['accepted_readable']['all_runtime_combinations_verified'])
 def test_other123_shadow900_and_unselected_never_accepted(self):
  for identifier in [1,58,64,66,207,240]:self.assertEqual(self.q.query('prototype',identifier)['result']['status'],'Unknown')
  s=self.q.query('skill',900)['result'];self.assertEqual(s['configuration']['attributes']['Prototype'],'58');self.assertEqual(s['accepted_readable']['status'],'Unknown')
  self.assertEqual(self.q.readable.skill(2147483647)['status'],'Unknown')
 def test_unselected_same_prototype_does_not_inherit(self):
  c=copy(self.catalog);c.skills=deepcopy(c.skills);c.skills['999999']=deepcopy(c.skills['669']);c.skills['999999']['attributes']['ID']='999999'
  index=ReadableEvidenceIndex(R,self.binding,c);self.assertEqual(index.skill(999999)['status'],'Unknown')
 def test_third_manifest_and_wrong_ELF_do_not_inherit(self):
  c=copy(self.catalog);c.provenance=deepcopy(c.provenance);c.provenance['manifest_sha256']='0'*64
  index=ReadableEvidenceIndex(R,self.binding,c);self.assertEqual(index.prototype(55)['status'],'Unknown');self.assertEqual(index.skill(514)['status'],'Unknown')
  c=copy(self.catalog);c.native=deepcopy(c.native);c.native['source']['lib_sha256']='0'*64
  index=ReadableEvidenceIndex(R,self.binding,c);self.assertEqual(index.skill(2063)['status'],'Unknown')
 def test_selected_row_param_or_attribute_changes_refused(self):
  for axis in ['attribute','param']:
   c=copy(self.catalog);c.skills=deepcopy(c.skills)
   if axis=='attribute':c.skills['669']['attributes']['Summon']='1'
   else:c.skills['669']['children'][0]['attributes']['Value']='999'
   with self.assertRaisesRegex(NativeEvidenceError,'selected_definition_row_mismatch'):ReadableEvidenceIndex(R,self.binding,c)
 def test_source_fingerprint_or_review_swap_refused(self):
  value=deepcopy(self.binding);value['specifications'][0]['source']['sha256']='0'*64
  with self.assertRaisesRegex(NativeEvidenceError,'source_fingerprint_mismatch'):ReadableEvidenceIndex(R,value,self.catalog)
  value=deepcopy(self.binding);value['specifications'][0]['independent_review']=deepcopy(value['specifications'][1]['independent_review'])
  with self.assertRaisesRegex(NativeEvidenceError,'independent_review_not_bound'):ReadableEvidenceIndex(R,value,self.catalog)
 def test_no_ledger_denominator_or_partial_promotion(self):
  value=deepcopy(self.binding);value['specifications'][0]['prototype']=64
  with self.assertRaisesRegex(NativeEvidenceError,'unaccepted_or_duplicate'):ReadableEvidenceIndex(R,value,self.catalog)
  value=deepcopy(self.binding);value['specifications'].pop()
  with self.assertRaisesRegex(NativeEvidenceError,'accepted_ledger_specs_not_fully_bound'):ReadableEvidenceIndex(R,value,self.catalog)
 def test_nine_subclauses_and_formal29_unknown_unchanged(self):
  self.assertEqual(len(self.q.layer.subclauses),9);d=load_dataset(R/'data');self.assertEqual(len(d['rules']),29);self.assertTrue(all(r['status']=='Unknown'and r['value']is None for r in d['rules']))
  self.assertEqual(self.q.query('ui_round',11)['result']['value'],6);self.assertEqual(len(self.q.query('rule','rule:victory')['result']['native_subclauses']),4)
 def test_vault_cardpieces_and_normal_cards_remain_separate(self):
  r=self.q.query('card',65)['result']['acquisition'];v=[x for x in r['observed_typed_current_view_rewards']if x['mode_raw']==1];self.assertEqual(len(v),1);self.assertEqual((v[0]['reward']['domain'],v[0]['reward']['count']),('CardPiece',10));self.assertIsNone(v[0]['awarded_or_owned']);self.assertIsNone(r['free_obtainability']['value'])
  r=self.q.query('card',7)['result']['acquisition'];v=r['observed_typed_current_view_rewards'];self.assertEqual([(x['reward']['domain'],x['reward']['level'],x['reward']['star'])for x in v],[('Card',1,1)])
 def test_inscription_display_binding_not_effect_acceptance(self):
  r=self.q.query('skill',2200)['result'];self.assertEqual(r['typed_Inscription_display_configuration_binding']['catalog_versions']['runtime_cache_candidate']['selected_SkillConfig']['attributes']['Name'],'豪气');self.assertEqual(r['accepted_readable']['status'],'Unknown');self.assertFalse(r['all_effect_branches_validated'])
 def test_answers_do_not_mutate_sources_and_unused_options_refused(self):
  a=self.q.query('prototype',55);a['result']['specification']['rows'][0]['skill_id']=999
  self.assertEqual(self.q.query('prototype',55)['result']['specification']['rows'][0]['skill_id'],669)
  for kind in ['prototype','skill','rule']:
   with self.assertRaises(NativeEvidenceError):self.q.query(kind,55,star=1)
  for value in [True,'55',0,-1]:
   with self.assertRaises(NativeEvidenceError):self.q.query('prototype',value)
 def test_cli_answers_new_files_only_and_scope_flags(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as d:
   p=Path(d)/'answer.json'
   with redirect_stdout(io.StringIO()):self.assertEqual(cli.main(['prototype','206','--output',str(p)]),0)
   old=p.read_bytes();self.assertEqual(json.loads(old)['result']['status'],'accepted_readable')
   with redirect_stdout(io.StringIO()):self.assertEqual(cli.main(['prototype','55','--output',str(p)]),2)
   self.assertEqual(p.read_bytes(),old)
   with redirect_stdout(io.StringIO()):self.assertEqual(cli.main(['prototype','55','--output',str(R/'data/rules/core.json')]),2)
   with redirect_stdout(io.StringIO()):self.assertEqual(cli.main(['prototype','55','--star','1']),2)
 def test_binding_duplicate_nonfinite_or_wrong_acquisition_hash_refused(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as d:
   p=Path(d)/'binding.json'
   for payload in [b'{"kind":1,"kind":2}',b'{"value":NaN}']:
    p.write_bytes(payload)
    with self.assertRaises(NativeEvidenceError):ReadableGameQuery(self.catalog,R,p.relative_to(R).as_posix())
   value=deepcopy(self.binding);value['acquisition_override']['sha256']='0'*64;p.write_text(json.dumps(value),encoding='utf-8')
   with self.assertRaisesRegex(NativeEvidenceError,'source_fingerprint_mismatch'):ReadableGameQuery(self.catalog,R,p.relative_to(R).as_posix())
 def test_binding_cannot_replace_one_source_with_third_manifest(self):
  v=deepcopy(self.binding);v['specifications'][0]['configuration_manifests'][0]=deepcopy(v['base_query_bindings'])
  with self.assertRaisesRegex(NativeEvidenceError,'two_exact_source_manifests_required'):ReadableEvidenceIndex(R,v,self.catalog)
 def test_empty_parent_fingerprints_do_not_disable_source_guard(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as d:
   p=Path(d)/'binding.json';v=deepcopy(self.binding);v['implementation_parent_sources']=[];p.write_text(json.dumps(v),encoding='utf-8')
   with self.assertRaisesRegex(NativeEvidenceError,'exact_two_parent_sources_required'):ReadableGameQuery(self.catalog,R,p.relative_to(R).as_posix())
if __name__=='__main__':unittest.main(verbosity=2)
