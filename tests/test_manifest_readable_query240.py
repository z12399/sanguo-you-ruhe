"""Pure exact-domain and five-family registry tests, not native battle tests."""
from copy import deepcopy,copy
from hashlib import sha256
import json,sys,tempfile,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from sanguo import manifest_domains as d
from sanguo import manifest_readable_query as qmod
from sanguo.game_catalog import GameCatalog,DEFAULT_MANIFEST,RUNTIME_MANIFEST
from sanguo.manifest_readable_query import ManifestReadableGameQuery as Query4
from sanguo.native_evidence import NativeEvidenceError
from sanguo.data import load_dataset
BIND='models/native-readable-query-bindings-20261101-v4.json'
PACK,CACHE=list(d.PROFILES)

class Query5Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.binding=json.loads((R/BIND).read_bytes());cls.item=cls.binding['additional_families'][1]
  cls.spec=json.loads((R/cls.item['source']['file']).read_bytes());cls.peer=json.loads((R/cls.item['independent_review']['file']).read_bytes())
  cls.domain=d.c240_domains_from_descriptor(R,{'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**cls.item})
  cls.pack=GameCatalog(DEFAULT_MANIFEST,repo_root=R);cls.cache=GameCatalog(RUNTIME_MANIFEST,repo_root=R)
  cls.qp=qmod.ManifestReadableGameQuery(cls.pack,R,BIND);cls.qc=qmod.ManifestReadableGameQuery(cls.cache,R,BIND)
  cls.old=Query4(cls.cache,R,'models/native-readable-query-bindings-20261101-v3.json')
  cls.protected={str(R/x):sha256((R/x).read_bytes()).hexdigest()for x in ['src/sanguo/readable_query.py','src/sanguo/manifest_domains.py','src/sanguo/manifest_readable_query.py','src/sanguo/query.py','tests/test_manifest_readable_query.py','models/native-readable-query-bindings-20261101-v2.json','models/native-readable-query-bindings-20261101-v3.json','models/prototype-readable-acceptance-20261101.json','models/prototype-readable-acceptance-20261101-v4.json','models/prototype-readable-acceptance-20261101-v5.json']}
 @classmethod
 def tearDownClass(cls):
  assert all(sha256(Path(p).read_bytes()).hexdigest()==h for p,h in cls.protected.items())
 def make(self,spec=None,peer=None,policy=None,refs=None):
  s=self.spec if spec is None else spec
  return d.C240DefinitionDomains(s,self.peer if peer is None else peer,s if policy is None else policy,self.item['configuration_manifests']if refs is None else refs)
 def test_all133_135_and120Unknown(self):
  for q,count in [(self.qp,133),(self.qc,135)]:
   self.assertEqual(len(q.readable.accepted),5);self.assertEqual(len(q.readable.known_skill_ids),135);self.assertEqual(len(q.readable.skills),count)
   for identifier in q.readable.skills:self.assertEqual(q.query('skill',identifier)['result']['accepted_readable']['status'],'accepted_readable')
   unknown=set(q.readable.families)-{55,64,206,207,240};self.assertEqual(len(unknown),120)
   for prototype in unknown:self.assertEqual(q.query('prototype',prototype)['result']['status'],'Unknown')
 def test_original_four_raw_rows_and_empty_hidden_Name(self):
  self.assertEqual(self.domain.index_ids,[176,2200,3221,6756])
  for q in [self.qp,self.qc]:
   result=q.query('prototype',240)['result'];self.assertEqual(result['specification'],self.spec);self.assertEqual(result['applicable_selected_scope']['selected_skill_count'],4)
   for row in self.spec['scope']['manifests']:
    self.assertEqual(len(row['raw_selected_rows_unchanged']),4)
   raw=next(x for g in self.spec['scope']['manifests']if g['manifest']['sha256']==q.catalog.provenance['manifest_sha256'] for x in g['raw_selected_rows_unchanged']if x['id']=='3221');value=q.query('skill',3221)['result']['accepted_readable']['selected_definition']
   self.assertEqual({k:v for k,v in value.items()if k not in {'skill_id','raw_children','ordered_param_nodes'}},raw)
   self.assertEqual(value['attributes']['Name'],'');self.assertEqual(value['attributes']['NE'],'豪气');self.assertEqual(value['params'],{})
 def test_240_four_IDs_each_manifest_exact_catalog_and_policy(self):
  for q,catalog in [(self.qp,self.pack),(self.qc,self.cache)]:
   self.assertEqual(self.domain.validate_catalog(catalog)['validated_rows'],4)
   for identifier in self.domain.index_ids:
    x=q.query('skill',identifier)['result']['accepted_readable'];self.assertEqual(x['prototype'],240);self.assertTrue(x['scope']['ledger_checked']);self.assertEqual(x['selected_definition']['attributes'],catalog.skills[str(identifier)]['attributes']);self.assertEqual(x['selected_definition']['children'],catalog.skills[str(identifier)]['children']);self.assertEqual(x['source_policy_evidence'],self.item['source'])
 def test_64_52_54_cache_only_and_parent3_preserved(self):
  self.assertEqual(self.qc.manifest_extension_bindings['parent_query_bindings'],self.old.manifest_extension_bindings['parent_query_bindings'])
  self.assertEqual(self.qc.manifest_extension_bindings['additional_families'][0],self.old.manifest_extension_bindings['additional_families'][0])
  for q,n in [(self.qp,52),(self.qc,54)]:self.assertEqual(q.query('prototype',64)['result']['applicable_selected_scope']['selected_skill_count'],n)
  for identifier in [6623,7063]:
   value=self.qp.query('skill',identifier)['result'];self.assertEqual(value['status'],'Unknown');self.assertNotIn('configuration',value);self.assertEqual(value['accepted_readable']['status'],'Unknown');self.assertEqual(self.qc.query('skill',identifier)['result']['accepted_readable']['status'],'accepted_readable')
  for kind,identifier in [('prototype',55),('prototype',64),('prototype',206),('prototype',207),('skill',91),('skill',2282)]:self.assertEqual(self.qc.query(kind,identifier)['result'],self.old.query(kind,identifier)['result'])
 def test_embedded_ELF_no_policy_or_scope_fallback(self):
  for axis in ['noELF','wrongELF','wrongpolicy','partial']:
   s=deepcopy(self.spec);p=None
   if axis=='noELF':s['scope'].pop('native_ELF_sha256')
   elif axis=='wrongELF':s['scope']['native_ELF_sha256']='0'*64
   elif axis=='wrongpolicy':p={'source_policy':{'library':{'sha256':d.LIBRARY}}}
   else:s['full_spec_accepted']=False
   with self.assertRaises(NativeEvidenceError):self.make(spec=s,policy=p)
 def test_exact_C240_peer_and_criteria_not_C64_or_partial(self):
  for axis in ['kind','status','proto','flag','key','criterion','blocker','profile']:
   p=deepcopy(self.peer)
   if axis=='kind':p['kind']='independent_C64_complete_selected52_54_twelve_criteria_full_acceptance'
   elif axis=='status':p['status']='PASS_PARTIAL'
   elif axis=='proto':p['prototype']='240'
   elif axis=='flag':p['full_selected_scope_accepted']=False
   elif axis=='key':p['criteria']['unknown']=p['criteria'].pop(next(iter(p['criteria'])))
   elif axis=='criterion':next(iter(p['criteria'].values()))['status']='partial'
   elif axis=='blocker':next(iter(p['criteria'].values()))['remaining_blockers']=['x']
   else:p['selected_manifest_domain'][1]['profile']='runtime_candidate'
   with self.assertRaises(NativeEvidenceError):self.make(peer=p)
 def test_both_manifest_profiles_required_no_union_fallback(self):
  for axis in ['missing','duplicate','count','IDs','Name','main']:
   s=deepcopy(self.spec)
   if axis=='missing':s['scope']['manifests'].pop()
   elif axis=='duplicate':s['scope']['manifests'][1]=deepcopy(s['scope']['manifests'][0])
   elif axis=='count':s['scope']['runtime_selected_count']=3
   elif axis=='IDs':s['scope']['manifests'][1]['selected_skill_ids'].pop()
   elif axis=='Name':s['scope']['manifests'][1]['profile']='cache'
   else:s['scope']['manifest']=deepcopy(s['scope']['manifests'][0]['manifest'])
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_raw_id_prototype_params_children_flags_and_aliases(self):
  for axis in ['leading0','unicode','idtype','proto','attrID','params','children','condition','alias']:
   s=deepcopy(self.spec);x=s['scope']['manifests'][0]['raw_selected_rows_unchanged'][0]
   if axis=='leading0':x['id']='0176'
   elif axis=='unicode':x['id']='１７６'
   elif axis=='idtype':x['id']=176
   elif axis=='proto':x['prototype']=240
   elif axis=='attrID':x['attributes']['ID']='999'
   elif axis=='params':x['params']={'param1':1}
   elif axis=='children':x['children']=[{'tag':'param1','attributes':{'Value':'1'}}]
   elif axis=='condition':x['attributes']['Condition']='a1'
   else:x['skill_id']=176
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_catalog_full_set_attr_and_order_guard(self):
  for axis in ['attr','children','source','remove','add']:
   c=copy(self.cache);c.skills=deepcopy(c.skills)
   if axis=='attr':c.skills['176']['attributes']['Name']='not-same-source'
   elif axis=='children':c.skills['176']['children']=[{'tag':'param1','attributes':{'Value':'1'}}]
   elif axis=='source':c.skills['176']['source']['node_path']='/wrong-version-node[1]'
   elif axis=='remove':c.skills.pop('2200')
   else:c.skills['1234567']=deepcopy(c.skills['176'])
   with self.assertRaises(NativeEvidenceError):self.domain.validate_catalog(c)
   with self.assertRaises(NativeEvidenceError):qmod.ManifestReadableGameQuery(c,R,BIND)
 def test_generic_complete_ref_guard_applies_to_both_additions(self):
  ledger=json.loads((R/self.binding['ledger']['file']).read_bytes())
  for prototype in [64,240]:
   for axis in ['sha256','bytes','file','missing','extra']:
    value=deepcopy(ledger);f=next(f for f in value['families']if f['prototype']==prototype)
    if axis=='missing':f.pop('accepted_full_spec')
    elif axis=='extra':f['accepted_full_spec']['extra']=True
    elif axis=='bytes':f['accepted_full_spec']['bytes']+=1
    else:f['accepted_full_spec'][axis]='0'*64
    with self.assertRaisesRegex(NativeEvidenceError,'additional_ledger_full_spec_ref_mismatch'):qmod.CombinedReadableIndex(self.qc.parent_readable,value,self.qc.readable.additions,self.cache)
 def test_only_two_additions_others_and_fullcount_cannot_change(self):
  ledger=json.loads((R/self.binding['ledger']['file']).read_bytes())
  for axis in ['parent','count','index','criterion']:
   x=deepcopy(ledger)
   if axis=='parent':next(f for f in x['families']if f['prototype']==55)['full_spec_accepted']=False
   elif axis=='count':x['counts']['full_family_accepted']=4
   elif axis=='index':next(f for f in x['families']if f['prototype']==240)['selected_skill_ids'].append(999)
   else:next(iter(next(f for f in x['families']if f['prototype']==240)['criteria'].values()))['status']='Unknown'
   with self.assertRaises(NativeEvidenceError):qmod.CombinedReadableIndex(self.qc.parent_readable,x,self.qc.readable.additions,self.cache)
 def test_unknown_mode_unhashable_mode_family_recursive_parent_refused(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as temp:
   p=Path(temp)/'binding.json'
   for axis in ['mode','unhashable','wrongfamily','recursive','dupe']:
    b=deepcopy(self.binding)
    if axis=='mode':b['additional_families'][1]['selection_mode']='infer'
    elif axis=='unhashable':b['additional_families'][1]['selection_mode']={'unexpected':1}
    elif axis=='wrongfamily':b['additional_families'][1]['prototype']=62
    elif axis=='dupe':b['additional_families'].append(deepcopy(b['additional_families'][1]))
    else:b['parent_query_bindings']={'file':BIND,'bytes':(R/BIND).stat().st_size,'sha256':sha256((R/BIND).read_bytes()).hexdigest()}
    p.write_text(json.dumps(b),encoding='utf-8')
    with self.assertRaises(NativeEvidenceError):qmod.ManifestReadableGameQuery(self.cache,R,p.relative_to(R).as_posix())
 def test_descriptor_hash_and_full_predecessor_link_required(self):
  descriptor={'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**deepcopy(self.item)}
  for axis in ['wrongmode','wrongproto','policyref','hash','extra']:
   x=deepcopy(descriptor)
   if axis=='wrongmode':x['selection_mode']=d.MODE
   elif axis=='wrongproto':x['prototype']=64
   elif axis=='policyref':x['source_policy_evidence']=deepcopy(self.binding['additional_families'][0]['source_policy_evidence'])
   elif axis=='hash':x['independent_review']['sha256']='0'*64
   else:x['unexpected']=1
   with self.assertRaises(NativeEvidenceError):d.c240_domains_from_descriptor(R,x)
 def test_source_predecessor_and_acceptance_proof_negative(self):
  descriptor={'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**deepcopy(self.item)}
  with tempfile.TemporaryDirectory(dir=R/'outputs')as temp:
   p=Path(temp)/'spec.json'
   for axis in ['acceptflag','peerhash','prior','closureref']:
    spec=deepcopy(self.spec)
    if axis=='acceptflag':spec['acceptance']['full_selected_family_accepted']=False
    elif axis=='peerhash':spec['acceptance']['independent_peer']['sha256']='0'*64
    elif axis=='prior':spec['acceptance']['prior_immutable_pending_spec']['sha256']='0'*64
    else:spec['source_refs']=None
    raw=(json.dumps(spec,ensure_ascii=False)+'\n').encode();p.write_bytes(raw);x=deepcopy(descriptor);x['source']={'file':p.relative_to(R).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()};x['source_policy_evidence']=deepcopy(x['source'])
    with self.assertRaises(NativeEvidenceError):d.c240_domains_from_descriptor(R,x)
 def test_other_version_ELF_input_mutation_and_parent_data(self):
  self.assertEqual(self.domain.applicability('0'*64,d.LIBRARY)['status'],'Unknown');self.assertEqual(self.domain.applicability(CACHE,'0'*64)['status'],'Unknown')
  value=self.qc.query('prototype',240);value['result']['specification']['rows'].clear();self.assertEqual(len(self.qc.query('prototype',240)['result']['specification']['rows']),4)
  data=load_dataset(R/'data');self.assertEqual(len(data['rules']),29);self.assertTrue(all(x['status']=='Unknown'and x['value']is None for x in data['rules']));self.assertEqual(len(self.qc.layer.subclauses),9)
  self.assertEqual(self.qc.query('skill',900)['result']['configuration']['attributes']['Prototype'],'58');self.assertEqual(self.qc.query('prototype',62)['result']['status'],'Unknown')
  def strip(v):
   if isinstance(v,dict):return{k:strip(x)for k,x in v.items()if k!='accepted_readable'}
   if isinstance(v,list):return[strip(x)for x in v]
   return v
  self.assertEqual(strip(self.qc.query('card',13)['result']),strip(self.old.query('card',13)['result']))

if __name__=='__main__':unittest.main(verbosity=2)
