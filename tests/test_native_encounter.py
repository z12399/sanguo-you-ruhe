from copy import deepcopy
import importlib.util
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sanguo.encounter_model import EncounterModel
from sanguo.game_catalog import GameCatalog, RUNTIME_MANIFEST
from sanguo.native_encounter import (
    NativeEncounter, NativeEncounterBattle, NativeEncounterError, _segments,
    XML_DELETING_DTOR, XML_DESTRUCTOR_BUDGET,
)
from sanguo.native_oracle import NativeOracleError


class BoundaryBattle:
    """Tests input boundaries only; no native loader or effect is emulated."""

    def __init__(self, digest):
        self.provider = SimpleNamespace(manifest_sha256=digest)
        self.lr = 0x10000000 + 0xA4FDAC
        self.oracle = SimpleNamespace(imports={"rand": 0x50000000}, stub_handlers={}, BASE=0x10000000,
            regs=SimpleNamespace(UC_ARM64_REG_LR=30), uc=SimpleNamespace(reg_read=lambda _r: self.lr))
        self.boundaries = []
        self.failure = None
        self.logic = None
        self.calls = []

    def get_config(self, filename, identifier):
        self.calls.append(("get_config", filename, identifier))
        return 0


class NativeEncounterBoundariesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = EncounterModel(GameCatalog(RUNTIME_MANIFEST))

    def setUp(self):
        self.battle = BoundaryBattle(self.model.catalog.provenance["manifest_sha256"])
        self.adapter = NativeEncounter(self.battle, self.model)

    def test_import_is_an_explicit_separate_initialization_boundary(self):
        self.assertIn("rand", self.battle.oracle.stub_handlers)
        self.assertEqual(self.battle.boundaries[-1]["kind"], "explicit_initialization_rng")
        self.assertIn("distinct from BattleRandom", self.battle.boundaries[-1]["semantics"])
        with self.assertRaisesRegex(NativeEncounterError, "already supplied"):
            NativeEncounter(self.battle, self.model)

    def test_libc_values_do_not_wrap_or_default_when_exhausted(self):
        self.adapter.active = "explicit-test-slot"
        self.adapter.rand_values = [0, 2147483647]
        self.assertEqual(self.adapter._rand(self.battle.oracle, []), 0)
        self.assertEqual(self.adapter._rand(self.battle.oracle, []), 2147483647)
        with self.assertRaisesRegex(NativeOracleError, "exhausted"):
            self.adapter._rand(self.battle.oracle, [])
        self.assertEqual(self.adapter.rand_position, 2)
        self.assertEqual([v["value"] for v in self.adapter.rand_calls], [0, 2147483647])

    def test_unrelated_native_rand_call_is_rejected_without_consumption(self):
        self.adapter.rand_values = [10]
        with self.assertRaisesRegex(NativeOracleError, "outside"):
            self.adapter._rand(self.battle.oracle, [])
        self.adapter.active = "explicit-test-slot"
        self.battle.lr = self.battle.oracle.BASE + 0xA4FDAD
        with self.assertRaisesRegex(NativeOracleError, "outside"):
            self.adapter._rand(self.battle.oracle, [])
        self.assertEqual(self.adapter.rand_position, 0)

    def test_manifest_mismatch_is_not_a_permitted_input_scope(self):
        other = BoundaryBattle("wrong-manifest")
        with self.assertRaisesRegex(NativeEncounterError, "manifests differ"):
            NativeEncounter(other, self.model)
        self.assertFalse(other.oracle.stub_handlers)

    def test_only_exact_indexed_paths_are_accepted(self):
        self.assertEqual(_segments("/Levels[1]/Story[2]/Difficulty[1]/Battle[1]"),
                         [("Levels", "1"), ("Story", "2"), ("Difficulty", "1"), ("Battle", "1")])
        for value in (None, "/Level", "/Level[0]", "/Level[-1]", "/Level[1]/../Battle[1]", "/Level[1]suffix"):
            with self.assertRaises(NativeEncounterError):
                _segments(value)

    def test_invalid_rand_values_never_enter_original_native_code(self):
        identifier = next(k for k, e in self.model.encounters.items() if e["card_parameter_binding"] == "legacy_level_descriptor")
        for values in (None, 1, [True], [-1], [1 << 31], [1.0]):
            with self.assertRaises(NativeEncounterError):
                self.adapter.resolve(identifier, rand_values=values)
        self.assertIsNone(self.adapter.failure)
        self.assertFalse(self.battle.calls)

    def test_experimental_bridge_requires_both_unknown_fields_and_attribution(self):
        resolution = {"cards": [], "manifest_sha256": self.battle.provider.manifest_sha256}
        self.adapter.resolutions.append(deepcopy(resolution))
        with self.assertRaisesRegex(NativeEncounterError, "explicit rune"):
            self.adapter.create_experimental_cards(resolution, rune_skill_ids=None, skin_ids=[],
                                                    bridge_source={"description": "synthetic test"})
        with self.assertRaisesRegex(NativeEncounterError, "attribution"):
            self.adapter.create_experimental_cards(resolution, rune_skill_ids=[], skin_ids=[], bridge_source={})
        self.assertFalse(self.battle.calls)

    def test_ignored_rune_attribute_stays_blocked_even_with_explicit_bridge_values(self):
        resolution = {"cards": [{"descriptor_resolved": True, "unconsumed_source_fields": ["rune"]}],
                      "manifest_sha256": self.battle.provider.manifest_sha256}
        self.adapter.resolutions.append(deepcopy(resolution))
        with self.assertRaisesRegex(NativeEncounterError, "remain blocked"):
            self.adapter.create_experimental_cards(resolution, rune_skill_ids=[0], skin_ids=[0],
                                                    bridge_source={"description": "synthetic test"})
        self.assertFalse(self.battle.calls)

    def test_only_hashed_xml_cleanup_entry_gets_the_larger_default_budget(self):
        native = object.__new__(NativeEncounterBattle)
        native.xml_destructor_budget_calls = []
        with patch("sanguo.native_battle.NativeBattle._call", return_value=123) as base:
            native._call(XML_DELETING_DTOR, 0x20000000)
            self.assertEqual(base.call_args.kwargs, {"instruction_limit": XML_DESTRUCTOR_BUDGET})
            native._call(0x9D7424, 0x20000100)
            self.assertEqual(base.call_args.kwargs, {})
            native._call(XML_DELETING_DTOR, 0x20000200, instruction_limit=77)
            self.assertEqual(base.call_args.kwargs, {"instruction_limit": 77})
        self.assertEqual(len(native.xml_destructor_budget_calls), 1)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and
                     importlib.util.find_spec("unicorn") and importlib.util.find_spec("elftools"),
                     "Explicit frozen library and optional native dependencies required")
class NativeEncounterExecutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = EncounterModel(GameCatalog(RUNTIME_MANIFEST))
        cls.battle = NativeEncounterBattle(os.environ["SANGUO_NATIVE_LIBRARY"], Path(__file__).resolve().parents[1],
                                 manifest=RUNTIME_MANIFEST)
        cls.adapter = NativeEncounter(cls.battle, cls.model)
        cls.battle.load_combat_config()
        for member in ("assets/config/TowerInfo.xml", "assets/config/ExpeditionInfo.xml"):
            cls.adapter._document(member)
        cls.point = cls.adapter.checkpoint()
        cls.capture = None
        cls.capture_records = []
        if os.environ.get("SANGUO_NATIVE_ENCOUNTER_CAPTURE"):
            root = Path(__file__).resolve().parents[1]
            cls.capture = Path(os.environ["SANGUO_NATIVE_ENCOUNTER_CAPTURE"]).resolve()
            if not cls.capture.is_relative_to(root / "outputs"):
                raise ValueError("Native test capture must stay in repository outputs")
            cls.capture.mkdir(parents=True, exist_ok=False)

    def setUp(self):
        self.adapter.restore(self.point)

    @classmethod
    def tearDownClass(cls):
        if cls.capture is not None:
            (cls.capture / "summary.json").write_bytes((json.dumps({"kind": "native_legacy_final_tests",
                "cases": cls.capture_records}, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    def test_fixed_random_card_random_inscription_and_special_victory_native_replay(self):
        m, adapter, battle = self.model, self.adapter, self.battle
        cases = [
            next(k for k, e in m.encounters.items() if e["resource"] == "TowerInfo" and not e["special_info"]
                 and all(c["selection_mode"] == "fixed" and not c["unconsumed_attributes"] for c in e["cards"])),
            next(k for k, e in m.encounters.items() if any(c["selection_mode"] == "random_card" for c in e["cards"])
                 and all(not c["unconsumed_attributes"] for c in e["cards"])),
            next(k for k, e in m.encounters.items() if any(c["selection_mode"] == "random_inscription" for c in e["cards"])
                 and not e["special_info"] and all(not c["unconsumed_attributes"] for c in e["cards"])),
            "encounter:TowerInfo:/Tower[1]/Level[19]/Battle[1]",
        ]
        for case_index, identifier in enumerate(cases):
            with self.subTest(encounter=identifier):
                def execute():
                    e = m.encounter(identifier)
                    draws = [10 for c in e["cards"] if c["selection_mode"].startswith("random_")]
                    resolved = adapter.resolve(identifier, rand_values=draws)
                    special_case = "Level[19]" in identifier
                    player = battle.create_card(592, 120, 5) if special_case else battle.create_card(220, 70, 3)
                    initial = adapter.start_experiment(resolved, player_cards=[player],
                        wall_hp=(1000000000, 1000000000), strategies=(None, None), max_turns=40 if special_case else 12,
                        battle_tape=bytes([1, 100, 50, 17, 91, 44, 2, 65]),
                        rune_skill_ids=[0] * len(e["cards"]), skin_ids=[0] * len(e["cards"]),
                        input_source={"description": "Synthetic six-field bridge and sides; rune/skin0 explicit; Card592 used as player only to exercise victory condition, not legal ownership/stage/carryover payload"})
                    self.assertFalse(initial["runtime_card_producer_verified"])
                    result = battle.run(max_steps=5000)
                    self.assertEqual(result["status"], "native_battle_end")
                    self.assertTrue(battle.input_readback["passed"])
                    condition_success = bool(battle._call(0x9D70B4, battle.logic))
                    if special_case:
                        self.assertEqual(battle.input_readback["special_info"]["native_before_start"]["victory_conditions"],
                                         [{"down": False, "type": 0, "value": 0}])
                        self.assertTrue(result["snapshots"][-1]["player_down_win"])
                        self.assertTrue(condition_success)
                    return {"initial": initial, "result": result, "condition_success": condition_success,
                            "receipt": adapter.receipt()}
                adapter.restore(self.point)
                first = execute()
                adapter.restore(self.point)
                second = execute()
                self.assertEqual(first, second)
                if self.capture is not None:
                    destination = self.capture / f"case-{case_index + 1}.json.gz"
                    raw = gzip.compress((json.dumps(first, ensure_ascii=False, indent=2) + "\n").encode("utf-8"), mtime=0)
                    destination.write_bytes(raw)
                    self.capture_records.append({"case": case_index + 1, "encounter_id": identifier,
                        "file": str(destination), "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                        "native_end": True, "replay_equal": True, "microsteps": first["result"]["microsteps"],
                        "condition_success": first["condition_success"]})


if __name__ == "__main__":
    unittest.main()
