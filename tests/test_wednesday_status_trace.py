"""Fake-oracle/pure-file acceptance; no VM construction or ELF read."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import gzip
import importlib.util
import json
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('wednesday_status_trace_test_subject', ROOT / 'tools/wednesday_status_trace.py')
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
from sanguo._guild_boss.legacy_contracts import first_difference


class MemoryLog:
    def __init__(self):
        self.rows = []

    def save(self, stage, value):
        self.rows.append((stage, deepcopy(value)))


class FakeOracle:
    BASE, RETURN, STACK, STACK_SIZE = 0x10000000, 0x60000000, 0x70000000, 0x10000

    def __init__(self):
        self.memory, self.allocations, self.freed_allocations = {}, {}, {}
        self.reads, self.registers, self.writes = [], {}, 0
        names = ['X' + str(i) for i in range(31)] + ['W' + str(i) for i in range(31)] + ['SP', 'PC', 'LR']
        self.regs = SimpleNamespace(**{'UC_ARM64_REG_' + name: name for name in names})
        self.uc = SimpleNamespace(reg_read=lambda name: self.registers.get(name, 0), mem_read=self.mem_read)
        self.put_region(self.STACK, self.STACK_SIZE)
        self.registers.update(SP=self.STACK + 0x8000, PC=self.RETURN, LR=self.RETURN)

    def put_region(self, address, size):
        self.memory.update({address + i: 0 for i in range(size)})

    def allocate(self, address, size):
        self.allocations[address] = size
        self.put_region(address, size)

    def put(self, address, value, size=4):
        raw = int(value & ((1 << (size * 8)) - 1)).to_bytes(size, 'little')
        for i, byte in enumerate(raw):
            self.memory[address + i] = byte
        self.writes += 1

    def mem_read(self, address, size):
        self.reads.append((address, size))
        return bytes(self.memory[address + i] for i in range(size))

    def read32(self, address, signed=False):
        return int.from_bytes(self.mem_read(address, 4), 'little', signed=signed)

    def read64(self, address):
        return int.from_bytes(self.mem_read(address, 8), 'little')


class FakeGate:
    def __init__(self):
        self.events = self.steps = self.checks = 0

    def check(self):
        self.checks += 1


def fixture():
    oracle = FakeOracle()
    state = {'step': 0, 'phase_label': 'source_initialization', 'by_pointer': {}, 'next_id': 1, 'events': []}
    engine = SimpleNamespace(oracle=oracle, logic=None)
    setattr(engine, T.STATE, state)
    forbidden = lambda *a, **k: (_ for _ in ()).throw(AssertionError('original observer must not be called'))
    observer = SimpleNamespace(identity_for=forbidden, card=forbidden, discover_zones=forbidden, emit=forbidden)
    gate, log = FakeGate(), MemoryLog()
    hooks = T.io.read(T.SOURCE)['hook_map']
    tap = T.StatusTap(engine, observer, gate, log, hooks, install=False)
    return tap, oracle, state, gate, log


def add_card(oracle, pointer=0x20000000, *, wound=60, curse=1):
    oracle.allocate(pointer, 0x300)
    for offset, value in ((0x48, 777), (0x84, 100), (0x8c, 1000), (0x94, 2), (0x10, 0)):
        oracle.put(pointer + offset, value)
    for type_id, value in ((6, wound), (7, curse)):
        if value is None:
            continue
        obj = pointer + 0x1000 + type_id * 0x100
        oracle.allocate(obj, 0x20)
        oracle.put(obj + 8, value)
        oracle.put(obj + 12, type_id)
        oracle.put(obj + 0x18, pointer, 8)
        oracle.put(pointer + 0x108 + type_id * 8, obj, 8)
    return pointer


class SourceAndPlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='status-pure-test-', dir=ROOT / 'outputs')
        self.base = Path(self.tmp.name).resolve()
        self.assertTrue(self.base.is_relative_to((ROOT / 'outputs').resolve()))
        self.addCleanup(self.tmp.cleanup)

    def prepared(self, case='1002-A8412'):
        return T.prepare(case, self.base / 'fresh')

    def rewrite(self, path, value):
        path.write_bytes(T.runtime.encoded(value))

    def test_source_map_complete_and_instruction_change_rejected(self):
        source = T.sources()
        self.assertEqual((source['original_function_count'], len(source['hook_map']), len(source['offset_checks'])), (18, 28, 15))
        bad = deepcopy(source)
        bad['hook_map'][0]['instruction'] = 'ret'
        with self.assertRaisesRegex(ValueError, 'instruction_mismatch'):
            T.validate_source_map(bad)

    def test_both_cases_and_prepare_are_pure_with_new_inner_plan(self):
        old_read = Path.read_bytes
        def no_elf(path, *a, **k):
            if path.suffix.lower() == '.so':
                raise AssertionError('ELF read forbidden in pure preparation')
            return old_read(path, *a, **k)
        # The original pure rotation parser imports native class definitions;
        # explicitly guard their constructors rather than assert no such module.
        with mock.patch.object(Path, 'read_bytes', no_elf), \
             mock.patch('sanguo.native_oracle.NativeOracle.__init__', side_effect=AssertionError('no VM')) as oracle_ctor, \
             mock.patch('sanguo.native_battle.NativeBattle.__init__', side_effect=AssertionError('no battle')) as battle_ctor:
            T.case_sources('1012-C8404')
            out = self.prepared()
            permit = T.authorize(out / 'status-plan.json', out / 'status-authorization.json')
        oracle_ctor.assert_not_called()
        battle_ctor.assert_not_called()
        plan = permit['plan']
        self.assertNotEqual(plan['inner_plan'], plan['baseline']['sources']['plan'])
        self.assertNotEqual(plan['inner_authorization'], plan['baseline']['sources']['authorization'])
        self.assertFalse((ROOT / plan['one_use_marker']).exists())
        self.assertFalse((ROOT / plan['native_output']).exists())
        T.assert_same_input(permit['inner']['request'], T.io.read(plan['baseline']['sources']['request']['file']))
        import sys
        self.assertNotIn('sanguo.native_replay', sys.modules)

    def test_old_inner_plan_cannot_be_outer_authorization(self):
        _, case, _, _ = T.case_sources('1002-A8412')
        with self.assertRaisesRegex(ValueError, 'outer_plan_namespace'):
            T.authorize(case['sources']['plan']['file'], case['sources']['authorization']['file'])

    def test_outer_auth_denial_and_hook_tampering_rejected(self):
        out = self.prepared()
        auth_path = out / 'status-authorization.json'
        auth = T.io.read(auth_path)
        auth['allowed'] = False
        self.rewrite(auth_path, auth)
        with self.assertRaisesRegex(ValueError, 'exact_outer_authorization'):
            T.authorize(out / 'status-plan.json', auth_path)
        plan_path = out / 'status-plan.json'
        plan = T.io.read(plan_path)
        plan['hook_map'][0]['va'] = '0x9d0000'
        self.rewrite(plan_path, plan)
        self.rewrite(auth_path, T._expected_auth(plan_path, plan))
        with self.assertRaisesRegex(ValueError, 'plan_exact_reconstruction'):
            T.authorize(plan_path, auth_path)

    def test_outer_ref_to_consumed_baseline_inner_rejected(self):
        out = self.prepared()
        path = out / 'status-plan.json'
        plan = T.io.read(path)
        plan['inner_plan'] = plan['baseline']['sources']['plan']
        plan['inner_authorization'] = plan['baseline']['sources']['authorization']
        self.rewrite(path, plan)
        self.rewrite(out / 'status-authorization.json', T._expected_auth(path, plan))
        with self.assertRaisesRegex(ValueError, 'plan_exact_reconstruction'):
            T.authorize(path, out / 'status-authorization.json')

    def test_seal_and_in_memory_permit_change_rejected(self):
        out = self.prepared()
        permit = T.authorize(out / 'status-plan.json', out / 'status-authorization.json')
        with self.assertRaisesRegex(ValueError, 'independent_sealed'):
            T.require_permit(permit['inner'])
        permit['inner']['request']['max_native_turns'] += 1
        with self.assertRaisesRegex(ValueError, 'inner_permit_changed'):
            T.require_permit(permit)

    def test_input_equality_does_not_drop_any_other_field(self):
        original = {'scenario_file': {'file': 'old'}, 'native_replay_json': {'n': 1}, 'budgets': {'events': 100}}
        new = deepcopy(original)
        new['scenario_file'] = {'file': 'new'}
        T.assert_same_input(new, original)
        new['budgets']['events'] = 101
        with self.assertRaisesRegex(ValueError, 'differs_beyond'):
            T.assert_same_input(new, original)

    def test_one_use_marker_blocks_before_ELF_or_native(self):
        out = self.prepared()
        T.runtime.save_new(out / 'status-run-started.json', {'already_consumed': True})
        old_read = Path.read_bytes
        def no_elf(path, *a, **k):
            if path.suffix.lower() == '.so':
                raise AssertionError('ELF read forbidden after consumed marker')
            return old_read(path, *a, **k)
        with mock.patch.object(Path, 'read_bytes', no_elf):
            with self.assertRaises(FileExistsError):
                T.run_authorized(out / 'status-plan.json', out / 'status-authorization.json')
        self.assertFalse((out / 'native-status').exists())


class ReadonlyTraceTests(unittest.TestCase):
    def test_allocation_null_freed_and_unknown_are_distinct_and_unread(self):
        tap, oracle, state, gate, log = fixture()
        pointer = add_card(oracle, wound=None, curse=None)
        row = tap.read_card(pointer)
        self.assertEqual(row['Wound6']['readability'], 'null')
        self.assertIsNone(row['Wound6']['value_signed32'])
        oracle.freed_allocations[pointer] = oracle.allocations.pop(pointer)
        before_reads = len(oracle.reads)
        freed = tap.read_card(pointer, allow_freed=True)
        self.assertEqual(freed['readability'], 'freed')
        self.assertIsNone(freed['Wound6'])
        self.assertEqual(len(oracle.reads), before_reads)
        self.assertEqual(tap.allocation(pointer + 0x9000, 16)['readability'], 'unknown_allocation')

    def test_freed_status_and_short_card_fail_with_saved_readability(self):
        tap, oracle, state, gate, log = fixture()
        pointer = add_card(oracle)
        obj = oracle.read64(pointer + 0x138)
        oracle.freed_allocations[obj] = oracle.allocations.pop(obj)
        before = len(oracle.reads)
        with self.assertRaisesRegex(ValueError, 'affliction_object:freed'):
            tap.read_card(pointer)
        self.assertFalse(any(obj <= a < obj + 0x20 for a, n in oracle.reads[before:]))
        self.assertEqual(tap.read_failures[-1]['readability'], 'freed')
        self.assertEqual(log.rows[-1][1]['kind'], 'readability_failure')
        oracle.allocate(pointer + 0x5000, 0x100)
        with self.assertRaisesRegex(ValueError, 'insufficient_range'):
            tap.read_card(pointer + 0x5000)

    def test_type_and_owner_mismatch_preserve_read_values(self):
        tap, oracle, state, gate, log = fixture()
        pointer = add_card(oracle)
        obj = oracle.read64(pointer + 0x140)
        oracle.put(obj + 12, 6)
        with self.assertRaisesRegex(ValueError, 'unexpected_object_type'):
            tap.read_card(pointer)
        self.assertEqual(tap.read_failures[-1]['type_signed32'], 6)
        oracle.put(obj + 12, 7)
        oracle.put(obj + 0x18, pointer + 1, 8)
        with self.assertRaisesRegex(ValueError, 'unexpected_object_owner'):
            tap.read_card(pointer)

    def test_every_snapshot_is_readonly_and_uses_existing_identity_only(self):
        tap, oracle, state, gate, log = fixture()
        pointer = add_card(oracle)
        state['by_pointer'][hex(pointer)] = 'guest-card-0009'
        before_state, before_memory, before_writes = deepcopy(state), deepcopy(oracle.memory), oracle.writes
        tap.active = True
        tap.host_projection(0)
        self.assertEqual(state, before_state)
        self.assertEqual(oracle.memory, before_memory)
        self.assertEqual(oracle.writes, before_writes)
        self.assertEqual((gate.events, gate.steps), (0, 0))
        self.assertEqual(tap.snapshots[0]['existing_original_by_pointer'], {hex(pointer): 'guest-card-0009'})
        self.assertEqual(tap.snapshots[0]['cards'][0]['Wound6']['value_signed32'], 60)
        self.assertEqual(tap.snapshots[0]['cards'][0]['Curse7']['value_signed32'], 1)

    def test_heal_records_native_values_and_returns_without_altering_observer(self):
        tap, oracle, state, gate, log = fixture()
        p = add_card(oracle)
        before_state = deepcopy(state)
        oracle.registers.update(X0=p, X1=200, W1=200, LR=oracle.BASE + 0x9f0000)
        tap.active = True
        tap._visit(None, oracle.BASE + 0x9dd3a8, 4, None)
        oracle.registers.update(W10=80, W8=1000, W9=100)
        tap._visit(None, oracle.BASE + 0x9dd3f8, 4, None)
        oracle.put(p + 0x84, 180)
        oracle.registers.update(W0=777)
        tap._visit(None, oracle.BASE + 0x9f0000, 4, None)
        self.assertEqual(tap.events[0]['before']['HP'], 100)
        self.assertEqual(tap.events[1]['W10_raw'], 80)
        self.assertEqual(tap.events[-1]['after']['HP'], 180)
        self.assertEqual(tap.events[-1]['W0_signed32_raw'], 777)
        self.assertEqual(state, before_state)
        self.assertFalse(tap.frames)

    def test_nested_and_tail_return_pairing_then_host_sentinel_flush(self):
        tap, oracle, state, gate, log = fixture()
        p = add_card(oracle)
        initial_sp = oracle.registers['SP']
        oracle.registers.update(X0=p, LR=oracle.RETURN)
        tap.active = True
        tap._visit(None, oracle.BASE + 0x9de29c, 4, None)
        oracle.registers.update(X0=p, SP=initial_sp - 0x40, LR=oracle.BASE + 0x9de37c)
        tap._visit(None, oracle.BASE + 0x9de440, 4, None)
        tap._visit(None, oracle.BASE + 0x9de37c, 4, None)
        self.assertEqual(len(tap.frames), 1)
        oracle.registers.update(SP=initial_sp, PC=oracle.RETURN)
        # Simulates the original leave tail target eventually returning to host.
        tap.host_projection(0)
        self.assertFalse(tap.frames)
        returns = [e for e in tap.events if e['kind'] == 'return']
        self.assertEqual([r['name'] for r in returns], ['removeAfflictionAll', 'onLeaveField'])

    def test_unclosed_frame_rejected_at_host_boundary(self):
        tap, oracle, state, gate, log = fixture()
        p = add_card(oracle)
        oracle.registers.update(X0=p, LR=oracle.BASE + 0x9f0000)
        tap.active = True
        tap._visit(None, oracle.BASE + 0x9dd3a8, 4, None)
        with self.assertRaisesRegex(ValueError, 'unclosed_frame'):
            tap.host_projection(0)
        self.assertEqual(tap.events[-1]['kind'], 'frame_failure')

    def test_reset_produces_equal_complete_pass_without_old_event_reuse(self):
        tap, oracle, state, gate, log = fixture()
        p = add_card(oracle)
        state['by_pointer'][hex(p)] = 'guest-card-0001'
        raws = []
        for _ in range(2):
            tap.active = False
            tap.reset()
            oracle.registers.update(X0=p, LR=oracle.RETURN, PC=oracle.RETURN)
            tap.active = True
            tap._visit(None, oracle.BASE + 0x9dd3a8, 4, None)
            tap.host_projection(0)
            raws.append(tap.snapshot())
        self.assertEqual(raws[0], raws[1])
        self.assertEqual(raws[1]['events'][0]['id'], 1)
        self.assertEqual(len(raws[1]['events']), 2)
        self.assertEqual(len(raws[1]['snapshots']), 1)

    def test_P53_actual_candidate_count_and_stack_bounds(self):
        tap, oracle, state, gate, log = fixture()
        p = add_card(oracle)
        skill, node = 0x21000000, 0x22000000
        oracle.allocate(skill, 0x100)
        oracle.allocate(node, 0x20)
        oracle.put(skill + 0x38, p, 8)
        oracle.put(node + 0x10, p, 8)
        oracle.put(oracle.registers['SP'] + 0x30, 1, 8)
        oracle.registers.update(X0=skill, X20=node, W0=1)
        tap.active = True
        tap._visit(None, oracle.BASE + 0x9ebe34, 4, None)
        tap._visit(None, oracle.BASE + 0x9ec140, 4, None)
        tap._visit(None, oracle.BASE + 0x9ec14c, 4, None)
        self.assertEqual(tap.events[-1]['candidate']['Curse7']['value_signed32'], 1)
        self.assertEqual(tap.events[-1]['selected_list_count_raw'], 1)
        oracle.put(oracle.registers['SP'] + 0x30, 0, 8)
        tap._visit(None, oracle.BASE + 0x9ec180, 4, None)
        self.assertEqual(tap.events[-1]['selected_list_count_raw'], 0)
        oracle.registers['SP'] = oracle.STACK - 0x100
        with self.assertRaisesRegex(ValueError, 'outside_fixed_stack'):
            tap._visit(None, oracle.BASE + 0x9ec180, 4, None)

    def test_full_comparison_rejects_middle_event_id_and_status_change(self):
        baseline = {'events': [{'id': 1, 'HP': 8}, {'id': 2, 'HP': 7}], 'terminal': 99}
        runs = [deepcopy(baseline), deepcopy(baseline)]
        traces = [{'events': [{'Wound': 100}], 'terminal': 0}, {'events': [{'Wound': 100}], 'terminal': 0}]
        self.assertTrue(all(v is None for v in T.compare_all(runs, traces, None, first_difference).values()))
        runs[1]['events'][0]['id'] = 9
        traces[1]['events'][0]['Wound'] = 0
        result = T.compare_all(runs, traces, None, first_difference)
        self.assertIsNotNone(result['original_main_CP'])
        self.assertIsNotNone(result['sidecar_main_CP'])
        self.assertIsNone(result['original_main_vs_saved_baseline'])
        baseline['events'][0]['HP'] = 9
        self.assertIsNotNone(T.compare_all(runs, traces, first_difference(runs[0], baseline), first_difference)['original_main_vs_saved_baseline'])

    def test_sidecar_journal_preserves_original_bytes_and_failure_raw(self):
        with tempfile.TemporaryDirectory(prefix='status-log-test-', dir=ROOT / 'outputs') as name:
            base = Path(name).resolve()
            self.assertTrue(base.is_relative_to((ROOT / 'outputs').resolve()))
            a, b = base / 'a', base / 'b'
            a.mkdir(); b.mkdir()
            original, wrapped = T.runtime.Journal(a), T.StatusJournal(b)
            calls = []
            wrapped.tap = SimpleNamespace(active=True, host_projection=lambda i: calls.append(i))
            for stage, value in [('unrelated', {'n': 1}), (T.PROJECTION_STAGE, {'microstep': 0})]:
                original.save(stage, value)
                wrapped.save(stage, value)
            original.close(); wrapped.close()
            self.assertEqual((a / 'raw-progress.public.jsonl').read_bytes(), (b / 'raw-progress.public.jsonl').read_bytes())
            self.assertEqual(calls, [0])
            tap, oracle, state, gate, log = fixture()
            with self.assertRaises(ValueError):
                tap.read_card(0x9999)
            receipt = T.preserve_status_failure(base, tap)
            self.assertIsNotNone(receipt['saved'])
            raw = json.loads(gzip.decompress((ROOT / receipt['saved']['file']).read_bytes()))
            self.assertEqual(raw['readability_failures'][0]['readability'], 'unknown_allocation')
            self.assertFalse((base / 'result.public.json').exists())

    def test_whole_raw_byte_comparison_includes_compression_and_format(self):
        with tempfile.TemporaryDirectory(prefix='status-byte-test-', dir=ROOT / 'outputs') as name:
            base = Path(name).resolve()
            self.assertTrue(base.is_relative_to((ROOT / 'outputs').resolve()))
            a = T.runtime.save_new(base / 'a.json.gz', {'events': [{'id': 1}], 'end': 7}, compressed=True)
            b = T.runtime.save_new(base / 'b.json.gz', {'events': [{'id': 1}], 'end': 7}, compressed=True)
            same = T.compare_raw_bytes([a, b])
            self.assertTrue(same['compressed_all_bytes_equal'])
            self.assertTrue(same['decompressed_all_bytes_equal'])
            (base / 'c.json.gz').write_bytes(gzip.compress(b'{"events":[{"id":1}],"end":7}', mtime=0))
            different = T.compare_raw_bytes([a, T.io.ref(base / 'c.json.gz')])
            self.assertFalse(different['compressed_all_bytes_equal'])
            self.assertFalse(different['decompressed_all_bytes_equal'])
            # Preserve the byte failure even when JSON formatting alone differs.
            self.assertIsNone(T.saved_baseline_difference(different, a, T.io.ref(base / 'c.json.gz'), first_difference))

    def test_saved_baseline_compares_serialized_numeric_pointer_keys(self):
        with tempfile.TemporaryDirectory(prefix='status-json-key-test-', dir=ROOT / 'outputs') as name:
            base = Path(name).resolve()
            self.assertTrue(base.is_relative_to((ROOT / 'outputs').resolve()))
            a = T.runtime.save_new(base / 'a.gz', {'watch_index': {4096: 'instance'}}, compressed=True)
            (base / 'b.gz').write_bytes(gzip.compress(b'{"watch_index":{"4096":"instance"}}', mtime=0))
            b = T.io.ref(base / 'b.gz')
            comparison = T.compare_raw_bytes([a, b])
            self.assertFalse(comparison['decompressed_all_bytes_equal'])
            self.assertIsNone(T.saved_baseline_difference(comparison, a, b, first_difference))
            c = T.runtime.save_new(base / 'c.gz', {'watch_index': {4096: 'wrong'}}, compressed=True)
            mismatch = T.saved_baseline_difference(T.compare_raw_bytes([a, c]), a, c, first_difference)
            self.assertEqual(mismatch['path'], '$.watch_index.4096')


if __name__ == '__main__':
    unittest.main()
