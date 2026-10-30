"""Versioned evidence catalogs. JSON is authoritative; SQLite is disposable."""

from __future__ import annotations

import json
import math
import re
import sqlite3
from collections import Counter, deque
from contextlib import closing
from datetime import date, datetime
from pathlib import Path
from typing import Any

KINDS = ("sources", "entities", "rules", "claims", "observations")
STATUSES = ("Verified", "Reported", "Inferred", "Unknown")
ENTITY_TYPES = (
    "game", "general", "skill", "status_effect", "military_treatise",
    "inscription", "rune", "bond", "mode", "progression", "owned_instance",
)
SCOPE_KEYS = ("platform", "release", "server", "mode")
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]*$")


class DataValidationError(ValueError):
    """Malformed JSON or a structurally invalid catalog."""


def _reject_constant(value: str) -> None:
    raise DataValidationError(f"Non-finite JSON number: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DataValidationError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _has_cycle(graph: dict[str, list[str]]) -> bool:
    """Kahn traversal is safe for long logs and arbitrary input event order."""
    nodes = set(graph)
    degrees = {node: 0 for node in nodes}
    successors: dict[str, list[str]] = {node: [] for node in nodes}
    for child, parents in graph.items():
        for parent in set(parents):
            if parent in nodes:
                degrees[child] += 1
                successors[parent].append(child)
    ready = deque(node for node, degree in degrees.items() if degree == 0)
    removed = 0
    while ready:
        node = ready.popleft()
        removed += 1
        for child in successors[node]:
            degrees[child] -= 1
            if degrees[child] == 0:
                ready.append(child)
    return removed != len(nodes)


def load_dataset(data_dir: str | Path) -> dict[str, list[dict[str, Any]]]:
    """Load every JSON catalog below data_dir; never silently skip bad files."""
    root = Path(data_dir)
    if not root.is_dir():
        raise DataValidationError(f"Data directory does not exist: {root}")
    result: dict[str, list[dict[str, Any]]] = {kind: [] for kind in KINDS}
    files = sorted(root.rglob("*.json"))
    if not files:
        raise DataValidationError(f"No JSON catalogs in {root}")
    for path in files:
        try:
            catalog = json.loads(path.read_text(encoding="utf-8"), parse_constant=_reject_constant, object_pairs_hook=_unique_object)
        except (OSError, ValueError, RecursionError) as exc:
            raise DataValidationError(f"{path}: {exc}") from exc
        if not isinstance(catalog, dict):
            raise DataValidationError(f"{path}: catalog must be an object")
        if catalog.get("schema_version") != "1.0":
            raise DataValidationError(f"{path}: unsupported schema_version")
        if catalog.get("kind") not in KINDS:
            raise DataValidationError(f"{path}: unsupported catalog kind")
        if set(catalog) != {"schema_version", "kind", "records"}:
            raise DataValidationError(f"{path}: unexpected or missing catalog fields")
        if not isinstance(catalog["records"], list) or any(not isinstance(r, dict) for r in catalog["records"]):
            raise DataValidationError(f"{path}: records must be an array of objects")
        result[catalog["kind"]].extend(catalog["records"])
    return result


def _valid_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        if len(value) == 10:
            date.fromisoformat(value)
        else:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                return False
    except ValueError:
        return False
    return True


def validate_dataset(dataset: dict[str, list[dict[str, Any]]]) -> list[str]:
    """Return all integrity errors without promoting or resolving any claims."""
    errors: list[str] = []
    if not isinstance(dataset, dict) or set(dataset) != set(KINDS):
        return [f"Dataset must contain exactly {', '.join(KINDS)}"]
    if any(not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows) for rows in dataset.values()):
        return ["Every dataset collection must be an array of objects"]
    by_id: dict[str, tuple[str, dict[str, Any]]] = {}

    def issue(label: str, message: str) -> None:
        errors.append(f"{label}: {message}")

    def string(value: Any) -> bool:
        return isinstance(value, str) and bool(value.strip())

    def scope(value: Any, label: str) -> None:
        if not isinstance(value, dict) or set(value) != set(SCOPE_KEYS):
            issue(label, "scope must contain platform, release, server, mode")
        elif any(v is not None and not string(v) for v in value.values()):
            issue(label, "scope values must be nonempty strings or null")

    def string_list(value: Any, label: str) -> bool:
        if not isinstance(value, list) or any(not string(v) for v in value):
            issue(label, "must be an array of nonempty strings")
            return False
        if len(set(value)) != len(value):
            issue(label, "duplicate references")
        return True

    def refs(value: Any, label: str, kinds: tuple[str, ...]) -> None:
        if string_list(value, label):
            for ref in value:
                if ref not in by_id or by_id[ref][0] not in kinds:
                    issue(label, f"unresolved or wrong-kind reference {ref}")

    def finite(value: Any, label: str) -> None:
        if isinstance(value, float) and not math.isfinite(value):
            issue(label, "non-finite number")
        elif isinstance(value, dict):
            for key, child in value.items():
                finite(child, f"{label}.{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                finite(child, f"{label}[{index}]")

    for kind, rows in dataset.items():
        for index, record in enumerate(rows):
            record_id = record.get("id")
            if not isinstance(record_id, str) or not ID_PATTERN.fullmatch(record_id):
                issue(f"{kind}[{index}]", "invalid or missing stable id")
                continue
            if record_id in by_id:
                issue(record_id, "duplicate id across catalogs")
            else:
                by_id[record_id] = (kind, record)
            finite(record, record_id)

    for kind, rows in dataset.items():
        for index, record in enumerate(rows):
            label = str(record.get("id", f"{kind}[{index}]"))
            if kind == "sources":
                required = {"id", "title", "source_type", "url", "accessed_at", "published_at", "scope", "notes"}
                allowed = required | {"locator", "content_hash"}
                for key in ("title", "source_type"):
                    if not string(record.get(key)):
                        issue(label, f"{key} must be a nonempty string")
                url = record.get("url")
                if url is not None and (not isinstance(url, str) or not re.match(r"^https?://[^\s]+$", url)):
                    issue(label, "url must be HTTP(S) or null")
                if url is None and not string(record.get("locator")):
                    issue(label, "a source without url requires a locator")
                if "locator" in record and not string(record["locator"]):
                    issue(label, "locator must be a nonempty string")
                if not _valid_date(record.get("accessed_at")):
                    issue(label, "invalid accessed_at date or timezone-aware timestamp")
                if record.get("published_at") is not None and not _valid_date(record["published_at"]):
                    issue(label, "invalid published_at")
                if "content_hash" in record and not re.fullmatch(r"sha256:[0-9a-f]{64}", str(record["content_hash"])):
                    issue(label, "content_hash must be sha256:<64 lowercase hex digits>")
                scope(record.get("scope"), label)
            elif kind == "entities":
                required = {"id", "entity_type", "name", "official_id", "claims", "relations"}
                allowed = required
                if record.get("entity_type") not in ENTITY_TYPES:
                    issue(label, "unsupported entity_type")
                if not string(record.get("name")):
                    issue(label, "name must be a display label")
                if record.get("official_id") is not None and not string(record["official_id"]):
                    issue(label, "official_id must be nonempty string or null")
                refs(record.get("claims"), label + ".claims", ("claims",))
                if isinstance(record.get("claims"), list):
                    for claim_id in record["claims"]:
                        if isinstance(claim_id, str) and claim_id in by_id and by_id[claim_id][1].get("subject_id") != record.get("id"):
                            issue(label, f"claim {claim_id} belongs to another subject")
                relations = record.get("relations")
                if not isinstance(relations, list):
                    issue(label, "relations must be an array")
                else:
                    for relation in relations:
                        if not isinstance(relation, dict) or set(relation) != {"relation", "target_id"}:
                            issue(label, "relation requires relation and target_id")
                            continue
                        if not string(relation["relation"]):
                            issue(label, "relation name must be nonempty")
                        refs([relation["target_id"]], label + ".relations", ("entities",))
                if record.get("entity_type") == "owned_instance" and isinstance(relations, list):
                    templates = [r.get("target_id") for r in relations if isinstance(r, dict) and r.get("relation") == "instance_of"]
                    if len(templates) != 1:
                        issue(label, "owned_instance requires exactly one instance_of relation")
                    elif isinstance(templates[0], str) and templates[0] in by_id and by_id[templates[0]][1].get("entity_type") != "general":
                        issue(label, "owned_instance must refer to a general template")
            elif kind in ("claims", "rules"):
                required = {"id", "subject_id", "field", "value", "status", "source_ids", "scope", "observed_at", "verification", "conflicts_with", "notes"}
                if kind == "rules":
                    required.add("question")
                allowed = required | {"unit", "depends_on"}
                if record.get("subject_id") is not None:
                    refs([record["subject_id"]], label + ".subject_id", ("entities",))
                if not string(record.get("field")):
                    issue(label, "field must identify one assertion")
                if "unit" in record and record["unit"] is not None and not string(record["unit"]):
                    issue(label, "unit must be a nonempty string or null")
                if kind == "rules" and not string(record.get("question")):
                    issue(label, "rule question must be nonempty")
                status = record.get("status")
                if status not in STATUSES:
                    issue(label, "invalid confidence status")
                if status == "Unknown" and record.get("value") is not None:
                    issue(label, "Unknown assertions must have value=null")
                if status in ("Verified", "Reported", "Inferred") and record.get("value") is None:
                    issue(label, "known or inferred assertions require a value")
                refs(record.get("source_ids"), label + ".source_ids", ("sources",))
                if status in ("Verified", "Reported") and not record.get("source_ids"):
                    issue(label, f"{status} requires at least one source")
                if "depends_on" in record:
                    refs(record["depends_on"], label + ".depends_on", ("claims", "rules"))
                if status == "Inferred" and not record.get("source_ids") and not record.get("depends_on"):
                    issue(label, "Inferred requires sources or depends_on evidence")
                refs(record.get("conflicts_with"), label + ".conflicts_with", ("claims", "rules"))
                if isinstance(record.get("conflicts_with"), list) and record.get("id") in record["conflicts_with"]:
                    issue(label, "cannot conflict with itself")
                verification = record.get("verification")
                if not isinstance(verification, dict) or set(verification) != {"method", "evidence_ids"}:
                    issue(label, "verification requires method and evidence_ids")
                else:
                    method = verification["method"]
                    if method is not None and not string(method):
                        issue(label, "verification method must be string or null")
                    refs(verification["evidence_ids"], label + ".verification.evidence_ids", ("sources", "observations"))
                    if status == "Verified":
                        if not method or not verification["evidence_ids"]:
                            issue(label, "Verified requires method and evidence")
                        if kind == "rules" and method not in ("controlled_experiment", "replayed_battle"):
                            issue(label, "Verified rules require controlled_experiment or replayed_battle")
                        if kind == "rules" and isinstance(verification["evidence_ids"], list) and not any(
                            isinstance(ref, str) and ref in by_id and by_id[ref][0] == "observations"
                            for ref in verification["evidence_ids"]
                        ):
                            issue(label, "Verified rules require a recorded observation")
                        if kind == "rules":
                            rule_scope = record.get("scope")
                            if not isinstance(rule_scope, dict) or set(rule_scope) != set(SCOPE_KEYS) or not all(string(v) for v in rule_scope.values()):
                                issue(label, "Verified rules require complete platform/release/server/mode scope")
                            evidence_ids = verification["evidence_ids"]
                            observations = [by_id[ref][1] for ref in evidence_ids if isinstance(ref, str) and ref in by_id and by_id[ref][0] == "observations"] if isinstance(evidence_ids, list) else []
                            if not any(obs.get("scope") == rule_scope for obs in observations):
                                issue(label, "Verified rules require observation evidence with matching exact scope")
                            for obs in observations:
                                if obs.get("scope") != rule_scope:
                                    issue(label, f"observation {obs.get('id')} has incompatible scope")
                                observation_sources = obs.get("source_ids")
                                if isinstance(rule_scope, dict) and isinstance(observation_sources, list):
                                    for source_id in observation_sources:
                                        if not isinstance(source_id, str) or source_id not in by_id or by_id[source_id][0] != "sources":
                                            continue
                                        source_scope = by_id[source_id][1].get("scope")
                                        if isinstance(source_scope, dict) and any(source_scope.get(key) is not None and source_scope.get(key) != rule_scope.get(key) for key in SCOPE_KEYS):
                                            issue(label, f"observation source {source_id} has incompatible scope")
                            if isinstance(rule_scope, dict) and isinstance(record.get("source_ids"), list):
                                for source_id in record["source_ids"]:
                                    if not isinstance(source_id, str) or source_id not in by_id or by_id[source_id][0] != "sources":
                                        continue
                                    source_scope = by_id[source_id][1].get("scope")
                                    if isinstance(source_scope, dict) and any(source_scope.get(key) is not None and source_scope.get(key) != rule_scope.get(key) for key in SCOPE_KEYS):
                                        issue(label, f"rule source {source_id} has incompatible scope")
                if not _valid_date(record.get("observed_at")):
                    issue(label, "invalid observed_at date or timezone-aware timestamp")
                scope(record.get("scope"), label)
            else:
                required = {"id", "scenario_id", "scope", "source_ids", "recorded_at", "events", "notes"}
                allowed = required | {"initial_state", "outcome"}
                if not string(record.get("scenario_id")):
                    issue(label, "scenario_id must be nonempty")
                elif not ID_PATTERN.fullmatch(record["scenario_id"]):
                    issue(label, "scenario_id must be a stable ID")
                refs(record.get("source_ids"), label + ".source_ids", ("sources",))
                if not record.get("source_ids"):
                    issue(label, "observation requires source evidence")
                if not _valid_date(record.get("recorded_at")):
                    issue(label, "invalid recorded_at")
                scope(record.get("scope"), label)
                if "initial_state" in record and not isinstance(record["initial_state"], dict):
                    issue(label, "initial_state must be an object")
                events = record.get("events")
                if not isinstance(events, list):
                    issue(label, "events must be an array")
                else:
                    event_ids: set[str] = set()
                    for event in events:
                        if not isinstance(event, dict) or set(event) != {"id", "event_type", "time_range", "after", "payload", "uncertainty"}:
                            issue(label, "event requires id,event_type,time_range,after,payload,uncertainty")
                            continue
                        event_id = event["id"]
                        if not string(event_id) or not ID_PATTERN.fullmatch(event_id):
                            issue(label, "invalid observation event id")
                        elif event_id in event_ids:
                            issue(label, "duplicate observation event id")
                        else:
                            event_ids.add(event_id)
                        if not string(event["event_type"]) or not isinstance(event["payload"], dict) or not isinstance(event["uncertainty"], str):
                            issue(label, "invalid observed event fields")
                        bounds = event["time_range"]
                        if bounds is not None and (not isinstance(bounds, list) or len(bounds) != 2 or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in bounds) or bounds[0] < 0 or bounds[1] < bounds[0]):
                            issue(label, "time_range must be null or [earliest,latest] seconds with 0<=earliest<=latest")
                    graph: dict[str, list[str]] = {}
                    for event in events:
                        if not isinstance(event, dict) or not string(event.get("id")):
                            continue
                        if string_list(event.get("after"), label + ".events.after"):
                            graph[event["id"]] = event["after"]
                            for predecessor in event["after"]:
                                if predecessor not in event_ids:
                                    issue(label, f"unknown predecessor {predecessor}")
                    if _has_cycle(graph):
                        issue(label, "observation event ordering has a cycle")
            missing = required - set(record)
            extra = set(record) - allowed
            if missing:
                issue(label, "missing fields: " + ", ".join(sorted(missing)))
            if extra:
                issue(label, "unexpected fields: " + ", ".join(sorted(extra)))
            if "notes" in required and not isinstance(record.get("notes"), str):
                issue(label, "notes must be a string")
    dependency_graph = {
        record["id"]: record.get("depends_on", [])
        for kind in ("claims", "rules")
        for record in dataset[kind]
        if isinstance(record.get("id"), str)
        and isinstance(record.get("depends_on", []), list)
        and all(isinstance(ref, str) for ref in record.get("depends_on", []))
    }
    if _has_cycle(dependency_graph):
        issue("dataset", "claim/rule dependencies contain a cycle")
    return errors


