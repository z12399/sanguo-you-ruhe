"""Portable host-only terminal identity guard tests; no VM or ELF required."""
from copy import deepcopy
from types import SimpleNamespace
import unittest

from sanguo._guild_boss import primary_hp as ledger
from sanguo._guild_boss import primary_hp_native as native


class PrimaryHPTerminalGuardTests(unittest.TestCase):
    """Use synthetic memory values; never construct a native runtime."""

    def fixture(self):
        pointer, owner, source = 0x20001000, 0x20000200, 0x20000100
        state = ledger.new_state()
        ledger.bind_before_original_ctor(
            state, primary_pointer=pointer, generation=1,
            source_Card_pointer=source, original_up_vector_slot=0,
            constructor_event_ref={"host_fixture": True}, owner_player=owner,
        )
        state["collector"] = {
            "expected": {
                "source_Card_pointer": source, "position": 0,
                "source_Card_id": 586,
            },
            "up_owner": owner, "binding_verified": True, "dead_seen": False,
            "guest_pending": [], "stack": [], "journal_cursor": 0,
            "host_channel_installed": True, "captured_terminal_HP": None,
        }
        word = (1000).to_bytes(4, "little")
        ledger.start_combat(
            state, hp_word=word, max_word=word,
            original_binding_verified=True,
        )
        memory = {
            pointer: owner, pointer + 0x48: 586,
            pointer + 0x84: 1000, pointer + 0x8C: 1000,
        }
        reads, flushed, journal_rows = [], [], []

        def read(address, signed=False):
            reads.append(address)
            return memory[address]

        oracle = SimpleNamespace(
            allocations={pointer: 0x190}, freed_allocations={},
            read32=read, read64=read,
        )
        engine = SimpleNamespace(oracle=oracle)
        setattr(engine, ledger.STATE, state)
        tap = native.Tap.__new__(native.Tap)
        tap.engine, tap.o = engine, oracle
        tap.profile = deepcopy(native.PROFILE)
        # No guest API or emulator call is made by this boundary fixture.
        tap.flush_host_return = lambda: flushed.append(True)
        tap.journal = SimpleNamespace(
            save=lambda stage, value: journal_rows.append((stage, deepcopy(value)))
        )
        tap.gate = SimpleNamespace(check=lambda: None)
        return tap, pointer, memory, reads, flushed, journal_rows

    def project(self, raw):
        return native.project_completed(
            raw, whole_CP_equal=True, source_pins_current=True,
            raw_saved_before_projection=True,
        )

    def assert_unknown(self, alter, *, no_reads=False):
        tap, pointer, memory, reads, flushed, rows = self.fixture()
        alter(tap, pointer, memory)
        raw = tap.snapshot_terminal_unsealed()
        self.assertIs(raw["source_complete"], False)
        self.assertIsNone(raw["terminal_HP"])
        self.assertTrue(raw["ledger"]["issues"])
        answer = self.project(raw)
        self.assertEqual(answer["status"], "Unknown")
        self.assertIsNone(answer["certified_selected_primary_available_HP_damage"])
        self.assertTrue(rows)
        if no_reads:
            self.assertEqual(reads, [])
            self.assertEqual(flushed, [])

    def test_live_original_binding_control(self):
        tap, pointer, memory, reads, flushed, rows = self.fixture()
        raw = tap.snapshot_terminal_unsealed()
        self.assertIs(raw["source_complete"], True)
        self.assertEqual(raw["terminal_HP"], 1000)
        self.assertEqual(self.project(raw)["certified_selected_primary_available_HP_damage"], 0)
        guards = [row for row in raw["ledger"]["raw"]
                  if row["kind"] == "terminal_original_primary_binding_guard"]
        self.assertEqual(len(guards), 1)
        self.assertIs(guards[0]["owner_CardID_equal"], True)
        self.assertEqual(len(flushed), 1)

    def test_freed_allocation_is_unknown_without_dereference(self):
        self.assert_unknown(lambda tap, p, mem: tap.o.allocations.pop(p), no_reads=True)

    def test_freed_history_rejects_artificial_reinserted_allocation(self):
        self.assert_unknown(
            lambda tap, p, mem: tap.o.freed_allocations.update({p: 0x190}),
            no_reads=True,
        )

    def test_undersized_allocation_is_unknown_without_dereference(self):
        self.assert_unknown(
            lambda tap, p, mem: tap.o.allocations.update({p: 0x80}),
            no_reads=True,
        )

    def test_wrong_current_owner_is_unknown(self):
        self.assert_unknown(lambda tap, p, mem: mem.update({p: 0x20009900}))

    def test_wrong_current_CardID_is_unknown(self):
        self.assert_unknown(lambda tap, p, mem: mem.update({p + 0x48: 587}))

    def test_source_slot_and_generation_metadata_must_match(self):
        for field, value in [
            ("source_Card_pointer", 0x20000300),
            ("original_up_vector_slot", 1), ("generation", 2),
            ("generation", True),
        ]:
            with self.subTest(field=field, value=value):
                self.assert_unknown(
                    lambda tap, p, mem: tap.state["binding"].update({field: value})
                )

    def test_dead_unverified_or_wrong_bound_owner_is_unknown(self):
        for field, value in [
            ("dead_seen", True), ("binding_verified", False),
            ("up_owner", 0x20000400),
        ]:
            with self.subTest(field=field):
                self.assert_unknown(
                    lambda tap, p, mem: tap.state["collector"].update({field: value})
                )

    def test_missing_binding_is_unknown_without_dereference(self):
        self.assert_unknown(
            lambda tap, p, mem: tap.state.update(binding=None), no_reads=True,
        )

    def test_terminal_guard_reads_replaced_checkpoint_sidecar_dictionary(self):
        tap, pointer, memory, reads, flushed, rows = self.fixture()
        original = tap.state
        restored = deepcopy(original)
        original["collector"]["binding_verified"] = False
        setattr(tap.engine, ledger.STATE, restored)
        raw = tap.snapshot_terminal_unsealed()
        self.assertIs(tap.state, restored)
        self.assertIsNot(tap.state, original)
        self.assertIs(raw["source_complete"], True)
        self.assertEqual(self.project(raw)["certified_selected_primary_available_HP_damage"], 0)


if __name__ == "__main__":
    unittest.main()
