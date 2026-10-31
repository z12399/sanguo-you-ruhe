import importlib.util
import json
import os
import struct
from pathlib import Path
import unittest

from sanguo.native_response import NativeResponseBattle
from sanguo.native_oracle import NativeOracleError


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class NativeResponseExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.battle = NativeResponseBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path(__file__).resolve().parents[1])
        cls.battle.load_combat_config()
        cls.seed = cls.battle.checkpoint()

    def setUp(self):
        self.battle.restore(self.seed)

    def fixture(self, kind="battle_start", special_info=None):
        battle = self.battle
        cards = [battle.create_card(220, 70, 3, blessing1=2000, blessing2=6708), battle.create_card(592, 120, 5)]
        fields = {"battle_start": {}, "boss_start": {"0x14": 1, "0x18": 7777},
                  "guild_boss_start": {"0x14": 1, "0x27c": 9001, "0x280": 7777},
                  "guild_instance_start": {"0x14": 1, "0x18": 9001, "0x1c": 7777}}.get(kind,{})
        body = battle.create_response_fixture(kind, enemy_cards=cards, enemy_name="合成敵方",
            enemy_fields={hex(key): value for key, value in ((0x18,0),(0x1C,220),(0x20,70),(0x24,123456),
                                                             (0x28,3),(0x2C,0),(0x60,0))},
            enemy_strategy={"uid":0,"id":1,"level":45,"field_10":0,"field_14":0},
            tape=bytes([1,100,50,10,90,25,75]), response_fields=fields,
            input_source={"kind":"synthetic_offline_fixture"}, special_info=special_info)
        return body

    def parse(self, kind="battle_start"):
        body = self.fixture(kind)
        record = self.battle.parse_response_body(kind, body, input_source={"kind":"synthetic_offline_fixture"})
        return body, record

    def start(self, record):
        down = self.battle.create_card(220,70,3)
        return self.battle.initialize_from_response(record["id"], player_cards=[down], player_wall_hp=100000,
            player_strategy=None, max_turns=80, input_source={"kind":"synthetic_offline_fixture"})

    def test_original_writer_and_parser_preserve_every_card_wire_field(self):
        body, record = self.parse()
        self.assertEqual(record["native_bytes_consumed"], len(body))
        self.assertTrue(record["complete_native_roundtrip_bytes_equal"])
        self.assertEqual(record["enemy"], self.battle.response_fixture_receipts[-1]["expected_enemy"])
        self.assertEqual(record["enemy"]["cards"][0]["0x24"], 2000)
        self.assertEqual(record["enemy"]["cards"][0]["0x28"], 6708)
        self.assertEqual(record["enemy"]["name"], "合成敵方")

    def test_actual_parsed_card_vector_rune_reaches_runtime_and_replays(self):
        _, record = self.parse()
        baseline = self.battle.card_snapshot(self.battle.create_battle_card(self.battle.create_card(220,70,3)))
        initial = self.start(record)
        received = initial["players"]["up"]["deck"][0]
        self.assertEqual(received["blessing2"], 6708)
        self.assertGreater(received["attack"], baseline["attack"])
        binding = self.battle.response_start_readback["primary_card_vector_readback"]
        self.assertEqual(binding["parsed_vector_sha256"], binding["runtime_input_vector_sha256"])
        point = self.battle.checkpoint()
        result = self.battle.run(max_steps=10000)
        self.battle.restore(point)
        self.assertEqual(result, self.battle.run(max_steps=10000))
        self.assertTrue(result["snapshots"][-1]["battle_end"])

    def test_boss_message_parsers_feed_their_distinct_native_tuple_routes(self):
        for kind in ("boss_start", "guild_boss_start", "guild_instance_start"):
            with self.subTest(kind=kind):
                self.battle.restore(self.seed)
                _, record = self.parse(kind)
                initial = self.start(record)
                self.assertEqual(initial["players"]["up"]["deck"][1]["hp"], 7777)
                self.assertEqual(initial["boss_mode"]["tracked_hp"], 7777 if kind == "boss_start" else 9001)
                self.assertTrue(self.battle.run(max_steps=10000)["snapshots"][-1]["battle_end"])

    def test_tower_smash_and_rog_use_their_actual_inherited_native_wire_methods(self):
        for kind, command in (("tower_start",563),("smash_start",1403),("rog_start",1603)):
            with self.subTest(kind=kind):
                self.battle.restore(self.seed)
                _, record = self.parse(kind)
                self.assertEqual(record["command"],command)
                self.assertTrue(record["complete_native_roundtrip_bytes_equal"])
                self.start(record)
                self.assertTrue(self.battle.run(max_steps=10000)["snapshots"][-1]["battle_end"])

    def test_truncation_and_trailing_data_fail_closed(self):
        body = self.fixture()
        point = self.battle.checkpoint()
        for malformed in (body[:-1], body + b"\0"):
            self.battle.restore(point)
            with self.assertRaises(NativeOracleError):
                self.battle.parse_response_body("battle_start", malformed, input_source={"kind":"synthetic_offline_fixture"})
            self.assertIsNotNone(self.battle.failure)
            with self.assertRaisesRegex(NativeOracleError, "unusable"):
                self.battle.parse_response_body("battle_start", body, input_source={"kind":"synthetic_offline_fixture"})

    def test_wrong_command_cannot_be_parsed_as_another_response_kind(self):
        body = self.fixture()
        with self.assertRaisesRegex(NativeOracleError, "command"):
            self.battle.parse_response_body("boss_start", body, input_source={"kind":"synthetic_offline_fixture"})

    def test_response_special_info_uses_original_parser_and_runtime_consumer(self):
        source = {"member":"assets/config/TowerInfo.xml", "node_path":"/Tower[1]/Level[19]/SpecialInfo[1]"}
        body = self.fixture(special_info=source)
        record = self.battle.parse_response_body("battle_start", body, input_source={"kind":"synthetic_offline_fixture"})
        self.assertTrue(record["complete_native_roundtrip_bytes_equal"])
        self.assertEqual(len(record["special_info"]["extra_cards"]),5)
        self.assertEqual(record["special_info"]["victory_conditions"],[{"down":False,"type":0,"value":0}])
        initial = self.start(record)
        self.assertEqual([card["card_id"] for card in initial["players"]["up"]["field"]],[514]*5)
        self.assertTrue(self.battle.run(max_steps=10000)["snapshots"][-1]["battle_end"])

    def test_wire_float_stats_are_preserved_but_seven_route_uses_native_false(self):
        body = self.fixture()
        # Locate the source raw Card through the native writer receipt's vector;
        # make a second fixture using an explicit Card with distinctive floats.
        card = self.battle.create_card(220,70,3,blessing2=6708)
        self.battle.oracle.uc.mem_write(card + 12, struct.pack("<f",12345.75))
        self.battle.oracle.uc.mem_write(card + 16, struct.pack("<f",54321.75))
        body = self.battle.create_response_fixture("battle_start",enemy_cards=[card],enemy_name="floatfixture",
            enemy_fields={hex(key):value for key,value in ((0x18,0),(0x1c,220),(0x20,70),(0x24,100000),(0x28,0),(0x2c,0),(0x60,0))},
            enemy_strategy={"uid":0,"id":0,"level":0,"field_10":0,"field_14":0},
            tape=bytes([1,100,50]),response_fields={},input_source={"kind":"synthetic_offline_fixture"})
        record=self.battle.parse_response_body("battle_start",body,input_source={"kind":"synthetic_offline_fixture"})
        self.assertEqual(record["enemy"]["cards"][0]["attack_float32"],12345.75)
        self.assertEqual(record["enemy"]["cards"][0]["hp_float32"],54321.75)
        initial=self.start(record)
        actual=initial["players"]["up"]["deck"][0]
        self.assertNotEqual(actual["attack"],12345)
        self.assertNotEqual(actual["hp"],54321)
        self.assertEqual([row["native_stats_bool_w3"] for row in self.battle.response_player_ctor_calls],[0,0])

    def test_empty_primary_response_keeps_preplaced_source_and_conditions(self):
        source={"member":"assets/config/TowerInfo.xml","node_path":"/Tower[1]/Level[19]/SpecialInfo[1]"}
        body=self.battle.create_response_fixture("battle_start",enemy_cards=[],enemy_name="empty-primary",
            enemy_fields={hex(key):value for key,value in ((0x18,0),(0x1c,514),(0x20,60),(0x24,100000),(0x28,0),(0x2c,0),(0x60,0))},
            enemy_strategy={"uid":0,"id":0,"level":0,"field_10":0,"field_14":0},tape=bytes([1,100,50]),
            response_fields={},input_source={"kind":"synthetic_offline_fixture"},special_info=source)
        record=self.battle.parse_response_body("battle_start",body,input_source={"kind":"synthetic_offline_fixture"})
        initial=self.start(record)
        self.assertEqual(initial["players"]["up"]["deck"],[])
        self.assertEqual([row["card_id"] for row in initial["players"]["up"]["field"]],[514]*5)
        self.assertEqual(self.battle.response_special_applied_id,record["id"])
        self.assertTrue(self.battle.run(max_steps=10000)["snapshots"][-1]["battle_end"])

    def test_external_body_nonfinite_card_floats_fail_closed(self):
        _, valid = self.parse()
        stored = self.battle.responses[valid["id"]]
        side = stored["message"] + stored["spec"]["enemy"]
        card = self.battle.oracle.read64(side + 0x48)
        bodies = []
        for offset in (12, 16):
            original = bytes(self.battle.oracle.uc.mem_read(card + offset, 4))
            for label, bits in (("nan", 0x7FC00000), ("positive_inf", 0x7F800000), ("negative_inf", 0xFF800000)):
                self.battle.oracle.uc.mem_write(card + offset, struct.pack("<I", bits))
                # Native writer constructs the complete invalid external body;
                # no guessed wire offsets or public fixture validation bypass.
                bodies.append((offset, label, self.battle._serialize_message(stored["message"], stored["spec"])))
            self.battle.oracle.uc.mem_write(card + offset, original)
        point = self.battle.checkpoint()
        for offset, label, body in bodies:
            with self.subTest(offset=offset, value=label):
                self.battle.restore(point)
                with self.assertRaisesRegex(NativeOracleError, "finite float32"):
                    self.battle.parse_response_body("battle_start", body, input_source={"kind":"synthetic_nonfinite_negative_probe"})
                self.assertIsNotNone(self.battle.failure)
                self.assertEqual(list(self.battle.responses), [valid["id"]])
                json.dumps(self.battle.receipt(), allow_nan=False)
                with self.assertRaisesRegex(NativeOracleError, "unusable"):
                    self.start(valid)

    def test_finite_float32_extremes_are_preserved_and_false_route_recomputes(self):
        _, valid = self.parse()
        stored = self.battle.responses[valid["id"]]
        side = stored["message"] + stored["spec"]["enemy"]
        card = self.battle.oracle.read64(side + 0x48)
        for offset, bits in ((12, 0x7F7FFFFF), (16, 0xFF7FFFFF)):
            self.battle.oracle.uc.mem_write(card + offset, struct.pack("<I", bits))
        body = self.battle._serialize_message(stored["message"], stored["spec"])
        parsed = self.battle.parse_response_body("battle_start", body, input_source={"kind":"synthetic_finite_extreme_probe"})
        raw = parsed["enemy"]["cards"][0]
        self.assertEqual(struct.pack("<f", raw["attack_float32"]), struct.pack("<I", 0x7F7FFFFF))
        self.assertEqual(struct.pack("<f", raw["hp_float32"]), struct.pack("<I", 0xFF7FFFFF))
        json.dumps(parsed, allow_nan=False)
        initial = self.start(parsed)
        self.assertEqual(initial["players"]["up"]["deck"][0]["attack"], 431)
        self.assertEqual(initial["players"]["up"]["deck"][0]["hp"], 3400)
        self.assertTrue(self.battle.run(max_steps=10000)["snapshots"][-1]["battle_end"])


if __name__ == "__main__":
    unittest.main()
