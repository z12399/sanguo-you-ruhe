from dataclasses import replace
import json
import struct
import unittest

from sanguo.live_replay_snapshot import (
    CLIENT_GLOBAL, CLIENT_GUARD, CLIENT_GOT, GUARD_GOT, EVIDENCE, METADATA_EVIDENCE, DATETIME_EVIDENCE,
    LiveReplaySnapshot, REPLAY_OFFSET, ReplayBudgets,
)


class Memory:
    def __init__(self):
        self.data, self.calls, self.hook = {}, [], None
        self.next = 0x60000000

    def put(self, address, raw):
        self.data.update({address + index: value for index, value in enumerate(raw)})

    def allocate(self, size):
        address = self.next
        self.next += (size + 255) & ~255
        self.put(address, bytes(size))
        return address

    def q(self, address, *values):
        self.put(address, struct.pack(f"<{len(values)}Q", *values))

    def i(self, address, *values):
        self.put(address, struct.pack(f"<{len(values)}i", *values))

    def read(self, address, size):
        self.calls.append((address, size))
        if self.hook:
            result = self.hook(address, size)
            if result is not None:
                return result
        return bytes(self.data[address + index] for index in range(size))


class Fixture:
    def __init__(self, *, empty=False):
        self.memory, self.base = Memory(), 0x10000000
        for path in (EVIDENCE, METADATA_EVIDENCE, DATETIME_EVIDENCE):
            evidence = json.loads(path.read_text(encoding="utf-8"))
            for item in evidence["verification_functions"]:
                self.memory.put(self.base + int(item["va"], 16), bytes.fromhex(item["bytes_hex"]))
        self.memory.q(self.base + CLIENT_GOT, self.base + CLIENT_GLOBAL)
        self.memory.q(self.base + GUARD_GOT, self.base + CLIENT_GUARD)
        self.memory.put(self.base + CLIENT_GUARD, b"\1")
        self.replay = self.base + CLIENT_GLOBAL + REPLAY_OFFSET
        self.memory.put(self.replay, bytes(0x150))
        for offset in (0xF8, 0x110, 0x128):
            self.memory.q(self.replay + offset, self.replay + offset, self.replay + offset, 0)
        # These are deliberately non-parseable player names; decoder must never read them.
        self.memory.put(self.replay, b"PRIVATE-NAME-DOWN-SECRET!"[:24])
        self.memory.put(self.replay + 0x68, b"PRIVATE-NAME-UP-SECRET!!!"[:24])
        self.u1, self.u2 = 0x1122334455667788, 0x8877665544332211
        if empty:
            return
        for offset, uid in ((0, self.u1), (0x68, self.u2)):
            side = self.replay + offset
            for field, value in ((0x18, 3), (0x1C, 220), (0x20, 70), (0x24, 123456),
                                 (0x28, 7), (0x2C, -1), (0x60, 99)):
                self.memory.i(side + field, value)
            self.memory.put(side + 0x30, struct.pack("<QiiiH", uid, 11, 60, 4321, 65535))
        self.down_cards = self.vector(self.replay + 0x48, [self.card(self.u1), self.card(self.u2), self.card(0)])
        self.up_cards = self.vector(self.replay + 0xB0, [self.card(self.u1), self.card(0)])
        self.tape = self.memory.allocate(5)
        self.memory.put(self.tape, bytes([1, 100, 50, 128, 255]))
        self.memory.i(self.replay + 0xD0, 2)
        self.memory.q(self.replay + 0xD8, self.tape, self.tape + 5, self.tape + 5)
        self.memory.i(self.replay + 0xF0, 123)
        self.list(self.replay + 0xF8, [struct.pack("<B3x6i", 0, 514, 60, 5, 2000, 6708, 1)])
        self.list(self.replay + 0x110, [struct.pack("<B3x2i", 1, 2, 30)])
        self.list(self.replay + 0x128, [struct.pack("<i", value) for value in (4, -3)])
        self.memory.put(self.replay + 0x140, bytes(range(16)))

    @staticmethod
    def card(uid):
        raw = bytearray(64)
        struct.pack_into("<Qiff", raw, 0, uid, 220, 123.5, 456.25)
        for offset, value in ((0x14, 70), (0x18, 1234), (0x1C, 3), (0x20, 2),
                              (0x24, 2000), (0x28, 6708), (0x2C, 1), (0x30, 7), (0x34, 9)):
            struct.pack_into("<i", raw, offset, value)
        struct.pack_into("<HH", raw, 0x38, 65535, 9)
        return bytes(raw)

    def vector(self, pointer, values):
        array = self.memory.allocate(len(values) * 64)
        self.memory.put(array, b"".join(values))
        self.memory.q(pointer, array, array + len(values) * 64, array + len(values) * 64)
        return array

    def list(self, sentinel, payloads):
        nodes = [self.memory.allocate(16 + len(payload)) for payload in payloads]
        self.memory.q(sentinel, nodes[-1] if nodes else sentinel, nodes[0] if nodes else sentinel, len(nodes))
        for index, (node, payload) in enumerate(zip(nodes, payloads)):
            self.memory.q(node, nodes[index - 1] if index else sentinel, nodes[index + 1] if index + 1 < len(nodes) else sentinel)
            self.memory.put(node + 16, payload)

    def snapshot(self, **kwargs):
        return LiveReplaySnapshot(self.memory.read, self.base).snapshot(**kwargs)


