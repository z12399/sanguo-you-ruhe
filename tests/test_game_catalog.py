import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from sanguo.game_catalog import (
    DEFAULT_MANIFEST, DEFAULT_NATIVE, DEFAULT_ORDER, DEFAULT_KEY_RESOLUTION,
    RUNTIME_MANIFEST, GameCatalog, GameCatalogError,
)


class GameCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = GameCatalog()

    def _copied_snapshot(self, destination):
        root = Path(destination)
        manifest = json.loads(DEFAULT_MANIFEST.read_text(encoding="utf-8"))
        for relative in {str(DEFAULT_MANIFEST), str(DEFAULT_NATIVE), str(DEFAULT_ORDER),
                         *(r["path"] for r in manifest["members"])}:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(relative, target)
        return manifest

    def test_full_source_snapshot_reuses_equal_bytes_without_copying_core_xml(self):
        catalog = self.catalog
        self.assertEqual(len(catalog.documents), 52)
        self.assertEqual(len(catalog.cards), 472)
        self.assertEqual(len(catalog.skills), 4261)
        manifest = catalog.manifest
        self.assertEqual(sum(m["storage"] == "new_original_xml" for m in manifest["members"]), 42)
        core = next(m for m in manifest["members"] if m["member"].endswith("CardSkill.xml"))
        self.assertIn("taptap-0.43.3", core["path"])
        self.assertEqual(core["sha256"], "4c5ca0b9d341bee58aedd6920dafa81fc94d67087bab1f9efe7d2940cc1fc060")
        self.assertFalse(catalog.scope["hot_update_included"])

    def test_every_skill_keeps_parameters_and_hidden_records_are_not_noops(self):
        catalog = self.catalog
        fake = catalog.skill("1660")
        self.assertEqual(fake["prototype"], "338")
        self.assertEqual(fake["params"]["param1"], "200")
        self.assertEqual(fake["attributes"]["Description"], "")
        self.assertTrue(fake["hidden_text_fields"])
        self.assertEqual(fake["priority"], -500)
        for identifier in catalog.skills:
            row = catalog.skill(identifier)
            self.assertEqual(row["execution"]["status"], "uncompiled")
            self.assertIsNone(row["execution"]["effect"])
            self.assertTrue(row["source"]["node_path"])
        summary = catalog.summary()
        self.assertEqual(summary["counts"]["prototypes"], 125)
        self.assertEqual(summary["counts"]["blank_name_or_description_skills"], 1035)
        self.assertEqual(summary["counts"]["native_classified_skill_records"], 4259)
        self.assertFalse(summary["coverage_policy"]["full_game_executable"])

    def test_card_base_formula_and_star_clamp_match_independent_native_examples(self):
        for identifier, level, star, attack, hp, actual_star in (
            ("216", 200, 3, 1145, 13487, 3), ("58", 120, 5, 1300, 11350, 5),
            ("4", 120, 5, 2393, 9300, 5), ("107", 120, 5, 2253, 10570, 4),
            ("220", 120, 5, 482, 5400, 3), ("10", 70, 5, 580, 5880, 5),
        ):
            with self.subTest(identifier=identifier):
                template = self.catalog.parameterize_card(identifier, level=level, star=star)
                self.assertEqual(template["base_stats_without_skin_or_blessings"]["attack"], attack)
                self.assertEqual(template["base_stats_without_skin_or_blessings"]["hp"], hp)
                self.assertEqual(template["effective_star"], actual_star)
                self.assertIsNone(template["effective_battle_stats"])
                self.assertFalse(template["execution_ready"])

    def test_all_472_cards_have_queryable_star_templates_without_fabricating_effects(self):
        for identifier in self.catalog.cards:
            for star in range(1, 6):
                template = self.catalog.parameterize_card(identifier, level=70, star=star)
                self.assertEqual(template["card_id"], identifier)
                self.assertEqual(template["uncompiled_skill_ids"], template["input_skill_ids"])
                self.assertFalse(template["execution_ready"])

    def test_native_stable_priority_order_preserves_equal_priority_extra_source_order(self):
        qing = self.catalog.parameterize_card("220", level=120, star=3)
        self.assertEqual(qing["input_skill_ids"], ["952", "878", "955"])
        self.assertEqual(qing["sorted_skill_ids"], ["878", "955", "952"])
        cao = self.catalog.parameterize_card("1", level=70, star=5,
            blessing_skill_ids=["2201"], extra_skill_ids=["2784"])
        self.assertEqual(cao["input_skill_ids"], ["5", "10", "15", "1665", "2201", "2784"])
        self.assertEqual(cao["sorted_skill_ids"], cao["input_skill_ids"])
        too_many = self.catalog.parameterize_card("1", level=70, star=5, extra_skill_ids=["2784"] * 31)
        self.assertIsNone(too_many["sorted_skill_ids"])
        self.assertIn("stable_sort_scope_exceeded", {x["kind"] for x in too_many["unresolved"]})

    def test_skin_replaces_vector_and_keeps_stat_composition_unknown(self):
        template = self.catalog.parameterize_card("10", level=70, star=5, skin_id="1")
        self.assertEqual(template["input_skill_ids"], ["6300", "6301", "6302", "6303", "6304", "6040", "6009"])
        self.assertEqual(template["input_vector_source"]["mode"], "skin_replaces_base_star_group")
        self.assertIn("skin_stat_composition", {u["kind"] for u in template["unresolved"]})
        self.assertIsNone(template["effective_battle_stats"])
        with self.assertRaises(GameCatalogError):
            self.catalog.parameterize_card("1", level=70, star=5, skin_id="1")

    def test_dangling_references_are_visible_and_not_silently_trimmed(self):
        diagnostics = self.catalog.diagnostics
        self.assertEqual(len(diagnostics), 10)
        typo = [d for d in diagnostics if d["skill_id"] == " 1837"]
        self.assertEqual(len(typo), 5)
        self.assertTrue(all(x["trimmed_candidate"] == "1837" and not x["candidate_applied"] for x in typo))
        template = self.catalog.parameterize_card("720", level=70, star=5)
        self.assertIn(" 1837", template["input_skill_ids"])
        self.assertIn("unresolved_skill_reference", {u["kind"] for u in template["unresolved"]})
        self.assertEqual(sum(d["skill_id"] == "" for d in diagnostics), 5)

    def test_encounter_overrides_keep_instance_identity_and_do_not_rewrite_templates(self):
        catalog = self.catalog
        before = catalog.card("592")
        bosses = [e for e in catalog.encounters.values()
                  if e["source"]["member"].endswith("SpecialBossLevelInfo.xml")
                  and any(c["template_id"] == "592" for c in e["cards"])]
        self.assertEqual(len(bosses), 2)
        instances = [c for e in bosses for c in e["cards"] if c["template_id"] == "592"]
        self.assertEqual(len({c["instance_id"] for c in instances}), 2)
        self.assertTrue(all(c["role"] == "boss_position" for c in instances))
        self.assertTrue(all("level" in c["raw_overrides"] for c in instances))
        self.assertEqual(catalog.card("592"), before)
        self.assertIsNone(before["global_role"]["value"])
        self.assertIsNone(before["player_usable"]["value"])
        summary = catalog.summary()["counts"]
        self.assertEqual(summary["encounters"], 979)
        self.assertEqual(summary["unresolved_encounter_placeholder_slots"], 146)
        tutorial = catalog.encounter("encounter:FirstBattle:/Replay[1]")
        self.assertEqual([s["tag"] for s in tutorial["configured_sides"]], ["Player1", "Player2"])
        self.assertIn("RandInfo", {n["tag"] for n in tutorial["other_battle_nodes"]})

    def test_non_card_systems_preserve_raw_configuration_and_namespaces(self):
        c = self.catalog
        self.assertEqual(len(c.inscriptions), 310)
        self.assertEqual(len(c.runes), 30)
        self.assertEqual(len(c.strategies), 15)
        self.assertEqual(c.strategies["1"]["attributes"]["Prototype"], "1")
        self.assertEqual(c.strategies["1"]["source"]["member"], "assets/config/Strategy.xml")
        pool = c.resource("CardPool")["node"]
        eleven = next(n for n in pool["children"] if n["tag"] == "Conjure" and n["attributes"]["type"] == "11")
        self.assertEqual([n["attributes"]["id"] for n in eleven["children"]], ["4", "58", "107", "220"])
        self.assertEqual(c.resource("CardEvolveConfig")["node"]["tag"], "EvolveConfig")
        self.assertTrue(c.card("10")["contexts"]["guide_listed"])
        self.assertIsNone(c.card("10")["player_usable"]["value"])

    def test_source_tampering_and_paths_outside_repo_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            manifest = self._copied_snapshot(temp)
            first = Path(temp) / manifest["members"][0]["path"]
            first.write_bytes(first.read_bytes() + b" ")
            with self.assertRaisesRegex(GameCatalogError, "resource mismatch"):
                GameCatalog(repo_root=temp)
        with tempfile.TemporaryDirectory() as temp:
            manifest = self._copied_snapshot(temp)
            manifest["members"][0]["path"] = "../outside.xml"
            (Path(temp) / DEFAULT_MANIFEST).write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(GameCatalogError, "inside the repository"):
                GameCatalog(repo_root=temp)

    def test_query_results_do_not_mutate_source_indexes_and_ledger_is_small_utf8(self):
        row = self.catalog.skill("1660")
        row["params"]["param1"] = "999"
        self.assertEqual(self.catalog.skill("1660")["params"]["param1"], "200")
        before = {m: hashlib.sha256(Path(s["path"]).read_bytes()).hexdigest()
                  for m, s in self.catalog.sources.items()}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ledger.json"
            ledger = self.catalog.write_ledger(path)
            raw = path.read_bytes()
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
            self.assertNotIn(b"\r\n", raw)
            self.assertLess(len(raw), 150000)
            self.assertEqual(json.loads(raw), ledger)
        self.assertEqual(before, {m: hashlib.sha256(Path(s["path"]).read_bytes()).hexdigest()
                                  for m, s in self.catalog.sources.items()})

    def test_runtime_overlay_retains_candidate_scope_and_separates_raw_unique_counts(self):
        runtime = GameCatalog(RUNTIME_MANIFEST)
        summary = runtime.summary()
        self.assertEqual(summary["counts"]["cards"], 477)
        self.assertEqual(summary["counts"]["skills"], 4333)
        self.assertEqual(summary["counts"]["distinct_skill_ids"], 4332)
        self.assertEqual(summary["counts"]["prototypes"], 126)
        self.assertEqual(summary["resource_origins"], {"base_apk": 24, "observed_app_resource_cache": 28})
        self.assertEqual(summary["scope"]["release"], "0.43.3.18")
        self.assertEqual(summary["domain"], "observed_cache_candidate")
        self.assertFalse(summary["scope"]["effective_search_path_verified"])
        self.assertFalse(summary["scope"]["server_equivalence_verified"])
        self.assertEqual(len(runtime.skill_records), 4333)
        self.assertEqual(len(runtime.skills), 4332)
        # The baseline evidence and ledger retain their original interpretation.
        self.assertEqual(self.catalog.summary(), json.loads(Path("models/game-catalog-0433.json").read_text(encoding="utf-8")))

    def test_duplicate_skill_nodes_are_preserved_and_only_resolved_by_scoped_native_proof(self):
        unresolved = GameCatalog(RUNTIME_MANIFEST, duplicate_resolution_evidence=None)
        raw = unresolved.skill("900")
        self.assertTrue(raw["ambiguous"])
        self.assertIsNone(raw["prototype"])
        self.assertEqual([r["attributes"]["Prototype"] for r in raw["variants"]], ["58", "66"])
        runtime = GameCatalog(RUNTIME_MANIFEST)
        row = runtime.skill("900")
        self.assertFalse(row["ambiguous"])
        self.assertEqual(row["prototype"], "58")
        self.assertEqual(row["params"], {"param1": "50", "param2": "1", "param3": "0", "param4": "0"})
        self.assertEqual(len(row["variants"]), 2)
        self.assertEqual(row["duplicate_resolution"]["selected_source_order"], 1)
        self.assertEqual(row["duplicate_resolution"]["shadowed_source_orders"], [2])
        self.assertFalse(row["duplicate_resolution"]["effective_runtime_search_path_verified"])
        self.assertEqual(runtime.summary()["counts"]["shadowed_raw_skill_records"], 1)

    def test_native_duplicate_key_resolution_rejects_a_different_manifest_scope(self):
        evidence = json.loads(DEFAULT_KEY_RESOLUTION.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory(prefix=".catalog-test-", dir=".") as temp:
            path = Path(temp) / "wrong-resolution.json"
            evidence["cache_manifest_sha256"] = "0" * 64
            path.write_text(json.dumps(evidence), encoding="utf-8")
            with self.assertRaisesRegex(GameCatalogError, "resolution scope mismatch"):
                GameCatalog(RUNTIME_MANIFEST, duplicate_resolution_evidence=path.resolve())


if __name__ == "__main__":
    unittest.main()
