"""印出陣容庫目前每組敵陣的最佳勝率。用法：python libshow.py [關數...]"""
import sys, time
import rogsim as R, libd, brain as B
have = dict(B.load()['owned'])
for T in ([int(x) for x in sys.argv[1:]] or [66]):
    v = []
    for l in R.level_ids(T):
        r = [x for x in libd.rows(l) if all(n in have for n in x[0])]
        v.append((max((x[2] for x in r), default=0), R.ROG[l].get('name'), r[0][3] if r else 0))
    print('第%d關 平均 %.1f%%：' % (T, 100 * sum(x[0] for x in v) / len(v)), ' '.join('%s%.0f' % (n, 100 * p) for p, n, t in sorted(v)))
