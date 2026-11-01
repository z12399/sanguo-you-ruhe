"""Pure sidecar ledger candidate. No native import, hook installation or effects.

The collector and its source-bound coverage seal do NOT exist in the current
v3 runner. Supported arithmetic below is not a native measurement/certification.
All functions take the current state dict: restored engine attributes must be
looked up on every callback rather than retaining a pre-checkpoint state object.
"""
from copy import deepcopy

PROFILE='experimental_Guild1101_full_primary_HP_v1'
STATE='guild_primary_hp_sidecar_v1'
SOURCE={0x9DD0B8:'damage_subtract',0x9DD0E0:'immortality_correction',
        0x9DD19C:'passive_immortality_correction',0x9DD408:'heal',
        0x9DE968:'hpMax_positive_current_add',0x9DE994:'hpMax_current_clamp',
        0x9DE9CC:'hpChangeTo',0x9DEDC8:'reset_current_HP',0x9DEDD4:'reset_HPMax',
        0x9DEE70:'boss_setup_clamp',0x9DA974:'constructor_HPBase',
        0x9DA990:'constructor_HPMax_and_wait',0x9DA998:'constructor_current_HP',
        0xA089C8:'Guild_birth_current_HP_and_HPBase'}
SETUP_CLASSES={'reset_current_HP','reset_HPMax','boss_setup_clamp','constructor_HPBase',
               'constructor_HPMax_and_wait','constructor_current_HP','Guild_birth_current_HP_and_HPBase'}
SETUP_SHAPES={0x9DA974:{(0x88,4)},0x9DA990:{(0x8c,4),(0x8c,8)},0x9DA998:{(0x84,4)},
              0xA089C8:{(0x84,4),(0x88,4),(0x84,8)},0x9DEDC8:{(0x84,4)},
              0x9DEDD4:{(0x8c,4)},0x9DEE70:{(0x84,4)}}
UNSUPPORTED_APIS={'receiveHeal','hpMaxChange','hpChangeTo','resetAttribute'}
SEAL_KEYS={'profile','binding_from_original_ctor_and_start_verified','source_pins_current',
           'all_guest_overlap_callbacks','all_host_writes_notified','no_lost_events',
           'all_host_call_boundaries_observed','original_terminal','whole_cold_CP_equal',
           'raw_saved_before_projection'}


def need(ok,code):
    if not ok:raise ValueError(code)


def integer(x,label,lo=0,hi=(1<<64)-1):
    need(type(x)is int and lo<=x<=hi,'integer:'+label)
    return x


def overlap(address,size,word):
    integer(address,'write_address');integer(size,'write_size',1)
    integer(word,'word_address')
    need(address+size<=1<<64 and word+4<=1<<64,'range_overflow')
    return address<word+4 and address+size>word


def s32(raw):
    need(type(raw)is bytes and len(raw)==4,'exact_four_HP_bytes_required')
    return int.from_bytes(raw,'little',signed=True)


def new_state():
    return {'profile':PROFILE,'phase':'unbound','binding':None,'next_id':1,
            'raw':[],'writes':[],'pending':{},'issues':[],'last_words':{},
            'combat_start_hp':None,'combat_start_max':None,'combat_end_hp':None,
            'api_windows':[],'lifecycle':[],'coverage_seal':None}


def raw_event(s,kind,**fields):
    row={'sidecar_id':s['next_id'],'kind':kind,'phase':s['phase'],**deepcopy(fields)}
    s['next_id']+=1;s['raw'].append(row)
    return row


def issue(s,reason,**fields):
    s['issues'].append({'reason':reason,**deepcopy(fields)})


def bind_before_original_ctor(s,*,primary_pointer,generation,source_Card_pointer,
                              original_up_vector_slot,constructor_event_ref,owner_player):
    need(s['phase']=='unbound','single_binding_only')
    for n,v in [('primary_pointer',primary_pointer),('source_Card_pointer',source_Card_pointer),
                ('owner_player',owner_player)]:integer(v,n,1)
    integer(generation,'generation',1);integer(original_up_vector_slot,'slot')
    need(type(constructor_event_ref)is dict and constructor_event_ref,'original_ctor_event_ref_required')
    s['binding']={'primary_pointer':primary_pointer,'generation':generation,
       'source_Card_pointer':source_Card_pointer,'original_up_vector_slot':original_up_vector_slot,
       'constructor_event_ref':deepcopy(constructor_event_ref),'owner_player':owner_player,
       'watched_words':{'HP':primary_pointer+0x84,'HPBase':primary_pointer+0x88,'HPMax':primary_pointer+0x8c}}
    s['phase']='setup';raw_event(s,'bound_at_original_ctor',binding=s['binding'])


