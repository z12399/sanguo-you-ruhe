"""Ledger-independent typed C64 per-manifest definition adapter, not full-query acceptance."""
from copy import deepcopy
from pathlib import Path
from sanguo.native_evidence import NativeEvidenceError,strict_json,verified_bytes,local_path,unknown

MODE='per_manifest_selected_rows_v1'
LIBRARY='31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a'
PROFILES={
 'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149':'packaged',
 'ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf':'runtime_candidate',
}

def require(ok,why):
 if not ok:raise NativeEvidenceError(why)

def ids(value,why):
 require(isinstance(value,list)and all(type(i)is int and 0<i<1<<31 for i in value),why)
 require(len(value)==len(set(value)),why+'_duplicate')
 return list(value)

def c64_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria');expected=spec.get('criteria')
 return (peer.get('kind')=='independent_C64_complete_selected52_54_twelve_criteria_full_acceptance'
  and peer.get('status')=='PASS_FULL_SELECTED52_PACKAGED_54_CACHE_TWELVE_CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==64
  and peer.get('full_selected_scope_accepted')is True
  and isinstance(rows,dict)and isinstance(expected,dict)and len(rows)==len(expected)==12
  and set(rows)==set(expected)
  and all(isinstance(v,dict)and v.get('status')=='accepted_complete_selected_scope'and v.get('remaining_blockers')==[]for v in rows.values()))

