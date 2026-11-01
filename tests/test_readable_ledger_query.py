"""Portable storage/query regressions; no ignored source, native import, or VM."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
import unittest
from unittest.mock import patch

from sanguo import application_query,manifest_domains,query
from sanguo.application_query import ApplicationQuery
from sanguo.game_catalog import GameCatalog
from sanguo.manifest_readable_query import ManifestReadableGameQuery,CombinedReadableIndex
from sanguo.native_evidence import NativeEvidenceError,strict_json
from sanguo.readable_ledger import canonical,load_acceptance_ledger

ROOT=Path(__file__).resolve().parents[1]
OBS='models/observed-player-inputs-bindings-20261101-v6.json'
READABLE='models/native-readable-query-bindings-20261101-v10.json'
LEDGER='models/prototype-readable-acceptance-20261101-v11.json'
PARENT='models/prototype-readable-acceptance-20261101-v10.json'

def document(name):return json.loads((ROOT/name).read_bytes())
def pin(name):
 b=(ROOT/name).read_bytes();return {'file':name,'bytes':len(b),'sha256':sha256(b).hexdigest()}

class ReadableLedgerQueryTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.fixture=document('evidence/readable-query-C10-canonical-results-20261101.json')
  cls.catalogs=[GameCatalog(p['manifest']['file'],repo_root=ROOT)for p in cls.fixture['profiles']]
  cls.apps=[ApplicationQuery(c,ROOT,OBS)for c in cls.catalogs]

 def app_with_parsed_binding_fixture(self,value):
  """Inject parsed binding data only; real source verification remains unmocked."""
  raw=(ROOT/OBS).read_bytes()
  def parse(data):return deepcopy(value)if data==raw else strict_json(data)
  with patch.object(application_query,'strict_json',side_effect=parse):
   return ApplicationQuery(self.catalogs[-1],ROOT,OBS)

 def test_complete_original_C10_payloads_equal_for_both_manifests(self):
  for app,profile in zip(self.apps,self.fixture['profiles']):
   for row in profile['rows']:
    with self.subTest(manifest=profile['manifest']['sha256'],kind=row['kind'],identifier=row['identifier']):
     value=app.query(row['kind'],row['identifier'])['result'];raw=canonical(value)
     self.assertEqual(len(raw),row['canonical_result_bytes'])
     self.assertEqual(sha256(raw).hexdigest(),row['canonical_result_sha256'])

 def test_C11_counts_and_manifest_specific_four_five_domains(self):
  for app,profile,count in zip(self.apps,self.fixture['profiles'],[307,310]):
   result=app.query('prototype',235)['result']
   self.assertEqual(result['status'],'accepted_readable')
   self.assertEqual(len(app.base.readable.accepted),11)
   self.assertEqual(app.base.readable.current_applicable_count(),count)
   self.assertEqual(len(app.base.readable.known_skill_ids),311)
   self.assertEqual(sorted(app.base.readable.accepted),sorted(profile['accepted_prototypes']+[235]))
   self.assertEqual(sorted(app.base.readable.known_skill_ids),sorted(profile['known_skill_ids']+[6017,7006,7030,7040,7071]))
   self.assertEqual(result['scope']['selected_skill_count'],4 if count==307 else 5)

 def test_all_nine_enriched_original_rows_and_execution_preserved(self):
  total=0
  for app,catalog in zip(self.apps,self.catalogs):
   domain=app.base.readable.additions[235]['domain']
   selected=domain.domains[catalog.provenance['manifest_sha256']]['selected_ids']
   for identifier in selected:
    total+=1;view=domain.skill(identifier,catalog.provenance['manifest_sha256'],domain.library_sha256)
    raw=view['selected_definition'];original=catalog.skill(identifier)
    self.assertEqual(set(original),manifest_domains.C95_ROW_KEYS)
    for key in manifest_domains.C95_ROW_KEYS:self.assertEqual(canonical(raw[key]),canonical(original[key]))
    self.assertEqual(raw['execution']['status'],'uncompiled');self.assertIsNone(raw['execution']['effect'])
    self.assertEqual(raw['raw_children'],original['children']);self.assertEqual(raw['ordered_param_nodes'],original['children'])
    self.assertEqual(app.query('skill',identifier)['result']['accepted_readable']['status'],'accepted_readable')
  self.assertEqual(total,9)

 def test_7071_does_not_leak_into_packaged_or_third_manifest(self):
  packed=self.apps[0].base.readable.additions[235]['domain']
  self.assertEqual(packed.skill(7071,self.catalogs[0].provenance['manifest_sha256'],packed.library_sha256)['status'],'Unknown')
  self.assertEqual(self.apps[0].query('skill',7071)['result']['accepted_readable']['status'],'Unknown')
  self.assertEqual(self.apps[1].query('skill',7071)['result']['accepted_readable']['status'],'accepted_readable')
  self.assertEqual(packed.applicability('f'*64,packed.library_sha256)['status'],'Unknown')
  self.assertEqual(packed.applicability(self.catalogs[0].provenance['manifest_sha256'],'e'*64)['status'],'Unknown')

 def _C235_sources(self):
  domain=self.apps[-1].base.readable.additions[235]['domain']
  item=self.apps[-1].base.readable.additions[235]['binding']
  return domain,item,document(item['source']['file']),document(item['independent_review']['file']),document(item['source_policy_evidence']['file'])

 def test_C235_bad_peer_criteria_and_floating_IDs_rejected(self):
  domain,item,spec,peer,policy=self._C235_sources()
  for mutation in ['false_full','NA','duplicate_criterion','float_ID','old_pending']:
   bad=deepcopy(peer)
   if mutation=='false_full':bad['recommended_full_spec_accepted']=False
   elif mutation=='NA':bad['criteria12'][0]['status']='Not_applicable_with_proof'
   elif mutation=='duplicate_criterion':bad['criteria12'][-1]=deepcopy(bad['criteria12'][0])
   elif mutation=='float_ID':bad['scope']['selected_IDs_runtime'][0]=6017.0
   else:bad['status']='PARTIAL_PENDING'
   with self.subTest(mutation=mutation),self.assertRaises(NativeEvidenceError):
    manifest_domains.C235DefinitionDomains(spec,bad,policy,item['configuration_manifests'])

 def test_C235_full_original_rows_dtype_and_order_are_strict(self):
  domain,item,spec,peer,policy=self._C235_sources()
  for mutation in ['float_count','float_priority','float_param_text','reordered_params','drop_execution','packed7071']:
   bad=deepcopy(spec);group=bad['scope']['manifests'][0];row=group['raw_selected_rows_unchanged'][0]
   if mutation=='float_count':group['selected_count']=4.0
   elif mutation=='float_priority':row['priority']=200.0
   elif mutation=='float_param_text':row['children'][0]['attributes']['Value']=100.0
   elif mutation=='reordered_params':row['children'].reverse()
   elif mutation=='drop_execution':row.pop('execution')
   else:group['selected_skill_ids'].append(7071)
   with self.subTest(mutation=mutation),self.assertRaises(NativeEvidenceError):
    manifest_domains.C235DefinitionDomains(bad,peer,policy,item['configuration_manifests'])

 def test_C235_exact_source_peer_policy_and_subject_lineage(self):
  domain,item,spec,peer,policy=self._C235_sources()
  descriptor={'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**deepcopy(item)}
  for key in ['source','independent_review','source_policy_evidence']:
   bad=deepcopy(descriptor);bad[key]['sha256']='0'*64
   with self.subTest(key=key),self.assertRaisesRegex(NativeEvidenceError,'exact_source_peer_policy_refs'):
    manifest_domains.c235_domains_from_descriptor(ROOT,bad)
  raw=(ROOT/item['source']['file']).read_bytes()
  badspec=deepcopy(spec);badspec['accepted_derivation']['original_subject']['sha256']='0'*64
  def parse(data):return deepcopy(badspec)if data==raw else strict_json(data)
  with patch.object(manifest_domains,'strict_json',side_effect=parse):
   with self.assertRaisesRegex(NativeEvidenceError,'lineage'):
    manifest_domains.c235_domains_from_descriptor(ROOT,descriptor)

 def test_C235_catalog_compares_nested_metadata_and_scalar_types(self):
  domain,item,spec,peer,policy=self._C235_sources()
  for field in ['native_binding','execution','params']:
   bad=deepcopy(spec);row=bad['scope']['manifests'][-1]['raw_selected_rows_unchanged'][0]
   if field=='native_binding':row[field]['priority']=200.0
   elif field=='execution':row[field]['status']='compiled'
   else:row[field]['param1']='300'
   with self.subTest(field=field),self.assertRaises(NativeEvidenceError):
    mutated=manifest_domains.C235DefinitionDomains(bad,peer,policy,item['configuration_manifests'])
    mutated.validate_catalog(self.catalogs[-1])

 def test_C10_domain_source_is_exact_prefix_not_rewritten(self):
  fixture={'file': 'src/sanguo/manifest_domains.py', 'bytes': 99357, 'sha256': 'da8279d291fb299bb3273313cd2e553359a53b0b60a18f39ea1d0574b79bc3b2'}
  raw=(ROOT/'src/sanguo/manifest_domains.py').read_bytes()
  self.assertEqual(sha256(raw[:fixture['bytes']]).hexdigest(),fixture['sha256'])
  self.assertEqual(manifest_domains.C95_LEDGER_REF,pin(PARENT))


 def test_original_full_ledger_is_supported_without_delta_opt_in(self):
  q=ManifestReadableGameQuery(self.catalogs[-1],ROOT,'models/native-readable-query-bindings-20261101-v9.json')
  self.assertEqual(q.readable.ledger['counts']['full_family_accepted'],10)
  self.assertEqual(q.query('prototype',235)['result']['ledger_status'],'not_audited')

 def test_delta_parent_and_other124_are_exact_original_identity(self):
  delta=document(LEDGER);self.assertEqual(delta['parent'],pin(PARENT))
  material=load_acceptance_ledger(ROOT,pin(LEDGER));old=document(PARENT)
  self.assertEqual(material['counts']['full_family_accepted'],11)
  self.assertEqual(material['counts']['draft_partial'],0)
  for before,after in zip(old['families'],material['families']):
   if before['prototype']!=235:self.assertEqual(canonical(before),canonical(after))
  self.assertEqual(sha256(canonical(material)).hexdigest(),delta['materialized_sha256'])

 def test_accepted_domains_specs_peers_policies_and_C95_identity_are_unchanged(self):
  old=document('models/native-readable-query-bindings-20261101-v9.json');new=document(READABLE)
  for key in ['parent_query_bindings','implementation_parent_sources']:
   self.assertEqual(canonical(old[key]),canonical(new[key]))
  self.assertEqual(canonical(old['additional_families']),canonical(new['additional_families'][:-1]))
  self.assertEqual(manifest_domains.C95_LEDGER_REF,pin(PARENT))

 def test_application_requires_all8_exact_implementation_pins(self):
  b=document(OBS);self.assertEqual(len(b['implementation_sources']),8)
  self.assertEqual([p for p in b['implementation_sources']if p['file']=='src/sanguo/readable_ledger.py'],[pin('src/sanguo/readable_ledger.py')])
  b['implementation_sources']=[p for p in b['implementation_sources']if p['file']!='src/sanguo/readable_ledger.py']
  with self.assertRaisesRegex(NativeEvidenceError,'implementation_pin_set'):self.app_with_parsed_binding_fixture(b)

 def test_application_rejects_stale_helper_fingerprint(self):
  b=document(OBS)
  next(p for p in b['implementation_sources']if p['file']=='src/sanguo/readable_ledger.py')['sha256']='0'*64
  with self.assertRaisesRegex(NativeEvidenceError,'source_fingerprint_mismatch'):self.app_with_parsed_binding_fixture(b)

 def test_standard_query_entry_uses_new_observed_namespace(self):
  stream=StringIO()
  with redirect_stdout(stream):self.assertEqual(query.main(['prototype','235']),0)
  x=json.loads(stream.getvalue());self.assertEqual(x['result']['status'],'accepted_readable')
  self.assertEqual(x['observed_player_inputs_binding'],pin(OBS))
  self.assertEqual(x['source_resolution']['accepted_readable_family_count'],11)

 def test_active_boss_source_gate_is_new_epoch_and_contains_helper(self):
  from sanguo._guild_boss import service,io
  self.assertEqual(service.BINDING,'models/boss-rotation-cli-binding-v6.json')
  b=service.check_sources();pins=b['files']+b['external_formal_dependencies']
  self.assertIn(pin('src/sanguo/readable_ledger.py'),pins)
  self.assertIn(pin(OBS),pins);self.assertIn(pin(READABLE),pins)
  self.assertIn(pin(LEDGER),pins)
  bad=deepcopy(b)
  next(p for p in bad['external_formal_dependencies']if p['file']=='src/sanguo/readable_ledger.py')['sha256']='0'*64
  original=io.read
  with patch.object(io,'read',side_effect=lambda name:deepcopy(bad)if name==service.BINDING else original(name)):
   with self.assertRaisesRegex(ValueError,'immutable_source_changed:src/sanguo/readable_ledger.py'):service.check_sources()

if __name__=='__main__':unittest.main(verbosity=2)
