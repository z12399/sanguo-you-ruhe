from copy import deepcopy
import importlib.util
import os
from pathlib import Path
from types import SimpleNamespace
import unittest

from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.native_capabilities import (NativeCapabilities, _card_probe, reference_inventory,
                                       decode_legacy_getter_w0, LEGACY_W0_SOURCE_SHA256)
from sanguo.native_conditions import evaluate, parse_condition
from sanguo.native_oracle import NativeOracleError


class CapabilityReferencesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog(RUNTIME_MANIFEST)

    def test_all_literal_sources_remain_distinct_from_native_resolution(self):
        result = reference_inventory(self.catalog)
        missing = result["unresolved_literal_skill_edges"]
        self.assertEqual(len(missing), 10)
        self.assertEqual({r["owner"] for r in missing}, {"70", "720"})
        self.assertEqual({r["target"] for r in missing}, {"", " 1837"})
        self.assertTrue(all(r["source"]["node_path"] for r in missing))
        self.assertEqual(result["undefined_wrapper_skills"], [])

    def test_equipment_sentinel_is_explicit_and_not_a_null_effect(self):
        result = reference_inventory(self.catalog)
        ins = [r for r in result["literal_skill_edges"] if r["kind"] == "inscription_skill"]
        rune = [r for r in result["literal_skill_edges"] if r["kind"] == "rune_skill"]
        self.assertEqual(len(ins), 324)
        self.assertEqual(len(rune), 40)
        self.assertNotIn("0", [r["target"] for r in ins])
        self.assertTrue(all(r["resolved_literal"] for r in ins + rune))

    def test_missing_wrapper_targets_are_preserved_and_not_filled(self):
        catalog = deepcopy(self.catalog)
        del catalog.skills["1451"]
        result = reference_inventory(catalog)
        self.assertIn("1451", [r["target_skill_id"] for r in result["undefined_wrapper_skills"]])

    def test_invalid_native_inputs_poison_before_factory_call(self):
        for value in (True, 0, -1, 1 << 31, (1 << 32) + 332):
            battle = NativeCapabilities.__new__(NativeCapabilities)
            battle.failure = None
            battle.started = False
            with self.subTest(value=value), self.assertRaises(NativeOracleError):
                battle.factory_snapshot(value, 1)
            self.assertIsNotNone(battle.failure)

    def test_undefined_native_getter_id_is_not_silently_dropped(self):
        fake = SimpleNamespace(create_card=lambda *a, **k: 1,
            input_skill_list=lambda card: [999999], create_battle_card=lambda card: 2,
            card_snapshot=lambda ptr: {"skills": []})
        with self.assertRaisesRegex(NativeOracleError, "undefined/nonpositive"):
            _card_probe(fake, self.catalog, 10, 5)

    def test_getter_w0_sentinels_are_signed_before_returning_a_profile(self):
        fake = SimpleNamespace(create_card=lambda *a, **k: 1,
            input_skill_list=lambda card: [332], create_battle_card=lambda card: 2,
            card_snapshot=lambda ptr: {"skills": [{"skill_id": 332}], "attack": 1, "hp": 2, "max_hp": 2},
            _call=lambda va, *args: 0xFFFFFFFF if va in (0x9D3430, 0x9D36C0, 0x9DB4DC) else 0)
        result = _card_probe(fake, self.catalog, 10, 5)
        self.assertEqual({k: result["native_getters"][k] for k in ("country", "speed", "arbitrarily")},
                         {"country": -1, "speed": -1, "arbitrarily": -1})

    def legacy_report(self):
        return {"kind": "native_construction_and_reference_capabilities", "sources_changed_during_run": False,
            "sources_at_execution_start": [{"path": "src/sanguo/native_capabilities.py",
                                             "sha256": LEGACY_W0_SOURCE_SHA256}],
            "construction_complete": False, "failures": [{"kind": "retained_extra_failure"}],
            "cards": [{"native_getters": {"country": 1, "speed": 3, "female": False,
                "matches_factions_0_to_3": [False, True, False, False],
                "matches_genders_0_to_1": [True, False], "arbitrarily": value}}
                for value in (0xFFFFFFFF, 0, 1)]}

    def test_legacy_signed_derivation_preserves_positive_values_and_blocks_false_wildcard(self):
        report = self.legacy_report()
        before = deepcopy(report)
        result = decode_legacy_getter_w0(report)
        self.assertEqual(report, before)
        self.assertFalse(result["native_execution_repeated"])
        self.assertFalse(result["report"]["construction_complete"])
        self.assertEqual(result["report"]["failures"], report["failures"])
        getters = [r["native_getters"] for r in result["report"]["cards"]]
        self.assertEqual([r["arbitrarily"] for r in getters], [-1, 0, 1])
        self.assertEqual(result["field_counts"]["arbitrarily"], {"profiles": 3, "changed": 1, "unchanged": 2})
        source = {"id": "source", "card_id": 10, "faction": 1, "gender": 0, "rarity": 3, "stars": 5}
        wrong = dict(source, arbitrarily=report["cards"][0]["native_getters"]["arbitrarily"])
        corrected = dict(source, arbitrarily=getters[0]["arbitrarily"])
        self.assertTrue(evaluate(parse_condition("a999"), wrong, [wrong])["passed"])
        self.assertFalse(evaluate(parse_condition("a999"), corrected, [corrected])["passed"])

    def test_legacy_derivation_rejects_wrong_source_schema_and_non_w0_values(self):
        cases = []
        wrong = self.legacy_report()
        wrong["sources_at_execution_start"][0]["sha256"] = "not-the-retained-execution-source"
        cases.append(wrong)
        wrong = self.legacy_report()
        wrong["cards"][0]["native_getters"]["unsupported"] = 0
        cases.append(wrong)
        for value in (-1, True, 1.5, 1 << 32):
            wrong = self.legacy_report()
            wrong["cards"][0]["native_getters"]["arbitrarily"] = value
            cases.append(wrong)
        for wrong in cases:
            with self.subTest(wrong=wrong), self.assertRaises(NativeOracleError):
                decode_legacy_getter_w0(wrong)


