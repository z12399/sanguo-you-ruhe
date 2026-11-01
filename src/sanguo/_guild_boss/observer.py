"""Read-only Guild observers. No native imports, guest writes, calls or RNG.

Borrowed LR/SP invocation pairing and full method-range identity from the frozen
H1 generic observer, without its HP-case points, input, oracle or success tests.
All checkpointed mutable observations live on the battle object.
"""
from copy import deepcopy
from hashlib import sha256
from .runtime import Gate
from .scenario import need

STATE='guild_readonly_state'
APIS={0x9DD05C:'receiveDamage',0x9DD2B0:'receiveDivineDamage',0x9DD3A8:'receiveHeal',
      0x9DE938:'attackChange',0x9DE94C:'hpMaxChange',0x9DE9B4:'attackChangeTo',
      0x9DE9C0:'hpChangeTo',0x9DEDA4:'resetAttribute',0x9DBB28:'resetSkillPhase',
      0x9DBBA8:'resetSpecificSkillPhase',0xA0B6EC:'wallDamage',
      0x9DD684:'receiveNormalDamage',0x9DD1B8:'receiveDamagePercent',
      0x9DE9E0:'beginReceiveAffliction',0x9DD810:'checkCanBeMagic'}
CODE_POINTS={0x9DEBB8:'magicgate_empty_vector_call',0x9DEB18:'magicgate_loop_call',
             0x9DEBF8:'property_empty_branch',0x9DEB58:'property_loop_branch',0x9DECA8:'property_direct_branch'}
EXTRAS={0x9D8E68:'type17_logic',0x9DF8B4:'type17_card',0xA0A2DC:'conjure_producer',
        0xA0AC08:'dieCard',0xA0A3FC:'dieConjureCard',0x9D8AC8:'execDestroyConjureCard'}
STORE_SOURCE={0x9DD0B8:'card_damage_subtract',0x9DD0E0:'card_damage_correction',
              0x9DD19C:'card_damage_correction',0xA0B754:'wall_damage_subtract',
              0xA0B764:'wall_damage_correction',0x9DEE70:'setup_clamp',0x9D8DC4:'terminal_tracked_copy'}
ZONES={'deck':0x08,'hand':0x38,'field':0x68,'grave':0x98}


def signed32(x):
    x&=0xffffffff
    return x-(1<<32)if x&(1<<31)else x


def empty_state():
    return {'active':False,'next_id':1,'step':-1,'phase_label':'cold',
            'events':[],'curve':[],'frames':[],'pending_stores':[],
            'registry':{},'by_pointer':{},'players':{},'originals':{'down':[],'up':[]},
            'primary_pointer':None,'initial_bound':False,'original_events_seen':0,
            'journal_cursor':0,'last_zones':{},'coverage_unknown':[],'watch_index':{}}


