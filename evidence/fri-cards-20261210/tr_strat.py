"""tr.py＋兵法覆寫：python tr_strat.py <sid> <gate> <scenario> <seed> <genes...>（10/31 設定）"""
import sys, importlib.util
sid, gate = int(sys.argv[1]), int(sys.argv[2]); del sys.argv[1:3]
spec = importlib.util.spec_from_file_location('tr', 'handoff/gpt-20261103/tools/tr.py')
tr = importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
_c = tr.compose_case
def compose(*a, **k):
    req = _c(*a, **k); p = req['native_replay_json']['playerinfodown']
    p['strategy'] = dict(p['strategy'], id=sid, level=60); p['strategystartturn'] = gate
    return req
tr.compose_case = compose
tr.main()
