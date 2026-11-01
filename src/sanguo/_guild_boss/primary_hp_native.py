"""Versioned read-only sidecar. Reuses Observer's guest memory callback.

One extra code callback settles pending writes at the next actual instruction
and binds the original constructor before the legacy observer becomes active.
No guest call/write, override, RNG or old event mutation is performed here.
"""
from copy import deepcopy
import json
from . import primary_hp as L
from .scenario import need

PROFILE={'kind':L.PROFILE,'schema_version':1,'maximum_sidecar_events':200000}
APIS={0x9DD05C:'receiveDamage',0x9DD2B0:'receiveDivineDamage',0x9DD3A8:'receiveHeal',
      0x9DE94C:'hpMaxChange',0x9DE9C0:'hpChangeTo',0x9DEDA4:'resetAttribute',
      0x9DD684:'receiveNormalDamage',0x9DD1B8:'receiveDamagePercent'}
EFFECTS=set(APIS.values())-{'resetAttribute'}


def validate_profile(p):
    need(type(p)is dict and p==PROFILE and type(p['schema_version'])is int and
         type(p['maximum_sidecar_events'])is int,'exact_primary_HP_experimental_profile_v1')
    return deepcopy(p)


class SidecarJournal:
    def __init__(self,out):
        self.stream=(out/'primary-hp-progress.public.jsonl').open('xb');self.ordinal=0
    def save(self,stage,value):
        b=(json.dumps({'ordinal':self.ordinal,'stage':stage,'unaccepted_raw':True,'value':value},
             ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf8')
        need(self.stream.write(b)==len(b),'short_primary_HP_journal_write');self.stream.flush();self.ordinal+=1
    def close(self):self.stream.close()


class Tap:
    def __init__(self,observer,gate,journal,profile):
        self.observer=observer;self.engine=observer.battle;self.o=self.engine.oracle
        self.gate=gate;self.journal=journal;self.profile=validate_profile(profile);self.suspended=False
        s=L.new_state();s['collector']={'expected':None,'up_owner':None,'binding_verified':False,
            'stack':[],'old_api_map':{},'guest_pending':[],'journal_cursor':0,
            'initial_reset_entries':0,'initial_reset_complete':False,'dead_seen':False,
            'captured_terminal_HP':None,'host_channel_installed':True}
        setattr(self.engine,L.STATE,s)
        self.o.register_readonly_memory_listener(self)
        # Existing Observer._memory is the only guest memory hook. This code
        # hook cannot manufacture a write and does not replace old callbacks.
        self.o.uc.hook_add(self.o.uc_api.UC_HOOK_CODE,self.code)
    @property
    def state(self):return getattr(self.engine,L.STATE)
    def reg(self,n):return self.o.uc.reg_read(getattr(self.o.regs,'UC_ARM64_REG_'+n))
    def word(self,address):return bytes(self.o.uc.mem_read(address,4))
    def _persist(self,label):
        s=self.state;c=s['collector'];n=len(s['raw'])
        need(n<=self.profile['maximum_sidecar_events'],'primary_HP_sidecar_event_budget')
        if c['journal_cursor']<n:
            self.journal.save(label,deepcopy(s['raw'][c['journal_cursor']:n]));c['journal_cursor']=n
        self.gate.check()
    def _hits(self,address,size):
        if not self.state['binding']or size<=0:return {}
        return {k:a for k,a in self.state['binding']['watched_words'].items()if L.overlap(address,size,a)}
    def _after(self,token,kind,address):
        p=self.state['pending'][token]
        L.settle_write(self.state,token,after_words={k:self.word(self.state['binding']['watched_words'][k])for k in p['before_words']},
             settlement=kind,after_pc=address-self.o.BASE,committed=True)
        self._persist('primary_HP_write_after_raw')
    def _flush(self,address,kind='next_actual_guest_instruction'):
        if self.suspended:return
        q=self.state['collector']['guest_pending'];self.state['collector']['guest_pending']=[]
        for token in q:self._after(token,kind,address)
    def configure(self,logic,up_vector,position):
        s=self.state;need(s['phase']=='unbound','fresh_primary_HP_before_initPlayers')
        begin,end=self.o.read64(up_vector),self.o.read64(up_vector+8)
        need(end>=begin and (end-begin)%64==0 and 0<=position<(end-begin)//64,'primary_HP_complete_up_vector')
        s['collector']['expected']={'logic':logic,'up_vector':up_vector,'position':position,
             'source_Card_pointer':begin+64*position,'source_Card_id':self.o.read32(begin+64*position+8)}
    def _open(self):
        s=self.state
        if s['phase']=='setup':
            p=s['binding']['primary_pointer']
            L.start_combat(s,hp_word=self.word(p+0x84),max_word=self.word(p+0x8c),
                           original_binding_verified=s['collector']['binding_verified'])
    def _api_entry(self,api,pc,request,old_id=None,context=None):
        s=self.state;p=s['binding']['primary_pointer'];c=s['collector']
        # This opens before ANY effect, including effects during startExtra;
        # it does not assume start/first exec is a damage-free boundary.
        if api in EFFECTS:self._open()
        if api=='resetAttribute'and s['phase']=='setup':
            okay=(self.reg('LR')-self.o.BASE==0xA099D4 and self.o.read32(p+0x94,signed=True)==0 and
                  self.reg('W1')==0 and c['initial_reset_entries']==0)
            if not okay:L.issue(s,'reset_before_effect_not_unique_original_initial_draw')
            c['initial_reset_entries']+=1
        f={'api':api,'entry_va':pc,'request_signed32':request,'return_pc':self.reg('LR'),
           'entry_sp':self.reg('SP'),'target_pointer':p,'generation':s['binding']['generation'],
           'old_api_entry_id':old_id,'original_context':deepcopy(context)}
        f['entry_id']=L.api_event(s,stage='entry',api=api,target_pointer=p,generation=f['generation'],frame=f)
        c['stack'].append(f)
        if old_id is not None:c['old_api_map'][old_id]=f['entry_id']
    def _api_return(self,f,old_return=None):
        s=self.state
        L.api_event(s,stage='return',api=f['api'],target_pointer=f['target_pointer'],generation=f['generation'],
            frame={'entry_id':f['entry_id'],'return_pc':self.reg('PC'),'entry_sp':self.reg('SP'),
                   'W0_signed32_raw':L.s32((self.reg('W0')&0xffffffff).to_bytes(4,'little')),
                   'original_return_context':deepcopy(old_return)})
        if f['api']=='resetAttribute'and s['phase']=='setup':s['collector']['initial_reset_complete']=True
    def original_event(self,row):
        if self.suspended or not self.state['binding']:return
        self._flush(self.reg('PC'))
        s=self.state;c=s['collector'];name=self.observer.state['by_pointer'].get(hex(s['binding']['primary_pointer']))
        if row['kind']=='api_entry'and row['api']in set(APIS.values())and row['target_before']['instance']==name:
            self._api_entry(row['api'],self.reg('PC')-self.o.BASE,row.get('request_signed32'),row['id'],row)
        elif row['kind']=='api_return'and row['entry_id']in c['old_api_map']:
            local=c['old_api_map'][row['entry_id']]
            if not c['stack']or c['stack'][-1]['entry_id']!=local:L.issue(s,'primary_API_return_stack_not_unique',old_entry=row['entry_id'])
            else:self._api_return(c['stack'].pop(),row)
        elif row['kind']=='extra_entry'and row.get('name')in {'dieCard','dieConjureCard','execDestroyConjureCard'}:
            # Allocation liveness below is also checked independently. Never
            # infer a dead target just because a different Card died.
            if row.get('X1_raw')==hex(s['binding']['primary_pointer']):
                L.lifecycle_event(s,row['name'],pointer=s['binding']['primary_pointer'],generation=s['binding']['generation'],source_ref={'old_event_id':row['id']})
        self._persist('primary_HP_original_API_context_raw')
    def code(self,machine,address,size,context):
        if self.suspended:return
        # No per-instruction work during configuration/Replay parsing. Once
        # legacy API events are active only pending write settlement needs
        # this callback; API/lifecycle events are reused through original_event.
        initial=self.state['collector']
        if initial['expected']is None:return
        if self.observer.state['active']and not initial['guest_pending']:return
        self._flush(address)
        s=self.state;c=s['collector'];v=address-self.o.BASE;e=c['expected']
        if e and v==0xA087AC and self.reg('X1')==e['up_vector']:
            c['up_owner']=self.reg('X0')
            if self.reg('W3')!=0:L.issue(s,'original_Guild_ctor_stats_bool_not_false')
        if e and v==0x9DA80C and self.reg('X1')==e['source_Card_pointer']:
            p=self.reg('X0')
            if s['phase']!='unbound':L.issue(s,'second_original_primary_constructor')
            else:
                L.bind_before_original_ctor(s,primary_pointer=p,generation=1,source_Card_pointer=e['source_Card_pointer'],
                    original_up_vector_slot=e['position'],constructor_event_ref={'entry_va':v,'LR':self.reg('LR'),'SP':self.reg('SP')},owner_player=c['up_owner'])
                if self.reg('LR')-self.o.BASE!=0xA08900 or self.o.allocations.get(p,0)<0x188:L.issue(s,'primary_ctor_original_caller_or_allocation_unverified')
        if not s['binding']:return
        p=s['binding']['primary_pointer']
        if p not in self.o.allocations:
            if not c['dead_seen']:L.lifecycle_event(s,'allocation_no_longer_live',pointer=p,generation=1,source_ref={'PC':v});c['dead_seen']=True
            return
        # Only pre-legacy-active API callbacks need independent entry/return
        # observation. Once active, original_event reuses its exact event chain.
        if not self.observer.state['active']:
            while c['stack']and c['stack'][-1]['old_api_entry_id']is None and (c['stack'][-1]['return_pc'],c['stack'][-1]['entry_sp'])==(address,self.reg('SP')):
                self._api_return(c['stack'].pop())
            if v in APIS and self.reg('X0')==p:
                req=L.s32((self.reg('W2'if APIS[v]=='receiveNormalDamage'else'W1')&0xffffffff).to_bytes(4,'little'))
                self._api_entry(APIS[v],v,req)
        self._persist('primary_HP_birth_and_prefix_raw')
    def verify_binding(self,up,players,position):
        s=self.state;b=s['binding'];e=s['collector']['expected']
        good=bool(b and e and up[position]==b['primary_pointer']and players['up']==b['owner_player']and
                  self.o.read64(b['primary_pointer'])==players['up']and self.o.read32(b['primary_pointer']+0x48)==e['source_Card_id'])
        s['collector']['binding_verified']=good
        if not good:L.issue(s,'original_ctor_initPlayers_primary_binding_not_equal')
        self._persist('primary_HP_original_pointer_binding_raw')
    def guest_memory(self,machine,access,address,size,value,context):
        if self.suspended:return
        hits=self._hits(address,size)
        if not hits:return
        s=self.state
        t=L.begin_write(s,address=address,size=size,before_words={k:self.word(a)for k,a in hits.items()},
            pc=self.reg('PC')-self.o.BASE,lr=self.reg('LR'),sp=self.reg('SP'),parent_api_frames=s['collector']['stack'],
            channel='guest',generation=s['binding']['generation'],instruction_token=self.reg('PC'),raw_callback_value=value,
            context_metadata={'step':self.observer.state['step'],'turn_internal':self.o.read32(self.engine.logic+0x28,signed=True)if self.engine.logic else None})
        s['collector']['guest_pending'].append(t);self._persist('primary_HP_write_before_raw')
    def before_host_write(self,address,payload):
        hits=self._hits(address,len(payload))
        if not hits:return None
        if self.suspended:
            self.journal.save('original_restore_write_outside_damage_window',{'address':address,'bytes':len(payload),'overlap_words':{k:L.s32(self.word(a))for k,a in hits.items()}})
            return None
        s=self.state
        t=L.begin_write(s,address=address,size=len(payload),before_words={k:self.word(a)for k,a in hits.items()},
             pc=self.reg('PC')-self.o.BASE,lr=self.reg('LR'),sp=self.reg('SP'),parent_api_frames=s['collector']['stack'],
             channel='host',generation=s['binding']['generation'],instruction_token=['host',s['next_id']])
        self._persist('primary_HP_host_write_before_raw');return t
    def after_host_write(self,token):
        if token is not None:self._after(token,'completed_host_write',self.reg('PC'))
    def failed_host_write(self,token):
        if token is not None:L.issue(self.state,'host_write_failed_before_commit',token=token);self._persist('primary_HP_host_write_failure_raw')
    def flush_host_return(self):
        if self.suspended:return
        self._flush(self.reg('PC'),'successful_original_host_return')
        s=self.state;c=s['collector']
        if not self.observer.state['active']:
            while c['stack']and c['stack'][-1]['old_api_entry_id']is None and (c['stack'][-1]['return_pc'],c['stack'][-1]['entry_sp'])==(self.reg('PC'),self.reg('SP')):
                self._api_return(c['stack'].pop())
        self._persist('primary_HP_successful_host_return_raw')
    def snapshot_terminal_unsealed(self):
        s=self.state;c=s['collector'];b=s['binding'];e=c['expected']
        p=b['primary_pointer']if b else None
        # The active/no-pending code-hook fast path need not see free().
        # Check liveness before any terminal flush/HP dereference. With the
        # source-pinned monotone allocator, a freed pointer cannot be reused
        # within this pass; cold restore replaces allocator AND sidecar state.
        allocation=self.o.allocations.get(p)if p else None
        freed=getattr(self.o,'freed_allocations',None)
        live=(type(allocation)is int and allocation>=0x188 and type(freed)is dict and p not in freed)
        lineage=bool(b and e and c['binding_verified']is True and
            c['dead_seen']is False and type(b['generation'])is int and b['generation']==1 and
            b['source_Card_pointer']==e['source_Card_pointer']and
            b['original_up_vector_slot']==e['position']and b['owner_player']==c['up_owner'])
        actual_owner=actual_card_id=None
        if live:
            self.flush_host_return()
            actual_owner=self.o.read64(p)
            actual_card_id=self.o.read32(p+0x48)
        identity=bool(lineage and live and actual_owner==b['owner_player']and actual_card_id==e['source_Card_id'])
        guard={'allocation_live':live,'allocation_bytes':allocation,
            'bound_lineage_and_generation_equal':lineage,'owner_CardID_equal':identity,
            'observed_owner':actual_owner,'observed_CardID':actual_card_id}
        L.raw_event(s,'terminal_original_primary_binding_guard',**guard)
        if not live:L.issue(s,'original_primary_allocation_not_live_at_terminal')
        if not lineage:L.issue(s,'original_primary_bound_lineage_not_equal_at_terminal')
        if live and lineage and not identity:L.issue(s,'original_primary_owner_or_CardID_not_equal_at_terminal')
        if not identity:
            c['captured_terminal_HP']=None
            self._persist('primary_HP_terminal_binding_unclosed_raw')
            return {'ledger':deepcopy(s),'terminal_HP':None,'source_complete':False}
        self._open();c['captured_terminal_HP']=self.o.read32(p+0x84,signed=True)
        if c['stack']:L.issue(s,'unclosed_primary_API_stack_at_terminal')
        L.raw_event(s,'original_terminal_window_unsealed',HP=c['captured_terminal_HP'])
        self._persist('primary_HP_complete_raw_before_any_projection')
        return {'ledger':deepcopy(s),'terminal_HP':c['captured_terminal_HP'],'source_complete':True}


def project_completed(raw,*,whole_CP_equal,source_pins_current,raw_saved_before_projection):
    s=deepcopy(raw['ledger'])
    seal={k:True for k in L.SEAL_KEYS};seal.update(profile=L.PROFILE,
       binding_from_original_ctor_and_start_verified=s['collector']['binding_verified'],
       source_pins_current=source_pins_current,whole_cold_CP_equal=whole_CP_equal,
       raw_saved_before_projection=raw_saved_before_projection,
       all_host_writes_notified=s['collector']['host_channel_installed'],
       original_terminal=raw['source_complete'],no_lost_events=not s['pending'])
    if raw['terminal_HP']is None:return {'status':'Unknown','certified_selected_primary_available_HP_damage':None,'reason':'no_original_primary_terminal'}
    L.finish_combat(s,hp_word=raw['terminal_HP'].to_bytes(4,'little',signed=True),coverage_seal=seal)
    answer=L.project(s)
    amount=answer['conditional_selected_domain_available_HP_damage']
    return {'kind':'experimental_Guild1101_primary_HP_full_write_measurement_v1',
       'status':'source_and_native_coverage_closed_selected_positive_domain'if amount is not None else'Unknown',
       'certified_selected_primary_available_HP_damage':amount,'host_projection':answer,
       'scope':'Original primary pointer; positive monotone source damage only; not all modes or server gross/score.',
       'old_metrics_None_unchanged':True,'server_gross':None,'server_score':None}
