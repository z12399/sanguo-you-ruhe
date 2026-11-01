# Current C11 application source-only rebind. No result from a prior source epoch is relabelled.
"""Current C9 rebind of preserved C7 regression; prior results retain their original source epoch."""
from copy import deepcopy
from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

H = Path(__file__).resolve().parent
R = H.parent
sys.path[:0] = [str(R / "src"), str(H)]
from sanguo import manifest_domains as domains
from sanguo.application_query import ApplicationQuery
from sanguo.query import main as cli
from sanguo.manifest_readable_query import ManifestReadableGameQuery as HistoricalReadableQuery
from sanguo.observed_player_inputs import ObservedPlayerInputs as HistoricalProvider
from sanguo.game_catalog import GameCatalog


class Query7Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads((R / "models/prototype40-readable-spec-0433-v1.json").read_bytes())
        cls.peer = json.loads((R / "evidence/native-prototype40-full-selected-review-20261101.json").read_bytes())
        cls.manifests = [g["manifest"] for g in cls.spec["scope"]["manifests"]]
        cls.catalogs = [GameCatalog(p["file"], repo_root=R) for p in cls.manifests]
        cls.queries = [ApplicationQuery(c, R, "models/observed-player-inputs-bindings-20261101-v6.json") for c in cls.catalogs]
        cls.ledger = deepcopy(cls.queries[0].base.readable.ledger)  # Exact current C11 materialization for registry negatives.
        cls.original = [HistoricalReadableQuery(c, R, "models/native-readable-query-bindings-20261101-v5.json") for c in cls.catalogs]
        cls.original_provider = HistoricalProvider(R, json.loads((R / "models/observed-player-inputs-bindings-20261101-v1.json").read_bytes()))

    def domain(self, spec=None, peer=None, policy=None, manifests=None):
        source = self.spec if spec is None else spec
        return domains.C40DefinitionDomains(source, self.peer if peer is None else peer,
                                            source if policy is None else policy,
                                            self.manifests if manifests is None else manifests)

    def test_current_C11_counts307_310_while_C40_scope_is_unchanged(self):
        for query, expected in zip(self.queries, (307, 310)):
            result = query.query("prototype", 40)
            self.assertEqual(result["source_resolution"]["accepted_readable_family_count"], 11)
            self.assertEqual(result["source_resolution"]["applicable_accepted_readable_SkillID_count"], expected)
            self.assertEqual(result["source_resolution"]["accepted_readable_SkillID_union_count"], 311)
            self.assertEqual(result["source_resolution"]["native_subclause_count_unchanged"], 9)

    def test_full_raw_spec_and_71_individual_IDs_in_both_versions(self):
        for query in self.queries:
            result = query.query("prototype", 40)["result"]
            self.assertEqual(result["status"], "accepted_readable")
            self.assertEqual(result["specification"], self.spec)
            self.assertEqual(result["scope"]["selected_skill_count"], 71)
            for identifier in self.spec["scope"]["selected_skill_ids"]:
                answer = query.query("skill", identifier)["result"]["accepted_readable"]
                self.assertEqual((answer["status"], answer["prototype"]), ("accepted_readable", 40))
                self.assertEqual(answer["selected_definition"]["attributes"]["ID"], str(identifier))

    def test_2898_counter101_is_exact_not_description_inference(self):
        for query in self.queries:
            row = query.query("skill", 2898)["result"]["accepted_readable"]["selected_definition"]
            self.assertEqual(row["params"], {"param1": "101", "param2": "110"})
            self.assertEqual(row["execution"]["status"], "uncompiled")

    def test_original_six_prototype_payloads_unchanged(self):
        for new, old in zip(self.queries, self.original):
            for prototype in (55, 62, 64, 206, 207, 240):
                self.assertEqual(new.query("prototype", prototype)["result"], old.query("prototype", prototype)["result"])

    def test_cost_and_player_constraints_sources_unchanged(self):
        for new, old, catalog in zip(self.queries, self.original, self.catalogs):
            self.assertEqual(new.query("card", 65, star=5)["result"]["observed_current_cost"],
                             self.original_provider.card(catalog, 65))
            self.assertEqual(new.query("player_constraints", "standard")["result"],
                             self.original_provider.constraints(catalog, "standard"))
            self.assertEqual(new.query("rule", "rule:victory")["result"], old.query("rule", "rule:victory")["result"])

    def test_900_shadow_738_and_other114_families_not_promoted(self):
        domain = self.domain()
        for cat, query in zip(self.catalogs, self.queries):
            self.assertEqual(cat.skill(900)["attributes"]["Prototype"], "58")
            self.assertEqual(query.query("skill", 738)["result"]["accepted_readable"]["prototype"], 62)
            self.assertEqual(domain.skill(900, cat.provenance["manifest_sha256"], domains.LIBRARY)["status"], "Unknown")
            self.assertEqual(query.query("prototype", 93)["result"]["status"], "Unknown")
            self.assertEqual(len(query.base.readable.families) - len(query.base.readable.accepted), 114)

    def test_third_manifest_and_ELF_are_not_inherited(self):
        d = self.domain()
        self.assertEqual(d.prototype("0" * 64, domains.LIBRARY)["status"], "Unknown")
        self.assertEqual(d.prototype(self.manifests[0]["sha256"], "0" * 64)["status"], "Unknown")
        with self.assertRaises(ValueError):
            self.domain(manifests=self.manifests + [deepcopy(self.manifests[0])])

    def test_peer_full_flag_status_or_prototype_cannot_be_faked(self):
        for key, value in (("full_selected_scope_accepted", False), ("status", "PASS_CONSTRUCTOR_ONLY"), ("prototype", 62)):
            peer = deepcopy(self.peer)
            peer[key] = value
            with self.assertRaises(ValueError): self.domain(peer=peer)

    def test_peer_missing_criterion_or_blocker_rejected(self):
        for mode in ("missing", "blocker", "status"):
            peer = deepcopy(self.peer)
            key = next(iter(peer["criteria"]))
            if mode == "missing": peer["criteria"].pop(key)
            elif mode == "blocker": peer["criteria"][key]["remaining_blockers"] = ["not_complete"]
            else: peer["criteria"][key]["status"] = "partial"
            with self.assertRaises(ValueError): self.domain(peer=peer)

    def test_source_full_flag_status_and_criteria_rejected(self):
        for mode in ("flag", "status", "criteria"):
            spec = deepcopy(self.spec)
            if mode == "flag": spec["full_spec_accepted"] = False
            elif mode == "status": spec["spec_status"] = "partial"
            else: spec["criteria"].pop(next(iter(spec["criteria"])))
            with self.assertRaises(ValueError): self.domain(spec=spec)

    def test_canonicalID_and_typed_identity_rejected(self):
        for mode in ("leadingzero", "ID", "Prototype"):
            spec = deepcopy(self.spec)
            row = spec["scope"]["manifests"][0]["raw_selected_rows_unchanged"][0]
            if mode == "leadingzero": row["id"] = "0146"
            else: row["attributes"][mode] = "147" if mode == "ID" else "62"
            with self.assertRaises(ValueError): self.domain(spec=spec)

    def test_param_order_and_literal_cannot_repin_a_new_rule(self):
        for mode in ("order", "value"):
            spec = deepcopy(self.spec)
            row = spec["scope"]["manifests"][0]["raw_selected_rows_unchanged"][0]
            if mode == "order": row["children"].reverse()
            else: row["children"][1]["attributes"]["Value"] = row["params"]["param2"] = "60"
            with self.assertRaises(ValueError):
                self.domain(spec=spec).validate_catalog(self.catalogs[0])

    def test_condition_literal_and_primary_rows_cannot_change(self):
        for mode in ("condition", "primary"):
            spec = deepcopy(self.spec)
            if mode == "condition": spec["scope"]["manifests"][0]["raw_selected_rows_unchanged"][0]["attributes"]["Condition"] = "a23"
            else: spec["rows"] = []
            with self.assertRaises(ValueError): self.domain(spec=spec).validate_catalog(self.catalogs[0])

    def test_policy_or_descriptor_hash_tamper_rejected(self):
        policy = deepcopy(self.spec)
        policy["schema_version"] = "other"
        with self.assertRaises(ValueError): self.domain(policy=policy)
        descriptor = json.loads((R / "models/prototype40-manifest-selection-0433-v1.json").read_bytes())
        descriptor["source"]["sha256"] = "0" * 64
        descriptor["source_policy_evidence"] = deepcopy(descriptor["source"])
        with self.assertRaises(ValueError): domains.c40_domains_from_descriptor(R, descriptor)

    def test_whole_ledger_fullref_guard_preserved_for_new40(self):
        query = self.queries[0].base
        ledger = deepcopy(self.ledger)
        family = next(x for x in ledger["families"] if x["prototype"] == 40)
        family["accepted_full_spec"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            type(query.readable)(query.parent_readable, ledger, query.readable.additions, self.catalogs[0])

    def test_exact_six_family_prefix_unchanged(self):
        new = (R / "src/sanguo/manifest_domains.py").read_bytes()
        old = new[:37551]
        self.assertEqual((len(old), sha256(old).hexdigest()), (37551, "9a3b52888502348e26d0e6f7e1966f874bd40c2246d856d5dede97284df86fa8"))
        self.assertTrue(new.startswith(old))

    def test_binding_private_path_rejected_before_read(self):
        with patch.object(Path, "read_bytes", side_effect=AssertionError("must_not_read")):
            with self.assertRaises(ValueError):
                ApplicationQuery(self.catalogs[0], R, "outputs/private-folder/public.json")

    def test_CLI_data_and_overwrite_refused(self):
        with tempfile.TemporaryDirectory(dir=R / "outputs") as directory:
            target = Path(directory) / "existing.json"
            target.write_bytes(b"retained")
            for output in (str(target), str(R / "data/query7-must-not-write.json")):
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(cli(["skill", "2898", "--output", output]), 2)
            self.assertEqual(target.read_bytes(), b"retained")
        self.assertFalse((R / "data/query7-must-not-write.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
