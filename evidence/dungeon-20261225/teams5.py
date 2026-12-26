"""把全局計畫裡指定敵陣的隊伍寫成 trace_team.py 能吃的文字。用法：python teams5.py <敵陣,敵陣> → 每行「敵陣 兵法 隊伍」"""
import json, sys
import brain as B, rogsim as R
d = json.load(open(R.WORK / 'plan.json', encoding='utf-8')); fin = dict(tuple(x) for x in B.load()['owned']); fin.update(d['a'])
for l in sys.argv[1].split(','):
    p, t, s = d['p'][l][:3]; print(l, s, '、'.join('%s[%s]' % (n, fin[n]) if fin.get(n) else n for n in t))
