from copy import deepcopy
import os
from pathlib import Path
import unittest

from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.loadout_model import LoadoutError, LoadoutModel, validate_player_input
from sanguo.native_battle import NativeBattle


def player(**updates):
    result = {"card_id": 4, "level": 70, "stars": 5, "inscription_skill_id": 0,
              "rune_skill_id": 0, "skin_id": 0, "evolve": None,
              "input_source": "artificial-player-input; no account ownership claim"}
    result.update(updates)
    return result


class LoadoutModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = LoadoutModel(GameCatalog(RUNTIME_MANIFEST))

    def check(self, result, name):
        return next(row for row in result["checks"] if row["constraint"] == name)

    def test_missing_evolve_never_borrows_fresh_native_makeinfo_zero(self):
        result = self.model.assess(player())
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(self.check(result, "player_level_ceiling")["passed"])
        self.assertIsNone(result["player_legal"])
        self.assertNotIn("player_level_ceiling", result["violations"])

    def test_explicit_evolve_uses_native_ceiling_and_client_config_cap(self):
        result = self.model.assess(player(evolve=5))
        self.assertEqual(self.check(result, "player_level_ceiling")["maximum"], 70)
        self.assertTrue(result["all_known_constraints_passed"])
        self.assertIsNone(result["player_legal"])
        result = self.model.assess(player(evolve=4))
        self.assertIn("player_level_ceiling", result["violations"])
        result = self.model.assess(player(evolve=8, level=100))
        self.assertIn("client_evolve_cap", result["violations"])
        self.assertEqual(self.check(result, "client_evolve_cap")["maximum"], 7)

    def test_skin_relation_and_star_cap_do_not_reclassify_enemy_cards(self):
        result = self.model.assess(player(skin_id=1, stars=6))
        self.assertIn("configuration_maxstar", result["violations"])
        self.assertIn("skin_configuration_relationship", result["violations"])
        self.assertTrue(self.check(self.model.assess(player(card_id=10, skin_id=1)), "skin_configuration_relationship")["passed"])
        self.assertIn("skin_client_maxstar_gate", self.model.assess(player(card_id=10, skin_id=1, stars=4))["violations"])
        self.assertIn("enemy", " ".join(result["limitations"]))

    def test_slot_membership_cannot_be_replaced_with_any_existing_skill(self):
        result = self.model.assess(player(inscription_skill_id=6700, rune_skill_id=2000))
        self.assertIn("inscription_skill_id_table_membership", result["violations"])
        self.assertIn("rune_skill_id_table_membership", result["violations"])

    def test_rune_progression_and_star_gates_are_independent(self):
        result = self.model.assess(player(evolve=5, rune_skill_id=6700, stars=4))
        self.assertIn("rune_skill_id_client_evolve_gate", result["violations"])
        self.assertIn("rune_client_maxstar_gate", result["violations"])
        result = self.model.assess(player(evolve=6, rune_skill_id=6700))
        self.assertNotIn("rune_skill_id_client_evolve_gate", result["violations"])
        self.assertNotIn("rune_client_maxstar_gate", result["violations"])

    def test_cache_new_rarity_is_not_made_equipable_by_relaxing_client_cap(self):
        result = self.model.assess(player(evolve=7, rune_skill_id=6800))
        self.assertEqual(self.check(result, "rune_skill_id_client_evolve_gate")["required_evolve"], 8)
        self.assertIn("rune_skill_id_client_evolve_gate", result["violations"])
        result = self.model.assess(player(evolve=8, rune_skill_id=6800))
        self.assertIn("client_evolve_cap", result["violations"])
        rare9 = next(int(key) for key, row in self.model.catalog.inscriptions.items() if row["attributes"]["rare"] == "9")
        result = self.model.assess(player(evolve=7, inscription_skill_id=rare9))
        self.assertIn("inscription_skill_id_client_evolve_gate", result["violations"])

    def test_unknown_and_boolean_fields_never_become_valid_progression(self):
        for data in (player(evolve=True), player(level=True), player(evolve=-1), player(evolve=1 << 31),
                     {**player(), "verified": True}, {k:v for k,v in player().items() if k != "evolve"}):
            with self.subTest(data=data), self.assertRaises(LoadoutError):
                validate_player_input(data)
        data = player(evolve=7, inscription_skill_id=2000)
        before = deepcopy(data)
        self.model.assess(data)
        self.assertEqual(data, before)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY"), "optional frozen native library not configured")
class NativeLoadoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = LoadoutModel(GameCatalog(RUNTIME_MANIFEST))
        cls.backend = NativeBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path.cwd(), manifest=RUNTIME_MANIFEST)
        cls.backend.load_combat_config()

    def test_slot_specific_getters_and_cross_prototype_conflicts_run_natively(self):
        for candidate, expected in ((2080, True), (2065, True), (2000, False)):
            result = self.model.native_conflict(self.backend, candidate_slot="inscription", card_id=4,
                                               stars=5, existing_skill_id=0, candidate_skill_id=candidate)
            self.assertEqual(result["native_conflict"], expected)
            self.assertEqual(result["function_va"], "0xa3b26c")
            self.assertIsNone(result["player_legal"])
        result = self.model.native_conflict(self.backend, candidate_slot="rune", card_id=4,
                                           stars=5, existing_skill_id=2000, candidate_skill_id=6700)
        self.assertEqual(result["function_va"], "0xa3b6c8")
        self.assertIsInstance(result["native_conflict"], bool)

    def test_invalid_zero_and_foreign_slot_cannot_hide_behind_native_false(self):
        for slot, candidate in (("inscription", 0), ("inscription", 999999),
                                 ("rune", 2000), ("inscription", 6700), ("unknown", 2000)):
            before = len(self.backend.oracle.calls)
            with self.subTest(slot=slot, candidate=candidate), self.assertRaises(LoadoutError):
                self.model.native_conflict(self.backend, candidate_slot=slot, card_id=4, stars=5,
                                           existing_skill_id=0, candidate_skill_id=candidate)
            self.assertEqual(len(self.backend.oracle.calls), before)
