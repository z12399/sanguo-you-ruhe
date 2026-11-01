"""Exact selected frozen projection/control/Guild initializer helpers; no old CLI."""
from copy import deepcopy
from hashlib import sha256
from .legacy_contracts import (SIDES,INPUT_SOURCE,require,canonical,first_difference,
    manual_ui_pause,projected_control_bytes,recorded_auto_event)
class ProjectionDivergence(ValueError):
    def __init__(self,delta):
        super().__init__('first_projection_divergence_stop_no_retune')
        self.public_first_divergence=deepcopy(delta)

def exact_projection(engine,gate,journal,index,*,metadata=True):
    from sanguo.live_battle_snapshot import LiveBattleSnapshot
    def read(address,size):
        gate.check();raw=bytes(engine.oracle.uc.mem_read(address,size));gate.check();return raw
    decoded=LiveBattleSnapshot(read,engine.oracle.BASE).snapshot_logic(engine.logic,retries=0,include_private=True)
    journal.save('native_original_projection_before_oracle',{'microstep':index,'decoded':decoded,
        'events_since_previous_view':deepcopy(engine.reconstruction_events[engine.reconstruction_journal_cursor:])})
    engine.reconstruction_journal_cursor=len(engine.reconstruction_events);gate.check()
    require(decoded.get('status')=='completed','offline_original_decoder_failed_no_retry')
    state=decoded['state'];addresses=decoded['private_diagnostics']['card_addresses'];rows={};waits={};flags={}
    for alias,pointer in addresses.items():
        waits[alias]=engine.oracle.read32(pointer+0x90,signed=True)
        flags[alias]=engine.oracle.uc.mem_read(pointer+0x20,1)[0]
        if metadata:
            source=engine.card_snapshot(pointer);gate.check()
            rows[alias]={'card_id':source['card_id'],'position':state['cards'][alias]['position'],
                'runtime_current_country_raw':engine.oracle.read32(pointer+0x64,signed=True),
                'typed_equipment_slots':{'inscription':source['blessing1'],'rune':source['blessing2'],'skin':source['skin']},
                'skill_vector_slot_count':len(source['skills']),
                'ordered_skills':[None if s is None else {'ordinal':i,**s}for i,s in enumerate(source['skills'])]}
    controls={};strategies={}
    for i,side in enumerate(SIDES):
        player=engine.oracle.read64(engine.logic+i*8)
        controls[side]=list(engine.oracle.uc.mem_read(player+0x158,3))
        strategies[side]=engine.strategy_snapshot(player);gate.check()
        strategies[side]['commands']=engine._list_int(player+0x170)
    context={'position':engine.oracle.read32(engine.logic+0x34,signed=True),
        'T_current':engine.oracle.read32(engine.logic+0x2c,signed=True),
        'third_initial':engine.oracle.read32(engine.logic+0x30,signed=True),
        'max_native_turns':engine.oracle.read32(engine.logic+0x38,signed=True),
        'boss_mode':bool(engine.oracle.uc.mem_read(engine.logic+0x42,1)[0])}
    value={'microstep':index,'state':state,'metadata':rows,'base_wait':waits,'boss_flags':flags,
           'strategy_controls':controls,'strategies':strategies,'context':context}
    journal.save('additional_original_readback_before_oracle',value);gate.check()
    return value

def assert_context(view,inputs):
    wanted={'position':inputs['tuple_input']['position'],'T_current':inputs['tuple_input']['T'],
            'third_initial':inputs['tuple_input']['third'],'max_native_turns':80,'boss_mode':True}
    require(view['context']==wanted,'consumed_tuple_or_limit_changed_before_manual_pause')

def compare_pause(view,inputs,journal,gate):
    expected={'state':inputs['expected_state'],'metadata':inputs['expected_metadata'],
        'base_wait':inputs['expected_base_wait'],'boss_flags':inputs['expected_boss_flags'],
        'strategy_controls':inputs['controls']}
    actual={key:view[key]for key in expected}
    delta=first_difference(expected,actual)
    journal.save('first_projection_divergence_or_equal_before_decision',{'first_divergence':delta,'equal':delta is None});gate.check()
    if delta is not None:raise ProjectionDivergence(delta)
    for side in SIDES:
        original=inputs['bridge']['native_replay_json']['playerinfo'+side]
        row=view['strategies'][side]
        require(row['id']==original['strategy']['id'] and row['level']==original['strategy']['level'] and
                row['round_gate']==original['strategystartturn'] and row['commands']==[],
                'actual_observed_strategy_identity_level_gate_or_empty_commands_differs')

def apply_control_input(engine,gate,journal,event):
    # This is the explicitly approved original UI control INPUT projection.
    # It is not an effect hook, a new game rule, or a fake Cocos instance.
    if event=='recorded_UI_Auto':
        require((engine.oracle.read32(engine.logic+0x28),engine.oracle.read32(engine.logic+0x20),
                 engine.oracle.read32(engine.logic+0x24))==(5,2,3),'Auto_only_after_exact_saved_pause')
    down=engine._call(0x9D7058,engine.logic);gate.check()
    require(down==engine.oracle.read64(engine.logic),'original_getPlayerDown_ABI_readback')
    before=bytes(engine.oracle.uc.mem_read(down,0x1E0));after=projected_control_bytes(before,event)
    journal.save('original_UI_control_input_before_apply',{'event':event,'before_player_bytes_hex':before.hex(),
        'projected_after_player_bytes_hex':after.hex(),
        'source_store_va':(['0x7d50a4']if event=='initial_manual_UI_setting'else['0x7b0414','0x7b0420'])});gate.check()
    if event=='initial_manual_UI_setting':engine.oracle.uc.mem_write(down+0x159,b'\0')
    else:engine.oracle.uc.mem_write(down+0x158,b'\1\1')
    observed=bytes(engine.oracle.uc.mem_read(down,0x1E0))
    journal.save('original_UI_control_input_after_apply',{'event':event,'after_player_bytes_hex':observed.hex()});gate.check()
    require(observed==after,'UI_control_projection_touched_other_player_bytes')
    return {'event':event,'control_bytes_before':list(before[0x158:0x15b]),
        'control_bytes_after':list(observed[0x158:0x15b]),'whole_existing_player_other_bytes_unchanged':True,
        'original_UI_callback_executed':False,'scope':'source-pinned combat control input only; no UI objects/actions'}

