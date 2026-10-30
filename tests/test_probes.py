import copy
import unittest

from sanguo.data import KINDS
from sanguo.formulas import FormulaError
from sanguo.probes import ProbeError, evaluate_formula_claim


def fixture():
    """Artificial arithmetic and sources; no real card facts are defined here."""
    scope = dict(platform="synthetic", release="fixture-1", server="synthetic", mode="synthetic")
    data = {kind: [] for kind in KINDS}
    data["entities"] = [dict(id="skill:test", entity_type="skill", name="人工技能",
                             official_id=None, claims=["claim:formula"], relations=[])]
    data["sources"] = [dict(id="source:test", title="人工公式測試", source_type="test",
                            url=None, locator="tests/test_probes.py", accessed_at="2026-10-30",
                            published_at=None, scope=scope, notes="不是遊戲證據。")]
    data["claims"] = [dict(
        id="claim:formula", subject_id="skill:test", field="initial_damage_expression",
        value={"op": "add", "args": ["35", {"op": "multiply", "args": ["0.25", {"var": "attack"}]}]},
        status="Reported", source_ids=["source:test"], scope=scope, observed_at="2026-10-30",
        verification=dict(method=None, evidence_ids=[]), conflicts_with=[], notes="人工公式。")]
    return data


class ProbeTests(unittest.TestCase):
    def test_selected_formula_calculates_without_upgrading_evidence(self):
        data = fixture()
        before = copy.deepcopy(data)
        result = evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        self.assertEqual(result["value"], "60.00")
        self.assertEqual(result["domain"], "conditional_calculation")
        self.assertEqual(result["status"], "Reported")
        self.assertFalse(result["real_battle_validated"])
        self.assertNotIn("win_rate", result)
        self.assertEqual(result["source_ids"], ["source:test"])
        self.assertEqual(data, before)

    def test_unknown_scope_is_retained_not_promoted_to_current_version(self):
        data = fixture()
        data["claims"][0]["scope"] = dict.fromkeys(("platform", "release", "server", "mode"))
        result = evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        self.assertEqual(len(result["unknown_scope_fields"]), 4)
        self.assertIsNone(result["scope"]["release"])
        self.assertFalse(result["real_battle_validated"])

    def test_source_scope_contradictions_rejected_for_formula_and_dependency(self):
        for key in ("platform", "release", "server", "mode"):
            data = fixture()
            data["sources"][0]["scope"] = dict(data["sources"][0]["scope"], **{key: "other"})
            with self.subTest(key=key), self.assertRaisesRegex(ProbeError, "來源範圍"):
                evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        data = fixture()
        source = copy.deepcopy(data["sources"][0])
        source.update(id="source:other")
        source["scope"]["release"] = "other"
        data["sources"].append(source)
        premise = copy.deepcopy(data["claims"][0])
        premise.update(id="claim:level", field="skill_level", value=5, source_ids=["source:other"])
        data["claims"].append(premise)
        data["claims"][0]["depends_on"] = ["claim:level"]
        with self.assertRaisesRegex(ProbeError, "來源範圍"):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})

    def test_unknown_source_scope_remains_visible_without_filling_it(self):
        data = fixture()
        data["sources"][0]["scope"] = dict.fromkeys(("platform", "release", "server", "mode"))
        result = evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        self.assertEqual(result["scope"]["release"], "fixture-1")
        self.assertIsNone(result["source_scopes"][0]["scope"]["release"])
        self.assertEqual(len(result["source_scopes"][0]["unknown_scope_fields"]), 4)
        self.assertIsNotNone(result["scope_warning"])

    def test_skill_level_dependency_is_exposed_with_original_evidence_status(self):
        data = fixture()
        premise = copy.deepcopy(data["claims"][0])
        premise.update(id="claim:level", field="skill_level", value=5)
        data["claims"].append(premise)
        data["claims"][0]["depends_on"] = ["claim:level"]
        result = evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        self.assertEqual(result["dependencies"], [{"id": "claim:level", "field": "skill_level",
                                                  "value": 5, "status": "Reported", "scope": premise["scope"]}])
        self.assertEqual(result["claim_notes"], "人工公式。")

    def test_snapshot_choice_is_explicit_and_not_latest(self):
        data = fixture()
        newer = copy.deepcopy(data["claims"][0])
        newer.update(id="claim:newer", value="999")
        newer["scope"]["release"] = "fixture-2"
        data["claims"].append(newer)
        old = evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        self.assertEqual(old["value"], "60.00")
        self.assertEqual(old["scope"]["release"], "fixture-1")
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "latest", {"attack": "100"})

    def test_unknown_formula_and_missing_source_rejected(self):
        data = fixture()
        data["claims"][0].update(status="Unknown", value=None, source_ids=[])
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        data = fixture()
        data["claims"][0]["source_ids"] = ["source:missing"]
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})

    def test_reverse_conflict_is_not_silently_ignored(self):
        data = fixture()
        rival = copy.deepcopy(data["claims"][0])
        rival.update(id="claim:rival", value="10", conflicts_with=["claim:formula"])
        data["claims"].append(rival)
        with self.assertRaisesRegex(ProbeError, "衝突"):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})

    def test_unknown_dependency_and_cross_scope_dependency_rejected(self):
        data = fixture()
        premise = copy.deepcopy(data["claims"][0])
        premise.update(id="claim:premise", field="parameter", status="Unknown", value=None, source_ids=[])
        data["claims"].append(premise)
        data["claims"][0]["depends_on"] = ["claim:premise"]
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        premise.update(status="Reported", value="1", source_ids=["source:test"])
        premise["scope"]["release"] = "fixture-2"
        with self.assertRaisesRegex(ProbeError, "範圍不一致"):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})

    def test_missing_float_and_unused_float_inputs_rejected(self):
        data = fixture()
        for variables in ({}, {"attack": 100.0}, {"attack": "100", "typo": 0.5}):
            with self.subTest(variables=variables), self.assertRaises(FormulaError):
                evaluate_formula_claim(data, "claim:formula", variables)

    def test_wrong_field_and_non_skill_subject_rejected(self):
        data = fixture()
        data["claims"][0]["field"] = "chain_damage"
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})
        data = fixture()
        data["entities"][0]["entity_type"] = "general"
        with self.assertRaises(ProbeError):
            evaluate_formula_claim(data, "claim:formula", {"attack": "100"})


if __name__ == "__main__":
    unittest.main()
