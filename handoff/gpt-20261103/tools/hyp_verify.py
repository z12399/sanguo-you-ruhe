"""持有卡明示養成假設：獨立來源守門、完整 main 與冷配置 CP。

不修改正式 guild_boss runner／binding，不使用它的 permit，也不登入遊戲。
例：hyp_verify.py 1100 outputs/new-verification card68 card161@5 ... --seed 5000 --check-only
通過純預檢後，使用 --prepare-only 或 --run；newXX 尚不支援。
"""
import argparse
import ast
from copy import deepcopy
from hashlib import sha256
import importlib.util
import inspect
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'src'))
_hyp_spec = importlib.util.spec_from_file_location('handoff_hyp_for_verify', Path(__file__).with_name('hyp.py'))
hyp = importlib.util.module_from_spec(_hyp_spec)
_hyp_spec.loader.exec_module(hyp)

from sanguo._guild_boss import io
from sanguo._guild_boss.context import new_output
from sanguo._guild_boss.scenario import canonical, card as validate_card, exact, integer, need
from sanguo._guild_boss.search import INSCRIPTION_RARE_COST, INSCRIPTION_CONFLICT, LEVEL_EVOLVE, gene_level, gene_stars, split_gene, tape
from sanguo._guild_boss.service import BINDING, apply_owned_lineup_override, check_sources, library_path, validate_budget
from sanguo._guild_boss.runtime import Gate, Journal, LIBRARY_BYTES, LIBRARY_SHA, checked, now, ref, save_new
from sanguo._guild_boss.observer import Observer, STATE
from sanguo._guild_boss.runner import _before_original_start, _run_pass, legacy_module, preserve_partial_failure

REQUEST_KIND = 'explicit_owned_gene_hypothesis_request_v1'
PLAN_KIND = 'owned_gene_hypothesis_full_cold_CP_plan_v1'
AUTH_KIND = 'authorized_owned_gene_hypothesis_full_cold_CP_v1'
MANIFEST = 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'
_HYPOTHESIS_SEAL = object()
DEFAULT_BUDGET = {'wall_seconds': 600, 'microsteps': 20000, 'events': 200000, 'checkpoint_replays': 1}
ADAPTER_FILES = [
    Path(__file__).relative_to(ROOT).as_posix(),
    'handoff/gpt-20261103/tools/hyp.py',
    'src/sanguo/_guild_boss/search.py',
    'src/sanguo/_guild_boss/ladder.py',
]
# Prevent an already-imported adapter from pinning different, later file bytes.
IMPORTED_ADAPTER_PINS = [io.ref(p) for p in ADAPTER_FILES]


def digest(value):
    return sha256(canonical(value)).hexdigest()


def constructor_derivation():
    """The nested Engine class is an exact AST copy of the frozen builder.

    Factory differences are explicit: independent permit/ELF check, no primary
    HP experimental profile, and no initialization before the two full passes.
    All original initialization/step/terminal/CP semantic helpers are reused.
    """
    from sanguo._guild_boss import runner
    original = ast.parse(inspect.getsource(runner.build_battle))
    own_source = ast.parse(io.public_path(__file__).read_text(encoding='utf-8'))
    derived = next(n for n in own_source.body if isinstance(n, ast.FunctionDef) and n.name == 'build_hypothesis_battle')
    pick = lambda tree: next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == 'Engine')
    original_dump, derived_dump = ast.dump(pick(original)), ast.dump(pick(derived))
    need(original_dump == derived_dump, 'hypothesis_Engine_class_differs_from_frozen_constructor')
    return {
        'source': io.ref(runner.__file__),
        'source_function': 'build_battle',
        'source_Engine_first_line': inspect.getsourcelines(runner.build_battle)[1] + pick(original).lineno - 1,
        'derived_Engine_first_line': pick(derived).lineno,
        'Engine_class_AST_sha256': sha256(original_dump.encode('utf-8')).hexdigest(),
        'Engine_class_AST_equal': True,
        'reused_unchanged': ['_before_original_start', '_run_pass', 'initialize_started_battle',
                             'prepare_profile', 'step', 'Observer', 'Gate', 'Journal',
                             'legacy_module.first_difference', 'preserve_partial_failure'],
        'factory_changes': ['Own request namespace and sealed permit replace the actual-owned permit.',
                            'No experimental primary-HP tap; observer.primary_hp_tap remains None.',
                            'Always load config and checkpoint before both complete passes.'],
    }


