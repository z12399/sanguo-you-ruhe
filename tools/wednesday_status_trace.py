"""兩個固定週三案例的獨立唯讀 Wound／Curse trace。

check / prepare 不讀 ELF、不建立 VM；run-plan 必須使用新內層 normal plan。
不修改 frozen runner、Observer 或 Gate，不重用舊案例的已消耗授權。
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from sanguo._guild_boss import io, runtime, service
from sanguo._guild_boss.context import new_output
from sanguo._guild_boss.scenario import canonical, need

SOURCE = 'evidence/wednesday-status-sidecar-source-20261103.json'
PREREG = 'evidence/wednesday-status-sidecar-prereg-20261103.json'
DOC = 'docs/wednesday-status-sidecar-20261103.md'
TEST = 'tests/test_wednesday_status_trace.py'
SOURCE_PIN = {'file': SOURCE, 'bytes': 190802,
              'sha256': 'ee372276e5f35de57659becbfb716d0a320bda7bf3808b27346a5f8d72c0953d'}
IMPORTED_SELF = io.ref(__file__)
PLAN_KIND = 'wednesday_status_sidecar_plan_v1'
AUTH_KIND = 'authorized_wednesday_status_sidecar_v1'
_SEAL = object()
LIMITS = {'events_per_pass': 100000, 'frames': 512, 'cards': 1024,
          'hook_addresses': 16384, 'snapshots_per_pass': 20001}
PROJECTION_STAGE = 'additional_original_readback_before_oracle'
from sanguo._guild_boss.observer import STATE


def _unique(pins):
    rows = {}
    for p in pins:
        runtime.checked(p)
        need(p['file'] not in rows or rows[p['file']] == p, 'status_source_pin_collision')
        rows[p['file']] = p
    return [rows[k] for k in sorted(rows)]


def instructions(text):
    result = {}
    for line in text.splitlines():
        match = re.match(r'^\s*([0-9a-f]+):\s+(.+)$', line)
        if match:
            va = int(match[1], 16)
            need(va not in result, 'status_duplicate_instruction_VA')
            result[va] = ' '.join(match[2].split('//')[0].split('<')[0].split())
    return result


def validate_source_map(value):
    """Exact archived UTF8 and each hook/offset instruction; no disassembler/ELF."""
    need(value['kind'] == 'wednesday_status_sidecar_exact_source_v1', 'status_source_kind')
    need(value['library'] == {'bytes': runtime.LIBRARY_BYTES, 'sha256': runtime.LIBRARY_SHA},
         'status_source_fixed_library')
    source_texts = {}
    for item in value['source_originals']:
        p, raw = item['source'], item['utf8_exact'].encode('utf-8')
        need(len(raw) == p['bytes'] and sha256(raw).hexdigest() == p['sha256'],
             'status_archived_source_bytes')
        runtime.checked(p)
        source_texts[p['file']] = item['utf8_exact']
    manifest = io.strict(source_texts[value['original_manifest_source']['file']].encode('utf-8'))
    need(len(manifest['functions']) == value['original_function_count'] == 18,
         'status_complete18_function_sources')
    for row in manifest['functions']:
        raw = bytes.fromhex(row['bytes_hex'])
        need(len(raw) == row['size_bytes'] and sha256(raw).hexdigest() == row['sha256'],
             'status_original_function_hex_hash')
        source = source_texts[row['disassembly_file']].encode('utf-8')
        need(sha256(source).hexdigest() == row['disassembly_sha256'], 'status_original_disassembly_hash')
    seen = set()
    for row in value['hook_map'] + value['offset_checks']:
        va = int(row['va'], 16)
        p = row['source']
        runtime.checked(p)
        need(instructions(source_texts[p['file']]).get(va) == row['instruction'],
             'status_source_map_instruction_mismatch:' + row['va'])
        if 'kind' in row:
            need(va not in seen, 'status_unique_hook_VA')
            seen.add(va)
    need(len(seen) == 28, 'status_fixed28_static_hooks')
    need(any(p.endswith('/source/0x9dca5c.txt') for p in source_texts), 'status_complete_tick_source_required')
    return value


def sources():
    runtime.checked(IMPORTED_SELF)
    runtime.checked(SOURCE_PIN)
    return validate_source_map(io.read(SOURCE))


def subject_pins():
    prereg = io.read(PREREG)
    need(prereg['kind'] == 'wednesday_status_sidecar_preregistration_v1' and
         prereg['case_ids'] == ['1002-A8412', '1012-C8404'] and
         prereg['maximum_native_ends_per_case'] == 2 and prereg['normal_route_only'] is True,
         'status_fixed_prereg_contract_required')
    expected = [IMPORTED_SELF, SOURCE_PIN, io.ref(TEST), io.ref(DOC)]
    need(_unique(prereg['subject_pins']) == _unique(expected), 'status_preregistered_subjects_changed')
    return expected + [io.ref(PREREG)]


def case_sources(case):
    source = sources()
    need(case in source['cases'], 'status_only_two_selected_normal_cases')
    row = source['cases'][case]
    for p in row['sources'].values():
        runtime.checked(p)
    old_plan, old_request = runtime.load_plan(row['sources']['plan']['file'])
    need(old_plan['kind'] == 'root_BossRotation_native_plan_v1', 'status_normal_rotation_only')
    need(old_plan['request'] == row['sources']['request'], 'status_baseline_plan_request')
    need(old_request['config_id'] == row['target'], 'status_selected_target')
    need(old_request['scenario_file'] == row['sources']['scenario'], 'status_baseline_effective_scenario')
    result = io.read(row['sources']['result']['file'])
    need(result['status'] == 'native_terminal_complete' and
         result['whole_checkpoint_replay_observed_semantics_equal'] is True and
         result['source_request'] == row['sources']['request'], 'status_completed_original_baseline_required')
    return source, row, old_plan, old_request


def without_scenario_locator(request):
    copy = deepcopy(request)
    need('scenario_file' in copy, 'status_explicit_scenario_locator_required')
    del copy['scenario_file']
    return copy


def assert_same_input(new, old):
    need(canonical(without_scenario_locator(new)) == canonical(without_scenario_locator(old)),
         'status_full_request_differs_beyond_new_scenario_locator')


def _expected_inner(case, parent, library):
    source, row, _, old_request = case_sources(case)
    scenario, _, budget, binding = service.prepare(row['sources']['scenario']['file'])
    effective = parent / 'inner' / 'scenario.json'
    need(io.read(effective) == scenario, 'status_new_inner_scenario_exact_original_input')
    request = io.compose_file(effective)
    assert_same_input(request, old_request)
    need(io.read(parent / 'inner' / 'request.json') == request, 'status_new_inner_request_exact_composition')
    pins = _unique(binding['files'] + binding['external_formal_dependencies'] +
                   [io.ref(service.BINDING), io.ref(effective), row['sources']['scenario']])
    return {'kind': 'root_BossRotation_native_plan_v1', 'schema_version': 1, 'single_worker': True,
            'status': 'explicit_user_offline_run', 'request': io.ref(parent / 'inner' / 'request.json'),
            'source_pins': pins, 'budgets': budget, 'maximum_native_ends': 2,
            'library': {'path': library, 'bytes': runtime.LIBRARY_BYTES, 'sha256': runtime.LIBRARY_SHA},
            'native_result_yet': None, 'execution_requires_separate_root_exact_authorization': False,
            'scope': 'Fresh inner normal run for one selected Wednesday case; main plus full cold CP, extra readonly hooks authorized only by outer status plan; no retry.'}


def _expected_inner_auth(plan_path, plan):
    return {'kind': 'root_authorized_BossRotation_native_v1', 'allowed': True,
            'authorization_basis': 'New selected Wednesday readonly status diagnostic; distinct main plus CP budget, not reuse of baseline authorization.',
            'plan': io.ref(plan_path), 'request': plan['request'], 'source_pins': plan['source_pins'],
            'budgets': plan['budgets'], 'maximum_native_ends': 2, 'conditional_assumptions_accepted': True}


def _expected_outer(case, parent):
    source, row, _, old_request = case_sources(case)
    inner_path = parent / 'inner' / 'plan.json'
    auth_path = parent / 'inner' / 'authorization.json'
    inner, request = runtime.load_plan(inner_path)
    need(inner == _expected_inner(case, parent, inner['library']['path']), 'status_exact_fresh_inner_plan')
    need(io.read(auth_path) == _expected_inner_auth(inner_path, inner), 'status_exact_fresh_inner_authorization')
    need(io.ref(inner_path) != row['sources']['plan'] and io.ref(auth_path) != row['sources']['authorization'],
         'status_consumed_baseline_authorization_not_reusable')
    assert_same_input(request, old_request)
    pins = _unique(inner['source_pins'] + list(row['sources'].values()) +
                   [p['source'] for p in source['source_originals']] +
                   subject_pins() + [io.ref(inner_path), io.ref(auth_path), inner['request']])
    return {'kind': PLAN_KIND, 'schema_version': 1, 'case': case, 'single_worker': True,
            'inner_plan': io.ref(inner_path), 'inner_authorization': io.ref(auth_path),
            'inner_request': inner['request'], 'baseline': deepcopy(row),
            'source_pins': pins, 'hook_map': deepcopy(source['hook_map']),
            'source_offset_checks': deepcopy(source['offset_checks']),
            'budgets': inner['budgets'], 'sidecar_limits': deepcopy(LIMITS),
            'maximum_native_ends': 2, 'original_route': 'normal_BossRotation',
            'new_guest_mutations': False, 'original_observer_unchanged': True,
            'full_original_CP_required': True, 'full_sidecar_CP_required': True,
            'full_original_baseline_semantics_equal_required': True,
            'native_output': (parent / 'native-status').relative_to(ROOT).as_posix(),
            'one_use_marker': (parent / 'status-run-started.json').relative_to(ROOT).as_posix(),
            'no_retry': True, 'live_actions': 0}


def _expected_auth(plan_path, plan):
    return {'kind': AUTH_KIND, 'allowed': True, 'plan': io.ref(plan_path),
            'inner_plan': plan['inner_plan'], 'inner_authorization': plan['inner_authorization'],
            'source_pins': plan['source_pins'], 'hook_map': plan['hook_map'],
            'sidecar_limits': plan['sidecar_limits'], 'budgets': plan['budgets'],
            'maximum_native_ends': 2, 'additional_readonly_hooks_explicitly_authorized': True,
            'fresh_inner_authorization_not_baseline_reuse': True, 'no_retry': True, 'live_actions': 0}


def prepare(case, out_name, library=None):
    _, row, old_plan, _ = case_sources(case)
    scenario, _, _, _ = service.prepare(row['sources']['scenario']['file'])
    out = new_output(out_name)
    lib = service.library_path(library or old_plan['library']['path'])
    out.mkdir(parents=True, exist_ok=False)
    inner_dir = out / 'inner'
    inner_dir.mkdir(exist_ok=False)
    runtime.save_new(inner_dir / 'scenario.json', scenario)
    runtime.save_new(inner_dir / 'request.json', io.compose_file(inner_dir / 'scenario.json'))
    inner = _expected_inner(case, out, lib)
    runtime.save_new(inner_dir / 'plan.json', inner)
    runtime.save_new(inner_dir / 'authorization.json', _expected_inner_auth(inner_dir / 'plan.json', inner))
    plan = _expected_outer(case, out)
    runtime.save_new(out / 'status-plan.json', plan)
    runtime.save_new(out / 'status-authorization.json', _expected_auth(out / 'status-plan.json', plan))
    authorize(out / 'status-plan.json', out / 'status-authorization.json')
    return out


def authorize(plan_path, auth_path):
    path = io.public_path(plan_path)
    plan = io.read(path)
    need(plan.get('kind') == PLAN_KIND, 'status_outer_plan_namespace_required')
    need(path.parent.is_relative_to(ROOT / 'outputs'), 'status_contained_plan_only')
    expected = _expected_outer(plan['case'], path.parent)
    need(canonical(plan) == canonical(expected), 'status_plan_exact_reconstruction_required')
    auth = io.read(auth_path)
    need(canonical(auth) == canonical(_expected_auth(path, plan)), 'status_exact_outer_authorization_required')
    inner = runtime.authorize(plan['inner_plan']['file'], plan['inner_authorization']['file'])
    return {'kind': 'sealed_wednesday_status_sidecar_permit', '_seal': _SEAL,
            'plan': plan, 'plan_ref': io.ref(path), 'auth_ref': io.ref(auth_path), 'inner': inner}


def require_permit(permit):
    need(type(permit) is dict and permit.get('kind') == 'sealed_wednesday_status_sidecar_permit' and
         permit.get('_seal') is _SEAL, 'status_independent_sealed_permit_required')
    runtime.checked(permit['plan_ref'])
    runtime.checked(permit['auth_ref'])
    fresh = authorize(permit['plan_ref']['file'], permit['auth_ref']['file'])
    need(fresh['plan_ref'] == permit['plan_ref'] and fresh['auth_ref'] == permit['auth_ref'] and
         canonical(fresh['plan']) == canonical(permit['plan']), 'status_in_memory_permit_changed')
    for key in ('plan', 'request', 'plan_ref', 'auth_ref'):
        need(canonical(fresh['inner'][key]) == canonical(permit['inner'][key]), 'status_inner_permit_changed')
    runtime.require_permit(fresh['inner'], fresh['inner']['request'])
    return fresh


class StatusLog:
    def __init__(self, out):
        self.path = Path(out) / 'status-progress.public.jsonl'
        self.stream = self.path.open('xb')
        self.ordinal = 0

    def save(self, stage, value):
        raw = (json.dumps({'ordinal': self.ordinal, 'stage': stage, 'unaccepted_raw': True,
                           'value': value}, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')
        need(self.stream.write(raw) == len(raw), 'status_raw_journal_short_write')
        self.stream.flush()
        self.ordinal += 1

    def close(self):
        self.stream.close()


class StatusJournal(runtime.Journal):
    """Original journal payload first, independent read at its existing boundary."""
    def __init__(self, out):
        super().__init__(out)
        self.tap = None

    def save(self, stage, value):
        super().save(stage, value)
        if self.tap is not None and self.tap.active and stage == PROJECTION_STAGE:
            self.tap.host_projection(value['microstep'])


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


class StatusTap:
    """Own callbacks, state and journal; no original observer mutation or calls."""
    def __init__(self, engine, observer, gate, log, hook_map, limits=None, *, install=True):
        self.engine, self.observer, self.oracle = engine, observer, engine.oracle
        self.gate, self.log = gate, log
        self.limits = deepcopy(LIMITS if limits is None else limits)
        need(self.limits == LIMITS, 'status_exact_sidecar_limits')
        self.points = {int(row['va'], 16): deepcopy(row) for row in hook_map}
        need(len(self.points) == len(hook_map), 'status_unique_hook_map')
        self.hooks = set()
        self.install = install
        self.active = False
        self.reset()
        if install:
            self.install_static_hooks()

    def install_static_hooks(self):
        need(not self.active and not self.hooks, 'status_initial_hook_install_once_before_pass')
        self.install = True
        for va in sorted(self.points):
            self._hook(self.oracle.BASE + va)

    def reset(self):
        need(not self.active, 'status_reset_only_when_suspended')
        self.events, self.frames, self.snapshots, self.read_failures = [], [], [], []
        self.cards, self.next_id = set(), 1

    def reg(self, name):
        return self.oracle.uc.reg_read(getattr(self.oracle.regs, 'UC_ARM64_REG_' + name))

    def _hook(self, address):
        if address in self.hooks:
            return
        need(len(self.hooks) < self.limits['hook_addresses'], 'status_hook_limit')
        need(address == self.oracle.RETURN or self.oracle.BASE <= address < self.oracle.BASE + runtime.LIBRARY_BYTES,
             'status_return_hook_outside_fixed_ELF_or_host_sentinel')
        self.hooks.add(address)
        if self.install and address != self.oracle.RETURN:
            self.oracle.uc.hook_add(self.oracle.uc_api.UC_HOOK_CODE, self._visit, begin=address, end=address)

    def _location(self):
        state = getattr(self.engine, STATE)
        logic = self.engine.logic
        turn = self.oracle.read32(logic + 0x28, signed=True) if logic else None
        return {'step': state['step'], 'phase_label': state['phase_label'], 'turn_internal': turn,
                'UI_round': (turn + 1) // 2 if turn is not None else None}

    def emit(self, kind, **value):
        self.gate.check()
        need(len(self.events) < self.limits['events_per_pass'], 'status_event_limit')
        row = {'id': self.next_id, 'kind': kind, **self._location(), **value}
        self.next_id += 1
        self.events.append(row)
        self.log.save('sidecar_event', row)
        return row

    def allocation(self, pointer, minimum):
        if pointer == 0:
            return {'pointer': '0x0', 'readability': 'null', 'required_bytes': minimum, 'allocated_bytes': None}
        size = self.oracle.allocations.get(pointer)
        if size is not None:
            return {'pointer': hex(pointer), 'readability': 'live' if size >= minimum else 'insufficient_range',
                    'required_bytes': minimum, 'allocated_bytes': size}
        return {'pointer': hex(pointer), 'readability': 'freed' if pointer in self.oracle.freed_allocations else 'unknown_allocation',
                'required_bytes': minimum, 'allocated_bytes': self.oracle.freed_allocations.get(pointer)}

    def fail_read(self, descriptor, context):
        issue = {'context': context, **deepcopy(descriptor)}
        self.read_failures.append(issue)
        self.emit('readability_failure', failure=issue)
        raise ValueError('status_unreadable_' + context + ':' + descriptor['readability'])

    def require_allocation(self, pointer, minimum, context):
        descriptor = self.allocation(pointer, minimum)
        if descriptor['readability'] != 'live':
            self.fail_read(descriptor, context)
        return descriptor

    def affliction(self, pointer, *, expected_type=None, expected_owner=None):
        descriptor = self.allocation(pointer, 0x20)
        if descriptor['readability'] == 'null':
            return {**descriptor, 'value_signed32': None, 'type_signed32': None, 'owner_pointer': None}
        if descriptor['readability'] != 'live':
            self.fail_read(descriptor, 'affliction_object')
        row = {**descriptor, 'value_signed32': self.oracle.read32(pointer + 8, signed=True),
               'type_signed32': self.oracle.read32(pointer + 12, signed=True),
               'owner_pointer': hex(self.oracle.read64(pointer + 0x18))}
        if expected_type is not None and row['type_signed32'] != expected_type:
            self.fail_read({**row, 'readability': 'unexpected_object_type'}, 'affliction_object')
        if expected_owner is not None and row['owner_pointer'] != hex(expected_owner):
            self.fail_read({**row, 'readability': 'unexpected_object_owner'}, 'affliction_object')
        return row

    def read_card(self, pointer, *, allow_freed=False):
        # This is the sidecar's own raw reader, never Observer.card/identity_for.
        descriptor = self.allocation(pointer, 0x148)
        if descriptor['readability'] == 'freed' and allow_freed:
            return {**descriptor, 'Wound6': None, 'Curse7': None, 'fields_unreadable': True}
        if descriptor['readability'] != 'live':
            self.fail_read(descriptor, 'BattleCard')
        self.cards.add(pointer)
        need(len(self.cards) <= self.limits['cards'], 'status_card_limit')
        o = self.oracle
        return {**descriptor, 'fields_unreadable': False, 'card_id': o.read32(pointer + 0x48),
                'HP': o.read32(pointer + 0x84, signed=True), 'max_HP': o.read32(pointer + 0x8c, signed=True),
                'state': o.read32(pointer + 0x94, signed=True), 'position': o.read32(pointer + 0x10, signed=True),
                'Wound6': self.affliction(o.read64(pointer + 0x138), expected_type=6, expected_owner=pointer),
                'Curse7': self.affliction(o.read64(pointer + 0x140), expected_type=7, expected_owner=pointer)}

    def _stack_u64(self, offset):
        address = self.reg('SP') + offset
        if not self.oracle.STACK <= address <= self.oracle.STACK + self.oracle.STACK_SIZE - 8:
            self.fail_read({'pointer': hex(address), 'readability': 'outside_fixed_stack',
                            'required_bytes': 8, 'allocated_bytes': None}, 'P53_stack_count')
        return self.oracle.read64(address)

    def _entry(self, row, va):
        pointer, target_kind = self.reg('X0'), row['target_kind']
        target = pointer if target_kind == 'card' else None
        before = None
        if target_kind == 'card':
            before = self.read_card(target)
        elif target_kind == 'skill':
            self.require_allocation(pointer, 0x40, 'skill_owner_pointer')
            target = self.oracle.read64(pointer + 0x38)
            before = self.read_card(target) if target else None
        elif target_kind == 'affliction':
            before = self.affliction(pointer, expected_type=6 if row['name'] == 'Wound_exec' else 7)
        raw = {'X' + str(i): hex(self.reg('X' + str(i))) for i in range(9)}
        event = self.emit('entry', name=row['name'], va=hex(va), pointer=hex(pointer),
                          target_pointer=hex(target) if target else None, target_kind=target_kind,
                          before=before, raw_arguments=raw, caller_LR=hex(self.reg('LR')),
                          entry_SP=hex(self.reg('SP')), parent_entries=[f['entry_id'] for f in self.frames])
        need(len(self.frames) < self.limits['frames'], 'status_frame_limit')
        frame = {'entry_id': event['id'], 'name': row['name'], 'pointer': pointer,
                 'target': target, 'target_kind': target_kind, 'return_pc': self.reg('LR'),
                 'entry_sp': self.reg('SP'), 'va': va}
        self.frames.append(frame)
        self._hook(frame['return_pc'])

    def _return(self, address):
        sp = self.reg('SP')
        while self.frames and (self.frames[-1]['return_pc'], self.frames[-1]['entry_sp']) == (address, sp):
            frame = self.frames.pop()
            after = None
            if frame['target']:
                after = self.read_card(frame['target'], allow_freed=True)
            elif frame['target_kind'] == 'affliction':
                after = self.affliction(frame['pointer'])
            self.emit('return', name=frame['name'], entry_id=frame['entry_id'],
                      return_pc=hex(address), target_pointer=hex(frame['target']) if frame['target'] else None,
                      after=after, W0_signed32_raw=signed32(self.reg('W0')), X0_raw=hex(self.reg('X0')))

    def _frame(self, name):
        frame = next((f for f in reversed(self.frames) if f['name'] == name), None)
        if frame is None:
            self.emit('frame_failure', required_name=name, open_frames=deepcopy(self.frames))
            raise ValueError('status_codepoint_requires_matching_frame:' + name)
        return frame

    def _point(self, row, va):
        name, values = row['name'], {}
        if name.startswith('heal_'):
            frame = self._frame('receiveHeal')
            values = {'entry_id': frame['entry_id'], 'target': self.read_card(frame['target']),
                      'W8_raw': signed32(self.reg('W8')), 'W9_raw': signed32(self.reg('W9')),
                      'W10_raw': signed32(self.reg('W10'))}
        elif name == 'cleanup_after_virtual_exec':
            frame = self._frame('execNoEffectAffliction')
            values = {'entry_id': frame['entry_id'], 'target': self.read_card(frame['target']),
                      'slot_offset_X24_raw': hex(self.reg('X24')), 'virtual_return_W0_raw': signed32(self.reg('W0'))}
        elif name.startswith('P202_'):
            frame = self._frame('P202_revive')
            values = {'entry_id': frame['entry_id'], 'target': self.read_card(frame['target']),
                      'Curse_getter_W0_raw': signed32(self.reg('W0'))}
        elif name.startswith('P53_'):
            frame = self._frame('P53_revive_to_deck')
            values = {'entry_id': frame['entry_id'], 'selected_list_count_raw': self._stack_u64(0x30)}
            if name == 'P53_Curse_candidate':
                node = self.reg('X20')
                self.require_allocation(node, 0x18, 'P53_selected_candidate_node')
                candidate = self.oracle.read64(node + 0x10)
                frame['candidate'] = candidate
                values.update(candidate=self.read_card(candidate), candidate_node=hex(node))
            elif name != 'P53_after_Curse_filter_count':
                need('candidate' in frame, 'status_P53_candidate_gate_order')
                values.update(candidate=self.read_card(frame['candidate']),
                              Curse_getter_W0_raw=signed32(self.reg('W0')))
        else:
            raise ValueError('status_unimplemented_codepoint:' + name)
        self.emit('codepoint', name=name, va=hex(va), **values)

    def _visit(self, machine, address, size, context):
        if not self.active:
            return
        self.gate.check()
        self._return(address)
        va = address - self.oracle.BASE
        row = self.points.get(va)
        if row is None:
            return
        if row['kind'] == 'entry':
            self._entry(row, va)
        else:
            self._point(row, va)

    def host_projection(self, microstep):
        self.gate.check()
        self._return(self.reg('PC'))
        if self.frames:
            self.emit('frame_failure', open_frames=deepcopy(self.frames), boundary='host_projection')
            raise ValueError('status_unclosed_frame_at_complete_host_projection')
        need(type(microstep) is int and microstep == len(self.snapshots), 'status_contiguous_all_projection_steps')
        need(len(self.snapshots) < self.limits['snapshots_per_pass'], 'status_snapshot_limit')
        state = getattr(self.engine, STATE)
        mapping = deepcopy(state['by_pointer'])
        pointers = self.cards | {int(p, 16) for p in mapping}
        rows = [self.read_card(p, allow_freed=True) for p in sorted(pointers)]
        snapshot = {'microstep': microstep, **self._location(), 'cards': rows,
                    'existing_original_by_pointer': mapping, 'original_next_event_id': state['next_id'],
                    'original_event_count': len(state['events'])}
        self.snapshots.append(snapshot)
        self.log.save('sidecar_complete_host_projection', snapshot)

    def snapshot(self):
        return {'kind': 'wednesday_status_complete_readonly_trace_v1', 'events': deepcopy(self.events),
                'snapshots': deepcopy(self.snapshots), 'unclosed_frames': deepcopy(self.frames),
                'readability_failures': deepcopy(self.read_failures), 'last_event_id': self.next_id - 1,
                'guest_memory_written': False, 'observer_identity_registered': False,
                'original_observer_events_emitted': False}


def read_raw(pin):
    path = runtime.checked(pin)
    need(path.stat().st_size <= 64 * 1024 * 1024, 'status_bounded_compressed_raw')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(256 * 1024 * 1024 + 1)
    need(len(raw) <= 256 * 1024 * 1024, 'status_bounded_decompressed_raw')
    return io.strict(raw)


def compare_all(runs, traces, baseline_difference, first_difference):
    need(len(runs) == len(traces) == 2, 'status_two_complete_passes_required')
    return {'original_main_CP': first_difference(runs[0], runs[1]),
            'sidecar_main_CP': first_difference(traces[0], traces[1]),
            'original_main_vs_saved_baseline': baseline_difference}


def compare_raw_bytes(pins):
    """Compare all compressed bytes and all decompressed chunks, no projection."""
    need(len(pins) >= 2, 'status_at_least_two_raw_files')
    paths = [runtime.checked(pin) for pin in pins]
    compressed = [path.read_bytes() for path in paths]
    need(all(len(raw) <= 64 * 1024 * 1024 for raw in compressed), 'status_bounded_compressed_raw')
    compressed_equal = all(raw == compressed[0] for raw in compressed[1:])
    streams = [gzip.open(path, 'rb') for path in paths]
    digests = [sha256() for _ in paths]
    sizes, equal = [0 for _ in paths], True
    try:
        while True:
            chunks = [stream.read(1024 * 1024) for stream in streams]
            if not any(chunks):
                break
            equal = equal and all(chunk == chunks[0] for chunk in chunks[1:])
            for i, chunk in enumerate(chunks):
                sizes[i] += len(chunk)
                need(sizes[i] <= 256 * 1024 * 1024, 'status_bounded_decompressed_raw')
                digests[i].update(chunk)
    finally:
        for stream in streams:
            stream.close()
    return {'compressed_all_bytes_equal': compressed_equal, 'decompressed_all_bytes_equal': equal,
            'members': [{'source': pin, 'decompressed_bytes': size, 'decompressed_sha256': digest.hexdigest()}
                        for pin, size, digest in zip(pins, sizes, digests)]}


def saved_baseline_difference(byte_receipt, new_pin, old_pin, first_difference):
    if byte_receipt['decompressed_all_bytes_equal']:
        return None  # Complete byte identity was checked directly, not inferred from the score.
    # Compare persisted JSON to persisted JSON. Python int map keys serialize as strings.
    return first_difference(read_raw(new_pin), read_raw(old_pin))


def preserve_status_failure(out, tap):
    if tap is None:
        return {'sidecar_constructed': False, 'saved': None, 'save_error': None}
    try:
        raw = tap.snapshot()
        raw['hook_addresses_known_at_failure'] = [hex(p) for p in sorted(tap.hooks)]
        pin = runtime.save_new(Path(out) / 'failure-status.raw.json.gz', raw, compressed=True)
        return {'sidecar_constructed': True, 'saved': pin, 'save_error': None}
    except Exception as error:
        return {'sidecar_constructed': True, 'saved': None, 'save_error': type(error).__name__ + ':' + str(error)}


def run_authorized(plan_path, auth_path):
    permit = require_permit(authorize(plan_path, auth_path))
    plan, inner = permit['plan'], permit['inner']
    out = new_output(plan['native_output'])
    marker = ROOT / plan['one_use_marker']
    # The exclusive marker consumes this newly issued two-end budget once only.
    runtime.save_new(marker, {'kind': 'status_sidecar_plan_consumed_no_retry',
                              'plan': permit['plan_ref'], 'authorization': permit['auth_ref'],
                              'maximum_native_ends': 2, 'started_at_utc': runtime.now()})
    out.mkdir(parents=True, exist_ok=False)
    journal, log = StatusJournal(out), StatusLog(out)
    gate = runtime.Gate(plan['budgets'])
    progress, runs, traces, refs, tap = {}, [], [], [], None
    try:
        # Original pure composition imports parser/class definitions transitively;
        # no VM construction or ELF read occurs before both exact gates.
        from sanguo._guild_boss import runner
        runtime.save_new(out / 'started.public.json', {'kind': 'wednesday_status_sidecar_started',
                         'plan': permit['plan_ref'], 'inner_plan': plan['inner_plan'],
                         'maximum_native_ends': 2, 'no_retry': True})
        engine, observer = runner.build_battle(inner['request'], gate, journal, permit=inner,
                                                initialize=False, progress=progress)
        tap = StatusTap(engine, observer, gate, log, plan['hook_map'], plan['sidecar_limits'], install=False)
        journal.tap = tap
        tap.install_static_hooks()  # Partial state is available even if installing a hook fails.
        for index, role in enumerate(('main', 'CP')):
            tap.active = False
            if index:
                engine.restore(observer.cold_checkpoint)
                gate.check()
            tap.reset()
            log.save('new_pass_outside_semantics', {'role': role, 'complete_cold_start': True})
            tap.active = True
            semantic = runner._run_pass(engine, observer, inner['request'], gate, journal)
            # Original full raw is written even if the following sidecar check fails.
            original_pin = runtime.save_new(out / (role + '.raw.json.gz'), semantic, compressed=True)
            runs.append(semantic)
            trace = tap.snapshot()
            status_pin = runtime.save_new(out / ('status-' + role + '.raw.json.gz'), trace, compressed=True)
            traces.append(trace)
            refs.append({'role': role, 'original': original_pin, 'status': status_pin})
            need(not trace['unclosed_frames'] and not trace['readability_failures'], 'status_complete_readable_closed_trace')
            need(len(trace['snapshots']) == semantic['exec_calls'] + 1 == len(semantic['full_views']),
                 'status_every_original_view_has_one_snapshot')
            need(semantic['full_views'][0]['state']['max_native_turns'] == inner['request']['max_native_turns'],
                 'status_original_maxTurn_readback')
            tap.active = False
        byte_comparisons = {
            'original_main_CP_saved_baseline': compare_raw_bytes([
                refs[0]['original'], refs[1]['original'], plan['baseline']['sources']['main_raw'],
                plan['baseline']['sources']['CP_raw']]),
            'sidecar_main_CP': compare_raw_bytes([refs[0]['status'], refs[1]['status']]),
        }
        runtime.save_new(out / 'complete-byte-comparisons.public.json', byte_comparisons)
        baseline_delta = saved_baseline_difference(byte_comparisons['original_main_CP_saved_baseline'],
                         refs[0]['original'], plan['baseline']['sources']['main_raw'], observer.legacy.first_difference)
        deltas = compare_all(runs, traces, baseline_delta, observer.legacy.first_difference)
        runtime.save_new(out / 'complete-comparisons.public.json', deltas)
        need(all(value is None for value in deltas.values()), 'status_full_CP_or_baseline_semantics_diverged')
        need(all(value['compressed_all_bytes_equal'] and value['decompressed_all_bytes_equal']
                 for value in byte_comparisons.values()), 'status_full_raw_bytes_diverged')
        require_permit(permit)
        gate.check()
        from sanguo._guild_boss.metrics import measure
        metrics_pin = runtime.save_new(out / 'metrics.public.json', measure(runs[0]['readonly_observer'], inner['request']['scoring_assumption']))
        result = {'kind': 'wednesday_status_sidecar_result_v1', 'status': 'two_full_passes_and_baseline_noninterference_complete',
                  'case': plan['case'], 'plan': permit['plan_ref'], 'inner_request': plan['inner_request'],
                  'native_main_ends': 1, 'CP_ends': 1, 'source_pins_rechecked': True,
                  'original_full_CP_equal': True, 'status_full_CP_equal': True,
                  'original_full_baseline_equal': True, 'raw': refs, 'metrics': metrics_pin,
                  'all_original_and_sidecar_raw_byte_comparisons_passed': True,
                  'original_event_count': len(runs[0]['readonly_observer']['events']),
                  'sidecar_event_count': len(traces[0]['events']), 'snapshots_per_pass': len(traces[0]['snapshots']),
                  'all_guest_end_memory_bytes_compared': False, 'new_live_actions': 0,
                  'server_score_verified': False, 'no_retry': True,
                  'original_gate_used': {'steps': gate.steps, 'events': gate.events}}
        gate.check()
        runtime.save_new(out / 'result.public.json', result)
        return result
    except BaseException as error:
        if tap is not None:
            tap.active = False
        from sanguo._guild_boss.runner import preserve_partial_failure
        original_partial = preserve_partial_failure(out, progress)
        status_partial = preserve_status_failure(out, tap)
        runtime.save_new(out / 'failure.public.json', {'kind': 'wednesday_status_failed_raw_retained',
                         'accepted': False, 'error_type': type(error).__name__, 'error': str(error),
                         'complete_original_passes_saved': len(runs), 'complete_sidecar_passes_saved': len(traces),
                         'original_partial': original_partial, 'status_partial': status_partial,
                         'no_retry': True, 'success_result_written': False})
        raise
    finally:
        journal.close()
        log.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    check_parser = sub.add_parser('check', help='來源／offset／baseline純預檢；零native')
    check_parser.add_argument('case', choices=['1002-A8412', '1012-C8404'])
    prepare_parser = sub.add_parser('prepare', help='新建inner normal及outer sidecar計畫；零native')
    prepare_parser.add_argument('case', choices=['1002-A8412', '1012-C8404'])
    prepare_parser.add_argument('out')
    prepare_parser.add_argument('--library')
    run_parser = sub.add_parser('run-plan', help='只執行已完成readiness的新計畫；兩個終局、無retry')
    run_parser.add_argument('plan')
    run_parser.add_argument('authorization')
    args = parser.parse_args(argv)
    if args.command == 'check':
        source, case, _, _ = case_sources(args.case)
        current_subjects = subject_pins()
        result = {'status': 'pure_sources_and_offsets_checked', 'case': args.case,
                  'source_originals': len(source['source_originals']), 'static_hooks': len(source['hook_map']),
                  'offset_checks': len(source['offset_checks']), 'baseline': case['baseline_directory'],
                  'preregistered_subjects_and_prereg': current_subjects,
                  'VM': 0, 'ELF_reads': 0, 'native_runs': 0}
    elif args.command == 'prepare':
        out = prepare(args.case, args.out, args.library)
        result = {'status': 'fresh_inner_and_outer_prepared_no_native', 'out': str(out), 'VM': 0, 'ELF_reads': 0}
    else:
        result = run_authorized(args.plan, args.authorization)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)
