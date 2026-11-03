"""將六份已保存的週六原件與獨立 2401 計算逐次對讀。僅讀檔，無原生依賴。"""
import argparse
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

from songchao_devour import compute

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'evidence/prototype96-selected-source-20261103.json'
REPLAYS = 'evidence/saturday-city-diagnostic-result-20261103.json'
PUBLIC = 'evidence/songchao-devour-reconstruction-20261103.json'


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(name):
    raw = (ROOT / name).read_bytes()
    return {'file':name, 'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()}


def read_case(case):
    pins = [item for item in case['source'] if item['file'].endswith('.raw.json.gz')]
    require([Path(x['file']).name for x in pins] == ['main.raw.json.gz','CP.raw.json.gz'], '原件配對不符')
    require(all(pin(item['file']) == item for item in pins), '原件 SHA 不符')
    main, cold = [(ROOT / item['file']).read_bytes() for item in pins]
    require(main == cold, 'main 與 CP 原件不符')
    plain = gzip.decompress(main)
    require(hashlib.sha256(plain).hexdigest() == case['unpacked_sha256'], '解壓原件 SHA 不符')
    return json.loads(plain), pins


def scene_before(view, skill):
    state = view['state']
    identities = state['players']['down']['zones']['field']
    return {'field':[{k:state['cards'][identity][k] for k in ('position','card_id','state','hp','attack')}
                     for identity in identities],
            'owner_position':skill['owner']['position'], 'cooldown_counter':skill['counter']}


def read_invocations(case):
    raw, pins = read_case(case)
    events, views = raw['readonly_observer']['events'], raw['full_views']
    entries_by_step = {}
    for event in events:
        entries_by_step.setdefault(event['step'], []).append(event)
    returns = {event['entry_id']:event for event in events if event['kind'] in ('api_return','skill_return')}
    successes, records = Counter(), []
    for entry in events:
        if entry['kind'] != 'skill_entry' or entry['skill']['skill_id'] != 2401:
            continue
        skill, step, start = entry['skill'], entry['step'], entry['id']
        owner = skill['owner']
        group = entries_by_step[step]
        require(step > 0 and owner['card_id'] == 70 and owner['owner_side'] == 'down', '僅支援己方宋朝原技能')
        require(group[0]['id'] == start and views[step-1]['microstep'] == step-1, '入口前另有事件或缺前一步場面')
        scene = scene_before(views[step-1], skill)
        ret = returns[start]
        direct = {}
        for event in group:
            if (start < event['id'] < ret['id'] and event['kind'] == 'api_entry'
                    and event.get('caller_resolution',{}).get('skill_id') == 2401):
                require(event['api'] not in direct, '一個執行中出現多個相同 API，需另行配對')
                direct[event['api']] = event

        # This first computation sees only the field and counter at entry.
        predicted = compute(scene)
        gate = direct.get('checkCanBeMagic')
        require(predicted['reaches_common_condition_check'] == bool(gate), f'共用條件時點與觀測准入分歧：{start}')
        evidence = {'event_id':start, 'microstep':step, 'UI':entry['UI_round'], 'input':scene,
                    'observed_gate_called':bool(gate), 'observed_cooldown_after':ret['skill_after']['counter']}
        if gate is None:
            require('hpMaxChange' not in direct and 'attackChange' not in direct, '無gate卻有增益')
            require(evidence['observed_cooldown_after'] == scene['cooldown_counter'], '未到條件時冷卻已變')
            records.append(evidence)
            continue

        target = gate['target_before']
        identity = [target[k] for k in ('position','card_id','hp','attack_total')]
        chosen = next(c for c in scene['field'] if c['position'] == predicted['selected_position'])
        require([chosen[k] for k in ('position','card_id','hp','attack')] == identity, f'選定目標與 HP、AT 不符：{start}')
        evidence.update(gate_entry_id=gate['id'], observed_target=identity,
                        observed_target_instance=target['instance'])
        resolution = {'condition_passed':True, 'magic_allowed':returns[gate['id']]['native_return_bool']}
        if resolution['magic_allowed']:
            # The six fixed recordings have the normal execute -> receiveDamage branch in every admitted case.
            # A future case that bypasses receiveDamage has no post-state oracle in this extractor.
            require('receiveDamage' in direct, '本原件未留下處決後狀態，不能由有無增益倒推')
            hit = direct['receiveDamage']
            require(hit['target_before']['instance'] == target['instance'] and
                    hit['target_before']['hp'] == target['hp'] and
                    hit['target_before']['attack_total'] == target['attack_total'], '處決前受者屬性已變')
            state = returns[hit['id']]['target_after']['state']
            resolution['target_state_after_execution'] = state
            if state in (3,4):
                resolution.update(prior_successes=successes[skill['instance']],
                                  owner_hp_base=owner['hp_base'], owner_attack_base=owner['attack_base'])
                successes[skill['instance']] += 1
        scene['resolution'] = resolution
        arithmetic = compute(scene)
        gains = [direct.get(api,{}).get('request_signed32') for api in ('hpMaxChange','attackChange')]
        require(gains == [arithmetic.get('hp_max_request'),arithmetic.get('attack_request')], f'成長請求不符：{start}')
        require(arithmetic['cooldown_after_condition'] == evidence['observed_cooldown_after'], '冷卻歸零不符')
        evidence['observed_growth_requests'] = gains
        records.append(evidence)
    return {'native_main_CP_pins':pins, 'count':len(records),
            'gate_calls_with_observed_target':sum(r['observed_gate_called'] for r in records),
            'successful_executions':sum(successes.values()), 'records':records}


def build():
    data = json.loads((ROOT/REPLAYS).read_bytes())
    cases = {f'{label}-{arm}':read_invocations(pair[arm]) for label,pair in data['cases'].items() for arm in ('A','B')}
    require(len(cases)==6, '需要三組對照的六場')
    return {'kind':'songchao_2401_conditional_reconstruction','date':'2026-11-03',
            'platform':'Google國際Android 0.43.3／102，2026-10-31配置',
            'scope':['前一步同側場面與原技能入口冷卻是輸入；選取、冷卻門檻是預測。只有走到magic gate才有可觀測目標。',
                     '共用條件／魔法准入與處決後狀態由原件提供；成功次序依同技能實例的3/4後狀態累加。',
                     '每次 HPMax、AT 增益為原順序 binary32 計算，原始整數極值與所有技能族分支不計接受。'],
            'pins':[pin(SOURCE),pin(REPLAYS),pin('tools/songchao_devour.py'),pin('tools/check_songchao_recordings.py')],
            'cases':cases, 'new_native_runs':0, 'new_independent_seed_samples':0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='建立公開收據；若原檔已存在則核對，不覆寫')
    args = parser.parse_args()
    result = build()
    encoded = (json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
    require(len(encoded) < 256*1024, '公開 evidence 超過大小限制')
    path = ROOT/PUBLIC
    if args.write and not path.exists():
        with path.open('xb') as stream:
            stream.write(encoded)
    if path.exists():
        require(path.read_bytes() == encoded, '研究收據與六份原件重建不符')
    print({k:(v['count'],v['gate_calls_with_observed_target'],v['successful_executions']) for k,v in result['cases'].items()})


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
