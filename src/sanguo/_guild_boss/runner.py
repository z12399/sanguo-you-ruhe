"""Root-authorized single Guild1101 runner draft. --check never opens ELF/VM.

Runtime API shared with the separate bounded differentials worker:
build_battle / initialize_started_battle / prepare_profile / step /
drain_passive / export_initial_instances. No ranking, sweep, retry or live IO.
"""
from copy import deepcopy
import argparse
import importlib.util
import json
from pathlib import Path
import sys

from . import io as pure
from .scenario import need,canonical
from .runtime import (HERE,ROOT,Gate,Journal,load_plan,authorize,require_permit,
    verify_library_after_authorization,checked,ref,save_new,now)
from .observer import Observer,export_initial_instances,STATE




def legacy_module():
    from . import legacy_worker
    return legacy_worker


def _before_original_start(engine,observer,request,logic):
    s=observer.state
    if s['initial_bound']:return
    if request['kind']=='recorded_Guild1101_calibration_request_draft':position=request['recorded_inputs_exact']['tuple_input']['position']
    else:position=request['boss_initialization']['response_fields']['0x14']
    players={side:engine.oracle.read64(logic+offset)for side,offset in [('down',0),('up',8)]}
    down=engine._pointer_deque(players['down']+8);up=engine._pointer_deque(players['up']+8)
    observer.bind_originals(down,up,players,position);engine.primary_boss=up[position]
    observer.capture_curve(force=True)


def build_battle(request,gate,journal,observer_options=None,*,permit,initialize=True,progress=None,primary_hp_profile=None,primary_hp_journal=None):
    """Actual VM construction only after exact root permit; never used by pure QA.

    Returns(engine,observer). observer.cold_checkpoint is whole original config
    state; callers may also use engine.checkpoint/restore for dynamic CP.
    The observer object itself is not stored in checkpointed engine attributes.
    """
    progress={}if progress is None else progress
    progress['stage']='before_exact_permit'
    require_permit(permit,request);library=verify_library_after_authorization(permit);gate.check()
    from sanguo.native_replay import NativeReplayBattle
    from sanguo.native_boss import parse_boss_initialization
    holder={}
    class Engine(NativeReplayBattle):
        @property
        def reconstruction_events(self):return getattr(self,STATE)['events']
        @property
        def reconstruction_journal_cursor(self):return getattr(self,STATE)['journal_cursor']
        @reconstruction_journal_cursor.setter
        def reconstruction_journal_cursor(self,value):getattr(self,STATE)['journal_cursor']=value
        def _call(self,target,*args,**kwargs):
            gate.check();observer=holder.get('observer')
            if target==0x9D6C88 and observer is not None and observer.primary_hp_tap is not None:
                observer.primary_hp_tap.configure(args[0],args[2],args[3])
            if target==0x9D71D8 and observer is not None:_before_original_start(self,observer,request,args[0])
            value=super()._call(target,*args,**kwargs)
            if observer is not None:observer.flush_host_return()
            gate.check();return value
    # Publish even an incompletely constructed object before __init__. A load
    # failure must not disappear because tuple assignment never returned.
    engine=Engine.__new__(Engine);progress.update(engine=engine,stage='engine_constructor_entered')
    Engine.__init__(engine,str(library),ROOT,manifest='evidence/client-resources/runtime-cache-google-20261031/manifest.json',observe=True)
    progress['stage']='engine_constructor_completed'
    inventory=pure.read('evidence/native-mechanics-complete-0433-20261031.json')
    observer=Observer.__new__(Observer);progress.update(observer=observer,stage='observer_constructor_entered')
    Observer.__init__(observer,engine,inventory,gate,observer_options);holder['observer']=observer
    progress['stage']='observer_constructor_completed'
    observer.legacy=legacy_module();observer.request=deepcopy(request)
    if primary_hp_profile is not None:
        from .primary_hp_native import Tap
        need(primary_hp_journal is not None,'independent_primary_HP_raw_journal_required')
        observer.primary_hp_tap=Tap(observer,gate,primary_hp_journal,primary_hp_profile)
    # Exact whole loaded-ELF hash was checked before construction; original
    # provider validates every consumed XML byte against its frozen manifest.
    progress['stage']='original_combat_config_load_entered'
    engine.load_combat_config();gate.check();progress['stage']='original_combat_config_load_completed'
    observer.cold_checkpoint=engine.checkpoint();gate.check()
    journal.save('whole_cold_original_config_checkpoint_ready',{'library':permit['plan']['library'],
        'manifest_sha256':engine.provider.manifest_sha256,'full173_exec_onTrigger':True,
        'loaded_config_readiness':deepcopy(engine.combat_readiness)})
    if initialize:prepare_profile(engine,observer,request,gate,journal)
    progress['stage']='build_completed'
    return engine,observer