def _unique_pins(pins):
    result = {}
    for p in pins:
        checked(p)
        need(p['file'] not in result or result[p['file']] == p, 'hypothesis_source_pin_collision')
        result[p['file']] = p
    return [result[k] for k in sorted(result)]


def dependency_pins(binding, sources):
    for p in IMPORTED_ADAPTER_PINS:
        checked(p)
    manifest = io.read(MANIFEST)
    # Read the original allowlist without importing native code before a permit.
    tree = ast.parse(io.public_path('src/sanguo/native_battle.py').read_text(encoding='utf-8'))
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign) and
                      any(isinstance(t, ast.Name) and t.id == 'COMBAT_REQUIRED_TABLES' for t in n.targets))
    required = set(ast.literal_eval(assignment.value)) | {'InscriptionGuide.xml'}
    selected = [m for m in manifest['members'] if Path(m['member']).name in required]
    need({Path(m['member']).name for m in selected} == required, 'hypothesis_all_consumed_config_members_required')
    members = [{'file': m['path'], 'bytes': m['bytes'], 'sha256': m['sha256']} for m in selected]
    return _unique_pins(binding['files'] + binding['external_formal_dependencies'] +
                        [io.ref(BINDING), io.ref(MANIFEST), io.ref('handoff/gpt-20261103/README.md')] +
                        IMPORTED_ADAPTER_PINS + members + list(sources.values()))


def _derive_card(gene, before, cost_row, cards, rares):
    """Allowlisted transformation only; no modified object is called observed."""
    after = deepcopy(before)
    alias, inscription = split_gene(gene)
    need(alias.startswith('card'), 'new_cards_not_supported_by_full_CP_v1')
    stars, level = gene_stars(gene), gene_level(gene)
    row = cards[before['id']]
    if inscription is not None:
        after['inscription'] = inscription
    if stars is not None:
        after['stars'] = stars
    if level is not None:
        need(level in LEVEL_EVOLVE, 'hypothesis_level_not_supported')
        after['level'] = level
        after['evolve'] = max(before['evolve'], LEVEL_EVOLVE[level])
        after['attack'] = float(int(row.get('AT')) + (level - 1) * int(row.get('APL')))
        after['hp'] = float(int(row.get('HP')) + (level - 1) * int(row.get('HPL')))
    validate_card(after, gene)
    cost = cost_row['cost']
    if inscription is not None:
        cost = cost_row['base_cost'] + INSCRIPTION_RARE_COST[rares[inscription] - 1] + cost_row.get('rune_delta', 0)
    changes = {k: {'before': before[k], 'after': after[k]} for k in sorted(before) if before[k] != after[k]}
    need(set(changes) <= {'stars', 'inscription', 'level', 'evolve', 'attack', 'hp'}, 'hypothesis_non_allowlisted_card_change')
    return after, cost, changes


