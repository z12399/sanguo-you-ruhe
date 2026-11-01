"""Pure conditional score projections. Finite hypothesis envelope, NOT server bounds.

No native imports, files, fitting, RNG or mutation. Certified gross stays separate.
Every number says which known quantity is being hypothetically used as score base.
"""
from copy import deepcopy
from fractions import Fraction
from .targets import target_tuple
from hashlib import sha256
import json
import math
import re
import struct

BASE={'receiveDamage','wallDamage'}
ROLES={'primary':{'primary'},'all_enemy_cards':{'primary','add','enemy_spawn'},
       'all_enemy_including_wall':{'primary','add','enemy_spawn','enemy_wall'}}
TRAINING_INPUT_SHA='e617f9b9de3136ff8ec0bf4a89f2efc64b153a50e5d7bf1cefb08cd84cb45f10'
TRAINING_METRICS_SHA='1deea63ca03883973dd3554380322fdd7bbb93daa3e1347562cdfe0b6ecfa6a4'
TRAINING_SOURCE_SHA='0b3c3e11d9822d7bc4ecbe17c035269de44084baab23552616cfea8b604a0750'
SOURCE_REFS={'reported_100':'evidence/live-guild-boss-score-rule-client-reported-20261101.json',
             'client_bonus_helper':'models/guild-boss1101-score-producer-0433-v1.json',
             'reported_training_2116':'evidence/guild-boss-live-training-result-20261101.json'}
ROTATION_REQUEST='conditional_BossRotation_native_request_v1'
ROTATION_POLICY='unbonused_100_only_rule_unverified'

def rotation_request(request):
    """Validate the isolated unbonused policy; never infer another boss's bonus."""
    if type(request)is not dict or request.get('kind')!=ROTATION_REQUEST:return False
    need(request.get('rotation_score_policy')==ROTATION_POLICY,'explicit_rotation_unbonused_score_policy')
    target_tuple(request.get('resource'),request.get('config_id'),'supported_BossRotation_score_scope')
    return True

def need(ok,code):
    if not ok:raise ValueError(code)
def integer(x,name,low=0,high=None):
    need(type(x)is int and x>=low and(high is None or x<=high),'integer:'+name);return x
def signed(x,name):
    need(type(x)is int and -(1<<31)<=x<(1<<31),'signed32:'+name);return x
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]
def number(q):return q.numerator if q.denominator==1 else float(q)

def get_country(card_id,rune_id,template_countries,rune_records):
    """Selected Card.getCountry source rule, with missing source kept Unknown.

    Tables must be from the same frozen config. This helper does not load them.
    A positive Rune503 overrides with its first parameter; no template-only guess.
    """
    integer(card_id,'card_id',1);integer(rune_id,'rune_id')
    need(type(template_countries)is dict and type(rune_records)is dict,'explicit_country_source_tables')
    base=template_countries.get(card_id)
    if base is None:return None
    signed(base,'template_country')
    if rune_id==0:return base
    if rune_id not in rune_records:return None
    row=rune_records[rune_id];need(type(row)is dict and set(row)=={'prototype','params'},'typed_rune_source')
    integer(row['prototype'],'rune_prototype');need(type(row['params'])is list,'rune_params_list')
    for p in row['params']:signed(p,'rune_param')
    if row['prototype']==503:return row['params'][0]if row['params']else None
    return base

def native_cards(request):
    need(type(request)is dict,'request_object')
    if request.get('kind')=='recorded_Guild1101_calibration_request_draft':
        replay=request['recorded_inputs_exact']['bridge']['native_replay_json']
    else:
        need(request.get('kind')=='conditional_Guild_native_request_draft'or rotation_request(request),'supported_request_kind')
        replay=request['native_replay_json']
    cards=replay['playerinfodown']['card'];need(type(cards)is list and 1<=len(cards)<=128,'explicit_starting_roster')
    for card in cards:
        need(type(card)is dict,'Card14_object')
        for k in ['id','level','stars','rune','inscription','skin']:integer(card[k],'Card14.'+k,1 if k=='id'else 0)
    return cards

