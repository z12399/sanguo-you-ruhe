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
from sanguo.native_replay import NativeReplayError, ROUTES, BP_FIELDS, SIDES
from sanguo.native_wire_replay import (NativeWireReplayBattle, TIME_NATIVE_KEYS,
    validate_wire_source, wire_source_from_snapshot)


SOURCE = {"kind": "synthetic", "description": "完整人工裸 Replay body；無帳號、真封包或持有宣稱。"}
NAMES = {"down": "anonymous-1", "up": "anonymous-2"}
CARD = {"uid": 1, "id": 220, "attack": 123.5, "hp": 4567.75, "level": 70,
        "exp": 456, "stars": 3, "locked": 1, "bless": 2, "lucky": 3,
        "evolve": 5, "inscription": 2000, "rune": 6708, "skin": 0}


def fixture():
    def side(index, strategy):
        return {"name": NAMES[SIDES[index - 1]], "playerid": index, "serverid": 1,
            "icon": 220, "level": 70, "hp": 100000 + index * 1000, "strategystartturn": 3,
            "strategy": {"uid": int(bool(strategy)), "id": strategy,
                         "level": 45 if strategy else 0, "exp": 7, "locked": 1},
            "card": [dict(CARD, uid=index)]}
    return {"playerinfodown": side(1, 1), "playerinfoup": side(2, 0),
        "randinfo": {"vectorrandom": [1, 100, 50, 17, 91, 44, 2, 65]},
        "specialinfo": {"listextracard": [], "listvictoryconditon": []},
        "time": dict(zip(TIME_NATIVE_KEYS, [2026, 10, 31, 17, 3, 4, 5, 303])),
        "turnofstrategy": [5],
        "wire_fields": {"side_0x60": {"down": -37, "up": 1234},
            "card_u16_0x3a": {"down": [1], "up": [65535]}, "dialog_id": 123,
            "source_random_position": 2}}


def public_snapshot(value):
    state = {"players": {}, "random": {"tape": value["randinfo"]["vectorrandom"],
        "position": value["wire_fields"]["source_random_position"]},
        "special_info": {"dialog_id": value["wire_fields"]["dialog_id"], "extra_cards": [], "victory_conditions": []},
        "strategy_command_turns": {"values": value["turnofstrategy"]},
        "time": {"native_fields": value["time"],
                 "json_fields": {k: v for k, v in value["time"].items() if k not in {"weekday", "year_day"}}}}
    for side in SIDES:
        row = value["playerinfo" + side]
        state["players"][side] = {"fields": {**{hex(n): row[k] for k, n in BP_FIELDS.items()},
            "0x60": value["wire_fields"]["side_0x60"][side]}, "strategy": row["strategy"],
            "cards": [{"slot": i, "card": c, "unknown_u16_at_3a": value["wire_fields"]["card_u16_0x3a"][side][i]}
                      for i, c in enumerate(row["card"])]}
    return {"status": "completed", "state": deepcopy(state), "sources": {"example": "synthetic mock"},
            "public_state_sha256": "0" * 64}


