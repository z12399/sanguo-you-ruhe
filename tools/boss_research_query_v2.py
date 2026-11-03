"""可攜魔王研究索引 v2。按 v1 公開來源與 v2 增量收據重建查詢。"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boss_research_query as v1

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = 'models/boss-research-index-20261103-v2.json'
require = v1.require
SOURCE_FILES = {
    'thu_result': 'evidence/thursday-result-20261103.json',
    'thu_review': 'evidence/thursday-root-acceptance-20261103.json',
    'liao_prereg': 'evidence/guild-boss1101-prereg-v2-20261103.json',
    'liao_screen': 'evidence/guild-boss1101-screen-v2-result-20261103.json',
    'liao_regression': 'evidence/guild-boss1101-regression-result-20261103.json',
    'liao_result': 'evidence/guild-boss1101-result-20261103.json',
    'liao_review': 'evidence/guild-boss1101-root-review-20261103.json',
    'fri_position_prereg': 'evidence/friday-position-prereg-20261103.json',
    'fri_position_result': 'evidence/friday-position-result-20261103.json',
    'fri_position_review': 'evidence/friday-position-root-review-20261103.json',
}


def file_ref(filename, raw):
    return {'file': filename, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def origin(source, pointer):
    return {'source': source, 'pointer': pointer}


def close(left, right, tolerance=1e-7):
    return math.isclose(left, right, rel_tol=0, abs_tol=tolerance)


class ReceiptRows:
    def __init__(self, base, docs):
        self.base, self.docs = base, docs
        self.additions = {key: {} for key in ('observed_cards', 'configurations', 'records', 'selected_replays', 'target_updates', 'paired_comparisons')}
        roster = v1.selected(docs, base['observed_roster_origin'])
        self.owned = {row['instance']: row['observed_current_Card14'] for row in roster}

    def config(self, study, group, locator, genes, cost):
        cards = v1.selected(self.docs, locator)
        require([c['gene'] for c in cards] == genes, '牌序與來源不符')
        for card in cards:
            match = v1.GENE.fullmatch(card['gene'])
            require(match is not None and match[1] in self.owned, '來源缺少持有卡')
            alias = match[1]
            observed = self.owned[alias]
            self.additions['observed_cards'][alias] = {'card_id': observed['id'], **{k: observed[k] for k in ('stars', 'level', 'inscription', 'rune')}}
        config = v1.canonical_configuration(cards, 'hyp_cards', self.additions['observed_cards'])
        require(config['cost'] == cost, '牌組成本與來源不符')
        key = study + '_' + group
        row = {'family': study, 'source_group': group, 'origin': locator, 'configuration': config}
        if key in self.additions['configurations']:
            require(self.additions['configurations'][key]['configuration'] == config, '早晚場同名配裝不同')
        else:
            self.additions['configurations'][key] = row
        return key

    def record(self, target, study, phase, group, locator, rows, seeds, cost, *, reported=None):
        config = self.additions['configurations'][study + '_' + group]['configuration']
        require(cost == config['cost'], '結果成本與精確配置不符')
        require([r[0] for r in rows] == seeds and len(set(seeds)) == len(seeds), '種子或排列不符')
        damage, rounds = [r[1] for r in rows], [r[2] for r in rows]
        require(all(type(n) is int and n >= 0 for n in damage), '王傷害欄位無效')
        require(all(type(n) is int and 0 <= n <= 40 for n in rounds), 'UI 回合欄位無效')
        n = len(rows)
        reached = rounds.count(40)
        summary = {'n': n, 'mean': statistics.mean(damage), 'min': min(damage),
                   'p10_order_statistic': sorted(damage)[n//10], 'median_standard': statistics.median(damage),
                   'max': max(damage), 'UI40_count': reached, 'UI40_fraction': reached/n,
                   'mean_end_UI_round': statistics.mean(rounds)}
        if reported is not None:
            for field, value in reported.items():
                require(close(summary[field], value, 0.500001 if field == 'mean' else 1e-7), f'來源摘要不符：{field}')
        key = f'{target}.{study}.{phase}.{group}'
        require(key not in self.additions['records'], '重複階段記錄')
        self.additions['records'][key] = {
            'target_id': target, 'phase': phase, 'study': study, 'configuration_id': study + '_' + group,
            'measure': deepcopy(v1.MEASURE), 'pairing_id': f'{target}:{study}:{phase}',
            'origin': {**locator, 'group': group},
            'sample': {'seeds': seeds, 'original_primary_damage': damage, 'end_UI_rounds': rounds,
                       'summary': summary, 'cost': cost, 'source_reported_mean': reported.get('mean') if reported else None,
                       'extra_independent_samples_from_CP': 0,
                       'selected_historical_diagnostic_tapes': phase == 'historical-regression'},
        }
        return key

    def replay(self, record_id, seed, damage, end_ui, locator, route, role, *, equal, curve_equal, raw_hash):
        record = self.additions['records'][record_id]
        target, cfg, group = record['target_id'], record['configuration_id'], record['origin']['group']
        require(equal is True and curve_equal is True, '未通過完整 cold CP 及 fast 曲線比對')
        require(type(raw_hash) is str and len(raw_hash) == 64, '完整原件雜湊缺失')
        sample = record['sample']
        require(seed in sample['seeds'], '選定重播 seed 未出現在其來源實驗')
        index = sample['seeds'].index(seed)
        require((sample['original_primary_damage'][index], sample['end_UI_rounds'][index]) == (damage, end_ui),
                'CP 與精確配置、seed 的原王傷害／終局不符')
        key = f'{record_id}.seed{seed}'
        self.additions['selected_replays'][key] = {
            'target_id': target, 'phase': record['phase'], 'group': group, 'configuration_id': cfg,
            'record_id': record_id, 'origin': locator, 'execution_route': route, 'selection_role': role,
            'observation': {'seed': seed, 'known_original_primary': damage, 'UI_terminal_round': end_ui,
                            'main_CP_observed_bytes_equal': True, 'complete_raw_sha256': raw_hash,
                            'extra_independent_samples': 0, 'coverage': 'only_this_exact_target_configuration_and_seed',
                            'quantity': 'positive_HP_subtraction_total', 'unit': 'HP_damage', 'object': 'original_primary', 'denominator': None},
        }

    def contrast(self, target, study, phase, group, locator, source_differences, source_mean, source_half_width, wins, losses):
        key = f'{target}.{study}.{phase}'
        rows = self.additions['records']
        control, candidate = rows[key + '.A']['sample'], rows[key + '.' + group]['sample']
        require(control['seeds'] == candidate['seeds'], '成對比較種子不一致')
        differences = [b - a for a, b in zip(control['original_primary_damage'], candidate['original_primary_damage'])]
        require(source_differences is None or differences == source_differences, '逐帶差值不符')
        mean = statistics.mean(differences)
        half_width = 1.96 * statistics.stdev(differences) / math.sqrt(len(differences))
        require(close(source_mean, mean, .500001) and close(source_half_width, half_width, .500001), '成對差或半寬不符')
        require((wins, losses) == (sum(x > 0 for x in differences), sum(x < 0 for x in differences)), '成對勝負不符')
        self.additions['paired_comparisons'][key + '.' + group + '_minus_A'] = {
            'target_id': target, 'record_ids': [key + '.A', key + '.' + group], 'origin': locator,
            'mean_difference': mean, 'normal_1_96_SE_half_width': half_width, 'wins': wins, 'losses': losses,
            'ties': len(differences) - wins - losses, 'paired_seeds': control['seeds'], 'differences': differences}

    def target(self, target, status, note, locator, accepted=None):
        value = v1.selected(self.docs, locator)
        self.additions['target_updates'][target] = {
            **self.base['targets'][target], 'status': status, 'note': note,
            'context': {**locator, 'value': value}, 'current_round_result': 'indexed_bounded_offline_results',
            'current_round_accepted_configuration': accepted}


def checked_stats(row, keys):
    return {name: row[key] for name, key in keys.items()}


def read_thursday(out):
    doc = out.docs['thu_result']
    prereg = out.docs['thursday_prereg']
    peer = out.docs['thu_review']
    require(doc['kind'] == 'thursday_saved_paired_results_and_selected_mechanism_review', '週四結果種類不符')
    require(doc['sample_accounting']['screening'] == 64 and doc['sample_accounting']['fresh_validation'] == 128, '週四階段筆數不符')
    expected_names = list(prereg['lineups'])
    require(len(expected_names) == 4 and set(name[0] for name in expected_names) == set('ABCD'), '週四四組缺失')
    phases = set()
    for i, block in enumerate(doc['datasets']):
        target, stage = str(block['target']), block['phase']
        require(target in {'1003', '1013'} and stage in {'mechanism', 'validation'}, '週四目標／階段不符')
        require((target, stage) not in phases and block['execution_failures'] == 0, '週四重複階段或執行失敗')
        phases.add((target, stage))
        screen = stage == 'mechanism'
        phase = 'screening' if screen else 'validation'
        seeds = list(range(9000, 9008)) if screen else list(range(9100, 9132))
        require(block['seeds'] == seeds and set(block['lineups']) == {n for n in expected_names if screen or n[0] in 'AC'}, '週四分組或 seed 不符')
        for name, row in block['lineups'].items():
            group = name[0]
            pre_locator = origin('thursday_prereg', f'/pure_preflight/{target}/lineups/{name}')
            require(v1.selected(out.docs, pre_locator) == row['cards'] and prereg['lineups'][name] == row['genes'] == doc['candidate_spec'][name], '週四配裝與預註冊不一致')
            out.config('thursday', group, pre_locator, row['genes'], row['cost'])
            locator = origin('thu_result', f'/datasets/{i}/lineups/{name}')
            values = [(r['seed'], r['primary_known'], r['UI_round']) for r in row['per_seed']]
            keys = {'n': 'n', 'mean': 'mean', 'min': 'min', 'max': 'max', 'median_standard': 'standard_median',
                    'p10_order_statistic': 'p10_ordered_index_n_div_10', 'UI40_count': 'UI40_count'}
            out.record(target, 'thursday', phase, group, locator, values, seeds, row['cost'], reported=checked_stats(row['independent_statistics'], keys))
    require(phases == {(t, p) for t in ('1003', '1013') for p in ('mechanism', 'validation')}, '週四來源階段不完整')
    require(peer['independently_recomputed_raw_rows'] == 192, '週四根審未涵蓋全部逐帶值')
    for target, key, phase, seed in [('1003', 'selected_early_C9000_full_raw', 'screening', 9000), ('1013', 'selected_late_C9129_full_raw', 'validation', 9129)]:
        row = doc[key]
        checked = next(r for r in peer['selected_full_raw_CP_checks'] if r['case'] == row['case'])
        require(row['case'] == f'{target} C seed{seed}' and checked['complete_decompressed_equal'] is True and checked['raw_sha256'] == row['decompressed_sha256'], '週四精確 CP 原件不符')
        out.replay(f'{target}.thursday.{phase}.C', seed, row['primary_total'], (row['terminal']['turn_internal'] + 1)//2,
                   origin('thu_result', '/' + key), 'normal-owned', '篩選例' if phase == 'screening' else '看過驗證後選出的低例',
                   equal=row['decompressed_bytes_equal'], curve_equal=all(row['fast_exact_match'].values()), raw_hash=row['decompressed_sha256'])
        base = out.additions['records'][f'{target}.thursday.validation.C']['origin']
        pair_locator = origin('thu_result', base['pointer'] + '/paired_vs_A')
        pair = v1.selected(out.docs, pair_locator)
        out.contrast(target, 'thursday', 'validation', 'C', pair_locator, None, pair['mean_difference'],
                     pair['normal_approximation_1_96_SE_half_width'], pair['positive'], pair['negative'])
        out.target(target, 'validated-improved-offline-baseline', '曹仁 C 對 A 的新 32 帶平均與 P10 提升，兩場均 0/32 到 UI40。', origin('thu_result', '/decisions/C'), 'thursday_C')


def read_friday_position(out):
    doc, prereg = out.docs['fri_position_result'], out.docs['fri_position_prereg']
    peer = out.docs['fri_position_review']
    require(peer['kind'] == 'friday_position_root_nonblind_review' and peer['screen_rows_checked'] == 60, '週五 position 根審階段不完整')
    require(doc['kind'] == 'friday_position_paired_screen_and_six_selected_full_raw_review' and
            doc['sample_accounting']['new_seed_holdout_executions'] == 0, '週五 position 階段不符')
    require(prereg['kind'] == 'friday_position_second_stage_preregistration' and doc['candidate_spec'] == prereg['candidate_spec'], '週五 position 組別不符')
    require(set(doc['datasets']) == {'1004', '1014'}, '週五 position 目標集合錯誤')
    for target, block in doc['datasets'].items():
        seeds = list(range(8600, 8615))
        require(block['seeds'] == seeds and set(block['lineups']) == {'A', 'B'}, '週五 position 樣本不符')
        for name, genes in doc['candidate_spec'].items():
            group = name[0]
            row = block['lineups'][group]
            pre_locator = origin('fri_position_prereg', f'/pure_preflight/{target}/lineups/{name}')
            out.config('friday_position', group, pre_locator, genes, row['cost'])
            locator = origin('fri_position_result', f'/datasets/{target}/lineups/{group}')
            values = list(zip(seeds, row['per_seed_primary_known'], row['per_seed_UI_round'], strict=True))
            keys = {'n': 'n', 'mean': 'mean', 'min': 'min', 'max': 'max', 'median_standard': 'median',
                    'p10_order_statistic': 'P10', 'UI40_count': 'reached_UI40_count'}
            out.record(target, 'friday_position', 'screening', group, locator, values, seeds, row['cost'], reported=checked_stats(row, keys))
        locator = origin('fri_position_result', f'/datasets/{target}/paired_B_minus_A')
        pair = v1.selected(out.docs, locator)
        out.contrast(target, 'friday_position', 'screening', 'B', locator, pair['per_seed_differences'], pair['mean'],
                     pair['half_width_1_96_SE'], pair['wins'], pair['losses'])
        reviewed = peer['paired'][target]
        require(close(reviewed['mean_delta'], pair['mean']) and close(reviewed['half_width'], pair['half_width_1_96_SE']) and reviewed['wins'] == pair['wins'], '週五成對比較與根審不符')
        out.target(target, 'position-screen-negative-no-holdout', '左慈提前首張的 B 在這批篩選低於 A，未進新種子驗證。A 沿用前輪 C 作控制。', origin('fri_position_result', '/decisions/B'))
    require(len(doc['six_selected_full_raw_reviews']) == 6, '週五 position 需六個選例')
    for case, row in doc['six_selected_full_raw_reviews'].items():
        seed, target, group = row['seed'], str(row['target']), row['group']
        require(case == f'{target}-{group}{seed}' and row['selected_after_screening'] is True and row['adds_independent_seed_samples'] == 0, '週五選例身分不符')
        checked = next(r for r in peer['selected_full_replays'] if r['case'] == case)
        require(checked['full_compressed_and_expanded_CP_equal'] is True and checked['primary_curve_equal'] is True and
                (checked['raw_sha256'], checked['primary_known'], checked['UI']) == (row['decompressed_sha256'], row['primary_known'], (row['terminal']['turn_internal'] + 1)//2), '週五選例與根審不符')
        out.replay(f'{target}.friday_position.screening.{group}', seed, row['primary_known'], (row['terminal']['turn_internal'] + 1)//2,
                   origin('fri_position_result', '/six_selected_full_raw_reviews/' + case), 'normal-owned', '篩選後低高例或同帶控制',
                   equal=row['main_CP_decompressed_bytes_equal'], curve_equal=row['full_per_round_curve_matches_fast'], raw_hash=row['decompressed_sha256'])


def read_zhangliao(out):
    prereg, screen, regression, result, review = (out.docs[k] for k in ('liao_prereg', 'liao_screen', 'liao_regression', 'liao_result', 'liao_review'))
    require(screen['kind'] == 'guild1101_v2_development_screen_result' and regression['kind'] == 'guild1101_fixed_historical_regression_result' and
            result['kind'] == 'guild1101_v2_fresh_validation_and_full_CP_result', '張遼三個階段種類不符')
    groups = {'A-owned-seven', 'B-luxun-push5', 'C-zhenji-before-zhaoyun', 'D-order-and-push5'}
    validation = result['fresh_validation']
    require(set(prereg['lineups']) == set(screen['lineups']) == groups and set(validation['lineups']) == {'A-owned-seven', 'B-luxun-push5'}, '張遼篩選／驗證組別不符')
    screen_seeds, validation_seeds = list(range(9200, 9216)), list(range(9300, 9332))
    require(screen['dataset']['seeds'] == screen_seeds and validation['seeds'] == validation_seeds, '張遼新篩選／驗證種子不符')
    old_seeds = [1046, 1047, 1058, 1059]
    require([r['seed'] for r in regression['cases']] == old_seeds and all(set(r['lineups']) == groups for r in regression['cases']), '歷史回歸種子或組別不符')
    for name, cfg in prereg['lineups'].items():
        group = name[0]
        locator = origin('liao_prereg', f'/lineups/{name}/cards')
        out.config('zhangliao', group, locator, cfg['genes'], cfg['cost'])
        require(cfg['cards'] == screen['lineups'][name]['details'] and cfg['genes'] == screen['lineups'][name]['genes'], '張遼篩選配置漂移')
        for phase, block, seeds, ptr, src in [
            ('screening', screen['lineups'][name]['stats'], screen_seeds, f'/lineups/{name}/stats', 'liao_screen'),
            ('validation', validation['lineups'].get(name), validation_seeds, f'/fresh_validation/lineups/{name}', 'liao_result')]:
            if block is None:
                continue
            if phase == 'validation':
                require(block['genes'] == cfg['genes'], '張遼驗證配置漂移')
            keys = {'n': 'n', 'mean': 'mean_exact', 'min': 'min', 'max': 'max', 'median_standard': 'median_standard' if phase == 'screening' else 'standard_median',
                    'p10_order_statistic': 'p10_order_statistic', 'UI40_count': 'reach_UI40_count'}
            values = [(r['seed'], r['primary_known'], r['ui_round']) for r in block['per_seed']]
            out.record('1101', 'zhangliao', phase, group, origin(src, ptr), values, seeds, block['cost'], reported=checked_stats(block, keys))
        values = [(r['seed'], r['lineups'][name]['primary_known'], r['lineups'][name]['ui_round']) for r in regression['cases']]
        for r in regression['cases']:
            require(r['lineups'][name]['curve'][-1] == r['lineups'][name]['primary_known'], '歷史回歸終值與曲線不符')
        record_id = out.record('1101', 'zhangliao', 'historical-regression', group, origin('liao_regression', '/cases'), values, old_seeds, cfg['cost'])
        record = out.additions['records'][record_id]
        record['origin']['per_seed_pointers'] = [f'/cases/{i}/lineups/{name}' for i, _ in enumerate(old_seeds)]
        record['sample']['historical_selection_roles'] = {str(r['seed']): r['selection_role'] for r in regression['cases']}
    expected_seeds = {1046, 1058, 9306}
    require({r['seed'] for r in result['complete_CP_cases']} == expected_seeds and len(result['complete_CP_cases']) == 3, '張遼三份 B 完整重播缺失')
    for i, row in enumerate(result['complete_CP_cases']):
        seed = row['seed']
        checker = next(r for r in review['full_CP'] if r['seed'] == seed)
        require(row['run'] == f'outputs/1101-B-seed{seed}-hyp-CP-20261103-run001' and checker['gzip_and_expanded_equal'] is True and
                checker['primary_known'] == row['primary_known_from_raw_stores'] and checker['UI_round'] == row['end_round'], '張遼 B 精確 CP 綁定不符')
        phase = 'historical-regression' if seed in old_seeds else 'validation'
        role = {1046: '舊低例救回', 1058: '舊低例仍在 UI13 破牆', 9306: '新 32 帶中位附近代表'}[seed]
        out.replay(f'1101.zhangliao.{phase}.B', seed, row['primary_known_from_raw_stores'], row['end_round'], origin('liao_result', f'/complete_CP_cases/{i}'),
                   'hypothesis-loadout', role, equal=row['main_CP_full_bytes_equal'], curve_equal=row['full_curve_equals_fast'], raw_hash=checker['raw_sha256'])
    pair = validation['paired_B_minus_A']
    require([r['seed'] for r in pair['per_seed']] == validation_seeds, '張遼成對差種子不符')
    out.contrast('1101', 'zhangliao', 'validation', 'B', origin('liao_result', '/fresh_validation/paired_B_minus_A'),
                 [r['delta'] for r in pair['per_seed']], pair['mean_exact'], pair['normal_half_width'], pair['wins'], pair['losses'])
    out.target('1101', 'push5-candidate-mean-improvement-unconfirmed', '陸遜推拿 5 的新 32 帶均值較高，成對半寬大於增量。舊帶 1046 救回，1058 仍早崩。', origin('liao_result', '/interpretation/recommendation'))
    target = out.additions['target_updates']['1101']
    target['execution_order'] = ['screening', 'historical-regression', 'validation']
    target['execution_order_origin'] = {**origin('liao_result', '/selection_and_schedule'), 'value': result['selection_and_schedule']}
    records = out.additions['records']
    ordered = sorted((k for k, r in records.items() if r['study'] == 'zhangliao'),
                     key=lambda k: (target['execution_order'].index(records[k]['phase']), records[k]['origin']['group']))
    for key in ordered:
        records[key] = records.pop(key)


def derive(base, documents):
    builder = ReceiptRows(base, documents)
    read_thursday(builder)
    read_zhangliao(builder)
    read_friday_position(builder)
    return builder.additions


def load_version1(root, references):
    filename = v1.DEFAULT_INDEX
    raw = v1.public_path(root, filename).read_bytes()
    require(set(references) == {'repository_LF', 'original_worktree_CRLF'}, 'v1 來源版別不完整')
    observed = file_ref(filename, raw)
    require(observed in references.values(), '原 v1 索引來源漂移')
    # Exact pins for each original byte representation; the only accepted difference is its line endings.
    lf = raw.replace(b'\r\n', b'\n')
    require(file_ref(filename, lf) == references['repository_LF'] and file_ref(filename, lf.replace(b'\n', b'\r\n')) == references['original_worktree_CRLF'], 'v1 兩份來源不是同內容的既有換行版本')
    return v1.load_index(root / filename, root)


def load_index(path=None, root=ROOT):
    root = Path(root)
    try:
        index = json.loads((Path(path) if path else root / DEFAULT_INDEX).read_bytes())
        require(index['schema_version'] == 2 and index['id'] == 'boss-research-index-20261103-v2', 'v2 索引版號錯誤')
        base = load_version1(root, index['base_index'])
        refs = index['increment_sources']
        require({k: p['file'] for k, p in refs.items()} == SOURCE_FILES, '增量來源清單不符')
        docs = {**v1.read_sources(base, root), **v1.read_sources({'sources': refs}, root)}
        # Check cross-document lineage as well as each file's own hash.
        prior = docs['liao_result']['preserved_prior_results']
        require(all(prior[name] == refs[key] for name, key in [('screen', 'liao_screen'), ('historical_regression', 'liao_regression'), ('prereg_v2', 'liao_prereg')]), '張遼整合來源跨版')
        require(prior['original_A_diagnostic'] == base['sources']['guild1101_diagnostic'], '歷史張遼 A 來源不符')
        require(docs['fri_position_review']['source'] == refs['fri_position_result'] and refs['thu_result'] in docs['thu_review']['sources'] and
                refs['liao_result'] in docs['liao_review']['sources'], '獨立整合審核與結果版本不符')
        expected = derive(base, docs)
        require(index['additions'] == expected, 'v2 自含資料與公開收據重建不符')
        combined = deepcopy(base)
        for section in ('configurations', 'records', 'selected_replays'):
            require(not (set(combined[section]) & set(expected[section])), 'v2 增量不能覆寫 v1 記錄')
            combined[section].update(expected[section])
        for alias, row in expected['observed_cards'].items():
            require(alias not in combined['observed_cards'] or combined['observed_cards'][alias] == row, '持有卡基準跨版漂移')
            combined['observed_cards'][alias] = row
        combined['targets'].update(expected['target_updates'])
        combined['paired_comparisons'] = expected['paired_comparisons']
        combined['sources'].update(refs)
        combined['catalog_versions'] = {'base': index['base_index'], 'v2_increment_sources': refs}
        return combined
    except v1.ResearchError:
        raise
    except (OSError, ValueError, KeyError, TypeError, IndexError, StopIteration) as error:
        raise v1.ResearchError(f'索引或必要來源欄位無效：{error}') from error


def route(replay):
    if 'execution_route' in replay:
        return replay['execution_route']
    return 'hypothesis-loadout' if replay['origin']['layout'] == 'guild1100_D' else 'normal-owned'


def card_signature(config):
    return [tuple(c[k] for k in ('slot', 'alias', 'card_id', 'stars', 'level', 'inscription', 'rune', 'cost')) for c in config['configuration']['cards']]


def coverage(index, record_id):
    record = index['records'][record_id]
    cfg = index['configurations'][record['configuration_id']]
    seeds = record['sample']['seeds']
    linked, others = [], []
    for key, replay in index['selected_replays'].items():
        observation = replay['observation']
        seed = observation['seed']
        if replay['record_id'] == record_id:
            linked.append({'seed': seed, 'replay_id': key, 'route': route(replay)})
        elif replay['target_id'] == record['target_id'] and seed in seeds and all(c['rune'] is not None for c in cfg['configuration']['cards']) and card_signature(index['configurations'][replay['configuration_id']]) == card_signature(cfg):
            position = seeds.index(seed)
            rounds = record['sample']['end_UI_rounds']
            if rounds is not None and observation['UI_terminal_round'] == rounds[position] and observation['known_original_primary'] == record['sample']['original_primary_damage'][position]:
                others.append({'seed': seed, 'replay_id': key, 'route': route(replay), 'from_phase': replay['phase']})
    direct = {r['seed'] for r in linked}
    return {'direct_full_CP': linked, 'other_epoch_matching_lineup_seed_round_and_subtotal': others,
            'seeds_without_direct_full_CP_in_this_record': [seed for seed in seeds if seed not in direct],
            'new_independent_samples_from_CP': 0}


def target_query(index, target_id):
    result = v1.target_query(index, target_id)
    for key, row in result['records'].items():
        row['native_observation_coverage'] = coverage(index, key)
    result['paired_comparisons_v2'] = {k: v for k, v in index['paired_comparisons'].items() if v['target_id'] == target_id}
    result['catalog_versions'] = index['catalog_versions']
    for key, replay in list(result['selected_replays'].items()):
        result['selected_replays'][key] = {**replay, 'execution_route': route(replay)}
    return result


def card_query(index, selector):
    result = v1.card_query(index, selector)
    for use in result['uses']:
        use['replay_coverage'] = coverage(index, use['record_id'])
        use.pop('fast_only_sample_count')
    result['catalog_versions'] = index['catalog_versions']
    return result


def render(result, command):
    if command == 'list':
        return v1.render(result, command)
    if command == 'card':
        lines = [f"{result['selector_type']} {result['selector']}｜整隊均值與各卡配裝分開列出。"]
        for use in result['uses']:
            card = use['tested']
            direct = ', '.join(f"{r['seed']} ({r['route']})" for r in use['replay_coverage']['direct_full_CP']) or '無'
            lines.append(f"{use['record_id']}｜{card['name']} 第{card['slot']}位 {card['stars']}星 Lv{card['level']} 銘文{card['inscription']}，整隊平均 {use['team_mean_original_primary_damage']:,.2f}，本階段 CP {direct}")
        lines.extend(f"{r['replay_id']}｜歷史診斷 seed{r['observation']['seed']}，新增獨立樣本 0" for r in result['historical_diagnostics'])
        return '\n'.join(lines)
    target = result['target']
    lines = [f"{target['target_id']} {target['label']}｜{target['note']}"]
    for key, record in result['records'].items():
        summary = record['sample']['summary']
        cp = record['native_observation_coverage']
        diagnostic = '（事前挑出的舊帶）' if record['phase'] == 'historical-regression' else ''
        lines.append(f"{key}{diagnostic}｜{summary['n']} 帶、原王小計平均 {summary['mean']:,.2f}、P10 {summary['p10_order_statistic']:,}、UI40 {summary['UI40_count']}/{summary['n']}")
        if cp['other_epoch_matching_lineup_seed_round_and_subtotal']:
            lines.append('  其他階段同配置／seed／回合／小計的重播：' + ', '.join(r['replay_id'] for r in cp['other_epoch_matching_lineup_seed_round_and_subtotal']))
        if cp['direct_full_CP']:
            lines.append('  本階段完整重播：' + ', '.join(f"{r['seed']} ({r['route']})" for r in cp['direct_full_CP']))
    for key, comp in result['paired_comparisons_v2'].items():
        lines.append(f"{key}｜成對差 {comp['mean_difference']:+,.1f} ±{comp['normal_1_96_SE_half_width']:,.1f}，{comp['wins']} 高、{comp['losses']} 低")
    for key, cfg in result['configurations'].items():
        cards = cfg['configuration']['cards']
        lines.append(f"{key}｜成本 {cfg['configuration']['cost']}｜" + '、'.join(f"{c['name']} {c['gene']} {c['stars']}星/Lv{c['level']}/銘文{c['inscription']}" for c in cards))
    for key, replay in result['selected_replays'].items():
        o = replay['observation']
        lines.append(f"{key}｜{route(replay)} 完整 CP，原王 {o['known_original_primary']:,}，終局 UI{o['UI_terminal_round']}，新增獨立樣本 0")
    return '\n'.join(lines)


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='查詢 v1 基準及 v2 增量收據')
    parser.add_argument('--index', type=Path)
    parser.add_argument('--json', action='store_true')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    sub.add_parser('target').add_argument('target_id')
    sub.add_parser('card').add_argument('selector')
    args = parser.parse_args(argv)
    try:
        index = load_index(args.index)
        if args.command == 'target':
            result = target_query(index, args.target_id)
        elif args.command == 'card':
            result = card_query(index, args.selector)
        else:
            result = {'targets': list(index['targets'].values()), 'sources': index['sources'], 'catalog_versions': index['catalog_versions']}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result, args.command))
        return 0
    except v1.ResearchError as error:
        print(f'研究查詢拒絕：{error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
