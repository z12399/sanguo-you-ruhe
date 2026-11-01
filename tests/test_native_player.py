from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest

from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_oracle import NativeOracleError
from sanguo.native_player import NativePlayerBattle, NativePlayerError, validate_player_json


FIXTURE = {"uid": 1, "id": 1, "attack": 123.5, "hp": 4567.75, "level": 70,
           "exp": 456, "stars": 5, "locked": 1, "bless": 2, "lucky": 3,
           "evolve": 5, "inscription": 0, "rune": 0, "skin": 0}
SOURCE = {"kind": "synthetic", "description": "完整人工測試資料；不代表帳號持有。"}


class NativePlayerBoundaryTest(unittest.TestCase):
    def test_full_input_is_required_without_filling_evolve_or_equipment(self):
        for key in FIXTURE:
            row = dict(FIXTURE)
            del row[key]
            with self.subTest(missing=key), self.assertRaisesRegex(NativePlayerError, "fourteen"):
                validate_player_json(row)
        with self.assertRaises(NativePlayerError):
            validate_player_json(dict(FIXTURE, guessed=0))

    def test_types_and_native_numeric_limits_are_not_coerced(self):
        cases = {"uid": [-1, 1 << 64, True], "locked": [True, -1, 65536],
                 "evolve": [None, -1, 1 << 31, "5"], "stars": [0, 5.0],
                 "attack": [float("nan"), float("inf"), True, 2147483647],
                 "hp": [-(1 << 31) - 1, "4567"]}
        for key, values in cases.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(NativePlayerError):
                    validate_player_json(dict(FIXTURE, **{key: value}))
        accepted = validate_player_json(FIXTURE)
        self.assertEqual(accepted, FIXTURE)
        self.assertIsNot(accepted, FIXTURE)

    def test_source_attribution_and_anonymous_uid_contract_precede_native_calls(self):
        battle = NativePlayerBattle.__new__(NativePlayerBattle)
        for source in ({}, {"kind": "unknown", "description": "test"},
                       {"kind": "anonymized_player_snapshot", "description": "test"}):
            with self.subTest(source=source), self.assertRaises(NativePlayerError):
                battle.create_player_card(FIXTURE, input_source=source)

    def test_full_player_extra_card_path_is_explicitly_blocked(self):
        battle = NativePlayerBattle.__new__(NativePlayerBattle)
        battle.player_cards = {123: {}}
        with self.assertRaisesRegex(NativePlayerError, "six-field"):
            battle.initialize_battle([], [], tape=b"1", max_turns=2, wall_hp=(1, 1),
                                     strategies=(None, None), extra_cards=([123], []))

    def test_battle_inputs_have_no_wall_turn_or_strategy_defaults(self):
        battle = NativePlayerBattle.__new__(NativePlayerBattle)
        with self.assertRaises(TypeError):
            battle.initialize_battle([], [], tape=b"1")

    def test_libc_extensions_are_bounded_and_preserve_reallocated_bytes(self):
        memory = bytearray(512)
        cursor = 16

        def allocate(size):
            nonlocal cursor
            address = cursor
            cursor += max(size, 16)
            oracle.allocations[address] = max(size, 16)
            return address

        def read(address, size):
            return bytes(memory[address:address + size])

        def write(address, raw):
            memory[address:address + len(raw)] = raw

        oracle = SimpleNamespace(stub_handlers={}, allocations={}, freed_allocations={},
                                 allocate=allocate, _host_read=read, write_memory=write,
                                 uc=SimpleNamespace(mem_write=write))
        battle = NativePlayerBattle.__new__(NativePlayerBattle)
        battle.oracle, battle.boundaries = oracle, []
        battle._install_player_json_libc()
        ptr = allocate(4)
        write(ptr, b"ab\0d")
        realloc = oracle.stub_handlers["realloc"]
        moved = realloc(oracle, [ptr, 32])
        self.assertEqual(read(moved, 4), b"ab\0d")
        self.assertNotIn(ptr, oracle.allocations)
        self.assertIn(ptr, oracle.freed_allocations)
        other = allocate(4)
        write(other, b"ab\0c")
        self.assertGreater(oracle.stub_handlers["memcmp"](oracle, [moved, other, 4]), 0)
        self.assertEqual(realloc(oracle, [moved, 0]), 0)
        for args in ([ptr, 32], [0, 1_000_001]):
            with self.assertRaises(NativeOracleError):
                realloc(oracle, args)
        with self.assertRaises(NativeOracleError):
            oracle.stub_handlers["memcmp"](oracle, [other, other, 1_000_001])
        with self.assertRaisesRegex(NativePlayerError, "already customized"):
            battle._install_player_json_libc()


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and
                     importlib.util.find_spec("unicorn") and importlib.util.find_spec("elftools"),
                     "Explicit frozen local library and optional native dependencies required")
class NativePlayerExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.battle = NativePlayerBattle(os.environ["SANGUO_NATIVE_LIBRARY"],
                                        Path(__file__).resolve().parents[1], manifest=RUNTIME_MANIFEST)
        cls.battle.load_combat_config()
        cls.point = cls.battle.checkpoint()
        cls.capture_dir = None
        cls.records = []
        if os.environ.get("SANGUO_NATIVE_PLAYER_CAPTURE"):
            cls.capture_dir = Path(os.environ["SANGUO_NATIVE_PLAYER_CAPTURE"]).resolve()
            if not cls.capture_dir.is_relative_to(Path(__file__).resolve().parents[1] / "outputs"):
                raise ValueError("Native capture must stay in repository outputs")
            cls.capture_dir.mkdir(parents=True, exist_ok=False)

    def setUp(self):
        self.battle.restore(self.point)

    @classmethod
    def tearDownClass(cls):
        if cls.capture_dir:
            (cls.capture_dir / "summary.json").write_bytes((json.dumps({"kind": "native_player_full_json_tests",
                "cases": cls.records}, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    def capture(self, name, result):
        if self.__class__.capture_dir is not None:
            file = self.__class__.capture_dir / (name + ".json.gz")
            raw = gzip.compress((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), mtime=0)
            file.write_bytes(raw)
            self.records.append({"case": name, "file": str(file), "bytes": len(raw), "sha256": sha256(raw).hexdigest()})

    def test_full_native_card_and_constructor_modes(self):
        b = self.battle
        p = b.create_player_card(FIXTURE, input_source=SOURCE)
        self.assertEqual(b.player_cards[p]["native_card"]["fields"], FIXTURE)
        self.assertEqual(b.player_cards[p]["native_card"]["get_max_level"], 70)
        ordinary = b.inspect_player_battle_card(p, use_runtime_stats=False)
        carryover = b.inspect_player_battle_card(p, use_runtime_stats=True)
        self.assertEqual((ordinary["attack"], ordinary["hp"], ordinary["max_hp"]), (1073, 6850, 6850))
        self.assertEqual((carryover["attack"], carryover["hp"], carryover["max_hp"]), (123, 4567, 6850))
        self.assertEqual((ordinary["evolve"], ordinary["exp"]), (5, 456))
        self.assertEqual([s["skill_id"] for s in ordinary["skills"]], [5, 10, 15, 1665])
        self.capture("constructor-modes", {"normal": ordinary, "runtime": carryover, "receipt": b.receipt()})

    def test_equipment_skin_and_anonymous_uid_do_not_discard_full_card(self):
        b = self.battle
        equipment = dict(FIXTURE, uid=2, level=90, evolve=7, inscription=2000, rune=6761)
        p = b.create_player_card(equipment, input_source=SOURCE)
        equipped = b.inspect_player_battle_card(p, use_runtime_stats=False)
        self.assertEqual((equipped["inscription"], equipped["rune"], equipped["evolve"]), (2000, 6761, 7))
        self.assertIn(2000, [row["skill_id"] for row in equipped["skills"]])
        self.assertEqual(b.player_cards[p]["native_card"]["get_max_level"], 90)
        skin_input = dict(FIXTURE, uid=3, id=10, skin=1)
        skin = b.create_player_card(skin_input, input_source=SOURCE)
        skinned = b.inspect_player_battle_card(skin, use_runtime_stats=False)
        self.assertEqual(skinned["skin"], 1)
        anonymous = b.create_player_card(dict(skin_input, uid=4), input_source={
            "kind": "anonymized_player_snapshot", "anonymized_uid": True,
            "description": "人工資料測試匿名來源標記，並非實際持有資料。"})
        self.assertEqual(skinned, b.inspect_player_battle_card(anonymous, use_runtime_stats=False))
        self.assertTrue(b.receipt()["full_player_initialization"]["account_data_used"])
        self.capture("equipment-skin-uid", {"equipment": equipped, "skin": skinned, "receipt": b.receipt()})

    def test_complete_native_battle_replay_preserves_evolve_and_exp(self):
        b = self.battle
        player = b.create_player_card(FIXTURE, input_source=SOURCE)
        enemy = b.create_card(220, 70, 3)
        b.initialize_battle([player], [enemy], tape=bytes([1, 100, 50, 17, 91, 44, 2, 65]),
            max_turns=40, wall_hp=(100000, 100000), strategies=(None, None))
        readback = b.player_battle_readback["full_player_cards"][0]["battle_card"]
        self.assertEqual((readback["evolve"], readback["exp"]), (5, 456))
        point = b.checkpoint()
        first = b.run(max_steps=5000)
        b.restore(point)
        second = b.run(max_steps=5000)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "native_battle_end")
        self.assertTrue(b.receipt()["full_player_initialization"]["battle_readback"]["passed"])
        self.capture("battle-replay", {"result": first, "replay_equal": True, "receipt": b.receipt()})

    def test_unknown_id_is_rejected_before_card_parsing(self):
        b = self.battle
        with self.assertRaisesRegex(NativePlayerError, "Unknown CardID"):
            b.create_player_card(dict(FIXTURE, id=2147483647), input_source=SOURCE)
        self.assertFalse(b.player_cards)
        self.assertFalse(b.player_json_reads)
        self.assertIsNone(b.failure)


if __name__ == "__main__":
    unittest.main()
