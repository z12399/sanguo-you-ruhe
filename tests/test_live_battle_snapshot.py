from array import array
from dataclasses import replace
from hashlib import sha256
import json
import struct
import unittest

from sanguo.live_battle_snapshot import (
    BATTLE_LAYER_VPTR, DIRECTOR_GLOBAL, EVIDENCE, EVIDENCE_SHA256,
    POSITION_EVIDENCE, POSITION_EVIDENCE_SHA256,
    LiveBattleSnapshot, SnapshotBudgets,
)


class Memory:
    """Synthetic sparse bytes only; no process, native calls, accounts or UIDs."""

    def __init__(self):
        self.data, self.log, self.hook = {}, [], None
        self.next = 0x50000000

    def allocate(self, size):
        address = self.next
        self.next += (size + 0xFF) & ~0xFF
        self.put(address, bytes(size))
        return address

    def put(self, address, raw):
        for index, byte in enumerate(raw):
            self.data[address + index] = byte

    def q(self, address, *values):
        self.put(address, struct.pack(f"<{len(values)}Q", *values))

    def i(self, address, *values):
        self.put(address, struct.pack(f"<{len(values)}i", *values))

    def read(self, address, size):
        self.log.append((address, size))
        if self.hook:
            self.hook(address, size)
        return bytes(self.data[address + index] for index in range(size))