def compose_request(boss, genes, seed, *, scenario_path=None, budgets=None):
    """Pure deterministic reconstruction. No ELF reads, VM, pools or outputs."""
    need(type(boss) is str and boss in hyp.KNOWN_TARGETS, 'hypothesis_known_boss_required')
    need(type(genes) is list and genes and all(type(g) is str for g in genes), 'hypothesis_gene_array_required')
    integer(seed, 'hypothesis_seed', 0, (1 << 31) - 1)
    aliases = [split_gene(g)[0] for g in genes]
    need(all(a.startswith('card') for a in aliases), 'new_cards_not_supported_by_full_CP_v1')
    budget = deepcopy(DEFAULT_BUDGET if budgets is None else budgets)
    validate_budget(budget)
    binding = check_sources()
    source_path = hyp.scenario_path(boss) if scenario_path is None else io.public_path(scenario_path)
    source_pin = io.ref(source_path)
    original_request = io.compose_file(str(source_path))
    rules, details, _, sources = hyp.preflight(boss, str(source_path), {'verification': tuple(genes)})
    scenario = deepcopy(io.read(source_path))
    roster, index, costs, refs = io.load_sources(scenario)
    inventory = {r['instance']: r['observed_current_Card14'] for r in roster['cards']}
    # These are declared battle controls; the observed source remains untouched.
    scenario['constraints']['max_lineup_size'] = 8
    scenario['budgets'] = deepcopy(budget)
    apply_owned_lineup_override(scenario, aliases, roster, refs['roster'])
    replacement = tape(seed)
    if replacement is not None:
        scenario['random_tape'] = replacement
    # This request is still truly composed from unchanged owned Card14 values.
    selected_owned = io.compose_request(scenario, roster, index, costs, refs)
    payload = deepcopy(selected_owned['native_replay_json'])
    cards, rares, _ = hyp.catalog()
    changes, effective_cards = [], []
    for slot, (gene, alias, row) in enumerate(zip(genes, aliases, details['verification']), 1):
        before = inventory[alias]
        after, cost, difference = _derive_card(gene, before, costs[alias], cards, rares)
        need(cost == row['cost'], 'hypothesis_cost_disagrees_with_preflight')
        need(all(after[k] == row[k] for k in ('stars', 'level', 'inscription', 'rune')), 'hypothesis_preflight_input_disagreement')
        effective_cards.append(after)
        changes.append({'slot_1_based': slot, 'gene': gene, 'basis_owned_instance': alias,
                        'observed_before_Card14': deepcopy(before), 'hypothetical_after_Card14': deepcopy(after),
                        'changed_fields': difference, 'observed_cost': costs[alias]['cost'],
                        'derived_cost': cost, 'cost_status': 'hypothetical_formula' if difference else 'observed_unchanged',
                        'owns_effective_configuration': None if difference else True})
    payload['playerinfodown']['card'] = effective_cards
    source_label = {'kind': 'synthetic', 'identifiers_anonymized': True,
                    'description': 'Explicit owned-gene cultivation/loadout hypothesis. Before values come from pinned owned sources; after values are derived assumptions, not observed inventory or authenticated server state.'}
    boss_initialization = deepcopy(selected_owned['boss_initialization'])
    boss_initialization['input_source'] = deepcopy(source_label)
    effective = {
        'native_replay_json': payload,
        'excluded_fields': deepcopy(selected_owned['excluded_fields']),
        'input_source': source_label,
        'boss_initialization': boss_initialization,
        'max_native_turns': selected_owned['max_native_turns'],
        'weekday_year_day': deepcopy(selected_owned['weekday_year_day']),
        'control': selected_owned['control'],
        'control_profile': 'explicit_owned_gene_hypothesis_Auto_from_ctor_start',
        'scoring_assumption': deepcopy(selected_owned['scoring_assumption']),
        'budgets': budget,
    }
    sources['base_scenario'] = source_pin
    pins = dependency_pins(binding, sources)
    return {
        'kind': REQUEST_KIND, 'schema_version': 1, 'domain': 'hypothesis',
        'reconstruction': {'boss': boss, 'genes': list(genes), 'seed': seed, 'base_scenario': source_pin, 'budgets': budget},
        'basis': {'original_source_request_sha256': digest(original_request),
                  'selected_unchanged_owned_request_sha256': digest(selected_owned),
                  'source_attribution_is_baseline_only': deepcopy(original_request.get('attribution'))},
        'target': {'resource': selected_owned['resource'], 'config_id': selected_owned['config_id'],
                   'initialization_route': selected_owned.get('initialization_route', 'guild_boss_start'),
                   'mode_context': deepcopy(selected_owned['mode_context'])},
        'declared_controls': {'max_lineup_size': 8, 'seed_zero_keeps_base_tape': seed == 0,
                              'random_tape_sha256': sha256(bytes(payload['randinfo']['vectorrandom'])).hexdigest(),
                              'cost_cap': scenario['constraints']['cost_cap'], 'budgets': budget},
        'lineup': changes, 'derived_total_cost': sum(r['derived_cost'] for r in changes),
        'preflight': {'rules': rules, 'details': details['verification'], 'native_conflict_check': 'required_each_pass_not_yet_run'},
        'effective': effective, 'effective_input_sha256': digest(effective),
        'source_pins': pins, 'constructor_derivation': constructor_derivation(),
        'actual_owned_request': False, 'server_legality': None, 'acquisition_verified': None,
        'server_score_formula_verified': None, 'new_native_runs': 0,
    }


