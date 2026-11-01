import importlib.util
import json
import os
from pathlib import Path
import struct
import tempfile
from types import SimpleNamespace
import unittest
from hashlib import sha256

from sanguo.native_battle import FrozenXmlProvider, NativeBattle
from sanguo.native_oracle import NativeOracleError


class FakeMemory:
    def __init__(self):
        self.memory = bytearray(1 << 20)
        self.registers = {}

    def mem_write(self, address, data):
        self.memory[address:address + len(data)] = data

    def mem_read(self, address, size):
        return bytes(self.memory[address:address + size])

    def reg_write(self, register, value):
        self.registers[register] = value


class FakeOracle:
    def __init__(self):
        self.uc = FakeMemory()
        self.regs = SimpleNamespace(UC_ARM64_REG_D0=64)
        self.cursor = 4096
        self.stub_handlers = {}
        self.symbols = {}
        self.overrides = []
        self.calls = []

    def write_memory(self, address, payload):
        return self.uc.mem_write(address, payload)

    def allocate(self, size):
        address = self.cursor
        self.cursor += max(16, (size + 15) & ~15)
        return address

    def bytes(self, raw):
        address = self.allocate(len(raw) + 1)
        self.uc.mem_write(address, raw + b"\0")
        return address

    def string(self, address, maximum=1_000_000):
        raw = self.uc.mem_read(address, min(maximum, (1 << 20) - address))
        if b"\0" not in raw:
            raise NativeOracleError("Unterminated native string")
        return raw.split(b"\0", 1)[0]

    def write64(self, address, value):
        self.uc.mem_write(address, struct.pack("<Q", value))

    def read64(self, address):
        return struct.unpack("<Q", self.uc.mem_read(address, 8))[0]

    def read32(self, address, *, signed=False):
        return struct.unpack("<i" if signed else "<I", self.uc.mem_read(address, 4))[0]

    def write32(self, address, value):
        self.uc.mem_write(address, struct.pack("<I", value & 0xFFFFFFFF))

    def make_stub(self, name, callback):
        self.stub_handlers[name] = callback
        return self.allocate(16)

    def override(self, symbol, callback, *, label):
        self.overrides.append({"symbol": symbol, "label": label})

    def checkpoint(self):
        return {"owner": self, "memory": bytes(self.uc.memory), "cursor": self.cursor,
                "calls": len(self.calls), "handlers": dict(self.stub_handlers)}

    def restore(self, checkpoint):
        if checkpoint["owner"] is not self or checkpoint["handlers"] != self.stub_handlers:
            raise NativeOracleError("Native boundaries changed after checkpoint")
        self.uc.memory[:] = checkpoint["memory"]
        self.cursor = checkpoint["cursor"]
        del self.calls[checkpoint["calls"]:]


class NativeBattleBoundariesTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.repository = Path(self.temporary.name)
        self.xml = self.repository / "frozen.xml"
        self.raw = b'<CardRoot><Card ID="10"/></CardRoot>'
        self.xml.write_bytes(self.raw)
        self.manifest = self.repository / "evidence/client-resources/game-google-0.43.3/manifest.json"
        self.manifest.parent.mkdir(parents=True)
        self.manifest.write_text(json.dumps({
            "kind": "complete_packaged_config_snapshot",
            "scope": {"package": "org.longs.cardgame.google", "release": "0.43.3",
                      "hot_update_included": False},
            "members": [{"member": "assets/config/CardBaseInfo.xml", "path": "frozen.xml",
                         "bytes": len(self.raw), "sha256": sha256(self.raw).hexdigest()}]
        }), encoding="utf-8")
        self.oracle = FakeOracle()
        self.battle = NativeBattle("unused", self.repository, oracle=self.oracle, observe=False)

    def test_unknown_manifest_kind_rejected(self):
        document = json.loads(self.manifest.read_text(encoding="utf-8"))
        document["kind"] = "unverified_other_overlay"
        self.manifest.write_text(json.dumps(document), encoding="utf-8")
        with self.assertRaisesRegex(NativeOracleError, "kind/scope"):
            FrozenXmlProvider(self.repository)

    def test_explicit_cache_candidate_preserves_unverified_scope(self):
        document = json.loads(self.manifest.read_text(encoding="utf-8"))
        document["kind"] = "runtime_cache_overlay_candidate"
        document["scope"].update(release="0.43.3.18", base_release="0.43.3",
                                  hot_update_included=True, effective_search_path_verified=False,
                                  server_equivalence_verified=False)
        self.manifest.write_text(json.dumps(document), encoding="utf-8")
        provider = FrozenXmlProvider(self.repository)
        self.assertEqual(provider.status, "observed_cache_candidate")
        self.assertIs(provider.scope["server_equivalence_verified"], False)

    def test_provider_accepts_only_explicit_manifest_aliases(self):
        provider = self.battle.provider
        self.assertEqual(provider.read("config/CardBaseInfo.xml"), self.raw)
        for path in ("../frozen.xml", str(self.xml), "config/Other.xml", "CONFIG/CardBaseInfo.xml"):
            with self.assertRaises(NativeOracleError):
                provider.read(path)

    def test_provider_rejects_tampered_original(self):
        self.xml.write_bytes(self.raw + b" ")
        with self.assertRaisesRegex(NativeOracleError, "differs"):
            self.battle.provider.read("CardBaseInfo.xml")

    def test_manifest_cannot_escape_repository(self):
        data = json.loads(self.manifest.read_text(encoding="utf-8"))
        data["members"][0]["path"] = "../unrelated.xml"
        self.manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(NativeOracleError, "escapes"):
            FrozenXmlProvider(self.repository)

    def test_strtod_writes_binary64_and_exact_endptr(self):
        text, end = self.oracle.bytes(b" -12.5e1x"), self.oracle.allocate(8)
        self.oracle.stub_handlers["strtod"](self.oracle, [text, end, 0, 0, 0, 0, 0, 0])
        value = struct.unpack("<d", struct.pack("<Q", self.oracle.uc.registers[64]))[0]
        self.assertEqual(value, -125.0)
        self.assertEqual(self.oracle.read64(end), text + 8)
        with self.assertRaises(NativeOracleError):
            self.oracle.stub_handlers["strtod"](self.oracle,
                [self.oracle.bytes(b"NaN"), 0, 0, 0, 0, 0, 0, 0])
        for raw in (b"0x1p2", b"1e-9999", b"5e-324", b"1e9999"):
            with self.assertRaises(NativeOracleError):
                self.oracle.stub_handlers["strtod"](self.oracle,
                    [self.oracle.bytes(raw), 0, 0, 0, 0, 0, 0, 0])

    def test_checked_strlen_stops_at_object_bound(self):
        text = self.oracle.bytes(b"abc")
        handler = self.oracle.stub_handlers["__strlen_chk"]
        self.assertEqual(handler(self.oracle, [text, 4]), 3)
        with self.assertRaises(NativeOracleError):
            handler(self.oracle, [text, 3])

    def test_sscanf_support_is_narrow_and_numeric(self):
        text, fmt, result = self.oracle.bytes(b" -73 trailing"), self.oracle.bytes(b"%d"), self.oracle.allocate(4)
        self.assertEqual(self.oracle.stub_handlers["sscanf"](self.oracle, [text, fmt, result]), 1)
        self.assertEqual(struct.unpack("<i", self.oracle.uc.mem_read(result, 4))[0], -73)
        with self.assertRaises(NativeOracleError):
            self.oracle.stub_handlers["sscanf"](self.oracle,
                [text, self.oracle.bytes(b"%s"), result])

    def test_cpp_guard_reentry_fails_and_release_initializes(self):
        address = self.oracle.allocate(8)
        acquire = self.oracle.stub_handlers["__cxa_guard_acquire"]
        release = self.oracle.stub_handlers["__cxa_guard_release"]
        self.assertEqual(acquire(self.oracle, [address]), 1)
        with self.assertRaisesRegex(NativeOracleError, "Recursive"):
            acquire(self.oracle, [address])
        release(self.oracle, [address])
        self.assertEqual(acquire(self.oracle, [address]), 0)

    def test_native_failure_poisoning_blocks_further_results(self):
        def fail(*args, **kwargs):
            raise NativeOracleError("unsupported exact dependency")
        self.oracle.call = fail
        with self.assertRaisesRegex(NativeOracleError, "unsupported exact"):
            self.battle._call(0x1234)
        self.oracle.call = lambda *args, **kwargs: 42
        with self.assertRaisesRegex(NativeOracleError, "unusable"):
            self.battle._call(0x1234)

    def test_card_snapshot_decodes_negative_int32_getters(self):
        self.oracle.call = lambda *args, **kwargs: 0xFFFFFFFA
        card = self.oracle.allocate(0x188)
        result = self.battle.card_snapshot(card)
        self.assertEqual((result["attack"], result["hp"], result["max_hp"]), (-6, -6, -6))

    def test_exact_step_budget_can_finish_on_last_step(self):
        self.battle.battle_snapshot = lambda: {"battle_end": False}
        self.battle.step = lambda: {"battle_end": True}
        result = self.battle.run(max_steps=1)
        self.assertEqual(result["status"], "native_battle_end")
        self.assertEqual(result["microsteps"], 1)

    def test_failed_initialization_cannot_be_resumed(self):
        with self.assertRaises(NativeOracleError):
            self.battle.initialize_battle([], [], tape=b"", wall_hp=(500, 500))
        self.assertIsNotNone(self.battle.failure)
        with self.assertRaises(NativeOracleError):
            self.battle.step()

    def test_checkpoint_restores_native_host_and_provider_state(self):
        point = self.battle.checkpoint()
        original_cursor = self.oracle.cursor
        self.oracle.bytes(b"discarded")
        self.battle.cards.append(123)
        self.battle.provider.read("CardBaseInfo.xml")
        self.battle.effect_entries[40] = 3
        self.battle.destructor_registrations.append({"function": 1})
        self.battle.failure = {"entry": "test", "error": "discarded failure"}
        self.battle.restore(point)
        self.assertEqual(self.oracle.cursor, original_cursor)
        self.assertEqual(self.battle.cards, [])
        self.assertEqual(self.battle.provider.reads, [])
        self.assertEqual(self.battle.effect_entries, {})
        self.assertEqual(self.battle.destructor_registrations, [])
        self.assertIsNone(self.battle.failure)
        self.battle.cards.append(456)
        self.battle.restore(point)
        self.assertEqual(self.battle.cards, [])

    def test_checkpoint_owner_and_runtime_boundaries_cannot_change(self):
        point = self.battle.checkpoint()
        with self.assertRaisesRegex(NativeOracleError, "another session"):
            self.battle.restore(dict(point, owner=object()))
        self.oracle.stub_handlers["unexpected"] = lambda *_: 0
        with self.assertRaisesRegex(NativeOracleError, "boundaries changed"):
            self.battle.restore(point)
        self.assertIsNotNone(self.battle.failure)

    def test_checkpoint_rejects_failed_and_in_progress_guard_states(self):
        self.battle.cxx_guards_in_progress.add(1)
        with self.assertRaisesRegex(NativeOracleError, "Cannot checkpoint"):
            self.battle.checkpoint()
        self.battle.cxx_guards_in_progress.clear()
        self.battle.failure = {"entry": "test"}
        with self.assertRaisesRegex(NativeOracleError, "Cannot checkpoint"):
            self.battle.checkpoint()


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and
                     importlib.util.find_spec("unicorn") and importlib.util.find_spec("elftools"),
                     "Explicit frozen local library and optional oracle dependencies required")
class NativeBattleExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.battle = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"],
                                  Path(__file__).resolve().parents[1])
        cls.battle.load_combat_config()
        cls.config_checkpoint = cls.battle.checkpoint()

    def setUp(self):
        self.battle.restore(self.config_checkpoint)

    def test_native_tables_and_card_match_independent_expected_case(self):
        battle = self.battle
        self.assertEqual([battle.validate_table(name)["native_lookups_found"] for name in
                          ("CardBaseInfo.xml", "CardSkill.xml", "Skin.xml")], [472, 4261, 1])
        card = battle.create_card(10, 70, 5)
        snapshot = battle.card_snapshot(battle.create_battle_card(card))
        self.assertEqual((snapshot["attack"], snapshot["hp"], snapshot["max_hp"]), (580, 5880, 5880))
        self.assertEqual([row["skill_id"] for row in snapshot["skills"]], [1660, 135, 140, 145])

    def test_native_battle_completes_without_replacing_effects(self):
        battle = self.battle
        down, up = battle.create_card(220, 1, 1), battle.create_card(220, 1, 1)
        initial = battle.initialize_battle([down], [up], tape=bytes([1, 100, 50]), max_turns=30,
                                           wall_hp=(100000, 100000), strategies=(
                                               {"id": 11, "level": 60, "round_gate": 3},
                                               {"id": 1, "level": 45, "round_gate": 3}))
        self.assertEqual(initial["players"]["down"]["deck"][0]["hp"], 640)
        self.assertEqual(initial["players"]["up"]["strategy"]["param_value"], 832)
        self.assertTrue(battle.input_readback["passed"])
        point = battle.checkpoint()
        result = battle.run(max_steps=5000)
        self.assertEqual(result["status"], "native_battle_end")
        self.assertTrue(result["snapshots"][-1]["battle_end"])
        self.assertGreater(result["microsteps"], 50)
        self.assertTrue(battle.strategy_emissions)
        emissions = list(battle.strategy_emissions)
        entries = dict(battle.effect_entries)
        battle.restore(point)
        replay = battle.run(max_steps=5000)
        self.assertEqual(result, replay)
        self.assertEqual(emissions, battle.strategy_emissions)
        self.assertEqual(entries, dict(battle.effect_entries))
        self.assertEqual(battle.validate_table("Strategy.xml")["native_lookups_found"], 15)
        self.assertGreater(battle.validate_table("NumberConfig.xml")["native_numeric_lookups_checked"], 900)
        self.assertEqual(battle.validate_table("StrategyExpConfig.xml")["native_numeric_lookups_checked"], 120)
        self.assertEqual(battle.pool_cards("Conjure", 11), [4, 58, 107, 220])
        self.assertEqual(battle.pool_cards("Conjure", 12), [10, 16, 109, 207])
        self.assertGreater(battle.validate_table("CardPool.xml")["native_pool_groups_checked"], 3)
        with self.assertRaisesRegex(NativeOracleError, "already ended"):
            battle.step()

    def test_preplaced_extra_card_runs_with_an_empty_primary_deck(self):
        battle = self.battle
        down, up = battle.create_card(220, 1, 1), battle.create_card(220, 1, 1)
        initial = battle.initialize_battle([], [up], tape=bytes([1, 100, 50]), max_turns=10,
                                           wall_hp=(100000, 100000), extra_cards=([down], []))
        self.assertEqual(initial["players"]["down"]["deck"], [])
        self.assertEqual(initial["players"]["down"]["field"][0]["card_id"], 220)
        self.assertEqual(initial["players"]["down"]["field"][0]["state"], 2)
        self.assertEqual(len(battle.input_readback["extra_cards"]), 1)
        self.assertTrue(battle.run(max_steps=3000)["snapshots"][-1]["battle_end"])

    def test_native_conjure_generates_initialized_pool_members(self):
        battle = self.battle
        down, boss = battle.create_card(220, 1, 1), battle.create_card(592, 120, 5)
        battle.initialize_battle([down], [boss], tape=bytes([1, 100, 50, 10, 90, 25, 75]),
                                 max_turns=12, wall_hp=(1000000000, 1000000000))
        result = battle.run(max_steps=5000)
        summoned = {card["card_id"] for frame in result["snapshots"]
                    for card in frame["players"]["up"]["field"] if card["card_id"] != 592}
        self.assertGreater(battle.effect_entries[98], 0)
        self.assertTrue(summoned)
        self.assertLessEqual(summoned, {4, 58, 107, 220})

    def test_native_special_info_preserves_victory_condition_and_preplaced_cards(self):
        battle = self.battle
        down = battle.create_card(220, 1, 1)
        initial = battle.initialize_battle([down], [], tape=bytes([1, 100, 50, 10, 90, 25, 75]),
            max_turns=10, wall_hp=(1000000000, 1000000000), special_info={
                "member": "assets/config/TowerInfo.xml", "node_path": "/Tower[1]/Level[19]/SpecialInfo[1]"})
        self.assertEqual([card["card_id"] for card in initial["players"]["up"]["field"]], [514] * 5)
        self.assertEqual(battle.input_readback["special_info"]["native_before_start"]["victory_conditions"],
                         [{"down": False, "type": 0, "value": 0}])
        self.assertTrue(battle.run(max_steps=5000)["snapshots"][-1]["battle_end"])


if __name__ == "__main__":
    unittest.main()
