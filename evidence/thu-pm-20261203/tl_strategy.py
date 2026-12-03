import os, sys
sys.path.insert(0, 'handoff/gpt-20261103/tools'); sys.path.insert(0, 'src')
import tl
orig = tl.compose_case
def cc(*a, **k):
    r = orig(*a, **k)
    p = r['native_replay_json']['playerinfodown']
    if os.environ.get('SID'): p['strategy'] = dict(p['strategy'], id=int(os.environ['SID']), level=60)
    if os.environ.get('GATE'): p['strategystartturn'] = int(os.environ['GATE'])
    return r
tl.compose_case = cc
tl.main()
