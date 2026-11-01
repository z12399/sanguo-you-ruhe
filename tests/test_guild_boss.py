"""Portable host regression for Guild1101 CLI; no native execution or ELF reads.

Run with the repository's ordinary src package, for example:
    PYTHONPATH=src python -m unittest discover -s tests -p test_guild_boss.py
Only native dispatch and its post-native report are replaced in runtime tests.
"""
from copy import deepcopy
from pathlib import Path
import os
import tempfile
import unittest
from unittest import mock

from sanguo._guild_boss import context, io, metrics, report, runner, runtime, service


SCENARIO = 'models/guild-boss1101-scenario-example-v1.json'
RECORDED = 'models/guild-boss1101-recorded-scenario-v1.json'


class GuildBossCLITests(unittest.TestCase):
    def mutated_scenario(self, change):
        value = io.read(SCENARIO)
        change(value)
        original_read = io.read

        def read(name):
            return deepcopy(value) if name == 'in-memory-scenario.json' else original_read(name)

        with mock.patch.object(io, 'read', side_effect=read):
            return service.prepare('in-memory-scenario.json')

    def test_exact_sources_and_complete_owned_Card14(self):
        _, request, budget, binding = service.prepare(SCENARIO, ['card1', 'card2'])
        inventory = {row['instance']: row['observed_current_Card14'] for row in io.read(io.ROSTER)['cards']}
        expected = [inventory['card1'], inventory['card2']]
        actual = request['native_replay_json']['playerinfodown']['card']
        self.assertEqual(actual, expected)
        self.assertTrue(all(len(card) == 14 for card in actual))
        self.assertEqual(actual[0]['inscription'], 2177)
        self.assertEqual(actual[0]['locked'], 1)
        self.assertEqual(request['cost'], 34)
        self.assertEqual(budget['wall_seconds'], 180)
        self.assertEqual(request['control_profile'], 'arbitrary_owned_Auto_from_start_hypothesis')
        self.assertEqual(binding, service.check_sources())

    def test_unknown_and_repeated_aliases_rejected(self):
        for lineup in [['unknown-card'], ['card1', 'card1']]:
            with self.subTest(lineup=lineup), self.assertRaises(ValueError):
                service.prepare(SCENARIO, lineup)

    def test_unknown_fields_and_source_overrides_rejected(self):
        changes = [
            lambda x: x.update({'roster': 'another-source.json'}),
            lambda x: x['enemy_index_source'].update({'sha256': '0' * 64}),
            lambda x: x['attribution']['tuple']['source_refs'].append(
                {'file': 'README.md', 'bytes': 1, 'sha256': '0' * 64}),
        ]
        for index, change in enumerate(changes):
            with self.subTest(change=index), self.assertRaises(ValueError):
                self.mutated_scenario(change)

    def test_recorded_namespace_rejects_owned_lineup_override(self):
        _, request, budget, _ = service.prepare(RECORDED)
        self.assertEqual(request['control_profile'], 'recorded_manual5-2-3_then_recorded_Auto')
        self.assertIsNone(request['cross_namespace_UID_mapping'])
        self.assertEqual(budget['checkpoint_replays'], 1)
        with self.assertRaisesRegex(ValueError, 'namespace'):
            service.prepare(RECORDED, ['card1'])

    def test_check_and_run_share_runtime_budget_caps(self):
        service.validate_budget({'wall_seconds': 600, 'microsteps': 20000,
                                 'events': 200000, 'checkpoint_replays': 1})
        for field, value in [('wall_seconds', 601), ('microsteps', 20001), ('events', 200001)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.mutated_scenario(lambda x: x['budgets'].update({field: value}))

    def test_duplicate_JSON_and_implicit_rng_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate_JSON_key'):
            io.strict(b'{"a":1,"a":2}')
        with self.assertRaises(ValueError):
            self.mutated_scenario(lambda x: x.pop('random_tape'))

    def test_library_required_before_any_output_or_authorization(self):
        with tempfile.TemporaryDirectory(prefix='guild-cli-test-', dir=context.ROOT / 'outputs') as name:
            parent = Path(name).resolve()
            self.assertTrue(parent.is_relative_to((context.ROOT / 'outputs').resolve()))
            out = parent / 'not-created'
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop('SANGUO_NATIVE_LIBRARY', None)
                with self.assertRaisesRegex(ValueError, 'requires_library'):
                    service.execute(SCENARIO, out, lineup=['card1', 'card2'])
            self.assertFalse(out.exists())

    def test_output_containment_and_existing_directory_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outputs_child'):
            context.new_output(context.ROOT / 'outside-outputs')
        with self.assertRaises(ValueError):
            context.new_output(context.ROOT / 'outputs')
        with self.assertRaisesRegex(ValueError, 'traversal'):
            context.locate('../escape.json')
        with tempfile.TemporaryDirectory(prefix='guild-cli-test-', dir=context.ROOT / 'outputs') as name:
            self.assertTrue(Path(name).resolve().is_relative_to((context.ROOT / 'outputs').resolve()))
            with self.assertRaisesRegex(ValueError, 'already_exists'):
                context.new_output(name)

    def actual_runtime_gate(self, scenario, expected_profile, lineup=None):
        with tempfile.TemporaryDirectory(prefix='guild-cli-test-', dir=context.ROOT / 'outputs') as name:
            parent = Path(name).resolve()
            self.assertTrue(parent.is_relative_to((context.ROOT / 'outputs').resolve()))
            out = parent / 'host-only'
            calls = []

            def stop_before_native(plan_path, auth_path, native_out):
                plan, request = runtime.load_plan(plan_path)
                permit = runtime.authorize(plan_path, auth_path)
                runtime.require_permit(permit, request)
                self.assertEqual(request['kind'], expected_profile)
                self.assertEqual(permit['request'], request)
                self.assertIs(permit['_seal'], runtime._PERMIT_SEAL)
                self.assertEqual(plan['maximum_native_ends'], 2)
                self.assertEqual(plan['budgets']['checkpoint_replays'], 1)
                self.assertFalse(native_out.exists())
                bad_auth = io.read(auth_path)
                bad_auth['budgets'] = {**bad_auth['budgets'], 'events': 1}
                bad_auth_path = out / 'negative-auth-host-fixture.json'
                runtime.save_new(bad_auth_path, bad_auth)
                with self.assertRaisesRegex(ValueError, 'exact_budget_authorization'):
                    runtime.authorize(plan_path, bad_auth_path)
                bad_request = deepcopy(request)
                bad_request['control_profile'] = 'changed-request'
                with self.assertRaisesRegex(ValueError, 'permit_exact_request'):
                    runtime.require_permit(permit, bad_request)
                calls.append(request['control_profile'])

            with mock.patch.object(runner, 'run_authorized', side_effect=stop_before_native) as dispatch:
                with mock.patch.object(report, 'publish', return_value={'status': 'host-only'}):
                    result = service.execute(scenario, out, lineup=lineup,
                                             library=str(parent / 'not-opened-host-fixture.so'))
            self.assertEqual(dispatch.call_count, 1)
            self.assertEqual(result, {'status': 'host-only'})
            self.assertEqual(len(calls), 1)
            self.assertFalse((out / 'native').exists())
            self.assertFalse((out / 'summary.json').exists())
            return calls[0]

    def test_actual_runtime_load_and_authorize_conditional(self):
        control = self.actual_runtime_gate(SCENARIO, 'conditional_Guild_native_request_draft', ['card1', 'card2'])
        self.assertEqual(control, 'arbitrary_owned_Auto_from_start_hypothesis')

    def test_actual_recorded_lazy_import_and_authorize_regression(self):
        # v1 service.check passed but this real lazy recorded branch raised
        # ModuleNotFoundError('scenario001'); do not mock validated_request.
        control = self.actual_runtime_gate(RECORDED, 'recorded_Guild1101_calibration_request_draft')
        self.assertEqual(control, 'recorded_manual5-2-3_then_recorded_Auto')

    def test_unknown_gross_and_server_score_stay_separate_from_net(self):
        state = {'events': [], 'registry': {'boss': {'role': 'primary', 'initial': {'hp': 100}, 'last': {'hp': 40}}},
                 'curve': [{'UI_round': 0, 'cards': [{'instance': 'boss', 'hp': 100}]},
                           {'UI_round': 1, 'cards': [{'instance': 'boss', 'hp': 40}]}]}
        value = metrics.measure(state, io.read('models/guild-boss1101-score-hypotheses-v1.json'))
        self.assertIsNone(value['original_primary_gross_available_HP_damage'])
        self.assertEqual(value['interval_nets_not_damage'][0]['raw_interval_net_HP_decrease_not_damage'], 60)
        for row in report.project_curve(value, state):
            self.assertIsNone(row['certified_gross'])
            self.assertIsNone(row['server_score'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
