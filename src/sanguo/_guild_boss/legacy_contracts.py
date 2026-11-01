"""One saved GuildBoss case; pure source contract, never constructs a VM."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

from .context import ROOT
HERE=ROOT/'outputs'
SIDES = ('down', 'up')
INPUT_SOURCE = {'kind': 'anonymized_live_replay', 'identifiers_anonymized': True,
    'description': 'Saved deidentified GuildBoss initial Replay plus one source-inferred T; posthoc reconstruction, not original response authentication'}
REPLAY_SOURCE = {'decoder_sha256': '87f9536682f7042e732d11df90e2c85de5ee5c8f1a2edff8cecfef3b41154af2',
    'frozen_library_sha256': '31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a',
    'evidence_sha256':'4bf0687693de81ce8a914d94e32308e7103e3bdc73180a789e47c37a1e942fef',
    'metadata_evidence_sha256':'26a7b880ab112e97cebcd1217aac39a6ed0606fe5abf9c5c57467b75abfa7927',
    'datetime_evidence_sha256':'3e0ae7d26cdaefc0a5a5cc9b1ab601e741d131c9c46988eb016dd0ef42dd2cb8'}
BATTLE_SOURCE={'library_sha256':REPLAY_SOURCE['frozen_library_sha256'],
    'structure_evidence_sha256':'c98ebe3bb51f3a51885240740eaa682469fd1baca714c14954412824fdf6d28d',
    'position_evidence_sha256':'5e68f73dc597af5ba8418c8d428c8a9e6eedfd739f4934894528993719f7d272',
    'decoder_revision':3,'decoder_sha256':'03d4d20845f6200f3739810f21732f67d8449882e381ef0e0f28fff84858b313',
    'Guild_source_sha256':'91e7d1ee54836415a5da6631162619e0644411d6d768aa6bcfe06bc3eddd7ea7',
    'Guild_reader_sha256':'38ce2232cfb3db3ffb1df24879d0c5a5676f728c5830087c1f93fe4117d18b58'}
CARD_KEYS = {'uid','attack','hp','id','level','exp','stars','bless','inscription','rune','skin','evolve','lucky','locked'}
STATE_KEYS = {'turn_internal','phase','next_phase','max_native_turns','current_side','battle_end','player_down_win',
              'condition_success','time_over','player_died','extra_card_started','random','players','cards'}


def require(ok, code):
    if not ok: raise ValueError(code)


def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')


def native_preflight(replay):
    # These are the actual frozen API helpers; no reimplementation or fake API.
    from sanguo.native_replay import replay_json_from_snapshot, _source, validate_replay_json
    source = _source(INPUT_SOURCE)
    result = replay_json_from_snapshot(replay,name_aliases={'down':'anonymous-down','up':'anonymous-up'},input_source=source)
    require(validate_replay_json(result['native_replay_json'],result['excluded_fields'])==result['native_replay_json'],
            'original_Replay_API_validation_changed_input')
    groups = [[r['card']['uid'] for side in SIDES for r in replay['state']['players'][side]['cards']],
              [replay['state']['players'][side]['strategy']['uid'] for side in SIDES]]
    groups += [[replay['state']['players'][side]['fields'][offset] for side in SIDES] for offset in ('0x18','0x2c')]
    for group in groups:
        require(all(type(v)is int and v>=0 for v in group),'anonymous_ID_integer_domain')
        nonzero = {v for v in group if v}
        require(nonzero==set(range(1,len(nonzero)+1)),'source_namespace_not_compact_ordinals_with_zero_preserved')
    return result


def skill_metadata(overlay):
    """Instance labels excluded: structural order/null slots are compared in full."""
    out = {}
    for alias,row in overlay.items():
        skills=[]
        require(type(row['skill_vector_slot_count'])is int and len(row['ordered_skills'])==row['skill_vector_slot_count'],
                'complete_ordered_skill_slot_count_required')
        for ordinal,skill in enumerate(row['ordered_skills']):
            if skill is None: skills.append(None);continue
            require(skill['ordinal']==ordinal,'ordered_skill_ordinal_mismatch')
            skills.append({key:skill[key] for key in ('ordinal','skill_id','prototype','priority')})
        out[alias]={'card_id':row['card_id'],'position':row['position'],
            'runtime_current_country_raw':row['runtime_current_country_raw'],
            'typed_equipment_slots':deepcopy(row['typed_equipment_slots']),
            'skill_vector_slot_count':row['skill_vector_slot_count'],'ordered_skills':skills}
    return out


def compose(capture,waits,adoption):
    require(capture.get('kind')=='Guild_source_training_joint_observation_outer002' and capture.get('status')=='observations_completed','completed_safe_capture_required')
    require(capture['views']['replay']['status']=='completed' and capture['views']['battle']['status']=='completed',
            'both_saved_views_completed_required')
    require(capture['joint_fence']['status']=='observed_stable' and capture['transport_closed']is True,'saved_joint_fence_required')
    replay = capture['views']['replay'];battle = capture['views']['battle'];state=battle['state'];guild=state['guild_context']
    require(all(replay['sources'].get(k)==v for k,v in REPLAY_SOURCE.items()),'frozen_Replay_decoder_or_library_mismatch')
    require(all(battle['source'].get(k)==v for k,v in BATTLE_SOURCE.items()) and
            battle['consistency'].get('observed_regions_stable')is True,'frozen_Battle_Guild_source_or_fence_mismatch')
    require(replay['scope']['names_read']is False and 'separate ordinal namespaces' in replay['scope']['uid_policy'],
            'source_anonymization_policy_required')
    require(guild.get('Guild_Client_1608_raw')is None and guild.get('Guild_Client_1608_opaque_alias')=='request-context-1',
            'unredacted_or_invented_request_selector_forbidden')
    require(capture['original_response_tuple']is None and guild['original_response_tuple']is None,
            'original_response_tuple_must_remain_null')
    require(adoption['kind']=='root_accepts_unique_case_T_source_inference_only' and adoption['accepted_inferred_T']==131274920,
            'root_case_source_inference_required')
    require(adoption['original_capture_response_tuple_retained_as_null']is True,'source_inference_not_RPC')
    context=guild['logic_observed_consumed_projection']
    require(guild['adjacent_Client_15f4_raw_not_Guild_parameter']==0,'manual_UI_aux_branch_outside_this_observed_case')
    require(guild['actual_mode_raw']==8 and context['boss_position_34']==0 and context['initial_boss_hp_30']==500000000
            and context['max_native_turns_38']==80 and context['boss_mode_42']is True,'saved_consumed_Guild_context_changed')
    require(context['tracked_boss_hp_current_2c']==adoption['accepted_inferred_T'],'observed_vs_source_inferred_T_changed')
    require(context['player_strategy_control_raw_158_3B']=={'down':[1,0,0],'up':[1,1,0]},'manual_initial_controls_changed')
    require((state['turn_internal'],state['phase'],state['next_phase'])==(5,2,3) and not state['battle_end'],
            'only_declared_saved_manual_pause_case_supported')
    require(replay['state']['random']['position']==0 and state['random']['position']==0 and
            replay['state']['random']['tape']==state['random']['tape'] and len(state['random']['tape'])==256,
            'actual_initial_tape_position0_required_no_fill_or_resume')
    require(replay['state']['special_info']=={'dialog_id':0,'extra_cards':[],'victory_conditions':[]},'nonempty_SpecialInfo_unsupported')
    require(replay['state']['strategy_command_turns']['values']==[],'source_commands_not_empty_no_fabrication')
    require(set(replay['state']['time']['native_fields'])=={'year','month','day','hour','minute','second','weekday','year_day'}
            and all(type(v)is int and v==0 for v in replay['state']['time']['native_fields'].values()),
            'eight_short_time_JSON_omissions_not_supported')
    bridge=native_preflight(replay)
    for side,count in [('down',6),('up',5)]:
        cards=replay['state']['players'][side]['cards']
        require(len(cards)==count and [c['slot']for c in cards]==list(range(count)),'ordered_primary_vector_changed')
        require(all(set(c['card'])==CARD_KEYS and c['unknown_u16_at_3a']==0 for c in cards),'all_Card14_and_3a_required')
    require(bridge['native_replay_json']['playerinfoup']['card'][0]['id']==586,'boss_position_must_select_586')
    require(set(state)-{'guild_context'}==STATE_KEYS,'saved_state_shape_changed')
    expected={k:deepcopy(state[k])for k in STATE_KEYS}
    # Safe base-wait extraction was made by root from the same fenced journal;
    # this author never reads that private journal or claims cross-view raw UID identity.
    rows=waits['rows'];require(type(rows)is list and len(rows)==11 and waits['all11_original_regions_repeat_equal']is True,'eleven_basewait_rows_required')
    by_alias={r['instance_alias']:r for r in rows};require(set(by_alias)==set(state['cards']),'basewait_alias_set_changed')
    for alias,row in by_alias.items():
        require(row['CardID']==state['cards'][alias]['card_id'] and row['current_remaining_wait']==state['cards'][alias]['remaining_wait'],
                'same_window_basewait_card_or_remaining_mismatch')
        require(row['same_window_exact_region_occurrences']>=3 and type(row['base_wait_at_0x90'])is int,'basewait_evidence_required')
    return {'kind':'one_case_saved_GuildBoss_original_initializer_inputs','role':'posthoc_training_reconstruction_not_forecast',
        'bridge':bridge,'expected_state':expected,'expected_metadata':skill_metadata(guild['ordered_skill_overlay']),
        'expected_base_wait':{a:r['base_wait_at_0x90']for a,r in by_alias.items()},
        'expected_boss_flags':deepcopy(context['card_boss_flags_20']),
        'controls':deepcopy(context['player_strategy_control_raw_158_3B']),
        'tuple_input':{'position':0,'T':adoption['accepted_inferred_T'],'third':500000000,'max_native_turns':80},
        'tuple_attribution':{'T':'root adopted source-unique case inference; not RPC read',
            'position_third_max_mode':'same-window consumed context, first5 preservation checked by source and readbacks'},
        'opaque_request_selector':None,'opaque_request_selector_alias':'request-context-1',
        'request_selector_is_BattleLogic_input':False,'mode_Client_field_is_BattleLogic_input':False,
        'excluded_or_unproved':{'wire_tail_3c':'not exposed/reconstructed; no raw64 equivalence claim',
            'time_weekday_year_day':'observed 0, JSON preserves 6 and ctor retains zeros',
            'UI_delays_actions_scheduler':'not emulated or claimed',
            'identity':'slot and value projection only; cross-view UID association not asserted',
            'server_legal':None,'server_points':None,'original_authenticated_response':None},
        'B_or_G_increment':0}


def first_difference(expected,actual,path='$'):
    if type(expected)is not type(actual):return {'path':path,'reason':'type','expected':expected,'actual':actual}
    if isinstance(expected,dict):
        if set(expected)!=set(actual):return {'path':path,'reason':'keys','expected_keys':sorted(expected),'actual_keys':sorted(actual)}
        for key in sorted(expected):
            delta=first_difference(expected[key],actual[key],path+'.'+str(key))
            if delta:return delta
    elif isinstance(expected,list):
        if len(expected)!=len(actual):return {'path':path,'reason':'length','expected':len(expected),'actual':len(actual)}
        for i,(x,y)in enumerate(zip(expected,actual)):
            delta=first_difference(x,y,f'{path}[{i}]')
            if delta:return delta
    elif expected!=actual:return {'path':path,'reason':'value','expected':expected,'actual':actual}
    return None


def manual_ui_pause(state):
    # Original CardBattleLayer::exec 7b1e40..98 predicate. No target turn/phase
    # in this stop predicate: expected (5,2,3) is checked only AFTER it stops.
    return state['next_phase']==3 and state['current_side']=='down'


def projected_control_bytes(before,event):
    require(type(before)is bytes and len(before)==0x1E0,'complete_existing_BattlePlayer_0x1e0_required')
    after=bytearray(before)
    if event=='initial_manual_UI_setting':
        require(list(before[0x158:0x15b])==[1,1,0],'native_ctor_controls_changed')
        after[0x159]=0
    elif event=='recorded_UI_Auto':
        require(list(before[0x158:0x15b])==[1,0,0],'Auto_event_requires_observed_manual_controls')
        after[0x158]=1;after[0x159]=1
    else:raise ValueError('unsupported_control_event')
    require([i for i,(a,b)in enumerate(zip(before,after))if a!=b]==[0x159], 'only_gate_byte_may_change')
    return bytes(after)


def recorded_auto_event(action,capture):
    from datetime import datetime
    require(action.get('kind')=='root_single_observed_UI_action' and action.get('action_kind')=='Auto' and
            action.get('status')=='action_returned_screenshot_saved' and action.get('normal_Start_taps')==0,
            'specific_recorded_Auto_input_required')
    require(datetime.fromisoformat(capture['finished_at_utc'])<datetime.fromisoformat(action['before_utc'])<=
            datetime.fromisoformat(action['action_returned_utc']),'recorded_Auto_must_follow_saved_initial_projection')
    return {k:action[k]for k in ('kind','action_kind','before_utc','action_returned_utc','normal_Start_taps')}
