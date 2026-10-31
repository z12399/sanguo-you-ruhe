import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from sanguo.roster_model import (
    CLAIM_FILES, ENEMY, INSPECTIONS, PLAYER, SUMMONS, RosterModelError,
    apply_variant, build_caozhi_scenario, write_caozhi_scenario, make_status_ablation,
)


class RosterModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenario = build_caozhi_scenario()

    def test_fixed_cultivation_and_boss_hud_domains_remain_distinct(self):
        model = self.scenario
        self.assertEqual(model["cards"]["tongyuan"]["attack"], 1189)
        self.assertEqual(model["cards"]["mo_caozhi"]["hp"], 1000000000)
        self.assertEqual(model["sides"]["enemy"]["wall_hp"], 9999999)
        self.assertEqual(len(model["sides"]["player"]["deck"]), 6)
        self.assertEqual(model["domain"], "hypothesis")

    def test_source_coefficients_are_not_historical_mistranscriptions(self):
        skills = [s for c in self.scenario["cards"].values() for s in c["skills"]]
        bamen = [s for s in skills if s["source_claim_id"] == PLAYER + "xushu-bamen-text"]
        self.assertEqual({s["effect"]["chance"] for s in bamen}, {"1"})
        lijian = next(s for s in skills if s["source_claim_id"] == ENEMY + "mo-caozhi-lijian-text")
        self.assertEqual(lijian["effect"]["chance"], "0.6")

    def test_new_source_panel_value_is_compiled_instead_of_hardcoded(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "claims").mkdir()
            for name in CLAIM_FILES:
                data = json.loads((Path("data/claims") / name).read_text(encoding="utf-8"))
                if name == "boss-owned-player-20261031.json":
                    claim = next(r for r in data["records"] if r["id"] == PLAYER + "tongyuan-panel")
                    claim["value"]["sword_icon_value"] = 1234
                (root / "claims" / name).write_bytes(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            self.assertEqual(build_caozhi_scenario(root)["cards"]["tongyuan"]["attack"], 1234)

    def test_missing_or_unreported_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "claims").mkdir()
            for name in CLAIM_FILES:
                data = json.loads((Path("data/claims") / name).read_text(encoding="utf-8"))
                if name == "boss-owned-player-20261031.json":
                    claim = next(r for r in data["records"] if r["id"] == PLAYER + "tongyuan-panel")
                    claim.update(status="Unknown", value=None)
                (root / "claims" / name).write_bytes(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            with self.assertRaises(RosterModelError):
                build_caozhi_scenario(root)

    def test_summon_birth_candidates_exclude_observed_damage_and_auras(self):
        model = self.scenario
        expected = {"hubaoqi": (1145, 13487), "dianwei": (1300, 11350),
                    "qingzhoubing": (482, 5400), "zhanghe": (2393, 9300),
                    "xiahouba": (2253, 10570), "zhuge_liang": (580, 5880)}
        for name, stats in expected.items():
            card = model["cards"][name]
            self.assertEqual((card["attack"], card["hp"]), stats)
            self.assertEqual(card["birth_values"]["status"], "Inferred")
            self.assertTrue(card["birth_definition_source"]["no_aura_included"])
            self.assertFalse(card["unmodified_base_values_confirmed"])
        self.assertEqual(model["cards"]["hubaoqi"]["birth_definition_source"]["source_level"], 200)
        self.assertEqual(model["cards"]["qingzhoubing"]["birth_definition_source"]["effective_star"], 3)
        self.assertEqual(model["cards"]["xiahouba"]["birth_definition_source"]["effective_star"], 4)
        self.assertEqual(model["cards"]["xiahouba"]["observed_panel"]["side"], "friendly")
        self.assertIn("xiahouba_cross_scope_skill_candidate", {a["id"] for a in model["assumptions"]})
        self.assertNotIn("summon_observed_current_proxy", {a["id"] for a in model["assumptions"]})

    def test_native_skill_priorities_are_bound_without_claiming_official_card_ids(self):
        skills = [s for c in self.scenario["cards"].values() for s in c["skills"]]
        qisha = next(s for s in skills if s["source_claim_id"] == PLAYER + "wenyang-qisha-text")
        fake_die = next(s for s in skills if "1660" in s["id"])
        shensu = next(s for s in skills if s["source_claim_id"] == PLAYER + "xushu-shensu-text")
        self.assertEqual(shensu["definition_source"]["prototype"], 62)
        self.assertEqual(shensu["priority"], 0)
        self.assertEqual(qisha["definition_source"]["component_skills"][0]["relation"], "footer_effect_candidate")
        self.assertEqual(fake_die["priority"], -500)
        self.assertEqual(fake_die["definition_source"]["prototype"], 338)
        coverage = self.scenario["coverage"]["native_priority_bindings"]
        self.assertEqual(coverage["bound_rows"], len(skills))
        self.assertFalse(coverage["unbound_rows"])
        self.assertEqual(coverage["composite_mixed_priority_rows"], ["tongyuan.tongyuan-qiangsheng-text.modifier"])
        self.assertFalse(self.scenario["cards"]["tongyuan"]["packaged_template_candidate"]["official_ui_id_confirmed"])

    def test_summon_birth_formula_uses_owner_level_not_legacy_param4(self):
        # A changed owner panel must flow through the source-level formula.
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "claims").mkdir()
            for name in CLAIM_FILES:
                data = json.loads((Path("data/claims") / name).read_text(encoding="utf-8"))
                if name == "boss-owned-enemy-20261031.json":
                    claim = next(r for r in data["records"] if r["id"] == ENEMY + "caozhen-panel")
                    claim["value"]["displayed_level"] = "201"
                (root / "claims" / name).write_bytes(json.dumps(data, ensure_ascii=False).encode("utf-8"))
            horse = build_caozhi_scenario(root)["cards"]["hubaoqi"]
            self.assertEqual(horse["attack"], 1150)
            self.assertEqual(horse["hp"], 13550)
            self.assertEqual(horse["birth_definition_source"]["summon_parameters"]["param4"], "60")

    def test_copy_revive_and_return_keep_different_operations(self):
        cards = self.scenario["cards"]
        copy_ops = [s["effect"]["op"] for s in cards["zuoci"]["skills"]]
        self.assertIn("copy_card", copy_ops)
        self.assertIn("copy_stats", copy_ops)
        self.assertIn("return_to_hand", copy_ops)
        self.assertIn("revive", [s["effect"]["op"] for s in cards["xushu"]["skills"]])

    def test_native_identified_hidden_skill_is_executed_and_raw_is_preserved(self):
        skills = self.scenario["cards"]["zhuge_liang"]["skills"]
        item = next(x for x in skills if "1660" in x["id"])
        self.assertEqual(item["effect"]["op"], "prevent_death")
        self.assertEqual(item["effect"]["heal"], 200)
        self.assertEqual(item["definition_source"]["raw_skill"]["params"]["param1"], "200")
        self.assertEqual(item["definition_source"]["raw_skill"]["attributes"]["Description"], "")
        self.assertNotIn("packaged.skill1660.prototype338", {x["id"] for x in self.scenario["unresolved_semantics"]})
        self.assertFalse(self.scenario["coverage"]["complete_calibrated_game_model"])

    def test_hypothesis_variants_modify_execution_inputs_and_preserve_original(self):
        original = copy.deepcopy(self.scenario)
        changed = apply_variant(self.scenario, "observed_current_as_birth_ablation")
        self.assertEqual(changed["cards"]["qingzhoubing"]["hp"], 64)
        self.assertEqual(changed["cards"]["hubaoqi"]["hp"], 14487)
        self.assertEqual(self.scenario, original)
        changed = apply_variant(self.scenario, "skill_tie_reverse")
        self.assertEqual(changed["rules"]["skill_tie_order"], "reverse")
        for removed in ("chain_x3", "pojun_max_hp", "pojun_self_hp_ablation", "qingzhou_hp_6400"):
            with self.assertRaises(RosterModelError): apply_variant(self.scenario, removed)
        with self.assertRaises(RosterModelError):
            apply_variant(self.scenario, "not-a-variant")

    def test_native_percent_damage_and_hidden_defence_are_distinct_from_flat_damage(self):
        cards = self.scenario["cards"]
        pojun = next(s for s in cards["lvbu"]["skills"] if s["source_claim_id"] == PLAYER + "lvbu-pojun-text")
        self.assertEqual(pojun["effect"]["amount"]["stat"], "target.max_hp")
        self.assertEqual(pojun["effect"]["percent_coefficient"], "0.2")
        body = next(s for s in cards["mo_caozhi"]["skills"] if "magic_body" in s["id"])
        self.assertEqual(body["effect"]["percent_damage_cap_base"], 7000)
        self.assertIn("devour", body["effect"]["status_immunities"])
        self.assertEqual(self.scenario["rules"]["hand_limit"], 5)

    def test_native_immunity_exists_at_construction_before_entry_actions(self):
        cards = self.scenario["cards"]
        for template, kind in [("tongyuan", "haoqi"), ("zuoci", "haoqi"), ("dianwei", "tiangang")]:
            self.assertEqual(cards[template]["initial_statuses"], [kind])
            marker = next(s for s in cards[template]["skills"]
                          if s["effect"].get("op") == "status" and s["effect"].get("kind") == kind)
            self.assertEqual(marker["trigger"], "constructor")
            self.assertTrue(marker["initialization_only"])
            self.assertTrue(marker["id"].endswith(".constructor"))
            self.assertIn("prototype", marker["definition_source"])
        self.assertEqual(self.scenario["coverage"]["translated_skill_rows"], 65)

    def test_native_chain_and_devour_caps_do_not_retain_disproved_guesses(self):
        cards = self.scenario["cards"]
        chain = next(s["effect"] for s in cards["mo_caozhi"]["skills"] if s["effect"]["op"] == "chain_damage")
        self.assertEqual(chain["chain_mode"], "linear_increment")
        self.assertEqual(chain["chain_increment"], "3")
        self.assertNotIn("multiplier", chain)
        for card, cap in [("tongyuan", 5), ("wenyang", 99)]:
            devour = next(s["effect"] for s in cards[card]["skills"] if s["effect"]["op"] == "devour")
            self.assertEqual(devour["gain_cap_mode"], "per_gain")
            self.assertEqual(devour["cap_parameter"], cap)

    def test_entry_aura_devour_one_step_matches_real_panel_without_claiming_full_calibration(self):
        example = self.scenario["calibration_examples"][0]
        self.assertTrue(example["prediction_matches_observed"])
        self.assertEqual(example["prediction_from_current_panel_inputs"], {"attack": 5270, "hp": 22256})
        self.assertEqual(example["status"], "Inferred")
        self.assertFalse(self.scenario["coverage"]["complete_calibrated_game_model"])

    def test_ablation_actually_disables_status_effects_without_changing_base(self):
        original = copy.deepcopy(self.scenario)
        changed = make_status_ablation(self.scenario)
        self.assertEqual(self.scenario, original)
        self.assertTrue(all(r["mode"] == "inactive_ablation" for r in changed["semantic_resolutions"].values()))
        leafs = []
        def visit(e):
            leafs.append(e)
            for child in e.get("effects", []): visit(child)
        for c in changed["cards"].values():
            self.assertFalse(set(c.get("initial_statuses", [])) & {"haoqi", "tiangang"})
            for s in c["skills"]: visit(s["effect"])
        self.assertFalse(any(e.get("op") == "status" and e.get("kind") in {"haoqi", "tiangang"} for e in leafs))
        self.assertTrue(any(e.get("op") == "noop" and e.get("assumption_id") == "inactive_ablation_haoqi_tiangang" for e in leafs))

    def test_compiler_preserves_formal_source_bytes_and_emits_utf8_lf(self):
        paths = [Path("data/claims") / n for n in CLAIM_FILES]
        before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "model.json"
            model = write_caozhi_scenario(target)
            data = target.read_bytes()
            self.assertFalse(data.startswith(b"\xef\xbb\xbf"))
            self.assertNotIn(b"\r\n", data)
            self.assertEqual(json.loads(data), model)
        self.assertEqual(before, [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])


if __name__ == "__main__":
    unittest.main()
