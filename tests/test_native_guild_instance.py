"""Pure checks of saved native records plus current strict host composition."""
import ast
from copy import deepcopy
import ctypes
import gzip
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "evidence/native-guild-instance-fixtures"
from sanguo import native_guild_instance as module


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


class GuildContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load(FIXTURES / "config-and-request-records.json")
        cls.saved_run = cls.records["saved_run"]
        cls.plan = cls.records["plan"]
        cls.capture = load(FIXTURES / "accepted-divergence-and-CP.json.gz")

    def test_selected_ids_are_native_ids_not_ordinal(self):
        self.assertEqual(len(self.saved_run["profiles"]), 2)
        for profile in self.saved_run["profiles"]:
            rows = profile["config_readbacks"]
            self.assertEqual([r["selected_config_ID"] for r in rows], list(range(1100, 1106)))
            self.assertTrue(all(r["native_fields"]["id"] == r["selected_config_ID"] for r in rows))
            self.assertTrue(all(r["native_fields"]["limitTurn"] == 40 and r["native_max_turns"] == 80 for r in rows))
            self.assertEqual([r["native_fields"]["bossPos"] for r in rows], [4, 4, 4, 4, 0, 0])
            self.assertEqual(profile["absent_getter_returns"], {"0": 0, "7": 0})

    def test_twelve_original_request_codecs_preserve_exact_body(self):
        count = 0
        for profile in self.saved_run["profiles"]:
            for row in self.records["request_records"][profile["profile"]]:
                body = bytes.fromhex(row["body_hex"])
                req = row["request"]
                self.assertEqual(sha256(body).hexdigest(), req["body_sha256"])
                self.assertEqual(len(body), req["body_bytes"])
                self.assertEqual(req["native_bytes_consumed"], len(body))
                self.assertTrue(req["complete_native_roundtrip_equal"] and req["original_request_vtable_verified"])
                self.assertEqual((req["mode_selector"], req["command"], req["opaque_20"], req["opaque_24"]), (10, 610, 17, 12345))
                self.assertIn(req["selected_config_ID"], range(1100, 1106))
                count += 1
        self.assertEqual(count, 12)

    def test_forty_saved_negative_inputs_failed_without_usable_battle(self):
        cases = [c for p in self.saved_run["profiles"] for c in p["negative_cases"]]
        self.assertEqual(len(cases), 40)
        self.assertTrue(all(c["blocked"] and c["poisoned"] and not c["battle_initialized"] and not c["new_request_token"] for c in cases))
        self.assertEqual([len(p["negative_cases"]) for p in self.saved_run["profiles"]], [21, 19])

    def test_different_XML_and_response_values_preserved(self):
        c = self.capture
        self.assertEqual(c["parsed_request"]["selected_config_ID"], 1100)
        self.assertEqual(c["parsed_request"]["configuration"]["native_fields"]["baseHP"], 5000000)
        self.assertEqual(c["parsed_request"]["configuration"]["native_fields"]["bossPos"], 4)
        self.assertEqual(c["parsed_response"]["response_fields"], {"0x14": 0, "0x18": 7777, "0x1c": 222})
        self.assertEqual(len(c["parsed_response"]["enemy"]["cards"]), 1)
        source = c["parsed_response"]["enemy"]["cards"][0]
        self.assertEqual((source["0x8"], source["0x14"], source["0x1c"], source["0x28"]), (220, 3, 1, 6756))
        card = c["initial"]["players"]["up"]["deck"][0]
        self.assertEqual((card["card_id"], card["attack"], card["hp"], card["max_hp"]), (220, 125 + 2 * 3, 222, 640 + 2 * 40))
        self.assertEqual({s["skill_id"] for s in card["skills"]}, {950, 876, 953, 6756})
        self.assertEqual(c["initial"]["players"]["up"]["wall_hp"], 2500)
        self.assertEqual(c["receipt"]["boss_initialization"]["original_native_call_count"], 1)

    def test_saved_native_end_CP_and_source_epochs(self):
        c = self.capture
        self.assertTrue(c["checkpoint_equal"])
        self.assertEqual(c["first"], c["second"])
        self.assertTrue(c["first"]["native_end"] and c["first"]["snapshots"][-1]["battle_end"])
        self.assertEqual(c["first"]["microsteps"], 67)
        self.assertEqual(c["max_native_turns_readback"], 80)
        self.assertEqual([r["stage"] for r in c["receipt"]["guild_instance_context"]["readbacks"]], ["after_original_setMaxTurn", "before_original_start"])
        self.assertEqual(self.saved_run["adapter"]["sha256"], sha256((FIXTURES / "native-adapter002.py").read_bytes()).hexdigest())
        self.assertNotEqual(self.saved_run["adapter"]["sha256"], sha256((ROOT / "src/sanguo/native_guild_instance.py").read_bytes()).hexdigest())
        for r in self.plan["frozen_sources"]:
            b = (ROOT / r["file"]).read_bytes()
            self.assertEqual((len(b), sha256(b).hexdigest()), (r["bytes"], r["sha256"]))

    def fake(self, issuer="issuer-A"):
        obj = object.__new__(module.GuildInstanceContextBattle)
        obj.failure = None
        obj.started = False
        obj.logic = None
        obj.guild_context = None
        obj.guild_context_in_progress = False
        obj.guild_request_issuer = issuer
        obj.guild_requests = {}
        key = obj._guild_request_key(b"synthetic-body")
        row = deepcopy(self.saved_run["profiles"][0]["config_readbacks"][0])
        obj.guild_requests[key] = {"snapshot": {"id": key, "selected_config_ID": 1100,
            "configuration": row, "input_source": {"kind": "synthetic_offline_fixture"}}}
        obj.responses = {"response-owned": {"snapshot": {"kind": "guild_instance_start", "body_sha256": "synthetic",
            "input_source": {"kind": "synthetic_offline_fixture"}, "response_fields": {"0x14": 0, "0x18": 7777, "0x1c": 222}}}}
        lookup = {r["selected_config_ID"]: r for r in self.saved_run["profiles"][0]["config_readbacks"]}
        obj.requested_config_ids = []
        def read(identifier):
            module.integer(identifier, 1, (1 << 31) - 1, "callback ID")
            if identifier not in lookup:
                raise module.NativeOracleError("Unbound callback ID")
            obj.requested_config_ids.append(identifier)
            return deepcopy(lookup[identifier])
        obj.guild_config_row = read
        return obj, key

    def test_current_tokens_bind_issuer_body_and_sequence(self):
        a, key_a = self.fake("A")
        b, key_b = self.fake("B")
        self.assertNotEqual(key_a, key_b)
        self.assertIn(sha256(b"synthetic-body").hexdigest(), key_a)
        self.assertNotEqual(a._guild_request_key(b"different-body"), a._guild_request_key(b"synthetic-body"))
        with self.assertRaises(module.NativeOracleError):
            a.initialize_guild_instance(key_b, "response-owned", response_time_selected_config_ID=1100,
                player_cards=[], player_wall_hp=5000, player_strategy=None,
                input_source={"kind": "synthetic_offline_fixture", "source_ref": "pure foreign token"})
        self.assertIsNotNone(a.failure)

    def test_current_callback_ID_does_not_come_from_request_ID(self):
        obj, key = self.fake()
        seen = []
        def parent(self, response_id, **kwargs):
            seen.append((response_id, kwargs))
            return {"mocked_native_boundary": True}
        with patch.object(module.NativeResponseBattle, "initialize_from_response", new=parent):
            result = obj.initialize_guild_instance(key, "response-owned", response_time_selected_config_ID=1101,
                player_cards=["opaque-owned-card"], player_wall_hp=5000, player_strategy=None,
                input_source={"kind": "synthetic_offline_fixture", "source_ref": "pure callback-time selector"})
        self.assertEqual(obj.requested_config_ids, [1100, 1101])
        self.assertEqual(obj.guild_context["request"]["selected_config_ID"], 1100)
        self.assertEqual(obj.guild_context["configuration"]["selected_config_ID"], 1101)
        self.assertFalse(obj.guild_context["request_and_response_selector_equal"])
        self.assertEqual(seen[0][1]["max_turns"], 80)
        self.assertEqual(seen[0][1]["player_cards"], ["opaque-owned-card"])
        self.assertTrue(result["mocked_native_boundary"])
        self.assertFalse(obj.guild_context_in_progress)

    def test_callback_selector_required_and_strict_domain(self):
        for value in (0, 7, True, 1 << 31):
            obj, key = self.fake()
            with self.assertRaises(module.NativeOracleError):
                obj.initialize_guild_instance(key, "response-owned", response_time_selected_config_ID=value,
                    player_cards=[], player_wall_hp=5000, player_strategy=None,
                    input_source={"kind": "synthetic_offline_fixture", "source_ref": "bad callback ID"})
            self.assertIsNotNone(obj.failure)
            self.assertIsNone(obj.logic)
        obj, key = self.fake()
        with self.assertRaises(TypeError):
            obj.initialize_guild_instance(key, "response-owned", player_cards=[], player_wall_hp=5000,
                player_strategy=None, input_source={"kind": "synthetic_offline_fixture", "source_ref": "missing selector"})
        self.assertIsNotNone(obj.failure)

    def test_native_protocol_and_arithmetic_methods_AST_unchanged(self):
        def defs(name):
            tree = ast.parse(name.read_text(encoding="utf-8"))
            cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
            return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}, {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        before, globals_before = defs(FIXTURES / "native-adapter002.py")
        current, globals_current = defs(ROOT / "src/sanguo/native_guild_instance.py")
        for name in ("_new_guild_request", "load_guild_instance_context", "guild_config_row", "create_guild_request_fixture",
                     "initialize_from_response", "initialize_battle", "_call"):
            self.assertEqual(ast.dump(before[name]), ast.dump(current[name]), name)
        for name in ("ascii_strcasecmp", "integer", "source"):
            self.assertEqual(ast.dump(globals_before[name]), ast.dump(globals_current[name]), name)
        old_parse, new_parse = deepcopy(before["parse_guild_request"]), deepcopy(current["parse_guild_request"])
        old_key = next(n for n in old_parse.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "key" for t in n.targets))
        new_key = next(n for n in new_parse.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "key" for t in n.targets))
        new_key.value = deepcopy(old_key.value)
        self.assertEqual(ast.dump(old_parse), ast.dump(new_parse))

    def test_stable_selector_native_delegate_inputs_equal_recorded_adapter(self):
        old_spec = importlib.util.spec_from_file_location("guild_context_native_recorded002", FIXTURES / "native-adapter002.py")
        old = importlib.util.module_from_spec(old_spec)
        old_spec.loader.exec_module(old)
        current, key = self.fake()
        prior = object.__new__(old.GuildInstanceContextBattle)
        prior.__dict__.update(deepcopy(current.__dict__))
        seen = []
        def parent(self, response_id, **kwargs):
            seen.append((response_id, deepcopy(kwargs)))
            return {"mocked_native_boundary": True}
        values = {"player_cards": ["opaque-owned-card"], "player_wall_hp": 5000, "player_strategy": None,
                  "input_source": {"kind": "synthetic_offline_fixture", "source_ref": "stable selector equivalence"}}
        with patch.object(module.NativeResponseBattle, "initialize_from_response", new=parent):
            prior.initialize_guild_instance(key, "response-owned", **values)
            current.initialize_guild_instance(key, "response-owned", response_time_selected_config_ID=1100, **values)
        self.assertEqual(len(seen), 2)
        self.assertEqual(seen[0], seen[1])
        self.assertEqual(seen[0][1]["max_turns"], 80)

    def test_ASCII_c_runtime_reference_and_NUL_prefix_domain(self):
        native = ctypes.CDLL("ucrtbase")._stricmp
        native.argtypes, native.restype = [ctypes.c_char_p, ctypes.c_char_p], ctypes.c_int
        for a in range(128):
            for b in range(128):
                x, y = bytes([a]), bytes([b])
                expected, actual = native(x, y), module.ascii_strcasecmp(x, y)
                self.assertEqual((actual > 0) - (actual < 0), (expected > 0) - (expected < 0))
        self.assertEqual(module.ascii_strcasecmp(b"CARD\0\xff", b"card"), 0)
        self.assertLess(module.ascii_strcasecmp(b"Card", b"CardPiece"), 0)
        self.assertGreater(module.ascii_strcasecmp(b"CardPiece", b"Card"), 0)
        with self.assertRaises(module.NativeOracleError):
            module.ascii_strcasecmp(b"\xff", b"Card")

    def test_observed_strcasecmp_domain_and_previous_failures_preserved(self):
        allowed = {hex(x) for x in range(0xA8A9F8, 0xA8AC81, 0x18)}
        for profile in self.saved_run["profiles"]:
            receipt = self.records["configuration_records"][profile["profile"]]
            calls = receipt["guild_instance_context"]["bounded_strcasecmp_XML_calls"]
            self.assertEqual(len(calls), 1530)
            self.assertTrue(all(c["return_va"] in allowed for c in calls))
            self.assertTrue(all(c["left_XML_tag"].isascii() and c["right_type_literal"].isascii() for c in calls))
        self.assertEqual(self.records["prior_failure_statuses"]["guild-native-run001"], "failed_closed")
        self.assertEqual(self.records["prior_failure_statuses"]["guild-native-run002"], "failed_closed")
        self.assertEqual(self.saved_run["status"], "passed_bounded_receiver_context")
        self.assertFalse(self.saved_run["B_complete"] or self.saved_run["server_generation_complete"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
