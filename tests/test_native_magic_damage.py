"""Real configured magic callers; observers never mutate the native VM.

The synthetic blessing combinations are mechanism probes, not legal loadouts.
Only original initialization, skills and damage methods modify runtime state.
"""

from copy import deepcopy
import gzip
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
FIXTURE_PATH = ROOT / "models/native-magic-damage-0433-v1.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def signed32(value):
    value &= 0xFFFFFFFF
    return value if value < (1 << 31) else value - (1 << 32)


def install_magic_observer(battle):
    battle.magic_events = []
    battle.magic_step = None
    battle.magic_stage = "initialization"
    battle.magic_actors = []
    battle.magic_active = []
    battle.magic_damage = []
    battle.magic_calc = []
    oracle = battle.oracle

    def reg(machine, number, word=False):
        value = machine.reg_read(getattr(oracle.regs, "UC_ARM64_REG_" + ("W" if word else "X") + str(number)))
        return signed32(value) if word else value

    def alias(pointer):
        return ("down", "up")[battle.magic_actors.index(pointer)] if pointer in battle.magic_actors else None

    def skill_info(pointer):
        config = oracle.read64(pointer + 0x30)
        return {"skill_id": oracle.read32(config + 0x48),
                "prototype": oracle.read32(pointer + 8, signed=True),
                "owner": alias(oracle.read64(pointer + 0x38))}

    def emit(kind, **data):
        if len(battle.magic_events) >= FIXTURE["budgets"]["observer_events"]:
            raise AssertionError("Explicit magic observer event budget exceeded")
        battle.magic_events.append({"kind": kind, "stage": battle.magic_stage,
            "step": battle.magic_step,
            "active_skill": battle.magic_active[-1] if battle.magic_active else None, **data})

    def active(machine, pc, size, context):
        info = skill_info(reg(machine, 0))
        battle.magic_active.append(info["skill_id"])
        emit("configured_active_entry", **info)

    def active_end(machine, pc, size, context):
        emit("configured_active_return")
        battle.magic_active.pop()

    def begin(machine, pc, size, context):
        target = reg(machine, 0)
        emit("begin_magic", target=alias(target), source=alias(reg(machine, 1)),
             amount=reg(machine, 2, True), hp_before=oracle.read32(target + 0x84, signed=True),
             caller_va=hex(reg(machine, 30) - oracle.BASE))

    def gate(machine, pc, size, context):
        emit("begin_magic_gate_result", allowed=bool(reg(machine, 0, True) & 1),
             target=alias(reg(machine, 21)), source=alias(reg(machine, 20)), amount=reg(machine, 19, True))

    def during(machine, pc, size, context):
        emit("during_magic", target=alias(reg(machine, 0)), source=alias(reg(machine, 1)),
             amount=reg(machine, 2, True))

    def receive(machine, pc, size, context):
        emit("receive_magic", target=alias(reg(machine, 0)), source=alias(reg(machine, 1)),
             amount=reg(machine, 2, True), caller_va=hex(reg(machine, 30) - oracle.BASE))

    def divine(machine, pc, size, context):
        emit("receive_divine", target=alias(reg(machine, 0)), amount=reg(machine, 1, True),
             source=alias(reg(machine, 2)), source_is_null=reg(machine, 2) == 0,
             caller_va=hex(reg(machine, 30) - oracle.BASE))

    def damage(machine, pc, size, context):
        target = reg(machine, 0)
        battle.magic_damage.append(target)
        emit("receive_damage", target=alias(target), amount=reg(machine, 1, True),
             hp_before=oracle.read32(target + 0x84, signed=True),
             caller_va=hex(reg(machine, 30) - oracle.BASE))

    def damage_end(machine, pc, size, context):
        target = battle.magic_damage.pop()
        emit("damage_return", target=alias(target), actual=reg(machine, 0, True),
             hp_after=oracle.read32(target + 0x84, signed=True))

    def pending(machine, pc, size, context):
        pointer = reg(machine, 1)
        emit("damage_temp_add", damage_type=oracle.read32(pointer, signed=True),
             amount=oracle.read32(pointer + 4, signed=True),
             source=alias(oracle.read64(pointer + 8)), target=alias(oracle.read64(pointer + 16)))

    def pending_exec(machine, pc, size, context):
        emit("damage_temp_executor_entry")

    def passive(machine, pc, size, context):
        pointer = reg(machine, 1)
        info = skill_info(pointer)
        if info["prototype"] in (230, 232, 233):
            emit("passive_trigger", **info, other=alias(reg(machine, 2)),
                 incoming=oracle.read32(pointer + 0x68, signed=True))

    def reflect(machine, pc, size, context):
        pointer = reg(machine, 0)
        emit("reflect_exec", **skill_info(pointer), incoming=oracle.read32(pointer + 0x68, signed=True))

    def reflect_value(machine, pc, size, context):
        emit("reflect_computed", **skill_info(reg(machine, 19)), amount=reg(machine, 21, True))

    def calc(machine, pc, size, context):
        battle.magic_calc.append(skill_info(reg(machine, 0)))
        emit("reducer_input", **battle.magic_calc[-1], amount=reg(machine, 1, True))

    def calc_end(machine, pc, size, context):
        emit("reducer_return", **battle.magic_calc.pop(), amount=reg(machine, 0, True))

    for va, callback in ((0x9EDD48, active), (0x9EDDB8, active_end),
            (0x9DD7B4, begin), (0x9DD7DC, gate), (0x9DDA2C, during), (0x9DDC20, receive),
            (0x9DD2B0, divine), (0x9DD05C, damage), (0x9DD09C, damage_end),
            (0x9D8C90, pending), (0x9D7830, pending_exec), (0x9D8AEC, passive),
            (0x9FC8D4, reflect), (0x9FC990, reflect_value),
            (0x9FD144, calc), (0x9FD198, calc_end), (0x9FD1A8, calc_end), (0x9FD1B0, calc_end)):
        oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE, callback, begin=oracle.BASE + va, end=oracle.BASE + va)


