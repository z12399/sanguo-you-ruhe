"""Independent post-run audit of complete existing public JSON/gzip artifacts.

Never starts a VM, opens ELF, reads private captures, edits raw or creates auth.
"""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import gzip
import json
from pathlib import Path
import struct

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
AUTHOR=ROOT/'outputs/guild-offline-scenario-cli-20261101'
RUN=AUTHOR/'root-baseline-run001'


def ref(path):
    path=Path(path);raw=path.read_bytes()
    return {'file':path.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def f32(x):return struct.unpack('<f',struct.pack('<f',x))[0]


def main():
    checks=[]
    def ok(name,condition,details=None):
        assert condition,name
        checks.append({'name':name,'pass':True,'details':details})
    plan=load(AUTHOR/'native-plan002.public.json');auth=load(AUTHOR/'root-authorization001.public.json')
    prereg=load(AUTHOR/'root-preregistration001.public.json');started=load(RUN/'started.public.json')
    result=load(RUN/'result.public.json');metrics=load(RUN/'metrics.public.json')
    frozen=load(ROOT/'outputs/guild-boss-native-reconstruction-20261101/frozen-oracle001.public.json')
    old_ui=load(ROOT/'outputs/guild-boss-live-training-root-20261101/root-outcome-UI001.public.json')
    old_safe=load(ROOT/'outputs/guild-boss-live-training-root-20261101/capture-redacted001.public.json')
    compressed={n:(RUN/(n+'.raw.json.gz')).read_bytes() for n in ['main','CP']}
    expanded={n:gzip.decompress(b) for n,b in compressed.items()}
    raw={n:json.loads(b) for n,b in expanded.items()}
    main=raw['main'];cp=raw['CP'];state=main['readonly_observer'];events=state['events']
    ix={e['id']:e for e in events}
    ok('main_CP_complete_JSON_semantics_exact',main==cp)
    ok('main_CP_gzip_bytes_exact',compressed['main']==compressed['CP'])
    ok('778_exec_779_views_each',all(x['exec_calls']==778 and len(x['full_views'])==779 for x in raw.values()))
    ok('root_exact_plan_request_auth_prereg_bindings',
       auth['allowed'] is True and auth['plan']==ref(AUTHOR/'native-plan002.public.json')
       and auth['request']==plan['request'] and auth['source_pins']==plan['source_pins']
       and auth['budgets']==plan['budgets'] and auth['maximum_native_ends']==2
       and auth['preregistration']==ref(AUTHOR/'root-preregistration001.public.json')
       and prereg['plan']==auth['plan'] and prereg['request']==auth['request']
       and started['authorization']==ref(AUTHOR/'root-authorization001.public.json'))
    mismatch=[p for p in plan['source_pins'] if ref(ROOT/p['file'])!=p]
    ok('all116_preregistered_source_pins_currently_match',len(plan['source_pins'])==116 and not mismatch)
    ok('prereg_before_start_before_finish',datetime.fromisoformat(prereg['created_at_utc'])<datetime.fromisoformat(started['started_at_utc'])<datetime.fromisoformat(result['finished_at_utc']))
    ok('prereg_new_metrics_remainedUnknown',all(prereg['new_observer_metric_predictions'][k] is None for k in ['gross','all_enemy_damage','score']))
    pause=[v for v in main['full_views'] if (v['state']['turn_internal'],v['state']['phase'],v['state']['next_phase'])==(5,2,3)]
    ok('first_exact_source_manual_pause_microstep23',bool(pause) and pause[0]['microstep']==23)
    v=pause[0]
    expected={'state':frozen['expected_state'],'metadata':frozen['expected_metadata'],'base_wait':frozen['expected_base_wait'],'boss_flags':frozen['expected_boss_flags'],'strategy_controls':frozen['controls']}
    projection={k:v[k] for k in expected}
    ok('full_first_pause_projection_exact_saved_training_source',projection==expected)
    ok('original_prefix23_and_no_deviation',main['calibration']['original_prefix_exec_calls']==23 and main['calibration']['first_comparable_deviation'] is None)
    registry=state['registry'];primary=next(k for k,v in registry.items() if v['role']=='primary')
    original_enemies={k for k,v in registry.items() if v['role'] in {'primary','add'}}
    terminal=main['full_decoded_terminal']['state'];T=frozen['tuple_input']['T'];endHP=registry[primary]['last']['hp']
    ok('terminal_native32_playerDied_not_timeout',terminal['turn_internal']==32 and terminal['battle_end'] and terminal['player_died'] and not terminal['time_over'] and not terminal['player_down_win'])
    ok('primary_terminal131130869_training_UI_net144051',endHP==131130869 and T-endHP==144051 and old_ui['differences']['shared_HP_net_decrease']==144051)
    ok('prestart500M_is_separate_from_battle_T',registry[primary]['initial']['hp']==500000000 and T==131274920)
    entries={e['id']:e for e in events if e['kind']=='api_entry'}
    returns={e['entry_id']:e for e in events if e['kind']=='api_return'}
    skills={e['id']:e for e in events if e['kind']=='skill_entry'}
    skillreturns={e['entry_id']:e for e in events if e['kind']=='skill_return'}
    ok('all870_API_entries_have_exact_paired_returns',len(entries)==870 and len(returns)==870 and set(entries)==set(returns)
       and all(returns[k]['api']==e['api'] and returns[k]['id']>k for k,e in entries.items()))
    ok('all505_skill_entries_have_paired_returns',len(skills)==505 and len(skillreturns)==505 and set(skills)==set(skillreturns))
    ok('terminal_frames_pending_stores_empty',state['frames']==[] and state['pending_stores']==[] and state['coverage_unknown']==[])
    ok('event_ids_strict_complete_1_to3297',[e['id'] for e in events]==list(range(1,3298)))
    stores=[e for e in events if e['kind']=='hp_store']
    for e in stores:
        base=e['base_api_entry_id']
        if base is not None:
            ok('store_pair_interval_'+str(e['id']),base in entries and entries[base]['target_before']['instance']==e['target_instance'] and base<e['id']<returns[base]['id'])
    kinds=dict(Counter(e['kind'] for e in events))
    ok('Gate8416_is3297new_plus911original_each_pass',len(events)==3297 and state['original_events_seen']==911 and result['budget_used']['events']==2*(3297+911))
    ok('step_budget1556_and_two_ends',result['budget_used']['steps']==1556 and result['native_main_ends']==1 and result['CP_ends']==1)
    ok('gross_and_bonus_and_server_formula_stayUnknown',metrics['original_primary_gross_available_HP_damage'] is None and metrics['all_enemy_gross_available_HP_damage'] is None and metrics['optional_eligible_card_bonus_assumption'] is None and metrics['server_score_formula'] is None)
    ok('score_not_fit2116',all(h['observed_points_for_comparison_only'] is None and h['calibration_residual_estimate_minus_observed'] is None and not h['server_verified'] for h in metrics['conditional_score_hypotheses']))
    pmetric=metrics['by_instance'][primary]
    ok('67_primary_base_returns_and_candidate144051',pmetric['base_calls']==67 and pmetric['positive_native_returns']==144051 and pmetric['settled_available_candidate_sum']==144051)
    ok('guard216_return325455_wall12_return34400',metrics['by_role']['add']['base_calls']==216 and metrics['by_role']['add']['positive_native_returns']==325455 and metrics['by_role']['enemy_wall']['base_calls']==12 and metrics['by_role']['enemy_wall']['positive_native_returns']==34400)

    # Bind producer input/return by their actual entryid, with exact active
    # method resolution; do not infer NPC creation from new CardID sets.
    producers=[]
    for e in events:
        if e['kind']!='conjure_producer_entry':continue
        r=next(x for x in events if x['kind']=='conjure_producer_return' and x['entry_id']==e['id'])
        caller=e['caller_resolution'];new=r['new_card'];source=e['source_card']
        producers.append({'entry_id':e['id'],'return_id':r['id'],'step':e['step'],'native_turn':e['turn_internal'],
          'new_alias':new['instance'],'new_CardID':new['card_id'],'new_owner_side':new['owner_side'],
          'source_alias':source['instance'],'source_CardID':source['card_id'],'source_state_at_call':source['state'],
          'direct_caller':caller,'parent_skill_chain':[{'SkillID':x['skill_id'],'Prototype':x['prototype'],'owner_alias':x['owner']['instance']} for x in e['parent_skill_stack']],
          'new_HP':new['hp'],'new_AT':new['attack_total'],'new_maxHP':new['max_hp']})
    ok('Card10_actual_61_2784_P94_and_clone587_64_2886_P100',len(producers)==2 and
       (producers[0]['new_CardID'],producers[0]['source_CardID'],producers[0]['direct_caller']['skill_id'],producers[0]['direct_caller']['prototype'])==(10,61,2784,94)
       and (producers[1]['new_CardID'],producers[1]['source_CardID'],producers[1]['direct_caller']['skill_id'],producers[1]['direct_caller']['prototype'])==(587,64,2886,100)
       and all(p['new_owner_side']=='down' for p in producers))

    natural=[]
    for sid in [945,1003,2200,2207,7013,7023,7026,7028,7029]:
        ss=[e for e in skills.values() if e['skill']['skill_id']==sid and e['skill']['owner']['instance'] in original_enemies]
        natural.append({'SkillID':sid,'entry_count':len(ss),'methods':dict(Counter(e['method'] for e in ss)),
                        'entry_ids':[e['id'] for e in ss],'scope':'natural observed selected branches, not all family/ID branches accepted'})
    percent=[]
    for e in entries.values():
        if e['api']!='receiveDamagePercent' or e['target_before']['instance'] not in original_enemies:continue
        children=[x for x in entries.values() if x['api']=='receiveDamage' and x['target_before']['instance']==e['target_before']['instance']
                  and any(p['entry_id']==e['id'] for p in x.get('parent_API_stack',[]))]
        P=e['raw_arguments']['W1'];basis=7000 if e['target_before']['instance']==primary else 2000
        amount=int(f32(f32(f32(P)/f32(100))*f32(basis)))
        ok('native_C340_percent_consumer_'+str(e['id']),len(children)==1 and children[0]['request_signed32']==amount)
        percent.append({'percent_entry_id':e['id'],'base_entry_id':children[0]['id'],'owner_alias':e['target_before']['instance'],
                        'C340_SkillID':1003 if basis==7000 else 2207,'P':P,'basis_source':basis,'native_base_request':amount,'direct_caller':e['caller_resolution']})
    ok('C340_natural4boss_16guard_allP20',Counter(p['C340_SkillID'] for p in percent)=={1003:4,2207:16} and all(p['P']==20 for p in percent))
    for n in natural:
        if n['SkillID'] in (1003,2207):n['property_consumer_count']=sum(p['C340_SkillID']==n['SkillID'] for p in percent)
    unknown_ids=metrics['original_primary_routes_source_resolved_only']['Unknown']['base_entry_ids'];unknown=[]
    for id in unknown_ids:
        e=entries[id];parents=[entries[p['entry_id']] for p in e.get('parent_API_stack',[]) if p['entry_id'] in entries]
        if any(p['api']=='receiveDamagePercent' for p in parents):
            p=next(p for p in parents if p['api']=='receiveDamagePercent')
            resolved='receiveDamagePercent_API_chain';precision='exact observed parent API + original direct Skill332/P60 caller'
            extra={'P':p['raw_arguments']['W1'],'parent_entry_id':p['id'],'direct_SkillID':p['caller_resolution']['skill_id'],'direct_Prototype':p['caller_resolution']['prototype']}
        else:
            callpc=int(e['caller_lr'],16)-0x10000000-4
            ok('remaining_Unknown_magic_truecallsite_'+str(id),callpc==0x9DDD9C)
            gate=[g for g in entries.values() if g['api']=='checkCanBeMagic' and g['target_before']['instance']==primary and g['step']==e['step'] and int(g['caller_lr'],16)-0x10000000==0x9DD7DC and g['raw_arguments']['W2']==854]
            ok('same_step_original_beginMagic_gate_'+str(id),len(gate)==1)
            resolved='receiveMagicDamage_exact_base_callsite';precision='true base LR callsite + same-step beginMagic gate/source pointer; active135/P2 remains explicitly context, not generic outer-stack direct proof'
            extra={'base_callsite':'0x9ddd9c','symbol':'BattleCard::receiveMagicDamage(BattleCard*,int)','magic_gate_entry_id':gate[0]['id'],
                   'active_skill_context':[{'SkillID':x['skill_id'],'Prototype':x['prototype'],'owner_alias':x['owner']['instance']} for x in e['parent_skill_stack']]}
        unknown.append({'base_entry_id':id,'step':e['step'],'native_turn':e['turn_internal'],'request':e['request_signed32'],
                       'native_return':returns[id]['native_return_signed32'],'supplemental_route':resolved,'precision':precision,**extra})
    ok('Unknown11_decomposes5600percent5978magic',len(unknown)==11 and sum(x['native_return'] for x in unknown if x['supplemental_route'].startswith('receiveDamagePercent'))==5600 and sum(x['native_return'] for x in unknown if x['supplemental_route'].startswith('receiveMagicDamage'))==5978)
    roots=[ROOT/'outputs/guild-boss586-skill-specs-20261101/disassembly/9ddc20.txt',ROOT/'outputs/guild-boss586-skill-specs-20261101/disassembly/9dd7b4.txt',ROOT/'outputs/guild-boss586-skill-specs-20261101/disassembly/9dd1b8.txt']
    files=[AUTHOR/'native-plan002.public.json',AUTHOR/'root-authorization001.public.json',AUTHOR/'root-preregistration001.public.json',RUN/'started.public.json',RUN/'result.public.json',RUN/'metrics.public.json',RUN/'main.raw.json.gz',RUN/'CP.raw.json.gz',ROOT/'outputs/guild-boss-native-reconstruction-20261101/frozen-oracle001.public.json',ROOT/'outputs/guild-boss-live-training-root-20261101/capture-redacted001.public.json',ROOT/'outputs/guild-boss-live-training-root-20261101/root-outcome-UI001.public.json']
    safe={'kind':'independent_Guild1101_actual_safe_projection003','verdict':'accepted_one_saved_training_baseline_native_replay_and_wholeCP_with_gross_and_server_scoring_unaccepted',
       'source_refs':[ref(p) for p in files+roots],
       'main_CP':{'each_exec':778,'each_views':779,'complete_semantics_equal':main==cp,'gzip_bytes_equal':compressed['main']==compressed['CP'],
                  'semantic_sha256':sha256(canonical(main)).hexdigest(),'each_uncompressed_bytes':len(expanded['main']),
                  'all_guest_end_memory_bytes_compared':False,'live_heldout':False},
       'first_source_pause':{'microstep':23,'tuple':[5,2,3],'state_metadata_basewait_bossflags_controls_equal':projection==expected},
       'terminal':{'native_turn':32,'UI_round':16,'player_died':True,'time_over':False,'down_win':False,'original_primary_alias':primary,
                   'prestart_HP':500000000,'battle_T':T,'terminal_primary_HP':endHP,'battle_net_HP_decrease':T-endHP,
                   'prestart_to_terminal_raw_field_difference_not_damage':500000000-endHP},
       'paired_observation':{'API_entries':870,'API_returns':870,'skill_entries':505,'skill_returns':505,'HP_stores':400,'new_observer_events_each':3297,
                            'original_builtin_observations_each':911,'Gate_combined_events_both':8416,'pending_frames':0,'pending_stores':0},
       'amounts_not_certified_gross':{'primary_base_calls':67,'primary_positive_returns':144051,'primary_settled_available_candidate':144051,
                                    'guard_base_calls':216,'guard_positive_returns':325455,'enemy_wall_base_calls':12,'enemy_wall_positive_returns':34400,
                                    'original_primary_gross':None,'all_enemy_gross':None},
       'actual_producers':producers,'exact9_natural_observations':natural,'C340_percent_consumers':percent,
       'supplemental_primary_unknown11':unknown,'original_metric_routes_unchanged':metrics['original_primary_routes_source_resolved_only'],
       'scoring':{'old_UI_points':2116,'old_UI_shared_HP_difference':144051,'observed_points_not_used_as_oracle':True,'gross_hypotheses_points':[x['conditional_points'] for x in metrics['conditional_score_hypotheses'][:3]],
                  'request_only_hypothesis_points':metrics['conditional_score_hypotheses'][3]['conditional_points'],'eligible_3percent_bonus_applied':False,'eligible_3percent_server_order':None,'server_formula':None},
       'remaining_unknown':['Formal focus0/14 and arbitrary-owned CLI0/1 unchanged; no new API variants executed.','Source UI trial was reused training, not heldout; original response tuple remainsUnknown.','Gross source classification and all-HP lifecycle coverage remain unaccepted; paired returns/candidates not renamedgross.','Special dying-conjure deque exact offset remainsUnknown; producer/lifecycle observed here does not imply whole universal source closure.','ActiveSkill generic+0x88/+0x89 fields are raw byte reads, not a proven ActiveSkill enable/executed flag; do not interpret224 as true eligibility.','Seven remainingmagic route records have actual receiveMagicDamage callsite; outer135/P2 is context, not automatically universal direct cause.'],
       'operations':{'VM':0,'ELF':0,'UI':0,'ADB':0,'private_reads':0,'Git':0,'formal_write':0,'raw_edits':0}}
    review={'kind':'independent_Guild1101_actual_review003','status':'pass_for_declared_one_training_baseline_and_wholeCP_scope','checks':checks,'check_count':len(checks),
            'safe_projection_ref_pending_name':'actual-safeprojection003.public.json','new_native_runs_by_reviewer':0,
            'operations':safe['operations'],'acceptance_boundary':'one already-saved recorded calibration main+CP; not complete model/heldout/server score/gross/arbitrary338/differential acceptance'}
    (OUT/'actual-safeprojection003.public.json').write_text(json.dumps(safe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    review['safe_projection']=ref(OUT/'actual-safeprojection003.public.json')
    (OUT/'actual-review003.public.json').write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'review':ref(OUT/'actual-review003.public.json'),'safe':ref(OUT/'actual-safeprojection003.public.json'),'checks':len(checks)},ensure_ascii=False,indent=2))


if __name__=='__main__':main()
