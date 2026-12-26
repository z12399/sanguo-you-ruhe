"""指定幾張機制上看好的卡，塞進某組敵陣目前最好的幾隊：每個位置、每種順序、幾種兵法都試，看有沒有直接搜尋漏掉的打法。
用法：python swapin.py <關數> <敵陣> <卡,卡> [兵法,兵法] [起始隊數]"""
import itertools, sys, time
import rogsim as R, draft, brain as B
T, l = int(sys.argv[1]), int(sys.argv[2]); X = sys.argv[3].split(','); own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); K = int(sys.argv[5]) if len(sys.argv) > 5 else 6
base = [(tuple(r[0]), r[1]) for r in draft.own_rows(own, l, K)]; S = list(map(int, sys.argv[4].split(','))) if len(sys.argv) > 4 else sorted({s for _, s in base}); t0 = time.time()
C = {(t, s) for t, s in base}
for t, _ in base:
    for x in X:
        for j in range(len(t)):
            u = [c for i, c in enumerate(t) if i != j and c != x]
            for q in range(len(u) + 1): C |= {(tuple(u[:q] + [x] + u[q:]), s) for s in S}
deck = lambda t: R.deck([(c, ins[c]) for c in t]); C = [c for c in C if R.cost(deck(c[0])) <= R.cap(T)]; n0 = len(C)
for q in (20, 80, 400, 2000):
    z = R.run([(deck(t), s, 0, T, l) for t, s in C], q, seed0=500 + q, tag='sw'); p = sorted(((o['win'] / o['n'], c, o) for c, o in zip(C, z)), key=lambda x: -x[0]); b = [x for x in p if x[1] in base]
    if q == 2000: break
    C = list(dict.fromkeys([x[1] for x in p[:{20: 240, 80: 50, 400: 10}[q]]] + [x[1] for x in b[:2]]))
print('%s%d 第%d關 %d 種，%.0f 秒' % (R.ROG[l].get('name'), l, T, n0, time.time() - t0))
for w, (t, s), o in p[:6] + b[:1]: print('  %.1f%% 兵法%d %s%s' % (100 * w, s, '、'.join(c + ('[%s]' % ins[c] if ins[c] else '') for c in t), '（原本）' if (t, s) in base else ''))
draft.save({l: [[[[c, ins[c]] for c in t], s, round(w, 3)] for w, (t, s), _ in p[:6]]}, {l: T}) if T >= 186 else None
