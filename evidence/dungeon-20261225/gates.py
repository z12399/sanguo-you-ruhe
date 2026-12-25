"""兵法施放時機：各難隊目前最好的幾隊，比較「智能施放」(0) 和指定第 3～6 回合起施放。用法：python gates.py <每種場數>"""
import collections, sys
import rogsim as R, brain as B, draft
n = int(sys.argv[1]); own = [tuple(x) for x in B.load()['owned']]; enc = {c: R.deck([(c, i)])[0] for c, i in own}; J = []
for l in (310, 321, 309, 311, 320, 325, 323, 328, 317, 308):
    for r in sorted(draft.own_rows(own, l, 12), key=lambda r: -r[2])[:4]:
        for g in (0, 3, 4, 5, 6): J.append((tuple(enc[c] for c in r[0]), r[1], g, draft.TL(l), l))
D = collections.defaultdict(dict)
for j, r in zip(J, R.run(J, n, seed0=99, tag='gt')): D[(j[4], j[0], j[1])][j[2]] = r['win'] / r['n']
for (l, d, s), v in D.items(): print(l, R.ROG[l].get('name'), '兵法%d' % s, ' '.join('%s:%.0f' % ('智能' if g == 0 else '第%d' % g, 100 * p) for g, p in v.items()))
