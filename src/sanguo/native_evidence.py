"""Draft: source-bound native subclauses, separate from formal rule confidence."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re

from .data import load_dataset, validate_dataset

MODULE_FINGERPRINT = {"bytes": len(Path(__file__).read_bytes()),
                      "sha256": sha256(Path(__file__).read_bytes()).hexdigest()}


class NativeEvidenceError(ValueError):
    pass


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise NativeEvidenceError("duplicate_JSON_key")
        result[key] = value
    return result


def strict_json(raw):
    def reject(_):
        raise NativeEvidenceError("nonfinite_JSON")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=reject)
    except (UnicodeError, ValueError, RecursionError) as exc:
        raise NativeEvidenceError("invalid_JSON") from exc


def local_path(root, relative):
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise NativeEvidenceError("expected_repository_relative_path")
    path = Path(relative)
    if path.is_absolute() or ":" in relative or ".." in path.parts:
        raise NativeEvidenceError("source_outside_repository")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise NativeEvidenceError("source_outside_repository")
    return resolved


def verified_bytes(root, reference):
    if (not isinstance(reference, dict) or set(reference) != {"file", "bytes", "sha256"}
            or type(reference["bytes"]) is not int or not 1 <= reference["bytes"] <= 12_000_000
            or not isinstance(reference["sha256"], str)
            or re.fullmatch("[0-9a-f]{64}", reference["sha256"]) is None):
        raise NativeEvidenceError("invalid_source_reference")
    raw = local_path(root, reference["file"]).read_bytes()
    if len(raw) != reference["bytes"] or sha256(raw).hexdigest() != reference["sha256"]:
        raise NativeEvidenceError("source_fingerprint_mismatch")
    return raw


def pointer(document, path):
    if not isinstance(path, str) or not path.startswith("/"):
        raise NativeEvidenceError("invalid_evidence_pointer")
    current = document
    try:
        for encoded in path[1:].split("/"):
            token = encoded.replace("~1", "/").replace("~0", "~")
            if isinstance(current, list):
                if not re.fullmatch("0|[1-9][0-9]*", token):
                    raise NativeEvidenceError("invalid_evidence_index")
                current = current[int(token)]
            else:
                current = current[token]
    except (KeyError, IndexError, TypeError) as exc:
        raise NativeEvidenceError("missing_evidence_pointer") from exc
    return current


def unknown(reason, **context):
    return {"status": "Unknown", "value": None, "reason": reason, **context}


class NativeEvidenceLayer:
    """Checks immutable sources; never writes/promotes the formal data catalog."""

    def __init__(self, root, model_path, *, configuration_manifest_sha256):
        self.root = Path(root).resolve()
        raw = local_path(self.root, model_path).read_bytes()
        self.source = {"file": model_path, "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        model = strict_json(raw)
        if (set(model) != {"schema_version", "kind", "created_at", "library", "configuration_snapshots",
                          "formal_rule_sources", "formal_status_policy", "subclauses", "limits"}
                or model["schema_version"] != "1.0-draft"
                or model["kind"] != "independent_native_rule_subclauses"
                or model["formal_status_policy"] != "preserve_formal_status_and_value"):
            raise NativeEvidenceError("unsupported_overlay_model")
        if not re.fullmatch("[0-9a-f]{64}", model["library"]["sha256"]):
            raise NativeEvidenceError("invalid_library_scope")
        manifests = {x["sha256"] for x in model["configuration_snapshots"]}
        if configuration_manifest_sha256 not in manifests:
            raise NativeEvidenceError("unsupported_configuration_snapshot")
        for ref in model["configuration_snapshots"] + model["formal_rule_sources"]:
            verified_bytes(self.root, ref)
        actual_rule_files = {p.relative_to(self.root).as_posix() for p in (self.root / "data/rules").glob("*.json")}
        if actual_rule_files != {r["file"] for r in model["formal_rule_sources"]}:
            raise NativeEvidenceError("formal_rule_file_set_changed")
        dataset = load_dataset(self.root / "data")
        if validate_dataset(dataset):
            raise NativeEvidenceError("invalid_formal_dataset")
        self.rules = {r["id"]: deepcopy(r) for r in dataset["rules"]}
        self.model = model
        self.library_sha256 = model["library"]["sha256"]
        self.manifest_sha256 = configuration_manifest_sha256
        self.subclauses = {}
        expected_keys = {"id", "parent_rule_ids", "native_status", "proof_kind", "scope", "value",
                         "evidence", "supporting_functions", "skill_ids", "not_established"}
        for atom in model["subclauses"]:
            if (set(atom) != expected_keys or atom["native_status"] != "native_confirmed"
                    or atom["id"] in self.subclauses or not atom["id"].startswith("native_clause:")
                    or not atom["parent_rule_ids"] or any(p not in self.rules for p in atom["parent_rule_ids"])
                    or atom["proof_kind"] not in {"static_native", "static_UI_consumer", "bounded_native_regression"}
                    or not atom["not_established"] or not atom["supporting_functions"]
                    or not isinstance(atom["skill_ids"], list)
                    or any(type(i) is not int or not 0 < i < 1 << 31 for i in atom["skill_ids"])
                    or len(atom["skill_ids"]) != len(set(atom["skill_ids"]))):
                raise NativeEvidenceError("invalid_subclause")
            scope = atom["scope"]
            if (set(scope) != {"library_sha256", "configuration_manifest_sha256", "platform", "package",
                              "release", "version_code", "native_domain", "server_equivalence_verified",
                              "live_effect_validation", "bounded_domain"}
                    or scope["library_sha256"] != self.library_sha256 or scope["server_equivalence_verified"] is not False
                    or scope["live_effect_validation"] is not False
                    or (scope["platform"], scope["package"], scope["release"], scope["version_code"], scope["native_domain"])
                    != ("android", "org.longs.cardgame.google", "0.43.3", "102", "packaged_not_live")
                    or not set(scope["configuration_manifest_sha256"]).issubset(manifests)
                    or not scope["configuration_manifest_sha256"] or not scope["bounded_domain"]):
                raise NativeEvidenceError("invalid_subclause_scope")
            evidence = atom["evidence"]
            source = verified_bytes(self.root, evidence["source"])
            if evidence["selection"] == "json_pointer":
                extracted = pointer(strict_json(source), evidence["pointer"])
            elif evidence["selection"] == "exact_text_quote":
                extracted = evidence["quote"]
                if source.decode("utf-8").count(extracted) != 1:
                    raise NativeEvidenceError("missing_or_ambiguous_exact_quote")
            else:
                raise NativeEvidenceError("unsupported_evidence_selection")
            if atom["value"] != extracted:
                raise NativeEvidenceError("subclause_not_equal_to_source")
            for fn in atom["supporting_functions"]:
                receipt = strict_json(verified_bytes(self.root, fn["source"]))
                if receipt.get("library", {}).get("sha256") != self.library_sha256:
                    raise NativeEvidenceError("function_library_scope_mismatch")
                if pointer(receipt, fn["pointer"]) != fn["record"]:
                    raise NativeEvidenceError("function_fingerprint_not_equal_to_receipt")
                if not re.fullmatch("[0-9a-f]{64}", fn["record"]["sha256"]):
                    raise NativeEvidenceError("invalid_function_fingerprint")
            self.subclauses[atom["id"]] = deepcopy(atom)

    def rule(self, rule_id):
        if rule_id not in self.rules:
            return unknown("沒有此正式規則 ID", rule_id=rule_id)
        clauses = [deepcopy(r) for r in self.subclauses.values() if rule_id in r["parent_rule_ids"]
                   and self.manifest_sha256 in r["scope"]["configuration_manifest_sha256"]]
        return {"rule_id": rule_id, "formal": deepcopy(self.rules[rule_id]), "native_subclauses": clauses,
                "native_coverage": "partial" if clauses else "Unknown", "whole_rule_native_confirmed": False,
                "formal_status_modified": False, "overlay_source": deepcopy(self.source),
                "remaining": unknown("整項問題及未列子域仍未完成；未以原生證據冒充實服 Verified")}

    def skill(self, skill_id):
        return [deepcopy(r) for r in self.subclauses.values() if skill_id in r["skill_ids"]
                and self.manifest_sha256 in r["scope"]["configuration_manifest_sha256"]]

    def ui_round(self, native_turn):
        if type(native_turn) is not int or native_turn < 0:
            raise NativeEvidenceError("native_turn_requires_nonnegative_integer")
        if native_turn > 180:
            return unknown("此查詢只開放原生 setter 範圍 0..180；不外推 signed32 溢位或畸形回合")
        clause = self.subclauses["native_clause:ui_round_label"]
        if clause["value"].get("mapping_nonnegative") != "(currentTurn+1)//2":
            raise NativeEvidenceError("unsupported_UI_round_projection_source")
        return {"native_turn": native_turn, "value": (native_turn + 1) // 2,
                "status": "native_confirmed_projection", "subclause_id": clause["id"],
                "proof_kind": clause["proof_kind"], "scope": deepcopy(clause["scope"]),
                "live_frame_observed_by_this_query": False}
