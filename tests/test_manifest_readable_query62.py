"""Pure six-family exact-domain regressions; no native execution."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json,sys,unittest,tempfile
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from sanguo import manifest_domains as d
from sanguo import manifest_readable_query as qmod
from sanguo.game_catalog import GameCatalog,DEFAULT_MANIFEST,RUNTIME_MANIFEST
from sanguo.manifest_readable_query import ManifestReadableGameQuery as Query5
from sanguo.native_evidence import NativeEvidenceError
from sanguo.data import load_dataset
BIND='models/native-readable-query-bindings-20261101-v5.json'
PACK,CACHE=list(d.PROFILES)

class Query6Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.binding=json.loads((R/BIND).read_bytes());cls.item=cls.binding['additional_families'][-1]
  cls.spec=json.loads((R/cls.item['source']['file']).read_bytes());cls.peer=json.loads((R/cls.item['independent_review']['file']).read_bytes())
  cls.domain=d.c62_domains_from_descriptor(R,{'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**cls.item})
  cls.pack=GameCatalog(DEFAULT_MANIFEST,repo_root=R);cls.cache=GameCatalog(RUNTIME_MANIFEST,repo_root=R)
  cls.qp=qmod.ManifestReadableGameQuery(cls.pack,R,BIND);cls.qc=qmod.ManifestReadableGameQuery(cls.cache,R,BIND)
  cls.oldp=Query5(cls.pack,R,'models/native-readable-query-bindings-20261101-v4.json');cls.oldc=Query5(cls.cache,R,'models/native-readable-query-bindings-20261101-v4.json')
  cls.ledger=json.loads((R/cls.binding['ledger']['file']).read_bytes())
  cls.protected={x:sha256((R/x).read_bytes()).hexdigest()for x in ['src/sanguo/manifest_domains.py','src/sanguo/manifest_readable_query.py','src/sanguo/query.py','src/sanguo/readable_query.py','models/native-readable-query-bindings-20261101-v2.json','models/native-readable-query-bindings-20261101-v3.json','models/native-readable-query-bindings-20261101-v4.json','models/prototype-readable-acceptance-20261101-v5.json']}
 @classmethod
 def tearDownClass(cls):
  assert all(sha256((R/p).read_bytes()).hexdigest()==h for p,h in cls.protected.items())
 def make(self,spec=None,peer=None,policy=None,refs=None):
  s=self.spec if spec is None else spec
  return d.C62DefinitionDomains(s,self.peer if peer is None else peer,s if policy is None else policy,self.item['configuration_manifests']if refs is None else refs)
 def test_all178_181_selected_and119_unknown(self):
  for q,count in [(self.qp,178),(self.qc,181)]:
   self.assertEqual(len(q.readable.accepted),6);self.assertEqual(len(q.readable.known_skill_ids),181);self.assertEqual(q.readable.current_applicable_count(),count)
   for identifier in q.readable.skills:self.assertEqual(q.query('skill',identifier)['result']['accepted_readable']['status'],'accepted_readable')
   unknown=set(q.readable.families)-{55,62,64,206,207,240};self.assertEqual(len(unknown),119)
   for prototype in unknown:self.assertEqual(q.query('prototype',prototype)['result']['status'],'Unknown')
 def test_original_raw_rows_full_spec_not_trimmed(self):
  for q,n in [(self.qp,45),(self.qc,46)]:
   value=q.query('prototype',62)['result'];self.assertEqual(value['specification'],self.spec);self.assertEqual(value['applicable_selected_scope']['selected_skill_count'],n)
   self.assertEqual(len(value['specification']['rows']),46)
   self.assertEqual([g['selected_count']for g in value['specification']['scope']['manifests']],[45,46])
   for identifier in value['applicable_selected_scope']['selected_skill_ids']:
    row=q.query('skill',identifier)['result']['accepted_readable']['selected_definition']
    original={k:v for k,v in row.items()if k not in {'skill_id','raw_children','ordered_param_nodes'}}
    self.assertEqual(original,q.catalog.skill(identifier))
 def test_6303_pack_is_real_proto60_not_missing_or_promoted62(self):
  pack=self.qp.query('skill',6303)['result'];cache=self.qc.query('skill',6303)['result']
  self.assertEqual(pack['configuration']['attributes']['Prototype'],'60');self.assertEqual(pack['accepted_readable']['status'],'Unknown')
  self.assertEqual(cache['configuration']['attributes']['Prototype'],'62');self.assertEqual(cache['accepted_readable']['status'],'accepted_readable')
  self.assertNotIn(6303,self.qp.readable.skills);self.assertIn(6303,self.qc.readable.skills)
 def test_6302_params_retain_both_versions(self):
  values=[]
  for q in [self.qp,self.qc]:
   row=q.query('skill',6302)['result']['accepted_readable']['selected_definition'];values.append([x['attributes']['Value']for x in row['children']])
  self.assertEqual(values,[['100','3','1'],['100','2','0']])
 def test_old_five_and_parent_acquisition_9_29_unchanged(self):
  for q,old in [(self.qp,self.oldp),(self.qc,self.oldc)]:
   self.assertEqual(q.manifest_extension_bindings['additional_families'][:-1],old.manifest_extension_bindings['additional_families'])
   self.assertEqual(q.manifest_extension_bindings['parent_query_bindings'],old.manifest_extension_bindings['parent_query_bindings'])
   for prototype in [55,64,206,207,240]:self.assertEqual(q.query('prototype',prototype)['result'],old.query('prototype',prototype)['result'])
   self.assertEqual(q.query('skill',2201)['result']['native_subclauses'],old.query('skill',2201)['result']['native_subclauses'])
   self.assertEqual(q.query('card',65)['result']['acquisition'],old.query('card',65)['result']['acquisition'])
  dataset=load_dataset(R/'data');self.assertEqual(len(dataset['rules']),29);self.assertTrue(all(r['status']=='Unknown'for r in dataset['rules']))
 def test_prior5_entire_domain_prefix_and_current_facade_source_binding(self):
  self.assertEqual(sha256((R/'src/sanguo/manifest_domains.py').read_bytes()[:24087]).hexdigest(),'176d8ee56040a0cdf721a7a32b477da411c318474dff1b715aaf9ce9c78e0ac0')
  # Later accepted families changed the facade's source epoch. Check the
  # published current application pin while retaining the five-family prefix.
  current=json.loads((R/'models/observed-player-inputs-bindings-20261101-v5.json').read_bytes())
  pin=next(p for p in current['implementation_sources']if p['file']=='src/sanguo/manifest_readable_query.py')
  raw=(R/pin['file']).read_bytes()
  self.assertEqual(len(raw),pin['bytes']);self.assertEqual(sha256(raw).hexdigest(),pin['sha256'])
 def test_exact_C62_peer_kind_flags_and12criteria(self):
  for axis in ['kind','status','proto','flag','sufficient','key','criterion','blocker','criterion_sufficient','count']:
   p=deepcopy(self.peer)
   if axis=='kind':p['kind']='independent_C240_complete_selected4_twelve_criteria_full_acceptance'
   elif axis=='status':p['status']='PASS_PARTIAL'
   elif axis=='proto':p['prototype']='62'
   elif axis=='flag':p['full_selected_scope_accepted']=False
   elif axis=='sufficient':p['mechanism_evidence_sufficient']=False
   elif axis=='key':p['criteria']['wrong']=p['criteria'].pop(next(iter(p['criteria'])))
   elif axis=='criterion':next(iter(p['criteria'].values()))['status']='partial'
   elif axis=='blocker':next(iter(p['criteria'].values()))['remaining_blockers']=['x']
   elif axis=='criterion_sufficient':next(iter(p['criteria'].values()))['mechanism_evidence_sufficient']=False
   else:p['selected_manifest_domain'][0]['selected_count']=46
   with self.assertRaises(NativeEvidenceError):self.make(peer=p)
 def test_exact_ELF_and_policy_no_fallback(self):
  for axis in ['missing','wrong','policy','partial']:
   s=deepcopy(self.spec);p=None
   if axis=='missing':s['scope'].pop('native_ELF_sha256')
   elif axis=='wrong':s['scope']['native_ELF_sha256']='0'*64
   elif axis=='policy':p={'source_policy':{'library':{'sha256':d.LIBRARY}}}
   else:s['full_spec_accepted']=False
   with self.assertRaises(NativeEvidenceError):self.make(spec=s,policy=p)
 def test_two_manifest_names_counts_and_exact_domain(self):
  for axis in ['drop','duplicate','name','count','union','main','peer_name']:
   s=deepcopy(self.spec);p=deepcopy(self.peer)
   if axis=='drop':s['scope']['manifests'].pop()
   elif axis=='duplicate':s['scope']['manifests'][1]=deepcopy(s['scope']['manifests'][0])
   elif axis=='name':s['scope']['manifests'][1]['name']='runtime_candidate'
   elif axis=='count':s['scope']['manifests'][0]['selected_count']=46
   elif axis=='union':s['scope']['selected_skill_ids']=s['scope']['selected_skill_ids'][:-1]
   elif axis=='main':s['rows']=s['scope']['manifests'][0]['raw_selected_rows_unchanged']
   else:p['selected_manifest_domain'][1]['profile']='runtime_candidate'
   with self.assertRaises(NativeEvidenceError):self.make(spec=s,peer=p)
 def test_canonical_ID_and_identity_not_numeric_guess(self):
  for axis in ['leading0','unicode','int','attrs','proto','alias']:
   s=deepcopy(self.spec);row=s['scope']['manifests'][0]['raw_selected_rows_unchanged'][0]
   if axis=='leading0':row['id']='0721'
   elif axis=='unicode':row['id']='７２１'
   elif axis=='int':row['id']=721
   elif axis=='attrs':row['attributes']['ID']='738'
   elif axis=='proto':row['prototype']='64'
   else:row['skill_id']=721
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_param_value_order_shape_domain_and_Condition(self):
  for axis in ['value','order','missing','child','dict','outside','condition','conditionstar','Summon']:
   s=deepcopy(self.spec);row=s['scope']['manifests'][0]['raw_selected_rows_unchanged'][0]
   if axis=='value':row['children'][0]['attributes']['Value']='100'
   elif axis=='order':row['children'].reverse()
   elif axis=='missing':row['children'].pop()
   elif axis=='child':row['children'][0]['unknown']=1
   elif axis=='dict':row['params']['param1']='100'
   elif axis=='outside':row['children'][0]['attributes']['Value']='999';row['params']['param1']='999'
   elif axis=='condition':row['attributes']['Condition']='d1'
   elif axis=='conditionstar':row['attributes']['ConditionStar']='1'
   else:row['attributes']['Summon']='2'
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_repin_compatible_param_or_text_still_fails_real_catalog(self):
  for axis in ['param','Name','node_path']:
   s=deepcopy(self.spec);row=s['scope']['manifests'][0]['raw_selected_rows_unchanged'][0]
   if axis=='param':row['children'][1]['attributes']['Value']='2';row['params']['param2']='2'
   elif axis=='Name':row['attributes']['Name']='fabricated'
   else:row['source']['node_path']='/SkillRoot[1]/Skill[999]'
   domain=self.make(spec=s)
   with self.assertRaises(NativeEvidenceError):domain.validate_catalog(self.pack)
 def test_unknown_manifest_or_ELF_not_inherited(self):
  self.assertEqual(self.domain.prototype('0'*64,d.LIBRARY)['status'],'Unknown')
  self.assertEqual(self.domain.prototype(PACK,'0'*64)['status'],'Unknown')
  self.assertEqual(self.domain.skill(999999,PACK,d.LIBRARY)['status'],'Unknown')
 def test_full_ledger_ref_guard_not_just_path(self):
  for axis in ['hash','bytes','path','familyflag','criteria']:
   ledger=deepcopy(self.ledger);f=next(x for x in ledger['families']if x['prototype']==62)
   if axis=='hash':f['accepted_full_spec']['sha256']='0'*64
   elif axis=='bytes':f['accepted_full_spec']['bytes']+=1
   elif axis=='path':f['spec_file']='wrong.json'
   elif axis=='familyflag':f['full_spec_accepted']=False
   else:next(iter(f['criteria'].values()))['status']='Unknown'
   with self.assertRaises(NativeEvidenceError):qmod.CombinedReadableIndex(self.qc.parent_readable,ledger,self.qc.readable.additions,self.cache)
 def test_descriptor_ref_tamper_and_exact_predecessor(self):
  desc={'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**deepcopy(self.item)}
  for axis in ['hash','policyref','extra','mode']:
   x=deepcopy(desc)
   if axis=='hash':x['source']['sha256']='0'*64
   elif axis=='policyref':x['source_policy_evidence']=deepcopy(x['independent_review'])
   elif axis=='extra':x['unknown']=1
   else:x['selection_mode']=d.MODE240
   with self.assertRaises(NativeEvidenceError):d.c62_domains_from_descriptor(R,x)
  with tempfile.TemporaryDirectory()as td:
   T=Path(td);s=deepcopy(self.spec);s['accepted_update003']['prior_pending_spec']['sha256']='0'*64
   paths={}
   for label,obj in [('source',s),('independent_review',self.peer)]:
    data=(R/self.item['independent_review']['file']).read_bytes()if label=='independent_review'else(json.dumps(obj,ensure_ascii=False)+'\n').encode();(T/(label+'.json')).write_bytes(data);paths[label]={'file':label+'.json','bytes':len(data),'sha256':sha256(data).hexdigest()}
   x={**desc,**paths,'source_policy_evidence':paths['source']}
   with self.assertRaisesRegex(NativeEvidenceError,'peer_not_bound'):d.c62_domains_from_descriptor(T,x)
 def test_900_shadow_and_unselected_same_name_not_promoted(self):
  for q in [self.qp,self.qc]:
   r=q.query('skill',900)['result'];self.assertEqual(r['configuration']['attributes']['Prototype'],'58');self.assertEqual(r['accepted_readable']['status'],'Unknown')
   self.assertEqual(q.query('prototype',60)['result']['status'],'Unknown')
 def test_no_auto_name_mapping_for_possession_or_whole_game(self):
  for q in [self.qp,self.qc]:
   s=q.query('prototype',62)['result'];self.assertFalse(s['whole_game_verified']);self.assertFalse(s['formal_rule_status_modified']);self.assertIn('Unknown',str(s['specification']['possession_identity']))
 def test_query_scalar_bool_and_unknown_ID_refusal(self):
  for bad in [True,0,-1,'2201']:
   with self.assertRaises(NativeEvidenceError):self.domain.skill(bad,PACK,d.LIBRARY)
  self.assertEqual(self.qc.query('prototype',999999)['result']['status'],'Unknown')

if __name__=='__main__':unittest.main(verbosity=2)