def preserve_partial_failure(out,progress):
    """Host bookkeeping only; do not call guest code or require a healthy VM."""
    engine=progress.get('engine');saved=[];errors=[]
    if engine is None:return {'stage':progress.get('stage'),'engine_created':False,'saved':saved,'save_errors':errors}
    state=getattr(engine,STATE,None)
    if state is not None:
        try:saved.append(save_new(out/'failure-observer.raw.json.gz',deepcopy(state),compressed=True))
        except Exception as exc:errors.append('observer_raw:'+type(exc).__name__+':'+str(exc))
    oracle=getattr(engine,'oracle',None);provider=getattr(engine,'provider',None)
    value={'stage':progress.get('stage'),'engine_allocated':True,'oracle_attribute_available':oracle is not None,
        'failure':deepcopy(getattr(engine,'failure',None)),'calls':deepcopy(getattr(oracle,'calls',None)),
        'provider_reads':deepcopy(getattr(provider,'reads',None)),
        'loaded':deepcopy(getattr(engine,'loaded',None)),'validations':deepcopy(getattr(engine,'validations',None)),
        'combat_readiness':deepcopy(getattr(engine,'combat_readiness',None)),
        'four_original_observers':{k:deepcopy(getattr(engine,a,None))for k,a in [('effects','effect_entries'),('skills','skill_emissions'),('damage','damage_entries'),('strategy','strategy_emissions')]},
        'coverage':'available partial host state only; constructor failure before oracle assignment cannot provide its internal partial object; no claim of complete VM dump'}
    try:saved.append(save_new(out/'failure-engine.public.json',value))
    except Exception as exc:errors.append('engine_raw:'+type(exc).__name__+':'+str(exc))
    return {'stage':progress.get('stage'),'engine_created':True,'saved':saved,'save_errors':errors}


