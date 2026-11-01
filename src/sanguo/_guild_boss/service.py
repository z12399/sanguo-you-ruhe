"""Single-command orchestration; explicit run is its own offline execution request."""
from copy import deepcopy
from pathlib import Path
import json
import os
import sys
from . import io
from .context import ROOT,OWNED,locate,new_output
from .scenario import need,canonical,compose,recorded_baseline,exact,integer,scoring

BINDING='models/boss-rotation-cli-binding-v7.json'
RECORDED_KEYS={'schema_version','kind','source_ref','scoring','budgets'}


def check_sources():
    binding=io.read(BINDING)
    need(binding['kind']=='Guild1101_formal_CLI_exact_source_binding','source_binding_kind')
    for pin in binding['files']+binding['external_formal_dependencies']:
        need(io.ref(pin['file'])==pin,'immutable_source_changed:'+pin['file'])
    return binding


def validate_budget(b):
    exact(b,{'wall_seconds','microsteps','events','checkpoint_replays'},'budgets')
    integer(b['wall_seconds'],'wall_seconds',1,600)
    integer(b['microsteps'],'microsteps',1,20000)
    integer(b['events'],'events',1,200000)
    integer(b['checkpoint_replays'],'checkpoint_replays',1,1)


def apply_owned_lineup_override(scenario,lineup,roster,roster_ref):
    """Resize only an already explicit zero constraint, never unknown inputs."""
    need(type(lineup)is list and 1<=len(lineup)<=338,'explicit_nonempty_alias_lineup')
    old=scenario.get('lineup');excluded=scenario.get('excluded_fields')
    exact(excluded,{'side_0x60','card_u16_0x3a','dialog_id','random_position'},'excluded')
    exact(excluded['card_u16_0x3a'],{'down','up'},'card3a')
    declared=excluded['card_u16_0x3a']['down']
    need(type(old)is list and 1<=len(old)<=338 and type(declared)is list and
         len(declared)==len(old) and all(type(v)is int and v==0 for v in declared),
         'explicit_all_zero3a_vector:down')
    inventory={row['instance']:row for row in roster['cards']}
    for alias in lineup:
        need(type(alias)is str and alias in inventory,'owned_instance_lineup_required')
        source=inventory[alias].get('current_unnamed_u16_at_0x3a')
        need(type(source)is dict and type(source.get('value'))is int and source['value']==0,
             'nonzero_owned3a_not_representable:'+alias)
    attribution=scenario.get('attribution')
    need(type(attribution)is dict,'exact_keys_required:attribution_groups')
    row=attribution.get('constraints')
    exact(row,{'kind','note','source_refs'},'attribution.constraints')
    need(row['kind']in {'scenario_assumption','source_derived','user_provided'} and
         type(row['note'])is str and row['note'].strip(),'attribution_kind_note:constraints')
    need(type(row['source_refs'])is list,'attribution_source_refs:constraints')
    need(row['kind']!='source_derived' or row['source_refs'],'derived_claim_needs_source_pin:constraints')
    derivation={'kind':'CLI_lineup_override_explicit_all_zero_constraint',
        'field':'excluded_fields.card_u16_0x3a.down','declared_original_length':len(old),
        'derived_length':len(lineup),'selected_owned_aliases':list(lineup),
        'basis':'Original strict integer-zero declaration plus selected frozen owned integer-zero source values; not a live/server zero inference.'}
    scenario['lineup']=list(lineup)
    excluded['card_u16_0x3a']['down']=[0 for _ in lineup]
    row['note']+='\nCLI --lineup normalization: '+json.dumps(derivation,ensure_ascii=False,sort_keys=True)
    if roster_ref not in row['source_refs']:row['source_refs'].append(deepcopy(roster_ref))


def prepare(scenario_name,lineup=None):
    binding=check_sources()
    scenario=io.read(scenario_name)
    if scenario.get('kind')in {'conditional_guild_offline_scenario','conditional_boss_offline_scenario'}:
        scenario=deepcopy(scenario)
        roster,index,costs,refs=io.load_sources(scenario)
        if lineup is not None:
            apply_owned_lineup_override(scenario,lineup,roster,refs['roster'])
        request=io.compose_request(scenario,roster,index,costs,refs)
        budget=scenario['budgets']
    elif scenario.get('kind')=='recorded_guild_calibration_scenario':
        exact(scenario,RECORDED_KEYS,'recorded_scenario')
        need(type(scenario['schema_version'])is int and scenario['schema_version']==1,'schema_version1')
        need(lineup is None,'recorded_namespace_does_not_accept_owned_alias_override')
        need(scenario['source_ref']==io.ref(io.BASELINE),'recorded_source_override_forbidden')
        request=recorded_baseline(io.read(io.BASELINE),scenario['source_ref'],scenario['scoring'])
        budget=scenario['budgets']
    else:raise ValueError('explicit_supported_scenario_kind_required')
    validate_budget(budget)
    return scenario,request,deepcopy(budget),binding


def library_path(given):
    value=given if given else os.environ.get('SANGUO_NATIVE_LIBRARY')
    need(type(value)is str and bool(value.strip()),'run_requires_library_argument_or_SANGUO_NATIVE_LIBRARY')
    return str(Path(value).expanduser().resolve())