def eligibility(request,main=None):
    """Starting-roster country hypothesis; unknown caller/counting time stays explicit.

    Birth country metadata is copied from original Card.getCountry by BattleCard
    construction, including Rune503. No card-name/UID mapping or template fallback.
    Missing/mismatching evidence gives the explicit scenario range k=0..N.
    """
    cards=native_cards(request);n=len(cards)
    if rotation_request(request):
        return {'starting_card_count':n,'eligible_country_ids':[],'eligible_labels_reported':[],
            'k_range':[0,0],'country_values':None,'evidence_kind':'BossRotation_explicit_unbonused_policy',
            'Unknown_reason':'BossRotation_bonus_rule_Unknown_not_applied',
            'counting_point_assumption':'all_starting_roster_Card_occurrences_including_reserves_no_summons',
            'actual_helper_BPI_and_server_counting_point':None,'counts_are_not_deployment_or_survival_counts':True,
            'rule_classification':'BossRotation_bonus_rule_Unknown; explicitly no bonus applied',
            'rotation_score_policy':ROTATION_POLICY,'bonus_rule_verified':False}
    values=None;reason='initial_effective_country_evidence_unavailable'
    if type(main)is dict and type(main.get('full_views'))is list and main['full_views']:
        view=main['full_views'][0];state=view.get('state',{});meta=view.get('metadata',{})
        down=state.get('players',{}).get('down',{}).get('zones',{});deck=down.get('deck')
        if (view.get('microstep')==0 and type(deck)is list and len(deck)==n
                and all(down.get(z)==[]for z in ['hand','field','grave'])):
            found=[];valid=True
            for alias,source in zip(deck,cards):
                row=state.get('cards',{}).get(alias,{});m=meta.get(alias,{})
                if not(type(row.get('state'))is int and row['state']==0
                       and all(type(row.get(k))is int and row[k]==source[k]for k in ['level','stars'])
                       and type(row.get('card_id'))is int and row['card_id']==source['id']):valid=False;break
                slots=m.get('typed_equipment_slots',{})
                if not all(type(slots.get(k))is int and slots[k]==source[k]for k in ['inscription','rune','skin']):valid=False;break
                country=m.get('runtime_current_country_raw')
                if country is None:valid=False;break
                signed(country,'initial_effective_country');found.append(country)
            if valid:values=found;reason=None
            else:reason='initial_deck_identity_equipment_or_country_evidence_incomplete'
    if values is None:krange=[0,n];kind='explicit_scenario_assumption_eligible_count_range'
    else:
        k=sum(c in (1,3)for c in values);krange=[k,k];kind='observed_initial_getCountry_copy_under_starting_BPI_assumption'
    return {'starting_card_count':n,'eligible_country_ids':[1,3],'eligible_labels_reported':['蜀國','群雄'],
        'k_range':krange,'country_values':values,'evidence_kind':kind,'Unknown_reason':reason,
        'counting_point_assumption':'all_starting_roster_Card_occurrences_including_reserves_no_summons',
        'actual_helper_BPI_and_server_counting_point':None,'counts_are_not_deployment_or_survival_counts':True,
        'rule_classification':'Reported_UI_and_XML_country_list; original_client_helper_source; server_unverified'}

def validate_eligibility(context):
    need(type(context)is dict and {'starting_card_count','k_range','counting_point_assumption','evidence_kind'}<=set(context),'eligibility_object')
    n=integer(context['starting_card_count'],'starting_card_count',1,128)
    k=context['k_range'];need(type(k)is list and len(k)==2,'explicit_k_range')
    lo=integer(k[0],'k_min',0,n);hi=integer(k[1],'k_max',lo,n)
    need(context.get('counting_point_assumption')=='all_starting_roster_Card_occurrences_including_reserves_no_summons','explicit_starting_count_point')
    need(type(context.get('evidence_kind'))is str and context['evidence_kind'],'explicit_k_provenance')
    return lo,hi

def training_comparison(request,metrics):
    """2116 belongs ONLY to the exact saved recorded inputs AND metrics.

    Never compare the new two-card roster or a different observed projection to
    that old score. The residual is diagnostic, never a fitted multiplier/oracle.
    """
    same=(type(request)is dict and request.get('kind')=='recorded_Guild1101_calibration_request_draft'
          and request.get('source_ref',{}).get('sha256')==TRAINING_SOURCE_SHA
          and sha256(canonical(request.get('recorded_inputs_exact'))).hexdigest()==TRAINING_INPUT_SHA
          and request.get('recorded_inputs_sha256')==TRAINING_INPUT_SHA
          and sha256(canonical(metrics)).hexdigest()==TRAINING_METRICS_SHA)
    return {'enabled':same,'observed_points':2116 if same else None,
        'basis':'exact_recorded_training_inputs_and_metrics_only'if same else'not_exact_recorded_training_inputs_and_metrics',
        'same_country_assumption_as_this_projection':True if same else None,
        'source':SOURCE_REFS['reported_training_2116']if same else None,
        'not_calibrated_not_a_success_oracle':True,'multiplier_fitted':False}