def initialize_started_battle(engine,observer,request,gate,journal):
    observer.set_step(0,'source_initialization')
    if request['kind']=='recorded_Guild1101_calibration_request_draft':
        return observer.legacy.initialize_original_guild(engine,deepcopy(request['recorded_inputs_exact']),journal,gate)
    # Same original Guild order, generalized only over explicit Card14/BP/RNG
    # and maxTurn inputs. No old manual milestone or fixed11 count here.
    from sanguo.native_boss import parse_boss_initialization
    bridge=request;payload=deepcopy(bridge['native_replay_json'])
    token=engine.parse_replay_json(payload,excluded_fields=deepcopy(bridge['excluded_fields']),input_source=deepcopy(bridge['input_source']))
    journal.save('original_Replay_parser_before_Guild_init',token);gate.check()
    record=engine.replays[token['id']];o=engine.oracle
    time8=[int.from_bytes(bytes(o.uc.mem_read(record['pointer']+0x140+i*2,2)),'little',signed=True)for i in range(8)]
    wanted_time=[payload['time'][k]for k in ['year','month','day','hour','minute','second']]+[0,0]
    need(time8==wanted_time,'original_Replay_eight_short_time_readback')
    need(engine.active_replay is None and engine.logic is None,'fresh_Guild_logic_no_generic_late_BP_adapter')
    boss=parse_boss_initialization(request['boss_initialization'],enemy_count=len(record['cards']['up']))
    t=boss['native_tuple'];logic=o.allocate(0x160);engine._call(0x9D68DC,logic)
    vectors=[engine._card_vector(record['cards'][side])for side in ['down','up']]
    engine._call(0x9D6C88,logic,*vectors,t['position'],t['nonnegative_gate'],t['card_hp']);engine.logic=logic
    engine._call(0x9D91D8,logic,request['max_native_turns'])
    if request['kind']=='conditional_BossRotation_native_request_v1':
        need(o.read32(logic+0x38)==request['max_native_turns'],'original_rotation_maxTurn_readback')
    engine._call(0x9D6F98,logic,record['pointer'],record['pointer']+0x68)
    engine._call(0x9D7010,logic,record['pointer']+0xD0)
    need(engine._special_snapshot(logic+0x128)=={'dialog_id':0,'extra_cards':[],'victory_conditions':[]},'Guild_original_ctor_empty_SpecialInfo')
    readbacks=[]
    for i,side in enumerate(['down','up']):
        player=o.read64(logic+i*8);deck=engine._pointer_deque(player+8)
        need(len(deck)==len(record['cards'][side]),'complete_original_deck_count:'+side)
        for slot,(card,pointer)in enumerate(zip(record['cards'][side],deck)):
            actual=engine.full_battle_card_snapshot(pointer,source_card=card,use_runtime_stats=False)
            readbacks.append({'side':side,'slot':slot,'original_readback':actual})
        strategy=engine.strategy_snapshot(player);bp=payload['playerinfo'+side]
        need((strategy['id'],strategy['level'],strategy['round_gate'])==(bp['strategy']['id'],bp['strategy']['level'],bp['strategystartturn']),'original_BP_strategy_readback')
        need(engine._call(0xA0B8AC,player)==bp['hp'],'original_BP_wall_readback')
        need(list(o.uc.mem_read(player+0x158,3))==[1,1,0],'declared_Auto_from_ctor_control_readback')
    up=engine._pointer_deque(o.read64(logic+8)+8);engine.primary_boss=up[t['position']]
    need(o.read32(engine.primary_boss+0x48)==request['boss_initialization']['expected_card_id'],'original_primary_identity_readback')
    need(o.read32(engine.primary_boss+0x84,signed=True)==t['card_hp']and o.read32(engine.primary_boss+0x88,signed=True)==t['card_hp'],'original_Guild_birth_HP_tuple_override_readback')
    journal.save('all_explicit_Guild_readbacks_before_original_start',{'cards':readbacks,'time8':time8,'boss_tuple':boss,
        'control':'original_ctor_Auto_no_UI_projection','call_order':['C1','initPlayers','setMaxTurn','initPlayerInfos','Rand','start_next']})
    engine._call(0x9D71D8,logic);engine.started=True;gate.check()
    return {'complete_input_readbacks':True,'card_count':len(readbacks),'control':'Auto-from-original-ctor-start'}


def _projection(engine,observer,gate,journal,index,metadata=True):
    observer.flush_host_return();observer.capture_curve(force=True)
    return observer.legacy.exact_projection(engine,gate,journal,index,metadata=metadata)


def step(engine,observer,gate,journal,step_index):
    gate.step();observer.set_step(step_index,'native_execTurn')
    engine._call(0x9D7424,engine.logic)
    view=_projection(engine,observer,gate,journal,step_index,metadata=True)
    journal.save('native_step_raw_before_any_metric_oracle',{'step':step_index,'view':view,
        'new_observer_events':deepcopy(observer.state['events'][engine.reconstruction_journal_cursor:])})
    engine.reconstruction_journal_cursor=len(observer.state['events']);return view


def prepare_profile(engine,observer,request,gate,journal):
    initialization=initialize_started_battle(engine,observer,request,gate,journal)
    view=_projection(engine,observer,gate,journal,0);views=[view];steps=0;calibration=None
    if request['kind']=='recorded_Guild1101_calibration_request_draft':
        source=request['recorded_inputs_exact']
        while not view['state']['extra_card_started']:
            need(steps<128 and not view['state']['battle_end'],'recorded_initial_extra_card_prefix_budget')
            steps+=1;view=step(engine,observer,gate,journal,steps);views.append(view)
            observer.legacy.assert_context(view,source)
        while not observer.legacy.manual_ui_pause(view['state']):
            need(steps<128 and not view['state']['battle_end'],'recorded_first_manual_predicate_budget')
            steps+=1;view=step(engine,observer,gate,journal,steps);views.append(view)
            observer.legacy.assert_context(view,source)
        observer.legacy.compare_pause(view,source,journal,gate)
        calibration={'first_comparable_deviation':None,'recorded_initial_projection_equal':True,
                     'source_manual_tuple':[5,2,3],'original_prefix_exec_calls':steps}
        control=observer.legacy.apply_control_input(engine,gate,journal,'recorded_UI_Auto')
        journal.save('source_recorded_Auto_input_not_live_UI',control)
    observer.prepared={'initialization':initialization,'views':views,'last_view':view,'steps':steps,'calibration':calibration}
    return observer.prepared


