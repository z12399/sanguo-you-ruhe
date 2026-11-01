# Current C11 application source-only rebind. No result from a prior source epoch is relabelled.
"""Formal-purpose C9 source tests. Do not execute before root's exact formal copy."""
from copy import deepcopy
from contextlib import redirect_stdout
from hashlib import sha256
import io,json
from pathlib import Path
import sys,tempfile,unittest
from unittest.mock import patch

H=Path(__file__).resolve().parent;R=H.parent
sys.path[:0]=[str(R/'src'),str(H)]
from sanguo import manifest_domains as domains
from sanguo.application_query import ApplicationQuery
from sanguo.query import main as cli
from sanguo.manifest_readable_query import ManifestReadableGameQuery as HistoricalReadableQuery,CombinedReadableIndex
from sanguo.observed_player_inputs import ObservedPlayerInputs as HistoricalProvider
from sanguo.game_catalog import GameCatalog


class Query9Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.spec=json.loads((R/'models/prototype203-readable-spec-0433-v1.json').read_bytes())
  cls.peer=json.loads((R/'evidence/native-prototype203-full-selected-review-20261101.json').read_bytes())
  cls.binding=json.loads((R/'models/native-readable-query-bindings-20261101-v9.json').read_bytes())
  cls.groups=cls.spec['scope']['manifests'];cls.manifests=[g['manifest']for g in cls.groups]
  cls.catalogs=[GameCatalog(p['file'],repo_root=R)for p in cls.manifests]
  cls.queries=[ApplicationQuery(c,R,'models/observed-player-inputs-bindings-20261101-v6.json')for c in cls.catalogs]
  cls.ledger=deepcopy(cls.queries[0].base.readable.ledger)  # Exact current C11 registry-negative input.
  cls.original=[HistoricalReadableQuery(c,R,'models/native-readable-query-bindings-20261101-v7.json')for c in cls.catalogs]
  cls.provider=HistoricalProvider(R,json.loads((R/'models/observed-player-inputs-bindings-20261101-v3.json').read_bytes()))

 def domain(self,spec=None,peer=None,policy=None,manifests=None):
  source=self.spec if spec is None else spec
  return domains.C203DefinitionDomains(source,self.peer if peer is None else peer,source if policy is None else policy,self.manifests if manifests is None else manifests)

 def descriptor(self):
  item=deepcopy(next(x for x in self.binding['additional_families']if x['prototype']==203))
  return {'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**item}

 def changed_raw(self,change):
  spec=deepcopy(self.spec);change(spec['scope']['manifests'][0]['raw_selected_rows_unchanged'])
  spec['rows']=deepcopy(spec['scope']['manifests'][0]['raw_selected_rows_unchanged']);return spec

 def test_current_C11_counts307_310_union311_and_eleven_families(self):
  for query,count in zip(self.queries,(307,310)):
   answer=query.query('prototype',203)
   self.assertEqual(answer['source_resolution']['accepted_readable_family_count'],11)
   self.assertEqual(answer['source_resolution']['applicable_accepted_readable_SkillID_count'],count)
   self.assertEqual(answer['source_resolution']['accepted_readable_SkillID_union_count'],311)
   self.assertEqual(answer['source_resolution']['native_subclause_count_unchanged'],9)

 def test_full_source_and_all55_ordered_original_definitions(self):
  for query,group in zip(self.queries,self.groups):
   result=query.query('prototype',203)['result'];self.assertEqual(result['specification'],self.spec)
   self.assertEqual(result['scope']['selected_skill_count'],group['selected_count'])
   self.assertEqual(result['scope']['selected_skill_ids'],group['selected_skill_ids'])
   for original in group['raw_selected_rows_unchanged']:
    row=query.query('skill',int(original['id']))['result']['accepted_readable']['selected_definition']
    for key in('id','attributes','children','source'):self.assertEqual(row[key],original[key])
    self.assertEqual(row['ordered_param_nodes'],original['children']);self.assertNotIn('params',row)

 def test_single_param14_literals_sealed_names_are_not_noop(self):
  domain=self.domain()
  for digest,current in domain.domains.items():
   values=[]
   for row in current['rows'].values():
    self.assertEqual([c['tag']for c in row['children']],['param1'])
    self.assertTrue(all(row['attributes'][k]==''for k in('Condition','ConditionStar','Summon')))
    values.append(int(row['children'][0]['attributes']['Value']))
   self.assertEqual(sorted(set(values)),[1,10,15,20,25,30,40,50,60,70,80,90,95,100])
   self.assertEqual(domain.skill(650,digest,domains.LIBRARY)['selected_definition']['children'][0]['attributes']['Value'],'1')

 def test_6300_packaccepted203_cache93_stays_Unknown_null(self):
  pack,cache=self.queries
  self.assertEqual(pack.query('skill',6300)['result']['accepted_readable']['prototype'],203)
  self.assertEqual(pack.query('skill',6300)['result']['configuration']['attributes']['Prototype'],'203')
  unknown=cache.query('skill',6300)['result']['accepted_readable']
  self.assertEqual(unknown,self.original[1].query('skill',6300)['result']['accepted_readable'])
  self.assertEqual(unknown['status'],'Unknown');self.assertIsNone(unknown['value'])
  self.assertEqual(cache.query('skill',6300)['result']['configuration']['attributes']['Prototype'],'93')
  self.assertEqual(self.original[0].query('skill',6300)['result']['accepted_readable']['status'],'Unknown')
  versioned=self.domain().skill(6300,self.manifests[1]['sha256'],domains.LIBRARY)
  self.assertEqual(versioned['status'],'Unknown');self.assertTrue(versioned['known_in_other_manifest'])

 def test_755_Unknown_object_and_shadow900_not_promoted(self):
  for current,old,catalog in zip(self.queries,self.original,self.catalogs):
   unknown=current.query('skill',755)['result']['accepted_readable']
   self.assertEqual(unknown,old.query('skill',755)['result']['accepted_readable'])
   self.assertEqual(unknown['status'],'Unknown');self.assertIsNone(unknown['value'])
   self.assertEqual(catalog.skill(900)['attributes']['Prototype'],'58')
   self.assertEqual(current.query('prototype',93)['result']['status'],'Unknown')
   self.assertEqual(len(current.base.readable.families)-len(current.base.readable.accepted),114)

 def test_original_eight_accepted_prototype_payloads_are_equal(self):
  for current,old in zip(self.queries,self.original):
   for prototype in(40,55,62,64,206,207,240,334):
    self.assertEqual(current.query('prototype',prototype)['result'],old.query('prototype',prototype)['result'])

 def test338_cost_327_acquisitionv8_and_29Unknown_stay_sourcebound(self):
  for current,old,catalog in zip(self.queries,self.original,self.catalogs):
   self.assertEqual(current.query('card',65,star=5)['result']['observed_current_cost'],self.provider.card(catalog,65))
   self.assertEqual(current.query('player_constraints','standard')['result'],self.provider.constraints(catalog,'standard'))
   self.assertEqual(current.query('card',65,star=5)['result']['acquisition'],old.query('card',65,star=5)['result']['acquisition'])
   self.assertEqual(len(current.base.owned['cards']),327)
   self.assertEqual(current.query('rule','rule:victory')['result'],old.query('rule','rule:victory')['result'])

 def test_third_manifest_ELF_and_duplicate_manifest_rejected(self):
  d=self.domain();self.assertEqual(d.prototype('0'*64,domains.LIBRARY)['status'],'Unknown')
  self.assertEqual(d.prototype(self.manifests[0]['sha256'],'0'*64)['status'],'Unknown')
  with self.assertRaises(ValueError):self.domain(manifests=self.manifests+[deepcopy(self.manifests[0])])

 def test_peer_full_flags_ELF_profile_IDs_and_blockers_rejected(self):
  for key,value in[('verdict','CONSTRUCTOR_ONLY'),('prototype',334),('full_spec_accepted_by_this_independent_review',False),
    ('native_ELF_sha256','0'*64),('blocking_findings',['open']),('remaining_selected_scope_blockers',['open']),
    ('full_selected_family_numerator_increment_approved',True)]:
   peer=deepcopy(self.peer);peer[key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):self.domain(peer=peer)
  peer=deepcopy(self.peer);peer['profiles'][1]['exact_selected_skill_IDs'].append(6300);peer['profiles'][1]['selected_count']=28
  with self.assertRaises(ValueError):self.domain(peer=peer)

 def test_nonmissing_exact009_lineage_no_None_equality_fallback(self):
  original=self.spec['accepted_derivation'];self.assertTrue(domains.c203_pending_lineage(original,self.peer))
  for mode in('missing3','nonref','missinghash','boolsize','floatsize','allwrong','mismatch','extra'):
   metadata=deepcopy(original);peer=deepcopy(self.peer)
   if mode=='missing3':
    peer.pop('subject_spec');metadata.pop('prior_pending_spec');metadata.pop('peer_subject_spec_not_relabelled')
   elif mode=='nonref':peer['subject_spec']='not-ref'
   elif mode=='missinghash':peer['subject_spec'].pop('sha256')
   elif mode=='boolsize':peer['subject_spec']['bytes']=True
   elif mode=='floatsize':peer['subject_spec']['bytes']=187626.0
   elif mode=='allwrong':
    peer['subject_spec']['sha256']='0'*64
    metadata['prior_pending_spec']=deepcopy(peer['subject_spec']);metadata['peer_subject_spec_not_relabelled']=deepcopy(peer['subject_spec'])
   elif mode=='mismatch':metadata['prior_pending_spec']['file']='outputs/other/spec009.public.json'
   else:peer['subject_spec']['extra']='not exact'
   with self.subTest(mode=mode):self.assertFalse(domains.c203_pending_lineage(metadata,peer))

 def test_all_twelve_spec_and_peer_reason_assessments_required(self):
  for mode in('missing','flag','remaining','reason'):
   peer=deepcopy(self.peer);key=next(iter(peer['criteria_assessments']))
   if mode=='missing':peer['criteria_assessments'].pop(key)
   elif mode=='flag':peer['criteria_assessments'][key]['accepted_for_declared_selected_scope']=False
   elif mode=='remaining':peer['criteria_assessments'][key]['remaining']=['open']
   else:peer['criteria_assessments'][key]['reason']=''
   with self.assertRaises(ValueError):self.domain(peer=peer)
  for mode in('flag','status','criterion'):
   spec=deepcopy(self.spec)
   if mode=='flag':spec['full_spec_accepted']=False
   elif mode=='status':spec['spec_status']='partial'
   else:spec['criteria'].pop(next(iter(spec['criteria'])))
   with self.assertRaises(ValueError):self.domain(spec=spec)

 def test_raw_identity_complete_attrs_condition_and_single_param_rejected(self):
  for mode in('id','attrsID','proto','inventedparams','emptychildren','extraParam','noncanonical','outside14','Condition','source'):
   def change(rows):
    row=rows[0]
    if mode=='id':row['id']='051'
    elif mode=='attrsID':row['attributes']['ID']='52'
    elif mode=='proto':row['attributes']['Prototype']='93'
    elif mode=='inventedparams':row['params']={}
    elif mode=='emptychildren':row['children']=[]
    elif mode=='extraParam':row['children'].append({'tag':'param2','attributes':{'Value':'1'}})
    elif mode=='noncanonical':row['children'][0]['attributes']['Value']='020'
    elif mode=='outside14':row['children'][0]['attributes']['Value']='21'
    elif mode=='Condition':row['attributes']['Condition']='a23'
    else:row['source']['member']='other.xml'
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.domain(spec=self.changed_raw(change))

 def test_order_duplicate_profile_and_pack_toprows_not_cache_fallback(self):
  for mode in('reverse','duplicate','scope','toprows'):
   spec=deepcopy(self.spec)
   if mode=='reverse':spec=self.changed_raw(lambda rows:rows.reverse())
   elif mode=='duplicate':spec=self.changed_raw(lambda rows:rows.__setitem__(1,deepcopy(rows[0])))
   elif mode=='scope':spec['scope']['manifests'].pop()
   else:spec['rows']=deepcopy(spec['scope']['manifests'][1]['raw_selected_rows_unchanged'])
   with self.assertRaises(ValueError):self.domain(spec=spec)

 def test_catalog_Description_source_and_valid_p1_tamper_not_just_shape(self):
  for mode in('Description','source','validDifferentP1'):
   def change(rows):
    if mode=='Description':rows[0]['attributes']['Description']='unbound text'
    elif mode=='source':rows[0]['source']['node_path']='/other[1]'
    else:rows[0]['children'][0]['attributes']['Value']='25'
   with self.assertRaises(ValueError):self.domain(spec=self.changed_raw(change)).validate_catalog(self.catalogs[0])

 def test_policy_descriptor_hash_and_full_ledger_ref_guard(self):
  policy=deepcopy(self.spec);policy['schema_version']='wrong'
  with self.assertRaises(ValueError):self.domain(policy=policy)
  descriptor=self.descriptor();descriptor['source']['sha256']='0'*64;descriptor['source_policy_evidence']=deepcopy(descriptor['source'])
  with self.assertRaises(ValueError):domains.c203_domains_from_descriptor(R,descriptor)
  query=self.queries[0].base;ledger=deepcopy(self.ledger)
  next(row for row in ledger['families']if row['prototype']==203)['accepted_full_spec']['sha256']='0'*64
  with self.assertRaises(ValueError):type(query.readable)(query.parent_readable,ledger,query.readable.additions,self.catalogs[0])

 def test_complete_C8_prefix_and_old_whole_outer_v3_rejects(self):
  raw=(R/'src/sanguo/manifest_domains.py').read_bytes()
  self.assertEqual((len(raw[:64565]),sha256(raw[:64565]).hexdigest()),(64565,'c7be7c4094eedcfc66bdf94233e3a2c15e1821ad5ffdea7c691cef81a4b4e1bd'))
  with self.assertRaisesRegex(ValueError,'^observed_application_implementation_pin_set$'):
   ApplicationQuery(self.catalogs[0],R,'models/observed-player-inputs-bindings-20261101-v3.json')

 def test_private_binding_guard_before_any_read(self):
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must not read')):
   with self.assertRaises(ValueError):ApplicationQuery(self.catalogs[0],R,'outputs/private/binding.json')

 def test_CLI_refuses_overwrite_data_and_unusedstar(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as folder:
   target=Path(folder)/'existing.json';target.write_bytes(b'retained')
   for argv in(['skill','51','--output',str(target)],['skill','51','--output',str(R/'data/query9-must-not-write.json')],['prototype','203','--star','1']):
    with redirect_stdout(io.StringIO()):self.assertEqual(cli(argv),2)
   self.assertEqual(target.read_bytes(),b'retained')
  self.assertFalse((R/'data/query9-must-not-write.json').exists())



 def test_ledger_scope_uses_exact_primary_manifest_not_union_or_current_catalog(self):
  # Real initialized registry objects; only the listed malformed ledger inputs vary.
  combined=self.queries[0].base.readable
  fresh=CombinedReadableIndex(combined.base,deepcopy(combined.ledger),combined.additions,self.catalogs[0])
  self.assertEqual(len(fresh.skills),307)
  self.assertEqual(len(next(x for x in fresh.ledger['families']if x['prototype']==203)['selected_skill_ids']),27)
  for mode in('missing','wrongfile','wrongbytes','boolbytes','badsha','union28'):
   ledger=deepcopy(combined.ledger)
   if mode=='missing':ledger['scope'].pop('manifest')
   elif mode=='wrongfile':ledger['scope']['manifest']['file']='models/not-the-bound-manifest.json'
   elif mode=='wrongbytes':ledger['scope']['manifest']['bytes']+=1
   elif mode=='boolbytes':ledger['scope']['manifest']['bytes']=True
   elif mode=='badsha':ledger['scope']['manifest']['sha256']='0'*64
   else:next(x for x in ledger['families']if x['prototype']==203)['selected_skill_ids'].append(6300)
   with self.subTest(mode=mode),self.assertRaises(ValueError):CombinedReadableIndex(combined.base,ledger,combined.additions,self.catalogs[0])

 def test_registry_cross_manifest_overlap_is_not_same_manifest_collision_and_falls_to_base(self):
  # Synthetic registry-only scope perturbation of real objects, never a source-bound App.
  combined=self.queries[0].base.readable;base=deepcopy(combined.base)
  additions=deepcopy(combined.additions);ledger=deepcopy(combined.ledger)
  pack,cache=[g['manifest']['sha256']for g in self.groups]
  foreign=next(identifier for identifier,(prototype,_)in base.skills.items()if prototype==207)
  base.accepted[207]['manifests'].pop(cache)
  domain=additions[203]['domain'];row=deepcopy(next(iter(domain.domains[cache]['rows'].values())))
  row['skill_id']=foreign;row['id']=str(foreign);row['attributes']['ID']=str(foreign)
  domain.domains[cache]['selected_ids'].append(foreign);domain.domains[cache]['rows'][foreign]=row
  domain.index_ids.append(foreign)
  next(x for x in ledger['families']if x['prototype']==203)['selected_skill_ids'].append(foreign)
  fresh=CombinedReadableIndex(base,ledger,additions,self.catalogs[0])
  self.assertIn(foreign,fresh.known_skill_ids)
  self.assertNotIn(foreign,domain.domains[pack]['rows'])
  self.assertEqual(fresh.skill(foreign),base.skill(foreign))
  self.assertEqual(fresh.skill(foreign)['prototype'],207)

 def test_same_manifest_collision_with_base_or_other_addition_still_rejected(self):
  combined=self.queries[1].base.readable;pack=self.groups[0]['manifest']['sha256']
  for source in('base','addition'):
   additions=deepcopy(combined.additions)
   foreign=(next(iter(combined.base.skills))if source=='base'else next(iter(additions[40]['domain'].domains[pack]['rows'])))
   domain=additions[203]['domain'];row=deepcopy(next(iter(domain.domains[pack]['rows'].values())))
   row['skill_id']=foreign;row['id']=str(foreign);row['attributes']['ID']=str(foreign)
   domain.domains[pack]['selected_ids'].append(foreign);domain.domains[pack]['rows'][foreign]=row;domain.index_ids.append(foreign)
   with self.subTest(source=source),self.assertRaisesRegex(ValueError,'SkillID_in_multiple_accepted_families_for_same_manifest'):
    CombinedReadableIndex(combined.base,deepcopy(combined.ledger),additions,self.catalogs[1])

if __name__=='__main__':unittest.main(verbosity=2)
