import unittest
from copy import deepcopy

from sanguo.battle_model import Battle, ModelError, simulate
from sanguo.model_ir import IRValidationError, validate_effect, validate_number


def scenario(effect=None):
    cards = {name: {"name": name, "attack": 10, "hp": 1000, "wait": 0, "skills": []}
             for name in ("a", "b")}
    if effect:
        cards["a"]["skills"] = [{"id": "test", "trigger": "active", "effect": effect}]
    return {"domain": "hypothesis", "cards": cards, "rules": {"round_limit": 2},
            "sides": {side: {"wall_hp": 10000, "deck": [name]}
                      for side, name in (("player", "a"), ("enemy", "b"))}}


class StrictIRTests(unittest.TestCase):
    def test_unfamiliar_condition_cannot_become_true(self):
        s = scenario({"op": "heal", "amount": 100})
        s["cards"]["a"]["skills"][0]["condition"] = {"female_teammate": 1}
        with self.assertRaisesRegex(ModelError, "Unsupported.*condition"):
            simulate(s)

    def test_unfamiliar_numeric_objects_never_become_zero(self):
        for value in ({}, {"power": 100}, {"stat": "source.hp", "args": [99]}, {"stat": "source.armor"}):
            with self.subTest(value=value), self.assertRaises(IRValidationError):
                validate_number(value)

    def test_last_value_must_exist_at_execution_point(self):
        result = simulate(scenario({"op": "heal", "amount": {"stat": "last.hp_spent"}}))
        self.assertEqual(result["status"], "failed")
        self.assertIn("Unavailable stat", result["reason"])

    def test_dynamic_effect_uses_the_same_validation_gate(self):
        battle = Battle(scenario(), 0, True)
        with self.assertRaisesRegex(ModelError, "Unsupported executable status"):
            battle.effect(battle.decks["player"][0], {"op": "status", "kind": "arbitrary-marker"})

    def test_unreachable_bad_effect_still_blocks_preflight(self):
        with self.assertRaises(ModelError):
            simulate(scenario({"op": "sequence", "chance": 0, "effects": [
                {"op": "damage", "amount": 1, "silently_ignored_mode": True}]}))

    def test_unused_modifier_cannot_claim_implementation(self):
        with self.assertRaises(ModelError):
            simulate(scenario({"op": "modifier", "unhandled_status_immunity": True}))

    def test_unknown_rules_and_triggers_are_rejected(self):
        s = scenario()
        s["rules"]["invented_sort"] = "enabled"
        with self.assertRaises(ModelError):
            simulate(s)
        s = scenario({"op": "heal", "amount": 1})
        s["cards"]["a"]["skills"][0]["trigger"] = "never_dispatched"
        with self.assertRaises(ModelError):
            simulate(s)

    def test_strategy_and_semantic_resolution_cannot_bypass_gate(self):
        s = scenario()
        s["sides"]["player"]["strategy"] = {"effect": {"op": "unknown"}}
        with self.assertRaises(ModelError):
            simulate(s)
        s = scenario()
        s["semantic_resolutions"] = {"status.haoqi": {"mode": "implemented", "effect": {"op": "unknown"}}}
        with self.assertRaises(ModelError):
            simulate(s)

    def test_native_condition_requires_resolved_card_identity(self):
        s = scenario({"op": "stat_gain", "attack": 20})
        s["cards"]["a"]["skills"][0]["condition"] = {"native_requirements": "d1"}
        missing = simulate(s)
        self.assertEqual(missing["status"], "failed")
        s["cards"]["a"]["native_identity"] = {"card_id": 10, "faction": 0, "gender": 0, "rarity": 4, "stars": 5}
        ready = simulate(s)
        self.assertEqual(ready["status"], "completed")
        self.assertEqual(ready["states"][-1]["player"]["board"][0]["attack"], 50)