class MagicDefinitionTests(unittest.TestCase):
    def test_real_configuration_and_exact_first_hit_oracles(self):
        self.assertEqual(FIXTURE["library_sha256"], LIBRARY_SHA256)
        for profile in FIXTURE["profiles"]:
            catalog = GameCatalog(ROOT / profile["manifest"])
            for spec in FIXTURE["skill_inputs"].values():
                row = catalog.skills[str(spec["id"])]
                self.assertEqual(int(row["attributes"]["Prototype"]), spec["prototype"])
                self.assertEqual([int(n["attributes"]["Value"]) for n in row["children"]], spec["params"])
                self.assertEqual(row["attributes"]["Condition"], "")
        self.assertEqual(1200 - 800, 400)
        self.assertEqual(400 * 45 // 100, 180)
        self.assertEqual(max(0, 1200 - 9999999), 0)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen ELF and dependencies required")
class NativeMagicDamageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = Path(os.environ["SANGUO_MAGIC_CAPTURE"]) if os.environ.get("SANGUO_MAGIC_CAPTURE") else None
        if cls.output:
            cls.output.mkdir(parents=True, exist_ok=False)
        cls.sessions = []
        for profile in FIXTURE["profiles"]:
            battle = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"], ROOT, manifest=ROOT / profile["manifest"])
            battle.load_combat_config()
            install_magic_observer(battle)
            cls.sessions.append((profile["name"], battle, battle.checkpoint()))
            cls.capture("configuration-" + profile["name"], {"fixture_sha256": sha256(FIXTURE_PATH.read_bytes()).hexdigest(),
                "test_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                "receipt": battle.receipt()})

    @classmethod
    def capture(cls, name, data):
        if cls.output:
            raw = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
            with (cls.output / (name + ".json.gz")).open("xb") as handle:
                handle.write(gzip.compress(raw, mtime=0))

    def setup_case(self, battle, cp, case):
        battle.restore(cp)
        cards = [battle.create_card(220, 70, 1, blessing1=case["attacker_skill"]),
                 battle.create_card(220, 70, 1, blessing1=case["defender_skills"][0], blessing2=case["defender_skills"][1])]
        battle.initialize_battle([], [], tape=bytes(FIXTURE["random_tape"]),
            max_turns=FIXTURE["max_native_turns"], wall_hp=tuple(FIXTURE["wall_hp"]),
            strategies=(None, None), extra_cards=([cards[0]], [cards[1]]))
        battle.magic_actors = [battle._pointer_deque(battle.oracle.read64(battle.logic + side * 8) + 0x68)[0]
                               for side in (0, 1)]
        readback = [battle.card_snapshot(p) for p in battle.magic_actors]
        for side, row in enumerate(readback):
            self.assertEqual((row["attack"], row["hp"], row["max_hp"], row["state"]), (332, 3400, 3400, 2))
            expected = FIXTURE["card"]["retained_original_skills"] + ([case["attacker_skill"]] if side == 0
                else [i for i in case["defender_skills"] if i])
            self.assertEqual(sorted(s["skill_id"] for s in row["skills"] if s), sorted(expected))
        return readback

    def automatic(self, battle):
        battle.magic_stage = "autonomous_configured_skills"
        snapshots = []
        for step in range(FIXTURE["budgets"]["microsteps"]):
            snapshot = battle.battle_snapshot()
            snapshots.append(snapshot)
            if snapshot["battle_end"]:
                self.assertFalse(battle.magic_active or battle.magic_damage or battle.magic_calc)
                self.assertIsNone(battle.failure)
                return {"status": "native_battle_end", "microsteps": step, "snapshots": snapshots,
                        "events": deepcopy(battle.magic_events)}
            battle.magic_step = step
            battle.step()
        self.fail("Explicit magic microstep budget exceeded")

    def assert_first_chain(self, result, case):
        events = [e for e in result["events"] if e["stage"] == "autonomous_configured_skills"]
        first = next(i for i, e in enumerate(events) if e["kind"] == "configured_active_entry"
                     and e["skill_id"] == case["attacker_skill"])
        # The following physical damage is the boundary after native queued
        # effects, not the next cast. Retained Terror (950) also casts magic
        # earlier/later; keep it in the full trace without misattributing it.
        end = next(i for i in range(first + 1, len(events)) if events[i]["kind"] == "receive_damage"
                   and events[i]["caller_va"] == "0x9dd588" and events[i]["target"] == "up")
        group = events[first:end]
        begins = [e for e in group if e["kind"] == "begin_magic"]
        received = [e for e in group if e["kind"] == "receive_magic"]
        pending = [e for e in group if e["kind"] == "damage_temp_add" and e["damage_type"] == 1]
        triggers = [e for e in group if e["kind"] == "passive_trigger" and e["prototype"] == 232]
        reflected = [e for e in group if e["kind"] == "receive_divine" and e["caller_va"] == "0x9fca78"]
        if case["divine"]:
            self.assertFalse(begins or received or pending or triggers or reflected)
            direct = next(e for e in group if e["kind"] == "receive_divine" and e["caller_va"] == "0x9ee0a0")
            self.assertEqual((direct["target"], direct["amount"], direct["source_is_null"]), ("up", 1500, True))
            damage = next(e for e in group if e["kind"] == "damage_return" and e["target"] == "up")
            self.assertEqual(damage["actual"], 1500)
        else:
            self.assertEqual(len(begins), 1)
            self.assertEqual((begins[0]["amount"], begins[0]["caller_va"]), (1200, "0x9ee0ac"))
            gate = next(e for e in group if e["kind"] == "begin_magic_gate_result")
            self.assertEqual(gate["allowed"], not case["immune"])
            if case["immune"]:
                self.assertFalse(received or pending or triggers or reflected)
                self.assertTrue(any(e["kind"] == "passive_trigger" and e["skill_id"] == 574 for e in group))
            else:
                self.assertEqual(len(received), 1)
                self.assertEqual(received[0]["amount"], case["expected_damage"])
                self.assertEqual(len(pending), int(case["reduced"]))
                self.assertEqual(received[0]["caller_va"], "0x9d7ab0" if case["reduced"] else "0x9ddb34")
                damage = next(e for e in group if e["kind"] == "damage_return" and e["target"] == "up")
                self.assertEqual(damage["actual"], case["expected_damage"])
                actual_input = next(e for e in group if e["kind"] == "receive_damage" and e["target"] == "up")
                self.assertEqual(actual_input["hp_before"] - damage["hp_after"], case["expected_damage"])
                if case["reduced"]:
                    self.assertEqual(pending[0]["amount"], case["expected_damage"])
                    reduced = next(e for e in group if e["kind"] == "reducer_return")
                    self.assertEqual(reduced["amount"], case["expected_damage"])
                    self.assertEqual(len(triggers), 1)
                    self.assertEqual(triggers[0]["incoming"], case["expected_damage"])
                self.assertEqual(len(reflected), int(bool(case["expected_reflect"])))
                if reflected:
                    self.assertEqual((reflected[0]["target"], reflected[0]["amount"], reflected[0]["source_is_null"]),
                                     ("down", case["expected_reflect"], True))
                    self.assertTrue(any(e["kind"] == "reflect_computed" and e["amount"] == 180 for e in group))
        return group

    def test_low_level_routes_are_separate_from_configured_caller_claims(self):
        case = next(c for c in FIXTURE["cases"] if c["name"] == "magic_immune_reflect")
        for profile, battle, cp in self.sessions:
            rows = []
            for name, va, argument_style in (("checked_begin", 0x9DD7B4, "magic"),
                    ("unchecked_during", 0x9DDA2C, "magic"),
                    ("direct_divine", 0x9DD2B0, "divine")):
                self.setup_case(battle, cp, case)
                down, up = battle.magic_actors
                battle.magic_stage = "explicit_original_low_level_api_not_autonomous_caller"
                before = battle.card_snapshot(up)["hp"]
                arguments = (up, down, 1200) if argument_style == "magic" else (up, 1200, 0)
                returned = signed32(battle._call(va, *arguments))
                after = battle.card_snapshot(up)["hp"]
                events = deepcopy([e for e in battle.magic_events if e["stage"].startswith("explicit_original")])
                reflected_callback = [e for e in events if e["kind"] == "passive_trigger" and e["prototype"] == 232]
                self.assertEqual((returned, before - after), (-1, 0) if name == "checked_begin" else (1200, 1200))
                self.assertEqual(len(reflected_callback), int(name == "unchecked_during"))
                self.assertFalse(any(e["kind"] == "reflect_exec" for e in events))
                self.assertIsNone(battle.failure)
                rows.append({"route": name, "va": hex(va), "requested": 1200,
                    "returned": returned, "hp_before": before, "hp_after": after, "events": events,
                    "scope": "single direct API call; queued reflection not executed; not a real skill caller"})
            self.capture("low-level-" + profile, {"status": "passed", "cases": rows})

    def test_configured_magic_immunity_deferred_zero_reflect_and_divine_bypass(self):
        for profile, battle, cp in self.sessions:
            rows = []
            for case in FIXTURE["cases"]:
                with self.subTest(profile=profile, case=case["name"]):
                    readback = self.setup_case(battle, cp, case)
                    result = self.automatic(battle)
                    self.capture("raw-" + profile + "-" + case["name"], {"status": "captured_not_test_verdict",
                        "input": case, "readback": readback, "run": result, "receipt": battle.receipt()})
                    chain = self.assert_first_chain(result, case)
                    rows.append({"name": case["name"], "first_chain": chain, "microsteps": result["microsteps"]})
            self.capture("verdict-" + profile, {"status": "passed" if len(rows) == len(FIXTURE["cases"]) else "failed",
                "cases": rows})

    def test_one_checkpoint_replays_the_deferred_reflection(self):
        profile, battle, cp = self.sessions[0]
        case = next(c for c in FIXTURE["cases"] if c["name"] == "fixed800_reflect45")
        self.setup_case(battle, cp, case)
        point = battle.checkpoint()
        first = self.automatic(battle)
        self.assert_first_chain(first, case)
        battle.restore(point)
        second = self.automatic(battle)
        self.assert_first_chain(second, case)
        self.assertEqual(first, second)
        self.capture("checkpoint-" + profile, {"status": "passed", "comparison": "snapshots and exact PC observer events",
            "first": first, "second": second, "whole_vm_memory_equality": False})


if __name__ == "__main__":
    unittest.main()
