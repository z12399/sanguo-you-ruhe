from copy import deepcopy
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from sanguo.native_conditions import (
    NativeConditionError, evaluate, parse_condition, parse_condition_star,
)


def card(identifier, *, card_id=10, faction=0, gender=0, rarity=3, stars=3, **extra):
    return {"id": identifier, "card_id": card_id, "faction": faction,
            "gender": gender, "rarity": rarity, "stars": stars, **extra}


class NativeConditionParserTests(unittest.TestCase):
    def test_parser_keeps_clause_order_and_duplicates(self):
        self.assertEqual(parse_condition(" a53, b2,a53 "), [
            {"kind": "a", "value": 53}, {"kind": "b", "value": 2},
            {"kind": "a", "value": 53}])
        self.assertEqual(parse_condition(" \t"), [])

    def test_invalid_tokens_are_rejected_instead_of_discarded(self):
        for raw in [None, 1, "a0", "b-1", "A1", "g1", "a1,", "a01", "a１", "b1 extra", "a1,,b1"]:
            with self.subTest(raw=raw), self.assertRaises(NativeConditionError):
                parse_condition(raw)

    def test_parser_accepts_all_frozen_raw_condition_strings(self):
        path = (Path(__file__).resolve().parents[1] /
                "evidence/client-resources/taptap-0.43.3/assets/config/CardSkill.xml")
        root = ET.parse(path).getroot()
        nonempty = 0
        for skill in root:
            raw = skill.get("Condition", "")
            parsed = parse_condition(raw)
            nonempty += bool(raw.strip())
            self.assertEqual(bool(parsed), bool(raw.strip()), skill.get("ID"))
        self.assertEqual(nonempty, 380)

    def test_condition_star_flag_matches_first_character_boolean_path(self):
        for raw in ["T", "True", "Y", "yes", "true", "y", "1", "123"]:
            with self.subTest(raw=raw):
                self.assertTrue(parse_condition_star(raw))
        for raw in ["", "0", "2", "false", " 1", " True"]:
            with self.subTest(raw=raw):
                self.assertFalse(parse_condition_star(raw))
        with self.assertRaises(NativeConditionError):
            parse_condition_star(True)


