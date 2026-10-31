from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_def_replay import NativeDefReplayBattle, validate_def_selector
from sanguo.native_oracle import NativeOracleError
from sanguo.native_replay import NativeReplayBattle, NativeReplayError, ROUTES, validate_replay_json
from sanguo.native_response import MESSAGE_TYPES


SOURCE = {"kind": "synthetic", "description": "完整人工 Def Replay；沒有帳號、實服輸入或持有宣稱。"}
CARD = {"uid": 1, "id": 220, "attack": 123.5, "hp": 4567.75, "level": 70,
        "exp": 456, "stars": 3, "locked": 1, "bless": 2, "lucky": 3,
        "evolve": 5, "inscription": 2000, "rune": 6708, "skin": 0}


def fixture():
    def side(index, strategy):
        return {"name": "anonymous-" + str(index), "playerid": index, "serverid": 1,
                "icon": 220, "level": 70, "hp": 100000 + index * 1000, "strategystartturn": 3,
                "strategy": {"uid": int(bool(strategy)), "id": strategy, "level": 45 if strategy else 0,
                             "exp": 7, "locked": 1}, "card": [dict(CARD, uid=index)]}
    return ({"playerinfodown": side(1, 1), "playerinfoup": side(2, 0),
        "randinfo": {"vectorrandom": [1, 100, 50, 17, 91, 44, 2, 65]},
        "specialinfo": {"listextracard": [], "listvictoryconditon": []},
        "time": {"year": 2026, "month": 10, "day": 31, "hour": 17, "minute": 3, "second": 4},
        "turnofstrategy": [5]},
        {"side_0x60": {"down": 0, "up": 0}, "card_u16_0x3a": {"down": [0], "up": [0]},
         "dialog_id": 0, "random_position": 0})


def portable(value):
    """Only remove isolated VM object addresses for cross-constructor comparison."""
    if isinstance(value, dict):
        return {k: portable(v) for k, v in value.items() if k != "native_instance"}
    if isinstance(value, list):
        return [portable(v) for v in value]
    return value


