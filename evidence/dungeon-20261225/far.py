"""目前最好的隊拿到更後面的關數重打（不另外搜尋，所以是下限）。用法：python far.py 150 170 190 210"""
import sys, collections
import rogsim as R, brain as B, draft, libd
own = [tuple(x) for x in B.load()['owned']]; enc = {n: R.deck([(n, i)])[0] for n, i in own}; TS = [int(x) for x in sys.argv[1:]]; J = []
for l in R.level_ids(150):
    L = [(r[0], r[1]) for r in draft.own_rows(own, l, 8)] + [(r[0], r[1]) for r in libd.rows(l) if all(n in enc for n in r[0])][:3]
    for t, sid in dict.fromkeys((tuple(t), s) for t, s in L):
        for T in TS:
            t2 = list(t)
            while R.cost(tuple(enc[n] for n in t2)) > R.cap(T): t2.pop()
            J.append((tuple(enc[n] for n in t2), sid, 0, T, l))
J = list(dict.fromkeys(J)); w = R.run(J, 60, seed0=8800, tag='far'); by = collections.defaultdict(list)
for j, r in zip(J, w): by[(j[4], j[3])].append((r['win'], j))
K = [j for v in by.values() for _, j in sorted(v, key=lambda z: -z[0])[:3]]; w = R.run(K, 200, seed0=9900, tag='far'); best = {}
for j, r in zip(K, w): best[(j[4], j[3])] = max(best.get((j[4], j[3]), 0), r['win'] / 200)
for l in sorted(R.level_ids(150), key=lambda l: best[(l, TS[-1])]): print('%d %-4s' % (l, R.ROG[l].get('name')), ' '.join('%d關 %3.0f%%' % (T, 100 * best[(l, T)]) for T in TS))
print('平均', ' '.join('%d關 %.1f%%' % (T, 100 * sum(best[(l, T)] for l in R.level_ids(150)) / 25) for T in TS))