def api_event(s,*,stage,api,target_pointer,generation,frame):
    """Read-only exact API entry/return projection; void W0 is never healing."""
    need(stage in {'entry','return'},'API_stage')
    r=raw_event(s,'original_API_'+stage,api=api,target_pointer=target_pointer,
                generation=generation,frame=frame)
    b=s['binding']
    if b and target_pointer==b['primary_pointer']:
        if generation!=b['generation']:issue(s,'API_generation_mismatch',raw_id=r['sidecar_id'])
        if s['phase']=='setup'and stage=='entry'and api in {'receiveDamage','receiveDivineDamage','receiveNormalDamage','receiveDamagePercent','receiveHeal','hpMaxChange','hpChangeTo'}:
            issue(s,'primary_effect_API_before_counting_window',api=api,raw_id=r['sidecar_id'])
        if stage=='return':
            entry=next((e for e in s['api_windows']if e['kind']=='original_API_entry'and e['sidecar_id']==frame.get('entry_id')),None)
            if (entry is None or entry['api']!=api or entry['generation']!=generation or
                (entry['frame'].get('return_pc'),entry['frame'].get('entry_sp'))!=(frame.get('return_pc'),frame.get('entry_sp'))):
                issue(s,'API_return_identity_LR_SP_unresolved',raw_id=r['sidecar_id'])
            if any(e['kind']=='original_API_return'and e['frame'].get('entry_id')==frame.get('entry_id')for e in s['api_windows']):
                issue(s,'duplicate_API_return',raw_id=r['sidecar_id'])
        if s['phase']=='combat'and stage=='entry'and api in UNSUPPORTED_APIS:
            issue(s,'unsupported_primary_API_in_monotone_domain',api=api,raw_id=r['sidecar_id'])
        s['api_windows'].append(deepcopy(r))
    return r['sidecar_id']


def begin_write(s,*,address,size,before_words,pc,lr,sp,parent_api_frames,
                channel,generation,instruction_token,raw_callback_value=None,context_metadata=None):
    """Called for EVERY overlap, before the native/host write; no allowlist here.

    Wide/partial stores are preserved. Multiple callbacks in one instruction
    remain separate raw records; ambiguous settlement is rejected, never guessed
    from the callback's possibly truncated value (e.g. a 16-byte write).
    """
    need(s['binding']is not None,'bind_before_writes')
    need(channel in {'guest','host'},'explicit_write_channel')
    b=s['binding'];hits={k:a for k,a in b['watched_words'].items()if overlap(address,size,a)}
    if not hits:return None
    need(type(before_words)is dict and set(before_words)==set(hits),'all_overlapped_word_before_bytes')
    before={k:s32(before_words[k])for k in hits}
    for n,v in [('pc',pc),('lr',lr),('sp',sp)]:integer(v,n)
    integer(generation,'write_generation',1)
    need(type(parent_api_frames)is list and all(type(f)is dict for f in parent_api_frames),'parent_API_frame_list')
    r=raw_event(s,'write_before',address=address,size=size,before_words=before,
       pc=pc,lr=lr,sp=sp,parent_api_frames=parent_api_frames,channel=channel,
       generation=generation,instruction_token=instruction_token,
       raw_callback_value=raw_callback_value,context_metadata=context_metadata)
    token=r['sidecar_id']
    s['pending'][token]=deepcopy(r)
    for pending_id,p in s['pending'].items():
        if pending_id!=token and set(p['before_words'])&set(before):
            why='multiple_overlapping_callbacks_same_instruction'if p['instruction_token']==instruction_token else'unsettled_prior_overlapping_write'
            issue(s,why,tokens=[pending_id,token])
    if generation!=b['generation']:issue(s,'write_generation_mismatch',token=token)
    if s['phase']not in {'setup','combat'}:issue(s,'write_outside_bound_active_window',token=token)
    return token