def validate_request(request):
    need(type(request) is dict and request.get('kind') == REQUEST_KIND, 'hypothesis_request_namespace_required')
    reconstruction = request.get('reconstruction')
    exact(reconstruction, {'boss', 'genes', 'seed', 'base_scenario', 'budgets'}, 'hypothesis_reconstruction')
    checked(reconstruction['base_scenario'])
    expected = compose_request(reconstruction['boss'], reconstruction['genes'], reconstruction['seed'],
                               scenario_path=reconstruction['base_scenario']['file'], budgets=reconstruction['budgets'])
    need(canonical(request) == canonical(expected), 'hypothesis_request_differs_from_exact_reconstruction')
    return request


def execution_projection(request):
    """A faithful native-input view; its kind never claims actual-owned input."""
    return {'kind': REQUEST_KIND, **deepcopy(request['effective'])}


def prepare_plan(boss, out_name, genes, seed, *, library=None, scenario_path=None, budgets=None):
    request = compose_request(boss, genes, seed, scenario_path=scenario_path, budgets=budgets)
    lib = library_path(library)
    out = new_output(out_name)
    out.mkdir(parents=True, exist_ok=False)
    request_pin = save_new(out / 'request.json', request)
    plan = {'kind': PLAN_KIND, 'schema_version': 1, 'single_worker': True, 'request': request_pin,
            'source_pins': request['source_pins'], 'budgets': request['effective']['budgets'],
            'maximum_native_ends': 2, 'library': {'path': lib, 'bytes': LIBRARY_BYTES, 'sha256': LIBRARY_SHA},
            'scope': 'One explicit hypothetical owned-gene input; complete main and cold-config CP; no live actions.',
            'no_retry': True}
    plan_pin = save_new(out / 'plan.json', plan)
    auth = {'kind': AUTH_KIND, 'allowed': True, 'plan': plan_pin, 'request': request_pin,
            'source_pins': plan['source_pins'], 'budgets': plan['budgets'], 'maximum_native_ends': 2,
            'hypothetical_input_acknowledged': True, 'no_live_action': True}
    save_new(out / 'authorization.json', auth)
    save_new(out / 'preregistration.json', {'kind': 'owned_gene_full_CP_preregistration', 'created_at_utc': now(),
                                           'plan': plan_pin, 'actual_owned_request': False,
                                           'terminal_required': True, 'whole_observed_semantics_CP_equal_required': True,
                                           'result': None})
    return out


