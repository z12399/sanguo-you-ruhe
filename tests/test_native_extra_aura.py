"""Configured aura callers only; all PC hooks observe and never write VM state."""
from collections import Counter
from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.game_catalog import GameCatalog
from sanguo.native_battle import NativeBattle
from sanguo.native_runner import NativeScenarioError, validate_scenario

ROOT=Path(__file__).resolve().parents[1]
FIXTURE_PATH=ROOT/'models/native-extra-aura-0433-v1.json'
FIXTURE=json.loads(FIXTURE_PATH.read_text(encoding='utf-8'))


def install_observer(battle):
    battle.aura_events=[]
    battle.aura_pending=[]
    battle.aura_aliases={}
    battle.aura_skill_aliases={}
    battle.aura_stage='initialization'
    battle.aura_step=None
    oracle=battle.oracle

    def reg(machine,n):
        return machine.reg_read(getattr(oracle.regs,'UC_ARM64_REG_X'+str(n)))

    def signed(value):
        value&=0xffffffff
        return value if value<1<<31 else value-(1<<32)

    def alias(pointer,skills=False):
        if not pointer:return None
        values=battle.aura_skill_aliases if skills else battle.aura_aliases
        if pointer not in values:values[pointer]=('skill-'if skills else'instance-')+str(len(values)+1)
        return values[pointer]

    def skill_info(pointer):
        if not pointer:return None
        config=oracle.read64(pointer+0x30)
        return {'instance':alias(pointer,True),'id':oracle.read32(config+0x48,signed=True)if config else None,
            'prototype':oracle.read32(pointer+8,signed=True),'summon':bool(oracle.uc.mem_read(pointer+0x15,1)[0]),
            'aura_source_card_id':oracle.read32(pointer+0x18,signed=True)}

    def view(pointer):
        begin,end=oracle.read64(pointer+0xb8),oracle.read64(pointer+0xc0)
        if end<begin or(end-begin)%8 or(end-begin)//8>FIXTURE['budgets']['skill_vector_items']:
            raise AssertionError('Observer skill-vector budget/integrity')
        current=oracle.read64(pointer+0xe8)
        inside=bool(begin and begin<=current<end and(current-begin)%8==0)
        return {'instance':alias(pointer),'card_id':oracle.read32(pointer+0x48,signed=True),
            'state':oracle.read32(pointer+0x94,signed=True),'country':oracle.read32(pointer+0x64,signed=True),
            'female':bool(oracle.uc.mem_read(pointer+0xb2,1)[0]),
            'hp':oracle.read32(pointer+0x84,signed=True),'hp_base':oracle.read32(pointer+0x88,signed=True),
            'max_hp':oracle.read32(pointer+0x8c,signed=True),
            'skills':[skill_info(oracle.read64(p))for p in range(begin,end,8)],
            'current_iterator_is_null':current==0,'current_iterator_in_vector':inside,
            'current_iterator_index':(current-begin)//8 if inside else None,
            'current_skill':skill_info(oracle.read64(current))if inside else None}

    def emit(kind,**fields):
        if len(battle.aura_events)>=FIXTURE['budgets']['observer_events']:raise AssertionError('Observer event budget')
        battle.aura_events.append({'kind':kind,'stage':battle.aura_stage,'step':battle.aura_step,**fields})

    def birth(machine,pc,size,context):emit('birth_constructor_complete',card=view(reg(machine,19)))
    def reset_before(machine,pc,size,context):
        pointer=reg(machine,0)
        battle.aura_pending.append(('reset',pointer))
        emit('reset_attribute_entry',card=view(pointer),flag=bool(reg(machine,1)&1),caller_va=hex(reg(machine,30)-oracle.BASE))
    def reset_end(machine,pc,size,context):
        kind,pointer=battle.aura_pending.pop();assert kind=='reset'
        emit('reset_attribute_return',card=view(pointer))
    def field(machine,pc,size,context):emit('on_goto_field',card=view(reg(machine,0)))
    def check_aura(machine,pc,size,context):emit('check_aura_new_member',card=view(reg(machine,1)),caller_va=hex(reg(machine,30)-oracle.BASE))
    def helper(machine,pc,size,context):
        pointer,vector=reg(machine,0),reg(machine,1)
        begin,end=oracle.read64(vector),oracle.read64(vector+8)
        assert end>=begin and(end-begin)%4==0 and(end-begin)//4<=512
        requested=[oracle.read32(p,signed=True)for p in range(begin,end,4)]
        battle.aura_pending.append(('aura',pointer))
        emit('init_extra_aura_entry',card=view(pointer),requested_ids=requested,
             source_card_id=signed(reg(machine,2)),caller_va=hex(reg(machine,30)-oracle.BASE))
    def helper_end(machine,pc,size,context):
        kind,pointer=battle.aura_pending.pop();assert kind=='aura'
        emit('init_extra_aura_return',card=view(pointer))
    def aura_entry(kind):
        def callback(machine,pc,size,context):
            skill=reg(machine,0)
            emit(kind,skill=skill_info(skill),owner=view(oracle.read64(skill+0x38)))
        return callback
    def probability(machine,pc,size,context):
        emit('aura311_probability',draw=signed(reg(machine,0)),threshold=signed(reg(machine,20)),
             skill=skill_info(reg(machine,19)))
    def member(kind):
        def callback(machine,pc,size,context):
            pointer=reg(machine,0)
            emit(kind,skill=skill_info(pointer),owner=view(oracle.read64(pointer+0x38)),
                 card=view(reg(machine,1)),caller_va=hex(reg(machine,30)-oracle.BASE))
        return callback
    def shield_exec(machine,pc,size,context):
        pointer=reg(machine,0)
        info=skill_info(pointer)
        if info['id']==2664:
            emit('configured_80_exec',skill=info,owner=view(oracle.read64(pointer+0x38)),
                 caller_va=hex(reg(machine,30)-oracle.BASE))
    def aura_add(machine,pc,size,context):
        skill=reg(machine,1)
        if skill and oracle.read32(skill+8)in(304,311):emit('native_aura_registered',skill=skill_info(skill),owner=view(oracle.read64(skill+0x38)))

    hooks=[(0x9DAA34,birth),(0x9DEDA4,reset_before),(0x9DEE80,reset_end),
        (0x9DDFA4,field),(0xA09F70,check_aura),(0x9DB7B8,helper),(0x9DB938,helper_end),
        (0xA01E4C,aura_entry('configured_304_exec')),(0xA05840,aura_entry('configured_311_exec')),
        (0xA0588C,probability),(0xA10718,aura_add),
        (0xA0223C,member('aura304_on_trigger_new_member')),
        (0xA059E4,member('aura311_on_trigger_new_member')),(0x9F339C,shield_exec)]
    # Observe the true effect-class entry and distinct copied skill instances.
    # Two exec entries alone do not claim a doubled final shield magnitude.
    for va,callback in hooks:oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE,callback,begin=oracle.BASE+va,end=oracle.BASE+va)
    battle.aura_view=view


