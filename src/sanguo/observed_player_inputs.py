"""Source-bound public cost/UI projection; no process, VM or private inputs."""
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
import math
from pathlib import Path
import re
import struct

from sanguo.native_evidence import NativeEvidenceError,strict_json,verified_bytes,local_path,unknown

FIELDS={'uid','id','level','exp','stars','bless','inscription','rune','skin','evolve','lucky','attack','hp','locked'}
SOURCES={'capture','native_api','native_api_review','identity','identity_review','prior_roster','prior_resolved'}
MODE='observed_current_cost_capture_v1'

def require(ok,reason):
 if not ok:raise NativeEvidenceError(reason)

def finite(value):
 if isinstance(value,float):require(math.isfinite(value),'observed_nonfinite_number')
 elif isinstance(value,dict):
  for x in value.values():finite(x)
 elif isinstance(value,list):
  for x in value:finite(x)

def i32(value):
 require(type(value)is int,'observed_integer_required')
 value&=0xffffffff
 return value if value<1<<31 else value-(1<<32)

def signed(value):
 require(type(value)is int and -(1<<31)<=value<1<<31,'observed_signed32_required')
 return value

def identifier(value):
 require(type(value)is int and 0<value<1<<31,'observed_positive_CardID_required')
 return str(value)

def content_equal(a,b):
 # Formal assets are exact byte copies of historical public receipts. Their
 # embedded old locators remain provenance metadata, never runtime read paths.
 return isinstance(a,dict)and isinstance(b,dict)and a.get('sha256')==b.get('sha256')and a.get('bytes')==b.get('bytes')

def has_content(rows,reference):return any(content_equal(x,reference)for x in rows)

def derive(card,fields,ins,rune):
 base=signed(fields['CardConfig_first_match_costs'][str(card['id'])]);a=card['inscription'];b=card['rune']
 add_ins=0;add_rune=0;reduction=0
 if a:
  rare=signed(fields['Inscription_rare'][str(a)])
  add_ins=ins[rare-1]if 1<=rare<=9 else 0
 if b:
  rare=signed(fields['Rune_rare'][str(b)])
  add_rune=rune[rare-1]if 1<=rare<=3 else 0
  skill=fields['Rune_SkillConfig'][str(b)]
  if signed(skill['prototype'])==507:reduction=signed(skill['param0'])
 delta=i32(add_rune-reduction)
 return {'base_cost':base,'inscription_add':add_ins,'rune_rarity_add':add_rune,
  'rune_507_reduction':reduction,'rune_delta':delta,'cost':i32(i32(base+add_ins)+delta)}

