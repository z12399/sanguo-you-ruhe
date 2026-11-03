"""成對離線驗證：hyp.py <boss> <new-output-directory> <JSON {name:[genes]}>。

首項固定為基準；先做純資料預檢，再啟動原生 workers。詳見 hyp-usage.md。
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'src'))

from sanguo._guild_boss import io
from sanguo._guild_boss.search import (
    Search, ACCESS, ASSUMED_NEW, CONFIG, LEVEL_EVOLVE, UNOBTAINABLE_RARE6,
    candidates, catalog, gene_level, gene_stars, split_gene,
)
from sanguo._guild_boss.ladder import HARD_TO_GET, TOP_ONLY, paired, stats

LEGION = .35  # 沿用歷史假設；加算方式及實服積分未驗證。
SCORE_SUPPORTED = {'1000', '1010', '1001', '1011'}
KNOWN_TARGETS = {str(i) for i in range(1000, 1006)} | {str(i) for i in range(1010, 1016)} | {'1100', '1101'}
SPECIAL_CONFIG = CONFIG + 'SpecialBossLevelInfo.xml'
GUILD_CONFIG = 'evidence/client-resources/boss-google-0.43.3/assets/config/GuildBossLevelInfo.xml'


def settings(env):
    start, count, processes = (int(env.get(k, default)) for k, default in
                               [('HYP_START', 2000), ('HYP_N', 15), ('HYP_PROCESSES', 4)])
    if start < 0 or count < 2:
        raise ValueError('HYP_START 必須 >=0，HYP_N 必須 >=2')
    if not 1 <= processes <= 6:
        raise ValueError('HYP_PROCESSES 必須介於 1 與 6；CPU 約 40% 仍須由操作者監控')
    return list(range(start, start + count)), processes


def scenario_path(boss):
    if boss not in KNOWN_TARGETS:
        raise ValueError('unknown_boss:' + boss)
    return {'1015': 'outputs/search-1015-run001/scenario-size8.json',
            '1100': 'outputs/search-1100-run001/scenario-size8.json',
            '1101': 'models/guild-boss1101-mainline-growth-scenario-v1.json'}.get(
                boss, f'models/boss-rotation-special{boss}-scenario-20261102-v2.json')


def target_rules(boss):
    """只讀直接子節點，AbandonCard 絕不併入 SpecialCard。"""
    source = GUILD_CONFIG if boss in {'1100', '1101'} else SPECIAL_CONFIG
    row = ET.parse(ROOT / source).find(f".//BossInfo[@id='{boss}']")
    if row is None:
        raise ValueError('missing_BossInfo:' + boss)
    ids = lambda tag: [int(e.attrib['id']) for e in row.findall(tag)]
    return {'boss': boss, 'abandon_cards': ids('AbandonCard'), 'abandon_forces': ids('AbandonForce'),
            'restriction_scope': '選定 Boss XML 的 AbandonCard／AbandonForce；未宣稱實服合法性',
            'special_cards': ids('SpecialCard'), 'special_forces': ids('SpecialForce'),
            'special_sexes': ids('SpecialSex'), 'effect_param': float(row.attrib['effectParam']),
            'score_supported': boss in SCORE_SUPPORTED, 'source': io.ref(source)}


def parse_spec(path):
    spec = io.strict(Path(path).read_bytes())
    if not isinstance(spec, dict) or not spec:
        raise ValueError('spec 必須是非空 {名稱:[基因...]}；首項為基準')
    for name, genes in spec.items():
        if not name or not isinstance(genes, list) or not genes or not all(isinstance(g, str) for g in genes):
            raise ValueError('bad_lineup_spec:' + name)
    return {name: tuple(genes) for name, genes in spec.items()}


def preflight(boss, path, lines):
    scenario = io.read(path)
    if scenario['config_id'] != int(boss):
        raise ValueError('scenario_boss_mismatch')
    rules = target_rules(boss)
    cards, rares, _ = catalog()
    roster, _, _, refs = io.load_sources(scenario)
    owned = {r['instance']: r['observed_current_Card14'] for r in roster['cards']}
    best_stars = {}
    for card in owned.values():
        best_stars[card['id']] = max(best_stars.get(card['id'], 0), card['stars'])
    pool = candidates(path)
    if any(g.startswith('new') for genes in lines.values() for g in genes):
        access = io.read(ACCESS)['unavailable_interval']
        blocked = {int(r['card_id']) for key in ('entries', 'cards', 'bound_entries') for r in access.get(key, [])}
        if not blocked:
            raise ValueError('unavailable_interval_entries_required')
        for genes in lines.values():
            for gene in genes:
                alias, _ = split_gene(gene)
                if not alias.startswith('new'):
                    continue
                card_id = int(alias[3:])
                xml = cards.get(card_id)
                if xml is None or card_id in blocked or card_id >= 500 or xml.get('type') != '0' or '*' in xml.get('Name', ''):
                    raise ValueError('new_card_not_in_obtainable_scope:' + gene)
                # 明示假設可用已有卡的另一份副本；同隊重複 CardID 仍由 valid 拒絕。
                pool[alias] = {'id': card_id, 'cost': int(xml.attrib['cost']), 'base_cost': int(xml.attrib['cost']),
                               'level': ASSUMED_NEW['level'], 'evolve': ASSUMED_NEW['evolve'],
                               'stars': min(ASSUMED_NEW['stars'], int(xml.attrib['maxstar']))}
    proxy = Search.__new__(Search)  # 純資料：不呼叫 constructor，不啟動原生或 Pool。
    proxy.candidates, proxy.rares = pool, rares
    proxy.cost_cap, proxy.max_size = scenario['constraints']['cost_cap'], 8
    details, errors = {}, []
    for name, genes in lines.items():
        rows = []
        for slot, gene in enumerate(genes, 1):
            try:
                alias, inscription = split_gene(gene)
                info = proxy.info(gene)
                card_id = info['id']
                xml = cards[card_id]
                level, stars = gene_level(gene), gene_stars(gene)
                if level is not None and level not in LEVEL_EVOLVE:
                    raise ValueError('level_not_reachable')
                level = info['level'] if level is None else level
                stars = info['stars'] if stars is None else stars
                if stars > int(xml.attrib['maxstar']):
                    raise ValueError('stars_above_maxstar')
                if card_id in TOP_ONLY and stars != int(xml.attrib['maxstar']):
                    raise ValueError('user_requires_maxstar')
                if best_stars.get(card_id, 0) >= 5 and stars < 5 and card_id not in HARD_TO_GET:
                    raise ValueError('user_forbids_owned_five_star_downgrade')
                if card_id in rules['abandon_cards'] or int(xml.attrib['shili']) in rules['abandon_forces']:
                    raise ValueError('boss_abandon_card_or_force')
                original = owned.get(alias, {})
                if inscription is not None and inscription != original.get('inscription', 0) and (rares[inscription] >= 7 or inscription in UNOBTAINABLE_RARE6):
                    raise ValueError('user_unobtainable_inscription')
                if original.get('rune', 0) and stars < int(xml.attrib['maxstar']):
                    raise ValueError('rune_requires_maxstar')
                rows.append({'slot': slot, 'gene': gene, 'card_id': card_id, 'name': xml.attrib['Name'],
                             'stars': stars, 'level': level, 'cost': info['cost'],
                             'inscription': original.get('inscription', 0) if inscription is None else inscription,
                             'rune': original.get('rune', 0), 'hypothetical': alias.startswith('new') or gene != alias,
                             'force': int(xml.attrib['shili']), 'female_attribute': xml.attrib.get('Female')})
            except (ValueError, KeyError) as error:
                errors.append(f'{name} / {gene}: {error}')
        if len(rows) == len(genes):
            if not proxy.valid(genes):
                errors.append(f'{name}: 重複卡種、成本、隊伍長度或銘文階級門檻不符')
            details[name] = rows
    if errors:
        raise ValueError('預檢失敗；保留原首隊，不會改用下一隊作基準：\n' + '\n'.join(errors))
    return rules, details, pool, {'scenario': io.ref(path), 'tool': io.ref(__file__),
                                 'cards': io.ref(CONFIG + 'CardBaseInfo.xml'),
                                 'inscriptions': io.ref(CONFIG + 'Inscription.xml'),
                                 'acquisition_scope': io.ref(ACCESS), **refs}


def score_estimate(rules, rows, mean):
    if not rules['score_supported'] or rules['special_sexes'] or mean is None:
        return None
    hits = sum((r['card_id'] in rules['special_cards']) + (r['force'] in rules['special_forces']) for r in rows)
    multiplier = 1 + LEGION + hits * rules['effect_param'] / 100
    return {'hits': hits, 'multiplier': multiplier, 'estimated_points': round(mean * multiplier / 100),
            'status': '待驗證假設；非伺服器積分', 'legion_additive_assumption': LEGION}


def summarize(boss, lines, details, rules, seeds, processes, sources, raw_rows):
    by_lineup = {}
    for row in raw_rows:
        key = (tuple(row['lineup']), row['seed'])
        if key in by_lineup:
            raise ValueError('duplicate_result_lineup_seed')
        by_lineup[key] = row
    result, good_scores = {}, {}
    for name, genes in lines.items():
        scores, rounds, failures = {}, {}, []
        for seed in seeds:
            row = by_lineup.get((genes, seed))
            if row is None or 'error' in row or 'primary_known' not in row or 'ui_round' not in row:
                failures.append({'seed': seed, 'error': (row or {}).get('error', 'missing_or_incomplete_result')})
                continue
            scores[seed], rounds[seed] = row['primary_known'], row['ui_round']
        good_scores[name] = scores
        result[name] = {'lineup': details[name], 'cost': sum(r['cost'] for r in details[name]),
                        'legality': '通過本工具預檢；非實服合法性認證',
                        'completed': len(scores), 'expected': len(seeds), 'failures': failures,
                        'status': 'complete' if not failures else 'incomplete',
                        'damage': stats(scores, rounds) if scores else None,
                        'per_seed': [{'seed': seed, 'primary_known': scores[seed], 'ui_round': rounds[seed]}
                                     for seed in seeds if seed in scores]}
    base = next(iter(lines))
    for name, row in result.items():
        complete = row['status'] == 'complete' and result[base]['status'] == 'complete'
        comparison = paired(good_scores[base], good_scores[name]) if complete else None
        if comparison is not None:
            wins = sum(good_scores[name][s] > good_scores[base][s] for s in seeds)
            comparison.update({'wins': wins, 'win_rate': wins / len(seeds),
                               'interval_method': 'normal_approximation_1.96_SE_not_multiple_comparison_corrected'})
        row['paired_vs_base'] = comparison
        row['score_estimate'] = score_estimate(rules, details[name], row['damage']['mean']) if complete else None
    return {'schema_version': 1, 'kind': 'paired_hypothesis_summary', 'boss': boss,
            'created_at_utc': datetime.now(timezone.utc).isoformat(), 'baseline_name': base,
            'seeds': seeds, 'processes': processes, 'sources': sources, 'target_rules': rules,
            'status': 'complete' if all(r['status'] == 'complete' for r in result.values()) else 'incomplete',
            'assumptions': ['採用指定情境、當次截取配置與固定原生庫，離線結果尚未實戰校準。',
                            '相同種子是成對亂數帶；不保證不同隊伍每個事件消耗相同亂數。',
                            '信賴半寬為常態近似；小樣本及多組挑選須使用新種子複驗。',
                            '失敗場次不當成零傷害；任何一側不完整時不提供成對比較或估分。',
                            '搜尋捷徑 main 結果；入選方案仍須正常 main＋完整 coldCP 驗證。',
                            '僅週一／週二提供歷史加算估分；其餘目標 score_estimate=null。'],
            'lineups': result}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('boss', choices=sorted(KNOWN_TARGETS))
    parser.add_argument('out')
    parser.add_argument('spec')
    parser.add_argument('--check-only', action='store_true', help='只做純資料預檢，不建立輸出目錄或啟動原生')
    args = parser.parse_args(argv)
    seeds, processes = settings(os.environ)
    path, lines = scenario_path(args.boss), parse_spec(args.spec)
    rules, details, pool, sources = preflight(args.boss, path, lines)
    if args.check_only:
        print(json.dumps({'status': 'preflight_passed', 'baseline_name': next(iter(lines)),
                          'seeds': seeds, 'processes': processes, 'target_rules': rules,
                          'lineups': details}, ensure_ascii=False, indent=2))
        return 0
    search = Search(path, args.out, processes=processes, max_size=8, log=lambda *r: None)
    search.candidates = pool
    try:
        search.evaluate('hyp', list(dict.fromkeys(lines.values())), seeds)
    except BaseException:
        search.pool.terminate()
        raise
    else:
        search.pool.close()
    finally:
        search.stream.close()
        search.pool.join()
    raw_rows = [json.loads(line) for line in (search.out / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
    summary = summarize(args.boss, lines, details, rules, seeds, processes, sources, raw_rows)
    (search.out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for name, row in summary['lineups'].items():
        damage, comparison = row['damage'], row['paired_vs_base']
        print(name, row['status'], 'mean', damage['mean'] if damage else None,
              'p10', damage['p10'] if damage else None, 'cost', row['cost'],
              '| paired', comparison, '| estimate', row['score_estimate'], '| failures', row['failures'])
    print('summary:', search.out / 'summary.json')
    return 0 if summary['status'] == 'complete' else 2


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(2)
