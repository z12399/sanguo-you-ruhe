"""Portable, source-bound focused-target lookup. No battle executor is imported."""

from copy import deepcopy
import csv
from hashlib import sha256
import io
import math
from pathlib import Path
import re

from .native_evidence import NativeEvidenceError, local_path, pointer, strict_json, verified_bytes

BINDING = "models/boss-target-query-binding-20261102-v1.json"
IMPLEMENTATIONS = {"src/sanguo/target_query.py", "src/sanguo/query.py",
                   "src/sanguo/native_evidence.py", "src/sanguo/data.py", "src/sanguo/game_catalog.py"}
LEGACY_IMPLEMENTATIONS = {f"src/sanguo/{name}.py" for name in ["manifest_domains", "manifest_readable_query",
    "readable_query", "query_facade", "native_evidence", "readable_ledger", "application_query", "observed_player_inputs"]}
SLOTS = {"scenario", "lineup", "cost", "D_t", "assumptions", "known_primary",
         "conditional_points", "acceptance", "mechanism", "execution_epoch"}
TARGETS = {"GuildBossLevelInfo:1100", "GuildBossLevelInfo:1101"} | {
    f"SpecialBossLevelInfo:{i}" for i in [1000, 1001, 1002, 1003, 1004, 1005, 1010, 1011, 1012, 1013, 1014, 1015]}


def require(ok, reason):
    if not ok:
        raise NativeEvidenceError(reason)


def finite(value):
    if isinstance(value, float):
        require(math.isfinite(value), "target_nonfinite_number")
    elif isinstance(value, dict):
        for item in value.values():
            finite(item)
    elif isinstance(value, list):
        for item in value:
            finite(item)


def identifier(value):
    if isinstance(value, str):
        require(re.fullmatch(r"[1-9][0-9]*", value) is not None, "canonical_positive_decimal_target_required")
        value = int(value)
    require(type(value) is int and 0 < value < 1 << 31, "positive_signed32_target_required")
    return value