def validate_directory(data_dir: str | Path) -> list[str]:
    try:
        return validate_dataset(load_dataset(data_dir))
    except DataValidationError as exc:
        return [str(exc)]


def dataset_summary(dataset: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Counts are coverage indicators, never a simulation accuracy score."""
    rules = dataset["rules"]
    return {
        "counts": {kind: len(dataset[kind]) for kind in KINDS},
        "rule_statuses": dict(Counter(record["status"] for record in rules)),
        "claim_statuses": dict(Counter(record["status"] for record in dataset["claims"])),
        "unresolved_rule_ids": [r["id"] for r in rules if r["status"] != "Verified" or r["conflicts_with"]],
        "verified_rules_with_complete_scope": sum(
            r["status"] == "Verified" and not r["conflicts_with"] and all(r["scope"].values())
            for r in rules
        ),
    }


def build_sqlite(data_dir: str | Path, db_path: str | Path) -> dict[str, int]:
    """Rebuild a query cache transactionally after validating the full source set."""
    dataset = load_dataset(data_dir)
    errors = validate_dataset(dataset)
    if errors:
        raise DataValidationError("\n".join(errors))
    target = Path(db_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    # The connection context handles the transaction; closing releases file handles.
    with closing(sqlite3.connect(target)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, kind TEXT NOT NULL, body TEXT NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS evidence_links (record_id TEXT NOT NULL REFERENCES records(id), source_id TEXT NOT NULL REFERENCES records(id), PRIMARY KEY(record_id,source_id))")
        db.execute("CREATE INDEX IF NOT EXISTS records_kind_idx ON records(kind)")
        db.execute("DELETE FROM evidence_links")
        db.execute("DELETE FROM records")
        for kind, rows in dataset.items():
            db.executemany("INSERT INTO records VALUES (?,?,?)", [(r["id"], kind, json.dumps(r, ensure_ascii=False, allow_nan=False)) for r in rows])
        for rows in dataset.values():
            for record in rows:
                db.executemany("INSERT INTO evidence_links VALUES (?,?)", [(record["id"], source_id) for source_id in record.get("source_ids", [])])
        db.execute("CREATE VIEW IF NOT EXISTS assertions AS SELECT id,kind,json_extract(body,'$.subject_id') AS subject_id,json_extract(body,'$.field') AS field,json_extract(body,'$.status') AS status,json_extract(body,'$.value') AS value,json_extract(body,'$.scope.release') AS release,body FROM records WHERE kind IN ('claims','rules')")
    return {kind: len(rows) for kind, rows in dataset.items()}
