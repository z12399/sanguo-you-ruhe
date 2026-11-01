"""Conservative native transaction projection; raw signed loss is NOT gross.

Supersedes metrics001 for the native runner. Early source draft deliberately
keeps certified gross null. Paired/store-settled/bounded candidates remain
available without turning immortality corrections or overkill into damage.
"""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction

BASE={'receiveDamage','wallDamage'}
SOURCE_STORES={'card_damage_subtract','card_damage_correction','wall_damage_subtract','wall_damage_correction'}


def bounded_net(before,after):
    if before is None or after is None:return None
    return max(0,max(before,0)-max(after,0))


def source_route(entry):
    direct=entry['caller_resolution']
    nearest=next((p['api']for p in reversed(entry.get('parent_API_stack',[]))if p['api']in {'receiveNormalDamage','receiveDivineDamage','receiveDamagePercent'}),None)
    if direct.get('prototype')==342 and direct.get('skill_id')is not None:return'C342_wall_transfer'
    if direct.get('prototype')==221 and direct.get('skill_id')is not None:return'C221_share'
    if nearest=='receiveNormalDamage':return'normal_API_chain'
    if nearest=='receiveDivineDamage'and direct.get('method')is not None:return'direct_divine_other_resolved_caller'
    return'Unknown'


def measure(state,hypotheses,*,observed_points=None,bonus_assumption=None):
    events=state['events'];entries={e['id']:e for e in events if e['kind']=='api_entry'}
    returns={e['entry_id']:e for e in events if e['kind']=='api_return'}
    stores=[e for e in events if e['kind']=='hp_store']
    registry=state['registry'];pairs=[];by_instance={};by_role={};buckets=defaultdict(lambda:defaultdict(int))
    def role(name):
        if name=='wall-up':return'enemy_wall'
        return registry.get(name,{}).get('role','not_an_enemy_target')
    for id,e in entries.items():
        if e['api']not in BASE|{'receiveDivineDamage'}:continue
        target=e['target_before']['instance'];r=returns.get(id);target_role=role(target)
        after=(r.get('target_after')or{}).get('hp')if r else None
        before=e['target_before'].get('hp')
        own=[s for s in stores if s['base_api_entry_id']==id and s['target_instance']==target and s['source_store_kind']in SOURCE_STORES]
        all_inside=[s for s in stores if s['target_instance']==target and id<s['id']<(r['id']if r else 1<<63)]
        conflict=[];candidate=None;candidate_raw=None
        if own and r:
            first,last=own[0],own[-1]
            conflict=[s['id']for s in all_inside if first['id']<=s['id']<=last['id']and s not in own]
            if not conflict:
                candidate_raw=first['hp_before']-last['hp_after']
                candidate=bounded_net(first['hp_before'],last['hp_after'])
        elif r and not all_inside and before==after:candidate=0;candidate_raw=0
        correction=[s for s in own if s['source_store_kind']in {'card_damage_correction','wall_damage_correction'}]
        value={'api_entry_id':id,'api_return_id':r['id']if r else None,'api':e['api'],
            'step':e['step'],'turn_internal':e['turn_internal'],'UI_round':e['UI_round'],
            'target_instance':target,'target_role':target_role,'request_signed32':e['request_signed32'],
            'native_return_signed32':r.get('native_return_signed32')if r else None,
            'entry_HP_signed':before,'return_HP_signed':after,
            'transaction_signed_HP_net_decrease':before-after if before is not None and after is not None else None,
            'bounded_transaction_net_debit_not_gross':bounded_net(before,after),
            'own_native_source_stores':deepcopy(own),'correction_stores':deepcopy(correction),
            'interleaved_other_writer_ids':conflict,'direct_store_settled_raw_loss_candidate':candidate_raw,
            'direct_store_settled_available_HP_loss_candidate':candidate,
            'caller_resolution':deepcopy(e['caller_resolution']),'parent_skill_stack':deepcopy(e['parent_skill_stack']),
            'parent_API_stack':deepcopy(e.get('parent_API_stack',[])),'source_route':source_route(e),
            'gross_certified':None,'note':'W0, signed net, bounded net and direct-store candidate are distinct; reentrant mixed writes remain Unknown.'}
        pairs.append(value)
        if e['api']not in BASE or target_role not in {'primary','add','enemy_spawn','enemy_wall'}:continue
        row=by_instance.setdefault(target,{'role':target_role,'base_calls':0,'unpaired_entry_ids':[],'nonnegative_requests':0,
            'positive_native_returns':0,'known_positive_native_return_lower_bound':0,'native_returns_signed':[],
            'native_return_unknown_entry_ids':[],'settled_available_candidate_sum':0,'known_settled_candidate_subtotal':0,
            'candidate_unknown_entry_ids':[],'gross_available_HP_damage':None,'gross_raw_signed_damage':None})
        row['base_calls']+=1;row['nonnegative_requests']+=max(0,e['request_signed32'])
        if r:
            v=r['native_return_signed32'];row['native_returns_signed'].append(v)
            if v is None:row['native_return_unknown_entry_ids'].append(id)
            else:row['known_positive_native_return_lower_bound']+=max(0,v)
        else:row['unpaired_entry_ids'].append(id)
        if candidate is None:row['candidate_unknown_entry_ids'].append(id)
        else:
            row['known_settled_candidate_subtotal']+=candidate
            if e['UI_round']is not None:buckets[e['UI_round']][target_role]+=candidate
    for name,row in by_instance.items():
        row['positive_native_returns']=None if row['unpaired_entry_ids']or row['native_return_unknown_entry_ids']else row['known_positive_native_return_lower_bound']
        row['settled_available_candidate_sum']=None if row['candidate_unknown_entry_ids']or row['unpaired_entry_ids']else row['known_settled_candidate_subtotal']
        aggregate=by_role.setdefault(row['role'],{'instances':[],'incomplete_return_instances':[],
            'incomplete_candidate_instances':[],'base_calls':0,'nonnegative_requests':0,
            'positive_native_returns':0,'known_positive_native_return_lower_bound':0,
            'settled_available_candidate_sum':0,'known_settled_candidate_subtotal':0,
            'gross_available_HP_damage':None,'gross_raw_signed_damage':None})
        aggregate['instances'].append(name)
        for key in ['base_calls','nonnegative_requests','known_positive_native_return_lower_bound','known_settled_candidate_subtotal']:aggregate[key]+=row[key]
        if row['positive_native_returns']is None:aggregate['incomplete_return_instances'].append(name)
        if row['settled_available_candidate_sum']is None:aggregate['incomplete_candidate_instances'].append(name)
    for row in by_role.values():
        row['positive_native_returns']=None if row['incomplete_return_instances']else row['known_positive_native_return_lower_bound']
        row['settled_available_candidate_sum']=None if row['incomplete_candidate_instances']else row['known_settled_candidate_subtotal']
    primary_routes={}
    for p in pairs:
        if p['api']!='receiveDamage'or p['target_role']!='primary':continue
        row=primary_routes.setdefault(p['source_route'],{'base_entry_ids':[],'gross_certified':None,'known_positive_native_return_lower_bound':0})
        row['base_entry_ids'].append(p['api_entry_id'])
        if p['native_return_signed32']is not None:row['known_positive_native_return_lower_bound']+=max(0,p['native_return_signed32'])
    interval=[]
    for name,r in registry.items():
        if r['role']not in {'primary','add','enemy_spawn'}:continue
        first,last=r.get('initial'),r.get('last')
        interval.append({'instance':name,'role':r['role'],'initial_HP_signed':first.get('hp')if first else None,
            'terminal_last_observed_HP_signed':last.get('hp')if last else None,
            'raw_interval_net_HP_decrease_not_damage':first['hp']-last['hp']if first and last and 'hp'in first and 'hp'in last else None,
            'bounded_interval_net_HP_loss_not_damage':bounded_net(first.get('hp')if first else None,last.get('hp')if last else None)})
    estimates=[]
    for h in hypotheses:
        roles={'primary':{'primary'},'all_enemy_cards':{'primary','add','enemy_spawn'},'all_enemy_including_wall':{'primary','add','enemy_spawn','enemy_wall'}}[h['targets']]
        selected=[p for p in pairs if p['api']in BASE and p['target_role']in roles]
        amount=None;reason=None
        if h['amount_basis']=='gross_hp_debits':reason='certified_gross_not_yet_closed; do not substitute signed net or raw subtract stores'
        elif any(p['api_return_id']is None for p in selected):reason='unpaired_base_API'
        elif h['amount_basis']=='nonnegative_requests':amount=sum(max(0,p['request_signed32'])for p in selected)
        elif all(p['native_return_signed32']is not None for p in selected):amount=sum(max(0,p['native_return_signed32'])for p in selected)
        else:reason='native_return_Unknown'
        estimate=None
        if amount is not None:
            rate=Fraction(str(h['bonus_multiplier']))/h['damage_per_point']
            if h['rounding']=='rational_only':
                q=amount*rate;estimate={'numerator':q.numerator,'denominator':q.denominator}
            elif h['rounding']=='floor_total':estimate=(amount*rate).__floor__()
            else:
                terms=[max(0,p['request_signed32'])if h['amount_basis']=='nonnegative_requests'else max(0,p['native_return_signed32'])for p in selected]
                estimate=sum((x*rate).__floor__()for x in terms)
        residual=estimate-observed_points if type(estimate)is int and type(observed_points)is int else None
        estimates.append({'hypothesis':deepcopy(h),'amount':amount,'conditional_points':estimate,'Unknown_reason':reason,
                          'observed_points_for_comparison_only':observed_points,'calibration_residual_estimate_minus_observed':residual,
                          'comparison_is_not_success_oracle':True,'server_verified':False})
    cumulative=defaultdict(int);curve=[]
    maxui=state['curve'][-1]['UI_round']if state.get('curve')else max(buckets,default=0)
    for ui in range(maxui+1):
        for r,n in buckets[ui].items():cumulative[r]+=n
        curve.append({'UI_round':ui,'settled_available_loss_candidates_by_role':dict(buckets[ui]),
            'candidate_cumulative_by_role':dict(cumulative),'certified_gross':None,'kind':'API/store-settled candidates, not certified gross or round-end HP'})
    return {'kind':'native_Guild_paired_settled_projection_gross_pending','API_pairs':pairs,'by_instance':by_instance,'by_role':by_role,
        'original_primary_routes_source_resolved_only':primary_routes,
        'interval_nets_not_damage':interval,'setup_and_other_stores':[deepcopy(s)for s in stores if s['source_store_kind']not in SOURCE_STORES],
        'UI_curve_candidates':curve,'original_primary_gross_available_HP_damage':None,'all_enemy_gross_available_HP_damage':None,
        'conditional_score_hypotheses':estimates,'optional_eligible_card_bonus_assumption':deepcopy(bonus_assumption),
        'server_score_formula':None,'legacy_metrics001_not_used_for_native_damage':True,
        'limits':['Raw negative HP and every correction store are preserved; raw subtract sum is not gross.',
                  'Bounded loss uses positive HP actually available; API net can still include reentrant effects.',
                  'Enemy-owned C342/C221 is not excluded when the target is the original primary.',
                  'Incomplete instances do not erase other complete instances; role totals retain a known return lower bound.',
                  'Native terminal/skill trace remains usable even while gross/score stays Unknown.']}