class Fixture:
    def __init__(self):
        self.memory, self.base = Memory(), 0x10000000
        self.evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
        self.position_evidence = json.loads(POSITION_EVIDENCE.read_text(encoding="utf-8"))
        for entry in (self.evidence["verification_functions"]
                      + self.position_evidence["verification_functions"]):
            self.memory.put(self.base + int(entry["va"], 16), bytes.fromhex(entry["bytes_hex"]))
        self.director = self.memory.allocate(0xD0)
        self.scene = self.node()
        self.layer = self.node(battle=True)
        self.children(self.scene, [self.layer])
        self.memory.q(self.base + DIRECTOR_GLOBAL, self.director)
        self.memory.q(self.director + 0xB8, self.scene)
        self.logic = self.memory.allocate(0x160)
        self.memory.q(self.layer + 0x1D8, self.logic)
        self.down, self.up = self.memory.allocate(0x200), self.memory.allocate(0x200)
        self.memory.q(self.logic, self.down, self.up, self.down, self.up)
        self.memory.i(self.logic + 0x20, 4, 5, 12)
        self.memory.i(self.logic + 0x38, 80)
        self.memory.i(self.down + 0x1B8, -10, 1000)
        self.memory.i(self.up + 0x1B8, 2000, 3000)
        self.tape = self.memory.allocate(4)
        self.memory.put(self.tape, bytes([1, 100, 128, 255]))
        self.memory.i(self.logic + 0x108, 2)
        self.memory.q(self.logic + 0x110, self.tape, self.tape + 4, self.tape + 4)
        self.card1, self.card2 = self.card(4), self.card(10)
        self.make_deque(self.down + 0x08, [self.card1, 0, self.card2], start=511)
        self.make_deque(self.down + 0x68, [self.card1])
        self.make_deque(self.up + 0x98, [self.card2])

    def node(self, battle=False):
        pointer = self.memory.allocate(0x200)
        self.memory.q(pointer, self.base + (BATTLE_LAYER_VPTR if battle else 0x1100000))
        return pointer

    def children(self, node, values):
        ccarray = self.memory.allocate(0x20)
        data = self.memory.allocate(16)
        pointers = self.memory.allocate(len(values) * 8 or 8)
        self.memory.q(node + 0xB8, ccarray)
        self.memory.q(ccarray + 0x18, data)
        self.memory.put(data, struct.pack("<IIQ", len(values), len(values), pointers))
        if values:
            self.memory.q(pointers, *values)
        return data

    def card(self, identifier):
        pointer = self.memory.allocate(0x188)
        for offset, value in ((0x48, identifier), (0x4C, 40), (0x50, 5), (0x54, 2065),
                              (0x58, 6700), (0x5C, 12), (0x74, 2),
                              (0x78, 2147483647), (0x7C, 580), (0x80, 2),
                              (0x84, -2), (0x88, 5880), (0x8C, 7000), (0x94, 3)):
            self.memory.i(pointer + offset, value)
        return pointer

    def make_deque(self, base, values, start=0):
        blocks = (start + len(values) + 511) // 512
        if not blocks:
            self.memory.q(base, 0, 0, 0, 0, 0, 0)
            return
        map_pointer = self.memory.allocate(blocks * 8)
        block_pointers = [self.memory.allocate(4096) for _ in range(blocks)]
        self.memory.q(map_pointer, *block_pointers)
        map_end = map_pointer + blocks * 8
        self.memory.q(base, map_pointer, map_pointer, map_end, map_end, start, len(values))
        for index, value in enumerate(values, start):
            self.memory.q(block_pointers[index // 512] + index % 512 * 8, value)

    def decoder(self, budgets=None, callback=None):
        return LiveBattleSnapshot(callback or self.memory.read, self.base, budgets=budgets)


class LiveBattleSnapshotTests(unittest.TestCase):
    def test_audited_evidence_is_bound_and_function_bytes_match_hashes(self):
        raw = EVIDENCE.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), EVIDENCE_SHA256)
        for function in json.loads(raw)["functions"]:
            data = bytes.fromhex(function["bytes_hex"])
            self.assertEqual(len(data), function["size_bytes"])
            self.assertEqual(sha256(data).hexdigest(), function["sha256"])
        raw = POSITION_EVIDENCE.read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), POSITION_EVIDENCE_SHA256)
        for function in json.loads(raw)["verification_functions"]:
            data = bytes.fromhex(function["bytes_hex"])
            self.assertEqual(len(data), function["size_bytes"])
            self.assertEqual(sha256(data).hexdigest(), function["sha256"])

    def test_complete_fields_signed_math_block_crossing_null_order_and_aliases(self):
        fixture = Fixture()
        before = dict(fixture.memory.data)
        result = fixture.decoder().snapshot()
        self.assertEqual(result["status"], "completed")
        state = result["state"]
        self.assertEqual((state["phase"], state["next_phase"], state["turn_internal"]), (4, 5, 12))
        self.assertEqual(state["current_side"], "down")
        self.assertEqual(state["players"]["down"]["wall_hp"], -10)
        self.assertEqual(state["players"]["down"]["zones"]["deck"], ["card-0001", None, "card-0002"])
        self.assertEqual(state["players"]["down"]["zones"]["field"], ["card-0001"])
        self.assertEqual(state["players"]["up"]["zones"]["grave"], ["card-0002"])
        self.assertEqual(state["cards"]["card-0001"]["attack"], -2147483647)
        self.assertEqual((state["cards"]["card-0001"]["hp"], state["cards"]["card-0001"]["hp_base"],
                          state["cards"]["card-0001"]["max_hp"]), (-2, 5880, 7000))
        self.assertEqual(state["random"]["tape"], [1, 100, -128, -1])
        self.assertEqual(state["random"]["bytes_sha256"], sha256(bytes([1, 100, 128, 255])).hexdigest())
        self.assertFalse(result["consistency"]["atomic"])
        self.assertEqual(before, fixture.memory.data)

    def test_no_public_addresses_uids_or_private_callback_error(self):
        fixture = Fixture()
        result = fixture.decoder().snapshot()
        raw = json.dumps(result)
        for pointer in (fixture.base, fixture.director, fixture.scene, fixture.layer, fixture.logic,
                        fixture.down, fixture.card1):
            self.assertNotIn(str(pointer), raw)
            self.assertNotIn(hex(pointer), raw)
        self.assertNotIn("private_diagnostics", result)
        private = fixture.decoder().snapshot(include_private=True)["private_diagnostics"]
        self.assertFalse(private["publishable"])
        self.assertEqual(private["battle_logic"], fixture.logic)
        def bad_read(address, size):
            raise RuntimeError("SECRET_ACCOUNT UID 123456 0xDEADBEEF")
        failed = fixture.decoder(callback=bad_read).snapshot()
        self.assertEqual(failed["status"], "error")
        self.assertNotIn("SECRET", json.dumps(failed))
        self.assertNotIn("state", failed)

    def test_no_director_no_scene_or_nonbattle_scene_is_explicit(self):
        for field in ("director", "scene", "layer"):
            fixture = Fixture()
            if field == "director":
                fixture.memory.q(fixture.base + DIRECTOR_GLOBAL, 0)
            elif field == "scene":
                fixture.memory.q(fixture.director + 0xB8, 0)
            else:
                fixture.memory.q(fixture.layer, fixture.base + 0x1100000)
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "not_battle_scene")
            self.assertNotIn("state", result)

    def test_cycle_and_two_distinct_layers_fail_instead_of_guessing(self):
        for variant, error in (("cycle", "scene_cycle_or_shared_node"),
                               ("ambiguous", "ambiguous_battle_layers")):
            fixture = Fixture()
            if variant == "cycle":
                fixture.children(fixture.layer, [fixture.scene])
            else:
                fixture.children(fixture.scene, [fixture.layer, fixture.node(battle=True)])
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error"]["code"], error)
            self.assertNotIn("state", result)

    def test_rng_position_phase_roots_card_fields_and_headers_changes_are_torn(self):
        for variant in ("rng_position", "phase", "root", "card", "deque_header", "tape"):
            fixture = Fixture()
            if variant == "rng_position":
                watched, size = fixture.logic + 0x108, 0x20
                mutate = lambda: fixture.memory.i(watched, 3)
            elif variant == "phase":
                watched, size = fixture.logic + 0x20, 0x22
                mutate = lambda: fixture.memory.i(watched, 6)
            elif variant == "root":
                watched, size = fixture.base + DIRECTOR_GLOBAL, 8
                mutate = lambda: fixture.memory.q(watched, 0)
            elif variant == "card":
                watched, size = fixture.card1 + 0x48, 0x50
                mutate = lambda: fixture.memory.i(fixture.card1 + 0x84, 100)
            elif variant == "deque_header":
                watched, size = fixture.down + 8, 0x30
                mutate = lambda: fixture.memory.q(watched + 0x28, 2)
            else:
                watched, size = fixture.tape, 4
                mutate = lambda: fixture.memory.put(watched, bytes([2, 100, 128, 255]))
            count = 0
            def hook(address, length):
                nonlocal count
                if (address, length) == (watched, size):
                    count += 1
                    if count == 2:
                        mutate()
            fixture.memory.hook = hook
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "torn", variant)
            self.assertNotIn("state", result)
            self.assertEqual(result["attempts"], 1)

    def test_explicit_retry_uses_new_state_and_cannot_reset_total_io_budget(self):
        fixture = Fixture()
        calls = 0
        def hook(address, size):
            nonlocal calls
            if address == fixture.tape:
                calls += 1
                if calls == 2:
                    fixture.memory.put(fixture.tape, bytes([2, 100, 128, 255]))
        fixture.memory.hook = hook
        result = fixture.decoder().snapshot(retries=1)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["state"]["random"]["tape"][0], 2)
        self.assertEqual(len(result["torn_attempts"]), 1)
        calls = 0
        small_budget = replace(SnapshotBudgets(), max_read_calls=15)
        result = fixture.decoder(small_budget).snapshot(retries=2)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "read_budget_exceeded")

    def test_tight_scene_deque_card_tape_and_byte_budgets(self):
        for change, error in (({"max_scene_nodes": 1}, "scene_node_budget_exceeded"),
                              ({"max_deque_items": 2}, "deque_item_budget_exceeded"),
                              ({"max_cards": 1}, "card_budget_exceeded"),
                              ({"max_tape_bytes": 3}, "rng_tape_budget_exceeded"),
                              ({"max_read_bytes": 10}, "read_budget_exceeded")):
            fixture = Fixture()
            result = fixture.decoder(replace(SnapshotBudgets(), **change)).snapshot()
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error"]["code"], error)
            self.assertNotIn("state", result)

    def test_invalid_deque_allocation_map_and_empty_start_fail_but_retained_capacity_passes(self):
        for values in ((0, 0x10001, 0x10001, 0, 999999999, 0),
                       (0x80000, 0x20000, 0x20008, 0x10000, 0, 1),
                       (0, 0, 0, 0, 1, 0)):
            fixture = Fixture()
            fixture.memory.q(fixture.down + 8, *values)
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "error")
            self.assertNotIn("state", result)
        fixture = Fixture()
        fixture.make_deque(fixture.down + 0x38, [], start=512)
        self.assertEqual(fixture.decoder().snapshot()["status"], "completed")

    def test_invalid_rng_header_and_negative_position_fail(self):
        for variant in ("header", "position"):
            fixture = Fixture()
            if variant == "header":
                fixture.memory.q(fixture.logic + 0x118, fixture.tape + 10, fixture.tape + 4)
            else:
                fixture.memory.i(fixture.logic + 0x108, -1)
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "error")
            self.assertNotIn("state", result)

    def test_empty_tape_and_position_equal_or_beyond_length_preserve_native_boundary(self):
        fixture = Fixture()
        for position in (4, 6):
            fixture.memory.i(fixture.logic + 0x108, position)
            result = fixture.decoder().snapshot()
            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["state"]["random"]["position"], position)
            self.assertEqual(result["state"]["random"]["position_within_tape"], position <= 4)
        fixture.memory.q(fixture.logic + 0x110, 0, 0, 0)
        result = fixture.decoder().snapshot()
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["state"]["random"]["tape"], [])
        self.assertFalse(result["state"]["random"]["normal_generated_domain"])

    def test_code_mismatch_short_bytes_and_typed_memoryview_fail_closed(self):
        fixture = Fixture()
        entry = fixture.evidence["verification_functions"][0]
        fixture.memory.put(fixture.base + int(entry["va"], 16), b"\x00")
        result = fixture.decoder().snapshot()
        self.assertEqual(result["error"]["code"], "library_code_mismatch")
        fixture = Fixture()
        def short(address, size):
            return fixture.memory.read(address, size)[:-1]
        result = fixture.decoder(callback=short).snapshot()
        self.assertEqual(result["error"]["code"], "short_or_invalid_memory_read")
        def typed(address, size):
            return memoryview(array("I", [0] * size))
        result = fixture.decoder(callback=typed).snapshot()
        self.assertEqual(result["error"]["code"], "short_or_invalid_memory_read")

    def test_bad_boolean_current_player_null_logic_and_invalid_api_rejected(self):
        for variant in ("boolean", "current", "logic"):
            fixture = Fixture()
            if variant == "boolean":
                fixture.memory.put(fixture.logic + 0x3C, b"\x02")
            elif variant == "current":
                fixture.memory.q(fixture.logic + 0x10, fixture.scene)
            else:
                fixture.memory.q(fixture.layer + 0x1D8, 0)
            self.assertEqual(fixture.decoder().snapshot()["status"], "error")
        fixture = Fixture()
        for retries in (True, -1, 3):
            with self.assertRaises(ValueError):
                fixture.decoder().snapshot(retries=retries)
        with self.assertRaises(ValueError):
            LiveBattleSnapshot(fixture.memory.read, True)
        with self.assertRaises(ValueError):
            SnapshotBudgets(max_scene_nodes=0)

    def test_explicit_model_logic_and_scene_share_exact_sparse_state(self):
        fixture = Fixture()
        decoder = fixture.decoder()
        graph = decoder.snapshot()
        direct = decoder.snapshot_logic(fixture.logic)
        self.assertEqual(graph["state"], direct["state"])
        self.assertEqual(graph["locator"], "cocos_scene_graph")
        self.assertEqual(direct["locator"], "explicit_model_logic_pointer")
        self.assertEqual(direct["kind"], "read_only_model_logic_snapshot")
        self.assertEqual(direct["state"]["players"]["down"]["zones"]["deck"],
                         ["card-0001", None, "card-0002"])

    def test_explicit_model_mode_never_reads_or_fabricates_cocos_roots(self):
        fixture = Fixture()
        forbidden = [(fixture.base + DIRECTOR_GLOBAL, 8), (fixture.director, 0xD0),
                     (fixture.scene, 0x200), (fixture.layer, 0x200)]
        def callback(address, count):
            if any(address < start + size and address + count > start for start, size in forbidden):
                raise RuntimeError("Unexpected fabricated scene read")
            return fixture.memory.read(address, count)
        result = fixture.decoder(callback=callback).snapshot_logic(fixture.logic, include_private=True)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["private_diagnostics"]["battle_logic"], fixture.logic)
        self.assertNotIn("battle_layer", result["private_diagnostics"])
        self.assertNotIn("director", result["private_diagnostics"])

    def test_explicit_model_pointer_validation_has_no_io_or_private_error(self):
        fixture = Fixture()
        decoder = fixture.decoder()
        for pointer in (None, True, 0, -8, 4095, 4097, "0x1000", (1 << 64) - 8):
            with self.subTest(pointer=pointer), self.assertRaises(ValueError):
                decoder.snapshot_logic(pointer)
        self.assertEqual(fixture.memory.log, [])
        result = decoder.snapshot_logic(0x7FFF0000)
        self.assertEqual(result["status"], "error")
        self.assertNotIn("state", result)
        self.assertNotIn(str(0x7FFF0000), json.dumps(result))

    def test_explicit_model_mode_retains_code_and_budget_fences(self):
        fixture = Fixture()
        entry = fixture.evidence["verification_functions"][0]
        fixture.memory.put(fixture.base + int(entry["va"], 16), b"\0")
        result = fixture.decoder().snapshot_logic(fixture.logic)
        self.assertEqual(result["error"]["code"], "library_code_mismatch")
        fixture = Fixture()
        result = fixture.decoder(replace(SnapshotBudgets(), max_read_bytes=10)).snapshot_logic(fixture.logic)
        self.assertEqual(result["error"]["code"], "read_budget_exceeded")

    def test_explicit_model_torn_state_never_returns_partial_state(self):
        fixture = Fixture()
        reads = 0
        def hook(address, size):
            nonlocal reads
            if address == fixture.logic + 0x20 and size == 0x22:
                reads += 1
                if reads == 2:
                    fixture.memory.i(address + 8, 13)
        fixture.memory.hook = hook
        result = fixture.decoder().snapshot_logic(fixture.logic)
        self.assertEqual(result["status"], "torn")
        self.assertNotIn("state", result)

    def test_explicit_model_loop_reads_each_state_without_a_scene(self):
        fixture = Fixture()
        fixture.memory.q(fixture.base + DIRECTOR_GLOBAL, 0)
        decoder = fixture.decoder()
        states = []
        for turn, hp in ((1, 100), (2, 50), (3, -7)):
            fixture.memory.i(fixture.logic + 0x28, turn)
            fixture.memory.i(fixture.card1 + 0x84, hp)
            result = decoder.snapshot_logic(fixture.logic)
            self.assertEqual(result["status"], "completed")
            states.append((result["state"]["turn_internal"], result["state"]["cards"]["card-0001"]["hp"]))
        self.assertEqual(states, [(1, 100), (2, 50), (3, -7)])
        self.assertEqual(decoder.snapshot()["status"], "not_battle_scene")

    def test_compacted_field_keeps_native_noncontiguous_positions(self):
        fixture = Fixture()
        fixture.make_deque(fixture.down + 8, [])
        fixture.make_deque(fixture.down + 0x68, [fixture.card1, fixture.card2])
        fixture.memory.i(fixture.card1 + 0x10, 1)
        fixture.memory.i(fixture.card2 + 0x10, 7)
        before = dict(fixture.memory.data)
        result = fixture.decoder().snapshot()
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["state"]["players"]["down"]["zones"]["field"],
                         ["card-0001", "card-0002"])
        self.assertEqual([result["state"]["cards"][alias]["position"]
                          for alias in ("card-0001", "card-0002")], [1, 7])
        self.assertEqual(fixture.memory.data, before)
        self.assertEqual(result["source"]["decoder_revision"], 3)

    def test_position_signed32_domain_alias_fence_and_both_locators(self):
        for position in (-2147483648, -1, 0, 2147483647):
            fixture = Fixture()
            fixture.memory.i(fixture.card1 + 0x10, position)
            scene = fixture.decoder().snapshot()
            self.assertEqual(scene["status"], "completed")
            self.assertEqual(scene["state"]["cards"]["card-0001"]["position"], position)
            # Same Card occurs in deck and field: capture once plus one fence.
            self.assertEqual(fixture.memory.log.count((fixture.card1 + 0x10, 4)), 2)
            direct = fixture.decoder().snapshot_logic(fixture.logic)
            self.assertEqual(scene["state"], direct["state"])

    def test_position_torn_is_rejected_or_explicitly_retried(self):
        for model in (False, True):
            for retries in (0, 1):
                fixture = Fixture()
                reads = 0
                def hook(address, size):
                    nonlocal reads
                    if address == fixture.card1 + 0x10 and size == 4:
                        reads += 1
                        if reads == 2:
                            fixture.memory.i(address, 9)
                fixture.memory.hook = hook
                decoder = fixture.decoder()
                result = (decoder.snapshot_logic(fixture.logic, retries=retries) if model
                          else decoder.snapshot(retries=retries))
                if retries:
                    self.assertEqual(result["status"], "completed")
                    self.assertEqual(result["state"]["cards"]["card-0001"]["position"], 9)
                    self.assertEqual(result["attempts"], 2)
                else:
                    self.assertEqual(result["status"], "torn")
                    self.assertNotIn("state", result)

    def test_new_position_consumer_bytes_are_checked_before_each_snapshot(self):
        for model in (False, True):
            fixture = Fixture()
            decoder = fixture.decoder()
            first = (decoder.snapshot_logic(fixture.logic) if model else decoder.snapshot())
            self.assertEqual(first["status"], "completed")
            entry = fixture.position_evidence["verification_functions"][0]
            fixture.memory.put(fixture.base + int(entry["va"], 16), b"\0")
            result = (decoder.snapshot_logic(fixture.logic) if model else decoder.snapshot())
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error"]["code"], "library_code_mismatch")
            self.assertNotIn("state", result)


if __name__ == "__main__":
    unittest.main()
