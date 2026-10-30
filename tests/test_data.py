import copy
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from sanguo.data import (
    KINDS, DataValidationError, build_sqlite, dataset_summary,
    load_dataset, validate_dataset, validate_directory,
)


def fixture():
    scope = dict(platform="test", release="fixture-1", server="test", mode="test")
    dataset = {kind: [] for kind in KINDS}
    dataset["entities"] = [dict(id="game:test", entity_type="game", name="測試專用", official_id=None, claims=["claim:test"], relations=[])]
    dataset["sources"] = [dict(id="source:test", title="人工測試來源", source_type="test", url=None, locator="tests/test_data.py", accessed_at="2026-10-30", published_at=None, scope=scope, notes="不是遊戲證據。")]
    dataset["claims"] = [dict(id="claim:test", subject_id="game:test", field="label", value="測試", status="Reported", source_ids=["source:test"], scope=scope, observed_at="2026-10-30", verification=dict(method=None, evidence_ids=[]), conflicts_with=[], notes="測試資料。")]
    rule = copy.deepcopy(dataset["claims"][0])
    rule.update(id="rule:test", field="test_ordering", value=None, status="Unknown", source_ids=[], question="測試規則？")
    dataset["rules"] = [rule]
    return dataset


def observation():
    event = lambda id, after: dict(id=id, event_type="test", time_range=None, after=after, payload={}, uncertainty="人工案例")
    return dict(id="observation:test", scenario_id="scenario:test", scope=dict(platform="test", release="fixture-1", server="test", mode="test"), source_ids=["source:test"], recorded_at="2026-10-30", events=[event("event:a", []), event("event:b", ["event:a"])], notes="人工測試案例；不支持遊戲事實。")


