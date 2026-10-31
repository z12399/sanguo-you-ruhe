import importlib.util
import os
from pathlib import Path
import unittest

from sanguo.native_boss import NativeBossBattle, parse_boss_initialization, mode_encounter_requirements
from sanguo.native_oracle import NativeOracleError


def fixture(producer="guild_instance_response", *, position=1, gate=9001, hp=7777):
    fields = {"special_boss_response": {"0x14": position, "0x18": hp},
              "guild_boss_response": {"0x14": position, "0x27c": gate, "0x280": hp},
              "guild_instance_response": {"0x14": position, "0x18": gate, "0x1c": hp}}[producer]
    return {"producer": producer, "response_fields": fields, "expected_card_id": 592,
            "input_source": {"kind": "synthetic_offline_fixture", "not_actual_server_response": True}}


class BossInputTest(unittest.TestCase):
    def test_special_boss_duplicates_one_response_value(self):
        parsed = parse_boss_initialization(fixture("special_boss_response"), enemy_count=2)
        self.assertEqual(parsed["native_tuple"], {"position": 1, "nonnegative_gate": 7777, "card_hp": 7777})

    def test_guild_paths_keep_two_response_values_distinct(self):
        for producer in ("guild_boss_response", "guild_instance_response"):
            parsed = parse_boss_initialization(fixture(producer), enemy_count=2)
            self.assertEqual(parsed["native_tuple"], {"position": 1, "nonnegative_gate": 9001, "card_hp": 7777})

    def test_exact_fields_no_xml_hp_default(self):
        data = fixture()
        del data["response_fields"]["0x1c"]
        with self.assertRaisesRegex(NativeOracleError, "response fields"):
            parse_boss_initialization(data, enemy_count=2)
        data = fixture()
        data["response_fields"]["baseHP"] = 1000000000
        with self.assertRaisesRegex(NativeOracleError, "response fields"):
            parse_boss_initialization(data, enemy_count=2)

    def test_rejects_invalid_types_positions_hp_and_source(self):
        for change in ({"producer": []}, {"expected_card_id": True}, {"input_source": {}},
                       {"input_source": {"bad": float("nan")}}):
            with self.assertRaises(NativeOracleError):
                parse_boss_initialization(dict(fixture(), **change), enemy_count=2)
        for position, hp in ((-1, 1), (2, 1), (1, 0), (1, 1 << 31), (True, 1)):
            with self.assertRaises(NativeOracleError):
                parse_boss_initialization(fixture(position=position, hp=hp), enemy_count=2)

    def test_negative_gate_is_preserved_as_native_skip_branch(self):
        parsed = parse_boss_initialization(fixture(gate=-1), enemy_count=2)
        self.assertEqual(parsed["native_tuple"]["nonnegative_gate"], -1)

    def test_config_only_mode_stays_blocked(self):
        result = mode_encounter_requirements({"id": "mode-fixture", "resource": "GuildBossLevelInfo",
            "scope": {"release": "candidate"}, "source": {"member": "x"},
            "mode_fields": [{"values": {"baseHP": 500000000}}]})
        self.assertIsNone(result["automatic_tuple"])
        self.assertEqual(result["status"], "blocked_missing_response_fields")
        self.assertIn("getBossShowInfo", result["limit_turn_binding"])


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class NativeBossExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.battle = NativeBossBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path(__file__).resolve().parents[1])
        cls.battle.load_combat_config()
        cls.seed = cls.battle.checkpoint()

    def setUp(self):
        self.battle.restore(self.seed)

    def build(self, producer="guild_instance_response", gate=9001):
        battle = self.battle
        down = battle.create_card(220, 1, 1)
        up = [battle.create_card(220, 1, 1), battle.create_card(592, 120, 5)]
        return battle.initialize_battle([down], up, boss_initialization=fixture(producer, gate=gate),
            tape=bytes([1, 100, 50, 10, 90, 25, 75]), max_turns=12,
            wall_hp=(1000000000, 1000000000), strategies=(None, None))

    def test_original_boss_tuple_full_battle_replays_exactly(self):
        initial = self.build()
        self.assertEqual(initial["players"]["up"]["deck"][1]["hp"], 7777)
        selected = self.battle.boss_readbacks[0]["cards"][-1]
        self.assertEqual(selected["hp_base"], 7777)
        self.assertEqual(selected["max_hp"], selected["baseline_max_hp"])
        self.assertNotEqual(selected["max_hp"], 7777)
        self.assertEqual(initial["boss_mode"]["tracked_hp"], 9001)
        point = self.battle.checkpoint()
        result = self.battle.run(max_steps=5000)
        self.assertTrue(result["snapshots"][-1]["battle_end"])
        self.battle.restore(point)
        self.assertEqual(result, self.battle.run(max_steps=5000))
        self.assertEqual(self.battle.boss_native_call_count, 1)
        self.assertTrue(all(row["passed"] for row in self.battle.boss_readbacks))
        self.assertFalse(self.battle.receipt()["boss_initialization"]["native_code_overrides_added"])

    def test_special_response_path_sets_same_tracked_and_card_hp(self):
        initial = self.build("special_boss_response")
        self.assertEqual(initial["boss_mode"]["tracked_hp"], 7777)
        self.assertEqual(initial["players"]["up"]["deck"][1]["hp"], 7777)
        self.assertTrue(self.battle.run(max_steps=5000)["snapshots"][-1]["battle_end"])

    def test_guild_boss_keeps_distinct_native_inputs(self):
        initial = self.build("guild_boss_response")
        self.assertEqual(initial["boss_mode"]["tracked_hp"], 9001)
        self.assertEqual(initial["boss_mode"]["initial_hp_snapshot_at_30"], 7777)
        self.assertTrue(self.battle.run(max_steps=5000)["snapshots"][-1]["battle_end"])

    def test_negative_gate_skips_selected_card_override(self):
        self.build(gate=-1)
        selected = self.battle.boss_readbacks[0]["cards"][-1]
        self.assertFalse(selected["boss_flag"])
        self.assertEqual(selected["hp"], selected["baseline_hp"])
        self.assertNotEqual(selected["hp"], 7777)


if __name__ == "__main__":
    unittest.main()