def experimental_profile(request,enabled):
    need(type(enabled)is bool,'explicit_experimental_primary_HP_flag')
    if not enabled:return None
    from .primary_hp_native import PROFILE
    need(request['kind']=='conditional_Guild_native_request_draft'and request['control']=='Auto-from-original-ctor-start','primary_HP_v1_conditional_Auto_only')
    return deepcopy(PROFILE)


def check(scenario,lineup=None,*,experimental_primary_hp=False):
    _,request,budget,_=prepare(scenario,lineup)
    answer={'status':'checked_sources_and_composition_only','profile':request['kind'],
        'owned_aliases':request['owned_instance_order'],'cost':request.get('cost'),
        'budget':budget,'maximum_native_ends':2,'VM':0,'ELF_reads':0,
        'native_terminal':None,'CP_equal':None,'gross_damage':None,'server_score':None}
    if request.get('schema_version')==2:
        answer['shared_current_hp']=request['boss_initialization']['response_fields']['0x27c']
    if request['kind']=='conditional_BossRotation_native_request_v1':
        answer['target']={key:request[key]for key in ('resource','config_id','initialization_route','response_producer','mode_context')}
    profile=experimental_profile(request,experimental_primary_hp)
    if profile is not None:answer['experimental_profile']=profile;answer['certified_primary_gross']=None
    return answer


def execute(scenario_name,out_name,*,lineup=None,library=None,experimental_primary_hp=False):
    # Validation precedes output creation. No ELF open or native module import yet.
    scenario,request,budget,binding=prepare(scenario_name,lineup)
    profile=experimental_profile(request,experimental_primary_hp)
    lib=library_path(library)
    out=new_output(out_name)
    from .runtime import save_new,ref,now,LIBRARY_BYTES,LIBRARY_SHA
    out.mkdir(parents=True,exist_ok=False)
    effective=out/'scenario.json';save_new(effective,scenario)
    rotation=request['kind']=='conditional_BossRotation_native_request_v1'
    if request['kind']in {'conditional_Guild_native_request_draft','conditional_BossRotation_native_request_v1'}:
        request=io.compose_file(str(effective))
    save_new(out/'request.json',request)
    pins=binding['files']+binding['external_formal_dependencies']+[io.ref(BINDING),io.ref(effective),io.ref(scenario_name)]
    # Collapse identical locators only; conflicting pins never get overwritten.
    unique={}
    for p in pins:
        need(p['file']not in unique or unique[p['file']]==p,'source_pin_collision')
        unique[p['file']]=p
    request_pin=ref(out/'request.json')
    plan={'kind':'root_Guild1101_native_plan_v1','schema_version':1,'single_worker':True,
        'status':'explicit_user_offline_run','request':request_pin,'source_pins':list(unique.values()),
        'budgets':budget,'maximum_native_ends':2,
        'library':{'path':lib,'bytes':LIBRARY_BYTES,'sha256':LIBRARY_SHA},
        'native_result_yet':None,'execution_requires_separate_root_exact_authorization':False,
        'scope':'One explicit user-command offline scenario, main plus complete cold-config CP; no live game action, search, fit or retry.'}
    if rotation:plan['kind']='root_BossRotation_native_plan_v1'
    if profile is not None:plan.update(kind='root_Guild1101_primary_hp_plan_v1',experimental_profile=profile)
    plan_pin=save_new(out/'plan.json',plan)
    save_new(out/'preregistration.json',{'kind':'Guild1101_user_command_preregistration',
        'created_at_utc':now(),'plan':plan_pin,'request':request_pin,
        'input_scenario':io.ref(scenario_name),'effective_scenario':io.ref(effective),
        'assumptions':request.get('attribution',{'control_profile':request['control_profile']}),
        'control_profile':request['control_profile'],'required_original_terminal':True,
        'required_whole_observed_semantic_CP_equal':True,'maximum_native_ends':2,
        'damage_prediction':None,'terminal_turn_prediction':None,'score_prediction':None,
        'baseline144051_or2116_used_as_output_oracle':False,'no_retry':True})
    authorization={'kind':'root_authorized_Guild1101_primary_hp_v1'if profile is not None else'root_authorized_Guild1101_native_v1','allowed':True,
        'authorization_basis':'Explicit local guild_boss run command supplied by user; offline execution only.',
        'plan':plan_pin,'request':request_pin,'source_pins':plan['source_pins'],'budgets':budget,
        'maximum_native_ends':2,'conditional_assumptions_accepted':True}
    if rotation:authorization['kind']='root_authorized_BossRotation_native_v1'
    if profile is not None:authorization['experimental_profile']=profile
    save_new(out/'authorization.json',authorization)
    # The original gate hashes the ELF only after exact plan/input authorization.
    from .runner import run_authorized
    try:
        run_authorized(out/'plan.json',out/'authorization.json',out/'native')
        from .report import publish
        return publish(out,request)
    except BaseException as error:
        save_new(out/'command-failure.json',{'status':'failed_raw_retained_no_retry',
            'error_type':type(error).__name__,'error':str(error),'accepted':False,
            'native_raw_location':'native/','no_retry':True})
        raise