class WireBoundaries(unittest.TestCase):
    def test_live_converter_rejects_noncompact_identifiers_before_anonymous_label(self):
        source = {"kind": "anonymized_live_replay", "identifiers_anonymized": True,
                  "description": "人工匿名域邊界測試；非真帳號來源。"}
        good = public_snapshot(fixture())
        self.assertEqual(wire_source_from_snapshot(good, name_aliases=NAMES,
            input_source=source)["wire_source"], fixture())
        for axis in ("Card", "Strategy", "playerid", "serverid"):
            value = deepcopy(good)
            if axis == "Card":
                value["state"]["players"]["down"]["cards"][0]["card"]["uid"] = 987654321
            elif axis == "Strategy":
                value["state"]["players"]["down"]["strategy"]["uid"] = 987654321
            else:
                value["state"]["players"]["down"]["fields"][hex(BP_FIELDS[axis])] = 987654321
            before = deepcopy(value)
            with self.subTest(axis=axis), self.assertRaises(ValueError):
                wire_source_from_snapshot(value, name_aliases=NAMES, input_source=source)
            self.assertEqual(value, before)

    def test_explicit_metadata_is_required_without_mutating_input(self):
        value = fixture()
        before = deepcopy(value)
        self.assertEqual(validate_wire_source(value), value)
        self.assertEqual(value, before)
        for path in (("time", "weekday"), ("time", "year_day"), ("wire_fields", "side_0x60"),
                     ("wire_fields", "card_u16_0x3a"), ("wire_fields", "dialog_id")):
            changed = deepcopy(value)
            del changed[path[0]][path[1]]
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate_wire_source(changed)
        for number in (float("nan"), float("inf"), -float("inf"), True, 2147483648):
            changed = fixture()
            changed["playerinfodown"]["card"][0]["hp"] = number
            with self.subTest(number=number), self.assertRaises(ValueError):
                validate_wire_source(changed)

    def test_eight_raw_time_shorts_project_to_six_without_calendar_backfill(self):
        value = fixture()
        value["time"].update(weekday=-7, year_day=-300)
        snapshot = public_snapshot(value)
        before = deepcopy(snapshot)
        bound = wire_source_from_snapshot(snapshot, name_aliases=NAMES, input_source=SOURCE)
        self.assertEqual(bound["wire_source"], value)
        self.assertEqual(snapshot, before)
        self.assertFalse(bound["live_object_tail_reconstructed"])
        old = deepcopy(snapshot)
        del old["state"]["time"]["native_fields"]
        with self.assertRaises(ValueError):
            wire_source_from_snapshot(old, name_aliases=NAMES, input_source=SOURCE)
        snapshot["state"]["time"]["json_fields"]["second"] += 1
        with self.assertRaises(ValueError):
            wire_source_from_snapshot(snapshot, name_aliases=NAMES, input_source=SOURCE)

    def test_no_old_route_whitelist_was_expanded(self):
        self.assertEqual(len(ROUTES), 7)
        self.assertNotIn("ordinary_initial_replay", ROUTES)
        value = fixture()
        for field, number in (("dialog_id", 1 << 31), ("source_random_position", 9)):
            changed = deepcopy(value)
            changed["wire_fields"][field] = number
            with self.assertRaises(ValueError):
                validate_wire_source(changed)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen native library/dependencies required")
