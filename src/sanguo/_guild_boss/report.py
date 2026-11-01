"""Project saved settled metrics; no new damage formula and no certified gross."""
import csv
import gzip
import io as stringio
import json
from copy import deepcopy
from .runtime import save_new,ref
from .scoring import eligibility,project as project_conditional_scores,rotation_request


def rotation_metadata(request):
    if not rotation_request(request):return None
    route,producer,mode={('GuildBossLevelInfo',1100):('guild_boss_start','guild_boss_response',8),
        ('SpecialBossLevelInfo',1015):('boss_start','special_boss_response',7)}[(request['resource'],request['config_id'])]
    if (request.get('initialization_route')!=route or request.get('response_producer')!=producer or
        request.get('boss_initialization',{}).get('producer')!=producer or
        type(request.get('mode_context',{}).get('value'))is not int or request['mode_context']['value']!=mode):
        raise ValueError('BossRotation_report_route_producer_mode_mismatch')
    return {'resource':request['resource'],'config_id':request['config_id'],
        'initialization_route':route,'response_producer':producer,'mode':mode,
        'mode_context':deepcopy(request['mode_context']),
        'rotation_score_policy':request['rotation_score_policy'],
        'bonus_rule_verified':False,'bonus_rule':'Unknown_not_applied'}


def shared_hp_metadata(request):
    """Explicit parameter metadata only; no native or damage calculation."""
    if request.get('kind')!='conditional_Guild_native_request_draft' or request.get('schema_version')!=2:
        return None
    fields=request['boss_initialization']['response_fields']
    return {'requested_T_signed32':fields['0x27c'],'fixed_birth_HP_third':fields['0x280'],
        'literal_HP_profile_range_inclusive':[0,fields['0x280']],
        'attribution':request['attribution']['shared_current_hp'],
        'zero_natural_terminal_behavior':'Unknown','server_legality':None,
        'server_score_formula':None,'setup_clamp_is_damage':False}


def project_curve(metrics,state):
    primary=[name for name,row in state['registry'].items()if row['role']=='primary']
    if len(primary)!=1:raise ValueError('one_original_primary_instance_required')
    snapshots={row['UI_round']:row for row in state['curve']}
    known_returns={}
    for pair in metrics['API_pairs']:
        if pair['api']=='receiveDamage'and pair['target_role']=='primary'and pair['native_return_signed32']is not None:
            ui=pair['UI_round'];known_returns[ui]=known_returns.get(ui,0)+max(0,pair['native_return_signed32'])
    cumulative=0;rows=[]
    for row in metrics['UI_curve_candidates']:
        ui=row['UI_round'];cumulative+=known_returns.get(ui,0)
        observed=snapshots.get(ui)
        card=next((c for c in observed['cards']if c and c['instance']==primary[0]),None)if observed else None
        hp=card.get('hp')if card and not card.get('allocation_freed')else None
        rows.append({'UI_round':ui,'original_primary_instance':primary[0],
            'known_settled_candidate_increment':row['settled_available_loss_candidates_by_role'].get('primary',0),
            'known_settled_candidate_cumulative':row['candidate_cumulative_by_role'].get('primary',0),
            'known_positive_native_return_lower_bound_cumulative':cumulative,
            'last_recorded_primary_HP_in_UI_round':hp,
            'observed_primary_base_API_candidates_complete':None if 'primary'not in metrics['by_role']else not metrics['by_role']['primary']['incomplete_candidate_instances'],
            'certified_gross':None,'server_score':None})
    return rows


def experimental_primary_hp_summary(out,result):
    record=result.get('experimental_primary_hp')
    if record is None:return None
    from .primary_hp_native import validate_profile
    validate_profile(record['profile'])
    path=out/'native/primary-hp-measure.public.json'
    if ref(path)!=record['measurement']:raise ValueError('experimental_primary_HP_measure_changed')
    measured=json.loads(path.read_bytes())
    amount=measured['certified_selected_primary_available_HP_damage']
    if amount is not None and(type(amount)is not int or amount<0):raise ValueError('experimental_primary_HP_exact_nonnegative_int_or_Unknown')
    return {'profile':record['profile'],'measurement_file':record['measurement'],'status':measured['status'],
        'certified_selected_primary_available_HP_damage':amount,'scope':measured['scope'],
        'whole_sidecar_CP_equal':record['whole_sidecar_CP_equal'],'old_metrics_None_unchanged':True,
        'server_gross':None,'server_score_formula':None}