class LiveReplaySnapshotTest(unittest.TestCase):
    def test_complete_initial_source_fourteen_fields_and_native_metadata(self):
        fixture = Fixture()
        result = fixture.snapshot()
        self.assertEqual(result["status"], "completed")
        state = result["state"]
        card = state["players"]["down"]["cards"][0]["card"]
        self.assertEqual(set(card), {"uid", "id", "attack", "hp", "level", "exp", "stars", "bless", "inscription", "rune", "skin", "evolve", "lucky", "locked"})
        self.assertEqual((card["attack"], card["hp"], card["locked"], card["exp"], card["bless"], card["lucky"]), (123.5, 456.25, 65535, 1234, 2, 9))
        self.assertEqual(state["players"]["down"]["strategy"], {"uid": 1, "id": 11, "level": 60, "exp": 4321, "locked": 65535})
        self.assertEqual(state["players"]["up"]["strategy_round_gate"], 7)
        self.assertEqual(state["players"]["up"]["initial_wall_hp"], 123456)
        self.assertEqual(state["random"]["signed_byte_getter_values"], [1, 100, 50, -128, -1])
        self.assertEqual(state["random"]["position"], 2)
        self.assertFalse(state["random"]["existing_native_runner_tape_domain"])
        self.assertEqual(state["special_info"]["extra_cards"][0]["rune"], 6708)
        self.assertEqual(state["special_info"]["victory_conditions"], [{"down": True, "type": 2, "value": 30}])
        self.assertEqual(state["strategy_command_turns"]["values"], [4, -3])
        self.assertIsNone(state["external_inputs"]["max_native_turns"])
        self.assertEqual(state["time"]["json_fields"]["year"], 256)
        self.assertEqual(state["time"]["native_fields"]["weekday"], 3340)
        self.assertEqual(state["time"]["native_fields"]["year_day"], 3854)
        self.assertNotIn("padding_0c_0f", state["time"])
        self.assertEqual(state["time"]["json_omits_native_fields"], ["weekday", "year_day"])

    def test_datetime_last_two_signed_shorts_are_raw_not_calendar_derived(self):
        fixture = Fixture()
        fixture.memory.put(fixture.replay + 0x140, struct.pack("<8h", 2026, 10, 31, 17, 3, 4, -32768, -1))
        result = fixture.snapshot()
        self.assertEqual(result["status"], "completed")
        value = result["state"]["time"]
        self.assertEqual(value["native_fields"], {"year": 2026, "month": 10, "day": 31,
            "hour": 17, "minute": 3, "second": 4, "weekday": -32768, "year_day": -1})
        self.assertEqual(value["json_fields"], {k: v for k, v in value["native_fields"].items()
                                                if k not in {"weekday", "year_day"}})

    def test_datetime_missing_bytes_or_short_read_never_fills_zero(self):
        for mode in ("missing", "short"):
            fixture = Fixture()
            if mode == "missing":
                for offset in range(12, 16):
                    del fixture.memory.data[fixture.replay + 0x140 + offset]
            else:
                fixture.memory.hook = lambda address, size: bytes(12) if address == fixture.replay + 0x140 else None
            result = fixture.snapshot()
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error_code"], "memory_read_failed" if mode == "missing" else "short_memory_read")
            self.assertNotIn("state", result)

    def test_datetime_weekday_and_year_day_are_in_second_pass_fence(self):
        for offset in (12, 14):
            fixture, reads = Fixture(), 0
            def hook(address, size):
                nonlocal reads
                if address == fixture.replay + 0x140:
                    reads += 1
                    if reads == 2:
                        fixture.memory.put(address + offset, struct.pack("<h", -123))
            fixture.memory.hook = hook
            result = fixture.snapshot()
            self.assertEqual(result["status"], "torn")
            self.assertNotIn("state", result)

    def test_frozen_json_bridge_still_projects_six_keys_without_backfilling_two(self):
        from sanguo.native_replay import replay_json_from_snapshot
        fixture = Fixture()
        fixture.memory.put(fixture.replay + 0x140, struct.pack("<8h", 2026, 10, 31, 17, 3, 4, 5, 303))
        for offset in (0, 0x68):
            fixture.memory.i(fixture.replay + offset + 0x60, 0)
        for begin, count in ((fixture.down_cards, 3), (fixture.up_cards, 2)):
            for index in range(count):
                fixture.memory.put(begin + index * 64 + 0x3A, b"\0\0")
        fixture.memory.i(fixture.replay + 0xD0, 0)
        fixture.memory.i(fixture.replay + 0xF0, 0)
        fixture.memory.put(fixture.tape, bytes([1, 100, 50, 2, 3]))
        snapshot = fixture.snapshot()
        self.assertEqual(snapshot["state"]["time"]["native_fields"]["year_day"], 303)
        bridge = replay_json_from_snapshot(snapshot, name_aliases={"down": "anon-down", "up": "anon-up"},
            input_source={"kind": "synthetic", "description": "人工快照的六鍵JSON投影回歸，沒有帳號資料。"})
        self.assertEqual(bridge["native_replay_json"]["time"], snapshot["state"]["time"]["json_fields"])
        self.assertEqual(set(bridge["native_replay_json"]["time"]), {"year", "month", "day", "hour", "minute", "second"})

    def test_new_datetime_code_fingerprint_is_required_and_fenced(self):
        fixture = Fixture()
        address = fixture.base + 0xA9C694
        fixture.memory.put(address, b"\xff")
        result = fixture.snapshot()
        self.assertEqual(result["error_code"], "library_code_mismatch")
        fixture, reads = Fixture(), 0
        def hook(pointer, size):
            nonlocal reads
            if pointer == address:
                reads += 1
                if reads == 2:
                    fixture.memory.put(pointer, b"\xff")
        fixture.memory.hook = hook
        self.assertEqual(fixture.snapshot()["status"], "torn")

    def test_aliases_preserve_zero_and_cross_side_identity_without_merging_instances(self):
        state = Fixture().snapshot()["state"]
        down, up = (state["players"][side]["cards"] for side in ("down", "up"))
        self.assertEqual([row["card"]["uid"] for row in down], [1, 2, 0])
        self.assertEqual([row["card"]["uid"] for row in up], [1, 0])
        self.assertNotEqual(down[0]["instance_alias"], up[0]["instance_alias"])
        self.assertEqual(len(down) + len(up), 5)
        fixture = Fixture()
        for offset in (0x30, 0x98):
            fixture.memory.q(fixture.replay + offset, 0)
        state = fixture.snapshot()["state"]
        self.assertEqual([state["players"][side]["strategy"]["uid"] for side in ("down", "up")], [0, 0])

    def test_public_privacy_names_never_read_and_raw_uids_addresses_opt_in(self):
        fixture = Fixture()
        result = fixture.snapshot()
        public = json.dumps(result, allow_nan=False)
        for value in (str(fixture.u1), str(fixture.u2), hex(fixture.replay), str(fixture.replay), "PRIVATE-NAME"):
            self.assertNotIn(value, public)
        for pointer, length in fixture.memory.calls:
            self.assertFalse(any(pointer < begin + 24 and pointer + length > begin
                                 for begin in (fixture.replay, fixture.replay + 0x68)))
        result = fixture.snapshot(includePrivate=True)
        self.assertTrue(result["private_diagnostics"]["do_not_publish_or_commit"])
        self.assertEqual(result["private_diagnostics"]["replay_address"], fixture.replay)
        self.assertIn(str(fixture.u1), json.dumps(result["private_diagnostics"]))
        for side in ("down", "up"):
            self.assertEqual(result["state"]["players"][side]["fields"]["0x18"], 1)
            self.assertEqual(result["state"]["players"][side]["fields"]["0x2c"], 1)
            self.assertEqual(result["private_diagnostics"]["side_identifiers"][side], {"playerid": 3, "serverid": -1})
        with self.assertRaises(TypeError):
            fixture.snapshot(includePrivate=1)

    def test_empty_or_uninitialized_replay_not_available(self):
        fixture = Fixture(empty=True)
        self.assertEqual(fixture.snapshot()["status"], "not_available")
        fixture.memory.put(fixture.base + CLIENT_GUARD, b"\0")
        result = fixture.snapshot()
        self.assertEqual(result["reason"], "client_singleton_not_initialized")
        self.assertNotIn("state", result)

    def test_short_read_fails_without_partial_state_or_callback_message(self):
        fixture = Fixture()
        fixture.memory.hook = lambda address, size: b"" if address == fixture.tape else None
        result = fixture.snapshot()
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_code"], "short_memory_read")
        self.assertNotIn("state", result)

    def test_torn_known_payload_is_rejected_on_second_read(self):
        fixture = Fixture()
        reads = 0
        def hook(address, size):
            nonlocal reads
            if address == fixture.down_cards:
                reads += 1
                if reads == 2:
                    fixture.memory.put(address + 0x14, struct.pack("<i", 71))
        fixture.memory.hook = hook
        result = fixture.snapshot()
        self.assertEqual(result["status"], "torn")
        self.assertNotIn("state", result)

    def test_torn_root_can_retry_from_a_fresh_capture(self):
        fixture = Fixture()
        reads = 0
        def hook(address, size):
            nonlocal reads
            if address == fixture.base + CLIENT_GUARD:
                reads += 1
                if reads == 2:
                    fixture.memory.put(address, b"\3")
        fixture.memory.hook = hook
        result = fixture.snapshot(retries=1)
        self.assertEqual((result["status"], result["attempts"]), ("completed", 2))

    def test_invalid_code_and_wrong_singleton_relocation_fail(self):
        fixture = Fixture()
        fixture.memory.put(fixture.base + 0x7BCE3C, b"\0")
        self.assertEqual(fixture.snapshot()["error_code"], "library_code_mismatch")
        fixture = Fixture()
        fixture.memory.q(fixture.base + CLIENT_GOT, fixture.base + CLIENT_GLOBAL + 8)
        self.assertEqual(fixture.snapshot()["error_code"], "singleton_relocation_mismatch")

    def test_budgets_prevent_unbounded_containers_and_reads(self):
        fixture = Fixture()
        decoder = LiveReplaySnapshot(fixture.memory.read, fixture.base,
                                     budgets=replace(ReplayBudgets(), max_cards_per_side=1))
        self.assertEqual(decoder.snapshot()["error_code"], "vector_item_budget_exceeded")
        decoder = LiveReplaySnapshot(fixture.memory.read, fixture.base,
                                     budgets=replace(ReplayBudgets(), max_read_calls=1))
        self.assertEqual(decoder.snapshot()["error_code"], "read_budget_exceeded")
        fixture = Fixture()
        fixture.memory.q(fixture.replay + 0xF8 + 16, 9999)
        self.assertEqual(fixture.snapshot()["error_code"], "list_item_budget_exceeded")

    def test_invalid_list_backlinks_cycle_and_nonfinite_values_block(self):
        fixture = Fixture()
        node = struct.unpack("<Q", fixture.memory.read(fixture.replay + 0xF8 + 8, 8))[0]
        fixture.memory.q(node, node)
        self.assertEqual(fixture.snapshot()["error_code"], "list_backlink_mismatch")
        for offset in (12, 16):
            for bits in (0x7FC00000, 0x7F800000, 0xFF800000):
                fixture = Fixture()
                fixture.memory.put(fixture.down_cards + offset, struct.pack("<I", bits))
                self.assertEqual(fixture.snapshot()["error_code"], "nonfinite_card_float32")

    def test_pointer_headers_cannot_redirect_payload_reads_into_private_name_headers(self):
        fixture = Fixture()
        fixture.memory.q(fixture.replay + 0x48, fixture.replay, fixture.replay + 64, fixture.replay + 64)
        result = fixture.snapshot()
        self.assertEqual(result["error_code"], "privacy_range_overlap")
        self.assertNotIn("state", result)

    def test_strategy_uids_have_a_separate_namespace(self):
        fixture = Fixture()
        fixture.memory.q(fixture.replay + 0x30, fixture.u2)
        fixture.memory.q(fixture.replay + 0x98, fixture.u1)
        state = fixture.snapshot()["state"]
        self.assertEqual(state["players"]["down"]["strategy"]["uid"], 1)
        self.assertEqual(state["players"]["down"]["cards"][1]["card"]["uid"], 2)
        self.assertEqual(state["players"]["down"]["strategy_uid_alias"], "strategy-uid-0001")

    def test_code_fingerprint_is_rechecked_in_the_second_pass(self):
        fixture = Fixture()
        address, seen = fixture.base + 0x7BCE3C, 0
        def hook(pointer, size):
            nonlocal seen
            if pointer == address:
                seen += 1
                if seen == 2:
                    fixture.memory.put(pointer, b"\0")
        fixture.memory.hook = hook
        self.assertEqual(fixture.snapshot()["status"], "torn")


if __name__ == "__main__":
    unittest.main()
