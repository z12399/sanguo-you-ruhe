# Current C11 application rebind; original C10/older models and result receipts are unchanged.
"""Formal-purpose Query10 tests; run only after root copies exact formal assets."""
from copy import deepcopy
from contextlib import redirect_stdout
from hashlib import sha256
import io,json
from pathlib import Path
import sys,unittest
from unittest.mock import patch

H=Path(__file__).resolve().parent;R=H.parent
sys.path[:0]=[str(R/'src'),str(H)]
from sanguo import manifest_domains as domains
from sanguo.application_query import ApplicationQuery
from sanguo.manifest_readable_query import ManifestReadableGameQuery as HistoricalReadableQuery,CombinedReadableIndex
from sanguo.observed_player_inputs import ObservedPlayerInputs as HistoricalProvider
from sanguo.game_catalog import GameCatalog
from sanguo.query import main as cli


class Query10Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.spec=json.loads((R/'models/prototype95-readable-spec-0433-v1.json').read_bytes())
  cls.peer=json.loads((R/'evidence/native-prototype95-full-selected-review-20261101.json').read_bytes())
  cls.policy=json.loads((R/'evidence/native-prototype95-portable-source-graph-20261101.json').read_bytes())
  cls.binding=json.loads((R/'models/native-readable-query-bindings-20261101-v9.json').read_bytes())
  cls.groups=cls.spec['scope']['manifests'];cls.manifests=[group['manifest']for group in cls.groups]
  cls.catalogs=[GameCatalog(value['file'],repo_root=R)for value in cls.manifests]
  cls.queries=[ApplicationQuery(catalog,R,'models/observed-player-inputs-bindings-20261101-v6.json')for catalog in cls.catalogs]
  cls.ledger=deepcopy(cls.queries[0].base.readable.ledger)  # Exact current C11 registry-negative input.
  cls.original=[HistoricalReadableQuery(catalog,R,'models/native-readable-query-bindings-20261101-v8.json')for catalog in cls.catalogs]
  cls.provider=HistoricalProvider(R,json.loads((R/'models/observed-player-inputs-bindings-20261101-v4.json').read_bytes()))

 def domain(self,spec=None,peer=None,policy=None,manifests=None):
  return domains.C95DefinitionDomains(self.spec if spec is None else spec,self.peer if peer is None else peer,
   self.policy if policy is None else policy,self.manifests if manifests is None else manifests)

 def descriptor(self):
  return {'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',
   **deepcopy(next(row for row in self.binding['additional_families']if row['prototype']==95))}

 def test_current_C11_counts307_310_union311_elevenfamilies_and_native9(self):
  for query,count in zip(self.queries,(307,310)):
   value=query.query('prototype',95)
   self.assertEqual(value['source_resolution']['accepted_readable_family_count'],11)
   self.assertEqual(value['source_resolution']['applicable_accepted_readable_SkillID_count'],count)
   self.assertEqual(value['source_resolution']['accepted_readable_SkillID_union_count'],311)
   self.assertEqual(value['source_resolution']['native_subclause_count_unchanged'],9)

 def test_full_spec_all44_enriched_rawrows_and_metadata_preserved(self):
  for query,group in zip(self.queries,self.groups):
   self.assertEqual(query.query('prototype',95)['result']['specification'],self.spec)
   for original in group['raw_selected_rows_unchanged']:
    row=query.query('skill',int(original['id']))['result']['accepted_readable']['selected_definition']
    for key,value in original.items():self.assertEqual(row[key],value)
    self.assertEqual(row['raw_children'],original['children']);self.assertEqual(row['ordered_param_nodes'],original['children'])
    self.assertEqual(row['execution']['status'],'uncompiled') # original configuration axis is preserved.

 def test_1142_zero_flat_keeps_independent_constructor_flags_contract(self):
  for query in self.queries:
   row=query.query('skill',1142)['result']['accepted_readable']['selected_definition']
   self.assertEqual(row['params'],{'param1':'0','param2':'0'})
   spec=query.query('prototype',95)['result']['specification']
   self.assertIn('0x0101',spec['algorithm']['ctor']['owner_Card21_22'])
   self.assertEqual(spec['algorithm']['ctor']['va'],'0x9f59a8')
   self.assertEqual(spec['native_count_scope005']['main_only'],{'windows':34,'adds':22,'C1':14})
   self.assertEqual(spec['native_count_scope005']['all_ends'],{'windows':38,'adds':26,'C1':18})

 def test_selected_pairs_and_four_nonempty_data_aliases_are_exact(self):
  domain=self.domain()
  for current in domain.domains.values():
   self.assertEqual(list(current['rows']),domains.C95_IDS)
   for identifier,row in current['rows'].items():
    self.assertEqual([int(child['attributes']['Value'])for child in row['children']],domains.C95_PAIRS[identifier])
    self.assertTrue(all(row['attributes'][key]==''for key in('Condition','ConditionStar','Summon')))
    self.assertEqual(row['native_binding']['class'],'ActiveSkillAttackIgnoreShieldEx')
   self.assertEqual([identifier for identifier,row in current['rows'].items()if row['hidden_text_fields']],[1142,3510])

 def test_original_nine_family_payloads_exact_and_other114_Unknown(self):
  for current,old in zip(self.queries,self.original):
   for prototype in(40,55,62,64,203,206,207,240,334):
    self.assertEqual(current.query('prototype',prototype)['result'],old.query('prototype',prototype)['result'])
   result=current.query('prototype',200)['result']
   self.assertEqual(result['status'],'Unknown');self.assertIsNone(result['value'])
   self.assertEqual(len(current.base.readable.families)-len(current.base.readable.accepted),114)

 def test338_cost_owned327_acquisitionv8_ruleUnknown_axes_unchanged(self):
  for current,old,catalog in zip(self.queries,self.original,self.catalogs):
   self.assertEqual(current.query('card',65,star=5)['result']['observed_current_cost'],self.provider.card(catalog,65))
   self.assertEqual(current.query('player_constraints','standard')['result'],self.provider.constraints(catalog,'standard'))
   self.assertEqual(current.query('card',65,star=5)['result']['acquisition'],old.query('card',65,star=5)['result']['acquisition'])
   self.assertEqual(len(current.base.owned['cards']),327)
   self.assertEqual(current.query('rule','rule:victory')['result'],old.query('rule','rule:victory')['result'])

 def test_old_whole_outer_v4_rejects_new_source_without_fakeApp(self):
  with self.assertRaisesRegex(ValueError,'^observed_application_implementation_pin_set$'):
   ApplicationQuery(self.catalogs[0],R,'models/observed-player-inputs-bindings-20261101-v4.json')

 def test6300_pack203_cache93_755Unknown_and_shadow900(self):
  for query,old,catalog in zip(self.queries,self.original,self.catalogs):
   self.assertEqual(query.query('skill',6300)['result']['accepted_readable'],old.query('skill',6300)['result']['accepted_readable'])
   self.assertEqual(query.query('skill',755)['result']['accepted_readable'],old.query('skill',755)['result']['accepted_readable'])
   self.assertEqual(query.query('skill',755)['result']['accepted_readable']['status'],'Unknown')
   self.assertIsNone(query.query('skill',755)['result']['accepted_readable']['value'])
   self.assertEqual(catalog.skill(900)['attributes']['Prototype'],'58')
  self.assertEqual(self.queries[0].query('skill',6300)['result']['accepted_readable']['prototype'],203)
  self.assertEqual(self.queries[1].query('skill',6300)['result']['accepted_readable']['status'],'Unknown')

 def test_third_manifest_ELF_unselectedID_and_duplicate_manifest(self):
  domain=self.domain();digest=self.manifests[0]['sha256']
  self.assertEqual(domain.prototype('0'*64,domains.LIBRARY)['status'],'Unknown')
  self.assertEqual(domain.prototype(digest,'0'*64)['status'],'Unknown')
  self.assertEqual(domain.skill(900,digest,domains.LIBRARY)['status'],'Unknown')
  with self.assertRaises(ValueError):domain.skill(True,digest,domains.LIBRARY)
  with self.assertRaises(ValueError):self.domain(manifests=self.manifests+[deepcopy(self.manifests[0])])

 def test_full_peer_flags_status_ELF_IDs_blockers_and_reasons_required(self):
  for key,value in [('verdict','CONSTRUCTOR_ONLY'),('prototype',334),('full_spec_accepted_by_this_independent_review',False),
    ('library_sha256','0'*64),('exact_selected_IDs_each_profile',[212]),('blocking_findings',['open']),('remaining_selected_scope_blockers',['open'])]:
   peer=deepcopy(self.peer);peer[key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):self.domain(peer=peer)
  peer=deepcopy(self.peer);next(iter(peer['criteria_assessments'].values()))['assessment']=''
  with self.assertRaises(ValueError):self.domain(peer=peer)

 def test_nonmissing_exact004_spec_and_human_lineage_no_None_fallback(self):
  self.assertTrue(domains.c95_pending_lineage(self.spec['accepted_derivation'],self.peer))
  for mode in('allmissing','allwrongsha','badfile','boolsize','humansmissing'):
   metadata=deepcopy(self.spec['accepted_derivation']);peer=deepcopy(self.peer)
   if mode=='allmissing':
    peer.pop('subject_spec');metadata.pop('prior_pending_spec');metadata.pop('peer_subject_spec_not_relabelled')
   elif mode=='allwrongsha':
    peer['subject_spec']['sha256']='0'*64;metadata['prior_pending_spec']=deepcopy(peer['subject_spec']);metadata['peer_subject_spec_not_relabelled']=deepcopy(peer['subject_spec'])
   elif mode=='badfile':metadata['prior_pending_spec']['file']='outputs/not-original/spec004.public.json'
   elif mode=='boolsize':peer['subject_spec']['bytes']=True
   else:peer.pop('subject_human');metadata.pop('peer_subject_human_not_relabelled')
   with self.subTest(mode=mode):self.assertFalse(domains.c95_pending_lineage(metadata,peer))

 def test_all_twelve_spec_assessments_and_original_peer_binding_exact(self):
  for mode in('missing','status','flag','assessment','wrongpeer','wrongincrement'):
   spec=deepcopy(self.spec)
   if mode=='missing':spec['criteria'].pop(next(iter(spec['criteria'])))
   elif mode=='status':next(iter(spec['criteria'].values()))['status']='Unknown'
   elif mode=='flag':next(iter(spec['criteria'].values()))['independent_accepted']=False
   elif mode=='assessment':next(iter(spec['criteria'].values()))['independent_assessment']['remaining']=['open']
   elif mode=='wrongpeer':spec['acceptance']['independent_full_scope_review']['file']='evidence/unbound-peer.json'
   else:spec['acceptance']['full_family_numerator_increment']=True
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.domain(spec=spec)

 def test_complete_original_canonical_alias_not_hash_only_or_missing(self):
  for mode in('missing','wrongcanonicalfile','wrongoriginalfile','wrongbytes','duplicate','wrongkind'):
   policy=deepcopy(self.policy)
   node=next(row for row in policy['nodes']if row.get('original')==domains.C95_ORIGINAL_PEER_REF)
   if mode=='missing':policy['nodes'].remove(node)
   elif mode=='wrongcanonicalfile':node['formal']['file']='evidence/other-same-sha.json'
   elif mode=='wrongoriginalfile':node['original']['file']='outputs/other-peer.json'
   elif mode=='wrongbytes':node['formal']['bytes']+=1
   elif mode=='duplicate':policy['nodes'].append(deepcopy(node))
   else:policy['kind']='generic_hash_alias'
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.domain(policy=policy)

 def test_rawID_attrs_params_order_and_original_metadata_not_relaxed(self):
  for mode in('id','attrs','prototype','order','value','derivedparams','metadata','hidden_type','hidden_derived','count'):
   spec=deepcopy(self.spec);group=spec['scope']['manifests'][0];row=group['raw_selected_rows_unchanged'][0]
   if mode=='id':row['id']='0212'
   elif mode=='attrs':row['attributes']['ID']='213'
   elif mode=='prototype':row['prototype']='334'
   elif mode=='order':row['children'].reverse()
   elif mode=='value':row['children'][0]['attributes']['Value']='90';row['params']['param1']='90'
   elif mode=='derivedparams':row['params']['param1']='90'
   elif mode=='metadata':row['priority']=True
   elif mode=='hidden_type':row['hidden_text_fields']=0
   elif mode=='hidden_derived':row['hidden_text_fields']=not row['hidden_text_fields']
   else:group['selected_count']=22.0
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.domain(spec=spec)
  spec=deepcopy(self.spec);spec['scope']['manifests'][0]['raw_selected_rows_unchanged'][0]['native_binding']['class']='forged'
  domain=self.domain(spec=spec)
  with self.assertRaises(ValueError):domain.validate_catalog(self.catalogs[0])

 def test_descriptor_all_formal_refs_policy_and_full_ledger_ref_guard(self):
  for key in('source','independent_review','source_policy_evidence'):
   descriptor=self.descriptor();descriptor[key]['sha256']='0'*64
   with self.subTest(key=key),self.assertRaises(ValueError):domains.c95_domains_from_descriptor(R,descriptor)
  descriptor=self.descriptor();descriptor['independent_review']=deepcopy(domains.C95_ORIGINAL_PEER_REF)
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must reject before outputs read')):
   with self.assertRaises(ValueError):domains.c95_domains_from_descriptor(R,descriptor)
  combined=self.queries[0].base.readable;ledger=deepcopy(combined.ledger)
  next(row for row in ledger['families']if row['prototype']==95)['accepted_full_spec']['sha256']='0'*64
  with self.assertRaises(ValueError):CombinedReadableIndex(combined.base,ledger,combined.additions,self.catalogs[0])

 def test_real_registry_rejects_noncanonical_95_ledger_status(self):
  combined=self.queries[0].base.readable;ledger=deepcopy(combined.ledger)
  next(row for row in ledger['families']if row['prototype']==95)['spec_status']='accepted_complete_selected_scope_by_independent_twelve_criteria_review'
  with self.assertRaisesRegex(ValueError,'additional_family_not_accepted_in_ledger'):
   CombinedReadableIndex(combined.base,ledger,combined.additions,self.catalogs[0])

 def test_complete80600_C9prefix_and_private_binding_rejected_before_read(self):
  raw=(R/'src/sanguo/manifest_domains.py').read_bytes()[:80600]
  self.assertEqual((len(raw),sha256(raw).hexdigest()),(80600,'170f4494ad331aac206c5278029ee1a73cf848d482e043b6efe8659e5ef3c5b6'))
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must not read')):
   with self.assertRaises(ValueError):ApplicationQuery(self.catalogs[0],R,'outputs/private/binding.json')

 def test_formal_CLI_95_unknown_and_data_output_refusals_without_write(self):
  stream=io.StringIO()
  with redirect_stdout(stream):code=cli(['prototype','95'])
  self.assertEqual(code,0);self.assertEqual(json.loads(stream.getvalue())['result']['status'],'accepted_readable')
  for args in(['prototype','095'],['prototype','95','--output',str(R/'data/never-write.json')]):
   with redirect_stdout(io.StringIO()):self.assertEqual(cli(args),2)
  stream=io.StringIO()
  with redirect_stdout(stream):self.assertEqual(cli(['skill','755']),0)
  self.assertIsNone(json.loads(stream.getvalue())['result']['accepted_readable']['value'])

if __name__=='__main__':unittest.main(verbosity=2)
