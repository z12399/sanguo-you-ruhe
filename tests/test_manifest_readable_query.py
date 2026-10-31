"""Pure typed per-manifest definition/ledger/query integration; no native execution."""
from copy import deepcopy,copy
from pathlib import Path
from hashlib import sha256
import json,sys,tempfile,unittest
R=Path(__file__).resolve().parents[1];O=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'src'))
from sanguo import manifest_domains as d
from sanguo import manifest_readable_query as qmod
from sanguo.game_catalog import GameCatalog,DEFAULT_MANIFEST,RUNTIME_MANIFEST
from sanguo.native_evidence import NativeEvidenceError
from sanguo.readable_query import ReadableGameQuery
from sanguo.data import load_dataset
DESC='models/prototype64-manifest-selection-0433-v1.json'
BIND='models/native-readable-query-bindings-20261101-v3.json'
PACK='dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149'
CACHE='ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf'

class PerManifestTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.descriptor=json.loads((R/DESC).read_bytes());cls.binding=json.loads((R/BIND).read_bytes())
  cls.spec=json.loads((R/cls.descriptor['source']['file']).read_bytes());cls.peer=json.loads((R/cls.descriptor['independent_review']['file']).read_bytes());cls.policy=json.loads((R/cls.descriptor['source_policy_evidence']['file']).read_bytes())
  cls.domain=d.load_c64_domains(R,DESC);cls.pack=GameCatalog(DEFAULT_MANIFEST,repo_root=R);cls.cache=GameCatalog(RUNTIME_MANIFEST,repo_root=R)
  cls.qp=qmod.ManifestReadableGameQuery(cls.pack,R,BIND);cls.qc=qmod.ManifestReadableGameQuery(cls.cache,R,BIND)
  cls.parent=ReadableGameQuery(cls.cache,R,'models/native-readable-query-bindings-20261101-v2.json')
  cls.protected={str(p):sha256(p.read_bytes()).hexdigest()for p in [R/'src/sanguo/readable_query.py',R/'src/sanguo/query.py',R/'src/sanguo/query_facade.py',R/'src/sanguo/native_evidence.py',R/'tests/test_readable_query.py',R/'docs/accepted-readable-query.md',R/'models/native-readable-query-bindings-20261101-v2.json',R/'models/prototype-readable-acceptance-20261101.json',R/'models/prototype-readable-acceptance-20261101-v3.json',R/'models/native-rule-subclauses-0433-20261101-v1.json',R/'models/saturday-boss-acquisition-20261101-v8.json',*(R/'data').rglob('*.json')]}
 @classmethod
 def tearDownClass(cls):
  assert all(sha256(Path(p).read_bytes()).hexdigest()==v for p,v in cls.protected.items())
 def make(self,spec=None,peer=None,policy=None):return d.ManifestDefinitionDomains(spec if spec is not None else self.spec,peer if peer is not None else self.peer,policy if policy is not None else self.policy,self.descriptor['configuration_manifests'])
 def temp_binding(self,value):
  return json.dumps(value,ensure_ascii=False,allow_nan=False).encode()
 def test_definition_counts_and_exact_catalogs(self):
  self.assertEqual(len(self.domain.index_ids),54)
  self.assertEqual(self.domain.validate_catalog(self.pack)['validated_rows'],52);self.assertEqual(self.domain.validate_catalog(self.cache)['validated_rows'],54)
  a=set(self.domain.domains[PACK]['selected_ids']);b=set(self.domain.domains[CACHE]['selected_ids']);self.assertEqual(b-a,{6623,7063});self.assertEqual(a-b,set())
 def test_untrimmed_spec_and_current_manifest_view(self):
  for digest,count in [(PACK,52),(CACHE,54)]:
   x=self.domain.prototype(digest,d.LIBRARY);self.assertEqual(x['full_specification'],self.spec);self.assertEqual(len(x['full_specification']['rows']),2);self.assertEqual(x['applicable_scope']['selected_skill_count'],count);self.assertEqual(x['applicable_scope']['family_index_union_count'],54);self.assertFalse(x['ledger_checked'])
 def test_cache_only_never_invented_for_packaged(self):
  for identifier in [6623,7063]:
   self.assertNotIn(str(identifier),self.pack.skills)
   p=self.qp.query('skill',identifier)['result'];self.assertEqual(p['status'],'Unknown');self.assertNotIn('configuration',p);self.assertEqual(p['accepted_readable']['status'],'Unknown');self.assertTrue(p['accepted_readable']['known_in_other_manifest'])
   c=self.qc.query('skill',identifier)['result'];self.assertEqual(c['accepted_readable']['status'],'accepted_readable');self.assertEqual(c['accepted_readable']['selected_definition']['attributes'],self.cache.skills[str(identifier)]['attributes'])
 def test_all_applicable_IDs_counts_union_and_Unknown_families(self):
  for q,count in [(self.qp,129),(self.qc,131)]:
   self.assertEqual(len(q.readable.known_skill_ids),131);self.assertEqual(len(q.readable.skills),count);self.assertEqual(len(q.readable.accepted),4)
   for identifier in q.readable.skills:self.assertEqual(q.query('skill',identifier)['result']['accepted_readable']['status'],'accepted_readable')
   unknown_ids=set(q.readable.families)-{55,64,206,207};self.assertEqual(len(unknown_ids),121)
   for prototype in unknown_ids:self.assertEqual(q.query('prototype',prototype)['result']['status'],'Unknown')
 def test_parent77_and_query3_remain_unchanged(self):
  self.assertEqual(len(self.parent.readable.skills),77);self.assertEqual(len(self.parent.readable.accepted),3);self.assertEqual(self.parent.query('prototype',64)['result']['status'],'Unknown')
  for kind,identifier in [('prototype',55),('prototype',206),('prototype',207),('skill',2063),('skill',91),('skill',2200)]:
   self.assertEqual(self.qc.query(kind,identifier)['result'],self.parent.query(kind,identifier)['result'])
  def without_acceptance(v):
   if isinstance(v,dict):return{k:without_acceptance(x)for k,x in v.items()if k!='accepted_readable'}
   if isinstance(v,list):return[without_acceptance(x)for x in v]
   return v
  self.assertEqual(without_acceptance(self.qc.query('card',65)['result']),without_acceptance(self.parent.query('card',65)['result']))
 def test_envelope_versions_and_no_global129_131_confusion(self):
  for q,count,manifest in [(self.qp,129,PACK),(self.qc,131,CACHE)]:
   a=q.query('prototype',64);r=a['result'];s=a['source_resolution'];self.assertEqual(s['accepted_readable_family_count'],4);self.assertEqual(s['parent_accepted_readable_family_count'],3);self.assertEqual(s['accepted_readable_SkillID_union_count'],131);self.assertEqual(s['applicable_accepted_readable_SkillID_count'],count);self.assertEqual(r['scope']['configuration_manifest']['sha256'],manifest);self.assertTrue(r['scope']['ledger_checked']);self.assertEqual(r['specification'],self.spec);self.assertFalse(a['whole_game_verified']);self.assertEqual(s['native_subclause_count_unchanged'],9)
 def test_domain_absent_or_aliased_manifest_fails_closed(self):
  for axis in ['missing','alias','label','profileduplicate']:
   s=deepcopy(self.spec)
   if axis=='missing':s['scope'].pop('per_manifest_selected_scope')
   elif axis=='alias':s['scope']['per_manifest_selected_scope']['0'*64]=s['scope']['per_manifest_selected_scope'].pop(PACK)
   elif axis=='label':s['rows'][0]['name']='runtime_candidate'
   else:s['rows'][1]=deepcopy(s['rows'][0])
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_ID_lists_counts_and_rows_cannot_trim_or_duplicate(self):
  for axis in ['duplicate','count','bool','trim','rowid','family']:
   s=deepcopy(self.spec)
   if axis=='duplicate':s['scope']['selected_skill_ids'].append(s['scope']['selected_skill_ids'][0])
   elif axis=='count':s['scope']['selected_skill_count']=52
   elif axis=='bool':s['scope']['selected_skill_ids'][0]=True
   elif axis=='trim':s['scope']['per_manifest_selected_scope'][CACHE]['selected_skill_ids'].remove(6623)
   elif axis=='rowid':s['rows'][0]['selected_rows'][0]['attributes']['ID']='0412'
   else:s['rows'][0]['selected_rows'][0]['attributes']['Prototype']='55'
   with self.assertRaises(NativeEvidenceError):self.make(spec=s)
 def test_catalog_attrs_param_value_order_and_ID_injection_rejected(self):
  for axis in ['attrs','value','order','injection','remove']:
   c=copy(self.pack);c.skills=deepcopy(c.skills)
   if axis=='attrs':c.skills['412']['attributes']['Summon']='1'
   elif axis=='value':c.skills['412']['children'][0]['attributes']['Value']='999'
   elif axis=='order':c.skills['412']['children'].reverse()
   elif axis=='injection':c.skills['6623']=deepcopy(self.cache.skills['6623'])
   else:c.skills.pop('412')
   with self.assertRaises(NativeEvidenceError):self.domain.validate_catalog(c)
   with self.assertRaises(NativeEvidenceError):qmod.ManifestReadableGameQuery(c,R,BIND)
 def test_exact_peer_schema_and_scope_not_inferred(self):
  for axis in ['kind','status','flag','criterion','blocker','scope']:
   p=deepcopy(self.peer)
   if axis=='kind':p['kind']='another schema'
   elif axis=='status':p['status']='PASS_PARTIAL'
   elif axis=='flag':p['full_selected_scope_accepted']=False
   elif axis=='criterion':next(iter(p['criteria'].values()))['status']='partial'
   elif axis=='blocker':next(iter(p['criteria'].values()))['remaining_blockers']=['x']
   else:p['selected_manifest_domain']['per_manifest'][0]['selected_skill_count']=54
   with self.assertRaises(NativeEvidenceError):self.make(peer=p)
 def test_library_policy_required_no_constant_fallback(self):
  for axis in ['missing','sha','bytes']:
   p=deepcopy(self.policy)
   if axis=='missing':p['source_policy'].pop('library')
   elif axis=='sha':p['source_policy']['library']['sha256']='0'*64
   else:p['source_policy']['library']['bytes']=0
   with self.assertRaises(NativeEvidenceError):self.make(policy=p)
  self.assertFalse(self.policy['full_spec_accepted'])
 def test_other_manifest_or_ELF_is_Unknown_not_selected_fallback(self):
  for axis in ['manifest','ELF']:
   c=copy(self.cache)
   if axis=='manifest':c.provenance=deepcopy(c.provenance);c.provenance['manifest_sha256']='0'*64
   else:c.native=deepcopy(c.native);c.native['source']['lib_sha256']='0'*64
   self.assertEqual(self.domain.applicability(c.provenance['manifest_sha256'],c.native['source']['lib_sha256'])['status'],'Unknown')
   reason='unsupported_configuration_snapshot'if axis=='manifest'else'catalog_native_library_scope_mismatch'
   with self.assertRaisesRegex(NativeEvidenceError,reason):qmod.ManifestReadableGameQuery(c,R,BIND)
 def test_descriptor_source_policy_and_hash_tamper_refused(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as temp:
   p=Path(temp)/'descriptor.json'
   for axis in ['source','review','policy','extra']:
    v=deepcopy(self.descriptor)
    if axis=='source':v['source']['sha256']='0'*64
    elif axis=='review':v['independent_review']['sha256']='0'*64
    elif axis=='policy':v['source_policy_evidence']=deepcopy(v['independent_review'])
    else:v['unknown']=1
    p.write_bytes(self.temp_binding(v))
    with self.assertRaises(NativeEvidenceError):d.load_c64_domains(R,p.relative_to(R).as_posix())
 def test_mode_registry_parent_and_unknown_family_refused(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as temp:
   p=Path(temp)/'binding.json'
   for axis in ['mode','prototype','pins','duplicate','parentrecursive']:
    v=deepcopy(self.binding)
    if axis=='mode':v['additional_families'][0]['selection_mode']='guess_uniform'
    elif axis=='prototype':v['additional_families'][0]['prototype']=240
    elif axis=='pins':v['implementation_parent_sources']=[]
    elif axis=='duplicate':v['additional_families']*=2
    else:v['parent_query_bindings']={'file':BIND,'bytes':(R/BIND).stat().st_size,'sha256':sha256((R/BIND).read_bytes()).hexdigest()}
    p.write_bytes(self.temp_binding(v))
    with self.assertRaises(NativeEvidenceError):qmod.ManifestReadableGameQuery(self.cache,R,p.relative_to(R).as_posix())
 def test_ledger_other_families_and_C64_index_must_match(self):
  ledger=json.loads((R/self.binding['ledger']['file']).read_bytes());addition=self.qc.readable.additions
  for axis in ['parentfamily','index','criteria','count']:
   x=deepcopy(ledger)
   if axis=='parentfamily':next(f for f in x['families']if f['prototype']==55)['spec_status']='partial'
   elif axis=='index':next(f for f in x['families']if f['prototype']==64)['selected_skill_ids'].remove(6623)
   elif axis=='criteria':next(iter(next(f for f in x['families']if f['prototype']==64)['criteria'].values()))['status']='partial'
   else:x['counts']['full_family_accepted']=3
   with self.assertRaises(NativeEvidenceError):qmod.CombinedReadableIndex(self.qc.parent_readable,x,addition,self.cache)
 def test_return_mutation_and_noncanonical_query_inputs(self):
  x=self.qp.query('prototype',64);x['result']['specification']['rows'][0]['selected_rows'].clear();x['result']['applicable_selected_scope']['selected_skill_ids'].clear()
  self.assertEqual(self.qp.query('prototype',64)['result']['applicable_selected_scope']['selected_skill_count'],52);self.assertEqual(len(self.qp.query('prototype',64)['result']['specification']['rows'][0]['selected_rows']),52)
  for value in [True,64.0,'64',0,-1]:
   with self.assertRaises(NativeEvidenceError):self.qc.query('prototype',value)
  for kind in ['prototype','skill']:
   with self.assertRaises(NativeEvidenceError):self.qc.query(kind,64,star=1)
 def test_additional_ledger_full_spec_ref_must_match_binding_exactly(self):
  ledger=json.loads((R/self.binding['ledger']['file']).read_bytes());addition=self.qc.readable.additions
  for axis in ['file','bytes','sha256','missing','extra','wrongtype']:
   value=deepcopy(ledger);family=next(f for f in value['families']if f['prototype']==64)
   if axis=='file':family['accepted_full_spec']['file']='models/not-the-bound-C64-source.json'
   elif axis=='bytes':family['accepted_full_spec']['bytes']+=1
   elif axis=='sha256':family['accepted_full_spec']['sha256']='0'*64
   elif axis=='missing':family.pop('accepted_full_spec')
   elif axis=='extra':family['accepted_full_spec']['unbound_extra']=True
   else:family['accepted_full_spec']='not_a_ref'
   with self.assertRaisesRegex(NativeEvidenceError,'additional_ledger_full_spec_ref_mismatch'):
    qmod.CombinedReadableIndex(self.qc.parent_readable,value,addition,self.cache)
 def test_parent_v8_nine_and_formal29_statuses_preserved(self):
  self.assertEqual(len(self.qc.layer.subclauses),9);data=load_dataset(R/'data');self.assertEqual(len(data['rules']),29);self.assertTrue(all(x['status']=='Unknown'and x['value']is None for x in data['rules']))
  self.assertEqual(self.qc.query('skill',900)['result']['configuration']['attributes']['Prototype'],'58');self.assertEqual(self.qc.query('skill',900)['result']['accepted_readable']['status'],'Unknown');self.assertEqual(self.qc.query('skill',2200)['result']['accepted_readable']['status'],'Unknown')
  rewards=self.qc.query('card',65)['result']['acquisition']['observed_typed_current_view_rewards'];self.assertEqual([(x['reward']['domain'],x['reward']['count'])for x in rewards if x['mode_raw']==1],[('CardPiece',10)])

if __name__=='__main__':unittest.main(verbosity=2)
