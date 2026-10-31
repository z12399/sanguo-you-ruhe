"""New original-native interaction regressions, not the guide/owned-card sweep.

Set SANGUO_INTERACTION_OUTPUT to a fresh directory to preserve per-case raw
results. Every intervention invokes an original method; no battle code or
effect body is replaced. Status observations are bounded, explicit fields.
"""
from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.game_catalog import GameCatalog
from sanguo.native_battle import NativeBattle
from sanguo.native_oracle import LIBRARY_SHA256


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "models/native-interactions-affliction-0433-v1.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
VA = {"begin": 0x9DE9E0, "direct": 0x9DEC60, "remove": 0x9DED00,
      "remove_all": 0x9DE440, "except_curse": 0x9DE3E8,
      "tick_no_effect": 0x9DCA5C, "magic_gate": 0x9DD810, "no_passive": 0x9DB384}


def statuses(battle, instance):
    """Read original 16 pointer slots; distinguish absent from present value0."""
    result = {}
    for status in range(16):
        pointer = battle.oracle.read64(instance + 0x108 + 8 * status)
        if pointer:
            result[str(status)] = {"value": battle.oracle.read32(pointer + 8, signed=True),
                                  "type": battle.oracle.read32(pointer + 12, signed=True)}
            if result[str(status)]["type"] != status:
                raise AssertionError("Native status slot/type disagree")
    return result


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and
                     importlib.util.find_spec("unicorn") and importlib.util.find_spec("elftools"),
                     "Explicit frozen local library and optional oracle dependencies required")
class NativeInteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert FIXTURE["library_sha256"] == LIBRARY_SHA256
        cls.sessions = []
        cls.output = Path(os.environ["SANGUO_INTERACTION_OUTPUT"]) if os.environ.get("SANGUO_INTERACTION_OUTPUT") else None
        if cls.output:
            cls.output.mkdir(parents=True, exist_ok=False)
        for profile in FIXTURE["profiles"]:
            catalog = GameCatalog(ROOT / profile["manifest"])
            for expected in FIXTURE["skill_inputs"].values():
                row = catalog.skills[str(expected["id"])]
                assert int(row["attributes"]["Prototype"]) == expected["prototype"]
                assert [int(n["attributes"]["Value"]) for n in row["children"]] == expected["params"]
            battle = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"], ROOT, manifest=ROOT / profile["manifest"])
            battle.load_combat_config()
            if cls.output:
                provenance = {"fixture_sha256": sha256(FIXTURE_PATH.read_bytes()).hexdigest(),
                              "test_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                              "profile": deepcopy(profile), "native_configuration_receipt": battle.receipt()}
                with (cls.output / ("configuration-" + profile["name"] + ".json")).open("xb") as handle:
                    handle.write((json.dumps(provenance, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
            cls.sessions.append((profile["name"], battle, battle.checkpoint()))

    def setup_case(self, battle, checkpoint, *, down_skills=(), up_skills=()):
        battle.restore(checkpoint)
        inputs = []
        for skills in (down_skills, up_skills):
            ids = list(skills) + [0, 0]
            inputs.append(battle.create_card(FIXTURE["card"]["id"], FIXTURE["card"]["level"],
                                             FIXTURE["card"]["stars"], blessing1=ids[0], blessing2=ids[1]))
        initial = battle.initialize_battle([], [], tape=bytes(FIXTURE["random_tape"]),
            max_turns=FIXTURE["max_native_turns"], wall_hp=tuple(FIXTURE["wall_hp"]),
            strategies=(None, None), extra_cards=([inputs[0]], [inputs[1]]))
        actors = [battle._pointer_deque(battle.oracle.read64(battle.logic + side * 8) + 0x68)[0]
                  for side in (0, 1)]
        self.assertEqual([battle.card_snapshot(p)["state"] for p in actors], [2, 2])
        self.assertEqual([statuses(battle, p) for p in actors], [{}, {}])
        return initial, actors

    def record(self, name, value):
        if self.output:
            path = self.output / (self._testMethodName + "-" + name + ".json")
            with path.open("xb") as handle:
                handle.write((json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))

    def test_directed_landing_matrix(self):
        matrix = FIXTURE["matrix"]
        for profile, battle, config_cp in self.sessions:
            rows = []
            for defence, skill in (("bare", 0), ("haoqi", 2200), ("percent_defence", 1003)):
                initial, actors = self.setup_case(battle, config_cp, up_skills=(skill,))
                point = battle.checkpoint()
                for route in ("begin_checked", "begin_unchecked", "direct"):
                    for status in matrix["status_ids"]:
                        battle.restore(point)
                        target = actors[1]
                        if route == "direct":
                            battle._call(VA["direct"], target, status, matrix["value"])
                        else:
                            battle._call(VA["begin"], target, status, matrix["value"], actors[0], int(route == "begin_checked"))
                        actual = statuses(battle, target)
                        expected = {str(status): {"value": 2, "type": status}} if status in matrix["allowed_status_ids"][defence][route] else {}
                        rows.append({"defence": defence, "skill_id": skill, "route": route,
                                     "status": status, "actual": actual, "expected": expected,
                                     "random_position": battle.oracle.read32(battle.logic + 0x108)})
                        with self.subTest(profile=profile, defence=defence, route=route, status=status):
                            self.assertEqual(actual, expected)
                            self.assertEqual(battle.oracle.read32(battle.logic + 0x108), initial["random_position"])
            self.record(profile, {"status": "passed", "branch_cells": rows})

    def test_seal_disables_haoqi_gate_then_dispel_restores_it(self):
        for profile, battle, cp in self.sessions:
            _, actors = self.setup_case(battle, cp, up_skills=(2200,))
            target, source = actors[1], actors[0]
            point = battle.checkpoint()
            def sequence():
                out = []
                for enabled in (0, 1):
                    out.append({"bypass_flag": enabled, "gate": battle._call(VA["magic_gate"], target, source, -1, -1, enabled)})
                battle._call(VA["direct"], target, 8, 0)
                out.append({"zero_seal_is_active": battle._call(VA["no_passive"], target)})
                battle._call(VA["direct"], target, 8, 2)
                self.assertEqual(battle._call(VA["no_passive"], target), 1)
                self.assertEqual(battle._call(VA["magic_gate"], target, source, -1, -1, 0), 1)
                battle._call(VA["begin"], target, 5, 2, source, 1)
                out.append({"while_sealed": statuses(battle, target)})
                battle._call(VA["remove"], target, 8)
                self.assertEqual(battle._call(VA["no_passive"], target), 0)
                self.assertEqual(battle._call(VA["magic_gate"], target, source, -1, -1, 0), 0)
                battle._call(VA["begin"], target, 4, 2, source, 1)
                out.append({"after_dispel": statuses(battle, target)})
                return out
            first = sequence()
            self.assertEqual(first[:3], [{"bypass_flag": 0, "gate": 0}, {"bypass_flag": 1, "gate": 1}, {"zero_seal_is_active": 0}])
            self.assertEqual(set(first[3]["while_sealed"]), {"5", "8"})
            self.assertEqual(set(first[4]["after_dispel"]), {"5"})
            battle.restore(point)
            self.assertEqual(first, sequence())
            self.record(profile, {"status": "passed", "checkpoint_replay_equal": True, "sequence": first})

    def test_reapplication_is_max_and_bomb_keeps_first_value(self):
        for profile, battle, cp in self.sessions:
            _, actors = self.setup_case(battle, cp)
            target = actors[1]
            rows = []
            for key in ("reapplication", "bomb_reapplication"):
                expected = FIXTURE["expectations"][key]
                values = []
                for value in expected["inputs"]:
                    battle._call(VA["direct"], target, expected["status"], value)
                    values.append(statuses(battle, target)[str(expected["status"])]["value"])
                self.assertEqual(values, expected["values_after"])
                rows.append({"case": key, "inputs": expected["inputs"], "actual_values_after": values})
            self.record(profile, {"status": "passed", "branches": rows})

    def test_tick_and_selective_dispel_keep_wound_and_curse(self):
        for profile, battle, cp in self.sessions:
            _, actors = self.setup_case(battle, cp)
            target = actors[1]
            expected = FIXTURE["expectations"]["no_effect_tick"]
            for status in expected["initial_statuses"]:
                battle._call(VA["direct"], target, status, expected["value"])
            before = statuses(battle, target)
            battle._call(VA["tick_no_effect"], target, battle.logic)
            ticked = statuses(battle, target)
            self.assertEqual(set(ticked), set(map(str, expected["retained_statuses"])))
            self.assertTrue(all(row["value"] == 2 for row in ticked.values()))
            battle._call(VA["except_curse"], target)
            selective = statuses(battle, target)
            self.assertEqual(selective, {"7": {"value": 2, "type": 7}})
            battle._call(VA["remove_all"], target)
            self.assertEqual(statuses(battle, target), {})
            self.record(profile, {"status": "passed", "before": before, "after_no_effect_tick": ticked,
                                 "after_except_curse": selective, "after_remove_all": {}})

    def test_off_field_rejects_control_but_accepts_curse(self):
        for profile, battle, cp in self.sessions:
            battle.restore(cp)
            card = battle.create_card(220, 1, 1)
            target = battle.create_battle_card(card)
            self.assertNotEqual(battle.card_snapshot(target)["state"], 2)
            battle._call(VA["direct"], target, 5, 2)
            self.assertEqual(statuses(battle, target), {})
            battle._call(VA["direct"], target, 7, 1)
            actual = statuses(battle, target)
            self.assertEqual(actual, {"7": {"value": 1, "type": 7}})
            self.record(profile, {"status": "passed", "scope": "constructed off-field Card; not a death/revive inheritance test", "actual": actual})

    def automatic_battle(self, battle, actors):
        snapshots = []
        for step in range(2000):
            snapshot = battle.battle_snapshot()
            pointers = {card for side in (0, 1) for offset in (8, 0x38, 0x68, 0x98)
                        for card in battle._pointer_deque(battle.oracle.read64(battle.logic + side * 8) + offset) if card}
            snapshots.append({"native": snapshot,
                              "actor_statuses": [statuses(battle, actor) if actor in pointers else None for actor in actors]})
            if snapshot["battle_end"]:
                return {"status": "native_battle_end", "microsteps": step, "snapshots": snapshots,
                        "effect_exec_entry_counts": dict(battle.effect_entries), "skill_name_emissions": deepcopy(battle.skill_emissions)}
            battle.step()
        raise AssertionError("New interaction case exceeded explicit2000 microsteps")

    def test_actual_attack_wound_and_curse_bypass_haoqi_and_replay(self):
        for profile, battle, cp in self.sessions:
            _, actors = self.setup_case(battle, cp, down_skills=(286, 502), up_skills=(2200,))
            point = battle.checkpoint()
            first = self.automatic_battle(battle, actors)
            observations = [row["actor_statuses"][1] for row in first["snapshots"] if row["actor_statuses"][1] is not None]
            self.assertTrue(any(row.get("6", {}).get("value") == 100 for row in observations))
            self.assertTrue(any(row.get("7", {}).get("value") == 1 for row in observations))
            self.assertGreater(first["effect_exec_entry_counts"].get(332, 0), 0)
            self.assertGreater(first["effect_exec_entry_counts"].get(336, 0), 0)
            battle.restore(point)
            replay = self.automatic_battle(battle, actors)
            self.assertEqual(first, replay)
            self.record(profile, {"status": "passed", "checkpoint_replay_equal": True, "automatic_battle": first})

    def test_actual_stun_allowed_and_haoqi_blocked_differential(self):
        for profile, battle, cp in self.sessions:
            runs = []
            for target_skill in (0, 2200):
                _, actors = self.setup_case(battle, cp, down_skills=(21,), up_skills=(target_skill,))
                result = self.automatic_battle(battle, actors)
                seen = any(row["actor_statuses"][1] is not None and "5" in row["actor_statuses"][1] for row in result["snapshots"])
                self.assertGreater(result["effect_exec_entry_counts"].get(4, 0), 0)
                self.assertEqual(seen, target_skill == 0)
                runs.append({"target_defence_skill": target_skill, "status5_observed": seen, "automatic_battle": result})
            self.record(profile, {"status": "passed", "paired_same_card_and_tape": True, "runs": runs})


if __name__ == "__main__":
    unittest.main()
