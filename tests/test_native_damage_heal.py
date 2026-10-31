"""Independent hand-calculable numeric branches of the original native code.

Only original methods mutate the VM. Observers read registers/memory and never
replace effects. Native API interventions and subsequent autonomous battles are
reported separately; the artificial blessing IDs are not legal-loadout claims.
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
FIXTURE_PATH = ROOT / "models/native-damage-heal-0433-v1.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def signed32(value):
    value &= 0xFFFFFFFF
    return value if value < 1 << 31 else value - (1 << 32)


def install_numeric_observer(battle):
    """Exact-PC observations; no nested emulation or register/memory writes."""
    battle.numeric_events = []
    battle.numeric_step = None
    battle.numeric_stage = "setup"
    battle.numeric_actors = []
    battle.numeric_damage_stack = []
    battle.numeric_heal_stack = []
    battle.numeric_calc_stack = []
    oracle = battle.oracle

    def reg(machine, number, *, word=False):
        value = machine.reg_read(getattr(oracle.regs, "UC_ARM64_REG_" + ("W" if word else "X") + str(number)))
        return signed32(value) if word else value

    def alias(pointer):
        return ("down", "up")[battle.numeric_actors.index(pointer)] if pointer in battle.numeric_actors else None

    def hp(pointer):
        return oracle.read32(pointer + 0x84, signed=True)

    def emit(kind, **data):
        if len(battle.numeric_events) >= 10000:
            raise AssertionError("Numeric observer explicit event budget exceeded")
        battle.numeric_events.append({"kind": kind, "stage": battle.numeric_stage,
                                      "step": battle.numeric_step, **data})

    def during(machine, pc, size, context):
        target, source = reg(machine, 0), reg(machine, 1)
        emit("during_normal", target=alias(target), source=alias(source), hp_before=hp(target),
             attack_sum=oracle.read32(source + 0x78, signed=True) + oracle.read32(source + 0x80, signed=True))

    def normal(machine, pc, size, context):
        emit("receive_normal", target=alias(reg(machine, 0)), source=alias(reg(machine, 1)),
             amount=reg(machine, 2, word=True), caller_va=hex(reg(machine, 30) - oracle.BASE))

    def damage(machine, pc, size, context):
        target = reg(machine, 0)
        battle.numeric_damage_stack.append(target)
        emit("receive_damage", target=alias(target), amount=reg(machine, 1, word=True), hp_before=hp(target))

    def damage_return(machine, pc, size, context):
        target = battle.numeric_damage_stack.pop()
        emit("damage_return", target=alias(target), event_damage=reg(machine, 0, word=True), hp_after=hp(target))

    def attack_event(machine, pc, size, context):
        emit("on_attacked_card", source=alias(reg(machine, 0)), target=alias(reg(machine, 1)),
             event_damage=reg(machine, 2, word=True), caller_va=hex(reg(machine, 30) - oracle.BASE))

    def drain(machine, pc, size, context):
        skill = reg(machine, 19)  # after the native FIFO pop, not stale entry+68
        config = oracle.read64(skill + 0x30)
        emit("drain_fifo_popped", source=alias(oracle.read64(skill + 0x38)),
             skill_id=oracle.read32(config + 0x48), event_damage=oracle.read32(skill + 0x68, signed=True))

    def heal(machine, pc, size, context):
        target = reg(machine, 0)
        battle.numeric_heal_stack.append(target)
        emit("receive_heal", target=alias(target), requested=reg(machine, 1, word=True), hp_before=hp(target),
             max_hp=oracle.read32(target + 0x8C, signed=True), caller_va=hex(reg(machine, 30) - oracle.BASE))

    def heal_return(machine, pc, size, context):
        target = battle.numeric_heal_stack.pop()
        emit("heal_return", target=alias(target), hp_after=hp(target))

    def calc_entry(machine, pc, size, context):
        skill = reg(machine, 0)
        config = oracle.read64(skill + 0x30)
        info = {"skill_id": oracle.read32(config + 0x48), "amount": reg(machine, 1, word=True),
                "target": alias(oracle.read64(skill + 0x38))}
        battle.numeric_calc_stack.append(info)
        emit("reducer_calc", **info)

    def calc_return(machine, pc, size, context):
        emit("reducer_return", **battle.numeric_calc_stack.pop(), result=reg(machine, 0, word=True))

    for va, callback in ((0x9DD454, during), (0x9DD684, normal), (0x9DD05C, damage),
                         (0x9DD09C, damage_return), (0x9DCE68, attack_event),
                         (0x9FE5E0, drain), (0x9DD3A8, heal), (0x9DD40C, heal_return),
                         (0x9FAF30, calc_entry), (0x9FAF4C, calc_return),
                         (0x9FB2F0, calc_entry), (0x9FB308, calc_return), (0x9FB310, calc_return)):
        oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE, callback, begin=oracle.BASE + va, end=oracle.BASE + va)


class NumericDefinitionTests(unittest.TestCase):
    def test_exact_frozen_inputs_and_hand_oracles(self):
        self.assertEqual(FIXTURE["library_sha256"], LIBRARY_SHA256)
        for profile in FIXTURE["profiles"]:
            catalog = GameCatalog(ROOT / profile["manifest"])
            for spec in FIXTURE["skill_inputs"].values():
                row = catalog.skills[str(spec["id"])]
                self.assertEqual(int(row["attributes"]["Prototype"]), spec["prototype"])
                self.assertEqual([int(n["attributes"]["Value"]) for n in row["children"]], spec["params"])
                self.assertEqual(row["attributes"]["Condition"], spec["condition"])
            card = catalog.cards["220"]["attributes"]
            self.assertEqual(int(card["AT"]) + 69 * int(card["APL"]), 332)
            self.assertEqual(int(card["HP"]) + 69 * int(card["HPL"]), 3400)
        self.assertEqual((332 - 105) * 40 // 100, 90)
        self.assertEqual(90 * 63 // 100, 56)
        self.assertEqual((332 - 105) * 40 * 63 // 10000, 57)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen ELF and native dependencies required")
class NativeDamageHealTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = Path(os.environ["SANGUO_NUMERIC_CAPTURE"]) if os.environ.get("SANGUO_NUMERIC_CAPTURE") else None
        if cls.output:
            cls.output.mkdir(parents=True, exist_ok=False)
        cls.sessions = []
        for profile in FIXTURE["profiles"]:
            battle = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"], ROOT, manifest=ROOT / profile["manifest"])
            battle.load_combat_config()
            install_numeric_observer(battle)
            cls.sessions.append((profile["name"], battle, battle.checkpoint()))
            if cls.output:
                data = {"fixture_sha256": sha256(FIXTURE_PATH.read_bytes()).hexdigest(),
                        "test_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                        "native_configuration_receipt": battle.receipt()}
                cls.write_capture("configuration-" + profile["name"], data)

    @classmethod
    def write_capture(cls, name, data):
        if cls.output:
            raw = (json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")
            with (cls.output / (name + ".json.gz")).open("xb") as handle:
                handle.write(gzip.compress(raw, mtime=0))

    def setup_case(self, battle, cp, *, defender=0, ignore=False, injury=1000, wound=0):
        battle.restore(cp)
        cards = [battle.create_card(220, 70, 1, blessing1=46, blessing2=725 if ignore else 0),
                 battle.create_card(220, 70, 1, blessing1=defender)]
        initial = battle.initialize_battle([], [], tape=bytes(FIXTURE["random_tape"]),
            max_turns=FIXTURE["max_native_turns"], wall_hp=tuple(FIXTURE["wall_hp"]),
            strategies=(None, None), extra_cards=([cards[0]], [cards[1]]))
        actors = [battle._pointer_deque(battle.oracle.read64(battle.logic + side * 8) + 0x68)[0]
                  for side in (0, 1)]
        battle.numeric_actors = actors
        readback = [battle.card_snapshot(p) for p in actors]
        self.assertEqual([(r["attack"], r["hp"], r["max_hp"], r["state"]) for r in readback],
                         [(332, 3400, 3400, 2), (332, 3400, 3400, 2)])
        for row in readback:
            self.assertTrue(set(FIXTURE["card"]["retained_original_skills"]).issubset(
                {s["skill_id"] for s in row["skills"] if s}))
        battle.numeric_stage = "synthetic_original_api_preparation"
        if injury:
            actual = signed32(battle._call(0x9DD2B0, actors[0], injury, 0))
            self.assertEqual(actual, injury)
            self.assertEqual(battle.card_snapshot(actors[0])["hp"], 3400 - injury)
        if wound:
            battle._call(0x9DEC60, actors[0], 6, wound)
            status = battle.oracle.read64(actors[0] + 0x138)
            self.assertEqual(battle.oracle.read32(status + 8, signed=True), wound)
        return initial, actors, readback

    def automatic(self, battle):
        snapshots = []
        battle.numeric_stage = "autonomous_battle_after_explicit_api_preparation"
        for step in range(2000):
            snapshot = battle.battle_snapshot()
            snapshots.append(snapshot)
            if snapshot["battle_end"]:
                self.assertFalse(battle.numeric_damage_stack or battle.numeric_heal_stack or battle.numeric_calc_stack)
                return {"status": "native_battle_end", "microsteps": step, "snapshots": snapshots,
                        "events": deepcopy(battle.numeric_events), "effect_entries": dict(battle.effect_entries),
                        "skill_emissions": deepcopy(battle.skill_emissions)}
            battle.numeric_step = step
            battle.step()
        raise AssertionError("Explicit2000 microstep budget exceeded")

    def assert_first_hit_chain(self, result, case):
        events = [e for e in result["events"] if e["stage"].startswith("autonomous")]
        # Match original onAttackedCard -> FIFO pop -> original receiveHeal, not
        # a skill-name event or end-of-round net HP with unrelated effects.
        index, attack = next((i, e) for i, e in enumerate(events) if e["kind"] == "on_attacked_card" and e["source"] == "down")
        self.assertEqual(attack["event_damage"], case["expected_first_damage"])
        deferred = bool(case["defender_skill"] and not case["attacker_ignore"])
        self.assertEqual(attack["caller_va"], "0x9d795c" if deferred else "0x9dc808")
        before = events[:index]
        self.assertTrue(any(e["kind"] == "during_normal" and e["source"] == "down" and e["attack_sum"] == 332 for e in before))
        normal = [e for e in before if e["kind"] == "receive_normal" and e["source"] == "down"][-1]
        self.assertEqual(normal["amount"], case["expected_first_damage"])
        self.assertEqual(normal["caller_va"], "0x9d789c" if deferred else "0x9dd588")
        reduced = [e for e in before if e["kind"] == "reducer_return" and e["target"] == "up"]
        self.assertEqual(len(reduced), int(deferred))
        if deferred:
            self.assertEqual(reduced[0]["skill_id"], case["defender_skill"])
            self.assertEqual(reduced[0]["amount"], 332)
            self.assertEqual(reduced[0]["result"], case["expected_first_damage"])
        drained = next(e for e in events[index + 1:] if e["kind"] == "drain_fifo_popped" and e["source"] == "down")
        self.assertEqual(drained["skill_id"], 46)
        self.assertEqual(drained["event_damage"], case["expected_first_damage"])
        heal_index, heal = next((i, e) for i, e in enumerate(events[index + 1:], start=index + 1)
                                if e["kind"] == "receive_heal" and e["target"] == "down")
        self.assertEqual(heal["caller_va"], "0x9fe87c")
        self.assertEqual(heal["requested"], case["expected_first_drain_request"])
        after = next(e for e in events[heal_index + 1:] if e["kind"] == "heal_return" and e["target"] == "down")
        self.assertEqual(after["hp_after"] - heal["hp_before"], case["expected_first_heal_delta"])
        return {"first_attack_event": attack, "first_normal_input": normal, "first_fifo": drained,
                "first_heal_request": heal, "first_heal_return": after}

    def test_full_autonomous_damage_reduction_drain_and_bypass(self):
        for profile, battle, cp in self.sessions:
            rows = []
            for case in FIXTURE["automatic_cases"]:
                with self.subTest(profile=profile, case=case["name"]):
                    initial, actors, readback = self.setup_case(battle, cp, defender=case["defender_skill"],
                        ignore=case["attacker_ignore"], wound=case["attacker_wound"])
                    result = self.automatic(battle)
                    self.write_capture("automatic-raw-" + profile + "-" + case["name"],
                        {"status": "captured_not_a_test_verdict", "input": case,
                         "initial_native_readback": readback, "automatic_battle": result})
                    chain = self.assert_first_hit_chain(result, case)
                    rows.append({"input": case, "initial_native_readback": readback, "first_chain": chain,
                                 "automatic_battle": result})
            self.write_capture("automatic-" + profile, {
                "status": "passed" if len(rows) == len(FIXTURE["automatic_cases"]) else "failed_case_assertions",
                "expected_case_count": len(FIXTURE["automatic_cases"]), "cases": rows})

    def test_double_rounding_battle_checkpoint_replays_exactly(self):
        case = next(c for c in FIXTURE["automatic_cases"] if c["name"] == "fixed105_wound37")
        for profile, battle, cp in self.sessions:
            self.setup_case(battle, cp, defender=514, wound=37)
            point = battle.checkpoint()
            first = self.automatic(battle)
            self.assert_first_hit_chain(first, case)
            battle.restore(point)
            second = self.automatic(battle)
            self.assertEqual(first, second)
            self.write_capture("checkpoint-" + profile, {"status": "passed", "checkpoint_replay_equal": True,
                                                        "automatic_battle": first})

    def test_original_heal_zero_negative_fraction_and_clamp(self):
        cases = [(-2147483648, 0, 0), (-1, 0, 0), (0, 0, 0), (1, 0, 1),
                 (90, 37, 56), (90, 100, 0), (90, 101, 0),
                 (999, 0, 999), (1000, 0, 1000), (1001, 0, 1000),
                 (16777217, 0, 1000), (2147483647, 100, 0)]
        for profile, battle, cp in self.sessions:
            self.setup_case(battle, cp)
            point = battle.checkpoint()
            rows = []
            for amount, wound, expected in cases:
                battle.restore(point)
                actor = battle.numeric_actors[0]
                if wound:
                    battle._call(0x9DEC60, actor, 6, wound)
                before = battle.card_snapshot(actor)
                battle.numeric_stage = "synthetic_direct_original_receiveHeal"
                battle._call(0x9DD3A8, actor, amount)
                after = battle.card_snapshot(actor)
                self.assertEqual(after["hp"] - before["hp"], expected)
                self.assertEqual(after["max_hp"], 3400)
                self.assertEqual(after["state"], 2)
                rows.append({"amount": amount, "wound": wound, "expected_delta": expected,
                             "before": before, "after": after, "events": deepcopy(battle.numeric_events)})
            self.write_capture("direct-heal-" + profile, {"status": "passed", "cases": rows})

    def test_original_heal_float32_boundaries_and_native_signed_addition(self):
        # The helper executes the same SCVTF/FDIV/FMUL/FCVTZS path without an
        # HP clamp, making f32 precision independently visible. INT_MAX has an
        # ARM64 saturated conversion, then receiveHeal uses an unguarded W add.
        cases = [(0, 0, 0), (1, 0, 1), (16777217, 0, 16777216),
                 (2147483647, 0, 2147483647), (90, 37, 56), (90, 101, 0)]
        for profile, battle, cp in self.sessions:
            self.setup_case(battle, cp)
            point = battle.checkpoint()
            rows = []
            for amount, wound, expected in cases:
                battle.restore(point)
                actor = battle.numeric_actors[0]
                if wound:
                    battle._call(0x9DEC60, actor, 6, wound)
                actual = signed32(battle._call(0x9DD410, actor, amount))
                self.assertEqual(actual, expected)
                rows.append({"amount": amount, "wound": wound, "calcHealReduce_result": actual})
            battle.restore(point)
            actor = battle.numeric_actors[0]
            battle.numeric_stage = "synthetic_intmax_api_boundary_not_normal_skill_input"
            battle._call(0x9DD3A8, actor, 2147483647)
            after = battle.card_snapshot(actor)
            self.assertEqual(after["hp"], -2147481249)
            self.assertEqual(after["state"], 2)  # receiveHeal does not run dieCard
            self.write_capture("float-signed-" + profile, {"status": "passed", "helper_cases": rows,
                "intmax_direct_heal": {"initial_hp": 2400, "requested": 2147483647,
                                       "native_after": after, "scope": "explicit artificial API edge, not a reachable skill claim"}})


if __name__ == "__main__":
    unittest.main()