def load_plan(plan_path):
    plan = io.read(plan_path)
    exact(plan, {'kind', 'schema_version', 'single_worker', 'request', 'source_pins', 'budgets',
                 'maximum_native_ends', 'library', 'scope', 'no_retry'}, 'hypothesis_plan')
    need(plan['kind'] == PLAN_KIND and type(plan['schema_version']) is int and plan['schema_version'] == 1,
         'hypothesis_plan_namespace_required')
    need(plan['single_worker'] is True and plan['no_retry'] is True, 'hypothesis_single_worker_no_retry')
    request = validate_request(io.strict(checked(plan['request']).read_bytes()))
    need(plan['source_pins'] == request['source_pins'], 'hypothesis_complete_exact_dependency_pins_required')
    for p in plan['source_pins']:
        checked(p)
    validate_budget(plan['budgets'])
    need(plan['budgets'] == request['effective']['budgets'] and plan['maximum_native_ends'] == 2,
         'hypothesis_main_plus_full_CP_budget_required')
    exact(plan['library'], {'path', 'bytes', 'sha256'}, 'hypothesis_library')
    need(plan['library']['bytes'] == LIBRARY_BYTES and plan['library']['sha256'] == LIBRARY_SHA and
         type(plan['library']['path']) is str and Path(plan['library']['path']).is_absolute(), 'hypothesis_fixed_ELF_metadata')
    return plan, request


def authorize(plan_path, auth_path):
    plan, request = load_plan(plan_path)
    auth = io.read(auth_path)
    expected = {'kind': AUTH_KIND, 'allowed': True, 'plan': ref(plan_path), 'request': plan['request'],
                'source_pins': plan['source_pins'], 'budgets': plan['budgets'], 'maximum_native_ends': 2,
                'hypothetical_input_acknowledged': True, 'no_live_action': True}
    need(canonical(auth) == canonical(expected), 'hypothesis_exact_authorization_required')
    return {'kind': 'sealed_owned_gene_hypothesis_permit', '_seal': _HYPOTHESIS_SEAL,
            'plan': plan, 'request': request, 'plan_ref': ref(plan_path), 'auth_ref': ref(auth_path)}


def require_hypothesis_permit(permit, projected_request):
    need(type(permit) is dict and permit.get('kind') == 'sealed_owned_gene_hypothesis_permit' and
         permit.get('_seal') is _HYPOTHESIS_SEAL, 'independent_hypothesis_permit_required_before_native')
    checked(permit['plan_ref']); checked(permit['auth_ref'])
    # Do not trust mutated in-memory plan/request even when the disk pins match.
    fresh = authorize(permit['plan_ref']['file'], permit['auth_ref']['file'])
    plan, request = fresh['plan'], fresh['request']
    need(fresh['plan_ref'] == permit['plan_ref'] and fresh['auth_ref'] == permit['auth_ref'] and
         canonical(plan) == canonical(permit['plan']) and canonical(request) == canonical(permit['request']),
         'hypothesis_permit_payload_changed')
    need(canonical(execution_projection(request)) == canonical(projected_request), 'hypothesis_exact_execution_projection')


def verify_library(permit):
    path = Path(permit['plan']['library']['path'])
    raw = path.read_bytes()
    need(len(raw) == LIBRARY_BYTES and sha256(raw).hexdigest() == LIBRARY_SHA, 'hypothesis_original_ELF_changed')
    return path


