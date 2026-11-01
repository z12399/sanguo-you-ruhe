"""Single-command orchestration; explicit run is its own offline execution request."""
from copy import deepcopy
from pathlib import Path
import json
import os
import sys
from . import io
from .context import ROOT,OWNED,locate,new_output
from .scenario import need,canonical,compose,recorded_baseline,exact,integer,scoring

BINDING='models/guild-boss1101-cli-binding-v2.json'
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


def prepare(scenario_name,lineup=None):
    binding=check_sources()
    scenario=io.read(scenario_name)
    if scenario.get('kind')=='conditional_guild_offline_scenario':
        scenario=deepcopy(scenario)
        if lineup is not None:
            need(type(lineup)is list and len(lineup)>0,'explicit_nonempty_alias_lineup')
            scenario['lineup']=list(lineup)
        roster,index,costs,refs=io.load_sources()
        request=compose(scenario,roster,index,costs,refs)
        for row in scenario['attribution'].values():
            for pin in row['source_refs']:
                need(pin in list(refs.values())+[io.ref(io.BASELINE)],'unapproved_attribution_source')
                need(io.ref(pin['file'])==pin,'attribution_source_changed')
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


def check(scenario,lineup=None):
    _,request,budget,_=prepare(scenario,lineup)
    answer={'status':'checked_sources_and_composition_only','profile':request['kind'],
        'owned_aliases':request['owned_instance_order'],'cost':request.get('cost'),
        'budget':budget,'maximum_native_ends':2,'VM':0,'ELF_reads':0,
        'native_terminal':None,'CP_equal':None,'gross_damage':None,'server_score':None}
    if request.get('schema_version')==2:
        answer['shared_current_hp']=request['boss_initialization']['response_fields']['0x27c']
    return answer


def execute(scenario_name,out_name,*,lineup=None,library=None):
    # Validation precedes output creation. No ELF open or native module import yet.
    scenario,request,budget,binding=prepare(scenario_name,lineup)
    lib=library_path(library)
    out=new_output(out_name)
    from .runtime import save_new,ref,now,LIBRARY_BYTES,LIBRARY_SHA
    out.mkdir(parents=True,exist_ok=False)
    effective=out/'scenario.json';save_new(effective,scenario)
    if request['kind']=='conditional_Guild_native_request_draft':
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
    plan_pin=save_new(out/'plan.json',plan)
    save_new(out/'preregistration.json',{'kind':'Guild1101_user_command_preregistration',
        'created_at_utc':now(),'plan':plan_pin,'request':request_pin,
        'input_scenario':io.ref(scenario_name),'effective_scenario':io.ref(effective),
        'assumptions':request.get('attribution',{'control_profile':request['control_profile']}),
        'control_profile':request['control_profile'],'required_original_terminal':True,
        'required_whole_observed_semantic_CP_equal':True,'maximum_native_ends':2,
        'damage_prediction':None,'terminal_turn_prediction':None,'score_prediction':None,
        'baseline144051_or2116_used_as_output_oracle':False,'no_retry':True})
    save_new(out/'authorization.json',{'kind':'root_authorized_Guild1101_native_v1','allowed':True,
        'authorization_basis':'Explicit local guild_boss run command supplied by user; offline execution only.',
        'plan':plan_pin,'request':request_pin,'source_pins':plan['source_pins'],'budgets':budget,
        'maximum_native_ends':2,'conditional_assumptions_accepted':True})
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
