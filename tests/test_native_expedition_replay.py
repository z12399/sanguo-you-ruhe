from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import math
import os
from pathlib import Path
import unittest

from sanguo.game_catalog import RUNTIME_MANIFEST
from sanguo.native_expedition_replay import NativeExpeditionReplayBattle, validate_expedition_selector
from sanguo.native_oracle import NativeOracleError
from sanguo.native_player import validate_player_json
from sanguo.native_replay import NativeReplayError, ROUTES


SOURCE = {"kind": "synthetic", "description": "完整人工 Expedition Replay；沒有帳號、裝置或持有宣稱。"}
CARD = {"uid": 1, "id": 220, "attack": 123.5, "hp": 4567.75, "level": 70,
        "exp": 456, "stars": 3, "locked": 1, "bless": 2, "lucky": 3,
        "evolve": 5, "inscription": 2000, "rune": 6708, "skin": 0}
SELECTOR = {"manager_163c": 4, "manager_15f0": 11}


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


class ExpeditionBoundaries(unittest.TestCase):
    def test_only_the_original_expedition_selector_is_supported(self):
        self.assertEqual(validate_expedition_selector(SELECTOR), SELECTOR)
        for row in ({}, {"manager_163c": 4}, {"manager_163c": 4, "manager_15f0": 4},
                    {"manager_163c": 1, "manager_15f0": 11},
                    {"manager_163c": True, "manager_15f0": 11},
                    {**SELECTOR, "mode": "expedition"}):
            with self.subTest(row=row), self.assertRaises(NativeReplayError):
                validate_expedition_selector(row)
        self.assertEqual(len(ROUTES), 7)
        self.assertNotIn("client_expedition_replay", ROUTES)

    def test_existing_true_stats_numeric_domain_is_used_without_saturation(self):
        for value in (-2147483648.0, -1.75, -0.75, 0.0, 1.75, 2147483520.0):
            self.assertEqual(validate_player_json(dict(CARD, attack=value))["attack"], value)
        for value in (float("nan"), float("inf"), -float("inf"), 2147483647,
                      2147483648, -2147483904.0, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_player_json(dict(CARD, hp=value))


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class ExpeditionExecution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.battle = NativeExpeditionReplayBattle(os.environ["SANGUO_NATIVE_LIBRARY"], root,
                                                 manifest=RUNTIME_MANIFEST)
        cls.battle.load_combat_config()
        cls.point = cls.battle.checkpoint()
        cls.records, cls.capture = [], None
        if os.environ.get("SANGUO_NATIVE_EXPEDITION_CAPTURE"):
            cls.capture = Path(os.environ["SANGUO_NATIVE_EXPEDITION_CAPTURE"]).resolve()
            if not cls.capture.is_relative_to(root / "outputs"):
                raise ValueError("Expedition captures must remain in repository outputs")
            cls.capture.mkdir(parents=True, exist_ok=False)

    @classmethod
    def tearDownClass(cls):
        if cls.capture:
            (cls.capture / "summary.json").write_bytes((json.dumps({"cases": cls.records},
                ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))

    def setUp(self):
        self.battle.restore(self.point)

    def save(self, name, value):
        if self.capture:
            path = self.capture / (name + ".json.gz")
            raw = gzip.compress((json.dumps(value, ensure_ascii=False, indent=2,
                                            allow_nan=False) + "\n").encode("utf-8"), mtime=0)
            path.write_bytes(raw)
            self.records.append({"name": name, "file": str(path), "bytes": len(raw),
                                 "sha256": sha256(raw).hexdigest()})

    def execute(self, name, payload, excluded):
        b = self.battle
        parsed = b.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
        initial = b.initialize_expedition_replay(parsed["id"], selector_context=SELECTOR,
                                                 max_turns=80, input_source=SOURCE)
        before = deepcopy(b.replay_start_readback)
        for row in before["full_player_cards"]:
            card = row["battle_card"]
            self.assertTrue(card["use_runtime_stats"])
            self.assertTrue(card["true_stats_readback"]["passed"])
            self.assertFalse(card["true_stats_readback"]["parent_reader_requested_flag"])
            self.assertEqual((card["evolve"], card["exp"]), (5, 456))
        for row in b.expedition_start_readback["after_start_primary_raw_stats"]:
            source = payload["playerinfo" + row["side"]]["card"][row["primary_index"]]
            self.assertEqual(row["raw"]["current_AT_component"], math.trunc(source["attack"]))
            self.assertEqual(row["raw"]["current_HP"], math.trunc(source["hp"]))
        point = b.checkpoint()
        first = b.run(max_steps=7000)
        observations = {key: deepcopy(getattr(b, key)) for key in
                        ("effect_entries", "skill_emissions", "damage_entries", "strategy_emissions",
                         "expedition_first_draws")}
        b.restore(point)
        second = b.run(max_steps=7000)
        self.assertEqual(first, second)
        self.assertEqual(observations, {key: getattr(b, key) for key in observations})
        self.assertEqual(first["status"], "native_battle_end")
        self.assertEqual([r["native_stats_bool_w3"] for r in b.expedition_constructor_calls], [1, 1])
        self.assertTrue(b.expedition_first_draws)
        for row in b.expedition_first_draws:
            self.assertEqual(row["reset_bool_w1"], 0)
            pre, post = row["before_reset"], row["after_reset_before_hand_state"]
            source = payload["playerinfo" + row["side"]]["card"][row["primary_index"]]
            self.assertEqual(pre["current_AT_component"], math.trunc(source["attack"]))
            self.assertEqual(pre["current_HP"], math.trunc(source["hp"]))
            self.assertEqual(pre["current_AT_component"], post["current_AT_component"])
            self.assertEqual(pre["current_HP"], post["current_HP"])
            self.assertEqual(post["max_HP"], post["HP_base"])
        result = {"input": payload, "excluded_fields": excluded, "selector_context": SELECTOR,
                  "parsed": parsed, "initial": initial, "before_start": before,
                  "result": first, "observations": observations, "checkpoint_replay_exact": True,
                  "receipt": b.receipt()}
        self.save(name, result)
        return result

    def test_complete_true_route_keeps_fractional_carryover_through_first_draw(self):
        payload, excluded = fixture()
        result = self.execute("complete-carryover", payload, excluded)
        rows = result["before_start"]["full_player_cards"]
        self.assertEqual([(r["battle_card"]["attack"], r["battle_card"]["hp"], r["battle_card"]["max_hp"])
                          for r in rows], [(123, 4567, 3400)] * 2)
        self.assertEqual(len(self.battle.expedition_first_draws), 2)

    def test_second_complete_route_uses_native_special_info(self):
        payload, excluded = fixture()
        payload["playerinfodown"]["card"][0].update(attack=899.875, hp=1234.75)
        payload["playerinfoup"]["card"][0].update(attack=712.25, hp=2100.5)
        payload["specialinfo"]["listextracard"] = [{"downplayer": False, "cardid": 220, "cardlevel": 70,
            "cardstar": 3, "cardins": 0, "cardrune": 0, "cardskin": 0}]
        payload["specialinfo"]["listvictoryconditon"] = [{"downplayer": False, "type": 0, "value": 0}]
        result = self.execute("special-carryover", payload, excluded)
        self.assertEqual(result["initial"]["players"]["up"]["field"][0]["card_id"], 220)

    def test_finite_negative_and_int32_edges_are_constructor_only_synthetic_probes(self):
        b, rows = self.battle, []
        for value in (-2147483648.0, -1.75, -0.75, -0.0, 1.75, 2147483520.0):
            b.restore(self.point)
            card = b.create_player_card(dict(CARD, attack=value, hp=value), input_source=SOURCE)
            sibling = b.inspect_player_battle_card(card, use_runtime_stats=False)
            actual = b.inspect_player_battle_card(card, use_runtime_stats=True)
            self.assertEqual((actual["attack"], actual["hp"]), (math.trunc(value), math.trunc(value)))
            self.assertEqual((actual["max_hp"], actual["hp_base"], actual["attack_base"]),
                             (sibling["max_hp"], sibling["hp_base"], sibling["attack_base"]))
            rows.append({"value": value, "true": actual, "false_sibling": sibling})
        self.save("constructor-numeric-probes", {"scope": "synthetic constructor only; no player legality", "cases": rows})

    def test_bad_float_context_or_missing_source_never_reaches_a_battle(self):
        for value in (float("nan"), float("inf"), -float("inf"), 2147483647, 2147483648):
            self.battle.restore(self.point)
            payload, excluded = fixture()
            payload["playerinfodown"]["card"][0]["hp"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
            self.assertIsNotNone(self.battle.failure)
            self.assertFalse(self.battle.replays)
        for mutate in ("missing_evolve", "nonzero_unrepresented", "negative_live"):
            self.battle.restore(self.point)
            payload, excluded = fixture()
            source = SOURCE
            if mutate == "missing_evolve":
                del payload["playerinfodown"]["card"][0]["evolve"]
            elif mutate == "nonzero_unrepresented":
                excluded["card_u16_0x3a"]["down"][0] = 1
            else:
                payload["playerinfodown"]["card"][0]["hp"] = -0.75
                source = {"kind": "anonymized_live_replay", "identifiers_anonymized": True,
                          "description": "人工負測試：未證實負數live域，沒有真實來源。"}
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=source)
            self.assertIsNotNone(self.battle.failure)
            self.assertFalse(self.battle.replays)
        for selector, turns in (({}, 80), ({"manager_163c": 4, "manager_15f0": 4}, 80), (SELECTOR, 40)):
            self.battle.restore(self.point)
            payload, excluded = fixture()
            parsed = self.battle.parse_replay_json(payload, excluded_fields=excluded, input_source=SOURCE)
            with self.assertRaises(NativeReplayError):
                self.battle.initialize_expedition_replay(parsed["id"], selector_context=selector,
                                                         max_turns=turns, input_source=SOURCE)
            self.assertIsNotNone(self.battle.failure)
            with self.assertRaises(NativeOracleError):
                self.battle.battle_snapshot()


if __name__ == "__main__":
    unittest.main()
