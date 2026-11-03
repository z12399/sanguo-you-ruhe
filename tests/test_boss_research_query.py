"""Failure-oriented checks for portable research data, not a second battle model."""
import copy
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("boss_research_query", ROOT / "tools/boss_research_query.py")
QUERY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(QUERY)


class BossResearchQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = QUERY.load_index()

    def changed(self, mutate):
        index = copy.deepcopy(self.index)
        mutate(index)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "index.json"
            path.write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
            return QUERY.load_index(path, ROOT)

    def test_portable_without_outputs_or_native_and_CP_is_exact_seed_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            files = [QUERY.DEFAULT_INDEX, "tools/boss_research_query.py"] + [r["file"] for r in self.index["sources"].values()]
            for name in files:
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, root / name)
            self.assertFalse((root / "outputs").exists())
            run = subprocess.run([sys.executable, str(root / "tools/boss_research_query.py"), "--json", "target", "1005"], cwd=root, capture_output=True, text=True, encoding="utf-8", check=True)
            answer = json.loads(run.stdout)
            row = answer["records"]["1005.validation.H3"]
            self.assertEqual(row["sample"]["summary"]["n"], 32)
            self.assertEqual(row["native_observation_coverage"]["normal_full_CP_seeds"], [7411])
            self.assertEqual(len(row["native_observation_coverage"]["fast_only_seeds"]), 31)
            self.assertFalse(row["native_observation_coverage"]["all_tested_seeds_have_full_CP"])

    def test_source_drift_and_nonportable_source_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for ref in self.index["sources"].values():
                (root / ref["file"]).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / ref["file"], root / ref["file"])
            target = root / self.index["sources"]["saturday_result"]["file"]
            target.write_bytes(target.read_bytes() + b" ")
            with self.assertRaisesRegex(QUERY.ResearchError, "來源漂移"):
                QUERY.read_sources(self.index, root)
        with self.assertRaisesRegex(QUERY.ResearchError, "來源只允許"):
            self.changed(lambda i: i["sources"]["saturday_result"].update(file="outputs/private-summary.json"))

    def test_missing_pointer_or_wrong_target_cannot_reuse_a_numeric_result(self):
        with self.assertRaisesRegex(QUERY.ResearchError, "JSON pointer不存在"):
            self.changed(lambda i: i["configurations"]["saturday_H3"]["origin"].update(pointer="/proposed_lineups/999/details"))
        with self.assertRaises(QUERY.ResearchError):
            self.changed(lambda i: i["records"]["1005.validation.H3"].update(target_id="1015"))

    def test_score_unit_denominator_and_native_turn_are_not_damage_aliases(self):
        for field, wrong in [("quantity", "server_score"), ("unit", "points"), ("denominator", 100), ("object", "all_enemies")]:
            with self.subTest(field=field), self.assertRaisesRegex(QUERY.ResearchError, "度量"):
                self.changed(lambda i: i["records"]["1005.validation.H3"]["measure"].update({field: wrong}))
        with self.assertRaises(QUERY.ResearchError):
            self.changed(lambda i: i["records"]["1005.validation.H3"]["sample"].update(end_UI_rounds=[80] * 32))

    def test_seed_pairing_and_selected_CP_cannot_be_laundered_into_new_samples(self):
        mutations = [
            lambda i: i["records"]["1005.validation.H3"].update(pairing_id=i["records"]["1015.validation.H1"]["pairing_id"]),
            lambda i: i["records"]["1005.screening.H3"].update(phase="validation"),
            lambda i: i["records"]["1005.validation.H3"]["sample"].update(seeds=[7400] * 32),
            lambda i: i["selected_replays"]["1005.H3.seed7411"]["observation"].update(extra_independent_samples=1),
            lambda i: i["selected_replays"]["1005.H3.seed7411"].update(record_id="1015.validation.H1"),
        ]
        for mutate in mutations:
            with self.subTest(mutation=mutations.index(mutate)), self.assertRaises(QUERY.ResearchError):
                self.changed(mutate)

    def test_card_alias_is_not_CardID_and_hypotheses_do_not_overwrite_observed(self):
        alias = QUERY.card_query(self.index, "card212")
        self.assertTrue(alias["uses"])
        self.assertTrue(all(u["tested"]["card_id"] == 35 for u in alias["uses"]))
        self.assertTrue(all(u["tested"]["card_id"] == 212 for u in QUERY.card_query(self.index, "CardID:212")["uses"]))
        with self.assertRaisesRegex(QUERY.ResearchError, "裸數字"):
            QUERY.card_query(self.index, "35")
        fazheng = QUERY.card_query(self.index, "card161")
        self.assertEqual({u["tested"]["stars"] for u in fazheng["uses"]}, {4, 5})
        self.assertEqual({u["observed"]["stars"] for u in fazheng["uses"]}, {4})
        self.assertTrue(all(u["team_metric_is_not_individual_card_contribution"] for u in fazheng["uses"]))

    def test_unknown_target_results_are_null_and_monday_remains_fixed(self):
        self.assertEqual(set(self.index["targets"]), QUERY.TARGETS)
        for target in ("1000", "1010"):
            answer = QUERY.target_query(self.index, target)
            self.assertEqual(answer["target"]["status"], "user-fixed")
            self.assertIsNone(answer["target"]["current_round_result"])
            self.assertEqual(answer["records"], {})
        self.assertIsNone(QUERY.target_query(self.index, "1011")["target"]["current_round_result"])


if __name__ == "__main__":
    unittest.main()
