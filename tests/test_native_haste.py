"""Original native haste branches; no host writes to wait or skill state."""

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


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILE = ROOT / "models/native-haste-0433-v1.json"
FIXTURE = json.loads(FIXTURE_FILE.read_text(encoding="utf-8"))
EXEC_HASTE = 0x9EE708
DRAW = 0xA09904


def skill_pointer(battle, actor, identifier):
    begin, end = battle.oracle.read64(actor + 0xB8), battle.oracle.read64(actor + 0xC0)
    for address in range(begin, end, 8):
        skill = battle.oracle.read64(address)
        config = battle.oracle.read64(skill + 0x30)
        if battle.oracle.read32(config + 0x48) == identifier:
            return skill
    raise AssertionError("Native source actor does not own expected skill")


def focused_state(battle):
    state = {"turn": battle.oracle.read32(battle.logic + 0x28, signed=True),
             "phase": battle.oracle.read32(battle.logic + 0x20, signed=True),
             "random_position": battle.oracle.read32(battle.logic + 0x108, signed=True), "players": {}}
    for side, offset in (("down", 0), ("up", 8)):
        player = battle.oracle.read64(battle.logic + offset)
        zones = {}
        for name, zone in (("deck", 8), ("hand", 0x38), ("field", 0x68), ("grave", 0x98)):
            zones[name] = [{"id": battle.oracle.read32(p + 0x48, signed=True),
                            "wait": battle.oracle.read32(p + 0x70, signed=True),
                            "position": battle.oracle.read32(p + 0x10, signed=True),
                            "state": battle.oracle.read32(p + 0x94, signed=True)} if p else None
                           for p in battle._pointer_deque(player + zone)]
        state["players"][side] = zones
    return state


def install_haste_observer(battle):
    battle.haste_events = []
    battle.haste_step = None

    def emit(kind, pointer, **fields):
        if len(battle.haste_events) >= 5000:
            raise AssertionError("Haste observer budget exceeded")
        battle.haste_events.append({"kind": kind, "step": battle.haste_step,
            "card_id": battle.oracle.read32(pointer + 0x48, signed=True),
            "wait": battle.oracle.read32(pointer + 0x70, signed=True),
            "state": battle.oracle.read32(pointer + 0x94, signed=True),
            "turn": battle.oracle.read32(battle.logic + 0x28, signed=True) if battle.logic else None,
            "phase": battle.oracle.read32(battle.logic + 0x20, signed=True) if battle.logic else None,
            **fields})

    def haste(machine, pc, size, context):
        skill = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_X0)
        config = battle.oracle.read64(skill + 0x30)
        source = battle.oracle.read64(skill + 0x38)
        emit("haste_exec", source, skill_id=battle.oracle.read32(config + 0x48))

    def change(machine, pc, size, context):
        actor = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_X0)
        value = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_W1)
        value = value if value < 1 << 31 else value - (1 << 32)
        emit("change_wait", actor, delta=value)

    def special(machine, pc, size, context):
        player = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_X0)
        actor = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_X1)
        emit("special_summon", actor, field_count=battle.oracle.read64(player + 0x90))

    def entry(machine, pc, size, context):
        actor = machine.reg_read(battle.oracle.regs.UC_ARM64_REG_X0)
        emit("on_goto_field", actor)

    for address, callback in ((EXEC_HASTE, haste), (0x9DF534, change), (0xA09FC4, special), (0x9DDFA4, entry)):
        battle.oracle.uc.hook_add(battle.oracle.uc_api.UC_HOOK_CODE, callback,
            begin=battle.oracle.BASE + address, end=battle.oracle.BASE + address)


class HasteDefinitionTests(unittest.TestCase):
    def test_exact_shensu_identity_and_versioned_skin_components(self):
        for profile in FIXTURE["profiles"]:
            catalog = GameCatalog(ROOT / profile["manifest"])
            row = catalog.skill(2201)
            self.assertEqual(row["attributes"]["Name"], "神速")
            self.assertEqual(int(row["prototype"]), 62)
            self.assertEqual([int(row["params"][f"param{i}"]) for i in (1, 2, 3)], [100, 3, 1])
            self.assertEqual(row["attributes"]["Summon"], "1")
            self.assertIn("2201", catalog.inscriptions)
            skin = catalog.skill(6302)
            expected = [100, 3, 1] if profile["name"] == "packaged" else [100, 2, 0]
            self.assertEqual([int(skin["params"][f"param{i}"]) for i in (1, 2, 3)], expected)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Frozen local ELF and native dependencies required")
class NativeHasteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sessions = []
        cls.capture = Path(os.environ["SANGUO_HASTE_CAPTURE"]) if os.environ.get("SANGUO_HASTE_CAPTURE") else None
        if cls.capture:
            cls.capture.mkdir(parents=True, exist_ok=False)
        for profile in FIXTURE["profiles"]:
            battle = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"], ROOT, manifest=ROOT / profile["manifest"])
            battle.load_combat_config()
            install_haste_observer(battle)
            cls.sessions.append((profile["name"], battle, battle.checkpoint()))

    def save(self, name, value):
        if self.capture:
            raw = gzip.compress((json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+"\n").encode("utf-8"), mtime=0)
            path = self.capture / (name + ".json.gz")
            with path.open("xb") as handle:
                handle.write(raw)

    def primitive(self, battle, cp, case):
        battle.restore(cp)
        deck = [battle.create_card(i, FIXTURE["level"], FIXTURE["stars"]) for i in case["deck"]]
        up = [battle.create_card(i, FIXTURE["level"], FIXTURE["stars"]) for i in FIXTURE["enemy_deck"]]
        extra = [battle.create_card(220, 1, 1, blessing1=case["skill_id"])]
        extra += [battle.create_card(220, 1, 1) for _ in range(case["field_count"] - 1)]
        battle.initialize_battle(deck, up, tape=bytes(case["tape"]), max_turns=FIXTURE["max_native_turns"],
            wall_hp=tuple(FIXTURE["wall_hp"]), strategies=(None, None), extra_cards=(extra, ()))
        player = battle.oracle.read64(battle.logic)
        actor = battle._pointer_deque(player + 0x68)[0]
        for _ in range(case["draws"]):
            self.assertEqual(battle._call(DRAW, player), 1)
        before = focused_state(battle)
        self.assertEqual([r["wait"] for r in before["players"]["down"]["hand"]], case["expected_before_waits"])
        point = battle.checkpoint()
        def execute():
            start = len(battle.haste_events)
            battle._call(EXEC_HASTE, skill_pointer(battle, actor, case["skill_id"]), battle.logic)
            return {"after": focused_state(battle), "events": deepcopy(battle.haste_events[start:]),
                    "skill_emissions": deepcopy(battle.skill_emissions)}
        first = execute()
        battle.restore(point)
        self.assertEqual(first, execute())
        changes = [e for e in first["events"] if e["kind"] == "change_wait"]
        self.assertEqual([e["card_id"] for e in changes], [] if case["expected_target"] is None else [case["expected_target"]])
        after = first["after"]["players"]["down"]
        self.assertEqual([r["id"] for r in after["hand"]], case["expected_hand_ids"])
        self.assertEqual([r["id"] for r in after["field"]], case["expected_field_ids"])
        if case["expected_target"] is not None:
            target = next(r for r in after["hand"]+after["field"] if r["id"] == case["expected_target"])
            self.assertEqual(target["wait"], case["expected_after_wait"])
        self.assertEqual(first["after"]["random_position"] - before["random_position"], 1)
        if case["name"] == "full_field_keeps_zero_wait_in_hand":
            self.assertEqual([e["field_count"] for e in first["events"] if e["kind"] == "special_summon"], [5])
            self.assertFalse(any(e["kind"] == "on_goto_field" for e in first["events"]))
        return {"case": case, "before": before, **first, "checkpoint_replay_equal": True,
                "scope": "explicit original-native draw/skill API intervention; not an automatic battle",
                "receipt": battle.receipt()}

    def test_primitive_selection_ties_zero_failure_empty_and_full_field(self):
        for name, battle, cp in self.sessions:
            for case in FIXTURE["primitive_cases"]:
                with self.subTest(profile=name, case=case["name"]):
                    result = self.primitive(battle, cp, case)
                    self.save(name + "-" + case["name"], result)

    def test_automatic_ready_batch_then_haste_same_microstep_and_replay(self):
        case = FIXTURE["automatic_case"]
        for name, battle, cp in self.sessions:
            battle.restore(cp)
            down = [battle.create_card(r["id"], 1, 1, blessing1=r["inscription"]) for r in case["deck"]]
            up = [battle.create_card(220, 1, 1)]
            battle.initialize_battle(down, up, tape=bytes(case["tape"]), max_turns=FIXTURE["max_native_turns"],
                wall_hp=tuple(FIXTURE["wall_hp"]), strategies=(None, None))
            point = battle.checkpoint()
            def run():
                snapshots = []
                for step in range(case["max_microsteps"]):
                    battle.haste_step = step
                    snap = battle.battle_snapshot()
                    snapshots.append({"native": snap, "focused": focused_state(battle)})
                    if snap["battle_end"]:
                        return {"snapshots": snapshots, "microsteps": step,
                            "events": deepcopy(battle.haste_events), "effect_entries": dict(battle.effect_entries),
                            "skill_emissions": deepcopy(battle.skill_emissions),
                            "damage_entries": deepcopy(battle.damage_entries)}
                    battle.step()
                self.fail("Automatic haste case exceeded its explicit microstep budget")
            first = run()
            battle.restore(point)
            self.assertEqual(first, run())
            events = first["events"]
            haste = next(e for e in events if e["kind"] == "haste_exec" and e["skill_id"] == 2201)
            self.assertEqual(haste["turn"], case["expected_entry_turn"])
            index = events.index(haste)
            entered = [e["card_id"] for e in events[:index] if e["kind"] == "on_goto_field" and e["turn"] == haste["turn"]]
            self.assertEqual(entered, case["expected_ready_batch_entry_order"])
            sequence = [e for e in events[index:] if e["step"] == haste["step"]]
            self.assertEqual([(e["kind"], e["card_id"], e["wait"]) for e in sequence],
                [("haste_exec", 220, 0), ("change_wait", 58, 3), ("special_summon", 58, 0), ("on_goto_field", 58, 0)])
            self.assertEqual(sum(e["kind"] == "haste_exec" and e.get("skill_id") == 2201 for e in events), 1)
            self.save(name + "-automatic", {"case": case, "result": first, "checkpoint_replay_equal": True,
                "scope": "original automatic battle from initial deck to native end; no interventions",
                "receipt": battle.receipt()})


if __name__ == "__main__":
    unittest.main()