def settle_write(s,token,*,after_words,settlement,after_pc,committed):
    need(token in s['pending'],'known_pending_write_token')
    p=s['pending'][token]
    need(type(after_words)is dict and set(after_words)==set(p['before_words']),'all_overlapped_word_after_bytes')
    after={k:s32(after_words[k])for k in after_words}
    s['pending'].pop(token)
    r=raw_event(s,'write_after',write_before_id=token,after_words=after,
                settlement=settlement,after_pc=after_pc,committed=committed)
    # Complete raw pair is retained before any verdict/classification.
    row={'before':p,'after':deepcopy(r),'source_class':SOURCE.get(p['pc'],'unknown_writer')}
    s['writes'].append(row)
    if p['phase']=='setup'and row['source_class']not in SETUP_CLASSES:
        issue(s,'unclassified_or_effect_write_before_counting_window',token=token,source_class=row['source_class'])
    elif p['phase']=='setup'and (p['channel']!='guest'or
        (p['address']-s['binding']['primary_pointer'],p['size'])not in SETUP_SHAPES.get(p['pc'],set())):
        issue(s,'setup_source_store_ABI_mismatch',token=token)
    if committed is not True or settlement not in {'next_actual_guest_instruction','completed_host_write','successful_original_host_return'}:
        issue(s,'unproven_write_commit',token=token)
    for word,before in p['before_words'].items():
        if word in s['last_words']and s['last_words'][word]!=before:
            issue(s,'word_continuity_gap',word=word,token=token,expected=s['last_words'][word],observed=before)
        s['last_words'][word]=after[word]
    return deepcopy(row)


def start_combat(s,*,hp_word,max_word,original_binding_verified):
    need(s['phase']=='setup','setup_before_combat')
    hp,mx=s32(hp_word),s32(max_word)
    raw_event(s,'combat_window_start',hp=hp,max_hp=mx,original_binding_verified=original_binding_verified)
    if s['pending']:issue(s,'pending_setup_write_at_combat_start')
    if original_binding_verified is not True:issue(s,'original_ctor_to_initPlayers_start_binding_unverified')
    if hp<=0 or mx<=0 or hp>mx:issue(s,'nonpositive_or_inconsistent_initial_HP')
    if 'HP'in s['last_words']and s['last_words']['HP']!=hp:issue(s,'setup_to_combat_HP_gap')
    if 'HPMax'in s['last_words']and s['last_words']['HPMax']!=mx:issue(s,'setup_to_combat_HPMax_gap')
    s['combat_start_hp']=hp;s['combat_start_max']=mx
    s['last_words']['HP']=hp;s['last_words']['HPMax']=mx;s['phase']='combat'


def lifecycle_event(s,kind,*,pointer,generation,source_ref):
    r=raw_event(s,'lifecycle',event=kind,pointer=pointer,generation=generation,source_ref=source_ref)
    s['lifecycle'].append(deepcopy(r))
    if s['phase']=='combat'and pointer==s['binding']['primary_pointer']:
        issue(s,'primary_lifecycle_not_supported',event=kind,raw_id=r['sidecar_id'])


def finish_combat(s,*,hp_word,coverage_seal):
    need(s['phase']=='combat','active_combat_window_required')
    hp=s32(hp_word)
    raw_event(s,'combat_window_end',hp=hp,coverage_seal=coverage_seal)
    s['combat_end_hp']=hp;s['coverage_seal']=deepcopy(coverage_seal)
    if s['pending']:issue(s,'unsettled_writes_at_terminal',tokens=sorted(s['pending']))
    if hp!=s['last_words'].get('HP'):issue(s,'terminal_HP_unobserved_change')
    if hp<=0:issue(s,'terminal_HP_not_positive')
    if type(coverage_seal)is not dict or set(coverage_seal)!=SEAL_KEYS:
        issue(s,'exact_source_bound_coverage_seal_missing')
    elif coverage_seal['profile']!=PROFILE or any(v is not True for k,v in coverage_seal.items()if k!='profile'):
        issue(s,'coverage_seal_not_closed')
    s['phase']='terminal'


