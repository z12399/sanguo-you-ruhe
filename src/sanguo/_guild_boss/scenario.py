"""Pure conditional Guild composition draft. No native imports or execution."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct

CARD14 = {'uid','id','level','exp','stars','bless','inscription','rune','skin','evolve','lucky','attack','hp','locked'}
BP = {'playerid','level','icon','hp','strategystartturn','serverid','name','strategy'}
STRATEGY = {'uid','id','level','exp','locked'}
ATTRIBUTION_GROUPS = {'tuple','BP_down','BP_up','enemy_cards','rng','clock','max_turns','controls','scoring','constraints'}
KINDS = {'scenario_assumption','source_derived','user_provided'}


def need(ok, code):
    if not ok:raise ValueError(code)


def exact(value, keys, label):
    need(type(value) is dict and set(value) == set(keys), 'exact_keys_required:' + label)


def integer(value, label, low=-(1<<31), high=(1<<31)-1):
    need(type(value) is int and low <= value <= high, 'integer_domain:' + label)
    return value


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def pin(value, label):
    exact(value, {'file','bytes','sha256'}, label)
    need(type(value['file']) is str and value['file'] and not Path(value['file']).is_absolute() and
         not re.match(r'^[A-Za-z]:',value['file']) and '..' not in Path(value['file']).parts and
         not any('private' in x.lower() for x in Path(value['file']).parts), 'public_relative_pin:' + label)
    integer(value['bytes'], label + '.bytes', 0, (1<<63)-1)
    need(type(value['sha256']) is str and re.fullmatch('[0-9a-f]{64}', value['sha256']) is not None, 'SHA256_pin:' + label)


def card(value, label):
    exact(value, CARD14, label)
    for key in CARD14 - {'uid','locked','attack','hp'}:
        integer(value[key], label + '.' + key, 1 if key in {'id','level','stars'} else 0)
    integer(value['uid'], label + '.uid', 0, (1<<64)-1)
    integer(value['locked'], label + '.locked', 0, 65535)
    for key in ['attack','hp']:
        x=value[key]
        need(type(x) in (int,float) and math.isfinite(x), 'finite_card_stat:' + label + '.' + key)
        try:y=struct.unpack('<f',struct.pack('<f',x))[0]
        except (OverflowError,struct.error):raise ValueError('float32_card_stat:' + label + '.' + key)
        need(math.isfinite(y) and -(1<<31) <= y < (1<<31), 'supported_card_stat:' + label + '.' + key)


def bp(value, side):
    exact(value, BP, 'BP_' + side)
    need(value['name'] == 'anonymous-' + side, 'anonymous_BP_label_required:' + side)
    for key in BP - {'name','strategy'}:integer(value[key], 'BP_' + side + '.' + key)
    exact(value['strategy'], STRATEGY, 'strategy_' + side)
    for key,item in value['strategy'].items():
        integer(item, 'strategy_' + side + '.' + key, 0 if key in {'uid','locked'} else -(1<<31),
                (1<<64)-1 if key=='uid' else 65535 if key=='locked' else (1<<31)-1)


def compose(scenario, roster, enemy_index, costs, source_refs):
    """Resolve actual owned aliases; retain explicit hypothetical environment.

    Unknown live values are allowed as concrete scenario_assumption numbers.
    Missing executable values are never silently replaced with zero/defaults.
    This stage does not call or imitate native battle effects.
    """
    exact(scenario, {'schema_version','kind','scenario_id','resource','config_id','enemy_index_source',
                     'lineup','enemy_card14','down_bp','up_bp','response_fields','expected_primary_card_id',
                     'max_native_turns','random_tape','replay_time','weekday_year_day',
                     'excluded_fields','specialinfo','turnofstrategy','control','constraints',
                     'scoring','budgets','attribution'}, 'scenario')
    version=scenario['schema_version']
    need(type(version) is int and version in (1,2), 'conditional_schema_version1or2')
    need(scenario['kind']=='conditional_guild_offline_scenario', 'conditional_scenario_kind')
    need(type(scenario['scenario_id']) is str and re.fullmatch('[a-z0-9][a-z0-9-]{0,79}',scenario['scenario_id']) is not None, 'bounded_scenario_id')
    need(scenario['resource']=='GuildBossLevelInfo', 'GuildBoss_not_GuildInstance_namespace')
    integer(scenario['config_id'],'config_id',1101,1101)
    pin(scenario['enemy_index_source'],'enemy_index_source')
    need(scenario['enemy_index_source']==source_refs['enemy_index'],'exact_enemy_index_pin_required')
    need(type(roster) is dict and len(roster['cards'])==338, 'full_actual338_profile_required')
    inventory={r['instance']:r for r in roster['cards']}
    need(len(inventory)==338, 'unique_actual338_aliases')
    order=scenario['lineup']
    need(type(order) is list and 1<=len(order)<=338 and all(type(a) is str and a in inventory for a in order), 'owned_instance_lineup_required')
    need(len(set(order))==len(order), 'same_owned_instance_cannot_be_duplicated')
    own=[]
    for alias in order:
        value=inventory[alias]['observed_current_Card14'];card(value,alias)
        need(alias in costs and costs[alias]['card']==value, 'source_cost_full_Card14_join:' + alias)
        need(inventory[alias]['current_unnamed_u16_at_0x3a']['value']==0, 'nonzero_owned3a_not_representable:' + alias)
        own.append(deepcopy(value))
    selected=[r for r in enemy_index['scenarios'] if int(r['boss_info_raw']['id'])==scenario['config_id'] and r['namespace']=='GuildBossLevelInfo']
    need(len(selected)==1,'one_source_enemy_scenario')
    selected=selected[0]
    enemy=scenario['enemy_card14']
    need(type(enemy) is list and len(enemy)==len(selected['slots']), 'complete_enemy_vector_required')
    for i,(value,slot) in enumerate(zip(enemy,selected['slots'])):
        card(value,'enemy_slot'+str(i));d=slot['raw_descriptor']
        need((value['id'],value['level'],value['stars'])==(int(d['id']),int(d['level']),int(d['star'])), 'enemy_slot_identity_level_star_mismatch:' + str(i))
    for side in ['down','up']:bp(scenario[side+'_bp'],side)
    fields=scenario['response_fields'];exact(fields,{'0x14','0x27c','0x280'},'Guild_tuple')
    for k,v in fields.items():integer(v,'response.'+k)
    need(0<=fields['0x14']<len(enemy),'primary_position_selects_enemy_slot')
    need(fields['0x280']>0,'positive_boss_initial_HP_tuple')
    if version==1:
        need(fields=={'0x14':0,'0x27c':131274920,'0x280':500000000},'today1101_explicit_fixed_source_scenario_tuple')
    else:
        need(fields['0x14']==0 and fields['0x280']==500000000,'schema2_fixed_today1101_position_and_third')
        # This literal-current-HP bound follows resetAttribute: min(T,third).
        # It is not a server HP cap, and zero is never a missing-value default.
        integer(fields['0x27c'],'shared_current_hp',0,fields['0x280'])
    need(scenario['up_bp']['hp']==500000000,'today1101_explicit_enemy_wall500M')
    integer(scenario['expected_primary_card_id'],'expected_primary_card_id',1)
    need(enemy[fields['0x14']]['id']==scenario['expected_primary_card_id'],'expected_primary_identity_matches_selected_slot')
    integer(scenario['max_native_turns'],'max_native_turns',1,10000)
    tape=scenario['random_tape']
    need(type(tape) is list and 1<=len(tape)<=262144 and all(type(x) is int and 1<=x<=100 for x in tape),'explicit_battle_tape_1_to100_required')
    exact(scenario['replay_time'],{'year','month','day','hour','minute','second'},'time6')
    for k,v in scenario['replay_time'].items():integer(v,'time.'+k,-32768,32767)
    exact(scenario['weekday_year_day'],{'weekday','year_day'},'time_unrepresented2')
    need(all(type(v) is int and v==0 for v in scenario['weekday_year_day'].values()),'nonzero_weekday_yday_not_Replay_JSON_representable')
    excluded=scenario['excluded_fields'];exact(excluded,{'side_0x60','card_u16_0x3a','dialog_id','random_position'},'excluded')
    exact(excluded['side_0x60'],{'down','up'},'side60')
    exact(excluded['card_u16_0x3a'],{'down','up'},'card3a')
    need(all(type(v) is int and v==0 for v in excluded['side_0x60'].values()),'nonzero_BP60_not_representable')
    for side,cards in [('down',own),('up',enemy)]:
        values=excluded['card_u16_0x3a'][side]
        need(type(values) is list and len(values)==len(cards) and all(type(x) is int and x==0 for x in values),'explicit_all_zero3a_vector:' + side)
    need(type(excluded['dialog_id']) is int and excluded['dialog_id']==0,'nonzero_dialog_not_representable')
    need(type(excluded['random_position']) is int and excluded['random_position']==0,'nonzero_RNG_position_not_representable')
    need(scenario['specialinfo']=={'listextracard':[],'listvictoryconditon':[]},'Guild_ctor_empty_SpecialInfo_only')
    need(type(scenario['turnofstrategy']) is list and scenario['turnofstrategy']==[],'first_draft_Auto_empty_commands_only')
    need(scenario['control']=='Auto-from-original-ctor-start','explicit_Auto_from_start_required_no_old_manual_milestone')
    exact(scenario['constraints'],{'cost_cap','max_lineup_size'},'constraints')
    total=sum(costs[a]['cost'] for a in order)
    for k,v in scenario['constraints'].items():
        if v is not None:integer(v,'constraints.'+k,1,1000000)
    cap=scenario['constraints']['cost_cap'];size=scenario['constraints']['max_lineup_size']
    need(cap is None or total<=cap,'declared_cost_cap_exceeded')
    need(size is None or len(order)<=size,'declared_lineup_size_exceeded')
    scoring(scenario['scoring'])
    exact(scenario['budgets'],{'wall_seconds','microsteps','events','checkpoint_replays'},'budgets')
    integer(scenario['budgets']['wall_seconds'],'wall_seconds',1,3600)
    integer(scenario['budgets']['microsteps'],'microsteps',1,1000000)
    integer(scenario['budgets']['events'],'events',1,1000000)
    integer(scenario['budgets']['checkpoint_replays'],'checkpoint_replays',0,1)
    groups=ATTRIBUTION_GROUPS if version==1 else ATTRIBUTION_GROUPS|{'shared_current_hp'}
    exact(scenario['attribution'],groups,'attribution_groups')
    if version==2:
        exact(scenario['attribution']['shared_current_hp'],{'kind','note','source_refs'},'shared_current_hp_attribution')
        need(scenario['attribution']['shared_current_hp']['kind'] in {'user_provided','scenario_assumption'},
             'shared_current_hp_requires_user_or_explicit_assumption_not_authenticated_old_response')
    for group,row in scenario['attribution'].items():
        exact(row,{'kind','note','source_refs'},'attribution.'+group)
        need(row['kind'] in KINDS and type(row['note']) is str and row['note'].strip(),'attribution_kind_note:' + group)
        need(type(row['source_refs']) is list,'attribution_source_refs:' + group)
        for p in row['source_refs']:pin(p,'attribution.'+group)
        need(row['kind']!='source_derived' or len(row['source_refs'])>0,'derived_claim_needs_source_pin:' + group)
    payload={
        'playerinfodown':{**deepcopy(scenario['down_bp']),'card':own},
        'playerinfoup':{**deepcopy(scenario['up_bp']),'card':deepcopy(enemy)},
        'randinfo':{'vectorrandom':deepcopy(tape)},'specialinfo':deepcopy(scenario['specialinfo']),
        'time':deepcopy(scenario['replay_time']),'turnofstrategy':deepcopy(scenario['turnofstrategy']),
    }
    input_source={'kind':'synthetic','identifiers_anonymized':True,
                  'description':'Explicit conditional GuildBoss scenario; actual owned Card14 preserved; tuple/BP/enemy/RNG/clock are attributed scenario inputs, not authenticated server state.'}
    return {'kind':'conditional_Guild_native_request_draft','schema_version':version,
        'scenario_id':scenario['scenario_id'],'scenario_sha256':sha256(canonical(scenario)).hexdigest(),
        'resource':'GuildBossLevelInfo','config_id':scenario['config_id'],
        'mode_context':{'value':8,'direct_BattleLogic_argument':False,'basis':'fixed today1101 scenario label and saved Guild context, not an opaque request selector'},
        'source_refs':deepcopy(source_refs),'owned_instance_order':deepcopy(order),'cost':total,
        'native_replay_json':payload,'excluded_fields':deepcopy(excluded),'input_source':input_source,
        'boss_initialization':{'producer':'guild_boss_response','response_fields':deepcopy(fields),
            'expected_card_id':scenario['expected_primary_card_id'],'input_source':deepcopy(input_source)},
        'max_native_turns':scenario['max_native_turns'],'weekday_year_day':deepcopy(scenario['weekday_year_day']),
        'control':scenario['control'],'control_profile':'arbitrary_owned_Auto_from_start_hypothesis','budgets':deepcopy(scenario['budgets']),
        'attribution':deepcopy(scenario['attribution']),'scoring_assumption':deepcopy(scenario['scoring']),
        'constraints':deepcopy(scenario['constraints']),
        'enemy_source_descriptors_retained':deepcopy(selected),
        'native_initializer_contract':'Original C1 -> initPlayers(tuple) -> explicit setMaxTurn -> initPlayerInfos(parsed_BP) -> Rand -> original start; Auto ctor controls; no saved5/2/3 milestone or live callback.',
        'server_equivalence':None,'server_legality':None,'server_score_formula_verified':None,
        'new_native_runs':0,'runtime_backend_integrated':False,
        'limitations':['Conditional executable values are permitted without claiming observed server facts.',
                      'Native stage must call original validate_replay_json/parse_replay_json and verify all readbacks; this pure draft does not certify execution.',
                      'Guild limitTurn is not silently multiplied to obtain callback maxTurn; normal selector/clock boundary remains attributed.',
                      'No original guild-instance namespace, roster cultivation or equipment changes are introduced.']}


def scoring(hypotheses):
    need(type(hypotheses) is list and 1<=len(hypotheses)<=12,'explicit_score_hypotheses_required')
    labels=[]
    for h in hypotheses:
        exact(h,{'label','damage_per_point','rounding','targets','amount_basis','bonus_multiplier'},'score_hypothesis')
        need(type(h['label']) is str and re.fullmatch('[a-z0-9-]{1,60}',h['label']) is not None,'score_hypothesis_label')
        labels.append(h['label'])
        need(type(h['damage_per_point']) is int and h['damage_per_point']==100,'conditional_client_reported_100damage_per_point_only')
        need(h['rounding'] in {'rational_only','floor_total','floor_each_call'},'explicit_conditional_rounding')
        need(h['targets'] in {'primary','all_enemy_cards','all_enemy_including_wall'},'explicit_conditional_score_targets')
        need(h['amount_basis'] in {'gross_hp_debits','nonnegative_requests','positive_native_returns'},'explicit_conditional_amount_basis')
        need(type(h['bonus_multiplier']) in (int,float) and math.isfinite(h['bonus_multiplier']) and h['bonus_multiplier']>0,'explicit_finite_bonus_assumption')
    need(len(set(labels))==len(labels),'unique_score_hypothesis_labels')


def recorded_baseline(frozen, source_ref, hypotheses):
    """Preserve the recorded whole input; never map anonymous UID to owned UID."""
    pin(source_ref,'recorded_baseline_source');scoring(hypotheses)
    need(frozen['kind']=='one_case_saved_GuildBoss_original_initializer_inputs','exact_saved_Guild_baseline_kind')
    need(frozen['tuple_input']=={'position':0,'T':131274920,'third':500000000,'max_native_turns':80},'recorded_today1101_tuple')
    up=frozen['bridge']['native_replay_json']['playerinfoup']
    need([(c['id'],c['level'],c['stars'])for c in up['card']]==[(586,80,5)]+[(587,80,3)]*4,'recorded_today1101_enemy_vector')
    need(up['hp']==500000000,'recorded_enemy_wall500M')
    need((frozen['expected_state']['turn_internal'],frozen['expected_state']['phase'],frozen['expected_state']['next_phase'])==(5,2,3),'recorded_source_manual_milestone')
    return {'kind':'recorded_Guild1101_calibration_request_draft','schema_version':1,
        'source_ref':deepcopy(source_ref),'recorded_inputs_exact':deepcopy(frozen),
        'recorded_inputs_sha256':sha256(canonical(frozen)).hexdigest(),
        'control_profile':'recorded_manual5-2-3_then_recorded_Auto',
        'old_worker_reuse':'initialize_original_guild + first original manual predicate + compare_pause + recorded Auto input; full original projection first difference',
        'owned_instance_order':None,'cross_namespace_UID_mapping':None,
        'scoring_assumption':deepcopy(hypotheses),
        'first_comparable_deviation':None,'new_native_runs':0,'runtime_backend_integrated':False,
        'limits':['Only recorded calibration uses exact5/2/3; arbitrary owned lineups do not inherit this milestone.',
                  'No UI/login/network action; replay source inference is not authenticated server state.',
                  'Original request selector and original response tuple remain Unknown where retained source says null.']}
