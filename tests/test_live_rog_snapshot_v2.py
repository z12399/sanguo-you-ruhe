from dataclasses import replace
import json
import struct
import unittest

from sanguo.live_rog_snapshot_v2 import (LiveRogStateSnapshotV2 as LiveRogStateSnapshot,RogSnapshotBudgets,EVIDENCE,
 CLIENT_GLOBAL,CLIENT_GUARD,CLIENT_GOT,CLIENT_GUARD_GOT,COMMON_GLOBAL,COMMON_GUARD,
 COMMON_GOT,COMMON_GUARD_GOT,ROG_OFFSET,CARD_INT_OFFSETS)


class Memory:
    def __init__(self):
        self.data,self.calls,self.hook={},[],None
        self.next=0x60000000
    def put(self,address,value):self.data.update({address+i:b for i,b in enumerate(value)})
    def allocate(self,size):
        p=self.next;self.next+=(size+255)&~255;self.put(p,bytes(size));return p
    def q(self,p,*v):self.put(p,struct.pack('<'+str(len(v))+'Q',*v))
    def i(self,p,*v):self.put(p,struct.pack('<'+str(len(v))+'i',*v))
    def read(self,address,size):
        self.calls.append((address,size))
        if self.hook:
            value=self.hook(address,size)
            if value is not None:return value
        return bytes(self.data[address+i] for i in range(size))


class Fixture:
    def __init__(self,*,empty=False,common=True):
        self.memory,self.base=Memory(),0x10000000
        self.evidence=json.loads(EVIDENCE.read_text(encoding='utf8'))
        for item in self.evidence['verification_functions']:
            self.memory.put(self.base+int(item['va'],16),bytes.fromhex(item['bytes_hex']))
        for got,target in [(CLIENT_GOT,CLIENT_GLOBAL),(CLIENT_GUARD_GOT,CLIENT_GUARD),
                           (COMMON_GOT,COMMON_GLOBAL),(COMMON_GUARD_GOT,COMMON_GUARD)]:
            self.memory.q(self.base+got,self.base+target)
        self.memory.put(self.base+CLIENT_GUARD,b'\1')
        self.memory.put(self.base+COMMON_GUARD,bytes([int(common)]))
        self.rog=self.base+CLIENT_GLOBAL+ROG_OFFSET
        self.memory.put(self.rog,bytes(0x248))
        self.memory.put(self.base+CLIENT_GLOBAL+0x28,b'PRIVATE-ROLE-NAME-SECRET!'[:24])
        for index in range(6):
            self.memory.put(self.rog+0x90+index*0x48,b'PRIVATE-DECK-NAME-SECRET!'[:24])
        self.common_values={}
        for item in self.evidence['common_selected_fields']:
            value={'RogLevel':50,'RogPlayerLevel':50,'RogNewCardLevel':5,'RogPlayerLevelUp':5,
                   'RogMoneyLevel':50,'RogEventMoney':1,'RogMaxReset':10,'RogMaxRefresh':10,
                   'RogRestartMoney':1,'RogMaxRestart':3,'RogGetInscription':1,'RogRefreshMoney':0}[item['xml_tag']]
            self.common_values[item['xml_tag']]=value
            p=self.base+COMMON_GLOBAL+int(item['object_offset'],16)
            self.memory.put(p,bytes([value])) if item['type']=='bool_byte' else self.memory.i(p,value)
        self.raw_uids=[0x1122334455667788,0x8877665544332211,0x1122334455667788,0]
        if empty:return
        self.memory.i(self.rog,1543187265,912873645,49,99)
        self.memory.put(self.rog+0x10,struct.pack('<8h',30303,12,31,23,1,2,-1234,-2345))
        self.memory.i(self.rog+0x20,2,3,0,1,1)
        self.memory.put(self.rog+0x34,struct.pack('<8h',30302,11,30,22,2,3,-1235,-2346))
        self.memory.i(self.rog+0x44,0)
        self.pool=self.vector(self.rog+0x48,[self.card(uid,identifier) for uid,identifier in zip(self.raw_uids,[220,58,220,4])],64)
        self.opaque60=self.vector(self.rog+0x60,[struct.pack('<i',v) for v in [123123123,234234234]],4)
        self.opaque78=self.vector(self.rog+0x78,[struct.pack('<i',-123123123)],4)
        for index in range(6):
            p=self.rog+0x90+index*0x48
            self.memory.i(p+0x18,145145145+index)
            self.memory.put(p+0x20,struct.pack('<q',1 if index==2 else 0))
            self.memory.i(p+0x28,4+index)
            if index==2:self.current_ids=self.vector(p+0x30,[struct.pack('<q',v) for v in [58,220]],8)
        self.memory.i(self.rog+0x240,2)

    @staticmethod
    def card(uid,identifier):
        raw=bytearray(64)
        struct.pack_into('<Qiff',raw,0,uid,identifier,123.5,456.25)
        values={'level':70,'exp':456,'stars':3,'bless':2,'inscription':2000,'rune':6708,'skin':1,'evolve':5,'lucky':3}
        for key,offset in CARD_INT_OFFSETS.items():
            if key!='id':struct.pack_into('<i',raw,offset,values[key])
        struct.pack_into('<HHI',raw,0x38,65535,54321,987987987)
        return bytes(raw)

    def vector(self,p,rows,stride):
        data=self.memory.allocate(max(1,len(rows)*stride));self.memory.put(data,b''.join(rows))
        self.memory.q(p,data,data+len(rows)*stride,data+len(rows)*stride)
        return data
    def snapshot(self,*,budgets=None,**kwargs):
        return LiveRogStateSnapshot(self.memory.read,self.base,budgets=budgets).snapshot(**kwargs)


