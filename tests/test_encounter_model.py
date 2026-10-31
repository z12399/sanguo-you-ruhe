from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
import xml.etree.ElementTree as ET

from sanguo.encounter_model import (
    EncounterModel, EncounterModelError, RUNTIME_COVERAGE, native_weighted_index,
)
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST


class RecordingBackend:
    """Records the mutation boundary; it does not pretend to simulate native code."""

    def __init__(self, manifest_sha256):
        self.provider = SimpleNamespace(manifest_sha256=manifest_sha256)
        self.calls = []

    def create_card(self, card_id, level, stars, **kwargs):
        self.calls.append(("create_card", card_id, level, stars, kwargs))
        return len(self.calls)

    def initialize_battle(self, down, up, **kwargs):
        self.calls.append(("initialize_battle", list(down), list(up), kwargs))
        return {"status": "recorded_test_call_only"}


class EncounterModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog(RUNTIME_MANIFEST)
        cls.model = EncounterModel(cls.catalog)

    def key(self, resource):
        return next(key for key in self.model.encounters if key.split(":", 2)[1] == resource)

    def backend(self):
        return RecordingBackend(self.catalog.provenance["manifest_sha256"])

    def test_complete_coverage_separates_raw_slots_random_options_and_extra_instances(self):
        summary = self.model.coverage()
        counts = summary["counts"]
        self.assertEqual(counts["encounters"], 1012)
        self.assertEqual(counts["slots"], 7340)
        self.assertEqual(counts["native_bound_slots"], 203)
        self.assertEqual(counts["blocked_slots"], 7137)
        self.assertEqual(counts["random_card_slots"], 212)
        self.assertEqual(counts["random_card_candidates"], 535)
        self.assertEqual(counts["random_inscription_slots"], 271)
        self.assertEqual(counts["extra_card_instances"], 575)
        self.assertEqual(counts["victory_conditions"], 449)
        self.assertEqual(counts["native_direct_encounters"], 40)
        self.assertEqual(counts["native_startable_encounters_with_explicit_inputs"], 20)
        self.assertEqual(counts["native_source_bound_victory_conditions"], 449)
        self.assertEqual(counts["native_startable_victory_encounters_with_explicit_inputs"], 0)
        self.assertFalse(summary["coverage_policy"]["full_encounters_executable"])
        self.assertFalse(summary["scope"]["server_equivalence_verified"])
        self.assertEqual(summary["slot_override_field_counts"],
                         {"id": 7128, "ins": 4395, "level": 7128, "rune": 215, "star": 7128})

    def test_every_empty_attribute_slot_keeps_its_random_card_pool_and_identity(self):
        random_slots = [card for encounter in self.model.encounters.values() for card in encounter["cards"]
                        if not card["raw_overrides"]]
        self.assertEqual(len(random_slots), 212)
        self.assertEqual(len({row["instance_id"] for row in random_slots}), 212)
        for row in random_slots:
            self.assertEqual(row["selection_mode"], "random_card")
            self.assertIsNone(row["template_id"])
            self.assertIsNone(row["native_card_args"])
            self.assertGreaterEqual(len(row["random_card_candidates"]), 2)
            self.assertEqual(row["raw"]["children"][0]["tag"], "RandomCard")
            self.assertIn("initialization_libc_rand_required", row["blockers"])

    def test_legacy_runes_are_preserved_and_not_guessed_as_second_slot(self):
        rows = [card for encounter in self.model.encounters.values() for card in encounter["cards"]
                if "rune" in card["unconsumed_attributes"]]
        self.assertEqual(len(rows), 196)
        for row in rows:
            self.assertIn("rune", row["raw_overrides"])
            self.assertNotIn("rune", row["typed_fields"])
            self.assertIsNone(row["native_card_args"])
            self.assertIn("attributes_not_consumed_by_this_native_producer", row["blockers"])

    def test_libc_selection_has_the_native_inclusive_cumulative_boundary(self):
        self.assertEqual([native_weighted_index([10, 10], value) for value in (0, 9, 10, 11, 19, 20)],
                         [0, 0, 0, 1, 1, 0])
        self.assertEqual(native_weighted_index([0, 10], 0), 0)
        self.assertEqual(native_weighted_index([0, 10], 1), 1)
        for weights, value in (([], 1), ([0, 0], 1), ([-1, 2], 0), ([1 << 31], 2), ([1], -1), ([1], True)):
            with self.assertRaises(EncounterModelError):
                native_weighted_index(weights, value)

    def test_explicit_initialization_draw_does_not_resolve_missing_runtime_producer(self):
        identifier, row = next((key, row) for key, encounter in self.model.encounters.items()
                               for row in encounter["cards"] if row["selection_mode"] == "random_card")
        original = deepcopy(self.model.encounters[identifier])
        resolved = self.model.encounter(identifier, initialization_rand={row["instance_id"]: 0})
        selected = next(card for card in resolved["cards"] if card["instance_id"] == row["instance_id"])
        self.assertEqual(selected["template_id"], str(row["random_card_candidates"][0]["fields"]["id"]))
        self.assertNotIn("initialization_libc_rand_required", selected["blockers"])
        self.assertIn("cardlevelinfo_to_runtime_card_producer_unresolved", selected["blockers"])
        self.assertEqual(self.model.encounters[identifier], original)
        with self.assertRaises(EncounterModelError):
            self.model.encounter(identifier, initialization_rand={"not-a-slot": 0})

    def test_random_inscription_has_its_own_pool_and_changes_only_local_descriptor(self):
        identifier, row = next((key, row) for key, encounter in self.model.encounters.items()
                               for row in encounter["cards"] if row["selection_mode"] == "random_inscription")
        result = self.model.encounter(identifier, initialization_rand={row["instance_id"]: 0})
        changed = next(card for card in result["cards"] if card["instance_id"] == row["instance_id"])
        self.assertEqual(changed["typed_fields"]["ins"], row["random_inscription_candidates"][0]["fields"]["id"])
        for key in ("id", "level", "star"):
            self.assertEqual(changed["typed_fields"][key], row["typed_fields"][key])
        self.assertEqual(self.model.encounters[identifier]["cards"], self.model.encounter(identifier)["cards"])

    def test_direct_boss_input_keeps_global_template_and_three_hp_domains_separate(self):
        identifier = self.key("SpecialBossLevelInfo")
        before = deepcopy(self.catalog.cards)
        encounter = self.model.encounter(identifier)
        boss = next(row for row in encounter["cards"] if row["role"] == "boss_position")
        self.assertEqual(boss["native_card_args"]["card_id"], int(boss["raw_overrides"]["id"]))
        self.assertEqual(encounter["enemy_side"]["wall_hp"], 9999999)
        self.assertEqual(encounter["mode_fields"][0]["values"]["baseHP"], 1000000000)
        slot = encounter["cards"].index(boss)
        parameterized = self.model.parameterize_slot(identifier, slot)
        self.assertEqual(parameterized["instance_id"], boss["instance_id"])
        base_hp = parameterized["template"]["base_stats_without_skin_or_blessings"]["hp"]
        self.assertEqual(base_hp, self.catalog.parameterize_card(boss["template_id"],
            level=boss["native_card_args"]["level"], star=boss["native_card_args"]["stars"])["base_stats_without_skin_or_blessings"]["hp"])
        self.assertNotIn("wall_hp", parameterized["native_card_args"])
        self.assertEqual(self.catalog.cards, before)

    def test_direct_ins_and_rune_ids_link_to_exact_skill_prototype_parameters(self):
        identifier, card = next((key, card) for key, encounter in self.model.encounters.items()
                                for card in encounter["cards"] if card["native_card_args"] and card["native_card_args"]["rune"])
        args = card["native_card_args"]
        for field in ("inscription", "rune"):
            self.assertEqual(card["skill_links"][field]["skill_id"], str(args[field]))
            source = self.catalog.skill(str(args[field]))
            self.assertEqual(card["skill_links"][field]["params"], source["params"])
        template = self.model.parameterize_slot(identifier, self.model.encounters[identifier]["cards"].index(card))["template"]
        self.assertIn(str(args["rune"]), template["input_skill_ids"])

    def test_special_info_extra_cards_are_not_extra_skills_and_keep_native_side(self):
        replay = self.model.encounter(self.key("FirstBattle"))
        special = replay["special_info"][0]
        self.assertEqual(len(special["extra_cards"]), 7)
        self.assertEqual([row["side"] for row in special["extra_cards"]], ["player_up"] * 3 + ["player_down"] * 4)
        self.assertEqual(special["extra_cards"][0]["native_card_args"]["card_id"], 600)
        self.assertEqual(special["extra_cards"][0]["argument_defaults"]["ins"]["value"], 0)
        self.assertEqual(ET.fromstring(special["xml"]).tag, "SpecialInfo")
        spec = self.model.native_spec(replay["id"])
        self.assertEqual([row["card_id"] for row in spec["extra_cards"]["player_up"]], [600, 601, 602])
        backend = self.backend()
        extra = self.model.instantiate_extra_cards(backend, replay["id"])
        self.assertEqual([len(row) for row in extra], [4, 3])

    def test_zero_config_hp_and_boss_mode_fields_never_become_backend_defaults(self):
        rog = self.model.encounter(self.key("RogInfo"))
        self.assertEqual(rog["enemy_side"]["wall_hp"], 0)
        self.assertIn("nonpositive_config_HP_requires_mode_or_response_binding", rog["blockers"])
        boss = self.model.native_spec(self.key("SpecialBossLevelInfo"))
        self.assertEqual(boss["mode_fields"][0]["values"]["limitTurn"], 40)
        self.assertIn("explicit_max_turns_with_provenance", boss["requirements"])
        self.assertIn("mode_fields_to_boss_runtime_override_binding", boss["requirements"])
        self.assertFalse(boss["execution_ready"])

    def test_unknown_card_attributes_and_children_block_before_native_mutation(self):
        source = {"member": "synthetic_only", "node_path": "/Card[1]"}
        for xml in ('<Card id="1" level="1" star="1" cost="99"/>',
                    '<Card id="1" level="1" star="1"><UnknownEffect/></Card>'):
            card = self.model._card(ET.fromstring(xml), source, "synthetic", "BossShowInfo::load")
            self.assertTrue(card["blockers"])
            self.assertEqual(card["native_card_args_status"], "blocked")

    def test_legacy_and_manifest_mismatch_create_no_native_objects(self):
        native = self.backend()
        with self.assertRaises(EncounterModelError):
            self.model.instantiate_cards(native, self.key("LevelInfo"))
        self.assertFalse(native.calls)
        native.provider.manifest_sha256 = "different-manifest"
        with self.assertRaises(EncounterModelError):
            self.model.instantiate_cards(native, self.key("VipLevelInfo"))
        self.assertFalse(native.calls)

    def test_direct_native_adapter_transfers_six_fields_and_side_inputs_without_defaults(self):
        native = self.backend()
        identifier = self.key("VipLevelInfo")
        encounter = self.model.encounter(identifier)
        result = self.model.start_native(native, identifier, player_cards=[0x1234], player_hp=45000,
            player_strategy=None, max_turns=37, tape=bytes([3, 7, 11]), input_source={"kind": "synthetic_adapter_test"})
        self.assertEqual(result["native_initialization"]["status"], "recorded_test_call_only")
        call = native.calls[-1]
        self.assertEqual(call[0], "initialize_battle")
        self.assertEqual(call[3]["wall_hp"], (45000, 999999))
        self.assertEqual(call[3]["max_turns"], 37)
        self.assertEqual(call[3]["strategies"], (None, {"id": 2, "level": 30, "round_gate": 7}))
        self.assertEqual(len(call[2]), len(encounter["cards"]))
        self.assertEqual(native.calls[0], ("create_card", 29, 30, 4, {"blessing1": 0, "blessing2": 0, "skin": 0}))

    def test_special_source_is_passed_once_without_duplicate_extra_card_creation(self):
        native = self.backend()
        identifier = self.key("FirstBattle")
        source = {"member": "assets/config/FirstBattle.xml", "node_path": "/Replay[1]/SpecialInfo[1]"}
        result = self.model.start_native(native, identifier, player_cards=[], player_hp=25000,
            player_strategy=None, max_turns=10, tape=bytes([1, 100, 50]),
            input_source={"kind": "synthetic_adapter_test", "limits": "caller turn limit/tape are synthetic"})
        self.assertEqual(result["encounter_id"], identifier)
        self.assertEqual(len(native.calls), 2)
        self.assertEqual(native.calls[0][1:4], (603, 60, 5))
        self.assertEqual(native.calls[-1][3]["special_info"], source)
        self.assertNotIn("extra_cards", native.calls[-1][3])
        spec = self.model.native_spec(identifier)
        self.assertEqual(spec["special_info_source"], source)
        self.assertTrue(spec["native_startable_with_explicit_inputs"])
        self.assertNotIn("native_VictoryCondition_parse_and_check", spec["adapter_extensions"])

    def test_multiple_special_sections_do_not_merge_or_mutate_native_backend(self):
        # Synthetic composition exercises an unsupported adapter shape, without
        # changing either the catalog or its actual FirstBattle source bytes.
        identifier = self.key("FirstBattle")
        fixture = object.__new__(EncounterModel)
        fixture.__dict__ = dict(self.model.__dict__)
        fixture.encounters = dict(self.model.encounters)
        fixture.encounters[identifier] = deepcopy(self.model.encounters[identifier])
        fixture.encounters[identifier]["special_info"] *= 2
        native = self.backend()
        with self.assertRaisesRegex(EncounterModelError, "multiple_special_info_sections_no_native_merge"):
            fixture.start_native(native, identifier, player_cards=[], player_hp=25000,
                player_strategy=None, max_turns=10, tape=bytes([1]), input_source={"kind": "synthetic_test"})
        self.assertFalse(native.calls)
        self.assertFalse(fixture.native_spec(identifier)["native_startable_with_explicit_inputs"])
        self.assertEqual(len(self.model.encounter(identifier)["special_info"]), 1)

    def test_incomplete_native_start_checks_all_inputs_before_any_mutation(self):
        for resource, source, hp in (("SpecialBossLevelInfo", {"kind": "test"}, 45000),
                                     ("VipLevelInfo", {}, 45000), ("VipLevelInfo", {"kind": "test"}, 0)):
            native = self.backend()
            with self.assertRaises(EncounterModelError):
                self.model.start_native(native, self.key(resource), player_cards=[0x1234], player_hp=hp,
                    player_strategy=None, max_turns=40, tape=bytes([1, 2]), input_source=source)
            self.assertFalse(native.calls)

    def test_parameter_graph_links_configuration_ids_but_does_not_claim_effects(self):
        graph = self.model.parameter_graph()
        self.assertEqual([len(graph[key]) for key in ("inscriptions", "runes", "skins", "strategies")], [325, 40, 1, 16])
        self.assertEqual(graph["inscriptions"]["0"]["skill"]["status"], "native_nonpositive_slot_not_appended")
        self.assertEqual(graph["runes"]["6700"]["skill"]["skill_id"], "6700")
        self.assertEqual(graph["skins"]["1"]["card_id"], "10")
        self.assertEqual([s["skill_id"] for s in graph["skins"]["1"]["skills"]][-3:], ["6040", "6002", "6009"])
        self.assertIsNone(graph["strategies"]["1"]["explicit_skill_reference"])
        self.assertEqual(graph["strategies"]["1"]["native_factory_prototype"], "1")
        self.assertIn("not_a_noop", graph["strategies"]["1"]["blank_SkillID_semantics"])

    def test_committed_coverage_is_deterministically_rebuildable(self):
        if not RUNTIME_COVERAGE.exists():
            self.skipTest("Coverage ledger has not yet been generated")
        self.assertEqual(json.loads(RUNTIME_COVERAGE.read_text(encoding="utf-8")), self.model.coverage())


if __name__ == "__main__":
    unittest.main()