class DefinitionTests(unittest.TestCase):
    def test_complete_original_skill_vectors_and_typed_params(self):
        for profile in FIXTURE['profiles']:
            catalog=GameCatalog(profile['manifest'],repo_root=ROOT)
            self.assertEqual(catalog.provenance['manifest_sha256'],profile['manifest_sha256'])
            for sid,proto,params in [(3471,304,[3476,0,1]),(3476,338,[1,0]),(2379,311,[75]),(2664,80,[100,1500,5,0])]:
                row=catalog.skills[str(sid)]
                self.assertEqual(int(row['attributes']['Prototype']),proto)
                self.assertEqual([int(n['attributes']['Value'])for n in row['children']],params)
            self.assertEqual(catalog.skills['2664']['attributes']['Summon'],'1')
            self.assertEqual(FIXTURE['initial_extra_skill_ids'],[])

    def test_initial_nonempty_extra_skill_guard_is_still_blocked(self):
        card={'card_id':158,'level':1,'stars':1,'inscription_skill_id':0,'rune_skill_id':0,'skin_id':0}
        side={'wall_hp':1000,'cards':[card],'extra_cards':[],'extra_skill_ids':[],'strategy':None}
        value={'id':'explicit-empty-extra-control','domain':'hypothesis','input_source':'synthetic mechanism fixture',
            'configuration':{'manifest':FIXTURE['profiles'][0]['manifest'],'sha256':FIXTURE['profiles'][0]['manifest_sha256']},
            'random_tape':[1],'max_native_turns':14,'max_steps':1200,'sides':{'down':deepcopy(side),'up':deepcopy(side)}}
        validate_scenario(value)
        for side_name in ('down','up'):
            bad=deepcopy(value);bad['sides'][side_name]['extra_skill_ids']=[3476]
            with self.assertRaisesRegex(NativeScenarioError,'current-skill iterator'):validate_scenario(bad)