class LiveRogSnapshotV2Tests(unittest.TestCase):
    def test_source_proven_empty_slot0_is_preserved_in_complete_eight_slots(self):
        f=Fixture();deck=f.rog+0x90+2*0x48
        raw=[58,0,220,4,0,58,220,0]
        f.vector(deck+0x30,[struct.pack('<q',v) for v in raw],8)
        f.memory.put(deck+0x20,struct.pack('<q',0))
        r=f.snapshot();self.assertEqual(r['status'],'completed');d=r['state']['decks'][2]
        self.assertEqual(d['card_ids'],raw)
        self.assertEqual(d['active_card_ids'],[58,220,4,58,220])
        self.assertEqual([v['slot'] for v in d['slots']],list(range(8)))
        self.assertEqual([v['raw_identifier'] for v in d['slots']],raw)
        self.assertEqual([v['card_id'] for v in d['slots']],[58,None,220,4,None,58,220,None])
        self.assertEqual(d['strategy_projection'],{'raw_identifier':0,'kind':'none','strategy_id':None})
        self.assertFalse(r['state']['server_response_received_verified'])

    def test_all0_vector_and_empty_vector_remain_distinct_raw_sources(self):
        results=[]
        for ids in [[],[0]*8]:
            f=Fixture();p=f.rog+0x90+2*0x48;f.vector(p+0x30,[struct.pack('<q',v) for v in ids],8)
            r=f.snapshot();self.assertEqual(r['status'],'completed');d=r['state']['decks'][2]
            self.assertEqual(d['card_ids'],ids);self.assertEqual(d['active_card_ids'],[])
            self.assertEqual(len(d['slots']),len(ids));results.append(r)
        self.assertNotEqual(results[0]['public_state_sha256'],results[1]['public_state_sha256'])

    def test_unproven_negative_or_large64_sentinel_is_not_accepted(self):
        for field,value in [('card',-1),('card',-2),('card',1<<31),('card',(1<<32)+58),
                            ('strategy',-1),('strategy',1<<31),('strategy',(1<<32)+1)]:
            f=Fixture();p=f.current_ids if field=='card' else f.rog+0x90+2*0x48+0x20
            f.memory.put(p,struct.pack('<q',value));r=f.snapshot()
            self.assertEqual(r['status'],'error');self.assertEqual(r['error_code'],'deck_identifier_outside_proven_domain')
            self.assertNotIn('state',r)

    def test_last_empty_slot_torn_in_second_pass_is_not_completed(self):
        f=Fixture();p=f.rog+0x90+2*0x48
        data=f.vector(p+0x30,[struct.pack('<q',v) for v in [58,220,4,58,220,4,58,0]],8)
        seen=0
        def hook(address,size):
            nonlocal seen
            if address==data and size==64:
                seen+=1
                if seen==2:f.memory.put(data+56,struct.pack('<q',220))
        f.memory.hook=hook;r=f.snapshot()
        self.assertEqual(r['status'],'torn');self.assertNotIn('state',r)

    def test_public_complete_cache_gameplay_and_no_loaded_inference(self):
        f=Fixture();r=f.snapshot();self.assertEqual(r['status'],'completed');s=r['state']
        self.assertEqual([c['card']['uid'] for c in s['cards']],[1,2,1,0])
        self.assertEqual(len({c['instance_alias'] for c in s['cards']}),4)
        self.assertEqual(s['progression']['progress_raw'],49)
        self.assertEqual(s['current_deck_index'],2)
        self.assertEqual(s['decks'][2]['card_ids'],[58,220])
        self.assertEqual(s['common']['selected_values'],f.common_values)
        self.assertEqual(s['cards'][0]['card']['locked'],65535)
        self.assertEqual(s['cards'][0]['card']['rune'],6708)
        self.assertEqual(s['cards'][0]['card']['hp'],456.25)
        self.assertFalse(s['server_response_received_verified'])
        self.assertFalse(s['common']['config_load_verified'])
        self.assertIsNone(s['derived_max_cost']);self.assertIsNone(s['derived_wall_hp']);self.assertIsNone(s['remaining_lives'])

    def test_public_excludes_raw_identifiers_hashes_opaque_values_names_addresses(self):
        f=Fixture();r=f.snapshot();text=json.dumps(r)
        for value in [*f.raw_uids[:2],1543187265,912873645,123123123,234234234,145145145,987987987,
                      54321,30303,30302,f.base,f.pool,f.rog]:self.assertNotIn(str(value),text)
        self.assertNotIn('PRIVATE-',text);self.assertNotIn('private_diagnostics',r)
        self.assertNotIn('object_bytes_sha256',text);self.assertNotIn('raw_uid',text)
        protected=[(f.base+CLIENT_GLOBAL,f.rog),(f.rog+0x248,f.base+CLIENT_GLOBAL+6944)]
        protected += [(f.rog+0x90+i*0x48,f.rog+0x90+i*0x48+24) for i in range(6)]
        self.assertTrue(all(not any(a<end and a+n>start for start,end in protected) for a,n in f.memory.calls))

    def test_private_opt_in_isolated_raw_values_and_no_names_read(self):
        f=Fixture();r=f.snapshot(includePrivate=True);p=r['private_diagnostics']
        self.assertTrue(p['do_not_publish_or_commit'])
        self.assertEqual(p['all_scalar_fields']['0x0'],1543187265)
        self.assertEqual(p['dates']['0x10'][-2:],[-1234,-2345])
        self.assertEqual(p['opaque_vectors']['0x60']['values'],[123123123,234234234])
        self.assertEqual(p['card_uid_mapping'][0]['raw_uid'],str(f.raw_uids[0]))
        self.assertEqual(bytes.fromhex(p['cards_raw64_hex'][0]),f.card(f.raw_uids[0],220))
        self.assertNotIn('PRIVATE-',json.dumps(p))
        public=dict(r);del public['private_diagnostics']
        self.assertEqual(public,Fixture().snapshot())

    def test_empty_ctor_like_cache_is_stable_but_not_server_received(self):
        r=Fixture(empty=True).snapshot();self.assertEqual(r['status'],'completed')
        self.assertEqual(r['state']['cards'],[]);self.assertFalse(r['state']['server_response_received_verified'])
        self.assertEqual(r['state']['progression']['progress_raw'],0)

    def test_uninitialized_client_no_state_and_common_unknown_is_not_zero(self):
        f=Fixture();f.memory.put(f.base+CLIENT_GUARD,b'\0');r=f.snapshot()
        self.assertEqual(r['status'],'not_available');self.assertNotIn('state',r)
        r=Fixture(common=False).snapshot();self.assertEqual(r['status'],'completed')
        self.assertIsNone(r['state']['common']['selected_values'])

    def test_each_fixed_root_and_code_fingerprint_rejects_mismatch(self):
        for got in [CLIENT_GOT,CLIENT_GUARD_GOT,COMMON_GOT,COMMON_GUARD_GOT]:
            f=Fixture();f.memory.q(f.base+got,0x12345678);r=f.snapshot()
            self.assertEqual(r['status'],'error');self.assertNotIn('state',r)
        for item in Fixture().evidence['verification_functions']:
            f=Fixture();p=f.base+int(item['va'],16);f.memory.put(p,bytes([f.memory.data[p]^255]));r=f.snapshot()
            self.assertEqual(r['error_code'],'library_code_mismatch');self.assertNotIn('state',r)

    def test_all_read_inputs_including_private_regions_are_fenced(self):
        targets=[lambda f:(f.rog,0x48,0),lambda f:(f.pool,256,0),lambda f:(f.opaque60,8,0),
                 lambda f:(f.rog+0x90+2*0x48+0x18,4,0),lambda f:(f.current_ids,16,0),
                 lambda f:(f.rog+0x240,4,0),lambda f:(f.base+COMMON_GLOBAL+0x268,4,0),
                 lambda f:(f.base+CLIENT_GUARD,1,0),lambda f:(f.base+COMMON_GUARD,1,0),
                 lambda f:(f.base+0x93E258,192,0)]
        for target in targets:
            f=Fixture();address,size,offset=target(f);reads=0
            def hook(a,n):
                nonlocal reads
                if a==address and n==size:
                    reads+=1
                    if reads==2:f.memory.put(a+offset,bytes([f.memory.data[a+offset]^1]))
            f.memory.hook=hook;r=f.snapshot()
            self.assertEqual(r['status'],'torn');self.assertNotIn('state',r)

    def test_datetime_both_last_shorts_are_fenced_not_publicly_projected(self):
        for offset in [0x10+12,0x10+14,0x34+12,0x34+14]:
            f=Fixture();reads=0
            def hook(a,n):
                nonlocal reads
                if a==f.rog and n==0x48:
                    reads+=1
                    if reads==2:f.memory.i(f.rog+offset,123)
            f.memory.hook=hook;r=f.snapshot();self.assertEqual(r['status'],'torn');self.assertNotIn('state',r)

    def test_torn_retry_is_new_bounded_capture(self):
        f=Fixture();reads=0
        def hook(a,n):
            nonlocal reads
            if a==f.rog and n==0x48:
                reads+=1
                if reads==2:f.memory.i(f.rog+8,50)
        f.memory.hook=hook;r=f.snapshot(retries=1)
        self.assertEqual((r['status'],r['attempts']),('completed',2))
        self.assertEqual(r['state']['progression']['progress_raw'],50)

    def test_truncated_exception_and_wrong_callback_type_have_no_state_or_messages(self):
        for kind in ['short','exception','wrongtype']:
            f=Fixture()
            def hook(a,n):
                if a==f.pool:
                    if kind=='short':return b'x'
                    if kind=='wrongtype':return 'PRIVATE-EXCEPTION'
                    raise RuntimeError('PRIVATE-EXCEPTION 0x1234567890 credentials')
            f.memory.hook=hook;r=f.snapshot(includePrivate=True)
            self.assertEqual(r['status'],'error');self.assertNotIn('state',r)
            self.assertNotIn('PRIVATE-EXCEPTION',json.dumps(r));self.assertNotIn('credentials',json.dumps(r))
            self.assertTrue(r['private_diagnostics']['capture_failed'])

    def test_malformed_vectors_and_budgets_fail_before_unbounded_dereference(self):
        cases=[(0,8,8),(0x60000001,0x60000001,0x60000001),(0x60000000,0x60000040,0x60000020),
               (0x60000000,0x60000001,0x60000040),(0x60000000,0x60000040,0x60000041),
               (0xfffffffffffffff8,0,0)]
        for header in cases:
            f=Fixture();f.memory.q(f.rog+0x48,*header);r=f.snapshot()
            self.assertEqual(r['status'],'error');self.assertNotIn('state',r)
        for budgets in [RogSnapshotBudgets(max_pool_cards=1),RogSnapshotBudgets(max_opaque_vector_items=1),
                        RogSnapshotBudgets(max_cards_per_deck=1),RogSnapshotBudgets(max_read_bytes=100),
                        RogSnapshotBudgets(max_read_calls=1)]:
            r=Fixture().snapshot(budgets=budgets);self.assertEqual(r['status'],'error');self.assertNotIn('state',r)

    def test_zero_length_vector_does_not_dereference_an_unused_pointer(self):
        f=Fixture(empty=True);unused=0xfffffffffffffff8
        f.memory.q(f.rog+0x48,unused,unused,unused)
        r=f.snapshot();self.assertEqual(r['status'],'completed')
        self.assertEqual(r['state']['cards'],[]);self.assertFalse(r['state']['server_response_received_verified'])
        self.assertFalse(any(a==unused for a,n in f.memory.calls))

    def test_unknown_pointer_cannot_read_role_or_deck_name_regions(self):
        for address_of in [lambda f:f.base+CLIENT_GLOBAL+0x28,lambda f:f.rog+0x90]:
            f=Fixture();address=address_of(f);f.memory.q(f.rog+0x48,address,address+64,address+64)
            r=f.snapshot();self.assertEqual(r['error_code'],'privacy_range_overlap');self.assertNotIn('state',r)

    def test_nonfinite_float_invalid_index_or_large_deck_id_has_no_partial_success(self):
        for value in [float('nan'),float('inf'),float('-inf')]:
            f=Fixture();f.memory.put(f.pool+12,struct.pack('<f',value));r=f.snapshot()
            self.assertEqual(r['error_code'],'nonfinite_card_float32');self.assertNotIn('state',r)
        for index in [-1,6]:
            f=Fixture();f.memory.i(f.rog+0x240,index);r=f.snapshot()
            self.assertEqual(r['status'],'error');self.assertNotIn('state',r)
        f=Fixture();f.memory.put(f.current_ids,struct.pack('<q',(1<<32)+58));r=f.snapshot()
        self.assertEqual(r['error_code'],'deck_identifier_outside_proven_domain');self.assertNotIn('state',r)

    def test_bytes_variants_and_strict_api_types(self):
        for convert in [bytearray,memoryview]:
            f=Fixture();original=f.memory.read
            r=LiveRogStateSnapshot(lambda a,n:convert(original(a,n)),f.base).snapshot()
            self.assertEqual(r['status'],'completed')
        for kwargs in [{'includePrivate':1},{'retries':True},{'retries':3}]:
            with self.assertRaises((TypeError,ValueError)):Fixture().snapshot(**kwargs)
        for budgets in [RogSnapshotBudgets]:
            with self.assertRaises(TypeError):Fixture().snapshot(budgets=budgets)
        for kwargs in [{'max_read_bytes':True},{'max_pool_cards':0},{'max_retries':-1}]:
            with self.assertRaises(ValueError):RogSnapshotBudgets(**kwargs)
        for base in [0,True,0x1001,(1<<64)-4096]:
            with self.assertRaises(ValueError):LiveRogStateSnapshot(lambda a,n:b'',base)


if __name__=='__main__':unittest.main()