class TargetQuery:
    """A declared index joins existing artifacts; recursive historical refs are not followed."""

    def __init__(self, root, binding_path=BINDING):
        try:
            self._initialize(root, binding_path)
        except (KeyError, TypeError, IndexError) as exc:
            raise NativeEvidenceError("invalid_target_source_shape") from exc

    def _initialize(self, root, binding_path):
        self.root = Path(root).resolve()
        self.cache = {}
        path = local_path(self.root, binding_path)
        require(path.is_relative_to(self.root / "models"), "formal_target_binding_in_models_required")
        raw = path.read_bytes()
        self.binding_ref = {"file": binding_path, "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        binding = strict_json(raw)
        finite(binding)
        require(isinstance(binding, dict) and set(binding) == {"schema_version", "kind", "index", "implementation_sources", "legacy_application_binding"}
                and binding["schema_version"] == 1 and binding["kind"] == "boss_target_query_binding", "unsupported_target_binding")
        pins = binding["implementation_sources"]
        require(isinstance(pins, list) and len(pins) == len(IMPLEMENTATIONS)
                and {p.get("file") for p in pins if isinstance(p, dict)} == IMPLEMENTATIONS,
                "target_implementation_pin_set")
        for pin in pins:
            self._bytes(pin)
        active = next(p for p in pins if p["file"] == "src/sanguo/target_query.py")
        require(sha256(Path(__file__).read_bytes()).hexdigest() == active["sha256"], "active_target_module_fingerprint_mismatch")
        legacy = self._json(binding["legacy_application_binding"])
        require(legacy.get("kind") == "observed_player_inputs_application_bindings", "target_legacy_binding_kind")
        require(isinstance(legacy["implementation_sources"], list) and len(legacy["implementation_sources"]) == 8
                and {p.get("file") for p in legacy["implementation_sources"] if isinstance(p, dict)} == LEGACY_IMPLEMENTATIONS,
                "target_legacy_implementation_pin_set")
        for pin in legacy["implementation_sources"]:
            self._bytes(pin)
        self.index = self._json(binding["index"])
        index = self.index
        require(isinstance(index, dict) and set(index) == {"schema_version", "kind", "ledger", "profiles", "cases", "current_decisions", "limits", "counts", "current_entrypoint", "library"}
                and index["schema_version"] == 1 and index["kind"] == "boss_target_query_index", "unsupported_target_index")
        self.ledger = self._json(index["ledger"])
        self.library = self._slot(index["library"])
        require(isinstance(self.library["value"], str) and re.fullmatch('[0-9a-f]{64}', self.library["value"]) is not None,
                "target_frozen_library_scope_required")
        rows = self.ledger["targets"]
        require(isinstance(rows, list) and len(rows) == 14 and {r["target_key"] for r in rows} == TARGETS,
                "target_ledger_exact14_required")
        require(all(type(r["config_id"]) is int and type(r["formal_focused_input_accepted"]) is bool
                    and type(r["conditional_CLI_reproducible"]) is bool
                    and r["target_key"] == f'{r["resource"]}:{r["config_id"]}' for r in rows), "target_ledger_typed_identity")
        require(len({r["config_id"] for r in rows}) == 14, "ambiguous_numeric_target")
        counts = {"formal": sum(r["formal_focused_input_accepted"] for r in rows),
                  "conditional": sum(r["conditional_CLI_reproducible"] for r in rows), "total": len(rows)}
        require(isinstance(index["counts"], dict) and all(type(v) is int for v in index["counts"].values())
                and counts == index["counts"] == {"formal": 0, "conditional": 3, "total": 14}, "target_count_epoch_mismatch")
        require(self.ledger["counts"]["formal_focused_inputs_closed"] == counts["formal"]
                and self.ledger["counts"]["conditional_CLI_reproducible"] == counts["conditional"], "target_ledger_counts_mismatch")
        self.profiles = {}
        expected_profiles = {"packaged": self.ledger["source_pins"]["packaged_manifest"],
                             "runtime_candidate": self.ledger["source_pins"]["runtime_candidate_manifest"]}
        for profile in index["profiles"]:
            require(set(profile) == {"profile", "manifest"} and profile["profile"] in {"packaged", "runtime_candidate"}, "target_profile_shape")
            require(profile["manifest"] == expected_profiles[profile["profile"]], "target_profile_ledger_manifest_pair_mismatch")
            self._json(profile["manifest"])
            require(profile["profile"] not in self.profiles, "duplicate_target_profile")
            self.profiles[profile["profile"]] = profile["manifest"]
        require(set(self.profiles) == {"packaged", "runtime_candidate"}, "both_target_profiles_required")
        cases = index["cases"]
        require(isinstance(cases, list) and len(cases) <= 100, "bounded_target_cases_required")
        ids = set()
        covered = set()
        self.cases = []
        for case in cases:
            require(set(case) == {"case_id", "target_key", "kind", "execution_status", "comparison_scope", "manifest_sha256", "scenario_role", "slots", "known_primary_quantity_semantics"}, "target_case_shape")
            require(isinstance(case["case_id"], str) and case["case_id"] and case["case_id"] not in ids, "duplicate_target_case")
            require(case["target_key"] in TARGETS and case["manifest_sha256"] in {r["sha256"] for r in self.profiles.values()}, "target_case_identity_or_manifest")
            require(case["kind"] in {"baseline", "comparison", "mechanism", "source_analysis", "prepared", "failed_or_negative"}, "target_case_kind")
            require(case["execution_status"] in {"reviewed_main_full_CP", "source_only", "prepared_not_executed", "failed_preserved"}, "target_case_execution_status")
            require((case["kind"] != "source_analysis" or case["execution_status"] == "source_only")
                    and (case["kind"] != "prepared" or case["execution_status"] == "prepared_not_executed"), "target_case_kind_execution_mismatch")
            require(case["comparison_scope"] in {"complete_six_card_comparison", "partial_chain_probe", "source_only", "recorded_training_scope", "prepared_scenario"}, "target_comparison_scope")
            require(set(case["slots"]) == SLOTS, "target_case_slots_required")
            values = {k: self._slot(v) for k, v in case["slots"].items()}
            scope, kind, status = case["comparison_scope"], case["kind"], case["execution_status"]
            allowed_pairs = {
                "complete_six_card_comparison": {(k, "reviewed_main_full_CP") for k in {"baseline", "comparison", "mechanism", "failed_or_negative"}},
                "partial_chain_probe": {(k, "reviewed_main_full_CP") for k in {"comparison", "mechanism", "failed_or_negative"}} | {("failed_or_negative", "failed_preserved")},
                "source_only": {("source_analysis", "source_only")},
                "prepared_scenario": {("prepared", "prepared_not_executed")},
                "recorded_training_scope": {("baseline", "reviewed_main_full_CP")},
            }
            require((kind, status) in allowed_pairs[scope], "target_scope_kind_execution_mismatch")
            lineup = values["lineup"]["value"]
            def unique_lineup(value):
                return isinstance(value, list) and bool(value) and all(isinstance(v, str) and re.fullmatch(r"card[1-9][0-9]*", v) for v in value) and len(set(value)) == len(value)
            if scope == "complete_six_card_comparison":
                require(unique_lineup(lineup) and len(lineup) == 6, "target_full_six_unique_lineup_required")
            elif scope == "partial_chain_probe":
                require(unique_lineup(lineup) and len(lineup) < 6, "target_partial_unique_lineup_required")
            elif scope == "source_only":
                require(lineup is None, "source_only_lineup_not_observed")
            elif scope == "prepared_scenario" and lineup is not None:
                require(unique_lineup(lineup), "prepared_unique_lineup_required")
            if case["execution_status"] != "reviewed_main_full_CP":
                require(values["D_t"]["value"] is None and values["known_primary"]["value"] is None
                        and values["conditional_points"]["value"] is None, "unexecuted_case_must_not_claim_metrics")
                require(case["known_primary_quantity_semantics"] == "Unknown", "unexecuted_case_quantity_semantics_unknown")
            else:
                require(values["D_t"]["value"] is not None and values["acceptance"]["value"] is not None, "reviewed_case_curve_acceptance_required")
                require(case["known_primary_quantity_semantics"] == "known_primary_settled_candidate_not_certified_gross"
                        and isinstance(case["slots"]["known_primary"].get("selection"), dict)
                        and re.fullmatch(r"/primary_known_quantities/known_settled_candidate_subtotal|/comparison/cases/[0-9]+/known_primary_settled_candidate",
                                         case["slots"]["known_primary"]["selection"]["pointer"]) is not None,
                        "target_known_primary_source_semantics_mismatch")
                covered.add(case["target_key"])
            self.cases.append((deepcopy(case), values))
            ids.add(case["case_id"])
        require(covered == {r["target_key"] for r in rows if r["conditional_CLI_reproducible"]}, "conditional_target_case_coverage_mismatch")
        require(set(index["current_decisions"]) <= TARGETS, "unknown_current_decision_target")
        self.decisions = {k: self._slot(v) for k, v in index["current_decisions"].items()}
        entry = index["current_entrypoint"]
        if isinstance(entry, dict) and set(entry) == {"binding_path", "code_source", "scope"}:
            path = local_path(self.root, entry["binding_path"])
            require(path.is_relative_to(self.root / "models"), "entrypoint_binding_path_in_models_required")
            require(entry["code_source"]["file"] == "src/sanguo/_guild_boss/service.py", "entrypoint_service_source_required")
            code = self._bytes(entry["code_source"]).decode("utf-8")
            require(re.search(r'BINDING\s*=\s*[\'"]' + re.escape(entry["binding_path"]) + r'[\'"]', code) is not None,
                    "entrypoint_binding_not_declared_by_source")
            self.entrypoint = deepcopy(entry)
        else:
            self.entrypoint = self._slot(entry)
        self.binding = binding

    def _bytes(self, ref):
        require(isinstance(ref, dict) and set(ref) == {"file", "bytes", "sha256"}, "exact_target_SourceRef_required")
        require(isinstance(ref["file"], str) and ref["file"].split("/")[0] in {"src", "models", "evidence", "data"}, "portable_formal_target_source_required")
        require(local_path(self.root, ref["file"]).is_relative_to(self.root / ref["file"].split("/")[0]), "target_source_symlink_escape")
        require(not any("private" in p.lower() for p in Path(ref["file"]).parts), "private_target_source_forbidden")
        raw = verified_bytes(self.root, ref)
        return raw

    def _json(self, ref):
        key = (ref.get("file"), ref.get("sha256")) if isinstance(ref, dict) else None
        if key not in self.cache:
            value = strict_json(self._bytes(ref))
            finite(value)
            self.cache[key] = value
        else:
            self._bytes(ref)  # still reject a mismatched byte count on a cached selection
        return self.cache[key]

    def _slot(self, slot):
        require(isinstance(slot, dict), "typed_target_slot_required")
        if set(slot) == {"status", "value", "reason"}:
            require(slot["status"] == "Unknown" and slot["value"] is None and isinstance(slot["reason"], str) and slot["reason"], "explicit_target_unknown_required")
            return deepcopy(slot)
        require(set(slot) == {"selection"}, "target_slot_selection_required")
        sel = slot["selection"]
        require(isinstance(sel, dict) and set(sel) in ({"source", "pointer"}, {"source", "pointer", "adapter", "case"}), "target_selection_shape")
        require(isinstance(sel["pointer"], str), "target_pointer_required")
        if "adapter" not in sel:
            doc = self._json(sel["source"])
            value = doc if sel["pointer"] == "" else pointer(doc, sel["pointer"])
        else:
            require(sel["adapter"] == "mainline_curve_csv_v1" and sel["pointer"] == ""
                    and sel["case"] in {"growth", "survival-output", "early-burst"}, "unsupported_target_adapter")
            reader = csv.DictReader(io.StringIO(self._bytes(sel["source"]).decode("utf-8")))
            columns = ["case", "UI_round", "known_settled_candidate_cumulative", "known_positive_return_lower_bound_cumulative", "terminated_before_this_UI", "last_observed_UI"]
            require(reader.fieldnames == columns, "target_curve_csv_header_mismatch")
            value = []
            for row in reader:
                require(set(row) == set(columns) and all(isinstance(v, str) for v in row.values()), "target_curve_csv_row_shape")
                if row["case"] != sel["case"]:
                    continue
                item = {"case": row["case"]}
                for field in columns[1:]:
                    if field == "terminated_before_this_UI":
                        require(row[field] in {"True", "False"}, "target_curve_boolean_required")
                        item[field] = row[field] == "True"
                    else:
                        require(re.fullmatch(r"0|[1-9][0-9]*", row[field]) is not None, "target_curve_nonnegative_integer_required")
                        item[field] = int(row[field])
                value.append(item)
            require(value and len(value) <= 181 and all(a["UI_round"] < b["UI_round"] for a, b in zip(value, value[1:])), "target_curve_order_or_case_missing")
        return {"status": "source_bound", "value": deepcopy(value), "source": deepcopy(sel)}

    def query(self, config_id, *, manifest):
        config_id = identifier(config_id)
        selected = Path(manifest)
        selected = selected.resolve() if selected.is_absolute() else (self.root / selected).resolve()
        profiles = [(k, r) for k, r in self.profiles.items() if local_path(self.root, r["file"]) == selected]
        require(len(profiles) == 1, "unsupported_target_manifest")
        profile, manifest_ref = profiles[0]
        self._bytes(manifest_ref)
        found = [(i, r) for i, r in enumerate(self.ledger["targets"]) if r["config_id"] == config_id]
        require(len(found) == 1, "target_not_in_focused_ledger")
        i, row = found[0]
        gaps = []
        for domain, field in row["input_fields"].items():
            for message in field.get("missing", []):
                gaps.append({"domain": domain, "blocking_axis": "score_calibration" if domain == "score" else "conditional",
                             "message": message, "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/input_fields/{domain}"}})
        if not row["formal_focused_input_accepted"]:
            gaps.append({"domain": "formal_input", "blocking_axis": "formal", "message": "Final live Card/BP/overrides/context and server legality are not accepted; conditional assumptions do not replace blackbox closure.", "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/formal_focused_input_accepted"}})
        if not any(g["domain"] == "score" for g in gaps):
            gaps.append({"domain": "score", "blocking_axis": "score_calibration", "message": "Server gross, aggregation, rounding and score formula remain Unknown; named conditional hypotheses are separate.", "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/input_fields/score"}})
        cases = []
        for case, slots in self.cases:
            if case["target_key"] != row["target_key"]:
                continue
            item = {k: deepcopy(v) for k, v in case.items() if k != "slots"}
            item.update(deepcopy(slots))
            item["applicable_to_selected_manifest"] = case["manifest_sha256"] == manifest_ref["sha256"]
            item["server_score"] = {"status": "Unknown", "value": None, "reason": "server_formula_not_calibrated"}
            cases.append(item)
        result = {"identity": {"target_key": row["target_key"], "resource": row["resource"], "config_id": config_id,
                               "raw_name": row["name_by_source_profile"][profile], "source_profile": profile},
                  "coverage": {"global_any_declared_profile": deepcopy(self.index["counts"]),
                               "formal_input_accepted": row["formal_focused_input_accepted"],
                               "conditional_reproducible_any_profile": row["conditional_CLI_reproducible"],
                               "selected_profile_has_reviewed_case": any(c["applicable_to_selected_manifest"] and c["execution_status"] == "reviewed_main_full_CP" for c in cases),
                               "ledger_selection": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}"}},
                  "input_gaps": gaps, "cases": cases,
                  "scenario_state": "reviewed_case_indexed" if any(c["execution_status"] == "reviewed_main_full_CP" for c in cases) else "prepared_not_executed" if cases else "ledger_pending_not_executed",
                  "current_entrypoint": deepcopy(self.entrypoint),
                  "current_decision": deepcopy(self.decisions.get(row["target_key"], {"status": "Unknown", "value": None, "reason": "no_current_decision_indexed"})),
                  "limits": deepcopy(self.index["limits"])}
        return {"schema_version": 1, "kind": "boss_target_query_result", "configuration": {"source_profile": profile, "manifest": deepcopy(manifest_ref),
                    "library": deepcopy(self.library), "source_scope": self.ledger["source_scope"]},
                "target_query_binding": deepcopy(self.binding_ref), "target_index": deepcopy(self.binding["index"]),
                "implementation_sources": deepcopy(self.binding["implementation_sources"]), "result": result,
                "whole_game_verified": False, "formal_status_modified": False}
