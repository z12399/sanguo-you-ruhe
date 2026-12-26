"""現有的牌在第 201～300 關（含之後）對每組敵陣的勝率，列出最弱的幾組和每關平均要用掉幾次。用法：SG_NICE=5 python weak.py [關數,關數…]"""
import sys, time
import rogsim as R, draft, brain as B
own = [tuple(x) for x in B.load()['owned']]; Ts = list(map(int, sys.argv[1].split(','))) if len(sys.argv) > 1 else [201, 225, 250, 275, 300]
for T in Ts:
    p = draft.bases(own, 'wk', {l: T for l in R.level_ids(T)}, 6, 200); v = list(p.values())
    print(time.strftime('%H:%M:%S'), '第%d關 平均 %.1f%%，每關約用 %.3f 次，最弱：' % (T, 100 * sum(v) / len(v), sum(min((1 - q) / max(q, .001), 1.2) for q in v) / len(v)) + ' '.join('%s%d:%.0f' % (R.ROG[l].get('name'), l, 100 * p[l]) for l in sorted(p, key=p.get)[:9]), flush=True)
