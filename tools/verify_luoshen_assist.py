"""讀取既存 raw 核對洛神，或只用公開收據的場面重新推算。"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree

from luoshen_assist import ROOT, project_cast, s32

RECORDINGS = {
    '1014-M-8609':'1014-copy-at-m8609-CP-20261103-run001',
    '1005-H3-7411':'1005-H3-owned-CP-20261103-run002',
    '1015-H1-7407':'1015-H1-low-CP-20261103-run002',
    '1015-H1-7413':'1015-H1-high-CP-20261103-run002',
    '1101-A-10705':'1101-level-A-seed10705-CP-20261103-run001',
    '1101-ZL-10705':'1101-level-ZL-seed10705-CP-20261103-run001',
}
REPORT = ROOT/'evidence/luoshen97-replay-20261103.json'
CARD_COLUMNS = ['id','position','state','attack_stored','attack_one_turn']
CAST_COUNTS = {'1014-M-8609':13,'1005-H3-7411':8,'1015-H1-7407':2,'1015-H1-7413':40,
               '1101-A-10705':50,'1101-ZL-10705':50}
RECEIPTS = {'friday':'evidence/friday-wangyue-diagnostic-result-20261103.json',
            'saturday':'evidence/saturday-primary-damage-result-20261103.json',
            'zhangliao':'evidence/guild-boss1101-level-result-20261103.json',
            'source':'evidence/luoshen97-selected-source-20261103.json'}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def file_ref(path):
    raw = path.read_bytes()
    return {'file':path.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}


def make_snapshot(case, row):
    def expand(cards):
        return [None if c is None else dict(zip(CARD_COLUMNS,c,strict=True)) for c in cards]
    return {'skill_id':1108,'owner':row['caster'],'allies':expand(row['allies']),'enemies':expand(row['enemies']),
            'tape':case['tape'],'cursor':row['cursor_before']}


def field_snapshot(side, view, observed):
    stored = view['players'][side]['zones']['field']
    by_slot = {z['slot']:name for name,zones in observed['zone_presence'].items()
               for z in zones if z['zone']=='field' and z['side']==side}
    panels = {c['instance']:c for c in observed['cards']}
    result = []
    for slot, alias in enumerate(stored):
        if alias is None:
            check(slot not in by_slot,'空槽的完整視圖與 observer 不一致')
            result.append(None)
            continue
        name = by_slot[slot]
        card, full = panels[name],view['cards'][alias]
        check((card['position'],card['state'],card['card_id'],card['hp']) ==
              (full['position'],full['state'],full['card_id'],full['hp']),'完整視圖與 observer 卡牌不符')
        check(s32(card['attack_stored']+card['attack_one_turn']) == full['attack'] == card['attack_total'],'讀回攻擊力不符')
        result.append([name,card['position'],card['state'],card['attack_stored'],card['attack_one_turn']])
    return result


def check_cast(case, row):
    projection = project_cast(make_snapshot(case,row))
    check(row['projection'] == projection,f"施放 {row['skill_entry']} 的投影發生變動")
    receives = row['direct_observations']
    if projection['route']=='direct_divine':
        check(len(receives)==1,'直接神聖請求筆數不符')
        receive = receives[0]
        check((receive['instance'],receive['request'],receive['source_pointer']) ==
              (projection['target'],projection['request'],'0x0'),'直接受擊者、請求或 null 來源不符')
        check(all(write[3] in ('card_damage_subtract','card_damage_correction') for write in receive['HP_subtractions_and_corrections']),
              '該批直接施放存在未分流的 HP 寫入')
        stores = receive['HP_subtractions_and_corrections']
        check(len(receive['BASE_entries'])==len(stores)==1 and
              (stores[0][1],stores[0][2])==(receive['HP_before_divine'],receive['HP_after_divine']),
              '所選直接請求的同目標 HP 寫入未銜接接收前後場面')
    else:
        check(not receives,'推測無直接請求，但原事件有 Divine')
    check(row['cursor_after_whole_step']==projection['cursor_after'],'所選原件的 RNG 終值與本體消耗不符')
    return projection


def inspect_case(folder):
    directory = ROOT/'outputs'/folder/'native'
    main_file, cp_file = directory/'main.raw.json.gz',directory/'CP.raw.json.gz'
    compressed = main_file.read_bytes()
    check(compressed == cp_file.read_bytes(),'main 與 cold CP 不同')
    raw = json.loads(gzip.decompress(compressed))
    views, observer = raw['full_views'],raw['readonly_observer']
    check(raw['original_battle_end'] and len(views)==raw['exec_calls']+1,'終局與視圖不符')
    events = observer['events']
    by_step = {c['step']:c for c in observer['curve']}
    skills_end = {e['entry_id']:e for e in events if e['kind']=='skill_return'}
    apis_end = {e['entry_id']:e for e in events if e['kind']=='api_return'}
    primary = observer['by_pointer'][hex(observer['primary_pointer'])]
    case = {'sources':[file_ref(p) for p in (main_file,cp_file)],'original_primary_instance':primary,
            'tape':views[0]['state']['random']['tape'],'casts':[]}
    for ev in events:
        if not (ev['kind']=='skill_entry' and ev['method']=='ActiveSkillAssistAttack::exec(BattleLogic*)'
                and ev['skill']['skill_id']==1108 and ev['skill']['owner']['owner_side']=='down'):
            continue
        step, entry = ev['step'],ev['id']
        check(not any(e['step']==step and e['id']<entry for e in events),'施放前已有同一步未建模事件')
        before, after = views[step-1]['state'],views[step]['state']
        check(before['random']['tape']==after['random']['tape']==case['tape'],'隨機帶內容改變')
        window = [e for e in events if entry<e['id']<skills_end[entry]['id']]
        owner = ev['skill']['owner']
        row = {'skill_entry':entry,'skill_return':skills_end[entry]['id'],'UI':ev['UI_round'],'step':step,'caster':owner['instance'],
               'allies':field_snapshot('down',before,by_step[step-1]),'enemies':field_snapshot('up',before,by_step[step-1]),
               'cursor_before':before['random']['position'],'cursor_after_whole_step':after['random']['position'],
               'direct_observations':[]}
        check(any(c is not None and c[0]==owner['instance'] and c[1:]==[owner['position'],owner['state'],owner['attack_stored'],owner['attack_one_turn']]
                  for c in row['allies']), '施者入口與事前面板不同')
        row['projection'] = project_cast(make_snapshot(case,row))
        for hit in window:
            if not (hit['kind']=='api_entry' and hit['api']=='receiveDivineDamage' and hit['caller_resolution'].get('skill_id')==1108):
                continue
            check(hit['parent_skill_stack'][-1]['owner']['instance']==owner['instance'],'錯誤施者')
            target = hit['target_before']['instance']
            bases = [e for e in window if e['kind']=='api_entry' and e['api']=='receiveDamage' and e['target_before']['instance']==target
                     and e['parent_API_stack'] and e['parent_API_stack'][-1]['entry_id']==hit['id']]
            ids = {b['id'] for b in bases}
            stores = [[s['id'],s['hp_before'],s['hp_after'],s['source_store_kind']] for s in window
                      if s['kind']=='hp_store' and s['target_instance']==target and s['base_api_entry_id'] in ids]
            row['direct_observations'].append({'entry':hit['id'],'instance':target,'card_id':hit['target_before']['card_id'],
                    'request':hit['request_signed32'],'source_pointer':hit['source_argument_X2_raw'],'BASE_entries':sorted(ids),
                    'BASE_positive_returns':sum(max(0,apis_end[i]['native_return_signed32']) for i in ids),
                    'HP_subtractions_and_corrections':stores,
                    'HP_before_divine':hit['target_before']['hp'],'HP_after_divine':apis_end[hit['id']]['target_after']['hp']})
        check_cast(case,row)
        case['casts'].append(row)
    check(case['casts'],'未找到 1108 施放')
    return case


def summary(case):
    rows = case['casts']
    routes = Counter(r['projection']['route'] for r in rows)
    returns = sum(h['BASE_positive_returns'] for r in rows for h in r['direct_observations'] if h['instance']==case['original_primary_instance'])
    primary_n = sum(h['instance']==case['original_primary_instance'] for r in rows for h in r['direct_observations'])
    return {'casts':len(rows),'routes':dict(routes),'original_primary_direct_hits':primary_n,'original_primary_positive_BASE':returns,
            'whole_step_cursor_equals_body_projection':sum(r['projection']['cursor_after']==r['cursor_after_whole_step'] for r in rows)}


def prior_original_totals(receipts):
    result = {}
    friday = receipts['friday']['cases']['M']
    result['1014-M-8609'] = (friday['direct_skill_subtotals']['1108'],friday['pins'])
    for row in receipts['saturday']['cases']:
        key = next(k for k in RECORDINGS if k.endswith('-'+str(row['seed'])))
        result[key] = (row['category_totals']['P97_1108'],row['source_pins'])
    for row in receipts['zhangliao']['full_selected_pair']['cases']:
        result[f"1101-{row['group']}-10705"] = (row['luoshen_1108_primary']['subtotal'],row['source_files'].values())
    return result


def check_sources(source):
    for ref in (source['skill']['source'],source['exec_0x9f64dc']['source'],
                source['existing_random_selection'],source['existing_p64_scope']):
        check(file_ref(ROOT/ref['file'])==ref,'所選配置或函數公開檔案漂移')
    xml = ElementTree.parse(ROOT/source['skill']['source']['file'])
    row = xml.find('.//Skill[@ID="1108"]')
    check(row is not None and row.attrib==source['skill']['row']['attributes'] and
          [{c.tag:c.attrib} for c in row]==source['skill']['row']['children'],'1108 完整 XML 列不符')
    check([int(c.get('Value')) for c in row if c.tag.startswith('param')]==[100,0,175,1] and
          row.get('Prototype')=='97' and row.get('Condition')=='' and row.get('Summon')=='','施放條件超出模型')
    body = json.loads((ROOT/source['exec_0x9f64dc']['source']['file']).read_bytes())
    fn = next(f for f in body['functions'] if f['va']=='0x9f64dc')
    check(body['library']==source['library'] and hashlib.sha256(bytes.fromhex(fn['bytes_hex'])).hexdigest()==
          fn['sha256']==source['exec_0x9f64dc']['function_sha256'],'原函數或原庫來源不符')
    for helper in source['helpers'].values():
        saved = helper['disassembly'].encode()
        check(len(saved)==helper['saved_source']['bytes'] and hashlib.sha256(saved).hexdigest()==helper['saved_source']['sha256'],
              '完整選卡 helper 文字不符')


def check_packet(packet):
    check(packet['card_columns']==CARD_COLUMNS and set(packet['cases'])==set(RECORDINGS),'來源樣本不完整')
    refs = {k:file_ref(ROOT/v) for k,v in RECEIPTS.items()}
    check(refs==packet['published_sources'],'公開來源版本不符')
    receipts = {k:json.loads((ROOT/p).read_bytes()) for k,p in RECEIPTS.items()}
    check_sources(receipts['source'])
    totals = prior_original_totals(receipts)
    for name,case in packet['cases'].items():
        entries = [r['skill_entry'] for r in case['casts']]
        check(len(entries)==CAST_COUNTS[name] and entries==sorted(set(entries)), '施放遺漏、重複或順序錯誤')
        amount,pins = totals[name]
        check(all(p in pins for p in case['sources']),'重播原件與此前收據不符')
        for row in case['casts']:
            check_cast(case,row)
        check(summary(case)==case['summary'],'施放摘要不符')
        check(case['summary']['original_primary_positive_BASE']==amount,'原王實收與獨立來源不符')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-raw',action='store_true',help='由本機保存的原件重建資料，核對現有公開收據')
    args = parser.parse_args(argv)
    if args.from_raw:
        cases = {name:inspect_case(folder) for name,folder in RECORDINGS.items()}
        for case in cases.values():
            case['summary'] = summary(case)
        packet = {'kind':'skill1108_selected_raw_readback','date':'2026-11-03','new_native_runs':0,'platform':'Google international Android 0.43.3/102; runtime-cache 2026-10-31',
                  'published_sources':{k:file_ref(ROOT/p) for k,p in RECEIPTS.items()},
                  'card_columns':CARD_COLUMNS,'cases':cases,
                  'limits':'Projection requires an admitted exec, valid owner/config, original field order and pre-cast tape. For queue_kind2, absence of direct Divine is observed; queue insert/consumption and resulting wall or primary HP are not traced. Actual direct damage comes from the recorded nested BASE, not the projected request.'}
        check_packet(packet)
        if REPORT.exists():
            check(json.loads(REPORT.read_bytes())==packet,'已存在的公開收據不符')
        else:
            # One full input/observation per line; repeated tape is stored once per case.
            text = json.dumps(packet, ensure_ascii=False, separators=(',',':')).replace('{"skill_entry":','\n{"skill_entry":')
            REPORT.write_bytes((text+'\n').encode())
    else:
        packet = json.loads(REPORT.read_bytes())
        check_packet(packet)
    print(json.dumps({k:v['summary'] for k,v in packet['cases'].items()},ensure_ascii=False,indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