def validate_hypotheses(hypotheses):
    need(type(hypotheses)is list and 1<=len(hypotheses)<=12,'explicit_hypothesis_family')
    names=set()
    for h in hypotheses:
        need(type(h)is dict and set(h)=={'label','damage_per_point','rounding','targets','amount_basis','bonus_multiplier'},'typed_score_hypothesis')
        need(type(h['label'])is str and re.fullmatch('[a-z0-9-]{1,60}',h['label'])and h['label']not in names,'unique_hypothesis_label');names.add(h['label'])
        integer(h['damage_per_point'],'damage_per_point',100,100)
        need(h['targets']in ROLES,'target_scope')
        need(h['rounding']in {'floor_total','floor_each_call','rational_only'},'rounding')
        need(h['amount_basis']in {'gross_hp_debits','positive_native_returns','nonnegative_requests'},'amount_basis')
        need(type(h['bonus_multiplier'])in (int,float)and math.isfinite(h['bonus_multiplier'])and h['bonus_multiplier']>0,'finite_explicit_bonus_multiplier')

def quantities(metrics,scope):
    need(type(metrics)is dict and type(metrics.get('API_pairs'))is list and type(metrics.get('by_role'))is dict,'complete_metrics_schema')
    roles=ROLES[scope];selected=[];seen=set()
    for p in metrics['API_pairs']:
        need(type(p)is dict and {'api_entry_id','api','target_role'}<=set(p),'API_pair_object');integer(p['api_entry_id'],'API_entry_id',1)
        need(p['api_entry_id']not in seen,'unique_API_pair_id');seen.add(p['api_entry_id'])
        if p['api']not in BASE or p['target_role']not in roles:continue
        need({'request_signed32','native_return_signed32','direct_store_settled_available_HP_loss_candidate','api_return_id'}<=set(p),'selected_API_pair_fields_required')
        signed(p['request_signed32'],'request');r=p['native_return_signed32'];candidate=p['direct_store_settled_available_HP_loss_candidate']
        if r is not None:signed(r,'native_return')
        if candidate is not None:integer(candidate,'settled_candidate',0,(1<<31)-1)
        if p['api_return_id']is not None:integer(p['api_return_id'],'API_return_id',1)
        else:need(r is None and candidate is None,'known_effect_without_return_pair')
        selected.append(p)
    rows={}
    for basis,field in [('known_settled_candidate','direct_store_settled_available_HP_loss_candidate'),('known_positive_return_lower_bound','native_return_signed32'),('known_nonnegative_requests','request_signed32')]:
        terms=[];ids=[];unknown=[]
        for p in selected:
            value=p[field]
            if value is None:unknown.append(p['api_entry_id'])
            else:terms.append(max(0,value));ids.append(p['api_entry_id'])
        rows[basis]={'amount':sum(terms),'terms':terms,'known_entry_ids':ids,'unknown_entry_ids':unknown,
            'selected_base_calls':len(selected),'scope':scope,'roles':sorted(roles),
            'quantity_semantics':basis,'not_certified_gross':True,
            'projection_assumption':'this_known_subtotal_is_the_scoring_base; unknown contributions are not factual zero',
            'unmeasured_remainder_upper_bound':None,'no_observed_calls_is_not_server_zero':not selected}
    # Cross-check supplied role totals; do not silently accept stale/missing data.
    for role in roles:
        ps=[p for p in selected if p['target_role']==role]
        if not ps and role not in metrics['by_role']:continue
        need(role in metrics['by_role'],'missing_role_aggregate')
        row=metrics['by_role'][role]
        need(type(row)is dict,'role_aggregate_object')
        for key,basis in [('known_settled_candidate_subtotal','direct_store_settled_available_HP_loss_candidate'),('known_positive_native_return_lower_bound','native_return_signed32'),('nonnegative_requests','request_signed32')]:
            need(key in row,'required_role_quantity:'+key)
            integer(row[key],key)
            need(row[key]==sum(max(0,p[basis])for p in ps if p[basis]is not None),'aggregate_disagrees_with_base_pairs:'+key)
    return rows

