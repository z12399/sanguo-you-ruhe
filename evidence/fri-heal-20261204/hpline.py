import os, sys, json, tempfile, collections
sys.path.insert(0, 'handoff/gpt-20261103/tools'); sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
import tl
from pathlib import Path
scenario, seed, genes = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
out = Path('outputs/mech-hp-' + next(tempfile._get_candidate_names())); out.mkdir()
plan, auth = tl.seal_plan(scenario, out, tl.library_path(None))
w = tl.Worker(str(plan), str(auth))
req = tl.compose_case(scenario, genes, seed, 8)
p = req['native_replay_json']['playerinfodown']
if os.environ.get('SID'): p['strategy'] = dict(p['strategy'], id=int(os.environ['SID']), level=60)
if os.environ.get('GATE'): p['strategystartturn'] = int(os.environ['GATE'])
r = w.run(req); st = w.observer.state
print('RESULT', r['primary_known'], r['ui_round'])
hs=[e for e in st['events'] if e['kind']=='hp_store']
if os.environ.get('DUMP'): print(json.dumps(hs[0],ensure_ascii=False)[:1500]); print(json.dumps(hs[5],ensure_ascii=False)[:1500])
SKN=lambda i:(tl.SK[str(i)].get('Name') if str(i) in tl.SK else f'#{i}')
def who(inst): return inst
tgt={'guest-card-0001':'童淵','guest-card-0009':'孫堅'}
per=collections.defaultdict(lambda:collections.defaultdict(int)); last={}
for e in hs:
    t=tgt.get(e['target_instance'])
    if not t: continue
    d=e['hp_after']-e['hp_before']; cc=e.get('caller_context') or []
    sk=SKN(cc[0]['skill_id']) if cc else '普攻/無技能'
    per[(e['UI_round'],t)][('+' if d>0 else '-')+sk]+=d
    last[(e['UI_round'],t)]=e['hp_after']
mx={}
for e in hs:
    for c in (e.get('caller_context') or []):
        o=c.get('owner') or {}
        if o.get('instance')=='guest-card-0001': mx[e['UI_round']]=(o.get('max_hp'),o.get('attack_total'))
for k in sorted(per):
    if k[1]=='童淵': print(k[0],k[1],'end',last[k],'max/atk',mx.get(k[0]),dict(sorted(per[k].items(),key=lambda kv:kv[1])[:6]))
    else: print(k[0],k[1],'end',last[k],{a:b for a,b in per[k].items() if abs(b)>1000})