def drain_passive(engine,observer,gate,journal,limit=128):
    need(type(limit)is int and 1<=limit<=128,'bounded_original_passive_drain')
    rows=[]
    for index in range(limit):
        gate.step();observer.set_step(observer.state['step'],'synthetic_API_fixture_original_passive_drain')
        value=engine._call(0x9D76A8,engine.logic)
        row={'call_index':index,'original_return_W0':value,'queue_curve':observer.capture_curve(force=True)}
        journal.save('original_execPassiveSkillInList_raw',row);rows.append(row)
        need(value in (0,1),'original_passive_drain_bool_return_domain')
        if value==1:return rows
    raise ValueError('original_passive_drain_not_empty_within128; raw retained no fake success')


def _four_originals(engine):
    return {'effects':deepcopy(engine.effect_entries),'skills':deepcopy(engine.skill_emissions),
            'damage':deepcopy(engine.damage_entries),'strategy':deepcopy(engine.strategy_emissions)}


def _run_pass(engine,observer,request,gate,journal):
    prepared=prepare_profile(engine,observer,request,gate,journal)
    steps=prepared['steps'];views=prepared['views'];view=prepared['last_view']
    while not view['state']['battle_end']:
        steps+=1;view=step(engine,observer,gate,journal,steps);views.append(view)
    need(engine._call(0x9D70A4,engine.logic)!=0,'original_native_terminal_required')
    observer.flush_host_return();observer.capture_curve(force=True)
    semantic={'initialization':prepared['initialization'],'calibration':prepared['calibration'],'exec_calls':steps,
        'full_views':views,'full_decoded_terminal':view,'readonly_observer':observer.snapshot(),
        'four_original_observers':_four_originals(engine),'original_battle_end':True}
    journal.save('whole_semantic_raw_before_metrics_or_CP_acceptance',semantic)
    return semantic


