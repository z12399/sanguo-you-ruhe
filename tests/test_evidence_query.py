"""Pure evidence/identity regression. No native executor or account needed."""

from copy import deepcopy
from hashlib import sha256
import json
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
from sanguo.data import load_dataset
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.native_evidence import NativeEvidenceError, NativeEvidenceLayer, strict_json
from sanguo.query_facade import GameQuery
from sanguo import query as query_cli

MODEL = "models/native-rule-subclauses-0433-20261101-v1.json"
BINDINGS = "models/native-query-bindings-20261101-v1.json"


class QueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (ROOT / "outputs").mkdir(exist_ok=True)
        cls.data_hashes = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                           for p in (ROOT / "data").rglob("*.json")}
        cls.catalog = GameCatalog(RUNTIME_MANIFEST, repo_root=ROOT)
        cls.base = GameCatalog("evidence/client-resources/game-google-0.43.3/manifest.json", repo_root=ROOT)
        cls.query = GameQuery(cls.catalog, ROOT, BINDINGS)
        cls.base_query = GameQuery(cls.base, ROOT, BINDINGS)
        cls.model = json.loads((ROOT / MODEL).read_bytes())

    @classmethod
    def tearDownClass(cls):
        after = {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                 for p in (ROOT / "data").rglob("*.json")}
        if cls.data_hashes != after:
            raise AssertionError("formal data changed during pure queries")

    def mutated_model_rejected(self, mutate):
        value = deepcopy(self.model)
        mutate(value)
        # Expected-invalid test inputs are reproducible from this test source.
        with tempfile.NamedTemporaryFile(dir=ROOT / "outputs", suffix=".json", delete=False) as stream:
            path = Path(stream.name)
            stream.write(json.dumps(value, ensure_ascii=False).encode("utf-8"))
        try:
            with self.assertRaises(NativeEvidenceError):
                NativeEvidenceLayer(ROOT, path.relative_to(ROOT).as_posix(),
                    configuration_manifest_sha256=self.catalog.provenance["manifest_sha256"])
        finally:
            path.unlink()

    def test_formal_unknown_does_not_change(self):
        dataset = load_dataset(ROOT / "data")
        self.assertEqual(len(dataset["rules"]), 29)
        self.assertTrue(all(r["status"] == "Unknown" and r["value"] is None for r in dataset["rules"]))
        answer = self.query.query("rule", "rule:victory")["result"]
        self.assertEqual(answer["formal"]["status"], "Unknown")
        self.assertIsNone(answer["formal"]["value"])
        self.assertEqual(len(answer["native_subclauses"]), 4)
        self.assertFalse(answer["whole_rule_native_confirmed"])

    def test_source_equal_nine_bounded_subclauses(self):
        layer = self.query.layer
        self.assertEqual(len(layer.subclauses), 9)
        for atom in layer.subclauses.values():
            self.assertEqual(atom["native_status"], "native_confirmed")
            self.assertTrue(atom["not_established"])
            self.assertFalse(atom["scope"]["server_equivalence_verified"])
            self.assertFalse(atom["scope"]["live_effect_validation"])
        card_empty = layer.subclauses["native_clause:cards_empty"]["value"]
        self.assertEqual([r["count"] for r in card_empty["predicate"]["and"]], ["deck", "field", "hand"])

    def test_ui_round_answers_and_boundaries(self):
        self.assertEqual(self.query.query("ui_round", 11)["result"]["value"], 6)
        self.assertEqual(self.query.query("ui_round", 80)["result"]["value"], 40)
        self.assertEqual(self.query.query("ui_round", 0)["result"]["value"], 0)
        self.assertEqual(self.query.query("ui_round", 181)["result"]["status"], "Unknown")
        for bad in [True, 3.0, -1]:
            with self.assertRaises(NativeEvidenceError):
                self.query.query("ui_round", bad)

    def test_no_prototype_wide_semantic_promotion(self):
        known = self.query.query("skill", 2201)["result"]
        self.assertEqual(len(known["native_subclauses"]), 1)
        self.assertEqual(self.query.query("skill", 738)["result"]["native_subclauses"], [])
        self.assertFalse(known["all_effect_branches_validated"])
        self.assertEqual(self.query.query("status", "附身")["result"]["status"], "Unknown")

    def test_card_skill_owned_acquisition_chain(self):
        row = self.query.query("card", 38, star=5)["result"]
        expected = {r["skill_id"] for r in self.catalog.card(38)["skill_groups"]["Skills_5"]}
        self.assertEqual({str(r["skill_id"]) for r in row["skills"]}, expected)
        self.assertEqual(row["owned"]["status"], "observed_client_inventory")
        self.assertIsNone(row["owned"]["current_ownership"])
        self.assertTrue(row["acquisition"]["cached_offer_candidates"])
        self.assertIsNone(row["player_usable"]["value"])
        self.assertFalse(row["hidden_constructor_skin_equipment_skills_complete"])
        self.assertTrue(all("uid" not in r["observed_fields"] for r in row["owned"]["instances"]))

    def test_card_and_cardpiece_not_merged_free_or_current(self):
        row = self.query.query("card", 38)["result"]["acquisition"]
        self.assertEqual({r["reward_kind"] for r in row["cached_offer_candidates"]}, {"Card", "CardPiece"})
        self.assertIsNone(row["free_obtainability"]["value"])
        self.assertIsNone(row["acquired_stars"])
        self.assertTrue(all(r["probability"] is None for r in row["cached_offer_candidates"]))
        offer2 = next(r for r in self.query.acquisition_hint(65)["cached_offer_candidates"]
                      if r["offer_index"] == 2 and r["reward_kind"] == "Card")
        self.assertTrue(offer2["availability"]["expired_derived_from_source"])
        self.assertEqual(offer2["display_rows"], [])

    def test_versioned_ownership_no_name_alias_binding(self):
        row = self.base_query.query("card", 38)["result"]
        self.assertEqual(row["owned"]["status"], "Unknown")
        name = self.query.query("name", "左慈")["result"]
        self.assertEqual({r["card_id"] for r in name["candidates"]}, {64, 732, 736, 737, 738})
        self.assertIsNone(name["selected_CardID"])
        unique = self.query.query("name", "王平")["result"]
        self.assertEqual([r["card_id"] for r in unique["candidates"]], [79])
        self.assertIsNone(unique["selected_CardID"])

    def test_enemy_preserves_identity_not_player_stats(self):
        key = next(k for k, row in self.catalog.encounters.items() if row["cards"])
        enemy = self.query.query("enemy", key)["result"]
        self.assertEqual(enemy["configuration_encounter"], self.catalog.encounter(key))
        self.assertIsNone(enemy["final_runtime_cards"]["value"])
        self.assertIsNone(enemy["complete_encounter_executable"])

    def test_unknown_and_invalid_queries_are_explicit(self):
        for kind, identifier in [("card", 2147483647), ("skill", 2147483647), ("rule", "rule:not_defined")]:
            self.assertEqual(self.query.query(kind, identifier)["result"]["status"], "Unknown")
        for bad in [True, "38", -1, 0]:
            with self.assertRaises(NativeEvidenceError):
                self.query.query("card", bad)
        with self.assertRaises(NativeEvidenceError):
            self.query.query("card", 38, star=6)
        with self.assertRaises(NativeEvidenceError):
            self.query.query("score", 1)

    def test_evidence_value_function_hash_and_scope_tamper_rejected(self):
        self.mutated_model_rejected(lambda m: m["subclauses"][0].update(value={"pretend": "verified"}))
        self.mutated_model_rejected(lambda m: m["subclauses"][0]["evidence"]["source"].update(sha256="0" * 64))
        self.mutated_model_rejected(lambda m: m["subclauses"][0]["supporting_functions"][0]["record"].update(sha256="0" * 64))
        self.mutated_model_rejected(lambda m: m["subclauses"][0]["scope"].update(server_equivalence_verified=True))
        self.mutated_model_rejected(lambda m: m["subclauses"][0].update(skill_ids=[True]))

    def test_unknown_fields_and_duplicate_json_keys_rejected(self):
        self.mutated_model_rejected(lambda m: m["subclauses"][0].update(extra="ignored?"))
        with self.assertRaises(NativeEvidenceError):
            strict_json(b'{"kind":1,"kind":2}')
        with self.assertRaises(NativeEvidenceError):
            strict_json(b'{"x":NaN}')

    def test_cli_returns_real_query_and_rejects_unused_star(self):
        stream = io.StringIO()
        with redirect_stdout(stream):
            status = query_cli.main(["ui_round", "11"])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(stream.getvalue())["result"]["value"], 6)
        stream = io.StringIO()
        with redirect_stdout(stream):
            status = query_cli.main(["skill", "2201", "--star", "5"])
        self.assertEqual(status, 2)
        self.assertEqual(json.loads(stream.getvalue())["status"], "blocked")

    def test_cli_never_overwrites_result_or_formal_data(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "outputs") as directory:
            target = Path(directory) / "answer.json"
            with redirect_stdout(io.StringIO()):
                self.assertEqual(query_cli.main(["ui_round", "11", "--output", str(target)]), 0)
            original = target.read_bytes()
            with redirect_stdout(io.StringIO()):
                self.assertEqual(query_cli.main(["ui_round", "80", "--output", str(target)]), 2)
            self.assertEqual(target.read_bytes(), original)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(query_cli.main(["ui_round", "80", "--output", str(ROOT / "data/rules/core.json")]), 2)


if __name__ == "__main__":
    unittest.main()
