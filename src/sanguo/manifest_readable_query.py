"""One composition layer for explicitly typed additional selected-family domains."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from sanguo.native_evidence import NativeEvidenceError,strict_json,verified_bytes,local_path,unknown
from sanguo.readable_query import ReadableGameQuery
from . import manifest_domains as domains
from .readable_ledger import load_acceptance_ledger,canonical,IMMUTABLE,DELTA

SOURCE_SHA256=sha256(Path(__file__).read_bytes()).hexdigest()
PARENT_FILE='src/sanguo/readable_query.py'

def require(ok,why):
 if not ok:raise NativeEvidenceError(why)

class CombinedReadableIndex:
 """A shared addition registry; do not create another facade layer per family."""
 def __init__(self,base,ledger,additions,catalog,*,allow_unaccepted_metadata=False):
  require(isinstance(ledger,dict),'typed_additional_family_ledger_required')
  require(ledger.get('kind')=='selected125_Prototype_human_readable_acceptance_ledger','wrong_additional_family_ledger')
  rows=ledger.get('families');require(isinstance(rows,list)and len(rows)==125,'additional_ledger_denominator_changed')
  require(all(isinstance(x,dict)and type(x.get('prototype'))is int for x in rows),'invalid_additional_ledger_identity')
  self.families={x['prototype']:x for x in rows}
  require(len(self.families)==125 and all(type(i)is int for i in self.families),'invalid_additional_ledger_identity')
  require(set(self.families)==set(base.families),'additional_ledger_family_IDs_changed')
  require(len(additions)==len(set(additions))and not set(additions)&set(base.accepted),'additional_family_replaces_parent')
  for identifier in self.families:
   if identifier not in additions and canonical(self.families[identifier])!=canonical(base.families[identifier]):
    old=base.families[identifier];new=self.families[identifier]
    require(allow_unaccepted_metadata is True and old.get('full_spec_accepted')is False and new.get('full_spec_accepted')is False
     and all(key in old and key in new for key in IMMUTABLE)
     and canonical({key:old[key]for key in IMMUTABLE})==canonical({key:new[key]for key in IMMUTABLE}),'unrelated_ledger_family_changed')
  self.base=base;self.ledger=deepcopy(ledger);self.catalog=catalog
  self.additions=additions;self.accepted=dict(base.accepted);self.skills=dict(base.skills);self.known_skill_ids=set(base.skills)
  scope=ledger.get('scope');ledger_manifest=scope.get('manifest')if isinstance(scope,dict)else None
  require(isinstance(ledger_manifest,dict)and set(ledger_manifest)=={'file','bytes','sha256'}and type(ledger_manifest['file'])is str and bool(ledger_manifest['file'])and type(ledger_manifest['bytes'])is int and ledger_manifest['bytes']>0 and type(ledger_manifest['sha256'])is str,'additional_ledger_typed_primary_manifest_required')
  manifest_claims={}
  for identifier,(prototype,_)in base.skills.items():
   for digest in base.accepted[prototype]['manifests']:
    manifest_claims.setdefault(digest,{})[identifier]=prototype
  for prototype,entry in additions.items():
   domain,item=entry['domain'],entry['binding'];family=self.families[prototype]
   require(family.get('full_spec_accepted')is True and family.get('spec_status')=='accepted_full_scope','additional_family_not_accepted_in_ledger')
   criteria=family.get('criteria')
   require(isinstance(criteria,dict)and len(criteria)==12 and set(criteria)==set(domain.spec['criteria'])and all(isinstance(x,dict)and x.get('status')=='Accepted_full_scope'for x in criteria.values()),'additional_ledger_twelve_criteria_required')
   require(family.get('spec_file')==item['source']['file'],'additional_ledger_spec_path_mismatch')
   require(family.get('accepted_full_spec')==item['source'],'additional_ledger_full_spec_ref_mismatch')
   selected=domains.ids(family.get('selected_skill_ids'),'invalid_additional_family_index_IDs')
   digest=ledger_manifest['sha256']
   require(domain.manifest_refs.get(digest)==ledger_manifest and digest in domain.domains,'additional_ledger_primary_manifest_not_bound_to_domain')
   ledger_selected=domain.domains[digest]['selected_ids']
   require(len(selected)==len(ledger_selected)and set(selected)==set(ledger_selected),'additional_family_ledger_index_ID_mismatch')
   for digest,manifest_domain in domain.domains.items():
    claimed=set(manifest_domain['selected_ids'])
    require(claimed==set(manifest_domain['rows']),'additional_manifest_rows_and_selected_IDs_mismatch')
    occupied=manifest_claims.setdefault(digest,{})
    require(not set(occupied)&claimed,'SkillID_in_multiple_accepted_families_for_same_manifest')
    occupied.update({identifier:prototype for identifier in claimed})
   self.known_skill_ids.update(domain.index_ids)
   self.accepted[prototype]={'source':deepcopy(item['source']),'independent_review':deepcopy(item['independent_review']),'spec':deepcopy(domain.spec),'library_sha256':domain.library_sha256,'manifests':deepcopy(domain.manifest_refs)}
   scope=domain.applicability(catalog.provenance['manifest_sha256'],catalog.native['source']['lib_sha256'])
   if scope.get('status')!='Unknown':
    active=domain.domains[catalog.provenance['manifest_sha256']]
    for identifier,row in active['rows'].items():self.skills[identifier]=(prototype,row)
  full={i for i,f in self.families.items()if f.get('full_spec_accepted')is True}
  require(full==set(self.accepted)and ledger['counts']['full_family_accepted']==len(full),'additional_ledger_specs_not_fully_bound')

 def current_applicable_count(self):
  for entry in self.additions.values():
   if entry['domain'].applicability(self.catalog.provenance['manifest_sha256'],self.catalog.native['source']['lib_sha256']).get('status')=='Unknown':return None
  return len(self.skills)

 def prototype(self,identifier):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_Prototype_required')
  if identifier not in self.additions:
   result=self.base.prototype(identifier)
   if result.get('status')=='Unknown'and 'accepted_full_family_count'in result:
    result['accepted_full_family_count']=len(self.accepted)
    if identifier in self.families:result['ledger_status']=self.families[identifier]['spec_status']
   return result
  entry=self.additions[identifier];domain=entry['domain'];view=domain.prototype(self.catalog.provenance['manifest_sha256'],self.catalog.native['source']['lib_sha256'])
  if view.get('status')=='Unknown':return view
  scope=deepcopy(view['applicable_scope']);scope.update(status='accepted_manifest_definition_scope',ledger_checked=True)
  return {'status':'accepted_readable','prototype':identifier,'acceptance_unit':'exact_selected_definition_family_per_manifest','scope':scope,'source':deepcopy(entry['binding']['source']),'independent_review':deepcopy(entry['binding']['independent_review']),'source_policy_evidence':deepcopy(entry['binding']['source_policy_evidence']),'specification':deepcopy(domain.spec),'applicable_selected_scope':deepcopy(scope),'whole_game_verified':False,'formal_rule_status_modified':False}

 def skill(self,identifier):
  require(type(identifier)is int and 0<identifier<1<<31,'positive_integer_SkillID_required')
  deferred_unknown=None
  for prototype,entry in self.additions.items():
   if identifier not in entry['domain'].index_ids:continue
   domain=entry['domain'];view=domain.skill(identifier,self.catalog.provenance['manifest_sha256'],self.catalog.native['source']['lib_sha256'])
   if view.get('status')=='Unknown':
    if deferred_unknown is None:deferred_unknown=view
    continue
   current=self.catalog.skill(identifier);row=view['selected_definition']
   require(current['attributes']==row['attributes']and current['children']==row['raw_children'],'additional_definition_changed_after_query_initialization')
   scope=deepcopy(view['scope']);scope.update(status='accepted_manifest_definition_scope',ledger_checked=True)
   return {'status':'accepted_readable','skill_id':identifier,'prototype':prototype,'scope':scope,'selected_definition':deepcopy(row),'source':deepcopy(entry['binding']['source']),'independent_review':deepcopy(entry['binding']['independent_review']),'source_policy_evidence':deepcopy(entry['binding']['source_policy_evidence']),'criteria':deepcopy(domain.spec['criteria']),'complete_family_spec_query':{'kind':'prototype','identifier':prototype},'all_runtime_combinations_verified':False,'server_or_live_effect_validation':False}
  base_view=self.base.skill(identifier)
  if base_view.get('status')!='Unknown':return base_view
  # Keep the earlier absent-definition cross-version hint; a real current
  # catalog row (for example cache6300/Proto93) retains the original base result.
  if str(identifier)not in self.catalog.skills and deferred_unknown is not None:return deferred_unknown
  return base_view

class ManifestReadableGameQuery(ReadableGameQuery):
 """Compose additional families against one immutable parent; no recursive wrappers."""
 def __init__(self,catalog,root,bindings_path):
  root=Path(root).resolve();raw=local_path(root,bindings_path).read_bytes();binding=strict_json(raw)
  require(isinstance(binding,dict),'typed_per_manifest_query_bindings_required')
  require(set(binding)=={'schema_version','kind','parent_query_bindings','implementation_parent_sources','ledger','additional_families','limits'}and binding['schema_version']=='1.1-readable-per-manifest'and binding['kind']=='per_manifest_readable_query_extension_bindings','unsupported_per_manifest_query_bindings')
  parent=strict_json(verified_bytes(root,binding['parent_query_bindings']))
  require(parent.get('kind')=='accepted_readable_query_extension_bindings'and parent.get('schema_version')=='1.0-readable-draft','one_immutable_parent_layer_required')
  pins=binding['implementation_parent_sources'];require(isinstance(pins,list)and len(pins)==1 and pins[0].get('file')==PARENT_FILE,'exact_readable_parent_source_required')
  for pin in pins:verified_bytes(root,pin)
  super().__init__(catalog,root,binding['parent_query_bindings']['file'])
  self.parent_readable=self.readable;self.parent_extension_source=deepcopy(self.extension_source)
  ledger_input=strict_json(verified_bytes(root,binding['ledger']))
  ledger=load_acceptance_ledger(root,binding['ledger'])
  additional=binding['additional_families'];require(isinstance(additional,list)and len(additional)>0,'typed_additional_families_required')
  additions={}
  for item in additional:
   require(isinstance(item,dict)and set(item)=={'prototype','source','configuration_manifests','independent_review','selection_mode','source_policy_evidence'},'unsupported_additional_family_binding_fields')
   prototype=item['prototype'];require(type(prototype)is int and prototype not in additions and prototype not in self.parent_readable.accepted,'invalid_duplicate_or_parent_additional_family')
   # Explicit independent C64 and C240 schemas share this single registry.
   # Future typed handlers go here; no new wrapper layer or name-based guess.
   require(type(item['selection_mode'])is str,'unsupported_additional_family_mode')
   selector=(prototype,item['selection_mode'])
   require(selector in domains.DOMAIN_HANDLERS,'unsupported_additional_family_mode')
   descriptor={'schema_version':'1.1-readable-per-manifest','kind':'per_manifest_selected_definition_descriptor',**deepcopy(item)}
   domain=domains.DOMAIN_HANDLERS[selector](root,descriptor);domain.validate_catalog(catalog)
   additions[prototype]={'binding':deepcopy(item),'domain':domain}
  self.readable=CombinedReadableIndex(self.parent_readable,ledger,additions,catalog,allow_unaccepted_metadata=ledger_input.get('kind')==DELTA)
  self.manifest_extension_bindings=deepcopy(binding);self.manifest_extension_source={'file':bindings_path,'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
  self.implementation_sources.extend([{'file':Path(__file__).with_name('readable_ledger.py').resolve().relative_to(root).as_posix(),'bytes':len(Path(__file__).with_name('readable_ledger.py').read_bytes()),'sha256':sha256(Path(__file__).with_name('readable_ledger.py').read_bytes()).hexdigest()},{'file':Path(domains.__file__).resolve().relative_to(root).as_posix(),'bytes':len(Path(domains.__file__).read_bytes()),'sha256':sha256(Path(domains.__file__).read_bytes()).hexdigest()},{'file':Path(__file__).resolve().relative_to(root).as_posix(),'bytes':len(Path(__file__).read_bytes()),'sha256':SOURCE_SHA256}])

 def _envelope(self,payload):
  answer=super()._envelope(payload)
  answer['parent_readable_extension_bindings']=deepcopy(answer['readable_extension_bindings'])
  answer['readable_extension_bindings']=deepcopy(self.manifest_extension_source)
  answer['source_resolution'].update({'parent_accepted_readable_family_count':len(self.parent_readable.accepted),'readable_acceptance_ledger':deepcopy(self.manifest_extension_bindings['ledger']),'accepted_readable_SkillID_union_count':len(self.readable.known_skill_ids),'applicable_accepted_readable_SkillID_count':self.readable.current_applicable_count(),'selection_policy':'exact manifest-specific selected rows; family index union is not a cross-version applicability claim'})
  return answer

 def skill(self,identifier):
  result=super().skill(identifier)
  if identifier in self.readable.known_skill_ids and 'accepted_readable'not in result:result['accepted_readable']=self.readable.skill(identifier)
  return result
