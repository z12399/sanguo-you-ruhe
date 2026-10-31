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
