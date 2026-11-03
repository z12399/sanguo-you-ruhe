"""Hypothesis verification contract tests. No ELF read, VM, or native battle."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'handoff/gpt-20261103/tools/hyp_verify.py'
SPEC = importlib.util.spec_from_file_location('handoff_hyp_verify_tests', PATH)
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)


class HypothesisFullCPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.genes = ['card68', 'card161@5', 'card164', 'card124', 'card152', 'card67', 'card81', 'card184']
        cls.request = verify.compose_request('1100', cls.genes, 5000)

    def test_before_after_star_is_explicit_and_owned_source_unchanged(self):
        item = self.request['lineup'][1]
        self.assertEqual(item['changed_fields'], {'stars': {'before': 4, 'after': 5}})
        self.assertEqual(item['observed_before_Card14']['stars'], 4)
        self.assertEqual(item['hypothetical_after_Card14']['stars'], 5)
        source = verify.io.read(verify.io.ROSTER)
        owned = next(r for r in source['cards'] if r['instance'] == 'card161')
        self.assertEqual(owned['observed_current_Card14']['stars'], 4)
        self.assertFalse(self.request['actual_owned_request'])
        self.assertEqual(self.request['derived_total_cost'], 137)
        self.assertIsNone(self.request['acquisition_verified'])

    def test_modifiers_match_fast_composer_effective_battle_inputs(self):
        from sanguo._guild_boss.search import compose_case
        for boss, genes in [('1001', ['card48+2260', 'card87~70+2253', 'card189+2259']),
                            ('1001', ['card212@3~80+2240']), ('1100', self.genes)]:
            with self.subTest(genes=genes):
                slow = verify.compose_request(boss, genes, 2000)
                fast = compose_case(verify.hyp.scenario_path(boss), genes, 2000, 8)
                effective = slow['effective']
                for field in ('native_replay_json', 'excluded_fields', 'max_native_turns', 'weekday_year_day', 'control'):
                    self.assertEqual(effective[field], fast[field])
                self.assertEqual(effective['boss_initialization']['response_fields'], fast['boss_initialization']['response_fields'])
                self.assertEqual(slow['derived_total_cost'], fast['cost'])
                self.assertNotEqual(effective['input_source'], fast['input_source'])

    def test_native_preflight_is_not_silently_replaced(self):
        for boss, genes, error in [('1001', ['new35'], 'new_cards_not_supported'),
                                   ('1002', ['card190'], 'boss_abandon'),
                                   ('1001', ['card48@4'], 'five_star_downgrade'),
                                   ('1001', ['card112~90'], 'level_not_reachable'),
                                   ('1001', ['card212+2267'], 'unobtainable'),
                                   ('1001', ['card87+2253'], '銘文階級')]:
            with self.subTest(genes=genes), self.assertRaisesRegex(ValueError, error):
                verify.compose_request(boss, genes, 0)

    def test_tampered_native_and_control_inputs_rejected(self):
        mutators = [
            lambda r: r['effective']['native_replay_json']['playerinfodown']['card'][0].update(attack=999999),
            lambda r: r['effective']['native_replay_json']['playerinfoup']['card'][0].update(stars=1),
            lambda r: r['effective']['boss_initialization']['response_fields'].update({'0x280': 12345}),
            lambda r: r['effective']['native_replay_json']['randinfo']['vectorrandom'].__setitem__(0, 0),
            lambda r: r['effective'].update(control='manual'),
            lambda r: r.update(actual_owned_request=True),
            lambda r: r['lineup'][1]['observed_before_Card14'].update(stars=5),
            lambda r: r['source_pins'].pop(),
        ]
        for index, mutate in enumerate(mutators):
            changed = deepcopy(self.request); mutate(changed)
            with self.subTest(index=index), self.assertRaisesRegex(ValueError, 'exact_reconstruction'):
                verify.validate_request(changed)

    def test_bad_source_pin_rejected_without_library_access(self):
        changed = deepcopy(self.request)
        changed['reconstruction']['base_scenario']['sha256'] = '0' * 64
        with mock.patch.object(verify, 'verify_library', side_effect=AssertionError('ELF must not be read')):
            with self.assertRaisesRegex(ValueError, 'exact_source_changed'):
                verify.validate_request(changed)

    def test_unchanged_native_helpers_and_constructor_are_identical(self):
        from sanguo._guild_boss import runner
        self.assertIs(verify._run_pass, runner._run_pass)
        self.assertIs(verify._before_original_start, runner._before_original_start)
        self.assertTrue(verify.constructor_derivation()['Engine_class_AST_equal'])

    def _temporary_plan(self):
        temp = tempfile.TemporaryDirectory(prefix='hyp-verify-test-', dir=ROOT / 'outputs')
        # Validate cleanup scope before TemporaryDirectory may recursively remove it.
        path = Path(temp.name).resolve()
        self.assertTrue(path.is_relative_to((ROOT / 'outputs').resolve()))
        self.assertNotEqual(path, (ROOT / 'outputs').resolve())
        self.addCleanup(temp.cleanup)
        out = verify.prepare_plan('1100', str(path / 'run'), self.genes, 5000,
                                  library=str(path / 'not-read-libMyGame.so'))
        return out

    def test_prepare_and_authorize_are_pure_and_new_namespace(self):
        from sanguo._guild_boss import runtime
        with mock.patch.object(verify, 'verify_library', side_effect=AssertionError('ELF must not be read')):
            out = self._temporary_plan()
            permit = verify.authorize(out / 'plan.json', out / 'authorization.json')
            verify.require_hypothesis_permit(permit, verify.execution_projection(permit['request']))
        with self.assertRaisesRegex(ValueError, 'unsupported_Guild_request_kind'):
            runtime.validated_request(self.request)
        with self.assertRaisesRegex(ValueError, 'validated_root_permit_required'):
            runtime.require_permit(permit, self.request)
        with self.assertRaisesRegex(ValueError, 'independent_hypothesis_permit'):
            verify.require_hypothesis_permit({'kind': permit['kind']}, verify.execution_projection(self.request))

    def test_in_memory_permit_or_projection_mutation_is_rejected(self):
        out = self._temporary_plan()
        permit = verify.authorize(out / 'plan.json', out / 'authorization.json')
        projection = verify.execution_projection(permit['request'])
        projection['native_replay_json']['playerinfodown']['card'][0]['hp'] += 1
        with self.assertRaisesRegex(ValueError, 'exact_execution_projection'):
            verify.require_hypothesis_permit(permit, projection)
        permit['plan']['budgets']['microsteps'] -= 1
        with self.assertRaisesRegex(ValueError, 'permit_payload_changed'):
            verify.require_hypothesis_permit(permit, verify.execution_projection(self.request))

    def test_plan_missing_dependency_and_no_CP_rejected(self):
        for kind in ('dependency', 'CP'):
            out = self._temporary_plan()
            path = out / 'plan.json'; plan = verify.io.read(path)
            if kind == 'dependency': plan['source_pins'].pop()
            else: plan['budgets']['checkpoint_replays'] = 0
            path.write_text(json.dumps(plan), encoding='utf-8')
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                verify.load_plan(path)

    def test_permit_auth_ref_replacement_with_valid_hash_but_denial_rejected(self):
        out = self._temporary_plan()
        permit = verify.authorize(out / 'plan.json', out / 'authorization.json')
        substitute = out / 'denied-authorization.json'
        substitute.write_text(json.dumps({'allowed': False}), encoding='utf-8')
        permit['auth_ref'] = verify.ref(substitute)
        with self.assertRaisesRegex(ValueError, 'exact_authorization_required'):
            verify.require_hypothesis_permit(permit, verify.execution_projection(self.request))

    def test_output_directory_is_exclusive(self):
        out = self._temporary_plan()
        with self.assertRaises(ValueError):
            verify.prepare_plan('1100', str(out), self.genes, 5000, library=str(out / 'missing.so'))

    def test_mocked_two_pass_orchestration_restores_and_saves_whole_raw(self):
        # Orchestration-only test double; no claim that this verifies guest effects.
        out = self._temporary_plan()
        engine = SimpleNamespace(restore=mock.Mock())
        observer = SimpleNamespace(cold_checkpoint=object(), legacy=SimpleNamespace(
            first_difference=lambda a, b: None if a == b else {'different': True}))
        semantic = {'full_views': [{'state': {'max_native_turns': 80}}], 'readonly_observer': {}, 'original_battle_end': True}
        measured = {'UI_curve_candidates': [{'UI_round': 40, 'candidate_cumulative_by_role': {'primary': 123}}]}
        with mock.patch.object(verify, 'build_hypothesis_battle', return_value=(engine, observer)), \
             mock.patch.object(verify, '_native_conflict_check', return_value=[]), \
             mock.patch.object(verify, '_run_pass', side_effect=[deepcopy(semantic), deepcopy(semantic)]), \
             mock.patch('sanguo._guild_boss.metrics.measure', return_value=measured):
            result = verify.run_authorized(out / 'plan.json', out / 'authorization.json', out / 'native')
        engine.restore.assert_called_once_with(observer.cold_checkpoint)
        self.assertTrue(result['whole_observed_semantics_CP_equal'])
        self.assertEqual(result['primary_known'], 123)
        self.assertEqual((result['native_main_ends'], result['CP_ends']), (1, 1))
        self.assertEqual((out / 'native/main.raw.json.gz').read_bytes(), (out / 'native/CP.raw.json.gz').read_bytes())

    def test_mocked_failed_CP_preserves_main_and_failure_without_success(self):
        out = self._temporary_plan()
        engine = SimpleNamespace(restore=mock.Mock())
        observer = SimpleNamespace(cold_checkpoint=object())
        semantic = {'full_views': [{'state': {'max_native_turns': 80}}], 'readonly_observer': {}, 'original_battle_end': True}
        with mock.patch.object(verify, 'build_hypothesis_battle', return_value=(engine, observer)), \
             mock.patch.object(verify, '_native_conflict_check', return_value=[]), \
             mock.patch.object(verify, '_run_pass', side_effect=[semantic, RuntimeError('synthetic CP failure')]):
            with self.assertRaisesRegex(RuntimeError, 'synthetic CP failure'):
                verify.run_authorized(out / 'plan.json', out / 'authorization.json', out / 'native')
        self.assertTrue((out / 'native/main.raw.json.gz').is_file())
        self.assertFalse((out / 'native/result.public.json').exists())
        failure = verify.io.read(out / 'native/failure.public.json')
        self.assertFalse(failure['accepted'])
        self.assertEqual(failure['native_ends_completed'], 1)


if __name__ == '__main__':
    unittest.main()