class DataTests(unittest.TestCase):
    def test_valid_fixture_and_unknown_summary(self):
        data = fixture()
        self.assertEqual(validate_dataset(data), [])
        self.assertEqual(dataset_summary(data)["unresolved_rule_ids"], ["rule:test"])

    def test_status_cannot_hide_unsupported_value(self):
        data = fixture()
        data["rules"][0]["value"] = 123
        self.assertTrue(any("value=null" in e for e in validate_dataset(data)))

    def test_duplicate_and_dangling_references_rejected(self):
        data = fixture()
        data["sources"].append(copy.deepcopy(data["sources"][0]))
        data["claims"][0]["source_ids"] = ["source:missing"]
        errors = validate_dataset(data)
        self.assertTrue(any("duplicate id" in e for e in errors))
        self.assertTrue(any("source:missing" in e for e in errors))

    def test_verified_document_is_not_verified_game_rule(self):
        data = fixture()
        rule = data["rules"][0]
        rule.update(status="Verified", value="test", source_ids=["source:test"], verification=dict(method="document_check", evidence_ids=["source:test"]))
        errors = validate_dataset(data)
        self.assertTrue(any("controlled_experiment" in e for e in errors))
        self.assertTrue(any("recorded observation" in e for e in errors))
        data["observations"] = [observation()]
        rule["verification"] = dict(method="replayed_battle", evidence_ids=["observation:test"])
        self.assertEqual(validate_dataset(data), [])

    def test_claims_do_not_implicitly_resolve_conflicts(self):
        data = fixture()
        rival = copy.deepcopy(data["claims"][0])
        rival.update(id="claim:rival", value="另一種值", conflicts_with=["claim:test"])
        data["claims"][0]["conflicts_with"] = ["claim:rival"]
        data["claims"].append(rival)
        self.assertEqual(validate_dataset(data), [])
        self.assertEqual(len(data["claims"]), 2)

    def test_no_scope_wildcards_or_implicit_defaults(self):
        data = fixture()
        del data["claims"][0]["scope"]["release"]
        self.assertTrue(any("scope must contain" in e for e in validate_dataset(data)))

    def test_inferred_requires_derivation_evidence(self):
        data = fixture()
        data["claims"][0].update(status="Inferred", source_ids=[])
        self.assertTrue(any("Inferred requires" in e for e in validate_dataset(data)))

    def test_observation_order_cycles_and_bad_times_rejected(self):
        data = fixture()
        obs = observation()
        obs["events"][0]["after"] = ["event:b"]
        obs["events"][1]["time_range"] = [3, 1]
        data["observations"] = [obs]
        errors = validate_dataset(data)
        self.assertTrue(any("cycle" in e for e in errors))
        self.assertTrue(any("time_range" in e for e in errors))

    def test_long_reverse_ordered_observation_is_valid(self):
        data = fixture()
        obs = observation()
        obs["events"] = [dict(id=f"event:{i}", event_type="test", time_range=None, after=[f"event:{i-1}"] if i else [], payload={}, uncertainty="") for i in reversed(range(1500))]
        data["observations"] = [obs]
        self.assertEqual(validate_dataset(data), [])

    def test_runtime_rejects_schema_type_mismatches(self):
        data = fixture()
        data["claims"][0]["unit"] = {"bad": "shape"}
        data["observations"] = [observation()]
        data["observations"][0]["initial_state"] = False
        errors = validate_dataset(data)
        self.assertTrue(any("unit must" in e for e in errors))
        self.assertTrue(any("initial_state must" in e for e in errors))

    def test_verified_rule_rejects_cross_version_evidence(self):
        data = fixture()
        data["observations"] = [observation()]
        data["rules"][0].update(status="Verified", value="test", source_ids=["source:test"], verification=dict(method="replayed_battle", evidence_ids=["observation:test"]))
        data["observations"][0]["scope"]["release"] = "fixture-2"
        self.assertTrue(any("matching exact scope" in e for e in validate_dataset(data)))

    def test_verified_rule_rejects_incomplete_scope_and_source_conflict(self):
        data = fixture()
        data["observations"] = [observation()]
        data["rules"][0].update(status="Verified", value="test", source_ids=["source:test"], verification=dict(method="replayed_battle", evidence_ids=["observation:test"]))
        data["rules"][0]["scope"] = dict(data["rules"][0]["scope"], release=None)
        errors = validate_dataset(data)
        self.assertTrue(any("complete platform" in e for e in errors))
        self.assertTrue(any("observation source" in e for e in errors))

    def test_circular_derivation_is_rejected(self):
        data = fixture()
        data["claims"][0]["depends_on"] = ["rule:test"]
        data["rules"][0]["depends_on"] = ["claim:test"]
        self.assertTrue(any("dependencies contain a cycle" in e for e in validate_dataset(data)))

    def test_owned_instances_require_general_template(self):
        data = fixture()
        data["entities"].append(dict(id="owned:test", entity_type="owned_instance", name="測試持有卡", official_id=None, claims=[], relations=[dict(relation="instance_of", target_id="game:test")]))
        self.assertTrue(any("general template" in e for e in validate_dataset(data)))

    def test_reported_and_verified_require_source(self):
        data = fixture()
        data["claims"][0]["source_ids"] = []
        self.assertTrue(any("Reported requires" in e for e in validate_dataset(data)))

    def test_invalid_dates_and_non_finite_values(self):
        data = fixture()
        data["claims"][0].update(observed_at="2026-02-30", value=float("nan"))
        errors = validate_dataset(data)
        self.assertTrue(any("invalid observed_at" in e for e in errors))
        self.assertTrue(any("non-finite" in e for e in errors))

    def test_malformed_catalog_does_not_pass_silently(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertTrue(validate_directory(root))
            (root / "bad.json").write_text('{"schema_version":"1.0","kind":"rules","records":[NaN]}')
            with self.assertRaises(DataValidationError):
                load_dataset(root)
            (root / "bad.json").write_text('{"schema_version":"1.0","kind":"rules","records":[],"records":[]}')
            with self.assertRaisesRegex(DataValidationError, "Duplicate JSON"):
                load_dataset(root)

    def test_sqlite_rebuild_and_invalid_input_preserves_existing_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_dir = root / "data"
            data_dir.mkdir()
            data = fixture()
            for kind, records in data.items():
                (data_dir / (kind + ".json")).write_text(json.dumps(dict(schema_version="1.0", kind=kind, records=records)))
            db_path = root / "cache.sqlite"
            self.assertEqual(build_sqlite(data_dir, db_path)["rules"], 1)
            self.assertEqual(build_sqlite(data_dir, db_path)["rules"], 1)
            with closing(sqlite3.connect(db_path)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM evidence_links").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT status FROM assertions WHERE id='rule:test'").fetchone()[0], "Unknown")
            (data_dir / "rules.json").write_text("{}")
            with self.assertRaises(DataValidationError):
                build_sqlite(data_dir, db_path)
            with closing(sqlite3.connect(db_path)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM records").fetchone()[0], 4)

    def test_sqlite_connections_close_on_success_and_failed_rebuild(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_dir = root / "data"
            data_dir.mkdir()
            data = fixture()
            for kind, records in data.items():
                (data_dir / (kind + ".json")).write_text(
                    json.dumps(dict(schema_version="1.0", kind=kind, records=records)),
                    encoding="utf-8")
            db_path = root / "cache.sqlite"
            original_connect = sqlite3.connect
            connections = []

            def tracked_connect(*args, **kwargs):
                connection = original_connect(*args, **kwargs)
                connections.append(connection)
                return connection

            with patch("sanguo.data.sqlite3.connect", side_effect=tracked_connect):
                build_sqlite(data_dir, db_path)
                original_name = data["entities"][0]["name"]
                data["entities"][0]["name"] = "candidate"
                (data_dir / "entities.json").write_text(
                    json.dumps(dict(schema_version="1.0", kind="entities", records=data["entities"])),
                    encoding="utf-8")
                with patch("sanguo.data.json.dumps", side_effect=ValueError("forced serialization failure")):
                    with self.assertRaisesRegex(ValueError, "forced serialization failure"):
                        build_sqlite(data_dir, db_path)

            self.assertEqual(len(connections), 2)
            # Retain both objects so garbage collection cannot hide an unclosed connection.
            for connection in connections:
                with self.assertRaises(sqlite3.ProgrammingError):
                    connection.execute("SELECT 1")
            with closing(sqlite3.connect(db_path)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM records").fetchone()[0], 4)
                self.assertEqual(db.execute(
                    "SELECT json_extract(body,'$.name') FROM records WHERE id='game:test'"
                ).fetchone()[0], original_name)

    def test_real_catalogs_are_structurally_valid(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(validate_directory(root / "data"), [])


if __name__ == "__main__":
    unittest.main()
