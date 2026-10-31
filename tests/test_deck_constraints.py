from copy import deepcopy
import importlib.util
import os
from pathlib import Path
import unittest

from sanguo.deck_constraints import DeckConstraintError, DeckConstraints, NativeDeckCost
from sanguo.game_catalog import GameCatalog, DEFAULT_MANIFEST, RUNTIME_MANIFEST


def cost(card=4, ins=0, rune=0):
    return {"card_id": card, "inscription_skill_id": ins, "rune_skill_id": rune}


def entry(label, card=4, ins=0, rune=0):
    return {**cost(card, ins, rune), "instance_id": label}


def limits(maximum=100, slots=8):
    return {"kind": "explicit_client_player_limits", "max_cost": maximum,
            "card_slots": slots, "input_source": "synthetic client-field snapshot"}


class DeckConstraintTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = DeckConstraints(GameCatalog(DEFAULT_MANIFEST))
        cls.cache = DeckConstraints(GameCatalog(RUNTIME_MANIFEST))

    def test_equipment_fees_and_507_reduction_have_separate_sources(self):
        model = self.cache
        self.assertEqual(model.card_cost(cost())["cost"], 17)
        self.assertEqual(model.card_cost(cost(rune=6762))["cost"], 11)
        rare9 = next(int(k) for k, v in model.catalog.inscriptions.items() if v["attributes"]["rare"] == "9")
        result = model.card_cost(cost(ins=rare9, rune=6762))
        self.assertEqual((result["inscription_add"], result["rune_rarity_add"], result["rune_507_reduction"], result["cost"]), (0, 0, 6, 11))
        self.assertEqual(model.card_cost(cost(rune=6800))["cost"], 18)

    def test_unconsumed_xml_L9_is_not_copied_into_the_native_BSS_slot(self):
        self.assertEqual(self.cache.ins_xml_cost, [0, 0, 1, 1, 2, 2, 3, 3, 4])
        self.assertEqual(self.cache.ins_cost, [0, 0, 1, 1, 2, 2, 3, 3, 0])
        self.assertEqual(self.base.ins_cost[-1], 0)
        rare9 = next(int(k) for k, v in self.cache.catalog.inscriptions.items() if v["attributes"]["rare"] == "9")
        self.assertEqual(self.cache.card_cost(cost(ins=rare9))["cost"], 17)

    def test_native_cost_is_not_clamped_and_does_not_use_card_level(self):
        model = self.base
        lowest = min(model.catalog.cards, key=lambda k: int(model.catalog.cards[k]["attributes"]["cost"]))
        result = model.card_cost(cost(card=int(lowest), rune=6762))
        self.assertEqual(result["cost"], int(model.catalog.cards[lowest]["attributes"]["cost"]) - 6)
        self.assertLess(result["cost"], 0)
        with self.assertRaises(DeckConstraintError):
            model.card_cost({**cost(), "level": 70})

    def test_foreign_slot_unknown_and_boolean_inputs_are_rejected(self):
        for value in (cost(ins=6700), cost(rune=2000), cost(card=999999), cost(card=True),
                      cost(rune=True), {"card_id": 4, "rune_skill_id": 0}, cost(rune=6800)):
            with self.subTest(value=value), self.assertRaises(DeckConstraintError):
                self.base.card_cost(value)

    def test_no_default_cost_or_deck_capacity_and_context_is_explicit(self):
        result = self.cache.assess([entry("a"), entry("b")])
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["player_legal"])
        for check in result["checks"]:
            if check["constraint"] != "distinct_instances":
                self.assertIsNone(check["passed"])
        with self.assertRaises(DeckConstraintError):
            self.cache.assess([entry("a")], client_limits=limits())

    def test_standard_ui_duplicates_are_template_ids_not_names_or_instance_ids(self):
        result = self.cache.assess([entry("a"), entry("b")], deck_context="standard_player_deck_ui")
        self.assertIn("standard_player_ui_distinct_card_ids", result["violations"])
        self.assertNotIn("distinct_instances", result["violations"])
        result = self.cache.assess([entry("a", card=1), entry("a", card=2)])
        self.assertIn("distinct_instances", result["violations"])

    def test_source_typed_limits_keep_exact_budget_and_ui_slots(self):
        cards = [entry("a", 1), entry("b", 2)]
        result = self.cache.assess(cards, client_limits=limits(37, 1), deck_context="standard_player_deck_ui")
        self.assertEqual(result["total_cost"], 38)
        self.assertIn("client_max_cost", result["violations"])
        self.assertIn("client_ui_card_slots", result["violations"])
        result = self.cache.assess(cards, client_limits=limits(38, 99), deck_context="standard_player_deck_ui")
        self.assertEqual(result["client_limits"]["effective_ui_slots"], 8)
        self.assertNotIn("client_max_cost", result["violations"])
        self.assertIsNone(result["player_legal"])
        for bad in ({**limits(), "max_cost": True}, {**limits(), "kind": "guessed_level_cap"}):
            with self.assertRaises(DeckConstraintError):
                self.cache.assess(cards, client_limits=bad, deck_context="standard_player_deck_ui")

    def test_boss_bans_come_from_selected_boss_not_cardpool(self):
        boss = {"resource": "SpecialBossLevelInfo", "boss_info_id": 1002}
        rules = self.cache.boss_restrictions(boss)
        self.assertEqual(rules["forbidden_card_ids"], [36, 65, 72])
        self.assertEqual(rules["forbidden_countries"], [])
        self.assertIn("selected_boss_forbidden_cards", self.cache.assess([entry("a", 36)], boss=boss)["violations"])
        # Card1's country0 does not match the bonus SpecialForce1; that is not a ban.
        self.assertNotIn("selected_boss_forbidden_countries", self.cache.assess([entry("a", 1)], boss=boss)["violations"])
        self.assertIn("selected_boss_nonempty", self.cache.assess([], boss=boss)["violations"])
        self.assertNotIn("selected_boss_forbidden_cards", self.cache.assess([entry("a", 141)], boss={**boss, "boss_info_id": 1005})["violations"])
        for bad in ({"resource": [], "boss_info_id": 1002}, {**boss, "boss_info_id": True},
                    {**boss, "boss_info_id": 999999}):
            with self.assertRaises(DeckConstraintError):
                self.cache.boss_restrictions(bad)

    def test_effective_country_uses_rune_503_and_mutates_no_inputs(self):
        value = cost(card=4, rune=6803)
        before = deepcopy(value)
        self.assertEqual(self.cache.effective_country(value), 1)
        self.assertEqual(self.cache.effective_country(cost(card=4, rune=6701)), 0)
        self.assertEqual(value, before)

    def test_selector_clamps_negative_remaining_deck_before_budget(self):
        # Card661 is an explicit arithmetic fixture, not an owned/player claim.
        current = [entry("a", 661, rune=6762)]
        caps = limits(18, 8)
        whole = self.base.assess(current + [entry("b", 1)], client_limits=caps,
                                 deck_context="standard_player_deck_ui")
        self.assertNotIn("client_max_cost", whole["violations"])
        selected = self.base.selection_check(current, entry("b", 1), client_limits=caps)
        self.assertEqual(selected["remaining_cost"], 18)
        self.assertFalse(selected["cost_check_passed"])
        selected = self.base.selection_check([entry("a", 1)], entry("a", 2),
                                             client_limits=limits(18, 1), replacement_index=0)
        self.assertTrue(selected["cost_check_passed"])
        self.assertEqual(selected["status"], "partial")

    def test_legacy_fixture_cases_keep_the_explicit_rare9_superseded_difference(self):
        import json
        from sanguo.deck_constraints import EVIDENCE
        receipt = json.loads(Path(EVIDENCE).read_text(encoding="utf-8"))
        for snapshot, model in zip(receipt["snapshots"], (self.base, self.cache)):
            for case in snapshot["native_probe"]["cases"]:
                ins = case["input"]["inscription_skill_id"]
                rare9 = ins and model.catalog.inscriptions[str(ins)]["attributes"]["rare"] == "9"
                # The old original-getter run used an explicitly supplied
                # nine-value ABI fixture. Preserve that conditional result;
                # it is not the original loader's effective slot9 setting.
                legacy_supplied_delta = model.ins_xml_cost[8] if rare9 else 0
                self.assertEqual(model.card_cost(case["input"])["cost"], case["native_cost"] - legacy_supplied_delta)
                self.assertEqual(model.effective_country(case["input"]), case["native_country"])

    def test_corrected_native_recheck_matches_all_thirty_current_cases(self):
        import json
        from hashlib import sha256
        raw = Path("evidence/native-deck-cost-recheck-0433-20261031.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), "48b635b47719cdec972d2de64db2290f3fbb9adee037c2915faf7b31cfe2e1d0")
        receipt = json.loads(raw)
        self.assertEqual(receipt["original_inputs_rechecked"], 29)
        self.assertEqual(receipt["total_native_cases"], 30)
        self.assertEqual(len(receipt["differences_from_old_fixture"]), 1)
        for snapshot, model in zip(receipt["snapshots"], (self.base, self.cache)):
            self.assertEqual(snapshot["readiness"]["effective_cost_arrays"]["InscriptionCost"][-1], 0)
            for case in snapshot["cases"]:
                self.assertEqual(model.card_cost(case["input"])["cost"], case["native_cost"])
                self.assertEqual(model.effective_country(case["input"]), case["native_country"])


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"), "optional frozen native library/dependencies required")
class NativeDeckCostTest(unittest.TestCase):
    def test_original_cost_getters_match_both_configuration_profiles(self):
        for manifest in (DEFAULT_MANIFEST, RUNTIME_MANIFEST):
            model = DeckConstraints(GameCatalog(manifest))
            backend = NativeDeckCost(os.environ["SANGUO_NATIVE_LIBRARY"], Path.cwd(), manifest=manifest)
            readiness = backend.load_cost_config()
            self.assertTrue(readiness["passed"])
            self.assertEqual(readiness["effective_cost_arrays"]["InscriptionCost"][-1], 0)
            self.assertEqual(readiness["slot9_before_constructor"], 0)
            self.assertEqual(readiness["slot9_after_constructor"], 0)
            specs = [cost(), cost(ins=2000), cost(rune=6711), cost(rune=6762)]
            if manifest == RUNTIME_MANIFEST:
                specs.extend([cost(rune=6800), cost(rune=6803)])
                rare9 = next(int(k) for k, v in model.catalog.inscriptions.items() if v["attributes"]["rare"] == "9")
                specs.append(cost(ins=rare9))
            for value in specs:
                actual = backend.query_cost(value)
                self.assertEqual(model.card_cost(value)["cost"], actual["native_cost"])
                self.assertEqual(model.effective_country(value), actual["native_country"])
            before = len(backend.oracle.calls)
            with self.assertRaises(DeckConstraintError):
                backend.query_cost(cost(rune=2000))
            self.assertEqual(len(backend.oracle.calls), before)


if __name__ == "__main__":
    unittest.main()
