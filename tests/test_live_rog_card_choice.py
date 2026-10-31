from dataclasses import replace
import json
import struct
import unittest

from sanguo.live_battle_snapshot import SnapshotBudgets, DIRECTOR_GLOBAL
from sanguo.live_rog_card_choice import (EVIDENCE, LiveRogCardChoiceSnapshot,
                                        ROG_LAYER_VPTR, POPUP_VPTR)


class Memory:
    def __init__(self):
        self.data, self.log, self.hook, self.next = {}, [], None, 0x50000000

    def put(self, address, raw):
        self.data.update({address+i: v for i,v in enumerate(raw)})

    def allocate(self, size):
        address = self.next
        self.next += (size + 255) & ~255
        self.put(address, bytes(size))
        return address

    def q(self, address, *values):
        self.put(address, struct.pack(f"<{len(values)}Q", *values))

    def read(self, address, size):
        self.log.append((address, size))
        if self.hook:
            self.hook(address, size)
        return bytes(self.data[address+i] for i in range(size))


class Fixture:
    def __init__(self):
        self.memory, self.base = Memory(), 0x10000000
        self.evidence = json.loads(EVIDENCE.read_bytes())
        for row in self.evidence["verification_functions"]:
            self.memory.put(self.base+int(row["va"],16), bytes.fromhex(row["bytes_hex"]))
        self.director = self.memory.allocate(0xD0)
        self.scene, self.layer, self.popup = [self.node(n) for n in (0x1100000, ROG_LAYER_VPTR, POPUP_VPTR)]
        self.children(self.scene, [self.layer])
        self.children(self.layer, [self.popup])
        self.memory.q(self.base+DIRECTOR_GLOBAL, self.director)
        self.memory.q(self.director+0xB8, self.scene)
        self.memory.q(self.layer+0x228, self.popup)
        self.values = self.vector(self.popup+0x168, list(range(1,21)))
        self.vector(self.popup+0x180, list(range(1,8)))
        self.memory.put(self.popup+0x198, struct.pack("<i",8))

    def node(self, vptr):
        address = self.memory.allocate(0x300)
        self.memory.q(address, self.base+vptr)
        return address

    def children(self, node, values):
        array, data, pointers = [self.memory.allocate(n) for n in (0x20,16,max(8,len(values)*8))]
        self.memory.q(node+0xB8,array)
        self.memory.q(array+0x18,data)
        self.memory.put(data,struct.pack("<IIQ",len(values),len(values),pointers))
        if values:
            self.memory.q(pointers,*values)

    def vector(self, header, values):
        data = self.memory.allocate(max(4,len(values)*4))
        self.memory.put(data,struct.pack(f"<{len(values)}i",*values))
        self.memory.q(header,data,data+len(values)*4,data+len(values)*4)
        return data

    def snapshot(self, **kwargs):
        return LiveRogCardChoiceSnapshot(self.memory.read,self.base,**kwargs).snapshot()


class RogCardChoiceTests(unittest.TestCase):
    def test_twenty_candidates_seven_selected_raw_count_and_privacy(self):
        f=Fixture()
        value=f.snapshot()
        self.assertEqual(value["status"],"completed")
        self.assertEqual(value["state"]["candidate_card_ids"],list(range(1,21)))
        self.assertEqual(value["state"]["selected_card_ids"],list(range(1,8)))
        self.assertEqual(value["state"]["required_count"],8)
        raw=json.dumps(value)
        self.assertNotIn(hex(f.popup),raw)
        self.assertNotIn("private_diagnostics",value)
        self.assertNotIn("name",value["state"])
        # Only node, child, popup vector/count and audited code reads occur.
        self.assertNotIn((f.popup+0x1F0,8),f.memory.log)

    def test_absent_scene_or_popup_are_explicit(self):
        f=Fixture();f.memory.q(f.base+DIRECTOR_GLOBAL,0)
        self.assertEqual(f.snapshot()["status"],"not_rog_scene")
        f=Fixture();f.memory.q(f.layer+0x228,0)
        self.assertEqual(f.snapshot()["status"],"not_card_choice_popup")

    def test_ambiguous_and_cyclic_scene_fail(self):
        f=Fixture();second=f.node(ROG_LAYER_VPTR);f.children(f.scene,[f.layer,second])
        result=f.snapshot()
        self.assertEqual(result["status"],"error")
        self.assertEqual(result["errors"][0]["code"],"ambiguous_rog_layers")
        f=Fixture();f.children(f.popup,[f.scene])
        self.assertEqual(f.snapshot()["errors"][0]["code"],"scene_cycle_or_shared_node")

    def test_popup_must_have_audited_type_and_scene_membership(self):
        f=Fixture();f.memory.q(f.popup,f.base+0x1100000)
        self.assertEqual(f.snapshot()["errors"][0]["code"],"unexpected_choice_popup_vptr")
        f=Fixture();f.children(f.layer,[])
        self.assertEqual(f.snapshot()["errors"][0]["code"],"choice_popup_not_in_scene")

    def test_payload_or_header_torn_cannot_return_state(self):
        for target in ("payload","header"):
            f=Fixture();address=f.values if target=="payload" else f.popup+0x168
            reads=0
            def hook(a,n):
                nonlocal reads
                if a==address:
                    reads+=1
                    if reads==2:
                        f.memory.data[a]^=1
            f.memory.hook=hook
            result=f.snapshot()
            self.assertEqual(result["status"],"torn")
            self.assertNotIn("state",result)

    def test_bounds_empty_and_callback_failure(self):
        f=Fixture();f.memory.q(f.popup+0x168,0,0,0)
        self.assertEqual(f.snapshot()["state"]["candidate_count"],0)
        f=Fixture();f.memory.q(f.popup+0x168,f.values,f.values+1,f.values+80)
        self.assertEqual(f.snapshot()["errors"][0]["code"],"invalid_choice_vector")
        f=Fixture();b=replace(SnapshotBudgets(),max_cards=19)
        self.assertEqual(f.snapshot(budgets=b)["errors"][0]["code"],"choice_item_budget_exceeded")
        f=Fixture();del f.memory.data[f.popup+0x198]
        result=f.snapshot()
        self.assertEqual(result["errors"][0]["code"],"memory_read_failed")
        self.assertNotIn("state",result)

    def test_code_or_total_read_budget_fails_closed(self):
        f=Fixture();row=f.evidence["verification_functions"][0]
        f.memory.data[f.base+int(row["va"],16)]^=255
        self.assertEqual(f.snapshot()["errors"][0]["code"],"library_code_mismatch")
        f=Fixture();b=replace(SnapshotBudgets(),max_read_calls=2)
        self.assertEqual(f.snapshot(budgets=b)["errors"][0]["code"],"read_budget_exceeded")


if __name__=="__main__":
    unittest.main()
