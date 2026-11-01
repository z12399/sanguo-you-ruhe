"""Pure host fixtures only. No Unicorn/native module, ELF, auth or old raw."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

from sanguo._guild_boss import primary_hp as L

P=0x20001000
WORD=P+0x84


def word(n):return n.to_bytes(4,'little',signed=True)


def seal(**changes):
    x={k:True for k in L.SEAL_KEYS};x['profile']=L.PROFILE;x.update(changes)
    return x


def bound(start=100):
    s=L.new_state()
    L.bind_before_original_ctor(s,primary_pointer=P,generation=1,source_Card_pointer=0x20000100,
        original_up_vector_slot=0,constructor_event_ref={'fixture':True,'source':'original_Card_ctor'},owner_player=0x20000200)
    L.start_combat(s,hp_word=word(start),max_word=word(1000),original_binding_verified=True)
    return s


def damage(s,before,after,*,pc=0x9DD0B8,size=4,address=WORD,channel='guest',generation=1,frames_mutator=None,return_sp=0x40000000):
    request=before-after
    entry=L.api_event(s,stage='entry',api='receiveDamage',target_pointer=P,generation=1,
        frame={'entry_va':0x9DD05C,'request_signed32':request,'return_pc':0x9F0000,'entry_sp':0x40000000})
    frames=[{'api':'receiveDamage','target_pointer':P,'generation':1,'entry_va':0x9DD05C,
             'request_signed32':request,'entry_id':entry}]
    if frames_mutator:frames=frames_mutator(frames)
    token=L.begin_write(s,address=address,size=size,before_words={'HP':word(before)},pc=pc,lr=0x9F0000,sp=0x3fffffb0,
        parent_api_frames=frames,channel=channel,generation=generation,instruction_token=entry)
    L.settle_write(s,token,after_words={'HP':word(after)},settlement='completed_host_write'if channel=='host'else'next_actual_guest_instruction',
        after_pc=pc+4,committed=True)
    L.api_event(s,stage='return',api='receiveDamage',target_pointer=P,generation=1,
        frame={'entry_id':entry,'return_pc':0x9F0000,'entry_sp':return_sp,'W0_signed32_raw':request})
    return token


def finish(s,end=90,**changes):
    L.finish_combat(s,hp_word=word(end),coverage_seal=seal(**changes))
    return L.project(s)


class HostLedgerTests(unittest.TestCase):
    def unknown(self,s,end=90,**changes):
        x=finish(s,end,**changes)
        self.assertEqual(x['status'],'Unknown');self.assertIsNone(x['conditional_selected_domain_available_HP_damage'])
        self.assertIsNone(x['native_measurement_or_certification'])
        return x

    def test_overlap_all_bytes_wide_and_bounds(self):
        for address,size,expected in [(WORD,4,True),(WORD-1,2,True),(WORD+3,1,True),(WORD-8,16,True),
                                      (WORD-4,4,False),(WORD+4,1,False),(WORD+1,1,True)]:
            with self.subTest(address=address,size=size):self.assertEqual(L.overlap(address,size,WORD),expected)
        for args in [(WORD,True,WORD),((1<<64)-1,4,WORD),(WORD,0,WORD)]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):L.overlap(*args)

    def test_setup_clamp_not_damage_and_multiple_actual_terms(self):
        s=L.new_state();L.bind_before_original_ctor(s,primary_pointer=P,generation=1,source_Card_pointer=0x20000100,
            original_up_vector_slot=0,constructor_event_ref={'fixture':True},owner_player=0x20000200)
        t=L.begin_write(s,address=WORD,size=4,before_words={'HP':word(500)},pc=0x9DEE70,lr=1,sp=2,
            parent_api_frames=[],channel='guest',generation=1,instruction_token=1)
        L.settle_write(s,t,after_words={'HP':word(100)},settlement='next_actual_guest_instruction',after_pc=0x9DEE74,committed=True)
        L.start_combat(s,hp_word=word(100),max_word=word(1000),original_binding_verified=True)
        damage(s,100,93);damage(s,93,82);x=finish(s,82)
        self.assertEqual(x['status'],'matched_selected_source_domain_host_only')
        self.assertEqual(x['conditional_selected_domain_available_HP_damage'],18)
        self.assertEqual([t['available_HP_damage']for t in x['terms']],[7,11])
        self.assertEqual(s['writes'][0]['source_class'],'boss_setup_clamp')
        self.assertIsNone(x['native_measurement_or_certification'])
        # A damage/API before the chosen window must not be dropped as setup.
        s=L.new_state();L.bind_before_original_ctor(s,primary_pointer=P,generation=1,source_Card_pointer=0x20000100,
            original_up_vector_slot=0,constructor_event_ref={'fixture':True},owner_player=0x20000200)
        damage(s,100,90)
        L.start_combat(s,hp_word=word(90),max_word=word(1000),original_binding_verified=True)
        self.unknown(s,90)

    def test_unknown_host_partial_and_wrong_generation_reject(self):
        for kw in [{'pc':0x123456},{'channel':'host'},{'address':WORD+1,'size':1},{'generation':2}]:
            with self.subTest(kw=kw):s=bound();damage(s,100,90,**kw);self.unknown(s)

    def test_exact_parent_target_and_reentrant_frames(self):
        mutators=[lambda fs:[],lambda fs:[dict(fs[0],target_pointer=P+1024)],lambda fs:fs+deepcopy(fs),
                  lambda fs:[dict(fs[0],entry_id=None)],lambda fs:[dict(fs[0],entry_va=0x9DD2B0)]]
        for f in mutators:
            with self.subTest(mutator=f):s=bound();damage(s,100,90,frames_mutator=f);self.unknown(s)

    def test_heal_void_W0_not_actual_healing_and_HPMax_api(self):
        for api in ['receiveHeal','hpMaxChange','hpChangeTo','resetAttribute']:
            with self.subTest(api=api):
                s=bound();e=L.api_event(s,stage='entry',api=api,target_pointer=P,generation=1,
                    frame={'return_pc':1,'entry_sp':2,'W0_raw':99999})
                L.api_event(s,stage='return',api=api,target_pointer=P,generation=1,
                    frame={'entry_id':e,'return_pc':1,'entry_sp':2,'W0_raw':99999})
                self.unknown(s,100)

    def test_missing_host_coverage_or_raw_seal_is_unknown(self):
        for k in ['all_host_writes_notified','whole_cold_CP_equal','raw_saved_before_projection','binding_from_original_ctor_and_start_verified']:
            with self.subTest(key=k):s=bound();damage(s,100,90);self.unknown(s,90,**{k:False})

    def test_unsettled_commit_and_hidden_gap(self):
        s=bound();L.begin_write(s,address=WORD,size=4,before_words={'HP':word(100)},pc=0x9DD0B8,lr=1,sp=2,
            parent_api_frames=[],channel='guest',generation=1,instruction_token=1);self.unknown(s,100)
        s=bound();damage(s,99,89);self.unknown(s,89)

    def test_nonpositive_immortality_and_increase_reject(self):
        for before,after,pc in [(100,-10,0x9DD0B8),(100,1,0x9DD0E0),(100,1,0x9DD19C),(100,110,0x9DD408)]:
            with self.subTest(after=after,pc=pc):s=bound();damage(s,before,after,pc=pc);self.unknown(s,after)

    def test_auxiliary_HPMax_word_write_even_noop_reject(self):
        s=bound();t=L.begin_write(s,address=P+0x8c,size=4,before_words={'HPMax':word(1000)},pc=0x1234,lr=1,sp=2,
            parent_api_frames=[],channel='guest',generation=1,instruction_token=1)
        L.settle_write(s,t,after_words={'HPMax':word(1000)},settlement='next_actual_guest_instruction',after_pc=0x1238,committed=True)
        self.unknown(s,100)

    def test_duplicate_same_instruction_unknown_and_raw_not_lost(self):
        s=bound();tokens=[L.begin_write(s,address=WORD,size=4,before_words={'HP':word(100)},pc=0x9DD0B8,lr=1,sp=2,
            parent_api_frames=[],channel='guest',generation=1,instruction_token=1)for _ in range(2)]
        for t in tokens:L.settle_write(s,t,after_words={'HP':word(90)},settlement='next_actual_guest_instruction',after_pc=0x9DD0BC,committed=True)
        self.unknown(s);self.assertEqual(len(s['writes']),2)

    def test_wrong_API_return_and_original_lifecycle_reject(self):
        s=bound();damage(s,100,90,return_sp=0x40000010);self.unknown(s)
        s=bound();damage(s,100,90);L.lifecycle_event(s,'free',pointer=P,generation=1,source_ref={'fixture':True});self.unknown(s)

    def test_source_exact_store_LR_SP_successor_negatives(self):
        for field,value in [('sp',0x40000000),('lr',0x9f0004)]:
            with self.subTest(field=field):
                s=bound();damage(s,100,90)
                s['writes'][0]['before'][field]=value
                self.unknown(s)

    def test_projection_and_CP_copy_do_not_mutate_old_observer_or_input(self):
        s=bound();cold=deepcopy(s);old={'next_id':271,'events':[{'id':270,'kind':'old'}],'RNG':[1,2,3]};old_saved=deepcopy(old)
        damage(s,100,90);first=finish(s);saved=deepcopy(s)
        self.assertEqual(L.project(s),first);self.assertEqual(s,saved)
        # Model the real NativeBattle restore: replace the dictionary, do not
        # let callbacks retain the first pass's object. No native CP is claimed.
        s=deepcopy(cold);damage(s,100,90);second=finish(s)
        self.assertEqual(first,second);self.assertEqual(old,old_saved)
        self.assertIsNone(first['native_measurement_or_certification'])


if __name__=='__main__':unittest.main()