class WireExecution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.battle = NativeWireReplayBattle(os.environ["SANGUO_NATIVE_LIBRARY"], root, manifest=RUNTIME_MANIFEST)
        cls.battle.load_combat_config()
        cls.point = cls.battle.checkpoint()
        cls.records, cls.capture = [], None
        if os.environ.get("SANGUO_NATIVE_WIRE_CAPTURE"):
            cls.capture = Path(os.environ["SANGUO_NATIVE_WIRE_CAPTURE"]).resolve()
            if not cls.capture.is_relative_to(root / "outputs"):
                raise ValueError("Wire captures must remain in repository outputs")
            cls.capture.mkdir(parents=True, exist_ok=False)

    @classmethod
    def tearDownClass(cls):
        if cls.capture:
            (cls.capture / "summary.json").write_bytes((json.dumps({"cases": cls.records},
                ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode())

    def setUp(self):
        self.battle.restore(self.point)

    def save(self, name, value):
        if self.capture:
            path = self.capture / (name + ".json.gz")
            raw = gzip.compress((json.dumps(value, ensure_ascii=False, indent=2,
                                            allow_nan=False) + "\n").encode(), mtime=0)
            path.write_bytes(raw)
            self.records.append({"name": name, "file": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()})

    def execute(self, name, value):
        b = self.battle
        body = b.build_wire_body(value, input_source=SOURCE)
        if self.capture:
            (self.capture / (name + ".derived-anonymous-body.bin")).write_bytes(body)
        parsed = b.parse_wire_replay(body, name_aliases=NAMES,
            source_random_position=value["wire_fields"]["source_random_position"], input_source=SOURCE)
        expected = deepcopy(validate_wire_source(value))
        expected["wire_fields"]["source_random_position"] = 0
        self.assertEqual(parsed["native_wire_source"], expected)
        self.assertEqual(parsed["random"]["declared_source_position"], 2)
        initial = b.initialize_wire_replay(parsed["id"], route="ordinary_initial_replay", max_turns=80, input_source=SOURCE)
        before = deepcopy(b.replay_start_readback)
        self.assertTrue(b.wire_start_readback["passed"])
        self.assertEqual(b.wire_start_readback["declared_source_random_position"], 2)
        self.assertEqual(b.wire_start_readback["decoded_wire_fields"]["source_random_position"], 0)
        self.assertEqual([r["bool_w3"] for r in b.wire_player_ctors], [0, 0])
        for row in before["full_player_cards"]:
            card = row["battle_card"]
            self.assertFalse(card["use_runtime_stats"])
            self.assertEqual((card["evolve"], card["exp"]), (5, 456))
            self.assertNotEqual((card["attack"], card["hp"]), (123, 4567))
        point = b.checkpoint()
        first = b.run(max_steps=7000)
        observations = {key: deepcopy(getattr(b, key)) for key in
                        ("effect_entries", "skill_emissions", "damage_entries", "strategy_emissions")}
        b.restore(point)
        second = b.run(max_steps=7000)
        self.assertEqual(first, second)
        self.assertEqual(observations, {key: getattr(b, key) for key in observations})
        self.assertEqual(first["status"], "native_battle_end")
        self.save(name, {"input": value, "parsed": parsed, "initial": initial,
            "before_start": before, "result": first, "observations": observations,
            "checkpoint_replay_exact": True, "receipt": b.receipt()})
        return first, initial

    def test_complete_nonzero_metadata_roundtrip_and_ordinary_battle(self):
        self.execute("opaque-metadata-ordinary", fixture())

    def test_second_complete_battle_preserves_all_special_lists(self):
        value = fixture()
        value["specialinfo"]["listextracard"] = [{"downplayer": False, "cardid": 220, "cardlevel": 70,
            "cardstar": 3, "cardins": 0, "cardrune": 0, "cardskin": 0}]
        value["specialinfo"]["listvictoryconditon"] = [{"downplayer": False, "type": 0, "value": 0}]
        value["time"].update(weekday=-7, year_day=-300)
        _, initial = self.execute("special-ordinary", value)
        self.assertEqual(initial["players"]["up"]["field"][0]["card_id"], 220)

    def test_bad_input_is_poisoned_and_never_silently_repaired(self):
        b = self.battle
        original = b.build_wire_body(fixture(), input_source=SOURCE)
        marker = struct.pack("<Qif", 1, 220, 123.5)
        self.assertEqual(original.count(marker), 1)
        float_offset = original.index(marker) + 12
        nan_body = original[:float_offset] + struct.pack("<f", float("nan")) + original[float_offset + 4:]
        inf_body = original[:float_offset] + struct.pack("<f", float("inf")) + original[float_offset + 4:]
        for name, body, aliases in (("truncated", original[:-1], NAMES),
            ("trailing", original + b"\0", NAMES), ("alias_mismatch", original, dict(NAMES, up="different")),
            ("wire_NaN", nan_body, NAMES), ("wire_Inf", inf_body, NAMES)):
            b.restore(self.point)
            with self.subTest(name=name), self.assertRaises((NativeOracleError, ValueError)):
                b.parse_wire_replay(body, name_aliases=aliases, source_random_position=2, input_source=SOURCE)
            self.assertIsNotNone(b.failure)
            self.assertFalse(b.replays)
            with self.assertRaises(NativeOracleError):
                b.battle_snapshot()
        for number in (float("nan"), float("inf")):
            b.restore(self.point)
            value = fixture()
            value["playerinfodown"]["card"][0]["attack"] = number
            with self.assertRaises(ValueError):
                b.build_wire_body(value, input_source=SOURCE)
            self.assertIsNotNone(b.failure)
        self.save("negative-inputs", {"cases": ["truncated", "trailing", "alias_mismatch", "writer_NaN", "writer_Inf", "wire_NaN", "wire_Inf"],
            "all_rejected_and_poisoned": True, "no_battle_started": True})

    def test_boss_or_other_routes_are_not_enabled_by_complete_wire_fields(self):
        b = self.battle
        body = b.build_wire_body(fixture(), input_source=SOURCE)
        parsed = b.parse_wire_replay(body, name_aliases=NAMES, source_random_position=None, input_source=SOURCE)
        point = b.checkpoint()
        for route, turns in (("boss_start", 80), ("battle_start", 80), ("ordinary_initial_replay", 40)):
            b.restore(point)
            with self.assertRaises(ValueError):
                b.initialize_wire_replay(parsed["id"], route=route, max_turns=turns, input_source=SOURCE)
            self.assertIsNotNone(b.failure)
        b.restore(self.point)
        value = fixture()
        value["playerinfodown"]["card"][0]["uid"] = 987654321
        live = {"kind": "anonymized_live_replay", "identifiers_anonymized": True,
                "description": "人工錯誤匿名域負測試，沒有真帳號資料。"}
        with self.assertRaises(ValueError):
            b.build_wire_body(value, input_source=live)
        self.assertIsNotNone(b.failure)
        self.save("negative-routes", {"routes": ["boss_start", "battle_start", "ordinary maxTurns40"],
            "missing_source_position_not_inferred": parsed["random"]["declared_source_position"] is None,
            "noncompact_live_uid_rejected": True, "all_rejected_and_poisoned": True})


if __name__ == "__main__":
    unittest.main()
