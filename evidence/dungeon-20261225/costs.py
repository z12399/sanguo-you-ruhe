"""到第 END 關前，每組敵陣預計各用掉幾次重置或刷新（現有的牌），和目標隊湊齊後能少多少。用法：python costs.py [列幾組]"""
import sys
import rogsim as R, brain as B, draft, goals, libd
draft.SOFT = 0
d = B.load(); own = [tuple(x) for x in d['owned']]; st = libd.stage_now(d); wt = draft.weights(st); p = draft.bases(own, tag='cst'); G = {t['l']: t for t in goals.teams()}
rows = sorted(((wt[l] * draft.use(p[l]), l) for l in wt if l in p), reverse=True); print('從第 %d 關到第 %d 關共 %.1f 次' % (st, draft.END, sum(x for x, _ in rows)))
for u, l in rows[:int(sys.argv[1]) if len(sys.argv) > 1 else 24]:
    t = G.get(l); print('%s%d 第%d關 現在 %.0f%%｜會遇到 %.1f 次、用掉 %.2f 次%s' % (R.ROG[l].get('name'), l, draft.TL(l), 100 * p[l], wt[l], u, '｜湊齊 %.0f%% 可少 %.2f 次' % (100 * t['p'], wt[l] * (draft.use(p[l]) - draft.use(t['p']))) if t else ''))
