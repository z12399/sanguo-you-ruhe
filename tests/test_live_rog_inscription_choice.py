"""Synthetic read-callback tests only; no ADB/native VM/Git/UI."""
from copy import deepcopy
import json
from pathlib import Path
import struct
import unittest

from sanguo import live_rog_inscription_choice as mod
B=0x10000000;D=0x40000000;S=0x40001000;L=0x40002000;P=0x40003000

class Memory:
    def __init__(self,candidates=(2000,2065,2080),selected=()):
        self.data={};self.calls=[];self.count={};self.torn=None;self.fail=None
        e=json.loads(mod.LAYOUT.read_text('utf-8'));self.e=e;self.l={k:int(v,16)for k,v in e['layout'].items()}
        for row in e['verification_functions']:self.put(B+int(row['va'],16),bytes.fromhex(row['bytes_hex']))
        for got,target in [('client_GOT','client_global'),('guard_GOT','guard_global'),('popup_vtable_GOT','popup_vtable')]:self.u64(B+self.l[got],B+self.l[target])
        self.put(B+self.l['guard_global'],b'\1');self.u64(B+mod.DIRECTOR_GLOBAL,D);self.u64(D+0xb8,S)
        self.u64(S,B+0x100);self.u64(L,B+self.l['RogLayer_vptr']);self.u64(P,B+self.l['popup_vptr'])
        self.children(S,[L]);self.children(L,[P]);self.u64(P+0xb8,0);self.u64(L+0x230,P)
        self.vector(P+0x168,list(candidates),0x40020000);self.vector(P+0x180,list(selected),0x40021000)
        self.put(P+0x198,struct.pack('<i',1))
    def put(self,a,b):self.data.update({a+i:v for i,v in enumerate(b)})
    def u64(self,a,v):self.put(a,struct.pack('<Q',v))
    def children(self,node,values):
        arr=node+0x400;hdr=node+0x500;items=node+0x600
        self.u64(node+0xb8,arr);self.u64(arr+0x18,hdr);self.put(hdr,struct.pack('<IIQ',len(values),len(values),items))
        if values:self.put(items,struct.pack('<%dQ'%len(values),*values))
    def vector(self,address,values,buffer):
        if values:self.put(address,struct.pack('<3Q',buffer,buffer+4*len(values),buffer+4*len(values)));self.put(buffer,struct.pack('<%di'%len(values),*values))
        else:self.put(address,b'\0'*24)
    def read(self,a,n):
        self.calls.append((a,n));self.count[a,n]=self.count.get((a,n),0)+1
        if self.fail==(a,n):raise RuntimeError('must-not-echo-private-callback-message')
        b=bytes(self.data.get(a+i,0)for i in range(n))
        if self.torn==(a,n) and self.count[a,n]>1:return bytes([b[0]^1])+b[1:]
        return b

def snap(m,**kw):return mod.LiveRogInscriptionChoiceSnapshot(m.read,B,**kw).snapshot()

class ChoiceTests(unittest.TestCase):
    def test_positive_typed_candidates_without_private_reads(self):
        m=Memory();r=snap(m);self.assertEqual(r['status'],'completed');self.assertEqual(r['state']['candidate_inscription_config_ids'],[2000,2065,2080]);self.assertEqual(r['state']['selected_count'],0)
        self.assertFalse(r['state']['server_response_received_verified']);self.assertFalse(r['names_UIDs_or_main_inventory_read'])
        client=B+m.l['client_global'];self.assertFalse(any(client<=a<client+0x1500 for a,n in m.calls))
    def test_selected_subset_and_duplicate_candidates_preserved(self):
        r=snap(Memory([2000,2000,2065],[2065]));self.assertEqual(r['status'],'completed');self.assertEqual(r['state']['candidate_count'],3)
    def test_invalid_signed_ids_and_selection_rejected(self):
        for c,s in [([0],[]),([-1],[]),([1],[2]),([1,2],[1,2])]:
            with self.subTest(c=c,s=s):self.assertEqual(snap(Memory(c,s))['status'],'error')
    def test_required_count_has_no_default(self):
        for n in [0,2,-1]:
            m=Memory();m.put(P+0x198,struct.pack('<i',n));r=snap(m);self.assertEqual(r['status'],'error');self.assertNotIn('state',r)
    def test_empty_candidates_are_stable_view_not_server_proof(self):
        r=snap(Memory([],[]));self.assertEqual(r['status'],'completed');self.assertEqual(r['state']['candidate_count'],0);self.assertFalse(r['state']['server_response_received_verified'])
    def test_wrong_vptr_and_offscene_pointer(self):
        m=Memory();m.u64(P,B+0x200);self.assertEqual(snap(m)['status'],'error')
        m=Memory();outside=0x50000000;m.u64(L+0x230,outside);r=snap(m);self.assertEqual(r['status'],'error');self.assertNotIn((outside,8),m.calls)
    def test_unique_layer_and_popup_requirements(self):
        for role in ['layer','popup']:
            m=Memory();other=0x40004000;m.u64(other,B+m.l['RogLayer_vptr'if role=='layer'else'popup_vptr']);m.u64(other+0xb8,0)
            m.children(S,[L,other]);self.assertEqual(snap(m)['status'],'error')
    def test_roots_code_and_guard_fences(self):
        m=Memory();m.u64(B+m.l['client_GOT'],B+0x8000);self.assertEqual(snap(m)['status'],'error')
        m=Memory();m.put(B+m.l['guard_global'],b'\0');self.assertEqual(snap(m)['status'],'error')
        m=Memory();a=B+int(m.e['verification_functions'][0]['va'],16);m.put(a,b'\0');self.assertEqual(snap(m)['status'],'error')
    def test_torn_and_callback_message_not_leaked(self):
        m=Memory();m.torn=(0x40020000,12);r=snap(m);self.assertEqual(r['status'],'torn');self.assertNotIn('state',r)
        m=Memory();m.fail=(P+0x168,24);r=snap(m);self.assertEqual(r['status'],'error');self.assertNotIn('must-not-echo',json.dumps(r))
    def test_vector_and_scene_budgets(self):
        m=Memory();m.put(P+0x168,struct.pack('<3Q',0x40020002,0x40020006,0x40020006));self.assertEqual(snap(m)['status'],'error')
        m=Memory();m.put(P+0x168,struct.pack('<3Q',0x40020000,0x4002000c,0x40020000+4097*4));self.assertEqual(snap(m)['status'],'error')
        m=Memory();self.assertEqual(snap(m,budgets=mod.SnapshotBudgets(max_cards=2))['status'],'error')
        m=Memory();self.assertEqual(snap(m,budgets=mod.SnapshotBudgets(max_scene_nodes=2))['status'],'error')
    def test_no_scene_and_no_popup_return_no_state(self):
        m=Memory();m.u64(B+mod.DIRECTOR_GLOBAL,0);r=snap(m);self.assertEqual(r['status'],'not_rog_scene');self.assertNotIn('state',r)
        m=Memory();m.u64(L+0x230,0);r=snap(m);self.assertEqual(r['status'],'not_inscription_choice_popup');self.assertNotIn('state',r)

if __name__=='__main__':unittest.main()