class Observer:
    def __init__(self,battle,inventory,gate,options=None):
        self.battle=battle;self.oracle=battle.oracle;self.gate=gate;self.options=deepcopy(options or {});self.primary_hp_tap=None
        need(not self.options,'observer_options_not_yet_supported_no_silent_ignored_flags')
        setattr(battle,STATE,empty_state());self.hooks=set();self.skill_entries={};self.method_ranges=[]
        for row in inventory['classes']:
            for method in row['methods']:
                va=int(method['va'],16)
                self.method_ranges.append({'va':va,'end':va+method['size_bytes'],'method':method['name'],'prototype':row['prototype']})
                if '::exec('in method['name']or '::onTrigger('in method['name']:
                    need(va not in self.skill_entries,'unique_original_skill_entry_VA')
                    self.skill_entries[va]={'method':method['name'],'prototype':row['prototype']}
        need(len(self.skill_entries)==173,'full173_exec_onTrigger_inventory_required')
        for va in sorted(set(self.skill_entries)|set(APIS)|set(EXTRAS)|set(CODE_POINTS)):self._hook(self.oracle.BASE+va)
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_MEM_WRITE,self._memory)

    @property
    def state(self):return getattr(self.battle,STATE)
    @property
    def originals(self):return deepcopy(self.state['originals'])
    def reg(self,name):return self.oracle.uc.reg_read(getattr(self.oracle.regs,'UC_ARM64_REG_'+name))
    def set_step(self,index,phase=None):
        self.state['step']=index
        if phase is not None:self.state['phase_label']=phase
    def _guard(self):
        self.gate.check()
        b=self.battle;s=self.state
        n=sum(b.effect_entries.values())+len(b.skill_emissions)+len(b.damage_entries)+len(b.strategy_emissions)
        delta=n-s['original_events_seen'];s['original_events_seen']=n
        if delta>0:self.gate.events+=delta;self.gate.check()
    def emit(self,kind,**value):
        self._guard();self.gate.event();s=self.state
        logic=self.battle.logic;turn=self.oracle.read32(logic+0x28,signed=True)if logic else None
        row={'id':s['next_id'],'kind':kind,'step':s['step'],'turn_internal':turn,
             'UI_round':(turn+1)//2 if turn is not None else None,'phase_label':s['phase_label'],**value}
        s['next_id']+=1;s['events'].append(row)
        if self.primary_hp_tap is not None:self.primary_hp_tap.original_event(row)
        return row
    def _hook(self,address):
        if address in self.hooks:return
        need(len(self.hooks)<16384,'bounded_readonly_hook_addresses')
        self.hooks.add(address)
        self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE,self._visit,begin=address,end=address)
    def _freed(self,p):return p in self.oracle.freed_allocations and p not in self.oracle.allocations
    def identity_for(self,pointer):
        if not pointer:return None
        key=hex(pointer);s=self.state
        if key not in s['by_pointer']:
            name='guest-card-'+str(len(s['by_pointer'])+1).zfill(4)
            owner=self.oracle.read64(pointer)
            side=next((k for k,v in s['players'].items()if v==owner),None)
            role='enemy_spawn'if side=='up'else'friendly_spawn'if side=='down'else'owner_unknown'
            s['by_pointer'][key]=name
            s['registry'][name]={'pointer':pointer,'kind':'card','role':role,'origin_side':side,'initial':None,'last':None}
            s['watch_index'][pointer+0x84]=name
        return s['by_pointer'][key]
    def card(self,pointer):
        if not pointer:return None
        name=self.identity_for(pointer);r=self.state['registry'][name]
        if self._freed(pointer):return {'instance':name,'allocation_freed':True,'last_observed':deepcopy(r['last'])}
        o=self.oracle;owner=o.read64(pointer);a=o.read32(pointer+0x78,signed=True);temp=o.read32(pointer+0x80,signed=True)
        no_passive=o.read64(pointer+0x148)
        side=next((k for k,v in self.state['players'].items()if v==owner),None)
        if r['origin_side']is None and side is not None:
            r['origin_side']=side
            if r['role']=='owner_unknown':r['role']='enemy_spawn'if side=='up'else'friendly_spawn'
        value={'instance':name,'card_id':o.read32(pointer+0x48),'owner_player':hex(owner),
               'owner_side':side,
               'position':o.read32(pointer+0x10,signed=True),'state':o.read32(pointer+0x94,signed=True),
               'hp':o.read32(pointer+0x84,signed=True),'max_hp':o.read32(pointer+0x8c,signed=True),'hp_base':o.read32(pointer+0x88,signed=True),
               'attack_stored':a,'attack_one_turn':temp,'attack_total':signed32(a+temp),'attack_base':o.read32(pointer+0x7c,signed=True),
               'remaining_wait':o.read32(pointer+0x70,signed=True),'base_wait':o.read32(pointer+0x90,signed=True),
               'NoPassive_value':o.read32(no_passive+8,signed=True)if no_passive else None,
               'is_conjure_source_pointer':hex(o.read64(pointer+8)),'allocation_freed':False}
        if r['initial']is None:r['initial']=deepcopy(value)
        r['last']=deepcopy(value);return value
    def wall(self,pointer):
        side=next((k for k,v in self.state['players'].items()if v==pointer),None)
        return {'instance':('wall-'+side)if side else'wall-owner-unknown','owner_side':side,
                'hp':self.oracle.read32(pointer+0x1b8,signed=True),'damage_rate':self.oracle.read32(pointer+0x1c0,signed=True)}
    def skill(self,pointer):
        o=self.oracle;config=o.read64(pointer+0x30);owner=o.read64(pointer+0x38)
        return {'instance':hex(pointer),'skill_id':o.read32(config+0x48)if config else None,
                'prototype':o.read32(pointer+8,signed=True),'counter':o.read32(pointer+0x10,signed=True),
                'owner':self.card(owner),'active_byte_raw':o.uc.mem_read(pointer+0x88,1)[0],
                'executed_byte_raw':o.uc.mem_read(pointer+0x89,1)[0]}
    def contexts(self):return [deepcopy(f['skill'])for f in self.state['frames']if f['kind']=='skill']
    def direct_caller(self):
        site=self.reg('LR')-self.oracle.BASE-4
        matches=[m for m in self.method_ranges if m['va']<=site<m['end']]
        if len(matches)!=1:return {'method':None,'prototype':None,'skill_id':None,'reason':'unknown_direct_method; outer stack is context only'}
        m=matches[0];frame=next((f for f in reversed(self.state['frames'])if f['kind']=='skill'and f['va']==m['va']),None)
        return {'method':m['method'],'prototype':m['prototype'],'skill_id':frame['skill']['skill_id']if frame else None,
                'reason':'exact method range; SkillID only matching guest entry'}
    def _push(self,frame):
        need(len(self.state['frames'])<512,'bounded_invocation_frames')
        frame.update(return_pc=self.reg('LR'),entry_sp=self.reg('SP'))
        self.state['frames'].append(frame);self._hook(frame['return_pc'])
    def _flush_stores(self,address):
        remaining=[]
        for p in self.state['pending_stores']:
            if p['next_pc']!=address:remaining.append(p);continue
            after=self.oracle.read32(p['HP_address'],signed=True)
            self.emit('hp_store',target_instance=p['target_instance'],hp_before=p['hp_before'],hp_after=after,
                      writer_pc=p['writer_pc'],store_size=p['size'],store_address=hex(p['address']),
                      source_store_kind=p['source_store_kind'],base_api_entry_id=p['base_api_entry_id'],
                      divine_parent_api_entry_id=p['divine_parent_api_entry_id'],caller_context=p['caller_context'])
        self.state['pending_stores']=remaining
    def _return(self,address):
        sp=self.reg('SP');s=self.state
        while s['frames']and(s['frames'][-1]['return_pc'],s['frames'][-1]['entry_sp'])==(address,sp):
            f=s['frames'].pop()
            if f['kind']=='api':
                after=self.wall(f['target'])if f['api']=='wallDamage'else self.card(f['target'])
                hp_delta=after['hp']-f['before']['hp']if 'hp'in after and 'hp'in f['before']else None
                self.emit('api_return',entry_id=f['event_id'],api=f['api'],target_after=after,
                          HP_delta=hp_delta,
                          native_return_signed32=signed32(self.reg('W0'))if f['api']in {'receiveDamage','receiveDivineDamage','wallDamage','receiveNormalDamage','receiveDamagePercent'}else None,
                          native_return_bool=bool(self.reg('W0')&1)if f['api']=='checkCanBeMagic'else None,
                          W0_signed32_raw=signed32(self.reg('W0')),X0_raw=hex(self.reg('X0')),
                          caller_resolution=f['caller_resolution'],caller_lr=hex(f['return_pc']))
            elif f['kind']=='skill':self.emit('skill_return',entry_id=f['event_id'],skill_before=f['skill'],skill_after=self.skill(f['pointer']))
            elif f['kind']=='conjure_producer':
                new=self.reg('X0');self.discover_zones()
                self.emit('conjure_producer_return',entry_id=f['event_id'],return_X0_raw=hex(new),
                          new_card=self.card(new)if new else None,player=f['player'],source_card=f['source_card'],
                          zones_after=self.zone_presence(),return_contract='source-confirmed64bit BattleCard*/null, never W0')
            else:self.emit('extra_return',entry_id=f['event_id'],name=f['kind'],W0_raw=signed32(self.reg('W0')),
                           semantics='raw ABI value; no generic effect/cause inference')
    def flush_host_return(self):
        if self.primary_hp_tap is not None:self.primary_hp_tap.flush_host_return()
        if not self.state['active']:return
        address=self.reg('PC');self._flush_stores(address);self._return(address)
        need(not self.state['pending_stores'],'pending_HP_store_after_original_host_call')
        need(not self.state['frames'],'unclosed_original_invocation_after_host_call')
    def _visit(self,machine,address,size,context):
        if not self.state['active']:return
        self._guard();self._flush_stores(address);self._return(address)
        va=address-self.oracle.BASE
        if va in self.skill_entries:
            p=self.reg('X0');value=self.skill(p)
            e=self.emit('skill_entry',method=self.skill_entries[va]['method'],skill=value,caller_lr=hex(self.reg('LR')),
                        argument_X1_raw=hex(self.reg('X1')),parent_skill_stack=self.contexts())
            self._push({'kind':'skill','event_id':e['id'],'pointer':p,'skill':value,'va':va})
        elif va in APIS:
            api=APIS[va];p=self.reg('X0');before=self.wall(p)if api=='wallDamage'else self.card(p)
            numeric=api in {'receiveDamage','receiveDivineDamage','receiveHeal','attackChange','hpMaxChange','attackChangeTo','hpChangeTo','wallDamage'}
            caller=self.direct_caller()
            request=signed32(self.reg('W2'))if api=='receiveNormalDamage'else signed32(self.reg('W1'))if numeric else None
            e=self.emit('api_entry',api=api,target_before=before,request_signed32=request,
                        raw_arguments={'X1':hex(self.reg('X1')),'X2':hex(self.reg('X2')),'X3':hex(self.reg('X3')),
                                       'W1':signed32(self.reg('W1')),'W2':signed32(self.reg('W2')),'W3':signed32(self.reg('W3')),'W4':signed32(self.reg('W4'))},
                        caller_lr=hex(self.reg('LR')),caller_resolution=caller,parent_skill_stack=self.contexts(),
                        parent_API_stack=[{'entry_id':f['event_id'],'api':f['api']}for f in self.state['frames']if f['kind']=='api'],
                        source_argument_X2_raw=hex(self.reg('X2'))if api=='receiveDivineDamage'else None)
            self._push({'kind':'api','event_id':e['id'],'api':api,'target':p,'before':before,'caller_resolution':caller})
        elif va in CODE_POINTS:
            self.emit('source_codepoint',name=CODE_POINTS[va],PC=hex(va),
                      X_registers={str(i):hex(self.reg('X'+str(i)))for i in range(29)},NZCV_raw=self.reg('NZCV'),
                      parent_skill_stack=self.contexts(),api_frames=[f['event_id']for f in self.state['frames']if f['kind']=='api'])
        elif va in EXTRAS:
            name=EXTRAS[va]
            if name=='conjure_producer':
                player,raw,source=self.reg('X0'),self.reg('X1'),self.reg('X2')
                e=self.emit('conjure_producer_entry',player=hex(player),input_Card_pointer=hex(raw),
                            input_Card_id=self.oracle.read32(raw+8)if raw else None,source_card=self.card(source)if source else None,
                            bool_argument_W3=bool(self.reg('W3')&1),caller_lr=hex(self.reg('LR')),
                            caller_resolution=self.direct_caller(),parent_skill_stack=self.contexts(),zones_before=self.zone_presence())
                self._push({'kind':name,'event_id':e['id'],'player':hex(player),'source_card':self.card(source)if source else None})
            else:
                e=self.emit('extra_entry',name=name,X0_raw=hex(self.reg('X0')),X1_raw=hex(self.reg('X1')),X2_raw=hex(self.reg('X2')),
                            W3_signed32=signed32(self.reg('W3')),caller_lr=hex(self.reg('LR')),parent_skill_stack=self.contexts())
                self._push({'kind':name,'event_id':e['id']})
    def _memory(self,machine,access,address,size,value,context):
        if self.primary_hp_tap is not None:self.primary_hp_tap.guest_memory(machine,access,address,size,value,context)
        s=self.state
        if not s['active']:return
        pc=self.reg('PC');va=pc-self.oracle.BASE
        # Every native HP field is4-byte aligned; instruction stores are small.
        # Indexed overlap lookup avoids scanning all cards for every stack write.
        watches=[(s['watch_index'][a],a)for a in range(address&~3,(address+size+3)&~3,4)if a in s['watch_index']]
        for name,hp in watches:
            if name in s['registry']and self._freed(s['registry'][name]['pointer']):continue
            if address>=hp+4 or address+size<=hp:continue
            base=next((f for f in reversed(s['frames'])if f['kind']=='api'and f['api']in {'receiveDamage','wallDamage'}and f['before']['instance']==name),None)
            divine=next((f for f in reversed(s['frames'])if f['kind']=='api'and f['api']=='receiveDivineDamage'and f['before']['instance']==name),None)
            s['pending_stores'].append({'next_pc':pc+4,'HP_address':hp,'target_instance':name,
                'hp_before':self.oracle.read32(hp,signed=True),'writer_pc':hex(va),'address':address,'size':size,
                'source_store_kind':STORE_SOURCE.get(va,'other_native_writer'),
                'base_api_entry_id':base['event_id']if base else None,'divine_parent_api_entry_id':divine['event_id']if divine else None,
                'caller_context':self.contexts()})
            self._hook(pc+4)
    def bind_originals(self,down,up,players,primary_position=0):
        s=self.state;need(not s['initial_bound'],'bind_originals_once_after_restore')
        s['players']=dict(players);s['originals']={'down':list(down),'up':list(up)};s['primary_pointer']=up[primary_position]
        for side,p in players.items():s['watch_index'][p+0x1b8]='wall-'+side
        s['watch_index'][self.battle.logic+0x2c]='logic-tracked-HP'
        for side,rows in [('down',down),('up',up)]:
            for p in rows:
                name=self.identity_for(p);r=s['registry'][name]
                r['role']='primary'if p==s['primary_pointer']else'add'if side=='up'else'friendly_original'
                r['origin_side']=side;self.card(p)
        s['initial_bound']=True;s['active']=True
        if self.primary_hp_tap is not None:self.primary_hp_tap.verify_binding(up,players,primary_position)
        self.emit('original_bind',primary_instance=self.identity_for(s['primary_pointer']),originals={k:[self.identity_for(p)for p in v]for k,v in s['originals'].items()})
    def zone_presence(self):
        out={}
        for side,p in self.state['players'].items():
            for zone,offset in ZONES.items():
                for index,c in enumerate(self.battle._pointer_deque(p+offset)):
                    if c:out.setdefault(self.identity_for(c),[]).append({'side':side,'zone':zone,'slot':index})
        return out
    def discover_zones(self):
        current=self.zone_presence()
        for name,zones in current.items():self.card(self.state['registry'][name]['pointer'])
        old=self.state['last_zones']
        for name in sorted(set(old)|set(current)):
            if old.get(name)!=current.get(name):self.emit('zone_change',instance=name,before=old.get(name,[]),after=current.get(name,[]),cause=None)
        self.state['last_zones']=deepcopy(current);return current
    def capture_curve(self,force=False):
        self._guard();self.discover_zones();s=self.state;o=self.oracle;logic=self.battle.logic
        turn=o.read32(logic+0x28,signed=True)
        row={'step':s['step'],'turn_internal':turn,'UI_round':(turn+1)//2,'phase':o.read32(logic+0x20,signed=True),
             'logic_tracked_HP':o.read32(logic+0x2c,signed=True),'cards':[self.card(r['pointer'])for r in s['registry'].values()],
             'walls':{k:self.wall(p)for k,p in s['players'].items()},'zone_presence':deepcopy(s['last_zones']),
             'queue_counts':{'passive':o.read64(logic+0x58),'passive_cleanup':o.read64(logic+0x70),'summon':o.read64(logic+0x88)}}
        s['curve'].append(row);return row
    def snapshot(self):return deepcopy(self.state)


def export_initial_instances(engine,observer):
    return {'down':list(observer.state['originals']['down']),'up':list(observer.state['originals']['up']),
            'primary':observer.state['primary_pointer'],'players':dict(observer.state['players'])}
