import os, sys, json, collections, tempfile
sys.path.insert(0, 'handoff/gpt-20261103/tools'); sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
import tl
from pathlib import Path
scenario, seed, genes = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
out = Path('outputs/mech-sk-' + next(tempfile._get_candidate_names())); out.mkdir()
plan, auth = tl.seal_plan(scenario, out, tl.library_path(None))
w = tl.Worker(str(plan), str(auth))
req = tl.compose_case(scenario, genes, seed, 8)
p = req['native_replay_json']['playerinfodown']
if os.environ.get('SID'): p['strategy'] = dict(p['strategy'], id=int(os.environ['SID']), level=60)
if os.environ.get('GATE'): p['strategystartturn'] = int(os.environ['GATE'])
r = w.run(req); st = w.observer.state
print('RESULT', r['primary_known'], r['ui_round'])
ev = [e for e in st['events'] if e['kind'] == 'skill_entry']
#print('sample', json.dumps(ev[0], ensure_ascii=False)[:600])
cnt = collections.Counter()
for e in ev:
    sk = e.get('skill') or {}
    sid = sk.get('skill_id'); own = sk.get('owner') or {}
    oid = own.get('card_id'); side = own.get('owner_side')
    nm = (tl.SK[str(sid)].get('Name') if str(sid) in tl.SK else None) or ('P%s' % sk.get('prototype'))
    cnt[(side, tl.nm(oid) if oid else '?', nm, e['method'].split('::')[0])] += 1
for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:60]: print(k, v)
