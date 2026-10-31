from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import struct
import unittest

from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_oracle import NativeOracleError
from sanguo.native_replay import (BP_FIELDS, NativeReplayBattle, NativeReplayError,
                                  replay_json_from_snapshot, validate_replay_json)


SOURCE = {"kind": "synthetic", "description": "完整人工Replay fixture，沒有帳號或伺服器資料。"}
CARD = {"uid": 1, "id": 220, "attack": 123.5, "hp": 4567.75, "level": 70,
        "exp": 456, "stars": 3, "locked": 1, "bless": 2, "lucky": 3,
        "evolve": 5, "inscription": 2000, "rune": 6708, "skin": 0}


def fixture():
    def side(index, strategy):
        return {"name": "anonymous-" + str(index), "playerid": index, "serverid": 1,
                "icon": 220, "level": 70, "hp": 100000 + index * 1000, "strategystartturn": 3,
                "strategy": {"uid": int(bool(strategy)), "id": strategy, "level": 45 if strategy else 0,
                             "exp": 7, "locked": 1}, "card": [dict(CARD, uid=index)]}
    payload = {"playerinfodown": side(1, 1), "playerinfoup": side(2, 0),
        "randinfo": {"vectorrandom": [1, 100, 50, 17, 91, 44, 2, 65]},
        "specialinfo": {"listextracard": [], "listvictoryconditon": []},
        "time": {"year": 2026, "month": 10, "day": 31, "hour": 17, "minute": 3, "second": 4},
        "turnofstrategy": []}
    excluded = {"side_0x60": {"down": 0, "up": 0}, "card_u16_0x3a": {"down": [0], "up": [0]},
                "dialog_id": 0, "random_position": 0}
    return payload, excluded


def public_snapshot():
    payload, excluded = fixture()
    state = {"players": {}, "random": {"position": 0, "tape": payload["randinfo"]["vectorrandom"]},
        "special_info": {"dialog_id": 0, "extra_cards": [], "victory_conditions": []},
        "time": {"json_fields": payload["time"]}, "strategy_command_turns": {"values": []},
        "external_inputs": {"boss_initialization_tuple": None, "max_native_turns": None}}
    for side in ("down", "up"):
        p = payload["playerinfo" + side]
        state["players"][side] = {"fields": {**{hex(v): p[k] for k, v in BP_FIELDS.items()}, "0x60": 0},
            "strategy": p["strategy"], "cards": [{"slot": 0, "card": p["card"][0], "unknown_u16_at_3a": 0}]}
    return {"status": "completed", "sources": {"decoder_sha256": "synthetic_fixture"}, "state": state}