def build_hypothesis_battle(request, gate, journal, *, permit, progress):
    """Isolated factory; nested Engine is AST-identical to frozen build_battle."""
    progress['stage'] = 'before_independent_exact_permit'
    require_hypothesis_permit(permit, request)
    library = verify_library(permit)
    gate.check()
    from sanguo.native_replay import NativeReplayBattle
    holder = {}
    class Engine(NativeReplayBattle):
        @property
        def reconstruction_events(self):return getattr(self,STATE)['events']
        @property
        def reconstruction_journal_cursor(self):return getattr(self,STATE)['journal_cursor']
        @reconstruction_journal_cursor.setter
        def reconstruction_journal_cursor(self,value):getattr(self,STATE)['journal_cursor']=value
        def _call(self,target,*args,**kwargs):
            gate.check();observer=holder.get('observer')
            if target==0x9D6C88 and observer is not None and observer.primary_hp_tap is not None:
                observer.primary_hp_tap.configure(args[0],args[2],args[3])
            if target==0x9D71D8 and observer is not None:_before_original_start(self,observer,request,args[0])
            value=super()._call(target,*args,**kwargs)
            if observer is not None:observer.flush_host_return()
            gate.check();return value
    engine = Engine.__new__(Engine)
    progress.update(engine=engine, stage='engine_constructor_entered')
    Engine.__init__(engine, str(library), ROOT, manifest=MANIFEST, observe=True)
    progress['stage'] = 'engine_constructor_completed'
    inventory = io.read('evidence/native-mechanics-complete-0433-20261031.json')
    observer = Observer.__new__(Observer)
    progress.update(observer=observer, stage='observer_constructor_entered')
    Observer.__init__(observer, engine, inventory, gate, None)
    holder['observer'] = observer
    observer.legacy = legacy_module()
    observer.request = deepcopy(request)
    progress['stage'] = 'original_combat_config_load_entered'
    engine.load_combat_config(); gate.check()
    observer.cold_checkpoint = engine.checkpoint(); gate.check()
    journal.save('whole_cold_original_config_checkpoint_ready', {
        'library': permit['plan']['library'], 'manifest_sha256': engine.provider.manifest_sha256,
        'full173_exec_onTrigger': True, 'loaded_config_readiness': deepcopy(engine.combat_readiness),
        'constructor_derivation': permit['request']['constructor_derivation']})
    progress['stage'] = 'build_completed'
    return engine, observer


def _native_conflict_check(engine, request, journal, role):
    rows = []
    for slot, card in enumerate(request['native_replay_json']['playerinfodown']['card'], 1):
        conflict = bool(card['inscription'] and engine._call(INSCRIPTION_CONFLICT, engine.config,
                                                             card['id'], card['stars'], 0, card['inscription']))
        rows.append({'slot': slot, 'card_id': card['id'], 'stars': card['stars'],
                     'inscription': card['inscription'], 'conflict': conflict})
    journal.save('original_inscription_conflict_before_pass', {'role': role, 'rows': rows})
    need(not any(r['conflict'] for r in rows), 'hypothesis_native_inscription_conflict')
    return rows


