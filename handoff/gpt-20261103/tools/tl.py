"""Per-round timeline of one battle: python tl.py <scenario> <seed> <genes...>"""
import sys, json, tempfile, collections
from pathlib import Path
sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
import xml.etree.ElementTree as ET
from sanguo._guild_boss import search
from sanguo._guild_boss.search import Worker, seal_plan, compose_case
from sanguo._guild_boss.service import library_path
from sanguo._guild_boss.metrics import measure

C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
CARDS = {int(c.get('ID')): c for c in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
SK = {e.get('ID'): e for e in ET.parse(C + 'CardSkill.xml').getroot().iter() if e.get('ID')}
nm = lambda i: (CARDS[i].get('Name') if i in CARDS else str(i))

def main():
    scenario, seed, genes = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    out = Path('outputs/mech-tl-' + next(tempfile._get_candidate_names()))
    out.mkdir()
    plan, auth = seal_plan(scenario, out, library_path(None))
    w = Worker(str(plan), str(auth))
    req = compose_case(scenario, genes, seed, 8)
    r = w.run(req)
    st = w.observer.state
    print('RESULT', r['primary_known'], 'round', r['ui_round'], 'cost', req['cost'], 'steps', r['steps'])
    print('faction', [(nm(c['id']), CARDS[c['id']].get('shili'), CARDS[c['id']].get('Pre'), c['stars']) for c in req['native_replay_json']['playerinfodown']['card']])
    curve = st['curve']
    print('curve rows', len(curve), 'events', len(st['events']), 'kinds', collections.Counter(e['kind'] for e in st['events']).most_common(12))
    # field by round
    last = {}
    for row in curve:
        last[row['UI_round']] = row
    seen = {}
    for ui in sorted(last):
        row = last[ui]
        byname = {c['instance']: c for c in row['cards'] if c}
        z = collections.defaultdict(list)
        for name, places in row['zone_presence'].items():
            for p in places:
                c = byname.get(name)
                if c:
                    z[p['side'] + '/' + p['zone']].append((p['slot'], nm(c['card_id']), c['hp'], c['max_hp'], c['attack_total'], c['remaining_wait']))
        line = {k: [f"{n}:{hp}/{mx}/a{at}" + (f'/w{w_}' if 'hand' in k or 'wait' in k or 'ready' in k else '') for _, n, hp, mx, at, w_ in sorted(v)] for k, v in sorted(z.items()) if 'grave' not in k.lower() and 'deck' not in k.lower()}
        print('R', ui, {k: v['hp'] for k, v in row['walls'].items()}, json.dumps(line, ensure_ascii=False))
    # zone changes for key events
    for e in st['events']:
        if e['kind'] == 'zone_change':
            b, a = e.get('before') or [], e.get('after') or []
            bz = b[0]['zone'] if b else None
            az = a[0]['zone'] if a else None
            if bz != az:
                c = st['registry'].get(e['instance'], {}).get('last') or {}
                seen.setdefault(e['instance'], []).append((e.get('UI_round'), bz, az))
    for name, path in seen.items():
        c = st['registry'][name].get('last') or {}
        print('Z', nm(c.get('card_id', 0)), (st['registry'][name].get('origin_side')), path[:12])
    # damage to primary by source skill and round
    entries = [e for e in st['events'] if e['kind'] == 'api_entry']
    m = measure(st, req['scoring_assumption'])
    ent = {e['id']: e for e in entries}
    pairs = m['API_pairs']
    print('pair keys', list(pairs[0].keys())[:26])
    by = collections.Counter(); buck = collections.Counter(); hits = collections.Counter()
    against = collections.Counter(); lost = collections.defaultdict(collections.Counter)
    for p in pairs:
        e = ent[p['api_entry_id']]
        c = e.get('caller_resolution') or {}
        val = p.get('settled_candidate_debit') if 'settled_candidate_debit' in p else None
        val = val if val is not None else p.get('bounded_transaction_net_debit_not_gross') or 0
        owner = (c.get('owner') or {}).get('card_id') if isinstance(c.get('owner'), dict) else None
        sid = c.get('skill_id')
        sname = (SK[str(sid)].get('Name') or ('P' + str(SK[str(sid)].get('Prototype')))) if str(sid) in SK else (c.get('method') or '?')
        key = (nm(owner) if owner else '?', sname)
        if p['target_role'] == 'primary':
            by[key] += val; hits[key] += 1
            buck[p['UI_round'] // 5 * 5] += val
        else:
            tid = (e['target_before'] or {}).get('card_id')
            lost[nm(tid) if tid else p['target_role']][key] += val
    print('PRIMARY by source'); [print('  ', k, v, 'hits', hits[k]) for k, v in by.most_common(16)]
    print('PRIMARY by 5-round', sorted(buck.items()))
    for t, c in sorted(lost.items(), key=lambda kv: -sum(kv[1].values()))[:9]:
        print('TAKEN', t, sum(c.values()), c.most_common(4))

if __name__ == '__main__':
    main()
