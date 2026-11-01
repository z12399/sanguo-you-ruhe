# Current C11 application source-only rebind. No result from a prior source epoch is relabelled.
"""Current C9 rebind of preserved C8 regression; old C8 evidence is not relabelled."""
from copy import deepcopy
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

H=Path(__file__).resolve().parent
R=H.parent  # Correct only at the declared formal tests/ destination.
sys.path[:0]=[str(R/'src'),str(H)]
from sanguo import manifest_domains as domains
from sanguo.application_query import ApplicationQuery
from sanguo.query import main as cli
from sanguo.manifest_readable_query import ManifestReadableGameQuery as HistoricalReadableQuery
from sanguo.observed_player_inputs import ObservedPlayerInputs as HistoricalProvider
from sanguo.game_catalog import GameCatalog


class Query8Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.spec=json.loads((R/'models/prototype334-readable-spec-0433-v1.json').read_bytes())
  cls.peer=json.loads((R/'evidence/native-prototype334-full-selected-review-20261101.json').read_bytes())
  cls.binding=json.loads((R/'models/native-readable-query-bindings-20261101-v9.json').read_bytes())
  cls.manifests=[g['manifest']for g in cls.spec['scope']['manifests']]
  cls.catalogs=[GameCatalog(p['file'],repo_root=R)for p in cls.manifests]
  cls.queries=[ApplicationQuery(c,R,'models/observed-player-inputs-bindings-20261101-v6.json')for c in cls.catalogs]
  cls.ledger=deepcopy(cls.queries[0].base.readable.ledger)  # Exact current C11 registry-negative input.
  cls.original=[HistoricalReadableQuery(c,R,'models/native-readable-query-bindings-20261101-v6.json')for c in cls.catalogs]
  cls.original_provider=HistoricalProvider(R,json.loads((R/'models/observed-player-inputs-bindings-20261101-v2.json').read_bytes()))

 def domain(self,spec=None,peer=None,policy=None,manifests=None):
  source=self.spec if spec is None else spec
  return domains.C334DefinitionDomains(source,self.peer if peer is None else peer,source if policy is None else policy,self.manifests if manifests is None else manifests)

 def descriptor(self):
  item=deepcopy(next(x for x in self.binding['additional_families']if x['prototype']==334))
  return {'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**item}

 def test_current_C11_counts307_310_and_nine_original_subclauses(self):
  for query,expected in zip(self.queries,(307,310)):
   answer=query.query('prototype',334)
   self.assertEqual(answer['source_resolution']['accepted_readable_family_count'],11)
   self.assertEqual(answer['source_resolution']['applicable_accepted_readable_SkillID_count'],expected)
   self.assertEqual(answer['source_resolution']['accepted_readable_SkillID_union_count'],311)
   self.assertEqual(answer['source_resolution']['native_subclause_count_unchanged'],9)

 def test_full_original_spec_and_each_four_IDs_in_both_manifests(self):
  for query in self.queries:
   answer=query.query('prototype',334)['result']
   self.assertEqual(answer['status'],'accepted_readable');self.assertEqual(answer['specification'],self.spec)
   self.assertEqual(answer['scope']['selected_skill_ids'],[725,757,2826,2929])
   for identifier in (725,757,2826,2929):
    row=query.query('skill',identifier)['result']['accepted_readable']['selected_definition']
    self.assertEqual((row['id'],row['attributes']['ID'],row['attributes']['Prototype']),(str(identifier),str(identifier),'334'))
    self.assertEqual(row['children'],[]);self.assertEqual(row['ordered_param_nodes'],[])
    self.assertNotIn('params',row);self.assertNotIn('prototype',row)

 def test_names_or_hidden_names_do_not_merge_other_card_skills(self):
  for query,prior in zip(self.queries,self.original):
   self.assertEqual(query.query('skill',757)['result']['accepted_readable']['prototype'],334)
   unknown=query.query('skill',755)['result']['accepted_readable']
   self.assertEqual(unknown,prior.query('skill',755)['result']['accepted_readable'])
   self.assertEqual(unknown['status'],'Unknown');self.assertIsNone(unknown['value'])
   self.assertEqual(query.query('skill',756)['result']['accepted_readable']['prototype'],64)
   self.assertEqual(query.query('skill',2826)['result']['accepted_readable']['selected_definition']['attributes']['Name'],'')

 def test_original_seven_prototype_payloads_unchanged(self):
  for new,old in zip(self.queries,self.original):
   for prototype in (40,55,62,64,206,207,240):
    self.assertEqual(new.query('prototype',prototype)['result'],old.query('prototype',prototype)['result'])

 def test338_cost_327_owned_v8_acquisition_and_29Unknown_not_promoted(self):
  for new,old,catalog in zip(self.queries,self.original,self.catalogs):
   self.assertEqual(new.query('card',65,star=5)['result']['observed_current_cost'],self.original_provider.card(catalog,65))
   self.assertEqual(new.query('player_constraints','standard')['result'],self.original_provider.constraints(catalog,'standard'))
   self.assertEqual(new.query('card',65,star=5)['result']['acquisition'],old.query('card',65,star=5)['result']['acquisition'])
   self.assertEqual(len(new.base.owned['cards']),327)
   self.assertEqual(new.query('rule','rule:victory')['result'],old.query('rule','rule:victory')['result'])

 def test_other114_families_shadow900_and_6300_versions_stay_separate(self):
  for catalog,query,rawprototype,prior in zip(self.catalogs,self.queries,('203','93'),self.original):
   self.assertEqual(len(query.base.readable.families)-len(query.base.readable.accepted),114)
   self.assertEqual(catalog.skill(6300)['attributes']['Prototype'],rawprototype)
   current=query.query('skill',6300)['result']['accepted_readable']
   old=prior.query('skill',6300)['result']['accepted_readable']
   self.assertEqual(old['status'],'Unknown');self.assertIsNone(old['value'])
   if rawprototype=='203':self.assertEqual(current['prototype'],203)
   else:
    self.assertEqual(current,old);self.assertEqual(current['status'],'Unknown');self.assertIsNone(current['value'])
   self.assertEqual(catalog.skill(900)['attributes']['Prototype'],'58')
   self.assertEqual(query.query('prototype',93)['result']['status'],'Unknown')
   self.assertEqual(self.domain().skill(900,catalog.provenance['manifest_sha256'],domains.LIBRARY)['status'],'Unknown')

 def test_third_manifest_and_ELF_do_not_inherit(self):
  d=self.domain()
  self.assertEqual(d.prototype('0'*64,domains.LIBRARY)['status'],'Unknown')
  self.assertEqual(d.prototype(self.manifests[0]['sha256'],'0'*64)['status'],'Unknown')
  with self.assertRaises(ValueError):self.domain(manifests=self.manifests+[deepcopy(self.manifests[0])])

 def test_peer_full_verdict_prototype_flags_and_blockers_rejected(self):
  for key,value in [('verdict','PASS_CONSTRUCTOR_ONLY'),('prototype',40),('full_spec_accepted_by_this_independent_review',False),('blocking_findings',['not_full']),('remaining_selected_scope_blockers',['not_full']),('profiles',['cache']),('library_sha256','0'*64)]:
   peer=deepcopy(self.peer);peer[key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):self.domain(peer=peer)

  metadata=deepcopy(self.spec['accepted_derivation'])
  self.assertTrue(domains.c334_pending_lineage(metadata,self.peer))
  for mode in ('missing_triple','peer_nonref','missing_SHA','bool_size','wrong_all_lineage','prior_mismatch','shadow_mismatch','extra_ref_key'):
   meta=deepcopy(metadata);peer=deepcopy(self.peer)
   if mode=='missing_triple':
    peer.pop('subject_spec');meta.pop('prior_pending_spec');meta.pop('peer_subject_spec_not_relabelled')
   elif mode=='peer_nonref':peer['subject_spec']='not-a-reference'
   elif mode=='missing_SHA':peer['subject_spec'].pop('sha256')
   elif mode=='bool_size':peer['subject_spec']['bytes']=True
   elif mode=='wrong_all_lineage':
    peer['subject_spec']['sha256']='0'*64
    meta['prior_pending_spec']=deepcopy(peer['subject_spec']);meta['peer_subject_spec_not_relabelled']=deepcopy(peer['subject_spec'])
   elif mode=='prior_mismatch':meta['prior_pending_spec']['sha256']='0'*64
   elif mode=='shadow_mismatch':meta['peer_subject_spec_not_relabelled']['file']='outputs/other/spec010.public.json'
   else:peer['subject_spec']['extra']='not_an_exact_ref'
   with self.subTest(lineage=mode):self.assertFalse(domains.c334_pending_lineage(meta,peer))
   if mode in ('missing_triple','peer_nonref','missing_SHA','bool_size','wrong_all_lineage','extra_ref_key'):
    with self.subTest(peer=mode),self.assertRaises(ValueError):self.domain(peer=peer)

 def test_peer_all_twelve_criteria_and_no_remaining_required(self):
  for mode in ('missing','flag','remaining'):
   peer=deepcopy(self.peer);key=next(iter(peer['criteria_assessments']))
   if mode=='missing':peer['criteria_assessments'].pop(key)
   elif mode=='flag':peer['criteria_assessments'][key]['accepted_for_declared_selected_scope']=False
   else:peer['criteria_assessments'][key]['remaining']=['open']
   with self.assertRaises(ValueError):self.domain(peer=peer)

 def test_source_full_flag_status_and_criteria_rejected(self):
  for mode in ('flag','status','criteria'):
   spec=deepcopy(self.spec)
   if mode=='flag':spec['full_spec_accepted']=False
   elif mode=='status':spec['spec_status']='partial'
   else:spec['criteria'].pop(next(iter(spec['criteria'])))
   with self.assertRaises(ValueError):self.domain(spec=spec)

 def test_raw_schema_canonical_ID_attrs_and_zero_parameters_required(self):
  for mode in ('ID','attrsID','Prototype','params','children','Condition','source'):
   spec=deepcopy(self.spec);row=spec['rows']['profiles'][0]['raw_selected_rows'][0]
   if mode=='ID':row['id']='0725'
   elif mode=='attrsID':row['attributes']['ID']='757'
   elif mode=='Prototype':row['attributes']['Prototype']='64'
   elif mode=='params':row['params']={}
   elif mode=='children':row['children']=[{'tag':'param1','attributes':{'Value':'0'}}]
   elif mode=='Condition':row['attributes']['Condition']='a23'
   else:row['source']['member']='other.xml'
   with self.subTest(mode=mode),self.assertRaises(ValueError):self.domain(spec=spec)

 def test_profile_order_missing_manifest_scope_or_duplicate_ID_rejected(self):
  for mode in ('rows','scope','duplicate'):
   spec=deepcopy(self.spec)
   if mode=='rows':spec['rows']['profiles'][0]['raw_selected_rows'].reverse()
   elif mode=='scope':spec['scope']['manifests'].pop()
   else:spec['rows']['profiles'][0]['raw_selected_rows'][1]=deepcopy(spec['rows']['profiles'][0]['raw_selected_rows'][0])
   with self.assertRaises(ValueError):self.domain(spec=spec)

 def test_catalog_full_raw_attributes_and_source_not_just_params(self):
  for mode in ('Description','source'):
   spec=deepcopy(self.spec);row=spec['rows']['profiles'][0]['raw_selected_rows'][0]
   if mode=='Description':row['attributes']['Description']='unbound changed text'
   else:row['source']['node_path']='/other[1]'
   with self.assertRaises(ValueError):self.domain(spec=spec).validate_catalog(self.catalogs[0])

 def test_policy_or_descriptor_fingerprint_tamper_rejected(self):
  policy=deepcopy(self.spec);policy['schema_version']='other'
  with self.assertRaises(ValueError):self.domain(policy=policy)
  descriptor=self.descriptor();descriptor['source']['sha256']='0'*64;descriptor['source_policy_evidence']=deepcopy(descriptor['source'])
  with self.assertRaises(ValueError):domains.c334_domains_from_descriptor(R,descriptor)

 def test_full_ledger_ref_guard_preserved_for_334(self):
  query=self.queries[0].base;ledger=deepcopy(self.ledger)
  next(f for f in ledger['families']if f['prototype']==334)['accepted_full_spec']['sha256']='0'*64
  with self.assertRaises(ValueError):type(query.readable)(query.parent_readable,ledger,query.readable.additions,self.catalogs[0])

 def test_whole_C7_prefix_and_old_outer_v2_must_reject_new_Domain(self):
  raw=(R/'src/sanguo/manifest_domains.py').read_bytes()
  self.assertEqual((len(raw[:50961]),sha256(raw[:50961]).hexdigest()),(50961,'8f13cf886eedfcd452a0f3dfa9e87ec753a9d6759a070c77ec26426c38bdca62'))
  with self.assertRaisesRegex(ValueError,'^observed_application_implementation_pin_set$'):
   ApplicationQuery(self.catalogs[0],R,'models/observed-player-inputs-bindings-20261101-v2.json')

 def test_private_binding_guard_before_read(self):
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must_not_read')):
   with self.assertRaises(ValueError):ApplicationQuery(self.catalogs[0],R,'outputs/private/binding.json')

 def test_CLI_preserves_output_refusals_and_unused_star(self):
  with tempfile.TemporaryDirectory(dir=R/'outputs')as directory:
   target=Path(directory)/'existing.json';target.write_bytes(b'retained')
   for argv in (['skill','725','--output',str(target)],['skill','725','--output',str(R/'data/query8-must-not-write.json')],['prototype','334','--star','1']):
    with redirect_stdout(io.StringIO()):self.assertEqual(cli(argv),2)
   self.assertEqual(target.read_bytes(),b'retained')
  self.assertFalse((R/'data/query8-must-not-write.json').exists())


if __name__=='__main__':unittest.main(verbosity=2)
