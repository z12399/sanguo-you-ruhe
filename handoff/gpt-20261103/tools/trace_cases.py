"""Save complete native observer states and compact mechanism events, offline only.

Usage: trace_cases.py SCENARIO OUT SPEC.json [--seed 2000] [--prototype 96]
SPEC is an ordered mapping of names to gene lists. One native worker is reused.
The existing search adapter remains conditional; this is not normal main+CP.
"""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.path.insert(0, 'src')
from sanguo._guild_boss.search import Worker, seal_plan, compose_case
from sanguo._guild_boss.service import library_path


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def compact_card(card):
    if not card:
        return None
    fields = ('instance', 'card_id', 'owner_side', 'position', 'hp', 'max_hp',
              'attack_total', 'NoPassive_value', 'remaining_wait')
    return {key: card.get(key) for key in fields}


def mechanism_summary(state, prototype):
    events = state['events']
    returns = {event.get('entry_id'): event for event in events
               if event['kind'] in ('api_return', 'skill_return')}
    selected = []
    for event in events:
        if event['kind'] != 'skill_entry' or event['skill']['prototype'] != prototype:
            continue
        returned = returns.get(event['id'])
        end_id = returned['id'] if returned else event['id']
        calls = []
        for child in events:
            if not event['id'] < child['id'] < end_id or child['kind'] != 'api_entry':
                continue
            if child['caller_resolution'].get('prototype') != prototype:
                continue
            answer = returns.get(child['id'], {})
            calls.append({'event_id': child['id'], 'api': child['api'],
                          'target': compact_card(child['target_before']),
                          'request': child['request_signed32'],
                          'native_return_bool': answer.get('native_return_bool'),
                          'HP_delta': answer.get('HP_delta'),
                          'after': compact_card(answer.get('target_after'))})
        selected.append({'event_id': event['id'], 'UI_round': event['UI_round'],
                         'method': event['method'], 'skill_id': event['skill']['skill_id'],
                         'owner': compact_card(event['skill']['owner']),
                         'cooldown_counter_before': event['skill']['counter'],
                         'cooldown_counter_after': (returned or {}).get('skill_after', {}).get('counter'),
                         'direct_calls': calls})
    last_by_round = {row['UI_round']: row for row in state['curve']}
    fields = []
    for ui, row in sorted(last_by_round.items()):
        cards = {card['instance']: card for card in row['cards'] if card}
        zones = []
        for name, places in row['zone_presence'].items():
            for place in places:
                if place['zone'] in ('field', 'hand'):
                    zones.append({**place, 'card': compact_card(cards.get(name))})
        fields.append({'UI_round': ui, 'walls': row['walls'], 'zones': zones})
    return {'prototype': prototype, 'event_kinds': dict(Counter(e['kind'] for e in events)),
            'skill_invocations': selected, 'captured_fields': fields,
            'field_snapshot_scope': 'Only available observer curve snapshots; fast worker does not capture every round.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scenario')
    parser.add_argument('out')
    parser.add_argument('spec')
    parser.add_argument('--seed', type=int, default=2000)
    parser.add_argument('--prototype', type=int, default=96)
    args = parser.parse_args()
    spec = json.loads(Path(args.spec).read_text(encoding='utf-8'))
    if not isinstance(spec, dict) or not spec:
        raise ValueError('nonempty_named_lineups_required')
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out / 'spec.json', spec)
    write_json(out / 'provenance.json', {
        'status': 'conditional_offline_mechanism_trace_not_live_not_main_CP',
        'scenario': args.scenario, 'seed': args.seed, 'prototype': args.prototype,
        'script_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'scenario_sha256': sha256(Path(args.scenario).read_bytes()).hexdigest(),
        'source_date': '2026-10-31', 'run_date': '2026-11-03',
        'platform': 'Google Android 0.43.3/102 frozen native core with captured config',
        'workers': 1})
    print('loading native configuration', flush=True)
    plan, auth = seal_plan(args.scenario, out, library_path(None))
    worker = Worker(str(plan), str(auth))
    results = []
    for index, (name, genes) in enumerate(spec.items(), 1):
        request = compose_case(args.scenario, genes, args.seed, 8)
        for card in request['native_replay_json']['playerinfodown']['card']:
            if card['inscription'] and worker.conflict(card['id'], card['stars'], card['inscription']):
                raise ValueError('inscription_conflict:' + name)
        print('running', index, name, flush=True)
        result = worker.run(request)
        state = worker.observer.state
        stem = str(index).zfill(3)
        raw_path = out / (stem + '.observer.json.gz')
        with gzip.open(raw_path, 'xt', encoding='utf-8') as stream:
            json.dump(state, stream, ensure_ascii=False, separators=(',', ':'))
        write_json(out / (stem + '.request.json'), request)
        compact = mechanism_summary(state, args.prototype)
        write_json(out / (stem + '.mechanism.json'), compact)
        row = {'name': name, 'genes': genes, 'seed': args.seed, 'cost': request['cost'],
               **result, 'observer_file': raw_path.name,
               'observer_sha256': sha256(raw_path.read_bytes()).hexdigest(),
               'mechanism_file': stem + '.mechanism.json'}
        results.append(row)
        print(json.dumps(row, ensure_ascii=False), flush=True)
    write_json(out / 'summary.json', results)


if __name__ == '__main__':
    main()
