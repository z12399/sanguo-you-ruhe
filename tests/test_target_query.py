"""Pure target navigation tests using the declared, portable source closure."""

from contextlib import contextmanager, redirect_stdout
from copy import deepcopy
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
TARGET_SOURCE_ROOT = ROOT
sys.path.insert(0, str(ROOT / "src"))
from sanguo import query as cli
from sanguo.application_query import ApplicationQuery
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.native_evidence import NativeEvidenceError, verified_bytes
from sanguo.target_query import BINDING, TargetQuery


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def reference(root, relative):
    raw = (root / relative).read_bytes()
    return {"file": relative, "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def references(value):
    if isinstance(value, dict):
        if set(value) == {"file", "bytes", "sha256"}:
            yield value
        else:
            for item in value.values():
                yield from references(item)
    elif isinstance(value, list):
        for item in value:
            yield from references(item)


def copy_declared_fixture(source, destination):
    """Follow only binding/index and legacy implementation pins, never payload refs."""
    binding = read(source / BINDING)
    index = json.loads(verified_bytes(source, binding["index"]))
    legacy = json.loads(verified_bytes(source, binding["legacy_application_binding"]))
    refs = [reference(source, BINDING), *references(binding), *references(index),
            *legacy["implementation_sources"]]
    # The extension registry/root receipts declare additional public dependencies.
    # Follow only these schema fields; never recurse into original local/raw refs.
    extension = index["mechanism_extensions"]["registry"]
    registry = json.loads(verified_bytes(source, extension))
    refs.extend(registry["manifests"])
    for manifest_ref in registry["manifests"]:
        manifest = json.loads(verified_bytes(source, manifest_ref))
        refs.extend(references(manifest))
    for root_ref in binding["mechanism_extension_trust"]["root_adoptions"]:
        adoption = json.loads(verified_bytes(source, root_ref))
        refs.extend([adoption["peer_review"], adoption["preregistration"]])
    for ref in refs:
        raw = verified_bytes(source, ref)
        target = destination / ref["file"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    # The real CLI imports the unchanged application facade lazily used by old kinds.
    # Copy Python sources, without copying configuration payloads or native libraries.
    for path in (source / "src/sanguo").glob("*.py"):
        target = destination / "src/sanguo" / path.name
        if not target.exists():
            shutil.copyfile(path, target)


class TargetQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.query = TargetQuery(TARGET_SOURCE_ROOT)

    def ask(self, config_id, profile="runtime_candidate"):
        return self.query.query(config_id, manifest=self.query.profiles[profile]["file"])["result"]

    @contextmanager
    def fixture(self, edit=None, rebind=True):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            copy_declared_fixture(TARGET_SOURCE_ROOT, root)
            binding = read(root / BINDING)
            index_path = binding["index"]["file"]
            index = read(root / index_path)
            if edit is not None:
                edit(root, index)
                write(root / index_path, index)
                if rebind:
                    binding["index"] = reference(root, index_path)
                    write(root / BINDING, binding)
            yield root

    def test_fourteen_targets_keep_formal_and_conditional_domains_separate(self):
        answers = [self.ask(row["config_id"]) for row in self.query.ledger["targets"]]
        self.assertEqual(len({a["identity"]["target_key"] for a in answers}), 14)
        self.assertEqual(sum(a["coverage"]["conditional_reproducible_any_profile"] for a in answers), 14)
        self.assertFalse(any(a["coverage"]["formal_input_accepted"] for a in answers))
        previous = read(ROOT / self.query.index["successor"]["predecessor_index"]["file"])
        self.assertEqual(previous["counts"], {"formal": 0, "conditional": 3, "total": 14})
        self.assertEqual(self.query.index["cases"][:21], previous["cases"])
        base_ref = self.query.binding["mechanism_extension_trust"]["base"]["index"]
        base = json.loads(verified_bytes(ROOT, base_ref))
        self.assertEqual(len(base["cases"]), 32)
        self.assertEqual(self.query.index["cases"][:32], base["cases"])
        self.assertEqual(len(self.query.index["cases"]), 32 + len(self.query.mechanism_measurements))
        historical_prepared = []
        for answer in answers:
            self.assertEqual(answer["coverage"]["global_any_declared_profile"], {"formal": 0, "conditional": 14, "total": 14})
            self.assertTrue(answer["input_gaps"])
            self.assertEqual(answer["scenario_state"], "reviewed_case_indexed")
            for case in answer["cases"]:
                if case["execution_status"] == "prepared_not_executed":
                    historical_prepared.append(case["case_id"])
                    self.assertIsNotNone(case["scenario"]["value"])
                    self.assertEqual(case["known_primary_quantity_semantics"], "Unknown")
                    for field in ["D_t", "known_primary", "conditional_points", "server_score"]:
                        self.assertIsNone(case[field]["value"])
                elif case["execution_status"] == "reviewed_main_full_CP":
                    self.assertIsNotNone(case["D_t"]["value"])
                    self.assertIsNotNone(case["acceptance"]["value"])
        self.assertEqual(len(historical_prepared), 11)

    def test_reviewed_case_quantities_scopes_and_current_stoploss(self):
        answer = self.ask(1100)
        cases = {c["case_id"]: c for c in answer["cases"]}
        self.assertEqual([c["known_primary"]["value"] for c in answer["cases"]], [34347, 46893, 7520, 9341, None])
        self.assertEqual(cases["guild1100-attack-pair"]["comparison_scope"], "partial_chain_probe")
        self.assertEqual(len(cases["guild1100-attack-pair"]["lineup"]["value"]), 2)
        self.assertEqual(len(cases["guild1100-jiaxu-triplet"]["lineup"]["value"]), 3)
        self.assertIsNone(cases["guild1100-percent-source"]["D_t"]["value"])
        self.assertEqual(cases["guild1100-percent-source"]["known_primary_quantity_semantics"], "Unknown")
        self.assertTrue(all(c["server_score"]["value"] is None for c in answer["cases"]))
        self.assertTrue(all(c["known_primary_quantity_semantics"] == "known_primary_settled_candidate_not_certified_gross"
                            for c in answer["cases"] if c["execution_status"] == "reviewed_main_full_CP"))
        self.assertFalse(answer["current_decision"]["value"]["D2_observed"])
        self.assertFalse(answer["current_decision"]["value"]["new_criterion_retroactively_preregistered"])

    def test_mainline_uses_declared_six_card_override_and_saved_curve(self):
        mainline = [c for c in self.ask(1101)["cases"] if c["scenario_role"] == "base_plus_declared_lineup_override"]
        self.assertEqual(len(mainline), 3)
        for case, expected in zip(mainline, [370558, 385004, 379810]):
            self.assertEqual(case["scenario"]["value"]["lineup"], ["card1", "card2"])
            self.assertEqual(len(set(case["lineup"]["value"])), 6)
            self.assertEqual(case["known_primary"]["value"], expected)
            self.assertEqual(len(case["D_t"]["value"]), 41)
            self.assertEqual(case["D_t"]["value"][-1]["known_settled_candidate_cumulative"], expected)

    def test_selected_profile_cannot_borrow_runtime_reviewed_cases(self):
        answer = self.ask(1100, "packaged")
        self.assertTrue(answer["coverage"]["conditional_reproducible_any_profile"])
        self.assertFalse(answer["coverage"]["selected_profile_has_reviewed_case"])
        self.assertTrue(all(not c["applicable_to_selected_manifest"] for c in answer["cases"]))
        self.assertNotEqual(self.ask(1001)["identity"]["raw_name"], self.ask(1001, "packaged")["identity"]["raw_name"])
        with self.assertRaisesRegex(NativeEvidenceError, "unsupported_target_manifest"):
            self.query.query(1100, manifest="models/not-a-declared-profile.json")

    def test_rebound_profiles_cannot_swap_named_ledger_manifest_pairs(self):
        def edit(root, index):
            a, b = index["profiles"]
            a["manifest"], b["manifest"] = b["manifest"], a["manifest"]
        with self.fixture(edit) as root:
            with self.assertRaisesRegex(NativeEvidenceError, "mechanism_base_field_changed:profiles"):
                TargetQuery(root)

    def test_rebound_partial_probe_cannot_be_relabelled_full_six(self):
        def edit(root, index):
            next(c for c in index["cases"] if c["case_id"] == "guild1100-attack-pair")["comparison_scope"] = "complete_six_card_comparison"
        with self.fixture(edit) as root:
            with self.assertRaisesRegex(NativeEvidenceError, "mechanism_case_prefix_or_projection_changed"):
                TargetQuery(root)

    def test_rebound_scope_requires_unique_lineup_and_consistent_kind(self):
        def duplicate(root, index):
            path = "models/test-duplicate-lineup.json"
            write(root / path, {"lineup": ["card47"] * 6})
            index["cases"][0]["slots"]["lineup"] = {"selection": {"source": reference(root, path), "pointer": "/lineup"}}
        def wrong_scope(root, index):
            next(c for c in index["cases"] if c["kind"] == "source_analysis")["comparison_scope"] = "complete_six_card_comparison"
        for edit, reason in [(duplicate, "mechanism_case_prefix_or_projection_changed"), (wrong_scope, "mechanism_case_prefix_or_projection_changed")]:
            with self.subTest(reason=reason), self.fixture(edit) as root:
                with self.assertRaisesRegex(NativeEvidenceError, reason):
                    TargetQuery(root)

    def test_real_hash_pointer_and_exact_reference_guards(self):
        edits = [
            (lambda r, x: x["limits"].append("changed without binding"), False, "source_fingerprint_mismatch"),
            (lambda r, x: x["cases"][0]["slots"]["D_t"]["selection"].update(pointer="/missing"), True, "mechanism_case_prefix_or_projection_changed"),
            (lambda r, x: x["cases"][0]["slots"]["D_t"]["selection"]["source"].update(pointer="/rows"), True, "mechanism_case_prefix_or_projection_changed"),
            (lambda r, x: x["cases"][0]["slots"]["D_t"]["selection"]["source"].update(file="outputs/forbidden.json"), True, "mechanism_case_prefix_or_projection_changed"),
        ]
        for edit, rebind, reason in edits:
            with self.subTest(reason=reason), self.fixture(edit, rebind) as root:
                with self.assertRaisesRegex(NativeEvidenceError, reason):
                    TargetQuery(root)

    def test_unknown_quantity_cannot_be_zero_or_observed_semantics(self):
        def zero(root, index):
            case = next(c for c in index["cases"] if c["kind"] == "source_analysis")
            case["slots"]["known_primary"] = {"status": "Unknown", "value": 0, "reason": "not measured"}
        def wrong_semantics(root, index):
            index["cases"][0]["known_primary_quantity_semantics"] = "actual_available_HP_damage"
        for edit, reason in [(zero, "mechanism_case_prefix_or_projection_changed"), (wrong_semantics, "mechanism_case_prefix_or_projection_changed")]:
            with self.subTest(reason=reason), self.fixture(edit) as root:
                with self.assertRaisesRegex(NativeEvidenceError, reason):
                    TargetQuery(root)

    def test_reviewed_mechanism_cases_keep_explicit_epochs_prereg_and_domains(self):
        for case_id, metadata in self.query.mechanism_measurements.items():
            root_ref = metadata["root_selection"]["source"]
            adoption = json.loads(verified_bytes(ROOT, root_ref))
            expected = next(row for row in adoption["cases"] if row["case_id"] == case_id)
            config_id = int(expected["target_key"].split(":")[1])
            case = next(row for row in self.ask(config_id)["cases"] if row["case_id"] == case_id)
            self.assertEqual(case["known_primary"]["value"], expected["known_primary"])
            self.assertEqual(case["cost"]["value"], expected["frozen_cost"])
            self.assertEqual(case["lineup"]["value"], expected["frozen_lineup"])
            self.assertEqual(case["conditional_points"]["value"], expected["conditional_points"])
            self.assertEqual(case["execution_epoch"]["source"]["source"], adoption["execution_binding"])
            self.assertEqual(case["accepted_measurement_scope"]["BASE"]["count"], expected["BASE_calls"])
            self.assertEqual(case["preregistration"]["value"], json.loads(verified_bytes(ROOT, adoption["preregistration"])))
            self.assertIsNone(case["server_score"]["value"])
            self.assertIsNone(case["accepted_measurement_scope"]["secondary_attribution"]["donor_identity"])

    def test_cli_strict_identifier_star_and_portable_real_module(self):
        with self.fixture() as root:
            with patch.object(cli, "ROOT", root):
                for args, code in [(["target", "1100"], 0), (["target", "01100"], 2),
                                   (["target", "1100", "--star", "5"], 2), (["target", "9999"], 2)]:
                    with self.subTest(args=args):
                        stream = io.StringIO()
                        with redirect_stdout(stream):
                            self.assertEqual(cli.main(args), code)
                        self.assertFalse(json.loads(stream.getvalue())["formal_status_modified"])
            env = dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
            run = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "sanguo.query", "target", "1100"],
                                 cwd=root, env=env, capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr.decode("utf-8"))
            self.assertEqual(json.loads(run.stdout)["result"]["cases"][3]["known_primary"]["value"], 9341)
        for value in ["01100", "-1", "1.0", "+1100", " 1100", 0, True, 1 << 31]:
            with self.subTest(value=value), self.assertRaises(NativeEvidenceError):
                self.ask(value)


class LegacyQueryTests(unittest.TestCase):
    def test_original_nine_kind_answers_remain_exact(self):
        baseline = ApplicationQuery(GameCatalog(RUNTIME_MANIFEST, repo_root=ROOT), ROOT,
                                    "models/observed-player-inputs-bindings-20261101-v6.json")
        requests = [("card", 38, {"star": 5}), ("skill", 7006, {}), ("rule", "rule:victory", {}),
                    ("prototype", 235, {}), ("player_constraints", "standard", {}), ("ui_round", 11, {}),
                    ("status", "unbound", {}), ("name", "unbound", {}), ("enemy", "encounter:missing", {})]
        with patch.object(cli, "ROOT", ROOT):
            for kind, identifier, kwargs in requests:
                with self.subTest(kind=kind):
                    expected = baseline.query(kind, identifier, **kwargs)
                    args = [kind, str(identifier)] + (["--star", "5"] if kwargs else [])
                    stream = io.StringIO()
                    with redirect_stdout(stream):
                        self.assertEqual(cli.main(args), 0)
                    self.assertEqual(json.loads(stream.getvalue()), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