def run_authorized(plan_path, auth_path, out_path):
    permit = authorize(plan_path, auth_path)
    request = execution_projection(permit['request'])
    out = Path(out_path).resolve()
    outputs = (ROOT / 'outputs').resolve()
    need(out.is_relative_to(outputs) and out != outputs, 'hypothesis_new_contained_native_output_only')
    out.mkdir(parents=True, exist_ok=False)
    journal = Journal(out)
    gate = Gate(permit['plan']['budgets'])
    progress, runs, conflict_runs = {}, [], []
    save_new(out / 'started.public.json', {'kind': 'owned_gene_hypothesis_native_started', 'started_at_utc': now(),
                                          'request': permit['plan']['request'], 'plan': permit['plan_ref'],
                                          'authorization': permit['auth_ref'], 'no_retry': True})
    try:
        journal.save('complete_explicit_hypothesis_before_native_import', permit['request'])
        engine, observer = build_hypothesis_battle(request, gate, journal, permit=permit, progress=progress)
        for i, role in enumerate(('main', 'CP')):
            if i:
                engine.restore(observer.cold_checkpoint); gate.check()
            conflict_runs.append(_native_conflict_check(engine, request, journal, role))
            journal.save('before_authorized_pass', {'pass': i, 'role': role})
            semantic = _run_pass(engine, observer, request, gate, journal)
            save_new(out / (role + '.raw.json.gz'), semantic, compressed=True)
            runs.append(semantic)
            need(semantic['full_views'][0]['state']['max_native_turns'] == request['max_native_turns'],
                 'hypothesis_original_maxTurn_readback')
        delta = observer.legacy.first_difference(runs[0], runs[1])
        journal.save('whole_CP_first_difference_before_decision', delta)
        need(delta is None and conflict_runs[0] == conflict_runs[1], 'hypothesis_whole_cold_CP_diverged')
        require_hypothesis_permit(permit, request)
        gate.check()
        from sanguo._guild_boss.metrics import measure
        measured = measure(runs[0]['readonly_observer'], request['scoring_assumption'])
        metrics_pin = save_new(out / 'metrics.public.json', measured)
        curve = measured['UI_curve_candidates']
        need(type(curve) is list and bool(curve), 'hypothesis_complete_curve_required')
        last = curve[-1]
        result = {'kind': 'owned_gene_hypothesis_full_cold_CP_result', 'status': 'native_terminal_and_full_cold_CP_complete',
                  'finished_at_utc': now(), 'request': permit['plan']['request'], 'domain': 'hypothesis',
                  'actual_owned_request': False, 'native_main_ends': 1, 'CP_ends': 1,
                  'whole_observed_semantics_CP_equal': True, 'all_guest_end_memory_bytes_compared': False,
                  'primary_known': (last or {}).get('candidate_cumulative_by_role', {}).get('primary', 0),
                  'ui_round': last['UI_round'] if last else None, 'metrics': metrics_pin,
                  'main_raw': ref(out / 'main.raw.json.gz'), 'CP_raw': ref(out / 'CP.raw.json.gz'),
                  'native_inscription_conflicts': conflict_runs[0],
                  'budget_used': {'microsteps': gate.steps, 'events': gate.events},
                  'certified_primary_gross': None, 'server_legality': None, 'server_score': None, 'acquisition_verified': None,
                  'new_live_actions': 0, 'no_retry': True}
        gate.check()
        save_new(out / 'result.public.json', result)
        return result
    except BaseException as error:
        partial = preserve_partial_failure(out, progress)
        save_new(out / 'failure.public.json', {'kind': 'owned_gene_hypothesis_failed_raw_retained',
                                              'accepted': False, 'error_type': type(error).__name__, 'error': str(error),
                                              'native_ends_completed': len(runs), 'whole_CP_equal': None,
                                              'partial_raw_preservation': partial, 'no_retry': True})
        raise
    finally:
        journal.close()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == 'run-plan':
        parser = argparse.ArgumentParser(description='執行已審查的獨立假設 plan；精確重核所有來源，不重建或覆寫計畫。')
        parser.add_argument('plan')
        parser.add_argument('authorization')
        parser.add_argument('out', help='新的 outputs/ 子目錄，保存 native 原件與 result.public.json')
        args = parser.parse_args(argv[1:])
        result = run_authorized(args.plan, args.authorization, args.out)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boss', choices=sorted(hyp.KNOWN_TARGETS))
    parser.add_argument('out')
    parser.add_argument('genes', nargs='+')
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--scenario')
    parser.add_argument('--library')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check-only', action='store_true')
    mode.add_argument('--prepare-only', action='store_true')
    mode.add_argument('--run', action='store_true')
    args = parser.parse_args(argv)
    if args.check_only:
        request = compose_request(args.boss, args.genes, args.seed, scenario_path=args.scenario)
        print(json.dumps({'status': 'pure_hypothesis_preflight_passed', 'VM': 0, 'ELF_reads': 0,
                          'cost': request['derived_total_cost'], 'effective_input_sha256': request['effective_input_sha256'],
                          'lineup': request['lineup'], 'constructor_derivation': request['constructor_derivation'],
                          'native_conflict_check': 'not_run'}, ensure_ascii=False, indent=2))
        return 0
    out = prepare_plan(args.boss, args.out, args.genes, args.seed, library=args.library, scenario_path=args.scenario)
    if args.prepare_only:
        authorize(out / 'plan.json', out / 'authorization.json')
        print(json.dumps({'status': 'prepared_exact_hypothesis_plan_no_native', 'out': str(out), 'VM': 0, 'ELF_reads': 0}))
        return 0
    result = run_authorized(out / 'plan.json', out / 'authorization.json', out / 'native')
    save_new(out / 'summary.json', result)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(2)