NATIVE = bool(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn"))


@unittest.skipUnless(NATIVE, "requires the frozen local ELF and optional Unicorn")
class NativeCapabilityConstructorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog(RUNTIME_MANIFEST)
        cls.battle = NativeCapabilities(os.environ["SANGUO_NATIVE_LIBRARY"], Path.cwd(),
                                       manifest=RUNTIME_MANIFEST, observe=False)
        cls.battle.load_combat_config()
        cls.checkpoint = cls.battle.checkpoint()

    def setUp(self):
        self.battle.restore(self.checkpoint)

    def test_native_loader_resolves_whitespace_and_omits_empty_without_editing_source(self):
        card70 = _card_probe(self.battle, self.catalog, 70, 5)
        card720 = _card_probe(self.battle, self.catalog, 720, 5)
        self.assertEqual(card70["input_skill_ids"], [2401, 2402, 2407, 2412])
        self.assertEqual(card720["input_skill_ids"], [1837, 1838, 1834, 1835])
        self.assertEqual(card70["native_getters"]["arbitrarily"], -1)
        self.assertEqual(self.catalog.card(720)["skill_groups"]["Skills_5"][0]["skill_id"], " 1837")

    def test_null_499_and_active_type_gate_use_original_factory_and_dynamic_cast(self):
        card = self.battle.create_card(10, 70, 5)
        owner = self.battle.create_battle_card(card)
        self.assertEqual(self.battle.factory_snapshot(1145, owner)["status"], "native_factory_null")
        self.assertTrue(self.battle.factory_snapshot(332, owner)["active_type"])
        self.assertFalse(self.battle.factory_snapshot(6708, owner)["active_type"])

    def test_skin_replace_and_equipment_append_are_preserved(self):
        result = _card_probe(self.battle, self.catalog, 10, 5,
            skin=1, inscription=2000, rune=6708)
        self.assertEqual(result["input_skill_ids"],
            [6300, 6301, 6302, 6303, 6304, 6305, 6040, 6002, 6009, 2000, 6708])
        self.assertEqual(set(result["initialized_skill_ids"]), set(result["input_skill_ids"]))
        self.assertNotIn(135, result["input_skill_ids"])

    def test_frozen_extra_adapter_on_new_card_is_rejected_and_poisoned(self):
        with self.assertRaisesRegex(NativeOracleError, "0x9db668"):
            _card_probe(self.battle, self.catalog, 10, 5,
                skin=1, inscription=2000, rune=6708, extra=(332, 6709))
        self.assertIsNotNone(self.battle.failure)
        self.assertFalse(self.battle.started)

    def test_original_random_summon_getter_reports_full_candidate_vector(self):
        b = self.battle
        down, up = b.create_card(10, 70, 5), b.create_card(220, 70, 3)
        b.initialize_battle([down], [up], tape=bytes([1]), max_turns=2,
            wall_hp=(100000, 100000), strategies=(None, None))
        pool = b.random_summon_candidates(11, 0, 2)
        self.assertEqual(pool["candidate_card_ids"], [4, 58, 107, 220])
        self.assertIn(pool["chosen_card_id"], pool["candidate_card_ids"])
        filtered = b.random_summon_candidates(1, 0, 2)
        self.assertTrue(filtered["candidate_card_ids"])
        self.assertTrue(all(str(i) in self.catalog.cards for i in filtered["candidate_card_ids"]))
        self.assertIsNone(b.failure)


if __name__ == "__main__":
    unittest.main()