class NativeReplayBoundaryTests(unittest.TestCase):
    def test_native_json_shape_and_all_fourteen_fields_are_required(self):
        payload, excluded = fixture()
        self.assertEqual(validate_replay_json(payload, excluded), payload)
        for key in payload:
            row = deepcopy(payload)
            del row[key]
            with self.subTest(key=key), self.assertRaises(NativeReplayError):
                validate_replay_json(row, excluded)
        row = deepcopy(payload)
        del row["playerinfodown"]["card"][0]["evolve"]
        with self.assertRaises(NativeReplayError):
            validate_replay_json(row, excluded)
        row = deepcopy(payload)
        row["specialinfo"]["dialog"] = 0
        with self.assertRaises(NativeReplayError):
            validate_replay_json(row, excluded)

    def test_json_unrepresented_nonzero_and_missing_values_block(self):
        payload, excluded = fixture()
        for key in excluded:
            row = deepcopy(excluded)
            del row[key]
            with self.subTest(missing=key), self.assertRaises(NativeReplayError):
                validate_replay_json(payload, row)
        for path in (("dialog_id",), ("random_position",), ("side_0x60", "down"), ("card_u16_0x3a", "up", 0)):
            row = deepcopy(excluded)
            target = row
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = 1
            with self.subTest(nonzero=path), self.assertRaises(NativeReplayError):
                validate_replay_json(payload, row)

    def test_numeric_domains_keep_f32_and_reject_nan_inf_bool_and_bad_tape(self):
        payload, excluded = fixture()
        for key in ("attack", "hp"):
            for value in (float("nan"), float("inf"), -float("inf"), True, "1", 1e100):
                row = deepcopy(payload)
                row["playerinfodown"]["card"][0][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(NativeReplayError):
                    validate_replay_json(row, excluded)
        row = deepcopy(payload)
        row["playerinfodown"]["card"][0]["attack"] = struct.unpack("<f", struct.pack("<I", 0x7F7FFFFF))[0]
        self.assertEqual(validate_replay_json(row, excluded), row)
        for tape in ([], [0], [101], [True], [-1]):
            row = deepcopy(payload)
            row["randinfo"]["vectorrandom"] = tape
            with self.assertRaises(NativeReplayError):
                validate_replay_json(row, excluded)

    def test_time_signed16_and_strategy_wire_metadata_are_explicit(self):
        payload, excluded = fixture()
        row = deepcopy(payload)
        row["time"]["year"] = -32768
        self.assertEqual(validate_replay_json(row, excluded)["time"]["year"], -32768)
        for target, key, value in (("time", "year", 32768), ("time", "second", True)):
            row = deepcopy(payload)
            row[target][key] = value
            with self.assertRaises(NativeReplayError):
                validate_replay_json(row, excluded)
        row = deepcopy(payload)
        row["playerinfoup"]["strategy"]["locked"] = 65536
        with self.assertRaises(NativeReplayError):
            validate_replay_json(row, excluded)

    def test_bridge_preserves_order_metadata_and_explicit_anonymous_labels(self):
        source = {"kind": "anonymized_live_replay", "identifiers_anonymized": True, "description": "人工匿名bridge fixture"}
        snapshot = public_snapshot()
        before = deepcopy(snapshot)
        result = replay_json_from_snapshot(snapshot, name_aliases={"down": "anon-down", "up": "anon-up"}, input_source=source)
        self.assertEqual(snapshot, before)
        self.assertEqual(result["native_replay_json"]["playerinfodown"]["name"], "anon-down")
        self.assertEqual(result["native_replay_json"]["playerinfoup"]["card"][0], CARD | {"uid": 2})
        self.assertIsNone(result["external_inputs"]["max_native_turns"])
        snapshot["private_diagnostics"] = {"must_not_export": "private"}
        with self.assertRaises(NativeReplayError):
            replay_json_from_snapshot(snapshot, name_aliases={"down": "d", "up": "u"}, input_source=source)

    def test_bridge_rejects_torn_unattributed_and_missing_unknown_source(self):
        for status in ("torn", "error", "not_available"):
            snapshot = public_snapshot()
            snapshot["status"] = status
            with self.assertRaises(NativeReplayError):
                replay_json_from_snapshot(snapshot, name_aliases={"down": "d", "up": "u"}, input_source=SOURCE)
        with self.assertRaises(NativeReplayError):
            replay_json_from_snapshot(public_snapshot(), name_aliases={"down": "d", "up": "u"}, input_source={})


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class NativeReplayExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.battle = NativeReplayBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path(__file__).resolve().parents[1],
                                        manifest=RUNTIME_MANIFEST)
        cls.battle.load_combat_config()
        cls.point = cls.battle.checkpoint()
        cls.capture = None
        cls.records = []
        if os.environ.get("SANGUO_NATIVE_REPLAY_CAPTURE"):
            cls.capture = Path(os.environ["SANGUO_NATIVE_REPLAY_CAPTURE"]).resolve()
            if not cls.capture.is_relative_to(Path(__file__).resolve().parents[1] / "outputs"):
                raise ValueError("Replay test captures must remain in repository outputs")
            cls.capture.mkdir(parents=True, exist_ok=False)

    def setUp(self):
        self.battle.restore(self.point)

    @classmethod
    def tearDownClass(cls):
        if cls.capture:
            (cls.capture / "summary.json").write_bytes((json.dumps({"kind": "native_initial_replay_tests", "cases": cls.records},
                ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))

    def execute(self, name, payload, excluded, route="battle_start", boss=None):
        b = self.battle
        parsed = b.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
        initial = b.initialize_from_replay(parsed["id"], route=route, max_turns=40,
                                          boss_initialization=boss, input_source=SOURCE)
        point = b.checkpoint()
        first = b.run(max_steps=7000)
        emissions = deepcopy(b.strategy_emissions)
        b.restore(point)
        second = b.run(max_steps=7000)
        self.assertEqual(first, second)
        self.assertEqual(emissions, b.strategy_emissions)
        self.assertEqual(first["status"], "native_battle_end")
        self.assertTrue(b.replay_start_readback["passed"])
        result = {"input": payload, "excluded_fields": excluded, "parsed": parsed,
                  "initial": initial, "result": first, "replay_equal": True, "receipt": b.receipt()}
        if self.capture:
            path = self.capture / (name + ".json.gz")
            raw = gzip.compress((json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"), mtime=0)
            path.write_bytes(raw)
            self.records.append({"name": name, "file": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                                 "microsteps": first["microsteps"], "replay_equal": True})
        return result

    def test_complete_two_sides_and_native_checkpoint_replay(self):
        payload, excluded = fixture()
        result = self.execute("two-sides", payload, excluded)
        parsed = result["parsed"]
        self.assertEqual(parsed["native"]["players"]["down"]["card"][0]["fields"], payload["playerinfodown"]["card"][0])
        cards = result["receipt"]["native_initial_replay"]["before_start"]["full_player_cards"]
        self.assertEqual([(r["battle_card"]["evolve"], r["battle_card"]["exp"]) for r in cards], [(5, 456), (5, 456)])
        self.assertEqual([(r["battle_card"]["attack"], r["battle_card"]["hp"]) for r in cards], [(431, 3400)] * 2)

    def test_native_nonempty_command_list_copies_and_uses_internal_turn(self):
        payload, excluded = fixture()
        # The independent auto-mode fixture records its actual cast at native5.
        # A synthetic stale command at3 is retained in the earlier failed test
        # capture: native CD checking precedes the command-front comparison.
        payload["turnofstrategy"] = [5]
        result = self.execute("strategy-command", payload, excluded)
        self.assertTrue(result["receipt"]["native_initial_replay"]["before_start"]["down_command_mode"])
        self.assertTrue(self.battle.strategy_emissions)
        self.assertEqual([row["turn_internal"] for row in self.battle.strategy_emissions], [5])
        self.assertEqual(self.battle._list_int(self.battle.replays[result["parsed"]["id"]]["pointer"] + 0x128), [5])

    def test_special_info_can_supply_empty_enemy_primary_and_victory(self):
        payload, excluded = fixture()
        payload["playerinfoup"]["card"] = []
        excluded["card_u16_0x3a"]["up"] = []
        payload["specialinfo"]["listextracard"] = [{"downplayer": False, "cardid": 220, "cardlevel": 70,
            "cardstar": 3, "cardins": 0, "cardrune": 0, "cardskin": 0}]
        payload["specialinfo"]["listvictoryconditon"] = [{"downplayer": False, "type": 0, "value": 0}]
        result = self.execute("empty-primary-special", payload, excluded)
        self.assertEqual(result["initial"]["players"]["up"]["deck"], [])
        self.assertEqual(result["initial"]["players"]["up"]["field"][0]["card_id"], 220)

    def test_three_boss_routes_take_only_explicit_distinct_tuple_sources(self):
        from sanguo.native_replay import BOSS_ROUTES
        values = {"boss_start": {"0x14": 1, "0x18": 7777},
                  "guild_boss_start": {"0x14": 1, "0x27c": 9001, "0x280": 7777},
                  "guild_instance_start": {"0x14": 1, "0x18": 9001, "0x1c": 7777}}
        for route, producer in BOSS_ROUTES.items():
            with self.subTest(route=route):
                self.battle.restore(self.point)
                payload, excluded = fixture()
                payload["playerinfoup"]["card"].append(dict(CARD, uid=3, id=592, level=120, stars=5, evolve=0,
                                                          inscription=0, rune=0))
                excluded["card_u16_0x3a"]["up"].append(0)
                boss = {"producer": producer, "response_fields": values[route], "expected_card_id": 592,
                        "input_source": SOURCE}
                result = self.execute(route, payload, excluded, route=route, boss=boss)
                self.assertEqual(result["initial"]["players"]["up"]["deck"][1]["hp"], 7777)

    def test_nonzero_unrepresentable_input_poisons_and_cannot_produce_token(self):
        payload, excluded = fixture()
        excluded["dialog_id"] = 1
        with self.assertRaises(NativeReplayError):
            self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
        self.assertIsNotNone(self.battle.failure)
        self.assertFalse(self.battle.replays)
        with self.assertRaisesRegex(NativeOracleError, "unusable"):
            self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)


if __name__ == "__main__":
    unittest.main()