def coefficient(k,model):
    integer(k,'eligible_count',0,128)
    if model=='none':return Fraction(1)
    if model=='decimal_additive_3pct':return Fraction(100+3*k,100)
    need(model=='client_F32_additions_3pct','coefficient_model')
    q=f32(f32(3)/f32(100));c=f32(1)
    for _ in range(k):c=f32(c+q)
    return Fraction.from_float(c)

def project_value(terms,amount,rate,rounding,stage):
    need(rounding in {'floor_total','floor_each_call','rational_only'},'projection_rounding')
    base=Fraction(amount,100)
    if rounding=='rational_only':return base*rate
    if stage=='before_floor':
        return Fraction((base*rate).__floor__())if rounding=='floor_total'else Fraction(sum((Fraction(x,100)*rate).__floor__()for x in terms))
    need(stage=='after_base_floor','bonus_stage')
    subtotal=base.__floor__()if rounding=='floor_total'else sum(Fraction(x,100).__floor__()for x in terms)
    return Fraction((subtotal*rate).__floor__())

def project(metrics,hypotheses,context,*,request=None):
    """Numeric comparison over a DECLARED finite family, not a score confidence interval."""
    if request is not None:need(type(request)is dict,'request_object')
    if request is not None and request.get('kind')=='conditional_Guild_native_request_draft':
        need(request.get('resource')=='GuildBossLevelInfo'and type(request.get('config_id'))is int and request['config_id']==1101,'today1101_bonus_rule_scope_only')
    is_rotation=rotation_request(request)
    validate_hypotheses(hypotheses);lo,hi=validate_eligibility(context)
    if is_rotation:
        need(all(h['bonus_multiplier']==1 for h in hypotheses),'BossRotation_multiplier_must_be_one')
        need([lo,hi]==[0,0]and context.get('eligible_country_ids')==[]and
             context.get('evidence_kind')=='BossRotation_explicit_unbonused_policy'and
             context.get('rotation_score_policy')==ROTATION_POLICY,'BossRotation_no_country_eligibility_only')
    if request is not None:need(len(native_cards(request))==context['starting_card_count'],'eligibility_count_matches_exact_starting_roster')
    pools={s:quantities(metrics,s)for s in ROLES};comparison=training_comparison(request,metrics)if request is not None else {'enabled':False,'observed_points':None,'basis':'no_training_request','not_calibrated_not_a_success_oracle':True}
    if is_rotation:
        comparison={'enabled':False,'observed_points':None,'basis':'BossRotation_has_no_training_calibration',
            'source':None,'not_calibrated_not_a_success_oracle':True,'multiplier_fitted':False}
    rows=[];scope_values={s:[]for s in ROLES}
    for h in hypotheses:
        bases=['known_settled_candidate','known_positive_return_lower_bound']if h['amount_basis']=='gross_hp_debits'else['known_positive_return_lower_bound']if h['amount_basis']=='positive_native_returns'else['known_nonnegative_requests']
        rounding_modes=['rational_only']if h['rounding']=='rational_only'else['floor_total','floor_each_call']
        for basis in bases:
            q=pools[h['targets']][basis]
            profiles=[('none',[0])]
            if not is_rotation and Fraction(str(h['bonus_multiplier']))==1:profiles += [('decimal_additive_3pct',range(lo,hi+1)),('client_F32_additions_3pct',range(lo,hi+1))]
            for rounding in rounding_modes:
                for model,ks in profiles:
                    for stage in (['before_floor']if rounding=='rational_only'or model=='none'else['before_floor','after_base_floor']):
                        values=[];exact_values=[]
                        for k in ks:
                            coef=Fraction(str(h['bonus_multiplier']))*coefficient(k,model)
                            val=project_value(q['terms'],q['amount'],coef,rounding,stage);scope_values[h['targets']].append(val)
                            exact_values.append(val)
                            value={'k':None if model=='none'else k,'coefficient':{'numerator':coef.numerator,'denominator':coef.denominator},
                                   'conditional_points':number(val),'conditional_points_exact':{'numerator':val.numerator,'denominator':val.denominator}}
                            if comparison['enabled']:value['training_residual_estimate_minus_2116']=number(val-2116)
                            values.append(value)
                        rows.append({'source_hypothesis':deepcopy(h),'quantity':deepcopy(q),'projection_rounding':rounding,
                            'rounding_is_explicit_alternative_to_original':rounding!=h['rounding'],'bonus_model':model,'bonus_application_stage':stage,
                            'counting_point_assumption':context['counting_point_assumption'],'eligible_k_range':[lo,hi],
                            'eligible_count_not_used_in_no_bonus_model':model=='none',
                            'existing_nonunit_multiplier_not_stacked_with_another_3pct_model':h['bonus_multiplier']!=1,
                            'projection_interval':[number(min(exact_values)),number(max(exact_values))],'per_k':values,
                            'gross_basis_substitution_is_hypothesis_only':h['amount_basis']=='gross_hp_debits',
                            'client_F32_coefficient_application_by_caller_is_unverified':model=='client_F32_additions_3pct'})
    envelopes={scope:([number(min(v)),number(max(v))]if v else None)for scope,v in scope_values.items()}
    answer={'kind':'Guild1101_conditional_score_projection_envelope','status':'uncalibrated_explicit_hypothesis_family',
        'primary_comparison_interval':envelopes['primary'],'projection_envelope_by_scope':envelopes,'hypothesis_projections':rows,
        'eligibility':deepcopy(context),'training_comparison':comparison,'reported_rule_sources':deepcopy(SOURCE_REFS),
        'certified_primary_gross':None,'server_score_formula':None,'server_verified':False,
        'assumptions':['Every finite range is the projection envelope of this declared hypothesis family, NOT a server guarantee or statistical confidence interval.',
            'Known candidates / positive return lower bounds / requests are distinct bases; using any as the score base is an explicit counterfactual assumption.',
            'Unknown contributions have no finite upper bound here; the numeric range projects known subtotals only and does not set missing evidence to zero.',
            'Primary, all enemy cards and enemy-wall-inclusive alternatives remain separate; outer divine calls, setup clamps and interval nets never enter a base subtotal.',
            '100 damage per point and Shu/Qun 3% are Reported UI/client-source rules; true server target scope, rounding, bonus caller and counting time remain unverified.',
            'F32 coefficient follows the saved client helper; applying it to this subtotal/rounding stage is still a declared hypothesis, not a validated caller.',
            'No residual is shown against2116 unless both exact recorded inputs and original recorded metrics match; no multiplier is inferred from that score.']}
    if is_rotation:
        source_refs=request.get('source_refs')
        enemy_index=source_refs.get('enemy_index')if type(source_refs)is dict else None
        target_configuration=enemy_index.get('file')if type(enemy_index)is dict else None
        if type(target_configuration)is not str or not target_configuration.strip():target_configuration=None
        answer.update(kind='BossRotation_conditional_score_projection_envelope',
            hypothesis_namespace='BossRotation',rotation_score_policy=ROTATION_POLICY,
            reported_rule_sources=None,
            hypothesis_sources={'unbonused_100_hypothesis':'Explicit BossRotation input hypothesis; rule and server formula Unknown.',
                'target_configuration':target_configuration, 'target_configuration_status':'declared_request_source'if target_configuration is not None else'Unknown', 'target_configuration_Unknown_reason':None if target_configuration is not None else'Exact request.source_refs.enemy_index.file was not declared; no implicit legacy configuration source is assumed.'},
            assumptions=[
                'BossRotation finite ranges project only the explicit hypothesis family; they are not server bounds or confidence intervals.',
                'Known candidates, positive returns and requests remain distinct bases; unknown remainders are not factual zero.',
                'Primary, all enemy cards and enemy-wall-inclusive alternatives stay separate; setup clamps, outer divine calls and interval nets are excluded.',
                '100 damage per point is an explicit unbonused BossRotation hypothesis; target scope, rounding and server score rules remain Unknown.',
                'No country, sex or special-card bonus is applied; eligible countries are empty and k is fixed to0.',
                'No training calibration, residual or fitted multiplier is used for these rotations.'])
        for row in rows:row['source_hypothesis_namespace']='BossRotation'
    return answer
