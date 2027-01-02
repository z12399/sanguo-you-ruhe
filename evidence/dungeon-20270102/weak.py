"""看目前這副牌在助手隊庫裡對各敵陣的最好勝率：python weak.py [評估關數…，預設 225 260 295]"""
import json, os, sys
OLD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dungeon-20261225'); sys.path.insert(0, OLD); os.chdir(OLD)
import rogsim as R
W = 'E:/sanguo-you-ruhe/outputs/phone-native/'; own = dict(map(tuple, json.load(open(W + 'rog-0102/plan/run.json', encoding='utf-8'))['owned'])); T = json.load(open(W + 'dungeon/know.json', encoding='utf-8'))['T']
for A in map(int, sys.argv[1:] or (225, 260, 295)):
    b = []
    for k, v in T.items():
        l, t = map(int, k.split(','))
        if t == A: b.append((*max(((q[2] / q[3], sum(1 for z in v if all(own.get(c) == i for c, i in z[0]))) for q in v if q[3] >= 40 and all(own.get(c) == i for c, i in q[0])), default=(0, 0)), R.ROG[l].get('name')))
    b.sort(); print('第 %d 關 %d 組平均 %.1f%%，最弱：' % (A, len(b), 100 * sum(x[0] for x in b) / max(1, len(b))), ' '.join('%s%.0f' % (n, 100 * p) for p, _, n in b[:14]))
