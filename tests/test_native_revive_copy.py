"""Original death/revival and template-copy identity, with bounded state reads.

API cells and a fully autonomous death->202 battle are separate. No host write
changes combat values, state, flags or skill iterators. Pointer aliases are
per-instance; UID/template equality never merges instances.
"""
from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import struct
import unittest

from sanguo.game_catalog import GameCatalog
from sanguo.native_player import NativePlayerBattle, INT_OFFSETS


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "models/native-revive-copy-0433-v1.json"
FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
SOURCE = {"kind": "synthetic", "description": "Explicit Card14 identity regression; no account or legality claim."}
ZONES = (("deck", 8), ("hand", 0x38), ("field", 0x68), ("grave", 0x98),
         ("conjure_owned", 0xF8), ("conjure_dying", 0x128))


def instance_alias(battle, pointer):
    if not pointer:
        return None
    if pointer not in battle.life_aliases:
        battle.life_aliases[pointer] = "instance-" + str(len(battle.life_aliases) + 1)
    return battle.life_aliases[pointer]


def raw_state(battle, pointer):
    """Known fields only, usable in read-only hooks without nested emulation."""
    oracle = battle.oracle
    fields = {key: oracle.read32(pointer + offset, signed=True) for key, offset in (
        ("card_id", 0x48), ("level", 0x4C), ("stars", 0x50), ("inscription", 0x54),
        ("rune", 0x58), ("skin", 0x5C), ("exp", 0x68), ("wait", 0x70),
        ("evolve", 0x74), ("current_AT_component", 0x78), ("AT_base", 0x7C),
        ("AT_modifier", 0x80), ("HP", 0x84), ("HP_base", 0x88), ("max_HP", 0x8C),
        ("state", 0x94), ("position", 0x10))}
    fields["instance"] = instance_alias(battle, pointer)
    fields["conjure_source_instance"] = instance_alias(battle, oracle.read64(pointer + 8))
    fields["statuses"] = {}
    for status in range(16):
        p = oracle.read64(pointer + 0x108 + 8 * status)
        if p:
            fields["statuses"][str(status)] = oracle.read32(p + 8, signed=True)
            if oracle.read32(p + 12, signed=True) != status:
                raise AssertionError("Status slot/type mismatch")
    begin, end = oracle.read64(pointer + 0xB8), oracle.read64(pointer + 0xC0)
    if end < begin or (end - begin) % 8 or end - begin > 4096:
        raise AssertionError("Native skill vector observation budget exceeded")
    fields["skills"] = []
    for address in range(begin, end, 8):
        skill = oracle.read64(address)
        if not skill:
            fields["skills"].append(None)
            continue
        if skill not in battle.life_skill_aliases:
            battle.life_skill_aliases[skill] = "skill-instance-" + str(len(battle.life_skill_aliases) + 1)
        config = oracle.read64(skill + 0x30)
        fields["skills"].append({"skill_id": oracle.read32(config + 0x48) if config else None,
            "prototype": oracle.read32(skill + 8, signed=True), "instance": battle.life_skill_aliases[skill]})
    return fields


def zones(battle, player):
    return {key: [instance_alias(battle, p) for p in battle._pointer_deque(player + offset)]
            for key, offset in ZONES}


def skill_pointer(battle, instance, identifier):
    begin, end = battle.oracle.read64(instance + 0xB8), battle.oracle.read64(instance + 0xC0)
    for address in range(begin, end, 8):
        p = battle.oracle.read64(address)
        config = battle.oracle.read64(p + 0x30)
        if battle.oracle.read32(config + 0x48) == identifier:
            return p
    raise AssertionError("Requested original skill is not owned by the actor")


