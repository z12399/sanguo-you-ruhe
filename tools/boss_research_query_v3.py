"""從公開凍結收據讀取魔王研究 v3，沿用 v2 的查詢與樣本格式。"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import boss_research_query_v2 as v2

v1 = v2.v1
require = v1.require
origin = v2.origin
ROOT = v2.ROOT
DEFAULT_INDEX = 'models/boss-research-index-20261103-v3.json'

# These public receipt nodes are the stage roots used by the four readers below.
STUDY_STAGES = {
    'dual_haoqi': {'prior-eight':('tuesday_old','/summaries'), 'preregistration':('tuesday_plan',''),
                   'validation':('tuesday_new','/groups'), 'selected-CP':('tuesday_new','/selected_full_replays')},
    'yuji_second': {'historical-diagnostic':('wed_support_historical','/targets/1012'), 'screening':('wed_support_screen','/screen'),
                    'validation':('wed_support_validation','/validation'), 'selected-CP':('wed_support_CP','/representatives')},
    'level70': {'original-diagnostic':('level_plan','/historical_context'), 'screening':('level_result','/screen'),
                'validation':('level_result','/heldout'), 'selected-CP':('level_result','/full_selected_pair')},
    'huatuo': {'screening':('friday_result','/datasets/1004'), 'validation':('friday_heal','/lineups'),
               'selected-CP':('friday_heal','/selected_B7904_CP')},
}
ACCEPTED_GROUPS = {'dual_haoqi':'D','yuji_second':'B','level70':None,'huatuo':None}


def compare(builder, target, study, phase, control, candidate, locator):
    """Join within one target and phase. Positive always means candidate above control."""
    prefix = f'{target}.{study}.{phase}.'
    ids = [prefix + group for group in (control, candidate)]
    a, b = [builder.additions['records'][i]['sample'] for i in ids]
    require(a['seeds'] == b['seeds'], '成對種子或排序不符')
    damage = [y-x for x, y in zip(a['original_primary_damage'], b['original_primary_damage'], strict=True)]
    rounds = [y-x for x, y in zip(a['end_UI_rounds'], b['end_UI_rounds'], strict=True)]
    half = 1.96 * statistics.stdev(damage) / math.sqrt(len(damage))
    average = statistics.mean(damage)
    row = {'target_id': target, 'record_ids': ids, 'origin': locator, 'paired_seeds': a['seeds'],
           'differences': damage, 'UI_differences': rounds, 'mean_difference': average,
           'mean_UI_difference': statistics.mean(rounds), 'normal_1_96_SE_half_width': half,
           'unadjusted_interval': [average-half, average+half], 'wins': sum(x > 0 for x in damage),
           'ties': damage.count(0), 'losses': sum(x < 0 for x in damage)}
    builder.additions['paired_comparisons'][prefix + f'{candidate}_minus_{control}'] = row
    return row


def record(builder, target, study, phase, group, locator, seeds, damage, rounds, cost, reported_mean):
    return builder.record(target, study, phase, group, locator, list(zip(seeds, damage, rounds, strict=True)),
                          seeds, cost, reported={'mean': reported_mean})


def read_tuesday(out):
    target, study = '1011', 'dual_haoqi'
    old, new = out.docs['tuesday_old'], out.docs['tuesday_new']
    require(old['seeds']==list(range(3000,3008)), '週二晚既有八帶種子不符')
    for group, name in [('O','owned'), ('Y','yuji'), ('T','taishici'), ('D','both')]:
        arm = new['groups'][group]
        base = f'/groups/{group}'
        out.config(study, group, origin('tuesday_new', base+'/complete_lineup'), arm['genes'], arm['cost'])
        prior = old['summaries'][name]
        require(prior['genes'] == arm['genes'] and prior['loadout'] == arm['complete_lineup'], '週二晚舊新配裝不符')
        record(out,target,study,'prior-eight',group,origin('tuesday_old',f'/summaries/{name}'),old['seeds'],
               prior['per_seed_damage'],prior['per_seed_UI'],prior['cost'],prior['mean'])
        require(arm['seed_order'] == list(range(11600,11632)), '週二晚保留帶不符')
        record(out,target,study,'validation',group,origin('tuesday_new',base),arm['seed_order'],
               arm['primary_per_seed'],arm['UI_per_seed'],arm['cost'],arm['mean'])
    for group,name in [('Y','yuji'),('T','taishici'),('D','both')]:
        loc = origin('tuesday_old',f'/summaries/{name}/paired_delta')
        pair = compare(out,target,study,'prior-eight','O',group,loc)
        require(pair['differences'] == v1.selected(out.docs,loc), '週二既有八帶成對差不符')
    compare(out,target,study,'prior-eight','T','Y',origin('tuesday_old','/summaries'))
    for control, candidate in [('O','D'),('O','Y'),('O','T'),('T','Y'),('Y','D'),('T','D')]:
        contrast = f'{candidate}−{control}'
        sign = 1
        if contrast not in new['paired_contrasts']:
            contrast, sign = f'{control}−{candidate}', -1
        loc = origin('tuesday_new', f'/paired_contrasts/{contrast}')
        item = compare(out,target,study,'validation',control,candidate,loc)
        require(item['differences'] == [sign*x for x in v1.selected(out.docs,loc)['per_seed']], '週二成對差不符')
    for group, cp in new['selected_full_replays'].items():
        key = f'1011.{study}.validation.{group}'
        require(cp['route']=={'O':'normal-owned','D':'hypothesis-loadout'}[group], '週二重播通路不符')
        curve = new['groups'][group]['curves'][new['groups'][group]['seed_order'].index(cp['seed'])]
        out.replay(key,cp['seed'],cp['primary_known'],len(cp['primary_curve'])-1,
                   origin('tuesday_new',f'/selected_full_replays/{group}'),cp['route'],'雙豪氣中位同帶',
                   equal=cp['full_CP_gzip_and_plain_equal'],curve_equal=curve == cp['primary_curve'],raw_hash=cp['decompressed_sha256'])


def read_wednesday(out):
    target,study = '1012','yuji_second'
    prereg = out.docs['wed_support_prereg']
    for source, block, phase, start, n in [('wed_support_screen','screen','screening',10400,16),
                                           ('wed_support_validation','validation','validation',10500,32)]:
        stage = out.docs[source][block]
        require(stage['seeds'] == list(range(start,start+n)), '週三晚種子與階段不符')
        for group, name in [('A', stage['baseline']), ('B', stage['candidate'])]:
            arm = stage['results'][name]
            cost = prereg['target_preflights'][target]['costs'][name]
            out.config(study,group,origin('wed_support_prereg',f'/target_preflights/{target}/details/{name}'),arm['genes'],cost)
            rows = arm['per_seed']
            record(out,target,study,phase,group,origin(source,f'/{block}/results/{name}'),[r['seed'] for r in rows],
                   [r['D'] for r in rows],[r['ui'] for r in rows],cost,arm['damage']['mean'])
            require([r['seed'] for r in rows] == stage['seeds'], '週三逐帶列不符')
        arm = stage['results'][stage['candidate']]
        pair = compare(out,target,study,phase,'A','B',origin(source,f"/{block}/results/{stage['candidate']}/per_seed"))
        require(pair['differences'] == [r['diff'] for r in arm['per_seed']] and
                pair['UI_differences'] == [r['ui_diff'] for r in arm['per_seed']], '週三差值不符')
    doc = out.docs['wed_support_CP']
    for seed, selected in doc['representatives'].items():
        for group, cp in selected['cases'].items():
            require(int(seed) == cp['holdout_seed'], '週三重播種子不符')
            out.replay(f'1012.{study}.validation.{group}',int(seed),cp['primary_D'],cp['end_ui'],
                       origin('wed_support_CP',f'/representatives/{seed}/cases/{group}'),'normal-owned',','.join(selected['roles']),
                       equal=cp['whole_observed_CP'],curve_equal=cp['matches_holdout_fast_full_curve_steps_and_terminal'],
                       raw_hash=cp['main_cp_unpacked_sha256'])


def level_config(out, study, group, team):
    """The level receipt gives exact effective fields and team cost, but no per-card costs."""
    base = out.base['configurations']['zhangliao_A']
    cards = []
    for old, spec in zip(base['configuration']['cards'],team['lineup'],strict=True):
        effective = spec['effective']
        require(v1.GENE.fullmatch(spec['gene'])[1] == old['alias'] and old['card_id'] == effective['id'], '張遼卡實例不符')
        cards.append({**old, 'gene':spec['gene'], 'slot':spec['slot'],
                      **{k:effective[k] for k in ('stars','level','inscription','rune')}})
    config = v1.canonical_configuration(cards,'hyp_cards',out.base['observed_cards'])
    require(config['cost'] == team['cost'], '張遼七卡統率不符')
    for card in config['cards']:
        card['cost'] = None
    config['cost'] = team['cost']
    out.additions['configurations'][f'{study}_{group}'] = {
        'family':study, 'source_group':group,'origin':origin('level_result',f'/teams/{group}/lineup'),
        'name_origin':base['origin'],'configuration':config,'cost_scope':'原升級收據僅確認整隊統率，逐卡成本留空。'}


def read_levels(out):
    target,study = '1101','level70'
    doc = out.docs['level_result']
    for group,team in doc['teams'].items():
        level_config(out,study,group,team)
    for block,phase,start,n in [('screen','screening',10600,16),('heldout','validation',10700,32)]:
        stage = doc[block]
        require(stage['seeds'] == list(range(start,start+n)), '升級種子與階段不符')
        for group,arm in stage['groups'].items():
            rows = arm['per_seed']
            require(arm['genes'] == doc['teams'][group]['genes'] and [r['seed'] for r in rows] == stage['seeds'], '升級配置或種子不符')
            record(out,target,study,phase,group,origin('level_result',f'/{block}/groups/{group}'),stage['seeds'],
                   [r['primary_known'] for r in rows],[r['UI_round'] for r in rows],arm['cost'],arm['damage']['mean'])
        for group,arm in stage['groups'].items():
            if group == 'A':
                continue
            pair = compare(out,target,study,phase,'A',group,origin('level_result',f'/{block}/groups/{group}/paired_vs_A'))
            require(pair['differences'] == arm['paired_vs_A']['per_seed_differences'], '升級成對差不符')
    for i,cp in enumerate(doc['full_selected_pair']['cases']):
        group = cp['group']
        out.replay(f'1101.{study}.validation.{group}',cp['seed'],cp['primary_known_HP_subtractions'],cp['terminal_UI'],
                   origin('level_result',f'/full_selected_pair/cases/{i}'),'normal-owned' if group=='A' else 'hypothesis-loadout','雙升中位同帶',
                   equal=cp['compressed_and_expanded_main_CP_equal'],curve_equal=cp['fast_full_curve_equal'],raw_hash=cp['expanded_sha256'])


def read_friday(out):
    target,study = '1004','huatuo'
    doc = out.docs['friday_heal']
    seeds = doc['sample_accounting']['heldout_seeds']
    require(seeds == list(range(7900,7932)), '華佗保留帶不符')
    for group,name in [('A','A_full_owned_control'),('B','B_active_healing')]:
        arm = doc['lineups'][group]
        out.config(study,group,origin('friday_heal',f'/lineup_details/{name}'),doc['candidate_spec'][name],arm['cost'])
        record(out,target,study,'validation',group,origin('friday_heal',f'/lineups/{group}'),seeds,
               arm['per_seed_primary_known'],arm['per_seed_UI_round'],arm['cost'],arm['mean'])
    pair = compare(out,target,study,'validation','A','B',origin('friday_heal','/paired_B_minus_A'))
    require(pair['differences'] == doc['paired_B_minus_A']['per_seed_differences'], '華佗成對差不符')
    cp = doc['selected_B7904_CP']
    out.replay(f'1004.{study}.validation.B',7904,cp['primary_known'],(cp['terminal']['turn_internal']+1)//2,
               origin('friday_heal','/selected_B7904_CP'),'normal-owned','華佗中位；同帶 A 只有 fast',
               equal=cp['main_CP_decompressed_bytes_equal'],curve_equal=cp['full_fast_curve_and_exec_and_ui_match'],
               raw_hash=cp['decompressed_sha256'])


def planning(config, rarities, names, policy):
    needs = {}
    for card in config['cards']:
        inscription = card['inscription']
        if not inscription:
            continue
        require(inscription in rarities and inscription in names, f'缺少銘文 {inscription} 的階級或名稱')
        tier = rarities[inscription]
        low, six, high = (policy[k] for k in ('up_to_5','tier_6','tier_7_8'))
        available = True
        if tier <= low['maximum_rarity']:
            unit_cost, alternative = low['default_acquisition_cost'], low['consider_lower_tier']
        elif tier == six['rarity']:
            unit_cost, alternative = six['default_acquisition_cost'], six['consider_lower_tier']
            available = inscription not in six['unavailable_skill_ids'] and names[inscription] not in six['unavailable_names']
        else:
            require(tier in high['rarities'], '未知銘文階級')
            available, unit_cost, alternative = high['obtainable'], None, False
        need = needs.setdefault(inscription, {'skill_id':inscription,'name':names[inscription],'tier':tier,
            'obtainable_in_planning_scope':available,'default_unit_acquisition_cost':unit_cost,
            'consider_lower_tier':alternative,'wearers':[]})
        need['wearers'].append({'slot':card['slot'],'alias':card['alias'],'name':card['name']})
    return [{**need,'required_count':len(need['wearers'])} for need in needs.values()]


def xml_lookup(root, ref, xpath, id_field, value_field):
    data = v1.public_path(root,ref['file']).read_bytes()
    require(v2.file_ref(ref['file'],data) == ref, '銘文 XML 來源漂移')
    return {int(x.attrib[id_field]):x.attrib[value_field] for x in ElementTree.fromstring(data).findall(xpath)}


def load_index(path=None, root=ROOT):
    root = Path(root)
    try:
        manifest = json.loads((Path(path) if path else root/DEFAULT_INDEX).read_bytes())
        require(manifest['id'] == 'boss-research-index-20261103-v3' and manifest['schema_version'] == 3, 'v3 版本不符')
        base_ref = manifest['v2_index']
        require(base_ref['file'] == v2.DEFAULT_INDEX and v2.file_ref(v2.DEFAULT_INDEX,(root/v2.DEFAULT_INDEX).read_bytes()) == base_ref,'v2 索引來源漂移')
        base = v2.load_index(root=root)
        refs = manifest['sources']
        require(not refs.keys() & base['sources'].keys(),'來源名稱與 v2 衝突')
        docs = v1.read_sources({'sources':{**refs,**{k:base['sources'][k] for k in ('roster','friday_result')}}},root)
        require(docs['policy']['source'] == refs['user_policy_source'],'使用者銘文規則來源漂移')
        require(docs['tuesday_new']['prereg'] == refs['tuesday_plan'] and
                docs['wed_support_validation']['screen'] == refs['wed_support_screen'] and
                docs['wed_support_CP']['holdout'] == refs['wed_support_validation'] and
                docs['level_result']['registration'] == refs['level_plan'], '試驗來源跨版')
        out = v2.ReceiptRows(base,docs)
        for reader in (read_tuesday,read_wednesday,read_levels,read_friday):
            reader(out)
        new = out.additions
        for k in ('records','configurations','selected_replays','paired_comparisons'):
            require(not new[k].keys() & base[k].keys(), '研究識別碼重複')
            base[k].update(new[k])
        for alias,card in new['observed_cards'].items():
            require(base['observed_cards'].get(alias,card) == card,'持有卡跨版漂移')
            base['observed_cards'][alias] = card
        base['v3_record_ids'] = list(new['records'])
        base['v3_pair_ids'] = list(new['paired_comparisons'])
        base['v3_studies'] = manifest['studies']
        require(set(manifest['studies']) == {r['target_id'] for r in new['records'].values()}, '研究目標清單不符')
        for target, study in manifest['studies'].items():
            previous = base['targets'][target]
            relevant = [r for r in new['records'].values() if r['target_id']==target]
            require(relevant and all(r['study']==study['study'] for r in relevant),'研究與目標不符')
            family = study['study']
            expected_stages = {phase:origin(*node) for phase,node in STUDY_STAGES[family].items()}
            require(study['phase_sources']==expected_stages,'階段來源未綁定本目標及研究')
            for loc in study['phase_sources'].values():
                v1.selected(docs,loc)
            accepted_group = ACCEPTED_GROUPS[family]
            expected_config = None
            if accepted_group is not None:
                accepted_record = new['records'][f'{target}.{family}.validation.{accepted_group}']
                expected_config = accepted_record['configuration_id']
            require(study['accepted_configuration']==expected_config,'接受配置未綁定本目標的保留帶決定')
            base['targets'][target] = {'target_id':target,'label':previous['label'],'status':study['status'],'note':study['note'],
                'context':study['phase_sources']['validation'],'current_round_accepted_configuration':study['accepted_configuration'],
                'current_round_result':'indexed_bounded_offline_results','previous_catalog_target':previous}
        metadata = manifest['equipment_XML']
        rare = xml_lookup(root,metadata['inscriptions'],'.//Inscription','id','rare')
        names = xml_lookup(root,metadata['skills'],'.//Skill[@Name]','ID','Name')
        rarities = {k:int(v) for k,v in rare.items()}
        for row in base['configurations'].values():
            row['inscription_requirements'] = planning(row['configuration'],rarities,names,docs['policy']['tiers'])
        base['sources'].update(refs)
        base['catalog_versions'].update({'v3_increment_sources':refs,'v3_equipment_XML':metadata,'v2_index':base_ref})
        return base
    except v1.ResearchError:
        raise
    except (OSError,ValueError,KeyError,TypeError,IndexError,AttributeError,StopIteration,ElementTree.ParseError) as error:
        raise v1.ResearchError(f'無法核對 v3 來源：{error}') from error


def target_query(index, target):
    result = v2.target_query(index,target)
    result['latest_study'] = index['v3_studies'].get(target)
    result['paired_comparisons_v3'] = {k:v for k,v in result['paired_comparisons_v2'].items() if k in index['v3_pair_ids']}
    for key in result['paired_comparisons_v3']:
        del result['paired_comparisons_v2'][key]
    return result


def card_query(index, selector):
    result = v2.card_query(index,selector)
    ids = {use['record_id'] for use in result['uses'] if use['record_id'] in index['v3_record_ids']}
    comparisons = {k:index['paired_comparisons'][k] for k in index['v3_pair_ids'] if ids.intersection(index['paired_comparisons'][k]['record_ids'])}
    ids.update(i for pair in comparisons.values() for i in pair['record_ids'])
    result['latest_records'] = {i:index['records'][i] for i in sorted(ids)}
    configs = {index['records'][i]['configuration_id'] for i in ids}
    result['latest_configurations'] = {k:index['configurations'][k] for k in sorted(configs)}
    result['paired_comparisons_v3'] = comparisons
    result['latest_studies'] = {k:v for k,v in index['v3_studies'].items() if any(index['records'][i]['target_id']==k for i in ids)}
    return result


def seed_query(index, target, seed):
    require(target in index['targets'], '未知目標')
    cases, pairs = {}, {}
    for key in index['v3_record_ids']:
        r = index['records'][key]
        s = r['sample']
        if r['target_id'] != target or seed not in s['seeds']:
            continue
        i = s['seeds'].index(seed)
        cases[key] = {'configuration':index['configurations'][r['configuration_id']],'origin':r['origin'],
            'original_primary_damage':s['original_primary_damage'][i],'end_UI_round':s['end_UI_rounds'][i],
            'direct_full_CP':[rep for rep in index['selected_replays'].values()
                              if rep['record_id']==key and rep['observation']['seed']==seed]}
    require(cases, f'該目標無此 v3 階段 seed：{seed}')
    for key in index['v3_pair_ids']:
        p = index['paired_comparisons'][key]
        if p['record_ids'][0] in cases:
            i = p['paired_seeds'].index(seed)
            pairs[key] = {'records':p['record_ids'],'damage_delta':p['differences'][i],'UI_delta':p['UI_differences'][i],'origin':p['origin']}
    return {'target':target,'seed':seed,'cases':cases,'pairs':pairs,'sources':index['sources'],'catalog_versions':index['catalog_versions']}


def render(result, command):
    if command == 'seed':
        lines = [f"{result['target']}｜seed {result['seed']}"]
        for key, case in result['cases'].items():
            lines.append(f"{key}｜原王 {case['original_primary_damage']:,}，UI{case['end_UI_round']}，同帶完整 CP {len(case['direct_full_CP'])}")
        lines.extend(f"{key}｜王傷差 {r['damage_delta']:+,}，回合差 {r['UI_delta']:+}" for key,r in result['pairs'].items())
        return '\n'.join(lines)
    lines = [v2.render(result,command)]
    for key,p in result.get('paired_comparisons_v3',{}).items():
        loc = p['origin']
        lines.append(f"{key}｜成對王傷 {p['mean_difference']:+,.1f} ±{p['normal_1_96_SE_half_width']:,.1f}，"
                     f"回合差 {p['mean_UI_difference']:+.2f}，{p['wins']}/{len(p['paired_seeds'])} 較高｜"
                     f"{result['sources'][loc['source']]['file']}#{loc['pointer']}")
    for key,config in result.get('configurations',result.get('latest_configurations',{})).items():
        if command=='card':
            order='、'.join(f"{c['name']}({c['gene']}) {c['stars']}★{c['level']}級/銘文{c['inscription']}" for c in config['configuration']['cards'])
            lines.append(f"{key}｜{order}")
        parts = []
        for need in config['inscription_requirements']:
            wearers = '、'.join(w['name'] for w in need['wearers'])
            if need['default_unit_acquisition_cost']==0:
                rule='成本0'
            elif not need['obtainable_in_planning_scope']:
                rule='不可取得，可考慮下位' if need['consider_lower_tier'] else '不可取得'
            else:
                rule='可考慮下位'
            parts.append(f"{need['name']}({need['skill_id']})×{need['required_count']}（{wearers}，{need['tier']}階、{rule}）")
        lines.append(f"{key} 銘文｜"+'；'.join(parts))
    return '\n'.join(lines)


def main(argv=None):
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='魔王研究 v1/v2 與四批新 32 帶')
    parser.add_argument('--json',action='store_true')
    parser.add_argument('--index',type=Path,help='指定 v3 公開來源清單')
    sub = parser.add_subparsers(dest='command',required=True)
    sub.add_parser('list')
    sub.add_parser('target').add_argument('target')
    sub.add_parser('card').add_argument('selector')
    step = sub.add_parser('seed')
    step.add_argument('target')
    step.add_argument('seed',type=int)
    args = parser.parse_args(argv)
    try:
        index = load_index(args.index)
        if args.command == 'target':
            result = target_query(index,args.target)
        elif args.command == 'card':
            result = card_query(index,args.selector)
        elif args.command == 'seed':
            result = seed_query(index,args.target,args.seed)
        else:
            result = {'targets':list(index['targets'].values()),'sources':index['sources'],'catalog_versions':index['catalog_versions']}
        print(json.dumps(result,ensure_ascii=False,indent=2) if args.json else render(result,args.command))
        return 0
    except v1.ResearchError as error:
        print(f'研究查詢拒絕：{error}',file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