def initialize_original_guild(engine,inputs,journal,gate):
    """Reuse original Replay JSON parser; invoke Guild initializer ABI in source order."""
    bridge=inputs['bridge']
    token=engine.parse_replay_json(deepcopy(bridge['native_replay_json']),
        excluded_fields=deepcopy(bridge['excluded_fields']),input_source=INPUT_SOURCE);gate.check()
    journal.save('original_Replay_parser_full_readback_before_init',token);gate.check()
    record=engine.replays[token['id']];o=engine.oracle
    time8=[int.from_bytes(bytes(o.uc.mem_read(record['pointer']+0x140+i*2,2)),'little',signed=True)for i in range(8)]
    require(time8==[0]*8,'original_JSON_Replay_eight_short_ctor_parse_readback_mismatch')
    # Deliberately leave active_replay=None: generic NativeReplayBattle's
    # before-start adapter applies initPlayerInfos AFTER Rand; Guild requires
    # 7c1d14 -> 7c1e64 -> 7c1e8c -> 7c1ea4 instead.
    require(engine.active_replay is None and engine.logic is None,'fresh_owned_Guild_logic_required')
    logic=o.allocate(0x160);engine._call(0x9D68DC,logic)
    vectors=[engine._card_vector(record['cards'][side])for side in SIDES]
    for side,vector in zip(SIDES,vectors):
        begin,end=o.read64(vector),o.read64(vector+8)
        original=record['pointer']+(0 if side=='down'else 0x68)+0x48
        a,b=o.read64(original),o.read64(original+8)
        require(bytes(o.uc.mem_read(begin,end-begin))==bytes(o.uc.mem_read(a,b-a)), 'original_parsed_full_Card64_vector_copy_mismatch')
    t=inputs['tuple_input'];engine._call(0x9D6C88,logic,*vectors,t['position'],t['T'],t['third'])
    engine.logic=logic
    calls=['BattleLogic.C1','initPlayers(position,source_inferred_T,observed_third)']
    # Observed consumed maximum, not an emulated getNowBoss/Clock or Guild UI limit.
    engine._call(0x9D91D8,logic,t['max_native_turns']);calls.append('setMaxTurn(observed_consumed80)')
    engine._call(0x9D6F98,logic,record['pointer'],record['pointer']+0x68);calls.append('initPlayerInfos(original_parsed_BP)')
    rand=record['pointer']+0xD0
    engine._call(0x9D7010,logic,rand);calls.append('setCardBattleRandInfo(original_parsed_Rand)')
    require(engine._special_snapshot(logic+0x128)=={'dialog_id':0,'extra_cards':[],'victory_conditions':[]},
            'Guild_ctor_empty_SpecialInfo_mismatch_no_ordinary_setter')
    full=[]
    for i,side in enumerate(SIDES):
        player=o.read64(logic+i*8);deck=engine._pointer_deque(player+8)
        require(len(deck)==len(record['cards'][side]),'full_primary_count_mismatch')
        for slot,(card,instance)in enumerate(zip(record['cards'][side],deck)):
            actual=engine.full_battle_card_snapshot(instance,source_card=card,use_runtime_stats=False);gate.check()
            full.append({'side':side,'Replay_slot':slot,'original_readback':actual})
        wanted=record['payload']['playerinfo'+side];strategy=engine.strategy_snapshot(player);gate.check()
        require(strategy['id']==wanted['strategy']['id'] and strategy['level']==wanted['strategy']['level'] and
                strategy['round_gate']==wanted['strategystartturn'],'original_BP_strategy_binding_mismatch')
        require(engine._call(0xA0B8AC,player)==wanted['hp'],'original_BP_wall_binding_mismatch')
        require(list(o.uc.mem_read(player+0x158,3))==[1,1,0],'original_Player_ctor_controls_not_expected')
    engine.primary_boss=engine._pointer_deque(o.read64(logic+8)+8)[t['position']]
    require(o.read32(engine.primary_boss+0x48)==586 and o.read32(engine.primary_boss+0x84,signed=True)==t['third'] and
            o.read32(engine.primary_boss+0x88,signed=True)==t['third'],'original_Guild_primary_boss_birth_override_mismatch')
    # The source/UI setting is an external initialized control, not RPC data.
    initial_control=apply_control_input(engine,gate,journal,'initial_manual_UI_setting')
    engine._call(0x9D71D8,logic);engine.started=True;calls.append('start(original_both_startExtraCard)')
    journal.save('original_Guild_initializer_readbacks_before_oracle',{'call_order':calls,'Cards':full,
        'initial_control':initial_control,'source_inferred_tuple':t});gate.check()
    require(o.read32(logic+0x2c,signed=True)==t['T'] and o.read32(logic+0x30,signed=True)==t['third'] and
            o.read32(logic+0x34,signed=True)==0 and o.read32(logic+0x38)==80,'Guild_tuple_readback_mismatch')
    return {'call_order':calls,'all11_full_player_normal_false_birth_readback':True,
        'original_Replay_parser_all_explicit_fields_readback':True,'original_eight_short_zero_time_readback':time8,'initial_control':initial_control,
        'source_inferred_T_not_original_response':True}
