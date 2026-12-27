"""測試用：把測試版直接跳到第 N 關，持牌照遊戲的規則隨機走出來。用法：python jump.py <埠> <關數> [隨機種子]"""
import random, sys
from selfplay import call, wait
sys.path.insert(0, 'engine')
import table
X = int(sys.argv[2]); V = table.value(table.load()); v = V[min(V, key=lambda x: abs(x - X))]; own = table.future(random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1), X - 1, v); s = call('state')
if s['job'] and s['job']['state'] == 'run': call('do', dict(act='stop')); wait()
s = call('do', dict(act='edit', stage=X, owned=[[c, i] for c, i in own.items()], left=dict(reset=10, refresh=10))); print('跳到第', s['stage'], '關', s['phase'], len(s['owned']), '張卡')
