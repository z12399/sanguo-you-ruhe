import os, sys, json, tempfile, collections
sys.path.insert(0, 'handoff/gpt-20261103/tools'); sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
import tl
from pathlib import Path
scenario, seed, genes = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
out = Path('outputs/mech-zn-' + next(tempfile._get_candidate_names())); out.mkdir()
plan, auth = tl.seal_plan(scenario, out, tl.library_path(None))
w = tl.Worker(str(plan), str(auth))
req = tl.compose_case(scenario, genes, seed, 8)
p = req['native_replay_json']['playerinfodown']
if os.environ.get('SID'): p['strategy'] = dict(p['strategy'], id=int(os.environ['SID']), level=60)
if os.environ.get('GATE'): p['strategystartturn'] = int(os.environ['GATE'])
r = w.run(req); st = w.observer.state
print('RESULT', r['primary_known'], r['ui_round'])
zs=[e for e in st['events'] if e['kind']=='zone_change']
print(json.dumps(zs[0],ensure_ascii=False)[:800])
for e in zs: print({k:e.get(k) for k in e if k not in('kind',)})
cnt=collections.Counter()
for e in st['events']:
    if e['kind']=='skill_entry':
        sk=e.get('skill') or {}; own=sk.get('owner') or {}
        nm=(tl.SK[str(sk.get('skill_id'))].get('Name') if str(sk.get('skill_id')) in tl.SK else None) or ('P%s'%sk.get('prototype'))
        cnt[(own.get('owner_side'), tl.nm(own.get('card_id')) if own.get('card_id') else '?', nm)]+=1
for k,v in sorted(cnt.items(),key=lambda kv:-kv[1]):
    if k[0]=='down' or v>3: print(k,v)
