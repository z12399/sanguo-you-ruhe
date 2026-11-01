"""Pure candidate guard/materializer. No current provider integration or executor."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json,re,math

FORMAL={'models','evidence','src','data'}
AXES=['owned_process_terminal_exit0','frozen_request_sources_exact','true_main_and_CP_terminal','whole_cold_config_restore',
 'all_eight_semantics_equal','original_decoder_stream_complete','Card14_BP_RNG_clock_commands_readbacks',
 'unique_original_primary_vector_identity','combined_budget_and_no_unsupported_failure','derived_reports_refs_and_projection_equal','review_complete']
PEER_KINDS={'reviewed_mechanism_peer_acceptance_v1','saved_saturday1005_A_B1_typed_independent_acceptance'}
DOCS={'curve_data':'curve','conditional_score_data':'conditional_score','assumptions_data':'assumptions',
      'effective_scenario_data':'effective_scenario','actual_request_data':'actual_request',
      'prepare_request_data':'prepare_request','native_result_data':'native_result'}
EXTRA=set(DOCS)|{'curve_csv_text','provenance'}
REF_KEYS={'file','bytes','sha256'}
CASE_KEYS={'case_id','experiment_case','target_key','profile','manifest','public_result','peer_selection','root_selection'}

class ExtensionError(ValueError):pass
def need(ok,why):
    if not ok:raise ExtensionError(why)
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
def strict(raw):
    def pairs(items):
        result={}
        for k,v in items:
            need(k not in result,'duplicate_JSON_key');result[k]=v
        return result
    def bad(_):raise ExtensionError('nonfinite_JSON')
    def finite(v):
        need(not(type(v)is float and not math.isfinite(v)),'nonfinite_JSON')
        if type(v)is dict:
            for x in v.values():finite(x)
        elif type(v)is list:
            for x in v:finite(x)
    try:
        value=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=bad);finite(value);return value
    except (UnicodeError,TypeError,json.JSONDecodeError)as e:raise ExtensionError('invalid_JSON')from e
def exact_ref(r):
    need(type(r)is dict and set(r)==REF_KEYS and type(r['file'])is str and type(r['bytes'])is int and r['bytes']>0
         and type(r['sha256'])is str and re.fullmatch('[0-9a-f]{64}',r['sha256'])is not None,'exact_SourceRef_required')
    return r
def same_bytes(a,b):return a['bytes']==b['bytes']and a['sha256']==b['sha256']
def fingerprint(raw,r):
    exact_ref(r);need(len(raw)==r['bytes']and sha256(raw).hexdigest()==r['sha256'],'embedded_original_fingerprint_mismatch')
def ptr(doc,p):
    need(type(p)is str and (p==''or p.startswith('/')),'JSON_pointer_required')
    if not p:return doc
    for token in p[1:].split('/'):
        need(re.search(r'~(?![01])',token)is None,'invalid_JSON_pointer_escape')
        token=token.replace('~1','/').replace('~0','~')
        if type(doc)is list:
            need(re.fullmatch(r'0|[1-9][0-9]*',token)is not None,'canonical_pointer_index_required')
            try:doc=doc[int(token)]
            except IndexError as e:raise ExtensionError('missing_JSON_pointer')from e
        else:
            need(type(doc)is dict and token in doc,'missing_JSON_pointer');doc=doc[token]
    return doc
def select(source,p):return {'selection':{'source':deepcopy(source),'pointer':p}}
def unknown(why):return {'status':'Unknown','value':None,'reason':why}

class Resolver:
    """Formal files only. Outputs SourceRefs are historical metadata, never opened."""
    def __init__(self,root):self.root=Path(root).resolve();self.read=[]
    def raw(self,r,*,large_model=False):
        exact_ref(r);name=r['file'];p=Path(name)
        need(not p.is_absolute()and ':'not in name and '\\'not in name and '..'not in p.parts and p.parts[0]in FORMAL,'portable_formal_source_required')
        path=(self.root/p).resolve()
        need(path.is_relative_to(self.root/p.parts[0])and not any('private'in x.lower()for x in p.parts),'formal_source_escape_or_private')
        need(r['bytes']<= (12_000_000 if large_model and p.parts[0]=='models'else 256*1024),'public_artifact_size_limit')
        raw=path.read_bytes();fingerprint(raw,r);self.read.append(deepcopy(r));return raw
    def doc(self,r,*,large_model=False):return strict(self.raw(r,large_model=large_model))

def peer_case(peer,label):
    need(type(peer)is dict and peer.get('kind')in PEER_KINDS and type(peer.get('schema_version'))is int and peer['schema_version']==1,'peer_schema_unsupported')
    need(peer.get('required_acceptance_axes')==AXES,'peer_axes_contract')
    rows=peer.get('cases');need(type(rows)is list and rows and all(type(x)is dict for x in rows),'peer_cases_required')
    need(len({x.get('case')for x in rows})==len(rows),'peer_duplicate_case_labels')
    found=[(i,r)for i,r in enumerate(rows)if r.get('case')==label];need(len(found)==1,'peer_case_missing')
    i,r=found[0]
    need(r.get('classification')=='accepted_conditional_saved_case','peer_case_not_accepted')
    a=r.get('acceptance_axes');need(type(a)is dict and set(a)==set(AXES)and all(v is True for v in a.values()),'peer_all_typed_axes_required')
    need(r['native_ends']['main']==r['native_ends']['whole_cold_CP']==1 and type(r['native_ends']['main'])is int
         and type(r['native_ends']['whole_cold_CP'])is int and r['native_ends']['true_terminal']is True,'peer_two_true_native_ends')
    need(r['whole_CP']['all_guest_memory_compared']is False and all(r['whole_CP'].get(k)is True for k in ('full_gzip_and_decompressed_bytes_equal','eight_typed_domains_equal')),'peer_whole_CP_semantic_contract')
    need(r['whole_CP']['first_difference_stage']=='whole_CP_first_difference_before_decision'and r['whole_CP']['first_difference']is None,'peer_CP_stage_required')
    need(type(r['owned_process']['exit_code'])is int and r['owned_process']['exit_code']==0,'peer_owner_terminal_required')
    need(r['not_promoted']['certified_gross']is None and r['not_promoted']['server_score_formula']is None
         and r['not_promoted']['formal_server_inputs_accepted']is False and r['not_promoted'].get('C43_family_accepted'if peer['kind']=='saved_saturday1005_A_B1_typed_independent_acceptance'else'full_family_accepted')is False,'peer_scope_no_promotions')
    return i,r

def package_contract(row,package,peer_row,root_case,adoption,prereg):
    p=package.get('provenance');need(type(p)is dict and p.get('package_schema')=='BossNativeMechanismResultPackage_v1','package_schema')
    refs=p['original_artifacts'];need(set(refs)=={'summary','curve','curve_csv','conditional_score','assumptions','effective_scenario','actual_request','native_result','prepare_request'},'package_original9_refs')
    for source in refs.values():exact_ref(source)
    docs={name:package[field]for field,name in DOCS.items()}
    docs['summary']={k:v for k,v in package.items()if k not in EXTRA}
    need(p['original_top_level_fields']==list(docs['summary']),'original_summary_field_order_changed')
    for name,doc in docs.items():fingerprint(encoded(doc),refs[name])
    need(type(package['curve_csv_text'])is str,'full_original_CSV_text');fingerprint(package['curve_csv_text'].encode('utf-8'),refs['curve_csv'])
    summary=docs['summary'];request=docs['actual_request'];prepared=docs['prepare_request'];scenario=docs['effective_scenario'];f=peer_row['frozen_inputs']
    need(refs['summary']==peer_row['derived']['summary'],'summary_not_original_peer_bound')
    need(refs['curve']==summary['curve']and refs['curve_csv']==summary['curve_csv']and refs['conditional_score']==summary['conditional_score_file']and refs['assumptions']==summary['assumptions']and refs['native_result']==summary['result'],'embedded_refs_not_original_summary_bound')
    for k in ('curve','curve_csv','conditional_score','assumptions'):need(refs[k]==peer_row['derived'][k],'derived_not_peer_bound')
    need(refs['actual_request']==f['actual_request']==root_case['actual_request']and refs['effective_scenario']==f['saved_effective_scenario']==root_case['effective_scenario']
         and refs['prepare_request']==f['frozen_prepare_request'],'request_scenario_not_peer_root_bound')
    need(p['execution_binding']==peer_row['execution_binding']==adoption['execution_binding'],'execution_epoch_join')
    need(p['input_scenario']==f['original_scenario']and p['preregistration']==adoption['preregistration']and same_bytes(p['preregistration'],f['prereg']),'original_scenario_prereg_join')
    need(p['peer_selection']==row['peer_selection']==root_case['peer_selection'],'peer_selection_join')
    need(p['case']==row['experiment_case']==root_case['case']==peer_row['case'],'experiment_label_join')
    need(p['target_key']==row['target_key']==root_case['target_key']==peer_row['target_key']==f"{summary['resource']}:{summary['config_id']}",'target_join')
    fingerprint(encoded(prereg),f['prereg'])
    jobs=prereg['jobs'];found=[j for j in jobs if j['case']==row['experiment_case']];need(len(found)==1,'prereg_job_unique')
    job=found[0]
    need(job['prepare_request']==refs['prepare_request']and job['binding']==p['execution_binding']and same_bytes(job['effective_scenario'],refs['effective_scenario']),'prereg_input_ref_join')
    body=deepcopy(request);locator=body.pop('scenario_file',None)
    need(body==prepared and locator==refs['effective_scenario'],'prepare_body_or_saved_locator_changed')
    need(request['scenario_sha256']==sha256(canonical(scenario)).hexdigest(),'effective_scenario_canonical_hash')
    need(request['source_refs']['rotation_manifest']==row['manifest'],'execution_manifest_not_selected_profile')
    lineup=request['owned_instance_order'];cards=request['native_replay_json']['playerinfodown']['card']
    need(type(lineup)is list and len(lineup)==len(set(lineup))==6 and all(type(x)is str and re.fullmatch('card[1-9][0-9]*',x)for x in lineup),'full_six_alias_order')
    need(type(cards)is list and len(cards)==6 and all(type(c)is dict and set(c)=={'id','level','exp','stars','bless','inscription','rune','skin','evolve','lucky','attack','hp','locked','uid'}for c in cards),'complete_original_Card14_gear')
    need(lineup==p['frozen_lineup']==f['whole_six_alias_order']==root_case['frozen_lineup']==job['lineup'],'root_peer_lineup_join')
    need(type(root_case['frozen_cost'])is int,'root_cost_exact_integer')
    need(type(request['cost'])is int and request['cost']==p['frozen_cost']==f['cost']==root_case['frozen_cost']==job['cost'],'root_peer_cost_join')
    primary=peer_row['original_primary'];idx=primary['original_enemy_vector_index'];boss=request['boss_initialization']
    need(type(idx)is int and idx==boss['response_fields']['0x14']and primary['CardID']==boss['expected_card_id']
         and request['native_replay_json']['playerinfoup']['card'][idx]['id']==primary['CardID'],'ordered_original_primary_identity')
    need(type(root_case['BASE_calls'])is int and type(root_case['terminal_UI_round'])is int,'root_BASE_terminal_exact_integers')
    need(root_case['known_primary']is None or type(root_case['known_primary'])is int,'root_known_exact_integer_or_null')
    points=root_case['conditional_points'];need(points is None or(type(points)is list and len(points)==2 and all(type(v)is int and v>=0 for v in points)and points[0]<=points[1]),'root_score_exact_integer_interval_or_null')
    base=peer_row['primary_BASE'];need(type(base['count'])is int and base['count']>=0 and root_case['BASE_calls']==base['count'],'BASE_count_join')
    if base['observation']=='empty':
        need(base['count']==0 and base['known_settled_candidate']is None and summary['primary_known_quantities']is None and root_case['known_primary']is None,'empty_BASE_Unknown_not_zero')
    else:
        q=summary['primary_known_quantities']
        need(base['observation']=='nonempty'and base['count']>0 and type(base['known_settled_candidate'])is int and base['known_settled_candidate']>=0
             and q['base_calls']==base['count']and type(q['known_settled_candidate_subtotal'])is int
             and q['known_settled_candidate_subtotal']==base['known_settled_candidate']==root_case['known_primary'],'known_not_net_or_gross')
    need(package['conditional_score_data']==summary['conditional_score_projection']and package['conditional_score_data']['primary_comparison_interval']==peer_row['conditional_points_hypothesis_interval']==root_case['conditional_points'],'score_projection_peer_root_join')
    need(root_case['terminal_UI_round']==peer_row['native_ends']['terminal_UI'],'terminal_UI_peer_root_join')
    native=docs['native_result'];need(native['source_request']==refs['actual_request']and native['metrics']==summary['metrics']
         and native['status']=='native_terminal_complete'and native['native_main_ends']==native['CP_ends']==1
         and native['whole_checkpoint_replay_observed_semantics_equal']is True and native['all_guest_end_memory_bytes_compared']is False,'native_result_domain')
    need(summary['status']=='native_terminal_and_CP_complete'and summary['whole_CP_observed_semantics_equal']is True,'summary_complete')
    need(type(docs['curve']['rows'])is list and docs['curve']['rows'],'full_original_curve')
    need(all(x.get('server_score_formula')is None for x in (summary,docs['conditional_score'],docs['assumptions']))and summary['certified_primary_gross']is None
         and summary['certified_all_enemy_gross']is None and docs['assumptions']['server_legality']is None
         and root_case['server_score']is None and root_case['certified_gross']is None,'no_gross_server_promotion')
    expected_semantics='Unknown'if base['observation']=='empty'else'known_primary_settled_candidate_not_certified_gross'
    need(root_case['known_quantity_semantics']==expected_semantics,'root_known_quantity_domain')
    return base

def materialize(root,manifest_ref,*,expected_base,trusted_root_refs,expected_execution_refs):
    """External refs must be pinned by future binding. Manifest cannot self-authorize."""
    r=Resolver(root);manifest=r.doc(manifest_ref)
    need(type(manifest)is dict and set(manifest)=={'kind','schema_version','base','root_adoption','cases'}and manifest['kind']=='reviewed_mechanism_extension_v1'
         and type(manifest['schema_version'])is int and manifest['schema_version']==1,'extension_manifest_schema')
    need(manifest['base']==expected_base,'immutable_base_refs_changed')
    base=r.doc(expected_base['index'],large_model=True);ledger=r.doc(expected_base['ledger'],large_model=True);r.doc(expected_base['binding'],large_model=True)
    need(len(base['cases'])==32 and base['ledger']==expected_base['ledger']and base['counts']=={'formal':0,'conditional':14,'total':14},'base32_14_contract')
    need(manifest['root_adoption']in trusted_root_refs,'root_adoption_not_trusted_by_binding')
    adoption=r.doc(manifest['root_adoption'])
    need(adoption.get('kind')=='root_adopted_whole_six_boss_mechanism_cases_v1'and type(adoption.get('schema_version'))is int and adoption['schema_version']==1,'root_adoption_schema')
    need(all(type(adoption['counts'][k])is int for k in ('formal','conditional','total')),'root_counts_exact_integers')
    need({k:adoption['counts'][k]for k in ('formal','conditional','total')}==base['counts']and adoption['counts']['C']=='11/125'and adoption['counts']['A_H']=='0/8'
         and adoption['recommendation_or_full_family_accepted']is False,'root_count_or_family_promotion')
    need(adoption['execution_binding']in expected_execution_refs,'untrusted_execution_epoch');r.raw(adoption['execution_binding'],large_model=True)
    peer_ref=adoption['peer_review'];peer=r.doc(peer_ref);prereg=r.doc(adoption['preregistration'],large_model=True)
    need(adoption['mechanism']['accepted_donor_getAttack']=='Unknown'and adoption['mechanism']['accepted_early_queued_producer']=='Unknown'
         and adoption['mechanism']['author_source_contraction_is_not_promoted']is True,'root_unknown_not_author_source_contraction')
    rows=manifest['cases'];roots=adoption['cases']
    need(type(rows)is list and rows and len(base['cases'])+len(rows)<=100 and type(roots)is list and len(roots)==len(rows),'bounded_exact_extension_cases')
    need(all(type(adoption['new_native_ends'][k])is int for k in ('main','whole_cold_CP')),'root_native_ends_exact_integers')
    need(adoption['new_native_ends']=={'main':len(rows),'whole_cold_CP':len(rows)}and adoption['no_new_game_account_actions']is True,'root_native_budget_and_no_account_actions')
    profiles={p['profile']:p['manifest']for p in base['profiles']};targets={x['target_key']for x in ledger['targets']}
    existing={x['case_id']for x in base['cases']};added=[];metadata={};selected_peers=[]
    for ordinal,row in enumerate(rows):
        need(type(row)is dict and set(row)==CASE_KEYS,'extension_case_shape')
        cid=row['case_id'];need(type(cid)is str and re.fullmatch('[A-Za-z][A-Za-z0-9-]{2,95}',cid)is not None and cid not in existing,'duplicate_or_invalid_extension_case')
        existing.add(cid)
        need(row['target_key']in targets and row['profile']in profiles and row['manifest']==profiles[row['profile']],'profile_target_exact_pair');r.doc(row['manifest'])
        i,pc=peer_case(peer,row['experiment_case']);selected_peers.append(pc)
        need(row['peer_selection']=={'source':peer_ref,'pointer':f'/cases/{i}'},'peer_selection_exact')
        need(row['root_selection']=={'source':manifest['root_adoption'],'pointer':f'/cases/{ordinal}'},'root_selection_exact')
        rc=roots[ordinal]
        need(rc['case_id']==cid and rc['classification']=='accepted_conditional_saved_case'and rc['root_checks_all_passed']is True
             and rc['public_result']==row['public_result'],'root_accepted_package_exact')
        need(rc['root_donor_attribution']=='Unknown'and rc['root_queued_producer_attribution']=='Unknown','root_case_unknown_required')
        package=r.doc(row['public_result']);domain=package_contract(row,package,pc,rc,adoption,prereg)
        src=row['public_result'];empty=domain['observation']=='empty'
        slots={'scenario':select(src,'/effective_scenario_data'),'lineup':select(src,'/actual_request_data/owned_instance_order'),'cost':select(src,'/actual_request_data/cost'),
          'D_t':select(src,'/curve_data/rows'),'assumptions':select(src,'/assumptions_data'),'acceptance':{'selection':row['root_selection']},
          'mechanism':select(manifest['root_adoption'],'/mechanism'),'execution_epoch':select(adoption['execution_binding'],''),
          'known_primary':unknown('No observed primary BASE quantity; server zero is not inferred.')if empty else select(src,'/primary_known_quantities/known_settled_candidate_subtotal'),
          'conditional_points':unknown('Empty primary BASE; numeric points not promoted.')if empty else select(src,'/conditional_score_data/primary_comparison_interval')}
        added.append({'case_id':cid,'target_key':row['target_key'],'kind':'mechanism','execution_status':'reviewed_main_full_CP','comparison_scope':'complete_six_card_comparison',
          'manifest_sha256':row['manifest']['sha256'],'scenario_role':'frozen_scenario_or_recorded_training_reference','slots':slots,
          'known_primary_quantity_semantics':'Unknown'if empty else'known_primary_settled_candidate_not_certified_gross'})
        metadata[cid]={'BASE':deepcopy(domain),'peer_selection':row['peer_selection'],'root_selection':row['root_selection'],
          'case_specific_predicates':deepcopy(pc['mechanism_predicates']),'shared_study_mechanism_selection':{'source':manifest['root_adoption'],'pointer':'/mechanism'},
          'preregistration':adoption['preregistration'],'donor_identity':None,'queued_wall_producer':None}
    # Boolean mechanism/performance claims must also occur in accepted peer maps.
    for key,value in adoption['mechanism'].items():
        if type(value)is not bool or key=='author_source_contraction_is_not_promoted':continue
        witnessed=[p['mechanism_predicates'][key]for p in selected_peers if type(p['mechanism_predicates'].get(key))is bool]
        need(witnessed and all(v is value for v in witnessed),'mechanism_boolean_not_peer_bound')
    for key,value in adoption.get('performance',{}).items():
        if type(value)is not bool or key=='B0_rerun':continue
        matches=[v for k,v in peer['comparison'].items()if (k==key or k.startswith(key+'_'))and type(v)is bool]
        need(len(matches)==1 and matches[0]is value,'performance_boolean_not_peer_bound')
    return {'cases':deepcopy(base['cases'])+added,'ledger':deepcopy(ledger),'counts':deepcopy(base['counts']),
      'new_cases':added,'measurement_metadata':metadata,'formal_files_read':r.read}

def materialize_registry(root,registry_ref,*,expected_base,trusted_root_refs,expected_execution_refs):
    """Append independently adopted batches via data refs; never merge peer schemas."""
    r=Resolver(root);registry=r.doc(registry_ref)
    need(type(registry)is dict and set(registry)=={'kind','schema_version','base','manifests'}and registry['kind']=='reviewed_mechanism_extension_registry_v1'
         and type(registry['schema_version'])is int and registry['schema_version']==1,'extension_registry_schema')
    need(registry['base']==expected_base,'registry_base_changed')
    refs=registry['manifests'];need(type(refs)is list and 1<=len(refs)<=68,'bounded_registry_manifests')
    need(len({canonical(x)for x in refs})==len(refs),'duplicate_extension_manifest')
    baseline=r.doc(expected_base['index'],large_model=True);ledger=r.doc(expected_base['ledger'],large_model=True)
    cases=deepcopy(baseline['cases']);ids={x['case_id']for x in cases};requests=set();metadata={};new=[]
    for source in refs:
        batch=materialize(root,source,expected_base=expected_base,trusted_root_refs=trusted_root_refs,expected_execution_refs=expected_execution_refs)
        need(batch['cases'][:32]==baseline['cases']and batch['ledger']==ledger and batch['counts']==baseline['counts'],'batch_base_or_ledger_drift')
        for case in batch['new_cases']:
            cid=case['case_id'];need(cid not in ids,'duplicate_case_across_extensions');ids.add(cid)
            selected=batch['measurement_metadata'][cid]['peer_selection'];peer=r.doc(selected['source']);row=ptr(peer,selected['pointer'])
            request=canonical(row['frozen_inputs']['actual_request']);need(request not in requests,'duplicate_extension_actual_request');requests.add(request)
            cases.append(deepcopy(case));new.append(deepcopy(case));metadata[cid]=deepcopy(batch['measurement_metadata'][cid])
        r.read.extend(batch['formal_files_read'])
    need(len(cases)<=100,'bounded_total_cases')
    return {'cases':cases,'ledger':deepcopy(ledger),'counts':deepcopy(baseline['counts']),'new_cases':new,
      'measurement_metadata':metadata,'formal_files_read':r.read}