class ManifestDefinitionDomains:
 """Keep a54-ID family index and two independent52/54 definition domains."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C64_typed_source_objects_required')
  require(spec.get('prototype')==64 and type(spec.get('prototype'))is int,'unsupported_per_manifest_family')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C64_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and len(criteria)==12 and all(isinstance(v,dict)and v.get('status')=='Accepted_full_scope'for v in criteria.values()),'C64_twelve_accepted_spec_criteria_required')
  require(c64_review_accepted(spec,peer),'C64_exact_independent_review_schema_required')
  peer_domain=peer.get('selected_manifest_domain')
  require(isinstance(peer_domain,dict)and spec.get('selected_manifest_domain_and_differences')==peer_domain,'C64_peer_manifest_domain_not_bound')
  peer_profiles=peer_domain.get('per_manifest')
  require(isinstance(peer_profiles,list)and len(peer_profiles)==2 and all(isinstance(x,dict)for x in peer_profiles),'C64_peer_two_manifest_profiles_required')
  peer_profiles={x.get('manifest',{}).get('sha256'):x for x in peer_profiles}
  require(set(peer_profiles)==set(PROFILES),'C64_peer_profile_manifest_mismatch')
  source_policy=policy.get('source_policy');require(isinstance(source_policy,dict),'C64_explicit_native_library_scope_required')
  library=source_policy.get('library');require(isinstance(library,dict),'C64_explicit_native_library_scope_required')
  require(policy.get('prototype')==64 and library.get('sha256')==LIBRARY and library.get('bytes')==19307264,'C64_explicit_native_library_scope_required')
  require(isinstance(manifest_refs,list)and all(isinstance(r,dict)and set(r)=={'file','bytes','sha256'}for r in manifest_refs),'C64_typed_manifest_refs_required')
  refs={r['sha256']:deepcopy(r)for r in manifest_refs}
  require(len(refs)==len(manifest_refs)==2 and set(refs)==set(PROFILES),'C64_two_exact_manifest_refs_required')
  scope=spec.get('scope',{});declared=scope.get('per_manifest_selected_scope')
  require(isinstance(declared,dict)and set(declared)==set(refs),'C64_per_manifest_scope_required_no_union_fallback')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C64_invalid_family_index_IDs')
  require(type(scope.get('selected_skill_count'))is int and scope['selected_skill_count']==len(self.index_ids),'C64_index_count_mismatch')
  groups=spec.get('rows');require(isinstance(groups,list)and len(groups)==2,'C64_two_row_profile_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict),'C64_invalid_profile_group')
   origin=group.get('manifest_source');require(isinstance(origin,dict),'C64_profile_manifest_ref_mismatch');digest=origin.get('sha256')
   require(digest in refs and digest not in domains and origin==refs[digest],'C64_profile_manifest_ref_mismatch')
   require(group.get('name')==PROFILES[digest]and group.get('manifest')==origin['file'],'C64_profile_name_or_locator_mismatch')
   claim=declared[digest]
   require(isinstance(claim,dict)and claim.get('profile')==PROFILES[digest]and claim.get('manifest')==origin,'C64_declared_manifest_scope_mismatch')
   require(claim==peer_profiles[digest],'C64_declared_ID_scope_differs_from_full_peer')
   selected=ids(claim.get('selected_skill_ids'),'C64_invalid_manifest_selected_IDs')
   require(type(claim.get('selected_skill_count'))is int and claim['selected_skill_count']==len(selected),'C64_manifest_count_mismatch')
   raw=group.get('selected_rows');require(isinstance(raw,list)and type(group.get('row_count'))is int and group['row_count']==len(raw)==len(selected),'C64_selected_row_count_mismatch')
   rows={}
   for source in raw:
    require(isinstance(source,dict),'C64_invalid_selected_row')
    identifier=source.get('skill_id');require(type(identifier)is int and 0<identifier<1<<31 and identifier not in rows,'C64_invalid_or_duplicate_selected_row_ID')
    attrs=source.get('attributes');children=source.get('raw_children')
    require(isinstance(attrs,dict)and attrs.get('ID')==str(identifier)and attrs.get('Prototype')=='64','C64_selected_row_identity_mismatch')
    require(isinstance(children,list)and all(isinstance(n,dict)and type(n.get('tag'))is str and isinstance(n.get('attributes'),dict)for n in children),'C64_invalid_raw_children')
    require('ordered_param_nodes'not in source,'C64_ambiguous_existing_param_alias')
    row=deepcopy(source);row['ordered_param_nodes']=[deepcopy(n)for n in children if n['tag'].startswith('param')]
    rows[identifier]=row
   require(set(rows)==set(selected),'C64_manifest_selected_rows_ID_mismatch')
   domains[digest]={'manifest':deepcopy(origin),'profile':PROFILES[digest],'selected_ids':selected,'rows':rows}
  union=set().union(*(set(v['selected_ids'])for v in domains.values()))
  require(union==set(self.index_ids),'C64_global_index_not_union_of_manifest_domains')
  packaged=next(v for v in domains.values()if v['profile']=='packaged');runtime=next(v for v in domains.values()if v['profile']=='runtime_candidate')
  require(scope.get('packaged_rows')==len(packaged['selected_ids'])and scope.get('runtime_candidate_rows')==len(runtime['selected_ids']),'C64_scope_profile_count_mismatch')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=library['sha256']

 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C64的兩份已接受定義域，不能用聯集或鄰近版本補列',prototype=64)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C64可讀規格範圍',prototype=64)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':64,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:
   reason='此ID只在其他已列manifest定義域，不適用目前版本'if identifier in self.index_ids else'此SkillID不在已接受C64 selected索引'
   return unknown(reason,skill_id=identifier,prototype=64,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=identifier in self.index_ids)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':64,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':64,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='64'}
  require(actual==set(domain['selected_ids']),'C64_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C64_catalog_selected_definition_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}

def domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict),'typed_C64_descriptor_required')
 require(set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C64_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and descriptor['prototype']==64 and descriptor['selection_mode']==MODE,'unsupported_per_manifest_descriptor')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']));policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 proof=spec.get('acceptance',{}).get('independent_peer',{})
 require(proof.get('sha256')==descriptor['independent_review']['sha256']and proof.get('bytes')==descriptor['independent_review']['bytes'],'C64_independent_review_not_bound')
 prior=spec['acceptance'].get('prior_immutable_pending_spec',{})
 require(any(x.get('sha256')==prior.get('sha256')and x.get('bytes')==prior.get('bytes')for x in peer.get('accepted_subjects',[])),'C64_peer_not_bound_to_accepted_predecessor')
 policy_ref=descriptor['source_policy_evidence']
 require(any(x.get('sha256')==policy_ref['sha256']and x.get('bytes')==policy_ref['bytes']for x in spec.get('source_refs',[])),'C64_library_policy_source_not_in_accepted_closure')
 for pin in descriptor['configuration_manifests']:verified_bytes(root,pin)
 return ManifestDefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])

def load_c64_domains(root,descriptor_path):
 root=Path(root).resolve()
 return domains_from_descriptor(root,strict_json(local_path(root,descriptor_path).read_bytes()))


import re
MODE240='raw_selected_skill_rows_two_profiles_v1'
CRITERIA240={'version_and_selected_ID_scope','constructor_and_initialization','trigger_and_queue_order','conditions_and_ConditionStar','targets_and_source_identity','all_selected_params_and_numeric_policy','duration_expiry_reentry_and_stacking','resistance_bypass_dispel_and_cross_effects','randomness_and_candidate_order','native_differential_branch_cases','complete_battle_and_checkpoint_regression','independent_full_scope_review'}
C240_PEER_PROFILE={next(k for k,v in PROFILES.items()if v=='packaged'):'packaged',next(k for k,v in PROFILES.items()if v=='runtime_candidate'):'cache'}

def c240_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria');expected=spec.get('criteria')
 return(peer.get('kind')=='independent_C240_complete_selected4_twelve_criteria_full_acceptance'
  and peer.get('status')=='PASS_FULL_SELECTED4_BOTH_MANIFESTS_TWELVE_CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==240
  and peer.get('full_selected_scope_accepted')is True
  and isinstance(rows,dict)and isinstance(expected,dict)and set(rows)==set(expected)==CRITERIA240
  and all(isinstance(v,dict)and v.get('status')=='accepted_complete_selected_scope'and v.get('remaining_blockers')==[]for v in rows.values()))

class C240DefinitionDomains:
 """C240's original id/children dictionaries; raw spec is never reshaped."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C240_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==240 and spec.get('schema_version')=='1.0','unsupported_C240_spec_schema')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C240_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA240 and all(isinstance(x,dict)and x.get('status')=='Accepted_full_scope'and x.get('remaining')==[]for x in criteria.values()),'C240_twelve_accepted_criteria_required')
  require(c240_review_accepted(spec,peer),'C240_exact_independent_review_schema_required')
  require(policy==spec,'C240_policy_must_be_this_exact_accepted_spec')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C240_explicit_accepted_scope_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(isinstance(x,dict)and set(x)=={'file','bytes','sha256'}for x in manifest_refs),'C240_two_typed_manifest_refs_required')
  refs={x['sha256']:deepcopy(x)for x in manifest_refs};require(set(refs)==set(PROFILES),'C240_exact_manifest_refs_required')
  require(scope.get('manifest')==refs[next(k for k,v in PROFILES.items()if v=='runtime_candidate')],'C240_primary_runtime_manifest_ref_mismatch')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C240_invalid_family_index_IDs')
  peer_groups=peer.get('selected_manifest_domain');require(isinstance(peer_groups,list)and len(peer_groups)==2,'C240_two_peer_domains_required')
  peer_domains={}
  for group in peer_groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids'},'C240_exact_peer_domain_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C240_peer_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in peer_domains and origin==refs[digest]and group['profile']==C240_PEER_PROFILE[digest],'C240_peer_profile_manifest_mismatch')
   peer_domains[digest]=ids(group['selected_skill_ids'],'C240_peer_selected_IDs_invalid')
  require(set(peer_domains)==set(refs),'C240_peer_manifest_set_mismatch')
  groups=scope.get('manifests');require(isinstance(groups,list)and len(groups)==2,'C240_two_raw_profile_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C240_exact_raw_group_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C240_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in domains and origin==refs[digest]and group['profile']==PROFILES[digest],'C240_spec_profile_manifest_mismatch')
   selected=ids(group['selected_skill_ids'],'C240_selected_IDs_invalid')
   require(selected==peer_domains[digest],'C240_peer_spec_ID_order_or_domain_mismatch')
   raw=group['raw_selected_rows_unchanged']
   require(type(group['selected_count'])is int and group['selected_count']==len(selected)and isinstance(raw,list)and len(raw)==len(selected),'C240_selected_row_count_mismatch')
   rows={}
   for source in raw:
    require(isinstance(source,dict),'C240_raw_row_required');raw_id=source.get('id')
    require(isinstance(raw_id,str)and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C240_canonical_source_ID_required')
    identifier=int(raw_id);require(0<identifier<1<<31 and identifier not in rows,'C240_invalid_or_duplicate_row_ID')
    attrs=source.get('attributes');children=source.get('children')
    require(isinstance(attrs,dict)and attrs.get('ID')==raw_id and attrs.get('Prototype')=='240'and source.get('prototype')=='240','C240_raw_identity_or_prototype_mismatch')
    require(isinstance(children,list)and children==[]and source.get('params')=={},'C240_declared_empty_param_domain_required')
    require(all(attrs.get(x)==''for x in ['Condition','ConditionStar','Summon','Effect','EffectA']),'C240_declared_empty_condition_domain_required')
    require(not set(source)&{'skill_id','raw_children','ordered_param_nodes'},'C240_ambiguous_existing_alias')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected,'C240_raw_rows_order_or_IDs_mismatch')
   domains[digest]={'manifest':deepcopy(origin),'profile':group['profile'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs)and set().union(*(set(v['selected_ids'])for v in domains.values()))==set(self.index_ids),'C240_family_union_or_manifest_set_mismatch')
  for digest,domain in domains.items():
   field='packaged_selected_count'if PROFILES[digest]=='packaged'else'runtime_selected_count'
   require(type(scope.get(field))is int and scope[field]==len(domain['selected_ids']),'C240_profile_count_mismatch')
  runtime=next(v for k,v in domains.items()if PROFILES[k]=='runtime_candidate')
  require(spec.get('rows')==next(g['raw_selected_rows_unchanged']for g in groups if g['profile']=='runtime_candidate'),'C240_primary_rows_not_runtime_raw_rows')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']
 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C240的兩份已接受定義域，不能用聯集或鄰近版本補列',prototype=240)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C240可讀規格範圍',prototype=240)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':240,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:
   reason='此ID只在其他已列manifest定義域，不適用目前版本'if identifier in self.index_ids else'此SkillID不在已接受C240 selected索引'
   return unknown(reason,skill_id=identifier,prototype=240,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=identifier in self.index_ids)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':240,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':240,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='240'}
  require(actual==set(domain['selected_ids']),'C240_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C240_catalog_selected_definition_mismatch')
   original={k:v for k,v in row.items()if k not in {'skill_id','raw_children','ordered_param_nodes'}}
   require(catalog.skill(identifier)==original,'C240_catalog_complete_original_row_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}


def c240_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C240_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and type(descriptor['prototype'])is int and descriptor['prototype']==240 and descriptor['selection_mode']==MODE240,'unsupported_C240_descriptor')
 require(descriptor['source_policy_evidence']==descriptor['source'],'C240_policy_ref_must_equal_accepted_spec_ref')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']))
 policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True,'C240_accepted_metadata_required')
 proof=acceptance.get('independent_peer');require(isinstance(proof,dict)and proof.get('bytes')==descriptor['independent_review']['bytes']and proof.get('sha256')==descriptor['independent_review']['sha256'],'C240_independent_full_peer_ref_not_bound')
 require(isinstance(spec.get('source_refs'),list),'C240_typed_accepted_source_refs_required')
 require(any(isinstance(x,dict)and x.get('bytes')==proof.get('bytes')and x.get('sha256')==proof.get('sha256')for x in spec['source_refs']),'C240_full_peer_missing_from_accepted_source_closure')
 prior=acceptance.get('prior_immutable_pending_spec');subjects=peer.get('accepted_subjects')
 require(isinstance(prior,dict)and isinstance(prior.get('file'),str)and isinstance(subjects,dict)and subjects.get(Path(prior['file']).name)==prior,'C240_peer_not_bound_to_exact_pending_predecessor')
 require(isinstance(descriptor['configuration_manifests'],list),'C240_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C240DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])

DOMAIN_HANDLERS={(64,MODE):domains_from_descriptor,(240,MODE240):c240_domains_from_descriptor}


# C62 exact accepted source schema; five-family prefix above remains original bytes.
MODE62='raw_selected_C62_skill_rows_two_profiles_v1'
CRITERIA62={'version_and_selected_ID_scope','constructor_and_initialization','trigger_and_queue_order','conditions_and_ConditionStar','targets_and_source_identity','all_selected_params_and_numeric_policy','duration_expiry_reentry_and_stacking','resistance_bypass_dispel_and_cross_effects','randomness_and_candidate_order','native_differential_branch_cases','complete_battle_and_checkpoint_regression','independent_full_scope_review'}
C62_PEER_PROFILE={next(k for k,v in PROFILES.items()if v=='packaged'):'packaged',next(k for k,v in PROFILES.items()if v=='runtime_candidate'):'cache'}

def c62_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria');expected=spec.get('criteria')
 return(peer.get('kind')=='independent_C62_complete_selected45_46_twelve_criteria_full_acceptance'
  and peer.get('status')=='PASS_FULL_SELECTED45_46_TWO_MANIFESTS_TWELVE_CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==62
  and peer.get('full_selected_scope_accepted')is True
  and peer.get('mechanism_evidence_sufficient')is True
  and isinstance(rows,dict)and isinstance(expected,dict)and set(rows)==set(expected)==CRITERIA62
  and all(isinstance(v,dict)and v.get('status')=='accepted_complete_selected_scope'and v.get('mechanism_evidence_sufficient')is True and v.get('remaining_blockers')==[]for v in rows.values()))

class C62DefinitionDomains:
 """C62's original id/children dictionaries; raw spec is never reshaped."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C62_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==62 and spec.get('schema_version')=='1.0','unsupported_C62_spec_schema')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C62_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA62 and all(isinstance(x,dict)and x.get('status')=='Accepted_full_scope'and x.get('remaining')==[]for x in criteria.values()),'C62_twelve_accepted_criteria_required')
  require(c62_review_accepted(spec,peer),'C62_exact_independent_review_schema_required')
  require(policy==spec,'C62_policy_must_be_this_exact_accepted_spec')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C62_explicit_accepted_scope_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(isinstance(x,dict)and set(x)=={'file','bytes','sha256'}for x in manifest_refs),'C62_two_typed_manifest_refs_required')
  refs={x['sha256']:deepcopy(x)for x in manifest_refs};require(set(refs)==set(PROFILES),'C62_exact_manifest_refs_required')
  require(scope.get('manifest')==refs[next(k for k,v in PROFILES.items()if v=='runtime_candidate')],'C62_primary_runtime_manifest_ref_mismatch')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C62_invalid_family_index_IDs')
  peer_groups=peer.get('selected_manifest_domain');require(isinstance(peer_groups,list)and len(peer_groups)==2,'C62_two_peer_domains_required')
  peer_domains={}
  for group in peer_groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_count','selected_skill_ids'},'C62_exact_peer_domain_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C62_peer_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in peer_domains and origin==refs[digest]and group['profile']==C62_PEER_PROFILE[digest],'C62_peer_profile_manifest_mismatch')
   peer_domains[digest]=ids(group['selected_skill_ids'],'C62_peer_selected_IDs_invalid')
   require(type(group['selected_count'])is int and group['selected_count']==len(peer_domains[digest]),'C62_peer_count_mismatch')
  require(set(peer_domains)==set(refs),'C62_peer_manifest_set_mismatch')
  groups=scope.get('manifests');require(isinstance(groups,list)and len(groups)==2,'C62_two_raw_profile_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'name','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C62_exact_raw_group_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C62_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in domains and origin==refs[digest]and group['name']==C62_PEER_PROFILE[digest],'C62_spec_profile_manifest_mismatch')
   selected=ids(group['selected_skill_ids'],'C62_selected_IDs_invalid')
   require(selected==peer_domains[digest],'C62_peer_spec_ID_order_or_domain_mismatch')
   raw=group['raw_selected_rows_unchanged']
   require(type(group['selected_count'])is int and group['selected_count']==len(selected)and isinstance(raw,list)and len(raw)==len(selected),'C62_selected_row_count_mismatch')
   rows={}
   for source in raw:
    require(isinstance(source,dict),'C62_raw_row_required');raw_id=source.get('id')
    require(isinstance(raw_id,str)and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C62_canonical_source_ID_required')
    identifier=int(raw_id);require(0<identifier<1<<31 and identifier not in rows,'C62_invalid_or_duplicate_row_ID')
    attrs=source.get('attributes');children=source.get('children')
    require(isinstance(attrs,dict)and attrs.get('ID')==raw_id and attrs.get('Prototype')=='62'and source.get('prototype')=='62','C62_raw_identity_or_prototype_mismatch')
    require(isinstance(children,list)and len(children)==3,'C62_three_ordered_param_children_required')
    require([x.get('tag')for x in children if isinstance(x,dict)]==['param1','param2','param3'],'C62_exact_param_order_required')
    for child in children:require(set(child)=={'tag','attributes'}and isinstance(child['attributes'],dict)and set(child['attributes'])=={'Value'},'C62_exact_param_child_schema_required')
    params=source.get('params');require(isinstance(params,dict)and params=={x['tag']:x['attributes']['Value']for x in children},'C62_raw_params_children_mismatch')
    domains_allowed=[{50,55,70,75,85,100,101,202},{0,1,2,3,4,5,9,20},{0,1}]
    for child,allowed in zip(children,domains_allowed):
     value=child['attributes']['Value'];require(isinstance(value,str)and re.fullmatch(r'0|[1-9][0-9]*',value,flags=re.ASCII)is not None and int(value)in allowed,'C62_selected_param_literal_domain_required')
    require(all(attrs.get(x)==''for x in ['Condition','ConditionStar'])and attrs.get('Summon')in {'','1'},'C62_declared_condition_and_Summon_domain_required')
    require(not set(source)&{'skill_id','raw_children','ordered_param_nodes'},'C62_ambiguous_existing_alias')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected,'C62_raw_rows_order_or_IDs_mismatch')
   domains[digest]={'manifest':deepcopy(origin),'profile':group['name'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs)and set().union(*(set(v['selected_ids'])for v in domains.values()))==set(self.index_ids),'C62_family_union_or_manifest_set_mismatch')
  require([len(domains[d]['selected_ids'])for d in PROFILES]==[45,46],'C62_fixed45_46_domain_count_mismatch')
  require(spec.get('rows')==next(g['raw_selected_rows_unchanged']for g in groups if g['name']=='cache'),'C62_primary_rows_not_cache_raw_rows')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']
 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C62的兩份已接受定義域，不能用聯集或鄰近版本補列',prototype=62)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C62可讀規格範圍',prototype=62)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':62,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:
   reason='此ID只在其他已列manifest定義域，不適用目前版本'if identifier in self.index_ids else'此SkillID不在已接受C62 selected索引'
   return unknown(reason,skill_id=identifier,prototype=62,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=identifier in self.index_ids)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':62,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':62,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='62'}
  require(actual==set(domain['selected_ids']),'C62_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C62_catalog_selected_definition_mismatch')
   original={k:v for k,v in row.items()if k not in {'skill_id','raw_children','ordered_param_nodes'}}
   require(catalog.skill(identifier)==original,'C62_catalog_complete_original_row_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}


def c62_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C62_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and type(descriptor['prototype'])is int and descriptor['prototype']==62 and descriptor['selection_mode']==MODE62,'unsupported_C62_descriptor')
 require(descriptor['source_policy_evidence']==descriptor['source'],'C62_policy_ref_must_equal_accepted_spec_ref')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']))
 policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True,'C62_accepted_metadata_required')
 proof=acceptance.get('reviewer');require(isinstance(proof,dict)and proof.get('bytes')==descriptor['independent_review']['bytes']and proof.get('sha256')==descriptor['independent_review']['sha256'],'C62_independent_full_peer_ref_not_bound')
 require(isinstance(spec.get('source_refs'),list),'C62_typed_accepted_source_refs_required')
 require(any(isinstance(x,dict)and x.get('bytes')==proof.get('bytes')and x.get('sha256')==proof.get('sha256')for x in spec['source_refs']),'C62_full_peer_missing_from_accepted_source_closure')
 metadata=spec.get('accepted_update003');require(isinstance(metadata,dict)and metadata.get('kind')=='C62_only_acceptance_metadata_after_independent_full_peer','C62_exact_accepted_metadata_required')
 require(metadata.get('full_peer')==proof,'C62_accepted_metadata_peer_mismatch')
 prior=metadata.get('prior_pending_spec');subjects=peer.get('accepted_subjects')
 require(isinstance(prior,dict)and isinstance(prior.get('file'),str)and isinstance(subjects,dict)and subjects.get(Path(prior['file']).name)==prior,'C62_peer_not_bound_to_exact_pending_predecessor')
 require(isinstance(descriptor['configuration_manifests'],list),'C62_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C62DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])


DOMAIN_HANDLERS={(64,MODE):domains_from_descriptor,(240,MODE240):c240_domains_from_descriptor,(62,MODE62):c62_domains_from_descriptor}


# C40 exact accepted source schema; six-family prefix above remains original bytes.
MODE40='raw_selected_C40_skill_rows_two_profiles_v1'
CRITERIA40={'version_and_selected_ID_scope','constructor_and_initialization','trigger_and_queue_order','conditions_and_ConditionStar','targets_and_source_identity','all_selected_params_and_numeric_policy','duration_expiry_reentry_and_stacking','resistance_bypass_dispel_and_cross_effects','randomness_and_candidate_order','native_differential_branch_cases','complete_battle_and_checkpoint_regression','independent_full_scope_review'}
C40_PEER_PROFILE={next(k for k,v in PROFILES.items()if v=='packaged'):'packaged',next(k for k,v in PROFILES.items()if v=='runtime_candidate'):'cache'}

def c40_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria');expected=spec.get('criteria')
 return(peer.get('kind')=='independent_C40_complete_selected71_by_two_manifests_twelve_criteria_full_acceptance'
  and peer.get('status')=='PASS_FULL_SELECTED71_BOTH_MANIFESTS_TWELVE_CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==40
  and peer.get('full_selected_scope_accepted')is True
  and isinstance(rows,dict)and isinstance(expected,dict)and set(rows)==set(expected)==CRITERIA40
  and all(isinstance(v,dict)and v.get('status')=='Accepted_full_scope' and v.get('remaining_blockers')==[]for v in rows.values()))

class C40DefinitionDomains:
 """C40's original id/children dictionaries; raw spec is never reshaped."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C40_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==40 and spec.get('schema_version')=='1.0','unsupported_C40_spec_schema')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C40_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA40 and all(isinstance(x,dict)and x.get('status')=='Accepted_full_scope'and x.get('remaining')==[]for x in criteria.values()),'C40_twelve_accepted_criteria_required')
  require(c40_review_accepted(spec,peer),'C40_exact_independent_review_schema_required')
  require(policy==spec,'C40_policy_must_be_this_exact_accepted_spec')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C40_explicit_accepted_scope_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(isinstance(x,dict)and set(x)=={'file','bytes','sha256'}for x in manifest_refs),'C40_two_typed_manifest_refs_required')
  refs={x['sha256']:deepcopy(x)for x in manifest_refs};require(set(refs)==set(PROFILES),'C40_exact_manifest_refs_required')
  require(scope.get('manifest')==refs[next(k for k,v in PROFILES.items()if v=='runtime_candidate')],'C40_primary_runtime_manifest_ref_mismatch')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C40_invalid_family_index_IDs')
  peer_groups=peer.get('selected_manifest_domain');require(isinstance(peer_groups,list)and len(peer_groups)==2,'C40_two_peer_domains_required')
  peer_domains={}
  for group in peer_groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_count','selected_skill_ids'},'C40_exact_peer_domain_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C40_peer_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in peer_domains and origin==refs[digest]and group['profile']==C40_PEER_PROFILE[digest],'C40_peer_profile_manifest_mismatch')
   peer_domains[digest]=ids(group['selected_skill_ids'],'C40_peer_selected_IDs_invalid')
   require(type(group['selected_count'])is int and group['selected_count']==len(peer_domains[digest]),'C40_peer_count_mismatch')
  require(set(peer_domains)==set(refs),'C40_peer_manifest_set_mismatch')
  groups=scope.get('manifests');require(isinstance(groups,list)and len(groups)==2,'C40_two_raw_profile_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'name','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C40_exact_raw_group_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C40_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in domains and origin==refs[digest]and group['name']==C40_PEER_PROFILE[digest],'C40_spec_profile_manifest_mismatch')
   selected=ids(group['selected_skill_ids'],'C40_selected_IDs_invalid')
   require(selected==peer_domains[digest],'C40_peer_spec_ID_order_or_domain_mismatch')
   raw=group['raw_selected_rows_unchanged']
   require(type(group['selected_count'])is int and group['selected_count']==len(selected)and isinstance(raw,list)and len(raw)==len(selected),'C40_selected_row_count_mismatch')
   rows={}
   for source in raw:
    require(isinstance(source,dict),'C40_raw_row_required');raw_id=source.get('id')
    require(isinstance(raw_id,str)and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C40_canonical_source_ID_required')
    identifier=int(raw_id);require(0<identifier<1<<31 and identifier not in rows,'C40_invalid_or_duplicate_row_ID')
    attrs=source.get('attributes');children=source.get('children')
    require(isinstance(attrs,dict)and attrs.get('ID')==raw_id and attrs.get('Prototype')=='40'and source.get('prototype')=='40','C40_raw_identity_or_prototype_mismatch')
    require(isinstance(children,list)and len(children)==2,'C40_two_ordered_param_children_required')
    require([x.get('tag')for x in children if isinstance(x,dict)]==['param1','param2'],'C40_exact_param_order_required')
    for child in children:require(set(child)=={'tag','attributes'}and isinstance(child['attributes'],dict)and set(child['attributes'])=={'Value'},'C40_exact_param_child_schema_required')
    params=source.get('params');require(isinstance(params,dict)and params=={x['tag']:x['attributes']['Value']for x in children},'C40_raw_params_children_mismatch')
    domains_allowed=[{5,6,7,8,10,20,25,30,40,50,55,60,65,70,75,80,90,100,101},{10,15,20,25,30,35,40,45,50,60,65,70,80,90,95,100,110,120,125,140,150,160,180,400,500}]
    for child,allowed in zip(children,domains_allowed):
     value=child['attributes']['Value'];require(isinstance(value,str)and re.fullmatch(r'0|[1-9][0-9]*',value,flags=re.ASCII)is not None and int(value)in allowed,'C40_selected_param_literal_domain_required')
    require(attrs.get('Condition')in {'','a23','a100','d2','d3','d4','d5'}and attrs.get('ConditionStar')==attrs.get('Summon')=='','C40_declared_condition_and_Summon_domain_required')
    require(not set(source)&{'skill_id','raw_children','ordered_param_nodes'},'C40_ambiguous_existing_alias')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected,'C40_raw_rows_order_or_IDs_mismatch')
   domains[digest]={'manifest':deepcopy(origin),'profile':group['name'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs)and set().union(*(set(v['selected_ids'])for v in domains.values()))==set(self.index_ids),'C40_family_union_or_manifest_set_mismatch')
  require([len(domains[d]['selected_ids'])for d in PROFILES]==[71,71],'C40_fixed71_71_domain_count_mismatch')
  require(spec.get('rows')==next(g['raw_selected_rows_unchanged']for g in groups if g['name']=='cache'),'C40_primary_rows_not_cache_raw_rows')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']
 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C40的兩份已接受定義域，不能用聯集或鄰近版本補列',prototype=40)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C40可讀規格範圍',prototype=40)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':40,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:
   reason='此ID只在其他已列manifest定義域，不適用目前版本'if identifier in self.index_ids else'此SkillID不在已接受C40 selected索引'
   return unknown(reason,skill_id=identifier,prototype=40,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=identifier in self.index_ids)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':40,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':40,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='40'}
  require(actual==set(domain['selected_ids']),'C40_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C40_catalog_selected_definition_mismatch')
   original={k:v for k,v in row.items()if k not in {'skill_id','raw_children','ordered_param_nodes'}}
   require(catalog.skill(identifier)==original,'C40_catalog_complete_original_row_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}


def c40_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C40_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and type(descriptor['prototype'])is int and descriptor['prototype']==40 and descriptor['selection_mode']==MODE40,'unsupported_C40_descriptor')
 require(descriptor['source_policy_evidence']==descriptor['source'],'C40_policy_ref_must_equal_accepted_spec_ref')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']))
 policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True,'C40_accepted_metadata_required')
 proof=acceptance.get('independent_peer');require(isinstance(proof,dict)and proof.get('bytes')==descriptor['independent_review']['bytes']and proof.get('sha256')==descriptor['independent_review']['sha256'],'C40_independent_full_peer_ref_not_bound')
 require(isinstance(spec.get('source_refs'),list),'C40_typed_accepted_source_refs_required')
 require(any(isinstance(x,dict)and x.get('bytes')==proof.get('bytes')and x.get('sha256')==proof.get('sha256')for x in spec['source_refs']),'C40_full_peer_missing_from_accepted_source_closure')
 metadata=spec.get('accepted_update023');require(isinstance(metadata,dict)and metadata.get('kind')=='C40_only_acceptance_metadata_after_independent_full_peer','C40_exact_accepted_metadata_required')
 require(metadata.get('full_peer')==proof,'C40_accepted_metadata_peer_mismatch')
 prior=metadata.get('prior_pending_spec');subjects=peer.get('accepted_subjects')
 require(isinstance(prior,dict)and isinstance(prior.get('file'),str)and isinstance(subjects,dict)and subjects.get(Path(prior['file']).name)==prior,'C40_peer_not_bound_to_exact_pending_predecessor')
 require(isinstance(descriptor['configuration_manifests'],list),'C40_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C40DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])


DOMAIN_HANDLERS={**DOMAIN_HANDLERS,(40,MODE40):c40_domains_from_descriptor}


# Typed C334 extends the same registry. The complete C7 prefix remains exact.
MODE334='raw_selected_C334_constructor_trait_two_profiles_v1'
CRITERIA334=set(CRITERIA40)
C334_IDS=[725,757,2826,2929]
C334_PROFILE={next(k for k,v in PROFILES.items()if v=='packaged'):'packaged',next(k for k,v in PROFILES.items()if v=='runtime_candidate'):'cache'}

C334_PENDING_SPEC_REF={'file':'outputs/prototype334-readable-spec-20261101/full-candidate010/spec010.public.json','bytes':81768,'sha256':'a8edc2282f96ca95281f38e9be1f096b9672708cabca54d2c0efe66dadade551'}

def c334_pending_reference(value):
 return(isinstance(value,dict)and set(value)=={'file','bytes','sha256'}
  and type(value.get('file'))is str and bool(value['file'])
  and type(value.get('bytes'))is int and value['bytes']>0
  and type(value.get('sha256'))is str and re.fullmatch('[0-9a-f]{64}',value['sha256'])is not None
  and value==C334_PENDING_SPEC_REF)

def c334_pending_lineage(metadata,peer):
 if not isinstance(metadata,dict)or not isinstance(peer,dict):return False
 subject=peer.get('subject_spec')
 return(c334_pending_reference(subject)
  and c334_pending_reference(metadata.get('prior_pending_spec'))
  and c334_pending_reference(metadata.get('peer_subject_spec_not_relabelled'))
  and metadata['prior_pending_spec']==subject and metadata['peer_subject_spec_not_relabelled']==subject)


def c334_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria_assessments');expected=spec.get('criteria')
 return(peer.get('kind')=='independent_full_selected_C334_twelve_criteria_verdict'
  and peer.get('verdict')=='FULL_SELECTED_SCOPE_ACCEPTED'
  and type(peer.get('prototype'))is int and peer['prototype']==334
  and peer.get('full_spec_accepted_by_this_independent_review')is True
  and peer.get('exact_selected_IDs_each_profile')==C334_IDS
  and peer.get('profiles')==['packaged','cache']and peer.get('library_sha256')==LIBRARY
  and c334_pending_reference(peer.get('subject_spec'))
  and peer.get('blocking_findings')==[]and peer.get('remaining_selected_scope_blockers')==[]
  and isinstance(rows,dict)and isinstance(expected,dict)and set(rows)==set(expected)==CRITERIA334
  and all(isinstance(v,dict)and v.get('accepted_for_declared_selected_scope')is True and v.get('remaining')==[]for v in rows.values()))

class C334DefinitionDomains:
 """Exact original C334 id/attributes/children/source; no invented params field."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C334_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==334 and spec.get('schema_version')=='1.0','unsupported_C334_spec_schema')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C334_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA334 and all(isinstance(v,dict)and v.get('status')=='Accepted_full_scope'and v.get('remaining')==[]for v in criteria.values()),'C334_twelve_accepted_criteria_required')
  require(c334_review_accepted(spec,peer),'C334_exact_independent_review_schema_required')
  require(policy==spec,'C334_policy_must_be_this_exact_accepted_spec')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C334_explicit_accepted_scope_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(isinstance(v,dict)and set(v)=={'file','bytes','sha256'}for v in manifest_refs),'C334_two_typed_manifest_refs_required')
  refs={v['sha256']:deepcopy(v)for v in manifest_refs};require(set(refs)==set(PROFILES),'C334_exact_two_manifest_refs_required')
  require(scope.get('manifest')==refs[next(k for k,v in PROFILES.items()if v=='runtime_candidate')],'C334_primary_runtime_manifest_ref_mismatch')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C334_invalid_family_index_IDs')
  require(self.index_ids==C334_IDS,'C334_exact_four_selected_IDs_required')
  manifests=scope.get('manifests');require(isinstance(manifests,list)and len(manifests)==2,'C334_two_declared_manifest_groups_required')
  declared={}
  for group in manifests:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids','selected_count'},'C334_exact_manifest_scope_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C334_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in declared and origin==refs[digest]and group['profile']==C334_PROFILE[digest],'C334_profile_manifest_mismatch')
   require(ids(group['selected_skill_ids'],'C334_invalid_per_manifest_IDs')==C334_IDS and type(group['selected_count'])is int and group['selected_count']==4,'C334_fixed_four_per_manifest_required')
   declared[digest]=group
  require(set(declared)==set(refs),'C334_declared_manifest_set_mismatch')
  raw_profiles=spec.get('rows');require(isinstance(raw_profiles,dict)and set(raw_profiles)=={'profiles'},'C334_original_rows_profiles_schema_required')
  groups=raw_profiles['profiles'];require(isinstance(groups,list)and len(groups)==2,'C334_two_original_raw_profile_groups_required')
  names={v:k for k,v in C334_PROFILE.items()};domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'name','raw_selected_rows'},'C334_exact_original_raw_group_schema_required')
   name=group['name'];require(type(name)is str and name in names and names[name]not in domains,'C334_invalid_or_duplicate_raw_profile')
   digest=names[name];raw=group['raw_selected_rows'];require(isinstance(raw,list)and len(raw)==4,'C334_four_raw_rows_required')
   rows={}
   for source in raw:
    require(isinstance(source,dict)and set(source)=={'id','attributes','children','source'},'C334_exact_original_row_schema_required_no_added_params')
    raw_id=source['id'];require(type(raw_id)is str and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C334_canonical_source_ID_required')
    identifier=int(raw_id);require(0<identifier<1<<31 and identifier not in rows,'C334_invalid_or_duplicate_row_ID')
    attrs=source['attributes'];children=source['children'];origin=source['source']
    require(isinstance(attrs,dict)and all(type(k)is str and type(v)is str for k,v in attrs.items())and attrs.get('ID')==raw_id and attrs.get('Prototype')=='334','C334_raw_identity_or_Prototype_mismatch')
    require(children==[]and isinstance(children,list),'C334_selected_zero_parameter_children_required')
    require(all(attrs.get(k)==''for k in ['Condition','ConditionStar','Summon','Effect','EffectA']),'C334_selected_empty_condition_domain_required')
    require(isinstance(origin,dict)and set(origin)=={'member','node_path'}and all(type(v)is str and v for v in origin.values())and origin['member']=='assets/config/CardSkill.xml','C334_original_XML_source_required')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==C334_IDS,'C334_raw_rows_order_or_ID_domain_mismatch')
   domains[digest]={'manifest':deepcopy(refs[digest]),'profile':name,'selected_ids':list(rows),'rows':rows}
  require(set(domains)==set(refs),'C334_raw_manifest_set_mismatch')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']

 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C334的兩份已接受定義域，不能用聯集或鄰近版本補列',prototype=334)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C334可讀規格範圍',prototype=334)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':334,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:return unknown('此SkillID不在已接受C334 selected索引',skill_id=identifier,prototype=334,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=False)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':334,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':334,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='334'}
  require(actual==set(domain['selected_ids']),'C334_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C334_catalog_full_attrs_and_ordered_children_mismatch')
   require(current.get('id')==row['id']and all(current.get('source',{}).get(k)==v for k,v in row['source'].items()),'C334_catalog_original_ID_or_XML_source_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}


def c334_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C334_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and type(descriptor['prototype'])is int and descriptor['prototype']==334 and descriptor['selection_mode']==MODE334,'unsupported_C334_descriptor')
 require(descriptor['source_policy_evidence']==descriptor['source'],'C334_policy_ref_must_equal_accepted_spec_ref')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']))
 policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True and acceptance.get('criteria_count')==12,'C334_accepted_metadata_required')
 proof=spec.get('independent_full_selected_scope_peer')
 require(isinstance(proof,dict)and proof==descriptor['independent_review']and acceptance.get('independent_full_scope_review')==proof,'C334_exact_full_peer_ref_not_bound')
 metadata=spec.get('accepted_derivation');require(isinstance(metadata,dict)and metadata.get('kind')=='metadata_acceptance_from_exact_pending_subject_and_independent_verdict','C334_exact_accepted_derivation_required')
 require(c334_pending_lineage(metadata,peer),'C334_nonmissing_typed_exact_pending010_lineage_required')
 require(metadata.get('independent_peer')==proof,'C334_peer_not_bound_to_exact_pending_predecessor')
 require(metadata.get('runtime_dependency_on_ignored_pending_spec')is False and metadata.get('new_native_or_source_reexecution')==0,'C334_accepted_epoch_scope_changed')
 refs=spec.get('source_refs');require(isinstance(refs,list)and proof in refs,'C334_full_peer_missing_from_accepted_source_closure')
 criteria=spec.get('criteria');require(isinstance(criteria,dict)and set(criteria)==CRITERIA334,'C334_exact_criteria_required')
 for name,row in criteria.items():
  require(isinstance(row,dict),'C334_typed_accepted_criterion_required');assessment=row.get('acceptance_assessment')
  require(isinstance(assessment,dict)and assessment.get('independent_peer')==proof and assessment.get('criterion')==name and assessment.get('accepted_for_declared_selected_scope')is True and assessment.get('remaining')==[],'C334_criterion_peer_assessment_not_bound')
  require(assessment.get('assessment')==peer.get('criteria_assessments',{}).get(name,{}).get('assessment'),'C334_criterion_assessment_differs_from_full_peer')
 require(isinstance(descriptor['configuration_manifests'],list),'C334_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C334DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])


DOMAIN_HANDLERS={**DOMAIN_HANDLERS,(334,MODE334):c334_domains_from_descriptor}


# Typed C203 extends the same registry. The complete C8 prefix remains exact.
MODE203='raw_selected_C203_integer_dodge_two_profiles_v1'
CRITERIA203=set(CRITERIA40)
C203_PROFILE={next(k for k,v in PROFILES.items()if v=='packaged'):'packaged',next(k for k,v in PROFILES.items()if v=='runtime_candidate'):'cache'}
C203_SELECTED={
 'packaged':[51,52,53,54,55,650,651,652,1177,2689,2690,2691,2692,2693,2934,2451,2065,2066,2067,2068,2069,2261,3916,3917,3918,3919,3920,6300],
 'cache':[51,52,53,54,55,650,651,652,1177,2689,2690,2691,2692,2693,2934,2451,2065,2066,2067,2068,2069,2261,3916,3917,3918,3919,3920]}
C203_P1_VALUES=[1,10,15,20,25,30,40,50,60,70,80,90,95,100]
C203_PENDING_SPEC_REF={'file':'outputs/prototype203-readable-spec-20261101/candidate009/spec009.public.json','bytes':187626,'sha256':'d8da2c47cd62883d043aed215bde699bd192429893254fb9fee3b45bf9cbc6f8'}
C203_PENDING_HUMAN_REF={'file':'outputs/prototype203-readable-spec-20261101/candidate009/readable009.md','bytes':10559,'sha256':'3e5aedded995c9fb581609e2cacf4056f9f06114a6eaa5a40fdc03c5c251b7fe'}


def c203_pending_reference(value):
 return(isinstance(value,dict)and set(value)=={'file','bytes','sha256'}
  and type(value.get('file'))is str and bool(value['file'])
  and type(value.get('bytes'))is int and value['bytes']>0
  and type(value.get('sha256'))is str and re.fullmatch('[0-9a-f]{64}',value['sha256'])is not None
  and value==C203_PENDING_SPEC_REF)


def c203_pending_lineage(metadata,peer):
 if not isinstance(metadata,dict)or not isinstance(peer,dict):return False
 subject=peer.get('subject_spec')
 return(c203_pending_reference(subject)
  and c203_pending_reference(metadata.get('prior_pending_spec'))
  and c203_pending_reference(metadata.get('peer_subject_spec_not_relabelled'))
  and metadata['prior_pending_spec']==subject and metadata['peer_subject_spec_not_relabelled']==subject)


def c203_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria_assessments');expected=spec.get('criteria')
 return(peer.get('kind')=='independent_full_selected_Prototype203_readable_specification_review'
  and peer.get('verdict')=='PASS_COMPLETE_SELECTED_FAMILY_12CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==203
  and peer.get('full_spec_accepted_by_this_independent_review')is True
  and type(peer.get('full_selected_family_numerator_increment_approved'))is int
  and peer['full_selected_family_numerator_increment_approved']==1
  and peer.get('native_ELF_sha256')==LIBRARY and c203_pending_reference(peer.get('subject_spec'))
  and peer.get('blocking_findings')==[]and peer.get('remaining_selected_scope_blockers')==[]
  and isinstance(rows,dict)and isinstance(expected,dict)and set(rows)==set(expected)==CRITERIA203
  and all(isinstance(v,dict)and v.get('accepted_for_declared_selected_scope')is True
          and v.get('status')=='Accepted_full_scope'and type(v.get('reason'))is str and bool(v['reason'])
          and v.get('remaining')==[]for v in rows.values()))


class C203DefinitionDomains:
 """Original complete203 raw rows:28pack/27cache; no invented params field."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C203_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==203 and spec.get('schema_version')=='1.0','unsupported_C203_spec_schema')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C203_full_selected_spec_required')
  criteria=spec.get('criteria')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA203 and all(isinstance(v,dict)and v.get('status')=='Accepted_full_scope'and v.get('remaining')==[]for v in criteria.values()),'C203_twelve_accepted_criteria_required')
  require(c203_review_accepted(spec,peer),'C203_exact_independent_review_schema_required')
  require(policy==spec,'C203_policy_must_be_this_exact_accepted_spec')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C203_explicit_accepted_scope_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(isinstance(v,dict)and set(v)=={'file','bytes','sha256'}for v in manifest_refs),'C203_two_typed_manifest_refs_required')
  refs={v['sha256']:deepcopy(v)for v in manifest_refs};require(set(refs)==set(PROFILES),'C203_exact_two_manifest_refs_required')
  packaged=next(k for k,v in C203_PROFILE.items()if v=='packaged')
  require(scope.get('manifest')==refs[packaged],'C203_primary_packaged_manifest_ref_mismatch')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C203_invalid_family_index_IDs')
  require(self.index_ids==C203_SELECTED['packaged'],'C203_exact28_family_union_index_required')
  peer_groups=peer.get('profiles');require(isinstance(peer_groups,list)and len(peer_groups)==2,'C203_two_independent_peer_profiles_required')
  peer_domains={}
  for group in peer_groups:
   require(isinstance(group,dict)and set(group)=={'profile','configuration_manifest','selected_count','exact_selected_skill_IDs'},'C203_exact_peer_profile_schema_required')
   origin=group['configuration_manifest'];require(isinstance(origin,dict),'C203_peer_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in peer_domains and origin==refs[digest]and group['profile']==C203_PROFILE[digest],'C203_peer_profile_manifest_mismatch')
   selected=ids(group['exact_selected_skill_IDs'],'C203_peer_selected_IDs_invalid')
   require(selected==C203_SELECTED[group['profile']]and type(group['selected_count'])is int and group['selected_count']==len(selected),'C203_peer28_27_scope_mismatch')
   peer_domains[digest]=selected
  require(set(peer_domains)==set(refs),'C203_peer_manifest_set_mismatch')
  groups=scope.get('manifests');require(isinstance(groups,list)and len(groups)==2,'C203_two_raw_manifest_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C203_exact_original_manifest_group_schema_required')
   origin=group['manifest'];require(isinstance(origin,dict),'C203_manifest_ref_required');digest=origin.get('sha256')
   require(digest in refs and digest not in domains and origin==refs[digest]and group['profile']==C203_PROFILE[digest],'C203_spec_profile_manifest_mismatch')
   selected=ids(group['selected_skill_ids'],'C203_selected_IDs_invalid')
   require(selected==peer_domains[digest]and type(group['selected_count'])is int and group['selected_count']==len(selected),'C203_per_manifest28_27_mismatch')
   raw=group['raw_selected_rows_unchanged'];require(isinstance(raw,list)and len(raw)==len(selected),'C203_complete_original_rows_required')
   rows={};values=set()
   for source in raw:
    require(isinstance(source,dict)and set(source)=={'id','attributes','children','source'},'C203_exact_original_row_schema_no_added_params')
    raw_id=source['id'];require(type(raw_id)is str and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C203_canonical_source_ID_required')
    identifier=int(raw_id);require(0<identifier<1<<31 and identifier not in rows,'C203_invalid_or_duplicate_row_ID')
    attrs=source['attributes'];children=source['children'];origin=source['source']
    require(isinstance(attrs,dict)and all(type(k)is str and type(v)is str for k,v in attrs.items())and attrs.get('ID')==raw_id and attrs.get('Prototype')=='203','C203_raw_identity_or_Prototype_mismatch')
    require(all(attrs.get(k)==''for k in('Condition','ConditionStar','Summon')),'C203_selected_empty_condition_domain_required')
    require(isinstance(children,list)and len(children)==1 and isinstance(children[0],dict)and set(children[0])=={'tag','attributes'}and children[0]['tag']=='param1','C203_exact_ordered_single_param1_required')
    param=children[0]['attributes'];require(isinstance(param,dict)and set(param)=={'Value'}and type(param['Value'])is str and re.fullmatch(r'[1-9][0-9]*',param['Value'],flags=re.ASCII)is not None,'C203_canonical_integer_param1_required')
    value=int(param['Value']);require(value in C203_P1_VALUES,'C203_unselected_param1_literal');values.add(value)
    require(isinstance(origin,dict)and set(origin)=={'member','node_path'}and all(type(v)is str and bool(v)for v in origin.values())and origin['member']=='assets/config/CardSkill.xml','C203_original_XML_source_required')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected and sorted(values)==C203_P1_VALUES,'C203_original_row_order_or14literal_domain_mismatch')
   domains[digest]={'manifest':deepcopy(refs[digest]),'profile':group['profile'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs),'C203_raw_manifest_set_mismatch')
  require(spec.get('rows')==scope['manifests'][0]['raw_selected_rows_unchanged']and scope['manifests'][0]['profile']=='packaged','C203_original_top_rows_are_packaged28_not_cache27')
  require(set(self.index_ids)==set().union(*(set(v['selected_ids'])for v in domains.values())),'C203_family_index_not_exact_union')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']

 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest未在C203兩份精確定義域，不能用聯集或近似版本補列',prototype=203)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C203可讀規格範圍',prototype=203)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':203,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':len(self.index_ids),'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:return unknown('此SkillID不在本manifest已接受C203 selected索引',skill_id=identifier,prototype=203,applicable_manifest=deepcopy(domain['manifest']),known_in_other_manifest=identifier in self.index_ids)
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':203,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':203,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='203'}
  require(actual==set(domain['selected_ids']),'C203_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skills[str(identifier)]
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'C203_catalog_full_attrs_or_ordered_children_mismatch')
   require(current.get('id')==row['id']and all(current.get('source',{}).get(k)==v for k,v in row['source'].items()),'C203_catalog_original_ID_or_XML_source_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}


def c203_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C203_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'and type(descriptor['prototype'])is int and descriptor['prototype']==203 and descriptor['selection_mode']==MODE203,'unsupported_C203_descriptor')
 require(descriptor['source_policy_evidence']==descriptor['source'],'C203_policy_ref_must_equal_accepted_spec_ref')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']))
 policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True and type(acceptance.get('criteria_count'))is int and acceptance['criteria_count']==12,'C203_accepted_metadata_required')
 require(type(acceptance.get('full_family_numerator_increment'))is int and acceptance['full_family_numerator_increment']==1,'C203_single_selected_family_increment_required')
 proof=spec.get('independent_full_selected_scope_peer')
 require(isinstance(proof,dict)and proof==descriptor['independent_review']and acceptance.get('independent_full_scope_review')==proof,'C203_exact_full_peer_ref_not_bound')
 metadata=spec.get('accepted_derivation');require(isinstance(metadata,dict)and metadata.get('kind')=='203_only_metadata_acceptance_of_unchanged_pending009_subject','C203_exact_accepted_derivation_required')
 require(c203_pending_lineage(metadata,peer),'C203_nonmissing_typed_exact_pending009_lineage_required')
 human=metadata.get('peer_subject_human')
 require(isinstance(human,dict)and set(human)=={'file','bytes','sha256'}and type(human.get('bytes'))is int and human==C203_PENDING_HUMAN_REF and human==peer.get('subject_human'),'C203_nonmissing_typed_exact_original_human_ref_required')
 require(metadata.get('independent_peer')==proof,'C203_peer_not_bound_to_original_subjects')
 require(metadata.get('scope_rows_algorithm_matrix_epochs_unchanged')is True and metadata.get('old_FAIL_and_posthoc_registration_unchanged')is True and type(metadata.get('new_native_runs'))is int and metadata['new_native_runs']==0,'C203_accepted_epoch_scope_changed')
 refs=spec.get('source_refs');require(isinstance(refs,list)and proof in refs,'C203_full_peer_missing_from_accepted_source_closure')
 criteria=spec.get('criteria');require(isinstance(criteria,dict)and set(criteria)==CRITERIA203,'C203_exact_criteria_required')
 for name,row in criteria.items():
  require(isinstance(row,dict),'C203_typed_accepted_criterion_required');assessment=row.get('independent_assessment')
  require(isinstance(assessment,dict)and set(assessment)=={'source','criterion','assessment'}and assessment['source']==proof and assessment['criterion']==name,'C203_criterion_independent_assessment_not_bound')
  require(assessment['assessment']==peer.get('criteria_assessments',{}).get(name),'C203_criterion_assessment_differs_from_full_peer')
 require(isinstance(descriptor['configuration_manifests'],list),'C203_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C203DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])


DOMAIN_HANDLERS={**DOMAIN_HANDLERS,(203,MODE203):c203_domains_from_descriptor}

# C95 appends to the fixed complete C9 prefix. No predecessor definitions change.
MODE95='raw_selected_C95_conditional_attack_owner_flags_two_profiles_v1'
CRITERIA95={'version_and_selected_ID_scope','constructor_and_initialization','trigger_and_queue_order','conditions_and_ConditionStar','targets_and_source_identity','all_selected_params_and_numeric_policy','duration_expiry_reentry_and_stacking','resistance_bypass_dispel_and_cross_effects','randomness_and_candidate_order','native_differential_branch_cases','complete_battle_and_checkpoint_regression','independent_full_scope_review'}
C95_PROFILE={'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149':'packaged','ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf':'cache'}
C95_IDS=[212,213,214,215,216,397,1079,1142,2202,2267,2523,3191,3192,3193,3194,3195,3374,3375,3376,3377,3510,6763]
C95_PAIRS={212:[80,1],213:[90,1],214:[100,1],215:[110,1],216:[120,1],397:[40,1],1079:[40,1],1142:[0,0],2202:[40,1],2267:[100,1],2523:[100,1],3191:[20,1],3192:[40,1],3193:[60,1],3194:[80,1],3195:[100,1],3374:[10,1],3375:[20,1],3376:[40,1],3377:[60,1],3510:[40,1],6763:[100,1]}
C95_PENDING_REF={'file':'outputs/prototype95-readable-spec-20261101/full-candidate004/spec004.public.json','bytes':107275,'sha256':'7e0fe5b78fda3e4a3444e18f52e9d7b701df44cd108e575b9c3412712a1f98b8'}
C95_PENDING_HUMAN_REF={'file':'outputs/prototype95-readable-spec-20261101/full-candidate004/readable004.md','bytes':11217,'sha256':'b0518f51abacd40aea6b52612d27620f1fef30d0cf760b2e8a0d9c2629ac775f'}
C95_ORIGINAL_SPEC_REF={'file':'outputs/prototype95-readable-spec-20261101/accepted005/spec005.public.json','bytes':117531,'sha256':'1325f861c6ebc863e935a655c7b1a118c1c4e87eec5eee36e8713b15eb998f4b'}
C95_SPEC_REF={**C95_ORIGINAL_SPEC_REF,'file':'models/prototype95-readable-spec-0433-v1.json'}
C95_ORIGINAL_PEER_REF={'file':'outputs/prototype95-full-runtime-peer-20261101/independent-full-selected001.public.json','bytes':13672,'sha256':'f2487ff6cc587bc20c1e96512e521cf0bdad806110c43b6b9f7d6432fec14178'}
C95_PEER_REF={**C95_ORIGINAL_PEER_REF,'file':'evidence/native-prototype95-full-selected-review-20261101.json'}
C95_POLICY_REF={'file':'evidence/native-prototype95-portable-source-graph-20261101.json','bytes':111925,'sha256':'afbc02d3222990e2cd2598c9c8464369af1d12a04d1c65322e92bb3c193e9fd6'}
C95_LEDGER_REF={'file':'models/prototype-readable-acceptance-20261101-v10.json','bytes':1710583,'sha256':'898aa80c3ff40c5cc6a6a6151fa3aa384722a49a064549a5df6c4feb2cb95d88'}
C95_ROW_KEYS={'id','attributes','children','source','prototype','params','native_binding','hidden_text_fields','execution','priority'}

def c95_typed_ref(value):
 return(isinstance(value,dict)and set(value)=={'file','bytes','sha256'}and type(value.get('file'))is str and bool(value['file'])
  and type(value.get('bytes'))is int and value['bytes']>0 and type(value.get('sha256'))is str
  and re.fullmatch('[0-9a-f]{64}',value['sha256'])is not None)

def c95_pending_lineage(metadata,peer):
 if not isinstance(metadata,dict)or not isinstance(peer,dict):return False
 values=[metadata.get('prior_pending_spec'),metadata.get('peer_subject_spec_not_relabelled'),peer.get('subject_spec')]
 return(all(c95_typed_ref(value)and value==C95_PENDING_REF for value in values)
  and c95_typed_ref(metadata.get('peer_subject_human_not_relabelled'))
  and metadata['peer_subject_human_not_relabelled']==peer.get('subject_human')==C95_PENDING_HUMAN_REF)

def c95_policy_alias(policy,original,canonical):
 if not isinstance(policy,dict)or not c95_typed_ref(original)or not c95_typed_ref(canonical):return False
 nodes=policy.get('nodes')
 if not isinstance(nodes,list):return False
 rows=[node for node in nodes if isinstance(node,dict)and node.get('original')==original]
 return(len(rows)==1 and rows[0].get('availability')=='planned_formal_exact_source_alias'
  and c95_typed_ref(rows[0].get('formal'))and rows[0]['formal']==canonical
  and original['bytes']==canonical['bytes']and original['sha256']==canonical['sha256'])

def c95_review_accepted(spec,peer):
 if not isinstance(spec,dict)or not isinstance(peer,dict):return False
 rows=peer.get('criteria_assessments')
 return(peer.get('kind')=='independent_full_selected_Prototype95_readable_specification_review'
  and peer.get('verdict')=='PASS_COMPLETE_SELECTED_FAMILY_12CRITERIA'
  and type(peer.get('prototype'))is int and peer['prototype']==95
  and peer.get('full_spec_accepted_by_this_independent_review')is True
  and peer.get('profiles')==['packaged','cache']and peer.get('library_sha256')==LIBRARY
  and isinstance(peer.get('exact_selected_IDs_each_profile'),list)and all(type(value)is int for value in peer['exact_selected_IDs_each_profile'])and peer['exact_selected_IDs_each_profile']==C95_IDS
  and peer.get('blocking_findings')==[]and peer.get('remaining_selected_scope_blockers')==[]
  and c95_pending_lineage(spec.get('accepted_derivation'),peer)
  and isinstance(rows,dict)and set(rows)==CRITERIA95
  and all(isinstance(value,dict)and value.get('accepted_for_declared_selected_scope')is True
   and value.get('status')=='Accepted_full_scope'and type(value.get('assessment'))is str and bool(value['assessment'])
   and value.get('remaining')==[]for value in rows.values()))

class C95DefinitionDomains:
 """Keep the complete original enriched95 row; add aliases without rewriting it."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(isinstance(spec,dict)and isinstance(peer,dict)and isinstance(policy,dict),'C95_typed_source_objects_required')
  require(type(spec.get('prototype'))is int and spec['prototype']==95 and spec.get('schema_version')=='1.0'
   and spec.get('kind')=='Prototype95_complete_readable_accepted_two_manifest_selected_scope','C95_exact_accepted_spec_schema_required')
  require(spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_complete_selected_scope_by_independent_twelve_criteria_review','C95_full_selected_spec_required')
  require(c95_review_accepted(spec,peer),'C95_exact_full_peer_and_nonmissing004_lineage_required')
  acceptance=spec.get('acceptance');metadata=spec.get('accepted_derivation');criteria=spec.get('criteria')
  require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True
   and type(acceptance.get('criteria_count'))is int and acceptance['criteria_count']==12
   and type(acceptance.get('full_family_numerator_increment'))is int and acceptance['full_family_numerator_increment']==1
   and acceptance.get('independent_full_scope_review')==C95_ORIGINAL_PEER_REF,'C95_exact_accepted_metadata_required')
  require(metadata.get('independent_peer')==C95_ORIGINAL_PEER_REF and metadata.get('pending_original_fullFalse_plus0_preserved')is True
   and metadata.get('source_rows_scope_algorithm_matrix_and_native_values_unchanged')is True
   and metadata.get('no_native_runs_or_query_or_formal_writes')is True,'C95_exact_accepted_epoch_required')
  require(isinstance(criteria,dict)and set(criteria)==CRITERIA95 and all(isinstance(value,dict)and value.get('status')=='Accepted_full_scope'
   and value.get('independent_accepted')is True and value.get('independent_assessment')==peer['criteria_assessments'][key]for key,value in criteria.items()),'C95_twelve_exact_spec_assessments_required')
  require(policy.get('kind')=='C95_current_source_proof_alias_graph_with_explicit_sealed_history','C95_explicit_portable_source_policy_required')
  require(c95_policy_alias(policy,C95_ORIGINAL_SPEC_REF,C95_SPEC_REF)and c95_policy_alias(policy,C95_ORIGINAL_PEER_REF,C95_PEER_REF),'C95_complete_original_to_canonical_ref_alias_required')
  ledger_nodes=[node for node in policy['nodes']if isinstance(node,dict)and node.get('formal')==C95_LEDGER_REF]
  require(len(ledger_nodes)==1 and ledger_nodes[0].get('availability')=='planned_formal_exact_source_alias','C95_canonical_immutable_v10_policy_required')
  scope=spec.get('scope');require(isinstance(scope,dict)and scope.get('native_ELF_sha256')==LIBRARY,'C95_explicit_accepted_ELF_required')
  require(isinstance(manifest_refs,list)and len(manifest_refs)==2 and all(c95_typed_ref(value)for value in manifest_refs),'C95_two_typed_manifest_refs_required')
  refs={value['sha256']:deepcopy(value)for value in manifest_refs};require(len(refs)==2 and set(refs)==set(C95_PROFILE),'C95_exact_two_manifest_refs_required')
  peer_groups=peer.get('per_manifest_scope');require(isinstance(peer_groups,list)and len(peer_groups)==2,'C95_two_peer_manifest_groups_required')
  peer_domains={}
  for group in peer_groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids','selected_count'},'C95_exact_peer_manifest_schema_required')
   origin=group['manifest'];require(c95_typed_ref(origin),'C95_typed_peer_manifest_ref_required');digest=origin['sha256']
   require(digest in refs and digest not in peer_domains and origin==refs[digest]and group['profile']==C95_PROFILE[digest],'C95_peer_full_manifest_ref_mismatch')
   require(ids(group['selected_skill_ids'],'C95_invalid_peer_selected_IDs')==C95_IDS and type(group['selected_count'])is int and group['selected_count']==22,'C95_peer_exact22_required')
   peer_domains[digest]=group
  require(set(peer_domains)==set(refs),'C95_peer_manifest_set_mismatch')
  groups=scope.get('manifests');require(isinstance(groups,list)and len(groups)==2,'C95_two_complete_raw_manifest_groups_required')
  domains={}
  for group in groups:
   require(isinstance(group,dict)and set(group)=={'profile','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C95_original_scope_group_shape_required')
   origin=group['manifest'];require(c95_typed_ref(origin),'C95_typed_raw_manifest_ref_required');digest=origin['sha256']
   require(digest in refs and digest not in domains and origin==refs[digest]and group['profile']==C95_PROFILE[digest],'C95_spec_full_manifest_ref_mismatch')
   require({key:group[key]for key in('profile','manifest','selected_skill_ids','selected_count')}==peer_domains[digest],'C95_spec_scope_differs_from_peer')
   selected=ids(group['selected_skill_ids'],'C95_invalid_selected_IDs');require(selected==C95_IDS,'C95_exact_selected_ID_order_required')
   require(type(group['selected_count'])is int and group['selected_count']==22,'C95_exact_integer_selected_count_required')
   raw=group['raw_selected_rows_unchanged'];require(isinstance(raw,list)and len(raw)==22,'C95_complete22_original_rows_required')
   rows={}
   for source in raw:
    require(isinstance(source,dict)and set(source)==C95_ROW_KEYS,'C95_complete_original_enriched_row_schema_required')
    raw_id=source['id'];require(type(raw_id)is str and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C95_canonical_source_ID_required')
    identifier=int(raw_id);require(identifier in C95_PAIRS and identifier not in rows,'C95_unselected_or_duplicate_row_ID')
    attrs,children,origin=source['attributes'],source['children'],source['source']
    require(isinstance(attrs,dict)and all(type(k)is str and type(v)is str for k,v in attrs.items())and attrs.get('ID')==raw_id and attrs.get('Prototype')=='95','C95_raw_ID_Prototype_mismatch')
    require(all(attrs.get(key)==''for key in('Condition','ConditionStar','Summon')),'C95_selected_blank_condition_domain_required')
    require(isinstance(children,list)and len(children)==2 and all(isinstance(child,dict)and set(child)=={'tag','attributes'}for child in children)
     and [child['tag']for child in children]==['param1','param2'],'C95_exact_ordered_param1_param2_required')
    values=[]
    for child in children:
     value=child['attributes'];require(isinstance(value,dict)and set(value)=={'Value'}and type(value['Value'])is str and re.fullmatch(r'0|[1-9][0-9]*',value['Value'],flags=re.ASCII)is not None,'C95_canonical_integer_param_required');values.append(int(value['Value']))
    require(values==C95_PAIRS[identifier],'C95_exact_selected_parameter_pair_required')
    require(source['params']=={child['tag']:child['attributes']['Value']for child in children}and source['prototype']=='95','C95_original_derived_params_or_Prototype_mismatch')
    require(type(source['priority'])is int and source['priority']==0 and type(source['hidden_text_fields'])is bool
     and all(key in attrs for key in('Name','Description'))
     and source['hidden_text_fields']==(not attrs['Name']or not attrs['Description'])
     and isinstance(source['native_binding'],dict)and isinstance(source['execution'],dict),'C95_original_metadata_shape_required')
    require(isinstance(origin,dict)and set(origin)=={'member','node_path'}and origin['member']=='assets/config/CardSkill.xml'
     and all(type(value)is str and bool(value)for value in origin.values()),'C95_original_XML_source_required')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected,'C95_original_selected_row_order_mismatch')
   domains[digest]={'manifest':deepcopy(refs[digest]),'profile':group['profile'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs),'C95_raw_manifest_set_mismatch')
  self.index_ids=list(C95_IDS);self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=scope['native_ELF_sha256']

 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest不在C95兩份精確定義域，不能沿族號或近似版本繼承',prototype=95)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C95可讀規格',prototype=95)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':95,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':22,'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':22,'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:return unknown('此SkillID不在本manifest已接受C95 selected索引',skill_id=identifier,prototype=95,known_in_other_manifest=False,applicable_manifest=deepcopy(domain['manifest']))
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':95,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':95,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(identifier)for identifier,row in catalog.skills.items()if row['attributes'].get('Prototype')=='95'}
  require(actual==set(domain['selected_ids']),'C95_catalog_family_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skill(identifier)
   require(all(current.get(key)==row[key]for key in C95_ROW_KEYS),'C95_catalog_full_original_row_or_metadata_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':22,'ledger_checked':False}

def c95_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(isinstance(descriptor,dict)and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'unsupported_C95_descriptor_fields')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'
  and type(descriptor['prototype'])is int and descriptor['prototype']==95 and descriptor['selection_mode']==MODE95,'unsupported_C95_descriptor')
 require(descriptor['source']==C95_SPEC_REF and descriptor['independent_review']==C95_PEER_REF
  and descriptor['source_policy_evidence']==C95_POLICY_REF,'C95_exact_canonical_source_peer_policy_refs_required')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']));policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 acceptance=spec.get('acceptance');require(isinstance(acceptance,dict)and acceptance.get('full_selected_family_accepted')is True
  and type(acceptance.get('criteria_count'))is int and acceptance['criteria_count']==12
  and type(acceptance.get('full_family_numerator_increment'))is int and acceptance['full_family_numerator_increment']==1,'C95_single_family_twelve_criteria_metadata_required')
 require(acceptance.get('independent_full_scope_review')==C95_ORIGINAL_PEER_REF,'C95_original_full_peer_ref_required')
 metadata=spec.get('accepted_derivation');require(c95_pending_lineage(metadata,peer),'C95_exact_nonmissing004_lineage_required')
 require(metadata.get('independent_peer')==C95_ORIGINAL_PEER_REF and metadata.get('pending_original_fullFalse_plus0_preserved')is True
  and metadata.get('source_rows_scope_algorithm_matrix_and_native_values_unchanged')is True
  and metadata.get('no_native_runs_or_query_or_formal_writes')is True,'C95_accepted_original_epoch_or_peer_changed')
 criteria=spec.get('criteria');require(isinstance(criteria,dict)and set(criteria)==CRITERIA95,'C95_twelve_spec_criteria_required')
 for name,row in criteria.items():
  require(isinstance(row,dict)and row.get('status')=='Accepted_full_scope'and row.get('independent_accepted')is True
   and row.get('independent_assessment')==peer.get('criteria_assessments',{}).get(name),'C95_full_peer_assessment_not_exact')
 require(isinstance(descriptor['configuration_manifests'],list),'C95_typed_configuration_manifest_refs_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C95DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])

DOMAIN_HANDLERS={**DOMAIN_HANDLERS,(95,MODE95):c95_domains_from_descriptor}

# C235 appends to the complete C10 source, without rewriting its prefix.
import json as _c235_json
def c235_canonical(value):return _c235_json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
MODE235='raw_selected_C235_magic_incoming_F32_two_profiles_v1'
CRITERIA235=set(CRITERIA95)
C235_PROFILE={'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149':'packaged','ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf':'runtime_candidate'}
C235_IDS={'packaged':[6017,7006,7030,7040],'runtime_candidate':[6017,7006,7030,7040,7071]}
C235_PAIRS={6017:[100,2],7006:[300,2],7030:[200,2],7040:[200,2],7071:[100,2]}
C235_REFS={'source': {'file': 'models/prototype235-readable-spec-0433-v1.json', 'bytes': 64442, 'sha256': '1fec69d14c3e9deb0020ec174313506a15d5765fbd5a5831dd0d6c9feb5c083e'}, 'independent_review': {'file': 'evidence/native-prototype235-full-selected-review-20261101.json', 'bytes': 13130, 'sha256': 'f909df03765013294a30e15771ff8a131866271da3dbcd0d80169d959b024c97'}, 'source_policy_evidence': {'file': 'evidence/native-prototype235-source-policy-20261101.json', 'bytes': 15118, 'sha256': '74e9ff6ed35de8ddcae49065215ff8d8b0b2c7dcdaedb2c1b4608528c57e1375'}}
C235_LINEAGE={'draft_original': {'file': 'outputs/boss-prototype235-spec-candidate-20261101/spec001.public.json', 'bytes': 22257, 'sha256': '007ea2840e07407ef5ae105faf3957e17ae1aabd42350d7c7437634935127cc9'}, 'draft_formal': {'file': 'models/prototype235-readable-spec-0433-draft-v1.json', 'bytes': 22257, 'sha256': '007ea2840e07407ef5ae105faf3957e17ae1aabd42350d7c7437634935127cc9'}, 'peer_original': {'file': 'outputs/boss-prototype235-native-actual-independent-20261101/selected-scope-judgment004.public.json', 'bytes': 13130, 'sha256': 'f909df03765013294a30e15771ff8a131866271da3dbcd0d80169d959b024c97'}, 'peer_formal': {'file': 'evidence/native-prototype235-full-selected-review-20261101.json', 'bytes': 13130, 'sha256': 'f909df03765013294a30e15771ff8a131866271da3dbcd0d80169d959b024c97'}, 'precision_original': {'file': 'outputs/boss-prototype235-native-actual-independent-20261101/precision-addendum005.public.json', 'bytes': 20739, 'sha256': '85f595cb84f047433eb3fbf44fde8a71209912253102ce87e933b8c49c9c611c'}, 'precision_formal': {'file': 'evidence/native-prototype235-scope-precision-20261101.json', 'bytes': 20739, 'sha256': '85f595cb84f047433eb3fbf44fde8a71209912253102ce87e933b8c49c9c611c'}, 'source_review_original': {'file': 'outputs/boss-prototype235-full-source-independent-20261101/review001.public.json', 'bytes': 19067, 'sha256': 'd2df2cf4e55cb0fefb04afbb71957af076377441f23af60e0b8ffff654b9a55d'}, 'source_review_formal': {'file': 'evidence/native-prototype235-source-selected-review-20261101.json', 'bytes': 19067, 'sha256': 'd2df2cf4e55cb0fefb04afbb71957af076377441f23af60e0b8ffff654b9a55d'}}

def c235_criteria(peer):
 rows=peer.get('criteria12')
 require(type(rows)is list and len(rows)==12 and all(type(r)is dict for r in rows),'C235_twelve_typed_peer_rows_required')
 require(all(type(r.get('criterion'))is str for r in rows),'C235_typed_criterion_names_required')
 result={r['criterion']:r for r in rows}
 require(len(result)==12 and set(result)==CRITERIA235,'C235_exact_twelve_unique_peer_criteria_required')
 require(all(r.get('status')=='Accepted_full_scope'and r.get('accepted_for_declared_selected_scope')is True
  and type(r.get('assessment'))is str and bool(r['assessment'])and r.get('remaining')==[]for r in rows),'C235_complete_peer_criteria_required')
 return result

def c235_review_accepted(peer):
 require(peer.get('kind')=='P235_independent_twelve_criterion_final_selected_scope_semantic_recommendation'
  and peer.get('status')=='RECOMMEND_ACCEPT_FULL_DECLARED_SELECTED_P235_SCOPE_AFTER_SOURCE_CONTRACTION'
  and peer.get('recommended_full_spec_accepted')is True and type(peer.get('recommended_family_increment'))is int
  and peer['recommended_family_increment']==1 and peer.get('formal_ledger_changed_by_reviewer')is False
  and peer.get('not_a_new_native_or_execution_authorization')is True,'C235_exact_independent_recommendation_required')
 require(type(peer.get('criteria_count'))is int and peer['criteria_count']==12
  and peer.get('all_statuses_Accepted_full_scope')is True and peer.get('N_A_used')is False
  and peer.get('new_source_contraction_failures')==[]and peer.get('new_actual_failures')==[],
  'C235_full_peer_without_remaining_failures_required')
 scope=peer.get('scope');require(type(scope)is dict and type(scope.get('library_bytes'))is int and scope['library_bytes']==19307264
  and scope.get('library_sha256')==LIBRARY,'C235_peer_original_library_scope_required')
 require(c235_canonical(scope.get('selected_IDs_packaged'))==c235_canonical(C235_IDS['packaged'])and c235_canonical(scope.get('selected_IDs_runtime'))==c235_canonical(C235_IDS['runtime_candidate'])
  and c235_canonical(scope.get('selected_params'))==c235_canonical([[100,2],[200,2],[300,2]]),'C235_exact_peer4_5_and_three_param_pairs_required')
 return c235_criteria(peer)

class C235DefinitionDomains:
 """Two exact complete enriched235 definition domains, independent of names."""
 def __init__(self,spec,peer,policy,manifest_refs):
  require(type(spec)is dict and type(peer)is dict and type(policy)is dict,'C235_typed_source_objects_required')
  require(spec.get('schema_version')=='1.0'and type(spec.get('prototype'))is int and spec['prototype']==235
   and spec.get('kind')=='P235_accepted_readable_two_manifest_selected_definition_contract'
   and spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','C235_exact_full_selected_spec_required')
  assessments=c235_review_accepted(peer)
  require(type(manifest_refs)is list and len(manifest_refs)==2 and all(c95_typed_ref(p)for p in manifest_refs),'C235_two_typed_manifest_refs_required')
  refs={p['sha256']:deepcopy(p)for p in manifest_refs}
  require(len(refs)==2 and set(refs)==set(C235_PROFILE),'C235_exact_two_manifest_refs_required')
  ps=peer['scope']
  require(refs[next(k for k,v in C235_PROFILE.items()if v=='packaged')]==ps.get('packaged_manifest')
   and refs[next(k for k,v in C235_PROFILE.items()if v=='runtime_candidate')]==ps.get('runtime_manifest'),
   'C235_complete_manifest_refs_must_equal_peer')
  scope=spec.get('scope');require(type(scope)is dict and scope.get('native_ELF_sha256')==LIBRARY,'C235_exact_ELF_scope_required')
  groups=scope.get('manifests');require(type(groups)is list and len(groups)==2,'C235_two_raw_scope_groups_required')
  self.index_ids=ids(scope.get('selected_skill_ids'),'C235_typed_family_index_required')
  require(self.index_ids==C235_IDS['runtime_candidate'],'C235_exact_five_ID_union_index_required')
  criteria=spec.get('criteria');require(type(criteria)is dict and set(criteria)==CRITERIA235,'C235_twelve_spec_criteria_required')
  for name,row in criteria.items():
   require(type(row)is dict and row.get('status')=='Accepted_full_scope'and row.get('remaining')==[]
    and row.get('independent_accepted')is True and row.get('independent_assessment')==assessments[name]
    and type(row.get('source_refs'))is list and C235_REFS['independent_review']in row['source_refs']
    and C235_LINEAGE['precision_formal']in row['source_refs'],'C235_criterion_must_equal_exact_independent_assessment')
  domains={}
  for group in groups:
   require(type(group)is dict and set(group)=={'profile','manifest','selected_skill_ids','selected_count','raw_selected_rows_unchanged'},'C235_exact_scope_group_fields_required')
   origin=group['manifest'];require(c95_typed_ref(origin),'C235_typed_scope_manifest_required');digest=origin['sha256']
   require(digest in refs and digest not in domains and origin==refs[digest]and group['profile']==C235_PROFILE[digest],'C235_scope_manifest_mismatch')
   selected=ids(group['selected_skill_ids'],'C235_typed_selected_IDs_required')
   require(selected==C235_IDS[group['profile']]and type(group['selected_count'])is int and group['selected_count']==len(selected),'C235_exact_per_manifest4_5_IDs_required')
   raw=group['raw_selected_rows_unchanged'];require(type(raw)is list and len(raw)==len(selected),'C235_all_original_enriched_rows_required')
   rows={}
   for source in raw:
    require(type(source)is dict and set(source)==C95_ROW_KEYS,'C235_exact_original_enriched_row_keys_required')
    raw_id=source['id'];require(type(raw_id)is str and re.fullmatch(r'[1-9][0-9]*',raw_id,flags=re.ASCII)is not None,'C235_original_canonical_ID_required')
    identifier=int(raw_id);require(identifier in selected and identifier not in rows,'C235_unselected_or_duplicate_row_ID')
    attrs,children,origin=source['attributes'],source['children'],source['source']
    require(type(attrs)is dict and all(type(k)is str and type(v)is str for k,v in attrs.items())and attrs.get('ID')==raw_id
     and attrs.get('Prototype')=='235'and all(attrs.get(k)==''for k in('Condition','ConditionStar','Summon')),'C235_original_ID_or_blank_condition_domain_mismatch')
    require(type(children)is list and len(children)==2 and all(type(c)is dict and set(c)=={'tag','attributes'}for c in children)
     and [c['tag']for c in children]==['param1','param2'],'C235_original_ordered_two_params_required')
    values=[]
    for child in children:
     a=child['attributes'];require(type(a)is dict and set(a)=={'Value'}and type(a['Value'])is str
      and re.fullmatch(r'0|[1-9][0-9]*',a['Value'],flags=re.ASCII)is not None,'C235_original_integer_parameter_text_required');values.append(int(a['Value']))
    require(values==C235_PAIRS[identifier]and source['params']=={c['tag']:c['attributes']['Value']for c in children}
     and source['prototype']=='235','C235_exact_ID_parameter_pair_and_derived_fields_required')
    require(type(source['priority'])is int and source['priority']==200 and type(source['hidden_text_fields'])is bool
     and all(k in attrs for k in('Name','Description'))and source['hidden_text_fields']==(not attrs['Name']or not attrs['Description'])
     and type(source['native_binding'])is dict and type(source['execution'])is dict,'C235_original_enriched_metadata_required')
    require(type(origin)is dict and set(origin)=={'member','node_path'}and origin['member']=='assets/config/CardSkill.xml'
     and all(type(v)is str and bool(v)for v in origin.values()),'C235_original_XML_source_required')
    row=deepcopy(source);row['skill_id']=identifier;row['raw_children']=deepcopy(children);row['ordered_param_nodes']=deepcopy(children);rows[identifier]=row
   require(list(rows)==selected,'C235_original_row_order_required')
   domains[digest]={'manifest':deepcopy(refs[digest]),'profile':group['profile'],'selected_ids':selected,'rows':rows}
  require(set(domains)==set(refs),'C235_all_profile_domains_required')
  self.spec=deepcopy(spec);self.domains=domains;self.manifest_refs=refs;self.library_sha256=LIBRARY

 def applicability(self,manifest_sha256,library_sha256):
  if manifest_sha256 not in self.domains:return unknown('此manifest不在C235兩份精確定義域，不能沿族號或近似版本繼承',prototype=235)
  if library_sha256!=self.library_sha256:return unknown('原生ELF不同，不能沿用C235可讀規格',prototype=235)
  domain=self.domains[manifest_sha256]
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':235,'manifest':deepcopy(domain['manifest']),'configuration_manifest':deepcopy(domain['manifest']),'native_ELF_sha256':self.library_sha256,'selected_skill_count':len(domain['selected_ids']),'selected_skill_ids':list(domain['selected_ids']),'family_index_union_count':5,'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False,'ledger_checked':False}

 def skill(self,identifier,manifest_sha256,library_sha256):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier}
  domain=self.domains[manifest_sha256]
  if identifier not in domain['rows']:return unknown('此SkillID不在本manifest已接受C235 selected索引',skill_id=identifier,prototype=235,known_in_other_manifest=identifier in self.index_ids,applicable_manifest=deepcopy(domain['manifest']))
  return {'status':'definition_scope_validated_not_ledger_acceptance','skill_id':identifier,'prototype':235,'selected_definition':deepcopy(domain['rows'][identifier]),'scope':scope,'ledger_checked':False}

 def prototype(self,manifest_sha256,library_sha256):
  scope=self.applicability(manifest_sha256,library_sha256)
  if scope.get('status')=='Unknown':return scope
  return {'status':'definition_scope_validated_not_ledger_acceptance','prototype':235,'applicable_scope':scope,'full_specification':deepcopy(self.spec),'full_specification_not_trimmed':True,'ledger_checked':False}

 def validate_catalog(self,catalog):
  digest=catalog.provenance['manifest_sha256'];scope=self.applicability(digest,catalog.native['source']['lib_sha256'])
  if scope.get('status')=='Unknown':return scope
  domain=self.domains[digest]
  actual={int(i)for i,row in catalog.skills.items()if row['attributes'].get('Prototype')=='235'}
  require(actual==set(domain['selected_ids']),'C235_catalog_family_ID_domain_mismatch')
  for identifier,row in domain['rows'].items():
   current=catalog.skill(identifier)
   require(all(c235_canonical(current.get(k))==c235_canonical(row[k])for k in C95_ROW_KEYS),'C235_catalog_full_original_enriched_row_mismatch')
  return {'status':'definition_scope_validated_not_ledger_acceptance','manifest_sha256':digest,'validated_rows':len(actual),'ledger_checked':False}

def c235_domains_from_descriptor(root,descriptor):
 root=Path(root).resolve()
 require(type(descriptor)is dict and set(descriptor)=={'schema_version','kind','prototype','selection_mode','source','independent_review','source_policy_evidence','configuration_manifests'},'C235_exact_descriptor_fields_required')
 require(descriptor['schema_version']=='1.1-readable-per-manifest'and descriptor['kind']=='per_manifest_selected_definition_descriptor'
  and type(descriptor['prototype'])is int and descriptor['prototype']==235 and descriptor['selection_mode']==MODE235,'unsupported_C235_descriptor')
 require(all(descriptor[k]==C235_REFS[k]for k in('source','independent_review','source_policy_evidence')),'C235_exact_source_peer_policy_refs_required')
 spec=strict_json(verified_bytes(root,descriptor['source']));peer=strict_json(verified_bytes(root,descriptor['independent_review']));policy=strict_json(verified_bytes(root,descriptor['source_policy_evidence']))
 require(policy.get('kind')=='P235_exact_alias_and_accepted_derivation_source_policy','C235_typed_source_policy_required')
 metadata=spec.get('accepted_derivation');acceptance=spec.get('acceptance')
 require(type(metadata)is dict and metadata.get('relationship')=='derived_accepted_model_not_exact_alias'
  and metadata.get('original_subject')==C235_LINEAGE['draft_original']
  and metadata.get('formal_exact_draft_alias')==C235_LINEAGE['draft_formal']
  and metadata.get('original_subject_preserved_exact')is True
  and metadata.get('full_peer')==C235_REFS['independent_review']
  and metadata.get('precision')==C235_LINEAGE['precision_formal']
  and metadata.get('source_model_canonical_unchanged')is True
  and metadata.get('selected_parameter_domain_unchanged')is True
  and type(metadata.get('new_native_runs'))is int and metadata['new_native_runs']==0,'C235_exact_draft_to_derived_lineage_required')
 require(type(acceptance)is dict and acceptance.get('full_selected_family_accepted')is True
  and type(acceptance.get('criteria_count'))is int and acceptance['criteria_count']==12
  and type(acceptance.get('full_family_numerator_increment'))is int and acceptance['full_family_numerator_increment']==1
  and acceptance.get('independent_full_scope_review')==C235_REFS['independent_review']
  and acceptance.get('precision_addendum')==C235_LINEAGE['precision_formal']
  and acceptance.get('server_verified')is False and type(acceptance.get('new_native_runs'))is int and acceptance['new_native_runs']==0,
  'C235_exact_acceptance_metadata_required')
 draft=strict_json(verified_bytes(root,C235_LINEAGE['draft_formal']))
 require(draft.get('prototype')==235 and draft.get('spec_status')=='draft_partial'and draft.get('full_spec_accepted')is False
  and c235_canonical(draft.get('source_model'))==c235_canonical(spec.get('source_model')),
  'C235_original_draft_and_source_model_lineage_required')
 nodes=policy.get('exact_alias_nodes');require(type(nodes)is list,'C235_exact_alias_nodes_required')
 for role,original,formal in [
  ('original_partial_subject',C235_LINEAGE['draft_original'],C235_LINEAGE['draft_formal']),
  ('final_independent_source_contracted_selected_judgment',C235_LINEAGE['peer_original'],C235_REFS['independent_review']),
  ('cleanup_precision',C235_LINEAGE['precision_original'],C235_LINEAGE['precision_formal']),
  ('independent_full_source_345',C235_LINEAGE['source_review_original'],C235_LINEAGE['source_review_formal'])]:
  selected=[n for n in nodes if type(n)is dict and n.get('role')==role]
  require(len(selected)==1 and selected[0].get('relationship')=='exact_bytes_alias'
   and selected[0].get('source')==original and selected[0].get('canonical_alias')==formal
   and c95_typed_ref(original)and c95_typed_ref(formal)
   and original['bytes']==formal['bytes']and original['sha256']==formal['sha256'],'C235_exact_alias_lineage_required')
  verified_bytes(root,formal)
 derivation=policy.get('derived_accepted_model')
 require(type(derivation)is dict and derivation.get('relationship')=='derived_accepted_model_not_exact_alias'
  and derivation.get('subject')==C235_LINEAGE['draft_original']
  and derivation.get('exact_draft_alias')==C235_LINEAGE['draft_formal']
  and derivation.get('result')==C235_REFS['source']and derivation.get('full_peer')==C235_REFS['independent_review']
  and derivation.get('precision')==C235_LINEAGE['precision_formal'],'C235_derived_model_must_not_alias_original_draft')
 source_review=strict_json(verified_bytes(root,C235_LINEAGE['source_review_formal']))
 require(C235_LINEAGE['source_review_original']in peer.get('references',[])
  and C235_LINEAGE['draft_original']in source_review.get('source_pins',[]),'C235_original_source_peer_subject_lineage_required')
 for item in descriptor['configuration_manifests']:verified_bytes(root,item)
 return C235DefinitionDomains(spec,peer,policy,descriptor['configuration_manifests'])

DOMAIN_HANDLERS={**DOMAIN_HANDLERS,(235,MODE235):c235_domains_from_descriptor}
