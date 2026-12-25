"""我方兵法首次施放回合（0＝智能，3～6＝指定）換成別的會不會更好：用陣容庫的隊直接比。"""
import json, sys, rogsim as R, brain as B, libd
T = int(sys.argv[1]); d = B.load(); have = dict(d['owned']); J, own = [], []
for l in R.level_ids(T):
    for q, r in enumerate([x for x in libd.rows(l) if all(n in have for n in x[0])][:4]):
        dk = R.deck([(n, have[n]) for n in r[0]])
        while R.cost(dk) > R.cap(T): dk = dk[:-1]
        for g in (0, 3, 4, 5, 6): J.append((dk, r[1], g, T, l)); own.append((l, q, g, r[1]))
res = R.run(J, 300, seed0=5, tag='gate'); P = {k: x['win'] / x['n'] for k, x in zip(own, res)}
for l in R.level_ids(T):
    print(l, R.ROG[l].get('name'), '  '.join('%d:%s' % (s, '/'.join('%.0f' % (100 * P[(l, q, g, s)]) for g in (0, 3, 4, 5, 6))) for a, q, g0, s in own if a == l and g0 == 0))