def project(s):
    """Host arithmetic witness; runtime/source/native acceptance remains separate."""
    reasons=deepcopy(s['issues']);terms=[]
    entries={e['sidecar_id']:e for e in s['api_windows']if e['kind']=='original_API_entry'and e['phase']=='combat'}
    returns={e['frame'].get('entry_id'):e for e in s['api_windows']if e['kind']=='original_API_return'and e['phase']=='combat'}
    for entry_id in entries:
        if entry_id not in returns:reasons.append({'reason':'unclosed_primary_API','entry_id':entry_id})
    for row in s['writes']:
        b,a=row['before'],row['after']
        if b['phase']!='combat':continue
        words=b['before_words'];after=a['after_words'];token=b['sidecar_id']
        if any(w!='HP'for w in words):
            reasons.append({'reason':'HPBase_or_HPMax_write_in_combat','token':token})
        if 'HP'not in words:continue
        before,end=words['HP'],after['HP']
        frames=[f for f in b['parent_api_frames']if f.get('api')=='receiveDamage'and f.get('target_pointer')==s['binding']['primary_pointer']]
        exact=(b['channel']=='guest'and b['pc']==0x9DD0B8 and b['address']==s['binding']['watched_words']['HP']and b['size']==4)
        entry_id=frames[0].get('entry_id')if len(frames)==1 else None
        entry=entries.get(entry_id);returned=returns.get(entry_id)
        qualified=(len(frames)==1 and type(entry_id)is int and entry is not None and returned is not None and
                   entry['api']=='receiveDamage'and entry['sidecar_id']<token<returned['sidecar_id']and
                   entry['frame'].get('entry_va')==0x9DD05C and
                   b['lr']==entry['frame']['return_pc'] and b['sp']==entry['frame']['entry_sp']-0x50 and
                   entry['frame'].get('request_signed32')==frames[0].get('request_signed32')and
                   type(entry['frame'].get('return_pc'))is int and entry['frame']['return_pc']>0 and
                   type(entry['frame'].get('entry_sp'))is int and entry['frame']['entry_sp']>0 and
                   frames[0].get('generation')==s['binding']['generation']and
                   type(frames[0].get('request_signed32'))is int and 0<=frames[0]['request_signed32']<1<<31 and
                   frames[0].get('entry_va')==0x9DD05C)
        if not exact or not qualified or before<=0 or end<=0 or end>before:
            reasons.append({'reason':'write_outside_positive_source_damage_domain','token':token,'source_class':row['source_class']});continue
        if end!=before-frames[0]['request_signed32']:
            reasons.append({'reason':'damage_store_not_equal_original_SUBW_positive_branch','token':token});continue
        terms.append({'write_before_id':token,'damage_API_frame_id':frames[0].get('entry_id'),
                      'before_HP':before,'after_HP':end,'available_HP_damage':before-end,
                      'context_metadata':deepcopy(b.get('context_metadata'))})
    if s['phase']!='terminal':reasons.append({'reason':'no_completed_window'})
    amount=sum(t['available_HP_damage']for t in terms)
    net=(s['combat_start_hp']-s['combat_end_hp'])if s['combat_start_hp']is not None and s['combat_end_hp']is not None else None
    if net is None or amount!=net:reasons.append({'reason':'per_write_sum_does_not_reconcile_terminal','per_write_sum':amount,'interval_net':net})
    return {'kind':'pure_host_positive_primary_HP_write_witness_candidate',
       'status':'matched_selected_source_domain_host_only'if not reasons else'Unknown',
       'profile':PROFILE,'conditional_selected_domain_available_HP_damage':amount if not reasons else None,
       'known_qualified_write_subtotal':amount,'terms':terms,'reasons':reasons,
       'interval_net_for_reconciliation_only':net,
       'existing_metrics_gross_fields_modified':False,
       'native_measurement_or_certification':None,'server_gross_or_score':None,
       'limits':['Requires separately implemented source-pinned collector/host-write channel and trusted runtime seal.',
                 'Host fixtures and supplied booleans do not prove actual hook coverage, native acceptance or server semantics.',
                 'No healing/HPMax/reset/correction/reentrant/lifecycle/unknown-writer domain is certified here.']}