class ObservedPlayerInputs:
 """One data provider; Card14 aliases stay in this capture's own namespace."""
 def __init__(self,root,binding):
  self.root=Path(root).resolve();self.binding=deepcopy(binding)
  require(isinstance(binding,dict)and set(binding)=={'schema_version','kind','mode','readable_query_binding','implementation_sources','native_library_sha256','sources','copy_policy','limits'},'observed_binding_schema')
  require(binding['schema_version']=='1.0-observed-player-inputs'and binding['kind']=='observed_player_inputs_application_bindings'and binding['mode']==MODE,'unsupported_observed_provider_mode')
  require(isinstance(binding['native_library_sha256'],str)and re.fullmatch('[0-9a-f]{64}',binding['native_library_sha256'])is not None,'observed_native_library_pin_required')
  require(isinstance(binding['limits'],list)and all(isinstance(x,str)for x in binding['limits']),'observed_limits_required')
  require(binding['copy_policy']=='exact_bytes_formal_copy_with_historical_locator_metadata','explicit_observed_copy_policy_required')
  require(isinstance(binding['sources'],dict)and set(binding['sources'])==SOURCES,'observed_required_source_set')
  self.refs=deepcopy(binding['sources']);self.documents={}
  for name,reference in self.refs.items():
   require(isinstance(reference,dict)and isinstance(reference.get('file'),str),'observed_public_source_ref_required')
   require(reference['file'].startswith(('evidence/','models/'))and reference['file'].endswith('.json')and all('private'not in p.lower()for p in Path(reference['file']).parts),'observed_public_formal_sources_only')
   path=local_path(self.root,reference['file'])
   require((path.is_relative_to(self.root/'evidence')or path.is_relative_to(self.root/'models'))and all('private'not in p.lower()for p in path.relative_to(self.root).parts),'observed_resolved_public_source_path_required')
   value=strict_json(verified_bytes(self.root,reference));finite(value);self.documents[name]=value
  self._validate()

 def _validate(self):
  d=self.documents;c=d['capture']
  require(c.get('kind')=='root_invoked_joint_current_cost_and_UI_limits_observation'and c.get('status')=='completed','observed_completed_capture_required')
  require(c.get('dynamic_addresses_UID_names_private_raw_or_private_hashes_public')is False and c.get('original_game_function_calls_UI_or_memory_writes')is False,'observed_anonymous_readonly_capture_required')
  require(c.get('server_or_player_legality_verdict')is None and c.get('private_journal_saved_before_public')is True,'observed_scope_flags_changed')
  self.window={k:c[k]for k in ('started_at_utc','finished_at_utc')}
  start,end=(datetime.fromisoformat(self.window[k])for k in ('started_at_utc','finished_at_utc'))
  require(start.utcoffset()is not None and end.utcoffset()is not None and start<=end,'observed_capture_window_required')
  s=c['snapshot'];require(s.get('kind')=='joint_current_cost_Card14_and_UI_limits_source'and s.get('status')=='completed','observed_joint_source_required')
  require(s['consistency'].get('all_joint_outer_regions_equal')is True and s['consistency'].get('atomic')is False,'observed_stability_scope_required')
  scope=s['scope']
  require(scope.get('same_callback_outer_fence')is True and scope.get('no_old338_or_old_caps_input')is True,'observed_same_window_required')
  for flag in ('authenticated_session_verified','Common_Load_or_complete_manifest_verified','ownership_or_equipment_or_all_mode_legality_verified','server_acceptance_verified'):
   require(scope.get(flag)is False,'observed_unverified_scope_promoted')
  require(scope.get('player_legal')is None and scope.get('B_server_producer_increment')==0,'observed_legality_promoted')
  require(s['stages'].get('native_Card_getCost_executed')is False and s['stages'].get('UI_visible_cost_comparison_performed')is False,'capture_historical_stages_modified')
  cost=s['state']['cost_source'];self.caps=deepcopy(s['state']['player_UI_limits']);self.fields=deepcopy(cost['current_configuration_cost_fields'])
  self.ins=[signed(n)for n in cost['Common_inscription_cost_i32']];self.rune=[signed(n)for n in cost['Common_rune_cost_i32']]
  require(len(self.ins)==9 and len(self.rune)==3,'observed_complete48_Common_required')
  require(self.fields.get('complete_configuration_or_manifest_identity_verified')is False,'observed_required_fields_not_whole_configuration')
  self.rows=deepcopy(cost['owned_card_costs']);require(1<=len(self.rows)<=1000,'observed_card_count_budget')
  self.by_id={};self.by_alias={}
  for ordinal,row in enumerate(self.rows,1):
   require(set(row)=={'instance','card','cost','base_cost','inscription_add','rune_rarity_add','rune_507_reduction','rune_delta'},'observed_cost_row_schema')
   card=row['card'];require(isinstance(card,dict)and set(card)==FIELDS,'observed_Card14_required')
   require(row['instance']=='card'+str(ordinal)and row['instance']not in self.by_alias,'observed_alias_order_or_duplicate')
   require(type(card['uid'])is int and card['uid']in (0,ordinal),'observed_uid_not_snapshot_ordinal')
   for k in FIELDS-{'uid','attack','hp','locked'}:signed(card[k])
   identifier(card['id']);require(card['inscription']>=0 and card['rune']>=0,'negative_observed_equipment_ID')
   require(type(card['locked'])is int and 0<=card['locked']<1<<16,'observed_locked_u16_required')
   for k in ('attack','hp'):
    require(type(card[k])in (int,float)and math.isfinite(card[k]),'observed_finite_f32_required')
    try:converted=struct.unpack('<f',struct.pack('<f',card[k]))[0]
    except(OverflowError,struct.error):raise NativeEvidenceError('observed_f32_outside_domain')from None
    require(converted==card[k]and math.isfinite(converted),'observed_f32_roundtrip_mismatch')
   expected=derive(card,self.fields,self.ins,self.rune)
   require(all(type(row[k])is int and row[k]==v for k,v in expected.items()),'observed_cost_source_formula_mismatch')
   self.by_alias[row['instance']]=row;self.by_id.setdefault(card['id'],[]).append(row)
  needed={'CardConfig_first_match_costs':{str(r['card']['id'])for r in self.rows},
   'Inscription_rare':{str(r['card']['inscription'])for r in self.rows if r['card']['inscription']},
   'Rune_rare':{str(r['card']['rune'])for r in self.rows if r['card']['rune']}}
  for key,ids in needed.items():require(set(self.fields[key])==ids,'observed_required_field_coverage_changed')
  require(set(self.fields['Rune_SkillConfig'])==needed['Rune_rare'],'observed_Rune_SkillConfig_coverage_changed')
  require(len(self.rows)==338 and not needed['Rune_rare']and all(1<=v<=6 for v in self.fields['Inscription_rare'].values()),'observed_actual338_sample_domain_changed')
  for k in ('standard_deck_max_cost','standard_deck_unlocked_slots_raw','standard_deck_UI_signed_min8','further_evolve_UI_threshold_raw'):signed(self.caps[k])
  slots=self.caps['standard_deck_unlocked_slots_raw']
  require(self.caps['standard_deck_UI_signed_min8']==min(slots,8)and self.caps['standard_deck_UI_active_slot_loop_enters']is (min(slots,8)>0),'observed_slot_UI_derivation_mismatch')
  require(self.caps.get('positive_cap_rule_domain')is (self.caps['standard_deck_max_cost']>0 and slots>0 and self.caps['further_evolve_UI_threshold_raw']>0),'observed_positive_cap_domain_mismatch')
  self._validate_api();self._validate_identity()

 def _validate_api(self):
  a=self.documents['native_api'];p=self.documents['native_api_review'];count=len(self.rows)
  require(a.get('kind')=='original_getCost_imported_current_source_API_result'and a.get('status')=='completed','observed_completed_native_API_required')
  require(a.get('source_public_sha256')==self.refs['capture']['sha256'],'native_API_capture_ref_mismatch')
  require(a.get('Card_count')==a.get('first_API_queries')==a.get('checkpoint_replay_queries')==count,'native_API_not_complete_capture')
  require(a.get('all_per_instance_results_equal_and_inputs_unchanged')is True and a.get('native_original_API_executed')is True,'native_API_CP_or_inputs_not_verified')
  require(a.get('no_native_effect_or_getter_override')is True,'native_API_override_not_excluded')
  require(a.get('Common_constructor_or_Load_executed')is False and a.get('UI_visible_validation_performed')is False and a.get('battle_steps')==0 and a.get('player_legal')is None and a.get('B_server_producer_increment')==0,'native_API_scope_promoted')
  require(p.get('kind')=='independent_actual338_original_getCost_saved_native_result_peer'and p.get('status')=='PASS_BOUNDED_ORIGINAL_API_AND_WHOLE_SET_CP','native_API_independent_review_required')
  require(has_content(p['public_source_refs'],self.refs['native_api'])and has_content(p['public_source_refs'],self.refs['capture']),'native_API_peer_source_ref_mismatch')
  require(p['checks'].get('all338_signed32_first_returns_independently_compared_to_frozen_oracle')is True and p['checks'].get('whole_second338_rows_and_entry_domain_counts_exact_first_pass')is True,'native_API_peer_complete_CP_checks_required')
  for key in ('source_observer_dictionary_replay_and_host_oracle_exact',
   'original_source338_Card64_and_actual_guard_equal_imported_private_input_list',
   'public_private_output_SHA_binding_verified_in_memory',
   'source_Card_cost171_and_ins_rare94_independently_match_manifest_XML',
   'native_required_field_checks_are_frozen_prepare_control_flow_assertions',
   'native_input_unchanged_checks_are_frozen_assert_inputs_and_hook_control_flow',
   'no_saved_battle_effect_or_strategy_entries','failed_closed_is_null','original_getCost_not_overridden','first_CP_source_metrics_equal'):
   require(p['checks'].get(key)is True,'native_API_peer_source_input_or_execution_check_missing')
  require(p['per_pass_reported_nonzero_counts']==a['per_pass_entry_and_domain_counts'],'native_API_peer_counts_mismatch')
  counts=a['per_pass_entry_and_domain_counts']
  require(counts.get('Card_getCost_entries')==count and counts.get('Ins_cost_entries',0)==sum(bool(r['card']['inscription'])for r in self.rows)and counts.get('Rune_cost_entries',0)==sum(bool(r['card']['rune'])for r in self.rows),'native_API_entry_coverage_mismatch')
  require(len(a['per_card'])==count,'native_API_row_count_mismatch')
  for native,row in zip(a['per_card'],self.rows):
   require(native['instance']==row['instance']and native['passed']is True and native['native_signed32']==native['expected_signed32']==row['cost']and native['native_W0_u32']==(row['cost']&0xffffffff),'native_API_row_or_signed_return_mismatch')
  self.api_manifest=a['configuration_required_fields']['explicit_manifest_sha256']
  required=a['configuration_required_fields']
  require(required.get('passed')is True and isinstance(self.api_manifest,str)and re.fullmatch('[0-9a-f]{64}',self.api_manifest)is not None,'native_API_configuration_check_not_passed')
  for key,field_name in (('required_Card_costs','CardConfig_first_match_costs'),('required_ins_rare','Inscription_rare'),('required_rune_rare','Rune_rare'),('required_Rune_SkillConfig','Rune_SkillConfig')):
   require(type(required.get(key))is int and required[key]==len(self.fields[field_name]),'native_API_configuration_coverage_mismatch')
  require(a['configuration_required_fields']['whole_profile_live_equivalence_verified']is False,'native_API_whole_profile_promoted')

 def _validate_identity(self):
  d=self.documents;j=d['identity'];p=d['identity_review'];prior=d['prior_roster'];resolved=d['prior_resolved']
  require(j.get('kind')=='anonymized_cross_epoch_owned_Card_cost_identity_evidence'and j.get('status')=='PASS_PRIVATE_IDENTITY_AND_EXACT64_ANONYMOUS_MAPPING','observed_explicit_identity_source_required')
  require(j.get('counts')=={'original_instances':327,'current_instances':338,'original_full64_unchanged':327,'original_removed':0,'added_current_instances':11},'identity_counts_inconsistent')
  require(j.get('scope',{}).get('same_private_UID_and_all64_bytes_required')is True and j['scope'].get('earlier_native_results_not_rerun')is True,'identity_true_UID_and_full64_scope_required')
  require(j['scope'].get('earlier_configuration_manifest_refreshed')is False and j['scope'].get('new_instance_birth_verified')is False and j['scope'].get('server_or_player_legal')is None,'identity_epoch_or_legality_promoted')
  for key in ('capture','prior_roster','prior_resolved'):require(has_content(j['sources'],self.refs[key]),'observed_identity_source_ref_mismatch')
  require(p.get('kind')=='independent_original327_current338_private_identity_peer'and p.get('status')=='PASS','observed_independent_identity_peer_required')
  require(has_content(p['public_source_refs'],self.refs['identity'])and has_content(p['public_source_refs'],self.refs['capture']),'identity_peer_source_ref_mismatch')
  for key in ('all327_full64_unchanged_and_none_removed','public_mapping_and_new_alias_list_exact','ordinal_coincidence_not_used_as_identity'):require(p['checks'].get(key)is True,'identity_peer_mapping_not_verified')
  for key in ('private_UID_join_reperformed_in_memory','old_card_map_count_and_unique_u64_payload_identity',
   'old_v1_unsigned_UID_sort_and_all327_anonymous14_bindings','current_exact_observer_callback_dictionary_replay_public_equal',
   'current_original64_list_replayed_and_338_anonymous14_bindings','old327_resolved_native_json_readbacks_linked_to_source_roster',
   'raw64_includes_unknown3a_and_tail_without_interpretation'):
   require(p['checks'].get(key)is True,'identity_peer_private_source_join_not_verified')
  require(prior.get('kind')=='anonymized_observed_owned_roster'and prior['privacy'].get('original_uid_exported')is False,'prior_roster_not_anonymous')
  require(resolved.get('source_roster',{}).get('sha256')==self.refs['prior_roster']['sha256'],'prior_birth_roster_binding_mismatch')
  require(len(prior['cards'])==len(resolved['cards'])==327,'prior327_count_changed')
  self.mapping={};seen=set()
  require(len(j['anonymous_mapping'])==327,'identity_mapping_incomplete')
  for mapping,old,birth in zip(j['anonymous_mapping'],prior['cards'],resolved['cards']):
   alias=mapping['current_instance'];require(alias in self.by_alias and alias not in self.mapping,'identity_target_missing_or_duplicate')
   require(mapping['previous_instance']==old['instance_id']==birth['instance_id']and mapping['previous_instance']not in seen,'identity_prior_instance_changed')
   require(mapping['previous_uid_alias']==old['player_json']['uid']and mapping['current_uid_alias']==self.by_alias[alias]['card']['uid'],'identity_anonymous_alias_changed')
   require(mapping['template_id']==old['template_id']==self.by_alias[alias]['card']['id']and birth['native_json_fields']==old['player_json'],'identity_prior_birth_Card14_changed')
   require({k:v for k,v in self.by_alias[alias]['card'].items()if k!='uid'}=={k:v for k,v in old['player_json'].items()if k!='uid'},'identity_same64_but_current_Card14_changed')
   self.mapping[alias]=deepcopy(mapping);seen.add(mapping['previous_instance'])
  added=j['new_current_instance_aliases_requiring_birth_validation']
  require(len(added)==len(set(added))==11 and set(added)==set(self.by_alias)-set(self.mapping),'identity_new_alias_set_changed')

 def _profile_fields(self,catalog,row):
  card=row['card'];checked=[]
  def number(value):
   if not isinstance(value,str)or re.fullmatch('-?(0|[1-9][0-9]*)',value)is None:raise ValueError('noncanonical_numeric_configuration')
   return signed(int(value))
  def field(record,key,expected,label):
   if not isinstance(record,dict)or record.get('ambiguous'):raise ValueError('missing_or_ambiguous_'+label)
   actual=number(record['attributes'][key])
   if actual!=expected:raise ValueError('different_'+label)
   checked.append({'field':label,'value':actual,'configuration_source':deepcopy(record['source'])})
  try:
   field(catalog.cards.get(str(card['id'])),'cost',row['base_cost'],'Card.cost')
   for name,table in [('inscription',catalog.inscriptions),('rune',catalog.runes)]:
    identifier_=card[name]
    if identifier_:
     rare=self.fields['Inscription_rare'if name=='inscription'else'Rune_rare'][str(identifier_)]
     field(table.get(str(identifier_)),'rare',rare,name+'.rare')
   if card['rune']:
    key=str(card['rune']);record=catalog.skills.get(key);expected=self.fields['Rune_SkillConfig'][key]
    field(record,'Prototype',expected['prototype'],'Rune.Skill.Prototype')
    if expected['prototype']==507:
     children=record['children']
     if not children:raise ValueError('missing_Rune507_first_ordered_param')
     value=number(children[0]['attributes']['Value'])
     if value!=expected['param0']:raise ValueError('different_Rune507_first_ordered_param')
     checked.append({'field':'Rune507.first_ordered_param','value':value,'tag':children[0]['tag'],'configuration_source':deepcopy(record['source'])})
  except(KeyError,ValueError,TypeError)as error:return unknown(str(error),checked_required_fields=checked)
  return {'status':'matched_required_fields_only','checked_required_fields':checked,'whole_manifest_equivalent':False}

 def _scope(self):
  return {'capture_window_utc':deepcopy(self.window),'observed_source_scope':deepcopy(self.documents['capture']['snapshot']['scope']),
   'capture_stages_retained':deepcopy(self.documents['capture']['snapshot']['stages']),
   'native_API_stage_separate_from_original_capture':True,'Common_input':'observed48B_not_profile_CommonXML_or_fullLoad',
   'current_full_configuration_fresh_verified':False,'current_session_verified':False,'player_legal':None,'B_main_increment':0}

 def card(self,catalog,card_id):
  identifier(card_id)
  if catalog.native['source']['lib_sha256']!=self.binding['native_library_sha256']:return unknown('observed_ELF_scope_mismatch')
  rows=self.by_id.get(card_id,[])
  if not rows:return unknown('此成本快照未列此CardID，不推論未持有或不可取得',observed_instances=[],source=deepcopy(self.refs['capture']))
  instances=[]
  for row in rows:
   match=self._profile_fields(catalog,row);alias=row['instance'];linked=self.mapping.get(alias)
   instances.append({'instance_namespace':self.refs['capture']['sha256']+'#'+alias,
    'instance_alias':alias,'anonymous_Card14':deepcopy(row['card']),
    'status':'observed_cost_required_fields_matched'if match['status']!='Unknown'else'Unknown',
    'configuration_match':match,'observed_signed32_cost':row['cost']if match['status']!='Unknown'else None,
    'source_cost_components':{k:row[k]for k in ('base_cost','inscription_add','rune_rarity_add','rune_507_reduction','rune_delta')}if match['status']!='Unknown'else None,
    'original_offline_API':{'status':'complete_source_sample_matched_original_getCost_and_CP',
     'source':deepcopy(self.refs['native_api']),'independent_review':deepcopy(self.refs['native_api_review']),
     'executed_manifest_sha256':self.api_manifest,'chosen_manifest_was_executed':catalog.provenance['manifest_sha256']==self.api_manifest,
     'chosen_profile_reexecuted_by_query':False,'live_game_function_called':False},
    'explicit_prior_instance_link':deepcopy(linked),
    'prior_birth_source':deepcopy(self.refs['prior_resolved'])if linked else None,
    'birth_scope':'原327出生來源保持原profile與時期；此provider不重做出生'if linked else'新增實例；此成本provider未驗出生',
    'player_legal':None})
  return {'status':'observed_current_cost_snapshot_projection','source':deepcopy(self.refs['capture']),
   'identity_source':deepcopy(self.refs['identity']),'identity_review':deepcopy(self.refs['identity_review']),
   'CardID':card_id,'instances':instances,'scope':self._scope(),
   'coverage':{'source_instances':len(self.rows),'required_Card_cost_IDs':len(self.fields['CardConfig_first_match_costs']),
    'required_ins_rare_IDs':len(self.fields['Inscription_rare']),'original_API_first_queries':len(self.rows),
    'original_API_CP_queries':len(self.rows),'Rune_API_coverage':False,'ins_rare7_to9_API_coverage':False}}

 def constraints(self,catalog,mode):
  require(mode=='standard','unsupported_player_constraints_mode')
  if catalog.native['source']['lib_sha256']!=self.binding['native_library_sha256']:return unknown('observed_ELF_scope_mismatch')
  return {'status':'observed_standard_player_UI_constraints','source':deepcopy(self.refs['capture']),
   'values':deepcopy(self.caps),'semantics':{'standard_deck_max_cost':'普通牌組成本上限，不是CardID或貨幣',
    'standard_deck_UI_signed_min8':'普通布陣UI槽位，不是同時場上容量',
    'further_evolve_UI_threshold_raw':'繼續升階UI閾，不是所有卡硬等級上限'},
   'Common_cost_input':{'inscription9_i32':deepcopy(self.ins),'rune3_i32':deepcopy(self.rune)},
   'all_inventory_cost_is_not_a_deck':True,'mode_legality_unknown':True,'scope':self._scope()}