class NativeConditionEvaluationTests(unittest.TestCase):
    def test_all_field_checks_include_source_and_direct_witness_can_repeat(self):
        source = card("source")
        result = evaluate("a10,b1,d1,e1", source, [source])
        self.assertTrue(result["passed"])
        self.assertEqual(result["witnesses"], ["source"])
        self.assertEqual(result["aggregate_stars"], 12)
        self.assertEqual([r["direct_count"] for r in result["trace"]], [1, 1, 1, 1])

    def test_a_and_count_helpers_stop_at_first_sufficient_matching_prefix(self):
        source = card("s", card_id=99)
        field = [source, card("a", stars=1), card("b", stars=2), card("c", stars=4)]
        result = evaluate("a10,b2", source, field)
        self.assertTrue(result["passed"])
        self.assertEqual(result["trace"][0]["direct_matches"], ["a"])
        self.assertEqual(result["trace"][1]["direct_matches"], ["s", "a"])
        self.assertEqual(result["aggregate_stars"], 5)

    def test_gender_and_country_bonds_use_candidate_extra_attributes(self):
        source = card("s", faction=0, gender=0)
        allied = card("ally", faction=1, gender=0, bond_factions=[0], bond_genders=[1])
        result = evaluate("c1,d2", source, [source, allied])
        self.assertTrue(result["passed"])
        self.assertEqual(result["trace"][0]["direct_matches"], ["ally"])
        self.assertEqual(result["trace"][1]["direct_matches"], ["s", "ally"])
        # Extra candidate factions do not change source.currentFaction.
        source["bond_factions"] = [1]
        unrelated = card("other", faction=1)
        self.assertFalse(evaluate("d2", source, [source, unrelated])["passed"])

    def test_rare_three_and_two_are_separate_checks(self):
        source = card("s", rarity=3)
        rare_two = card("r2", rarity=2, gender=1)
        self.assertTrue(evaluate("e1,f1", source, [source, rare_two])["passed"])
        self.assertFalse(evaluate("e2", source, [source, rare_two])["passed"])

    def test_source_wildcard_one_is_a_single_substitute_not_global_shortcut(self):
        source = card("s", arbitrarily=1)
        first = evaluate("a999", source, [source])
        self.assertTrue(first["passed"])
        self.assertEqual(first["native_return_code"], 0)
        self.assertEqual(first["witnesses"], ["s"])
        later = evaluate("a999,b2", source, [source])
        self.assertFalse(later["passed"])
        self.assertEqual(later["reason"], "fallback_reused_witness")

    def test_other_wildcard_one_short_circuits_all_remaining_conditions(self):
        source = card("s")
        wildcard = card("w", card_id=20, stars=5, arbitrarily=1)
        result = evaluate("a999,b100,f100", source, [source, wildcard])
        self.assertTrue(result["passed"])
        self.assertEqual(result["native_return_code"], 1)
        self.assertEqual(result["processed_requirements"], 1)
        self.assertEqual(result["unprocessed_requirements"], 2)
        self.assertEqual(result["aggregate_stars"], 5)
        self.assertEqual(result["witnesses"], [])

    def test_other_wildcard_one_shortcut_precedes_reused_witness_rejection(self):
        source = card("s", stars=3)
        wildcard = card("w", card_id=11, gender=1, stars=4, arbitrarily=1)
        result = evaluate("a11,b100", source, [source, wildcard])
        self.assertTrue(result["passed"])
        self.assertEqual(result["native_return_code"], 1)
        self.assertTrue(result["trace"][1]["fallback_attempts"][0]["already_used"])
        self.assertEqual(result["aggregate_stars"], 11)

    def test_all_country_gender_bonds_are_checked_but_arbitrarily_is_a_single_value(self):
        source = card("s", faction=0)
        bonded = card("b", faction=2, gender=0, bond_factions=[1, 0], bond_genders=[2, 1])
        self.assertTrue(evaluate("c1,d2", source, [source, bonded])["passed"])
        substitute = card("w", arbitrarily=2)
        result = evaluate("a999", source, [source, substitute])
        self.assertTrue(result["passed"])
        self.assertEqual(result["native_return_code"], 0)

    def test_fallback_witness_cannot_be_reused_for_another_failed_clause(self):
        source = card("s")
        wildcard = card("w", arbitrarily=0)
        result = evaluate("a999,a998", source, [source, wildcard])
        self.assertFalse(result["passed"])
        self.assertEqual(result["witnesses"], ["w"])
        self.assertEqual(result["aggregate_stars"], 3)
        self.assertEqual(result["trace"][1]["condition_stars"], 3)
        self.assertEqual(result["trace"][1]["fallback_attempts"][0]["action"], "fail_immediately")

    def test_partial_direct_matches_persist_into_shared_fallback_set(self):
        source = card("s", stars=2)
        wildcard = card("w", gender=1, stars=4, arbitrarily=0)
        result = evaluate("b2", source, [source, wildcard])
        self.assertTrue(result["passed"])
        self.assertEqual(result["trace"][0]["direct_count"], 1)
        self.assertEqual(result["witnesses"], ["s", "w"])
        self.assertEqual(result["aggregate_stars"], 6)

    def test_used_fallback_candidate_fails_immediately_without_skipping_forward(self):
        source = card("s", arbitrarily=0, stars=2)
        later = card("later", gender=1, arbitrarily=0, stars=5)
        result = evaluate("b2", source, [source, later])
        self.assertFalse(result["passed"])
        self.assertEqual(result["reason"], "fallback_reused_witness")
        self.assertEqual(result["trace"][0]["condition_stars"], 4)
        self.assertEqual(len(result["trace"][0]["fallback_attempts"]), 1)
        self.assertEqual(result["aggregate_stars"], 0)

    def test_fallback_threshold_uses_shared_set_not_only_current_clause_matches(self):
        source = card("s", stars=3)
        female = card("f", card_id=11, gender=1, stars=2)
        wildcard = card("w", card_id=12, gender=1, stars=4, arbitrarily=0)
        result = evaluate("a10,a11,b3", source, [source, female, wildcard])
        self.assertTrue(result["passed"])
        self.assertEqual(result["trace"][2]["direct_count"], 1)
        self.assertEqual(result["witnesses"], ["s", "f", "w"])
        self.assertEqual(result["aggregate_stars"], 12)

    def test_native_field_order_can_change_greedy_result(self):
        source = card("s", gender=1)
        used = card("used", card_id=11, gender=0, arbitrarily=0)
        shortcut = card("shortcut", card_id=12, gender=1, arbitrarily=1)
        left = evaluate("a11,b2", source, [source, used, shortcut])
        right = evaluate("a11,b2", source, [source, shortcut, used])
        self.assertFalse(left["passed"])
        self.assertTrue(right["passed"])
        self.assertEqual(right["native_return_code"], 1)

    def test_unknown_stars_remain_unknown_without_changing_logical_match(self):
        source = card("s")
        del source["stars"]
        result = evaluate("b1", source, [source])
        self.assertTrue(result["passed"])
        self.assertIsNone(result["aggregate_stars"])
        self.assertEqual(result["aggregate_unknown_star_ids"], ["s"])

    def test_source_outside_field_is_not_automatically_added(self):
        source = card("s")
        result = evaluate("a10", source, [])
        self.assertFalse(result["passed"])
        self.assertFalse(result["source_present_in_field"])

    def test_inputs_and_requirement_list_are_not_mutated(self):
        source = card("s", bond_genders=[1])
        field = [source]
        requirements = parse_condition("b1,c1")
        before = deepcopy((source, field, requirements))
        self.assertTrue(evaluate(requirements, source, field)["passed"])
        self.assertEqual((source, field, requirements), before)

    def test_bad_requirement_or_required_card_data_is_rejected(self):
        source = card("s")
        for requirements in [[{"kind": "a", "value": True}], [{"kind": [], "value": 1}],
                             [{"kind": "g", "value": 1}], [{"kind": "b", "value": 1, "unknown": True}]]:
            with self.subTest(requirements=requirements), self.assertRaises(NativeConditionError):
                evaluate(requirements, source, [source])
        invalid = deepcopy(source)
        del invalid["gender"]
        with self.assertRaises(NativeConditionError):
            evaluate("b1", source, [invalid])
        with self.assertRaises(NativeConditionError):
            evaluate("b1", source, [source, deepcopy(source)])
        invalid = {**source, "arbitrarily": None}
        with self.assertRaises(NativeConditionError):
            evaluate("a99", source, [invalid])


if __name__ == "__main__":
    unittest.main()