def install_lifecycle_observer(battle):
    battle.life_aliases, battle.life_skill_aliases = {}, {}
    battle.life_events, battle.life_copies = [], []
    battle.life_stage, battle.life_step = "initialization", None
    oracle = battle.oracle

    def reg(machine, number):
        return machine.reg_read(getattr(oracle.regs, "UC_ARM64_REG_X" + str(number)))

    def emit(kind, pointer=None, **extra):
        if len(battle.life_events) >= 15000:
            raise AssertionError("Explicit lifecycle event budget exceeded")
        row = {"kind": kind, "stage": battle.life_stage, "step": battle.life_step, **extra}
        if pointer:
            row["card"] = raw_state(battle, pointer)
        battle.life_events.append(row)

    def actor_entry(kind):
        def callback(machine, pc, size, context):
            emit(kind, reg(machine, 0))
        return callback

    def player_entry(kind):
        def callback(machine, pc, size, context):
            lr = reg(machine, 30)
            emit(kind, reg(machine, 1), caller_va=hex(lr - oracle.BASE)
                 if oracle.BASE <= lr < oracle.BASE + 0x2000000 else "explicit_host_native_call",
                 zones=zones(battle, reg(machine, 0)))
        return callback

    def effect(kind):
        def callback(machine, pc, size, context):
            skill = reg(machine, 0)
            config = oracle.read64(skill + 0x30)
            emit(kind, oracle.read64(skill + 0x38), skill_id=oracle.read32(config + 0x48))
        return callback

    def moving(machine, pc, size, context):
        pointer = reg(machine, 1)
        player = oracle.read64(pointer)
        emit("on_card_moving", pointer, zones=zones(battle, player))

    def conjure_input(machine, pc, size, context):
        source = reg(machine, 1)
        # Original Card constructor/makeInfo created this64-byte stack Card.
        fields = {key: oracle.read32(source + offset, signed=True) for key, offset in INT_OFFSETS.items()}
        fields.update(uid=oracle.read64(source), attack=struct.unpack("<f", oracle.uc.mem_read(source + 0xC, 4))[0],
                      hp=struct.unpack("<f", oracle.uc.mem_read(source + 0x10, 4))[0],
                      locked=struct.unpack("<H", oracle.uc.mem_read(source + 0x38, 2))[0])
        emit("conjure_input", source_instance=instance_alias(battle, reg(machine, 2)),
             input_card14=fields, constructor_bool_w3=machine.reg_read(oracle.regs.UC_ARM64_REG_W3))

    def copied(machine, pc, size, context):
        pointer = reg(machine, 0)
        if pointer:
            battle.life_copies.append(pointer)
        emit("copy100_conjure_return", pointer, returned_null=not bool(pointer))

    entries = ((0x9DE5DC, actor_entry("on_died")), (0x9DE29C, actor_entry("on_leave_field")),
               (0x9F9ACC, effect("rebirth202_exec")), (0x9EBE34, effect("revive53_exec")),
               (0x9F7804, effect("copy100_exec")), (0xA0AC08, player_entry("die_card")),
               (0xA0ADA4, player_entry("revive_card")), (0xA0AFB0, player_entry("revive_to_deck")),
               (0xA0A3FC, player_entry("die_conjure")), (0x9D8C38, moving),
               (0xA0A2DC, conjure_input), (0x9F7A18, copied))
    for va, callback in entries:
        oracle.uc.hook_add(oracle.uc_api.UC_HOOK_CODE, callback, begin=oracle.BASE + va, end=oracle.BASE + va)


