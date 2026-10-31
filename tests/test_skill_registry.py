from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from sanguo.battle_model import Battle, simulate
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.model_ir import validate_skill
from sanguo.scenario_compiler import ScenarioCompiler, compile_scenario
from sanguo.skill_registry import SkillRegistry


class SkillRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog()
        cls.registry = SkillRegistry(cls.catalog)

    def bind(self, identifier, **context):
        return self.registry.bind(identifier, **context)

    def test_every_row_has_an_explicit_status_and_only_complete_cases_have_runnable_ir(self):
        statuses = {"supported": 0, "partial": 0, "unsupported": 0}
        for identifier in self.catalog.skills:
            bound = self.bind(identifier)
            statuses[bound["status"]] += 1
            self.assertEqual(bound["skill_id"], identifier)
            self.assertEqual(bound["raw_parameters"], self.catalog.skill(identifier)["params"])
            if bound["status"] == "supported":
                self.assertTrue(bound["executable_skills"])
                for skill in bound["executable_skills"]:
                    validate_skill(skill)
            else:
                self.assertFalse(bound["executable_skills"])
                self.assertTrue(bound["reasons"])
        self.assertEqual(sum(statuses.values()), 4261)
        self.assertGreaterEqual(statuses["supported"], 900)
        self.assertGreater(statuses["unsupported"], 0)

    def test_parameter_shape_and_submode_guards_block_new_unparsed_values(self):
        source = self.catalog.skill("145")
        source["params"]["param7"] = "123"
        bound = self.bind(source)
        self.assertEqual(bound["status"], "partial")
        self.assertEqual(bound["reasons"][0]["code"], "unparsed_parameter_shape")
        self.assertFalse(bound["executable_skills"])
        source = self.catalog.skill("145")
        source["params"]["param3"] = "17"
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "self_heal_basis_unimplemented")
        source["params"]["param3"] = ""
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "noninteger_parameter")

    def test_native_conditions_are_executed_and_true_condition_star_remains_blocked(self):
        yitian = self.bind("10")
        self.assertEqual(yitian["status"], "supported")
        self.assertEqual(yitian["executable_skills"][0]["condition"]["native_requirements"], [{"kind": "d", "value": 3}])
        source = self.catalog.skill("145")
        source["attributes"]["ConditionStar"] = "1"
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "condition_star_multiplier_uncompiled")
        source["attributes"].update(ConditionStar="", Condition="not-a-native-condition")
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "condition_parse_unsupported")

    def test_fake_death_hidden_text_does_not_turn_into_noop(self):
        bound = self.bind("1660")
        self.assertEqual(bound["status"], "supported")
        self.assertEqual(bound["executable_skills"][0]["effect"]["heal"], 200)
        self.assertEqual(bound["executable_skills"][0]["effect"]["op"], "prevent_death")
        self.assertTrue(bound["required_assumptions"])
        self.assertEqual(self.catalog.skill("1660")["attributes"]["Description"], "")

    def test_haste_modes_and_percent_damage_preserve_the_actual_control_parameter(self):
        haste = self.bind("2201")["executable_skills"][0]
        self.assertEqual(haste["trigger"], "entry")
        self.assertEqual(haste["effect"], {"op": "hasten", "target": "slowest_hand_ally", "amount": 3})
        fast = self.bind("738")["executable_skills"][0]
        self.assertEqual(fast["effect"]["target"], "fastest_hand_ally")
        pojun = self.bind("332")["executable_skills"][0]
        self.assertEqual(pojun["cooldown"], 1)
        self.assertEqual(pojun["effect"]["amount"]["stat"], "target.max_hp")
        self.assertEqual(Fraction(pojun["effect"]["percent_coefficient"]) * 7000, 1400)
        qixing = self.bind("145")["executable_skills"][0]
        self.assertEqual(Fraction(qixing["chance"]), Fraction(1, 2))
        self.assertEqual(qixing["effect"]["amount"]["stat"], "source.max_hp")

    def test_native_modifiers_do_not_use_known_approximate_aliases(self):
        critical = self.bind("146")["executable_skills"][0]["effect"]
        self.assertIn("critical_bonus_one_turn", critical)
        self.assertNotIn("attack_chance_multiplier", critical)
        reduction = self.bind("6034")["executable_skills"][0]["effect"]
        self.assertEqual(reduction["magic_reduction"], 9999999)
        self.assertNotIn("magic_immune", reduction)
        extra = self.bind("56")["executable_skills"][0]["effect"]
        self.assertTrue(extra["extra_attack_requires_opposite"])
        haoqi = self.bind("3221")["executable_skills"][0]
        self.assertEqual(haoqi["trigger"], "modifier")
        self.assertIn("devour", haoqi["effect"]["status_immunities"])

    def test_native_chain_is_linear_and_distinct_from_recursive_multiplier(self):
        effect = self.bind("7032")["executable_skills"][0]["effect"]
        self.assertEqual(effect["chain_mode"], "linear_increment")
        self.assertNotIn("multiplier", effect)
        base = effect["amount"]["add"]
        increments = Fraction(effect["chain_increment"])
        self.assertEqual([base + int(base * index * increments) for index in range(5)], [500, 2000, 3500, 5000, 6500])

    def test_same_faction_aura_needs_owner_context_and_never_defaults_to_all_allies(self):
        self.assertEqual(self.bind("5")["status"], "partial")
        bound = self.bind("5", owner_faction="0")
        self.assertEqual(bound["status"], "supported")
        self.assertEqual(bound["executable_skills"][0]["effect"]["faction"], "0")
        self.assertEqual(bound["executable_skills"][0]["effect"]["hp"], 1400)

    def test_percent_hp_aura_truncates_before_multiplying_and_keeps_optional_cap(self):
        row = next(self.catalog.skill(i) for i in self.catalog.skills
                   if self.catalog.skill(i)["prototype"] == "301"
                   and self.catalog.skill(i)["params"].get("param2") == "1")
        bound = self.bind(row, owner_faction="0")
        self.assertEqual(bound["status"], "supported")
        effect = bound["executable_skills"][0]["effect"]
        fixture = {"domain": "hypothesis", "cards": {"x": {"name": "x", "attack": 100, "hp": 1149, "wait": 0, "skills": []}},
                   "sides": {side: {"wall_hp": 10000, "deck": ["x"]} for side in ("player", "enemy")}}
        battle = Battle(fixture, 0, False)
        unit = battle.units["U00001"]
        expected = int(row["params"]["param1"]) * (unit.base_hp // 100)
        if "param4" in row["params"]:
            expected = min(expected, int(row["params"]["param4"]))
        self.assertEqual(battle.amount(effect["hp"], unit, unit), expected)

    def test_known_legacy_damage_case_does_not_claim_the_whole_prototype(self):
        self.assertEqual(self.bind("135")["status"], "supported")
        self.assertTrue(self.bind("135")["required_assumptions"])
        others = [i for i in self.catalog.skills if self.catalog.skill(i)["prototype"] == "2" and i != "135"]
        self.assertTrue(all(self.bind(i)["status"] == "partial" for i in others))
        self.assertEqual(self.bind("2872")["executable_skills"][0]["effect"]["target"], "lowest_hp_enemy")
        self.assertEqual(self.bind("465")["status"], "partial")  # Five-hit combo is not one combined strike.

    def test_explicit_conjure_pools_preserve_native_membership_and_copy_id_exclusion(self):
        bound = self.bind("8020")
        self.assertEqual(bound["status"], "supported")
        self.assertEqual([d["card_id"] for d in bound["dependencies"]], ["4", "58", "107", "220"])
        self.assertFalse(bound["executable_skills"][0]["copyable"])
        self.assertEqual(bound["executable_skills"][0]["effect"]["count"], 1)

    def test_summon_dependency_uses_source_level_and_explicit_native_capacity(self):
        bound = self.bind("2784")
        self.assertEqual(bound["status"], "supported")
        dependency = bound["dependencies"][0]
        self.assertEqual(dependency["card_id"], "10")
        self.assertEqual(dependency["level"], "source.level")
        self.assertEqual(dependency["p4_unused_in_native_exec"], 70)
        effect = bound["executable_skills"][0]["effect"]
        self.assertEqual(effect["count"], 1)
        self.assertEqual(effect["max_matching_per_source"], 4)
        self.assertEqual(effect["cards"], [dependency["placeholder"]])
        source = self.catalog.skill("2784")
        source["params"]["param6"] = "1"
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "summon_blessing_inheritance_uncompiled")

    def test_wrapper_keeps_child_conditions_and_blocks_unsupported_child_semantics(self):
        wrapper = self.bind("2836")
        self.assertEqual(wrapper["status"], "supported")
        skill = wrapper["executable_skills"][0]
        self.assertEqual(skill["trigger"], "on_hit")
        self.assertEqual(skill["condition"], {"damage_kind": "physical"})
        self.assertEqual(skill["effect"]["effects"][0]["op"], "heal")
        self.assertEqual(self.bind("2815")["status"], "partial")  # child2820/Proto85 is still uncompiled.
        source = self.catalog.skill("2836")
        source["params"]["param2"] = "1660"
        self.assertEqual(self.bind(source)["reasons"][0]["code"], "wrapper_nonactive_child_uncompiled")

    def test_factory_null_is_unsupported_instead_of_an_empty_effect(self):
        ids = [i for i in self.catalog.skills if self.catalog.skill(i)["prototype"] == "499"]
        self.assertEqual(len(ids), 2)
        for identifier in ids:
            bound = self.bind(identifier)
            self.assertEqual(bound["status"], "unsupported")
            self.assertEqual(bound["reasons"][0]["code"], "native_factory_null")
            self.assertFalse(bound["executable_skills"])

    def test_coverage_is_rebuildable_and_every_skill_id_is_accounted_for_once(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "coverage.json"
            report = self.registry.write_coverage(path)
            ids = [identifier for rows in report["skill_ids_by_status"].values() for identifier in rows]
            self.assertEqual(len(ids), 4261)
            self.assertEqual(set(ids), set(self.catalog.skills))
            self.assertEqual(len(set(ids)), len(ids))
            self.assertEqual(json.loads(path.read_bytes()), report)
            self.assertFalse(report["policy"]["full_game_executable"])
            self.assertFalse(path.read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_complete_supported_configuration_vectors_really_run_in_battle(self):
        compiled = compile_scenario(player=[{"card_id": "4", "level": 70, "star": 1}],
            enemy=[{"card_id": "38", "level": 70, "star": 1}], player_wall_hp=10000,
            enemy_wall_hp=10000, rules={"round_limit": 10}, catalog=self.catalog)
        self.assertEqual(compiled["status"], "supported")
        result = simulate(compiled["scenario"], seed=0, trace=False)
        self.assertEqual(result["status"], "completed")
        for card in compiled["scenario"]["cards"].values():
            self.assertEqual(len(card["skills"]), len(card["configuration_input_skill_ids"]))
            self.assertIn("gender", card["native_identity"])

    def test_one_unsupported_component_blocks_the_entire_scenario_including_dependencies(self):
        compiled = compile_scenario(player=[{"card_id": "182", "level": 70, "star": 5}],
            enemy=[{"card_id": "4", "level": 70, "star": 1}], player_wall_hp=10000,
            enemy_wall_hp=10000, catalog=self.catalog)
        self.assertEqual(compiled["status"], "blocked")
        self.assertIsNone(compiled["scenario"])
        self.assertTrue(compiled["blockers"])
        # A known summon is not allowed to bypass a blocked child vector.
        catalog = GameCatalog()
        catalog.skills["135"]["attributes"]["Prototype"] = "9999"
        compiled = compile_scenario(player=[{"card_id": "4", "level": 90, "star": 1,
            "extra_skill_ids": ["2784"]}], enemy=[{"card_id": "38", "level": 70, "star": 1}],
            player_wall_hp=10000, enemy_wall_hp=10000, catalog=catalog)
        self.assertEqual(compiled["status"], "blocked")
        self.assertIsNone(compiled["scenario"])
        self.assertTrue(any(b.get("skill_id") == "135" for b in compiled["blockers"]))

    def test_unknown_inputs_and_ambiguous_stacking_do_not_silently_execute(self):
        compiler = ScenarioCompiler(self.catalog, self.registry)
        compiled = compiler.compile(player=[{"card_id": "4", "level": 70, "star": 1,
            "extra_skill_ids": ["51"]}], enemy=[{"card_id": "38", "level": 70, "star": 1}],
            player_wall_hp=10000, enemy_wall_hp=10000)
        self.assertEqual(compiled["status"], "blocked")
        self.assertTrue(any(b["code"] == "modifier_stacking_uncompiled" for b in compiled["blockers"]))
        compiler = ScenarioCompiler(self.catalog, self.registry)
        compiled = compiler.compile(player=[{"card_id": "4", "level": 70, "star": 1, "ignored_field": True}],
            enemy=[{"card_id": "38", "level": 70, "star": 1}], player_wall_hp=10000, enemy_wall_hp=10000)
        self.assertEqual(compiled["status"], "blocked")
        self.assertTrue(any(b["code"] == "unparsed_card_specification" for b in compiled["blockers"]))

    def test_runtime_overlay_coverage_keeps_shadowed_record_and_does_not_compile_new_unknown_families(self):
        runtime = GameCatalog(RUNTIME_MANIFEST)
        registry = SkillRegistry(runtime)
        coverage = registry.coverage()
        self.assertEqual(coverage["total_skill_records"], 4333)
        self.assertEqual(coverage["distinct_skill_ids"], 4332)
        self.assertEqual(sum(coverage["status_counts"].values()), 4333)
        self.assertEqual(sum(coverage["distinct_skill_status_counts"].values()), 4332)
        self.assertEqual(len(coverage["shadowed_raw_records"]), 1)
        self.assertEqual(coverage["shadowed_raw_records"][0]["prototype"], "66")
        selected = registry.bind("900")
        self.assertEqual(selected["prototype"], "58")
        self.assertEqual(selected["status"], "unsupported")
        self.assertEqual(selected["duplicate_definition_resolution"]["selected_source_order"], 1)
        for identifier, row in runtime.skills.items():
            if row["attributes"].get("Prototype") in {"18", "66"}:
                self.assertNotEqual(registry.bind(identifier)["status"], "supported")
        unresolved = SkillRegistry(GameCatalog(RUNTIME_MANIFEST, duplicate_resolution_evidence=None)).bind("900")
        self.assertEqual(unresolved["reasons"][0]["code"], "ambiguous_skill_definition")


if __name__ == "__main__":
    unittest.main()