@unittest.skipUnless(os.environ.get('SANGUO_NATIVE_LIBRARY')and importlib.util.find_spec('unicorn')and importlib.util.find_spec('elftools'),'Explicit frozen ELF/dependencies required')
class NativeExtraAuraTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=Path(os.environ['SANGUO_EXTRA_AURA_CAPTURE'])if os.environ.get('SANGUO_EXTRA_AURA_CAPTURE')else None
        if cls.output:cls.output.mkdir(parents=True,exist_ok=False)
        cls.sessions=[]
        for profile in FIXTURE['profiles']:
            battle=NativeBattle(os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=profile['manifest'])
            battle.load_combat_config();install_observer(battle)
            cls.sessions.append((profile,battle,battle.checkpoint()))
            cls.capture('configuration-'+profile['name'],{'fixture_sha256':sha256(FIXTURE_PATH.read_bytes()).hexdigest(),
                'test_source_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'receipt':battle.receipt()})

    @classmethod
    def capture(cls,name,value):
        if cls.output:
            raw=(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
            with(cls.output/(name+'.json.gz')).open('xb')as file:file.write(gzip.compress(raw,mtime=0))

    def setup_case(self,battle,point,case):
        battle.restore(point)
        down=[battle.create_card(cid,FIXTURE['down_level'],FIXTURE['down_stars'],**FIXTURE['equipment'])for cid in case['down_ids']]
        up=[battle.create_card(cid,FIXTURE['enemy']['level'],FIXTURE['enemy']['stars'],**FIXTURE['equipment'])for cid in FIXTURE['enemy']['ids']]
        battle.initialize_battle(down,up,tape=bytes(case['tape']),max_turns=FIXTURE['max_native_turns'],
            wall_hp=tuple(FIXTURE['wall_hp']),strategies=(None,None),extra_skills=((),()),extra_cards=((),()))
        birth=[e for e in battle.aura_events if e['kind']=='birth_constructor_complete']
        self.assertEqual([e['card']['card_id']for e in birth],case['down_ids']+FIXTURE['enemy']['ids'])
        for e in birth:
            row=e['card'];self.assertTrue(row['current_iterator_is_null']);self.assertTrue(row['skills'])
            expected=FIXTURE['configured_sources'][battle.provider.status=='observed_cache_candidate'and'cache_candidate'or'packaged']['cards'][str(row['card_id'])]['skill_groups']['Skills_1']
            self.assertEqual(Counter(s['id']for s in row['skills']if s),Counter(int(s['skill_id'])for s in expected))
        battle.aura_stage='autonomous_normal_draw_entry'

    def automatic(self,battle):
        snapshots=[]
        for step in range(FIXTURE['budgets']['microsteps']+1):
            snapshot=battle.battle_snapshot();snapshots.append(snapshot)
            if snapshot['battle_end']:
                self.assertFalse(battle.aura_pending);self.assertIsNone(battle.failure)
                return{'status':'native_battle_end','microsteps':step,'snapshots':snapshots,
                    'events':deepcopy(battle.aura_events),'observations':{'skill_emissions':deepcopy(battle.skill_emissions),
                    'effect_entries':deepcopy(battle.effect_entries),'damage_entries':deepcopy(battle.damage_entries)}}
            if step==FIXTURE['budgets']['microsteps']:self.fail('Explicit extra-aura microstep budget exceeded')
            battle.aura_step=step;battle.step()

    def assert_case(self,result,case):
        events=result['events'];family=case['family'];target=case['target_id'];source=case['source_id']
        self.assertTrue(any(e['kind']==f'configured_{family}_exec'and e['owner']['card_id']==source for e in events))
        self.assertTrue(any(e['kind']=='on_goto_field'and e['card']['card_id']==target for e in events))
        pairs=[]
        pending=[]
        for index,e in enumerate(events):
            if e['kind']=='init_extra_aura_entry':pending.append((index,e))
            elif e['kind']=='init_extra_aura_return':
                before_index,before=pending.pop()
                if before['requested_ids']:
                    self.assertTrue(before['card']['current_iterator_in_vector'])
                    self.assertTrue(e['card']['current_iterator_in_vector'])
                    self.assertEqual(before['card']['current_skill']['instance'],e['card']['current_skill']['instance'])
                    self.assertEqual(Counter(s['id']for s in e['card']['skills']if s),
                        Counter(s['id']for s in before['card']['skills']if s)+Counter(before['requested_ids']))
                if before['card']['card_id']==target and before['source_card_id']==source:
                    pairs.append((before_index,before,e))
        matching=[p for p in pairs if p[1]['requested_ids']==case['expected_append']and p[1]['requested_ids']]
        if case['expected_append']:
            self.assertTrue(matching,'Expected real caller did not append the configured SkillIDs')
            index,before,after=matching[0]
            self.assertEqual(before['caller_va'],case['expected_caller'])
            prior=[e for e in events[:index]if e['kind']=='reset_attribute_return'and e['card']['instance']==before['card']['instance']]
            self.assertTrue(prior);self.assertTrue(prior[0]['card']['current_iterator_in_vector'])
        else:self.assertFalse([p for p in pairs if p[1]['requested_ids']])
        if family==311:
            probability=next(e for e in events if e['kind']=='aura311_probability')
            self.assertEqual((probability['draw'],probability['threshold']),(case['expected_probability_draw'],75))
            executed=[e for e in events if e['kind']=='configured_80_exec'and e['owner']['card_id']==target]
            self.assertEqual(len(executed),case['expected_first_summon_execs'])
            self.assertEqual(len({e['skill']['instance']for e in executed}),case['expected_first_summon_execs'])
            emitted=[e for e in result['observations']['skill_emissions']if e['skill_id']==2664 and e['source_card_id']==target]
            self.assertEqual(len(emitted),case['expected_first_summon_execs'])
        if case['expected_caller']in('0xa0231c','0xa05a94')or case['name']=='aura304_new_female_rejected':
            self.assertTrue(any(e['kind']==f'aura{family}_on_trigger_new_member'and e['card']['card_id']==target for e in events))
        return {'case':case['name'],'observed_target_appends':[p[1]for p in pairs],
            'first_expected_append':matching[0][1]if matching else None,'microsteps':result['microsteps']}

    def test_configured_runtime_aura_callers_and_rejection_branches(self):
        for profile,battle,point in self.sessions:
            rows=[]
            for case in FIXTURE['cases']:
                with self.subTest(profile=profile['name'],case=case['name']):
                    try:
                        self.setup_case(battle,point,case);result=self.automatic(battle)
                        self.capture('raw-'+profile['name']+'-'+case['name'],{'status':'captured_before_verdict','input':case,'run':result,'receipt':battle.receipt()})
                        rows.append(self.assert_case(result,case))
                    except Exception as exc:
                        self.capture('failure-'+profile['name']+'-'+case['name'],{'status':'failed_not_usable_result','input':case,
                            'error':str(exc),'events':battle.aura_events,'receipt':battle.receipt()})
                        raise
            self.capture('verdict-'+profile['name'],{'status':'passed','cases':rows})

    def test_checkpoint_replays_one_real_aura_case(self):
        profile,battle,point=self.sessions[0]
        case=next(c for c in FIXTURE['cases']if c['name']=='aura311_summon_copy_success')
        self.setup_case(battle,point,case);saved=battle.checkpoint()
        first=self.automatic(battle);self.assert_case(first,case)
        battle.restore(saved);second=self.automatic(battle);self.assert_case(second,case)
        self.assertEqual(first,second)
        self.capture('checkpoint-'+profile['name'],{'status':'passed','first':first,'second':second,
            'compared':'snapshots and complete saved PC observer events/emissions','whole_VM_memory_equality':False})


if __name__=='__main__':unittest.main(verbosity=2)