class ExpandedMechanismTests(unittest.TestCase):
    def test_native_percent_aura_has_intermediate_integer_truncation(self):
        s = scenario()
        s["cards"]["a"]["hp"] = 10570
        s["cards"]["a"]["skills"] = [{"id": "aura", "trigger": "aura", "effect": {"op": "aura", "target": "self", "hp": {
            "op": "multiply", "args": [13, {"op": "truncate", "args": [{"stat": "target.base_hp", "multiply": "0.01"}]}]}}}]
        r = simulate(s)
        self.assertEqual(r["states"][-1]["player"]["board"][0]["max_hp"], 10570 + 1365)

    def test_explicit_float_and_signed_integer_casts(self):
        battle = Battle(scenario(), 0, True)
        self.assertEqual(battle.amount({"op": "float32", "args": [1000001000]}), 1000001024)
        self.assertEqual(battle.amount({"op": "int32", "args": [2147483648]}), -2147483648)
        self.assertEqual(battle.amount({"op": "truncate", "args": ["-3.9"]}), -3)

    def test_copying_an_active_skill_preserves_its_own_chance(self):
        s = scenario()
        s["cards"]["b"]["skills"] = [{"id": "never", "trigger": "active", "chance": 0,
            "effect": {"op": "heal", "amount": 900}}]
        battle = Battle(s, 0, True)
        source, target = battle.decks["player"][0], battle.decks["enemy"][0]
        battle._enter(source)
        battle._enter(target)
        source.hp = 100
        battle.effect(source, {"op": "copy_skill", "target": "opposite"})
        self.assertEqual(source.hp, 100)
        self.assertEqual(len(source.skills), 0)

    def test_critical_bonus_accumulates_across_extra_attacks_then_clears(self):
        s = scenario()
        s["cards"]["a"]["skills"] = [
            {"id": "critical", "trigger": "modifier", "effect": {"op": "modifier", "critical_bonus_one_turn": {"chance": 1, "ratio": 1}}},
            {"id": "extra", "trigger": "modifier", "effect": {"op": "extra_attack", "count": 1, "require_opposite": True}},
        ]
        s["rules"]["round_limit"] = 1
        s["rules"]["first_side"] = "enemy"
        r = simulate(s)
        hits = [e["details"]["amount"] for e in r["events"] if e["type"] == "damage" and e["side"] == "player"]
        self.assertEqual(hits, [20, 40])
        self.assertEqual(r["states"][-1]["player"]["board"][0]["attack"], 10)

    def test_native_extra_attack_gate_prevents_wall_double_attack(self):
        s = scenario()
        s["cards"]["b"]["wait"] = 20
        s["rules"]["round_limit"] = 1
        s["cards"]["a"]["skills"] = [{"id": "extra", "trigger": "modifier", "effect": {
            "op": "modifier", "extra_attack_chance": 1, "extra_attack_requires_opposite": True}}]
        r = simulate(s)
        self.assertEqual(r["metrics"]["sides"]["player"]["wall_damage"], 10)

    def test_source_scoped_summon_limit_survives_repeated_casts(self):
        s = scenario({"op": "summon", "card": "m", "count": 2, "max_matching_per_source": 1})
        s["cards"]["m"] = {"name": "m", "attack": 0, "hp": 1000, "wait": 0, "skills": []}
        s["cards"]["b"]["attack"] = 0
        r = simulate(s)
        self.assertEqual(sum(e["type"] == "summon" for e in r["events"]), 1)
        self.assertTrue(any(e["type"] == "summon_limit" for e in r["events"]))

    def test_cap_probability_is_not_made_certain_by_aggregation(self):
        s = scenario()
        s["cards"]["a"]["skills"] = [{"id": "cap", "trigger": "modifier", "effect": {
            "op": "modifier", "physical_cap": 1, "physical_cap_chance": 0}}]
        r = simulate(s)
        hits = [e["details"]["amount"] for e in r["events"] if e["type"] == "damage" and e["side"] == "enemy"]
        self.assertEqual(hits, [10, 10])


if __name__ == "__main__":
    unittest.main()