class LifecycleDefinitions(unittest.TestCase):
    def test_exact_skills_and_complete_synthetic_source_fields(self):
        for profile in FIXTURE["profiles"]:
            catalog = GameCatalog(ROOT / profile["manifest"])
            for spec in FIXTURE["skill_inputs"].values():
                row = catalog.skills[str(spec["id"])]
                self.assertEqual(int(row["attributes"]["Prototype"]), spec["prototype"])
                self.assertEqual([int(p["attributes"]["Value"]) for p in row["children"]], spec["params"])
                self.assertEqual(row["attributes"]["Summon"], spec["summon"])
            self.assertEqual(catalog.skins["1"]["attributes"]["cardid"], "10")
        for key in ("metadata_card", "gate_card", "automatic_card", "copy_target"):
            self.assertEqual(len(FIXTURE[key]), 14)
            self.assertEqual((FIXTURE[key]["exp"], FIXTURE[key]["evolve"]), (456, 5))


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "Explicit frozen ELF and native dependencies required")
class NativeReviveCopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.capture = Path(os.environ["SANGUO_LIFECYCLE_CAPTURE"]) if os.environ.get("SANGUO_LIFECYCLE_CAPTURE") else None
        if cls.capture:
            cls.capture.mkdir(parents=True, exist_ok=False)
        cls.sessions = []
        for profile in FIXTURE["profiles"]:
            b = NativePlayerBattle(os.environ["SANGUO_NATIVE_LIBRARY"], ROOT, manifest=ROOT / profile["manifest"])
            b.load_combat_config()
            install_lifecycle_observer(b)
            cls.sessions.append((profile["name"], b, b.checkpoint()))
            cls.save("configuration-" + profile["name"], {
                "fixture_sha256": sha256(FIXTURE_PATH.read_bytes()).hexdigest(),
                "test_source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "receipt": b.receipt()})

    @classmethod
    def save(cls, name, value):
        if cls.capture:
            raw = gzip.compress((json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+"\n").encode("utf-8"), mtime=0)
            with (cls.capture / (name + ".json.gz")).open("xb") as handle:
                handle.write(raw)

    def initialize(self, b, down, up):
        return b.initialize_battle(down, up, tape=bytes(FIXTURE["random_tape"]),
            max_turns=FIXTURE["max_native_turns"], wall_hp=tuple(FIXTURE["wall_hp"]), strategies=(None, None))

    def draw_and_place_first(self, b, player):
        instance = b._pointer_deque(player + 8)[0]
        self.assertEqual(b._call(0xA09904, player), 1)
        b._call(0xA09FC4, player, instance)
        self.assertIn(instance, b._pointer_deque(player + 0x68))
        self.assertEqual(b.card_snapshot(instance)["state"], 2)
        return instance

    def mutated(self, b, p, curse):
        baseline = raw_state(b, p)
        b._call(0x9DE938, p, 17)
        b._call(0x9DE94C, p, 53)
        b._call(0x9DD2B0, p, 123, 0)
        b._call(0x9DEC60, p, 6, 37)
        b._call(0x9DEC60, p, 7, curse)
        after = raw_state(b, p)
        self.assertEqual(after["current_AT_component"], baseline["current_AT_component"] + 17)
        self.assertEqual(after["max_HP"], baseline["max_HP"] + 53)
        self.assertEqual(after["HP"], baseline["HP"] + 53 - 123)
        self.assertEqual(after["statuses"], {"6": 37, "7": curse})
        return baseline, after

    def assert_reset_identity(self, original, after):
        for key in ("instance", "card_id", "level", "stars", "inscription", "rune", "skin", "exp", "evolve", "AT_base", "HP_base", "skills"):
            self.assertEqual(after[key], original[key], key)
        self.assertEqual(after["HP"], original["HP_base"])
        self.assertEqual(after["max_HP"], original["HP_base"])
        self.assertEqual(after["current_AT_component"], original["AT_base"])
        self.assertEqual(after["AT_modifier"], 0)
        self.assertEqual(after["statuses"], {})

    def test_original_revive_helpers_preserve_instance_metadata_and_choose_destination(self):
        for profile, b, cp in self.sessions:
            for case in FIXTURE["helper_cases"]:
                b.restore(cp)
                source = b.create_player_card(FIXTURE["metadata_card"], input_source=SOURCE)
                fillers = [b.create_card(220, 1, 1) for _ in range(6)]
                enemy = b.create_card(220, 1, 1)
                self.initialize(b, [source, *fillers], [enemy])
                player = b.oracle.read64(b.logic)
                p = self.draw_and_place_first(b, player)
                original_source = bytes(b.oracle.uc.mem_read(source, 64))
                b.life_stage = "synthetic_original_api_helper"
                original, changed = self.mutated(b, p, 1)
                for _ in range(case["fill_hand"]):
                    self.assertEqual(b._call(0xA09904, player), 1)
                before_zones = zones(b, player)
                # Nonzero-skin Card10 owns original340/338. We do not suppress
                # it or call this a lethal-damage test: this is original dieCard.
                b._call(0xA0AC08, player, p)
                dead = raw_state(b, p)
                self.assertEqual(dead["state"], 3)
                self.assertEqual(dead["statuses"], {"7": 1})
                self.assertIn(dead["instance"], zones(b, player)["grave"])
                b._call(int(case["method_va"], 16), player, p)
                after, after_zones = raw_state(b, p), zones(b, player)
                self.assert_reset_identity(original, after)
                self.assertEqual(after["state"], case["expected_state"])
                self.assertNotIn(after["instance"], after_zones["grave"])
                self.assertNotIn(after["instance"], after_zones["field"])
                if case["expected_zone"] == "deck":
                    self.assertEqual(after_zones["deck"], [after["instance"], *before_zones["deck"]])
                else:
                    self.assertEqual(after_zones["hand"], [*before_zones["hand"], after["instance"]])
                self.assertEqual(bytes(b.oracle.uc.mem_read(source, 64)), original_source)
                self.save(profile + "-helper-" + case["name"], {"status": "passed", "input": case,
                    "original_source_card14": b.player_card_snapshot(source), "baseline": original,
                    "mutated": changed, "before_zones": before_zones, "grave": dead,
                    "after": after, "after_zones": after_zones, "events": deepcopy(b.life_events)})

    def test_actual202_and53_methods_honor_positive_curse_not_zero_object(self):
        for profile, b, cp in self.sessions:
            for kind in (202, 53):
                for curse in (0, 1):
                    b.restore(cp)
                    source = b.create_player_card(FIXTURE["gate_card"], input_source=SOURCE)
                    caster = b.create_card(220, 1, 1, blessing1=1228) if kind == 53 else None
                    enemy = b.create_card(220, 1, 1)
                    self.initialize(b, [source] + ([caster] if caster else []), [enemy])
                    player = b.oracle.read64(b.logic)
                    victim = self.draw_and_place_first(b, player)
                    actor = self.draw_and_place_first(b, player) if caster else victim
                    b.life_stage = "synthetic_actual_skill_method_after_original_lethal_damage"
                    original, changed = self.mutated(b, victim, curse)
                    b._call(0x9DD05C, victim, changed["HP"] + 1)
                    dead = raw_state(b, victim)
                    self.assertEqual(dead["state"], 3)
                    self.assertEqual(dead["statuses"], {"7": curse})
                    sid, entry = (1093, 0x9F9ACC) if kind == 202 else (1228, 0x9EBE34)
                    start = len(b.life_events)
                    b._call(entry, skill_pointer(b, actor, sid), b.logic)
                    after, events = raw_state(b, victim), b.life_events[start:]
                    helpers = [e for e in events if e["kind"] in ("revive_card", "revive_to_deck")]
                    self.assertEqual(len(helpers), 1 if curse == 0 else 0)
                    if curse:
                        self.assertEqual(after, dead)
                        self.assertIn(dead["instance"], zones(b, player)["grave"])
                    else:
                        self.assert_reset_identity(original, after)
                        self.assertEqual(after["state"], 1 if kind == 202 else 0)
                        self.assertEqual(helpers[0]["caller_va"], "0x9f9c34" if kind == 202 else "0x9ec290")
                    self.save(f"{profile}-skill{kind}-curse{curse}", {"status": "passed", "curse": curse,
                        "kind": kind, "baseline": original, "mutated": changed, "grave": dead,
                        "after": after, "zones": zones(b, player), "events": deepcopy(b.life_events)})

    def test_copy100_rebuilds_template_with_new_identity_and_drops_second_equipment(self):
        for profile, b, cp in self.sessions:
            for skill, unit_stats in ((8007, False), (2868, True)):
                b.restore(cp)
                source = b.create_player_card(FIXTURE["copy_target"], input_source=SOURCE)
                caster = b.create_card(220, 1, 1, blessing1=skill)
                baseline_card = b.create_card(10, 70, 3, blessing1=2200, blessing2=0, skin=1)
                baseline_instance = b.create_battle_card(baseline_card)
                baseline = raw_state(b, baseline_instance)
                self.initialize(b, [caster], [source])
                down, up = b.oracle.read64(b.logic), b.oracle.read64(b.logic + 8)
                actor = self.draw_and_place_first(b, down)
                target = self.draw_and_place_first(b, up)
                source_bytes = bytes(b.oracle.uc.mem_read(source, 64))
                b.life_stage = "synthetic_original_copy100_method"
                original, changed = self.mutated(b, target, 1)
                start = len(b.life_events)
                b._call(0x9F7804, skill_pointer(b, actor, skill), b.logic)
                self.assertEqual(len(b.life_copies), 1)
                clone = b.life_copies[0]
                actual = raw_state(b, clone)
                self.assertNotEqual(clone, target)
                self.assertNotEqual(actual["instance"], original["instance"])
                self.assertEqual(actual["conjure_source_instance"], instance_alias(b, actor))
                for key in ("card_id", "level", "stars", "skin", "inscription"):
                    self.assertEqual(actual[key], original[key])
                self.assertEqual((actual["exp"], actual["evolve"], actual["rune"]), (0, 0, 0))
                self.assertEqual(actual["statuses"], {})
                self.assertEqual(actual["AT_modifier"], 0)
                self.assertEqual((actual["AT_base"], actual["HP_base"], actual["max_HP"]),
                                 (baseline["AT_base"], baseline["HP_base"], baseline["max_HP"]))
                self.assertEqual((actual["current_AT_component"], actual["HP"]),
                                 (1, 1) if unit_stats else (baseline["AT_base"], baseline["HP_base"]))
                self.assertEqual([s["skill_id"] for s in actual["skills"] if s],
                                 [s["skill_id"] for s in baseline["skills"] if s])
                self.assertTrue({s["instance"] for s in actual["skills"] if s}.isdisjoint(
                    {s["instance"] for s in original["skills"] if s}))
                transient = next(e for e in b.life_events[start:] if e["kind"] == "conjure_input")
                self.assertEqual(transient["constructor_bool_w3"], int(unit_stats))
                self.assertEqual((transient["input_card14"]["uid"], transient["input_card14"]["exp"],
                                  transient["input_card14"]["evolve"], transient["input_card14"]["rune"]), (0, 0, 0, 0))
                self.assertEqual(raw_state(b, target), changed)
                self.assertEqual(bytes(b.oracle.uc.mem_read(source, 64)), source_bytes)
                b._call(0xA0AC08, down, clone)
                dead = raw_state(b, clone)
                self.assertEqual(dead["state"], 4)
                after_zones = zones(b, down)
                self.assertNotIn(actual["instance"], after_zones["grave"])
                self.assertIn(actual["instance"], after_zones["conjure_dying"])
                b._call(0xA0ADA4, down, clone)
                self.assertEqual(raw_state(b, clone), dead)
                self.save(f"{profile}-copy{skill}", {"status": "passed", "skill_id": skill,
                    "source_card14": b.player_card_snapshot(source), "enemy_baseline": original,
                    "enemy_modified": changed, "fresh_native_template_baseline": baseline,
                    "new_instance": actual, "makeInfo_native_card14": transient,
                    "original_dieCard_on_conjure": dead, "after_zones": after_zones,
                    "events": deepcopy(b.life_events)})

    def test_fully_automatic_death_rebirth_same_instance_to_native_end_and_checkpoint(self):
        for profile, b, cp in self.sessions:
            b.restore(cp)
            source = b.create_player_card(FIXTURE["automatic_card"], input_source=SOURCE)
            spec = FIXTURE["automatic_enemy"]
            enemy = b.create_card(spec["id"], spec["level"], spec["stars"])
            self.initialize(b, [source], [enemy])
            player = b.oracle.read64(b.logic)
            victim = b._pointer_deque(player + 8)[0]
            original = raw_state(b, victim)
            source_bytes = bytes(b.oracle.uc.mem_read(source, 64))
            point = b.checkpoint()
            def run():
                b.life_stage = "fully_autonomous_no_preparation_api"
                snapshots = []
                for step in range(2500):
                    b.life_step = step
                    snap = b.battle_snapshot()
                    snapshots.append({"native": snap, "source_instance": raw_state(b, victim), "zones": zones(b, player)})
                    if snap["battle_end"]:
                        return {"status": "native_battle_end", "microsteps": step, "snapshots": snapshots,
                            "events": deepcopy(b.life_events), "effect_entries": dict(b.effect_entries),
                            "skill_emissions": deepcopy(b.skill_emissions), "damage_entries": deepcopy(b.damage_entries)}
                    b.step()
                self.fail("Explicit2500 microstep budget exceeded")
            first = run()
            self.save(profile + "-automatic-captured", {"status": "captured_before_test_verdict", "result": first})
            b.restore(point)
            self.assertEqual(first, run())
            alias = original["instance"]
            events = [e for e in first["events"] if e.get("card", {}).get("instance") == alias]
            self.assertTrue(any(e["kind"] == "on_died" for e in events))
            self.assertTrue(any(e["kind"] == "rebirth202_exec" and e["skill_id"] == 1093 for e in events))
            helpers = [e for e in events if e["kind"] == "revive_card"]
            self.assertTrue(helpers)
            self.assertTrue(all(e["caller_va"] == "0x9f9c34" and e["card"]["state"] == 3 for e in helpers))
            states = [r["source_instance"]["state"] for r in first["snapshots"]]
            self.assertIn(3, states)
            self.assertTrue(any(states[i] == 3 and states[i + 1] == 1 for i in range(len(states) - 1)))
            for row in first["snapshots"]:
                current = row["source_instance"]
                for key in ("instance", "card_id", "level", "stars", "inscription", "rune", "skin", "exp", "evolve", "skills"):
                    self.assertEqual(current[key], original[key], key)
            self.assertEqual(bytes(b.oracle.uc.mem_read(source, 64)), source_bytes)
            self.save(profile + "-automatic-accepted", {"status": "passed", "checkpoint_replay_equal": True,
                "source_card14": b.player_card_snapshot(source), "birth_instance": original,
                "actual_rebirth_helper_count": len(helpers), "result": first, "receipt": b.receipt()})


if __name__ == "__main__":
    unittest.main()
