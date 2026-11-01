# Current Query10 source-only rebind. No result from a prior source epoch is relabelled.
"""Current C9 rebind: unchanged338 source/profile/privacy DATA assertions, new outer binding only."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'src'))
from sanguo.game_catalog import GameCatalog
from sanguo.native_evidence import NativeEvidenceError,strict_json
from sanguo.observed_player_inputs import ObservedPlayerInputs,derive,finite
from sanguo.application_query import ApplicationQuery

class ProviderTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.binding=json.loads((ROOT/'models/observed-player-inputs-bindings-20261101-v5.json').read_bytes())
  cls.pack=GameCatalog('evidence/client-resources/game-google-0.43.3/manifest.json',repo_root=ROOT)
  cls.cache=GameCatalog('evidence/client-resources/runtime-cache-google-20261031/manifest.json',repo_root=ROOT)
  cls.provider=ObservedPlayerInputs(ROOT,cls.binding)
  cls.app=ApplicationQuery(cls.cache,ROOT,'models/observed-player-inputs-bindings-20261101-v5.json')

 def altered(self):
  obj=object.__new__(ObservedPlayerInputs)
  obj.root=ROOT;obj.binding=deepcopy(self.binding);obj.refs=deepcopy(self.binding['sources'])
  obj.documents=deepcopy(self.provider.documents)
  return obj

 def test_complete338_API_and327identity_are_distinct_from_birth(self):
  p=self.provider
  self.assertEqual(len(p.rows),338);self.assertEqual(len(p.mapping),327)
  self.assertEqual(sum(bool(r['card']['inscription'])for r in p.rows),187)
  self.assertEqual(len(p.fields['CardConfig_first_match_costs']),171)
  self.assertEqual(len(p.fields['Inscription_rare']),94)
  self.assertFalse(p.fields['Rune_rare'])
  source=p.card(self.cache,7)
  added=[r for r in source['instances']if r['instance_alias']not in p.mapping]
  self.assertEqual(len(added),2)
  self.assertTrue(all(r['prior_birth_source']is None and r['explicit_prior_instance_link']is None for r in added))

 def test_original_card_owned_and_six_family_answer_preserved(self):
  old=self.app.base.query('card',109,star=4)
  current=self.app.query('card',109,star=4)
  current['result'].pop('observed_current_cost')
  current.pop('observed_player_inputs_binding');current.pop('observed_player_inputs_implementation_sources')
  self.assertEqual(current,old)
  self.assertEqual(len(self.app.base.owned['cards']),327)
  self.assertEqual(len(self.app.base.readable.accepted),10)

 def test_one_shared_registry_and_reviewed_manifest_scoped_facade(self):
  self.assertNotIsInstance(self.app,self.app.base.__class__)
  self.assertEqual(sha256((ROOT/'src/sanguo/manifest_domains.py').read_bytes()[:37551]).hexdigest(),'9a3b52888502348e26d0e6f7e1966f874bd40c2246d856d5dede97284df86fa8')
  self.assertEqual(sha256((ROOT/'src/sanguo/manifest_readable_query.py').read_bytes()).hexdigest(),'d3b31b08dc94ed420a4f03b73903a2fba917a01ba84ef291ca2115b98bb322a6')

 def test_both_profile_fields_match_but_only_one_API_manifest_executed(self):
  for catalog in (self.pack,self.cache):
   answer=self.provider.card(catalog,109)
   self.assertTrue(all(r['configuration_match']['status']=='matched_required_fields_only'for r in answer['instances']))
   self.assertTrue(all(r['original_offline_API']['chosen_manifest_was_executed']is (catalog is self.cache)for r in answer['instances']))
   self.assertFalse(answer['scope']['current_full_configuration_fresh_verified'])

 def test_field_mismatch_can_block_only_equipped_instances(self):
  p=self.provider
  chosen=next((cid,rows)for cid,rows in p.by_id.items()if len({r['card']['inscription']for r in rows})>1 and any(r['card']['inscription']for r in rows))
  cid,rows=chosen;equipment=next(r['card']['inscription']for r in rows if r['card']['inscription'])
  fake=SimpleNamespace(cards=self.cache.cards,inscriptions=deepcopy(self.cache.inscriptions),runes=self.cache.runes,
   skills=self.cache.skills,native=self.cache.native,provenance=self.cache.provenance)
  fake.inscriptions[str(equipment)]['attributes']['rare']=str(int(fake.inscriptions[str(equipment)]['attributes']['rare'])+1)
  answer=p.card(fake,cid)['instances']
  self.assertTrue(any(r['status']=='Unknown'and r['observed_signed32_cost']is None for r in answer))
  self.assertTrue(any(r['status']!='Unknown'for r in answer))

 def test_missing_Card_or_equipment_never_defaults_zero(self):
  row=next(r for r in self.provider.rows if r['card']['inscription'])
  fake=SimpleNamespace(cards={},inscriptions={},runes={},skills={})
  self.assertEqual(self.provider._profile_fields(fake,row)['status'],'Unknown')
  fake.cards={str(row['card']['id']):self.cache.cards[str(row['card']['id'])]}
  self.assertEqual(self.provider._profile_fields(fake,row)['status'],'Unknown')

 def test_ambiguous_required_record_unknown(self):
  row=self.provider.rows[0]
  fake=SimpleNamespace(cards={str(row['card']['id']):{'ambiguous':True}},inscriptions={},runes={},skills={})
  self.assertEqual(self.provider._profile_fields(fake,row)['status'],'Unknown')

 def test_Rune507_first_ordered_param_not_name_or_dict_guess(self):
  p=self.altered();p._validate()
  row=deepcopy(p.rows[0]);row['card']['rune']=7000
  p.fields['Rune_rare']['7000']=3;p.fields['Rune_SkillConfig']['7000']={'prototype':507,'param0':6}
  record={'attributes':{'Prototype':'507'},'children':[{'tag':'first','attributes':{'Value':'6'}},{'tag':'second','attributes':{'Value':'99'}}],'source':{'member':'synthetic','node_path':'/Skill'}}
  fake=SimpleNamespace(cards=self.cache.cards,inscriptions=self.cache.inscriptions,
   runes={'7000':{'attributes':{'rare':'3'},'source':{'member':'synthetic','node_path':'/Rune'}}},skills={'7000':record})
  self.assertEqual(p._profile_fields(fake,row)['status'],'matched_required_fields_only')
  record['children'].reverse();self.assertEqual(p._profile_fields(fake,row)['status'],'Unknown')

 def test_Common_observed_L9_zero_and_ordered_signed_arithmetic(self):
  self.assertEqual(self.provider.ins[-1],0)
  fields={'CardConfig_first_match_costs':{'1':2147483647},'Inscription_rare':{'2':9},'Rune_rare':{'3':3},'Rune_SkillConfig':{'3':{'prototype':507,'param0':6}}}
  card={'id':1,'inscription':2,'rune':3}
  result=derive(card,fields,[0]*8+[0],[0,0,1])
  self.assertEqual(result['inscription_add'],0);self.assertEqual(result['rune_delta'],-5)
  self.assertEqual(result['cost'],2147483642)
  fields['Rune_SkillConfig']['3']['param0']=-7
  self.assertEqual(derive(card,fields,[0]*8+[3],[0,0,0])['cost'],-2147483639)

 def test_formula_or_anonymous_uid_tamper_rejected(self):
  for key,value in [('cost',0),('card',{'uid':999999})]:
   p=self.altered();row=p.documents['capture']['snapshot']['state']['cost_source']['owned_card_costs'][0]
   if key=='card':row['card']['uid']=value['uid']
   else:row[key]=value
   with self.assertRaises(NativeEvidenceError):p._validate()

 def test_native_API_incomplete_or_wrong_signed_value_rejected(self):
  for target in ('count','value'):
   p=self.altered();a=p.documents['native_api']
   if target=='count':a['checkpoint_replay_queries']=337
   else:a['per_card'][0]['native_W0_u32']+=1
   with self.assertRaises(NativeEvidenceError):p._validate()

 def test_missing_independent_native_or_identity_review_rejected(self):
  for name in ('native_api_review','identity_review'):
   p=self.altered();p.documents[name]['status']='pending'
   with self.assertRaises(NativeEvidenceError):p._validate()

 def test_ordinal_similarity_cannot_replace_identity_mapping(self):
  p=self.altered();p.documents['identity']['anonymous_mapping'][0]['current_instance']='card338'
  with self.assertRaises(NativeEvidenceError):p._validate()

 def test_promoted_capture_flags_and_nonfinite_data_rejected(self):
  p=self.altered();p.documents['capture']['snapshot']['scope']['Common_Load_or_complete_manifest_verified']=True
  with self.assertRaises(NativeEvidenceError):p._validate()
  for raw in (b'{"x":1,"x":2}',b'{"x":NaN}'):
   with self.assertRaises(NativeEvidenceError):strict_json(raw)
  with self.assertRaises(NativeEvidenceError):finite(strict_json(b'{"x":1e309}'))

 def test_constraints_semantics_and_unknown_modes(self):
  a=self.app.query('player_constraints','standard')['result']
  self.assertEqual(a['values']['standard_deck_max_cost'],166)
  self.assertEqual(a['values']['standard_deck_UI_signed_min8'],8)
  self.assertEqual(a['values']['further_evolve_UI_threshold_raw'],7)
  self.assertIsNone(a['scope']['player_legal']);self.assertEqual(a['scope']['B_main_increment'],0)
  with self.assertRaises(NativeEvidenceError):self.app.query('player_constraints','dungeon')
  with self.assertRaises(NativeEvidenceError):self.app.query('player_constraints','standard',star=1)

 def test_absent_template_and_wrong_ELF_stay_Unknown(self):
  self.assertEqual(self.provider.card(self.cache,999999)['status'],'Unknown')
  fake=SimpleNamespace(native={'source':{'lib_sha256':'0'*64}})
  self.assertEqual(self.provider.card(fake,109)['status'],'Unknown')
  self.assertEqual(self.provider.constraints(fake,'standard')['status'],'Unknown')

 def test_returned_values_are_copies_and_no_private_payload(self):
  a=self.provider.card(self.cache,109);a['instances'][0]['anonymous_Card14']['id']=1
  b=self.provider.card(self.cache,109);self.assertEqual(b['instances'][0]['anonymous_Card14']['id'],109)
  def visit(value):
   if isinstance(value,dict):
    self.assertFalse({'raw64','raw64_hex','raw_hex','private_diagnostics','address','payload_hex'}&set(value))
    for child in value.values():visit(child)
   elif isinstance(value,list):
    for child in value:visit(child)
  visit(b)

 def test_binding_private_or_unapproved_ignored_path_rejected_before_read(self):
  for path in ('outputs/nonapproved/snapshot.private.json','outputs/nonapproved/binding.json','models/private-binding.json','models/private-directory/public.json'):
   with patch.object(Path,'read_bytes',side_effect=AssertionError('must_not_read_any_file')):
    with self.assertRaises(NativeEvidenceError):ApplicationQuery(self.cache,ROOT,path)

 def test_unknown_mode_and_private_source_ref_rejected(self):
  bad=deepcopy(self.binding);bad['mode']='recursive_other_provider'
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must_not_read_any_file')):
   with self.assertRaises(NativeEvidenceError):ObservedPlayerInputs(ROOT,bad)

 def test_resolved_source_path_cannot_escape_formal_public_roots(self):
  with patch('sanguo.observed_player_inputs.local_path',return_value=ROOT/'outputs'/'private-directory'/'public.json'):
   with patch.object(Path,'read_bytes',side_effect=AssertionError('must_not_read_any_file')):
    with self.assertRaises(NativeEvidenceError):ObservedPlayerInputs(ROOT,self.binding)

 def test_contradictory_original_API_flags_and_peer_source_checks_block(self):
  for target in ('no_native_effect_or_getter_override','configuration_passed','source_input64_guard','original_not_overridden'):
   p=self.altered()
   if target=='no_native_effect_or_getter_override':p.documents['native_api'][target]=False
   elif target=='configuration_passed':p.documents['native_api']['configuration_required_fields']['passed']=False
   else:p.documents['native_api_review']['checks'][{'source_input64_guard':'original_source338_Card64_and_actual_guard_equal_imported_private_input_list','original_not_overridden':'original_getCost_not_overridden'}[target]]=False
   with self.assertRaises(NativeEvidenceError):p._validate()

 def test_private_join_flag_and_full64_scope_are_required(self):
  for target in ('peer','scope','counts'):
   p=self.altered()
   if target=='peer':p.documents['identity_review']['checks']['private_UID_join_reperformed_in_memory']=False
   elif target=='scope':p.documents['identity']['scope']['same_private_UID_and_all64_bytes_required']=False
   else:p.documents['identity']['counts']['original_full64_unchanged']=326
   with self.assertRaises(NativeEvidenceError):p._validate()

 def test_same64_mapping_requires_current14_equal_prior_except_anonymous_uid(self):
  p=self.altered();alias=p.documents['identity']['anonymous_mapping'][0]['current_instance']
  rows=p.documents['capture']['snapshot']['state']['cost_source']['owned_card_costs']
  next(r for r in rows if r['instance']==alias)['card']['level']+=1
  with self.assertRaisesRegex(NativeEvidenceError,'same64_but_current_Card14_changed'):p._validate()
  bad=deepcopy(self.binding);bad['sources']['capture']['file']='evidence/private-capture.json'
  with patch.object(Path,'read_bytes',side_effect=AssertionError('must_not_read_any_file')):
   with self.assertRaises(NativeEvidenceError):ObservedPlayerInputs(ROOT,bad)

if __name__=='__main__':unittest.main(verbosity=2)