class NativeDefReplayBoundaryTests(unittest.TestCase):
    def test_selector_requires_both_raw_context_fields_and_exact_def_branch(self):
        for value in ({"manager_163c": 1, "manager_15f0": 0},
                      {"manager_163c": 1, "manager_15f0": -2147483648},
                      {"manager_163c": 4, "manager_15f0": 4}):
            self.assertEqual(validate_def_selector(value), value)
        for value in ({}, {"manager_163c": 1}, {"manager_163c": 4, "manager_15f0": 11},
                      {"manager_163c": 4, "manager_15f0": 0},
                      {"manager_163c": True, "manager_15f0": 0},
                      {"manager_163c": 1, "manager_15f0": 1 << 31},
                      {"manager_163c": 1, "manager_15f0": 0, "mode": "def"}):
            with self.subTest(value=value), self.assertRaises(NativeReplayError):
                validate_def_selector(value)

    def test_complete_replay_and_zero_unrepresented_fields_still_required(self):
        payload, excluded = fixture()
        self.assertEqual(validate_replay_json(payload, excluded), payload)
        for field in CARD:
            row = deepcopy(payload)
            del row["playerinfodown"]["card"][0][field]
            with self.subTest(field=field), self.assertRaises((NativeReplayError, ValueError)):
                validate_replay_json(row, excluded)
        for field in excluded:
            row = deepcopy(excluded)
            del row[field]
            with self.subTest(field=field), self.assertRaises(NativeReplayError):
                validate_replay_json(payload, row)
        for path in (("side_0x60", "down"), ("card_u16_0x3a", "up", 0),
                     ("dialog_id",), ("random_position",)):
            row = deepcopy(excluded)
            target = row
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = 1
            with self.subTest(path=path), self.assertRaises(NativeReplayError):
                validate_replay_json(payload, row)

    def test_seven_frozen_route_allowlists_are_not_relaxed(self):
        self.assertEqual(len(ROUTES), 7)
        self.assertEqual(set(MESSAGE_TYPES), ROUTES)
        self.assertNotIn("client_def_replay", ROUTES)
        self.assertNotIn("compete_start", MESSAGE_TYPES)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class NativeDefReplayExecutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.battle = NativeDefReplayBattle(os.environ["SANGUO_NATIVE_LIBRARY"], root, manifest=RUNTIME_MANIFEST)
        cls.battle.load_combat_config()
        cls.point = cls.battle.checkpoint()
        cls.records = []
        cls.capture = None
        if os.environ.get("SANGUO_NATIVE_DEF_CAPTURE"):
            cls.capture = Path(os.environ["SANGUO_NATIVE_DEF_CAPTURE"]).resolve()
            if not cls.capture.is_relative_to(root / "outputs"):
                raise ValueError("Def replay captures must remain in repository outputs")
            cls.capture.mkdir(parents=True, exist_ok=False)

    @classmethod
    def tearDownClass(cls):
        if cls.capture:
            (cls.capture / "summary.json").write_bytes((json.dumps({"kind": "native_client_def_replay_tests",
                "cases": cls.records}, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))

    def setUp(self):
        self.battle.restore(self.point)

    def execute(self, name, payload, excluded, selector):
        b = self.battle
        parsed = b.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
        initial = b.initialize_def_replay(parsed["id"], selector_context=selector, max_turns=80, input_source=SOURCE)
        point = b.checkpoint()
        first = b.run(max_steps=7000)
        observations = {key: deepcopy(getattr(b, key)) for key in
                        ("effect_entries", "skill_emissions", "damage_entries", "strategy_emissions")}
        b.restore(point)
        second = b.run(max_steps=7000)
        self.assertEqual(first, second)
        self.assertEqual(observations, {key: getattr(b, key) for key in observations})
        self.assertEqual(first["status"], "native_battle_end")
        self.assertTrue(b.def_start_readback["passed"])
        self.assertEqual([r["native_stats_bool_w3"] for r in b.def_constructor_calls], [0, 0])
        result = {"input": payload, "excluded_fields": excluded, "selector_context": selector,
                  "parsed": parsed, "initial": initial, "result": first, "observations": observations,
                  "checkpoint_replay_exact": True, "receipt": b.receipt()}
        return result

    def save(self, name, result):
        if self.capture:
            raw = gzip.compress((json.dumps(result, ensure_ascii=False, indent=2,
                                            allow_nan=False) + "\n").encode("utf-8"), mtime=0)
            path = self.capture / (name + ".json.gz")
            path.write_bytes(raw)
            self.records.append({"name": name, "file": path.relative_to(self.capture.parents[1]).as_posix(),
                                 "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                                 "microsteps": result["result"]["microsteps"], "checkpoint_replay_exact": True})

    def test_full_native_def_and_same_card_ordinary_route_control(self):
        payload, excluded = fixture()
        result = self.execute("def-and-ordinary", payload, excluded, {"manager_163c": 1, "manager_15f0": 0})
        b = self.battle
        before = b.replay_start_readback["full_player_cards"]
        self.assertEqual([(r["battle_card"]["evolve"], r["battle_card"]["exp"]) for r in before], [(5, 456)] * 2)
        self.assertEqual([(r["battle_card"]["attack"], r["battle_card"]["hp"]) for r in before], [(431, 3400)] * 2)
        self.assertEqual(b.def_native_start_entry["sides"], {
            "down": {"wall_hp": 101000, "wall_max_hp": 101000},
            "up": {"wall_hp": 102000, "wall_max_hp": 102000}})
        self.assertEqual([r["turn_internal"] for r in b.strategy_emissions], [5])
        ordinary = NativeReplayBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path(__file__).resolve().parents[1],
                                      manifest=RUNTIME_MANIFEST)
        ordinary.load_combat_config()
        parsed = ordinary.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
        ordinary_initial = ordinary.initialize_from_replay(parsed["id"], route="battle_start", max_turns=80,
                                                          boss_initialization=None, input_source=SOURCE)
        ordinary_run = ordinary.run(max_steps=7000)
        self.assertEqual(portable(result["initial"]), portable(ordinary_initial))
        self.assertEqual(portable(result["result"]), portable(ordinary_run))
        result["ordinary_control"] = {"route": "battle_start", "max_turns": 80,
            "initial": ordinary_initial, "result": ordinary_run, "receipt": ordinary.receipt(),
            "comparison": {"all_exposed_snapshots_equal_after_removing_only_native_instance": True,
                           "snapshot_count": len(ordinary_run["snapshots"]),
                           "scope": "This synthetic complete Card fixture only; not universal mode equivalence."}}
        self.save("def-and-ordinary", result)

    def test_second_def_selector_nonempty_special_and_empty_primary(self):
        payload, excluded = fixture()
        payload["playerinfoup"]["card"] = []
        excluded["card_u16_0x3a"]["up"] = []
        payload["specialinfo"]["listextracard"] = [{"downplayer": False, "cardid": 220, "cardlevel": 70,
            "cardstar": 3, "cardins": 0, "cardrune": 0, "cardskin": 0}]
        payload["specialinfo"]["listvictoryconditon"] = [{"downplayer": False, "type": 0, "value": 0}]
        result = self.execute("def-special", payload, excluded, {"manager_163c": 4, "manager_15f0": 4})
        self.assertEqual(result["initial"]["players"]["up"]["deck"], [])
        self.assertEqual(result["initial"]["players"]["up"]["field"][0]["card_id"], 220)
        self.assertTrue(self.battle.replay_special_applied)
        self.save("def-special", result)

    def test_unsupported_context_or_maxturn_poisons_without_fallback(self):
        for selector, turn in (({}, 80), ({"manager_163c": 4, "manager_15f0": 11}, 80),
                               ({"manager_163c": 1, "manager_15f0": 0}, 40)):
            with self.subTest(selector=selector, turn=turn):
                self.battle.restore(self.point)
                payload, excluded = fixture()
                parsed = self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
                with self.assertRaises(NativeReplayError):
                    self.battle.initialize_def_replay(parsed["id"], selector_context=selector, max_turns=turn,
                                                      input_source=SOURCE)
                self.assertIsNotNone(self.battle.failure)
                self.assertIsNone(self.battle.logic)
                with self.assertRaises(NativeOracleError):
                    self.battle.battle_snapshot()


if __name__ == "__main__":
    unittest.main()