def publish(out,request):
    rotation=rotation_metadata(request)
    result=json.loads((out/'native/result.public.json').read_bytes())
    metrics=json.loads((out/'native/metrics.public.json').read_bytes())
    with gzip.open(out/'native/main.raw.json.gz','rb')as f:main=json.load(f)
    curve=project_curve(metrics,main['readonly_observer'])
    score_projection=project_conditional_scores(metrics,request['scoring_assumption'],eligibility(request,main),request=request)
    save_new(out/'conditional-score.json',score_projection)
    save_new(out/'curve.json',{'kind':'original_primary_known_candidate_curve_not_certified_gross','rows':curve,
        'limits':['Known candidate subtotal is not certified gross; incomplete contributions remain Unknown.',
            'HP is the last saved snapshot in that UI round, not independently verified round-end state.',
            'Setup clamp/terminal copy are not damage; use original raw events for exact event timing.']})
    stream=stringio.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(curve[0])if curve else ['UI_round']);writer.writeheader();writer.writerows(curve)
    with(out/'curve.csv').open('x',encoding='utf-8',newline='')as f:f.write(stream.getvalue())
    assumptions={'kind':'Guild1101_explicit_scenario_assumptions','control_profile':request['control_profile'],
        'attribution':request.get('attribution'),'scoring_hypotheses':request['scoring_assumption'],
        'constraints':request.get('constraints'),'server_legality':None,'server_score_formula':None,
        'bonus_eligibility_count_aggregation_rounding':None,
        'recorded_profile_is_posthoc_training':request['kind']=='recorded_Guild1101_calibration_request_draft'}
    assumptions['conditional_score_projection_assumptions']=score_projection['assumptions']
    assumptions['eligible_starting_card_count_assumption']=score_projection['eligibility']
    if rotation is not None:
        assumptions.update(rotation)
        assumptions['kind']='BossRotation_explicit_scenario_assumptions'
    shared=shared_hp_metadata(request)
    if shared is not None:assumptions['shared_current_hp']=shared
    save_new(out/'assumptions.json',assumptions)
    summary={'status':'native_terminal_and_CP_complete','result':ref(out/'native/result.public.json'),
        'metrics':ref(out/'native/metrics.public.json'),'curve':ref(out/'curve.json'),
        'curve_csv':ref(out/'curve.csv'),'assumptions':ref(out/'assumptions.json'),
        'whole_CP_observed_semantics_equal':result['whole_checkpoint_replay_observed_semantics_equal'],
        'certified_primary_gross':metrics['original_primary_gross_available_HP_damage'],
        'certified_all_enemy_gross':metrics['all_enemy_gross_available_HP_damage'],
        'primary_known_quantities':metrics['by_role'].get('primary'),
        'interval_nets_not_damage':metrics['interval_nets_not_damage'],
        'conditional_score_hypotheses':metrics['conditional_score_hypotheses'],
        'server_score_formula':None,'338_all_lineups_tested':False,'no_new_live_game_actions':True}
    summary['conditional_score_projection']=score_projection
    summary['conditional_score_file']=ref(out/'conditional-score.json')
    if rotation is not None:
        summary.update(rotation)
        summary['kind']='BossRotation_native_terminal_summary'
        summary['certified_primary_gross']=None
        summary['certified_all_enemy_gross']=None
    if shared is not None:summary['shared_current_hp']=shared
    experimental=experimental_primary_hp_summary(out,result)
    if experimental is not None:summary['experimental_primary_hp']=experimental
    save_new(out/'summary.json',summary)
    return summary
