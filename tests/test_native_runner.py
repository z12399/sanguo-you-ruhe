from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from sanguo.native_oracle import NativeOracleError
from sanguo.native_runner import NativeScenarioError, run_native_scenario, validate_scenario


def sample(manifest, digest):
    card = {"card_id": 10, "level": 70, "stars": 5, "inscription_skill_id": 0, "rune_skill_id": 0, "skin_id": 0}
    side = {"wall_hp": 10000, "cards": [card], "extra_cards": [], "extra_skill_ids": [], "strategy": None}
    return {"id": "native-test", "domain": "hypothesis", "input_source": "synthetic-explicit-test",
            "configuration": {"manifest": manifest, "sha256": digest}, "random_tape": [1, 50, 100],
            "max_native_turns": 40, "max_steps": 2000, "sides": {"down": deepcopy(side), "up": deepcopy(side)}}


class Backend:
    instance = None

    def __init__(self, *args, **kwargs):
        Backend.instance = self
        self.loaded = False
        self.cards = []

    def load_combat_config(self):
        self.loaded = True

    def create_card(self, identifier, **fields):
        assert self.loaded
        self.cards.append({"id": identifier, **fields})
        return len(self.cards)

    def initialize_battle(self, down, up, **options):
        self.options = options
        self.decks = (down, up)

    def run(self, **options):
        return {"status": "native_battle_end", "microsteps": 5, "snapshots": [{"battle_end": True}]}

    def receipt(self):
        return {"test_backend": True, "inputs_checked": self.options}


class NativeRunnerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.raw = b'{"kind":"test-only"}\n'
        (self.root/"manifest.json").write_bytes(self.raw)
        self.scenario = sample("manifest.json", sha256(self.raw).hexdigest())

    def run_case(self, value=None, factory=Backend):
        return run_native_scenario(value or self.scenario, library="test-only-no-library-read",
                                   repository=self.root, backend_factory=factory)

    def test_inscription_rune_and_skin_are_separate_explicit_fields(self):
        self.scenario["sides"]["down"]["cards"][0].update(inscription_skill_id=100, rune_skill_id=200, skin_id=300)
        before = deepcopy(self.scenario)
        result = self.run_case()
        self.assertEqual(result["status"], "completed")
        self.assertFalse(result["game_validated"])
        self.assertEqual(Backend.instance.cards[0], {"id": 10, "level": 70, "stars": 5,
                         "blessing1": 100, "blessing2": 200, "skin": 300})
        self.assertEqual(Backend.instance.options["tape"], bytes([1, 50, 100]))
        self.assertEqual(Backend.instance.options["wall_hp"], (10000, 10000))
        self.assertEqual(self.scenario, before)

    def test_missing_or_unhandled_inputs_never_get_defaults(self):
        for change in (lambda x: x.pop("max_native_turns"),
                       lambda x: x.update(boss_mode=1),
                       lambda x: x["sides"]["down"]["cards"][0].pop("rune_skill_id"),
                       lambda x: x.update(max_steps=True),
                       lambda x: x.update(random_tape=[0]),
                       lambda x: x.update(domain="verified")):
            value = deepcopy(self.scenario)
            change(value)
            with self.subTest(value=value), self.assertRaises(NativeScenarioError):
                self.run_case(value)

    def test_manifest_mismatch_is_rejected_before_backend(self):
        self.scenario["configuration"]["sha256"] = "0"*64
        def forbidden(*args, **kwargs):
            self.fail("Backend was initialized with a conflicting source")
        with self.assertRaises(NativeScenarioError):
            self.run_case(factory=forbidden)

    def test_nonempty_extra_skills_are_blocked_before_any_backend_for_either_side(self):
        def forbidden(*args, **kwargs):
            self.fail("Backend must not start for an unresolved extra-skill producer")
        for side in ("down", "up"):
            value = deepcopy(self.scenario)
            value["sides"][side]["extra_skill_ids"] = [21]
            with self.subTest(side=side), self.assertRaisesRegex(NativeScenarioError, "current-skill iterator"):
                self.run_case(value, factory=forbidden)

    def test_preplaced_extra_cards_remain_distinct_from_blocked_extra_skills(self):
        for side in self.scenario["sides"].values():
            side["extra_cards"] = deepcopy(side["cards"])
            side["cards"] = []
        result = self.run_case()
        self.assertEqual(result["status"], "completed")
        self.assertEqual(Backend.instance.decks, ([], []))
        self.assertEqual(Backend.instance.options["extra_cards"], ((1,), (2,)))

    def test_bootstrap_and_midbattle_failures_have_no_native_result(self):
        def failed_bootstrap(*args, **kwargs):
            raise NativeOracleError("unimplemented native import")
        result = self.run_case(factory=failed_bootstrap)
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["native"])
        class Failed(Backend):
            def run(self, **options):
                raise NativeOracleError("event budget")
        result = self.run_case(factory=Failed)
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["native"])

    def test_incomplete_backend_cannot_be_completed(self):
        class Incomplete(Backend):
            def run(self, **options):
                return {"status": "native_battle_end", "snapshots": [{"battle_end": False}]}
        self.assertEqual(self.run_case(factory=Incomplete)["status"], "failed")

    def test_special_info_requires_manifest_source_and_no_double_preplacement(self):
        self.scenario["special_info"] = {"member": "assets/config/LevelInfo.xml", "node_path": "/Root[1]/SpecialInfo[1]"}
        self.assertEqual(self.run_case()["status"], "completed")
        self.assertEqual(Backend.instance.options["special_info"], self.scenario["special_info"])
        self.scenario["sides"]["down"]["extra_cards"] = deepcopy(self.scenario["sides"]["down"]["cards"])
        with self.assertRaises(NativeScenarioError):
            validate_scenario(self.scenario)


if __name__ == "__main__":
    unittest.main()