def run_authorized(plan_path,auth_path,out_path):
    permit=authorize(plan_path,auth_path);plan=permit['plan'];request=permit['request']
    out=Path(out_path).resolve();need(out.is_relative_to(HERE)and out!=HERE,'new_contained_runtime_output_only')
    out.mkdir(parents=True,exist_ok=False);journal=Journal(out);gate=Gate(plan['budgets'])
    save_new(out/'started.public.json',{'started_at_utc':now(),'plan':permit['plan_ref'],'authorization':permit['auth_ref'],
        'request':plan['request'],'budgets':plan['budgets'],'no_retry':True})
    engine=None;observer=None;runs=[];progress={};hp_runs=[];hp_refs=[];hp_journal=None
    hp_profile=plan.get('experimental_profile')
    if hp_profile is not None:
        from .primary_hp_native import SidecarJournal
        hp_journal=SidecarJournal(out)
    try:
        journal.save('complete_explicit_request_before_native_import',request)
        engine,observer=build_battle(request,gate,journal,permit=permit,initialize=False,progress=progress,primary_hp_profile=hp_profile,primary_hp_journal=hp_journal)
        for i in range(1+plan['budgets']['checkpoint_replays']):
            if i:
                tap=observer.primary_hp_tap
                if tap is not None:tap.suspended=True;hp_journal.save('restore_begin_outside_per_pass_semantics',{'pass':i})
                engine.restore(observer.cold_checkpoint);gate.check()
                if tap is not None:tap.suspended=False;hp_journal.save('restore_end_cold_dictionary_replaced',{'pass':i})
            journal.save('before_authorized_pass',{'pass':i,'role':'main'if i==0 else'whole_cold_config_CP_replay'})
            semantic=_run_pass(engine,observer,request,gate,journal)
            save_new(out/('main.raw.json.gz'if i==0 else'CP.raw.json.gz'),semantic,compressed=True);runs.append(semantic)
            if observer.primary_hp_tap is not None:
                hp_raw=observer.primary_hp_tap.snapshot_terminal_unsealed()
                hp_refs.append(save_new(out/('primary-hp-main.raw.json.gz'if i==0 else'primary-hp-CP.raw.json.gz'),hp_raw,compressed=True));hp_runs.append(hp_raw)
        equal=None
        if len(runs)==2:
            delta=observer.legacy.first_difference(runs[0],runs[1]);journal.save('whole_CP_first_difference_before_decision',delta)
            need(delta is None,'whole_checkpoint_replay_observed_semantics_diverged');equal=True
        hp_equal=None
        if hp_profile is not None:
            need(len(hp_runs)==2,'primary_HP_requires_full_main_plus_cold_CP')
            hp_delta=observer.legacy.first_difference(hp_runs[0],hp_runs[1]);hp_journal.save('complete_primary_HP_CP_first_difference_before_verdict',hp_delta)
            need(hp_delta is None,'primary_HP_whole_sidecar_CP_diverged');hp_equal=True
        for p in plan['source_pins']:checked(p)
        need(ref(plan_path)==permit['plan_ref']and ref(auth_path)==permit['auth_ref'],'plan_or_authorization_changed')
        gate.check()
        from .metrics import measure
        measured=measure(runs[0]['readonly_observer'],request['scoring_assumption'])
        save_new(out/'metrics.public.json',measured)
        if hp_profile is not None:
            from .primary_hp_native import project_completed
            for p in hp_refs:checked(p)
            hp_measure=project_completed(hp_runs[0],whole_CP_equal=hp_equal,source_pins_current=True,raw_saved_before_projection=True)
            hp_journal.save('derived_primary_HP_measurement_after_full_raw_and_CP',hp_measure)
            save_new(out/'primary-hp-measure.public.json',hp_measure)
        result={'status':'native_terminal_complete','finished_at_utc':now(),'native_main_ends':1,'CP_ends':len(runs)-1,
            'whole_checkpoint_replay_observed_semantics_equal':equal,'all_guest_end_memory_bytes_compared':False,
            'calibration':runs[0]['calibration'],'metrics':ref(out/'metrics.public.json'),
            'gross_not_net_and_scoring_still_hypothetical':True,'server_verified':None,'source_request':plan['request'],
            'budget_used':{'steps':gate.steps,'events':gate.events},'no_retry':True}
        if hp_profile is not None:
            result['experimental_primary_hp']={'profile':deepcopy(hp_profile),'measurement':ref(out/'primary-hp-measure.public.json'),
                'raw_main':hp_refs[0],'raw_CP':hp_refs[1],'whole_sidecar_CP_equal':hp_equal}
        gate.check();save_new(out/'result.public.json',result);print(json.dumps(result,ensure_ascii=False))
    except BaseException as exc:
        if observer is not None and observer.primary_hp_tap is not None:
            save_new(out/'failure-primary-hp.raw.json.gz',deepcopy(observer.primary_hp_tap.state),compressed=True)
        partial=preserve_partial_failure(out,progress)
        error={'status':'failed_raw_retained','native_main_ends_completed':len(runs)>0,'CP_passed':None,'error':type(exc).__name__+':'+str(exc),
            'no_retry':True,'accepted_as_completed':False,
            'first_comparable_deviation':deepcopy(getattr(exc,'public_first_divergence',None)),
            'partial_raw_preservation':partial}
        save_new(out/'failure.public.json',error);raise
    finally:
        journal.close()
        if hp_journal is not None:hp_journal.close()


def main():
    p=argparse.ArgumentParser(description=__doc__);mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true');mode.add_argument('--run',action='store_true')
    p.add_argument('--plan',required=True);p.add_argument('--authorization');p.add_argument('--out');a=p.parse_args()
    if a.check:
        plan,request=load_plan(a.plan)
        print(json.dumps({'status':'pure_plan_checked_no_VM_ELF','profile':request['kind'],'maximum_native_ends':plan['maximum_native_ends']}));return
    need(a.authorization is not None and a.out is not None,'explicit_root_authorization_and_new_output_required')
    run_authorized(a.plan,a.authorization,a.out)


if __name__=='__main__':main()
