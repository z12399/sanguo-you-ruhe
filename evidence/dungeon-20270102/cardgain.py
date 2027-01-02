"""還沒拿到的卡，現在拿來能少用幾次重置或刷新：把每張卡放進弱敵陣的好隊（每個位置都換一次），和原隊用同一批亂數比。選卡時直接查表，不用每次請助手試打一分多鐘。
用法：python cardgain.py [評估關數=345] [低於幾成的敵陣才算=.97]　→ plan/cardgain.json：{卡: 第 301～400 關一共少用幾次}"""
import collections, json, sys, time

import late                                                  # 換成這一輪的資料夾、溫度和電量的警戒
import rogsim as R, pick, pickcards as P, polish

A = int(sys.argv[1]) if len(sys.argv) > 1 else 345; LOW = float(sys.argv[2]) if len(sys.argv) > 2 else .97; t0 = time.time(); polish.TT = (A,); cap = R.cap(A)
O = dict(map(tuple, pick.read(late.W / 'run.json')['owned'])); NEW = [c for c in P.pool_names(A) if c not in O]; ids = R.level_ids(A); H = collections.defaultdict(dict); cst = lambda t: sum(R.cost(R.deck([x])) for x in t)
for D in [(pick.read(pick.KNOW) or {}).get('T', {})] + [json.loads(f.read_text(encoding='utf-8'))['T'] for f in late.W.glob('hard-*.json')]:
    for k, v in D.items():
        l, a = map(int, k.split(','))
        if l in ids and abs(a - A) <= 40:
            for r in v:
                t = tuple(c for c, _ in r[0])
                if r[3] >= 40 and all(c in O for c in t): H[l][(t, r[1])] = max(H[l].get((t, r[1]), 0), r[2] / r[3] - .002 * abs(a - A))
B, J = {}, {}
late.idle(); X = [(l, (tuple((c, O[c]) for c in t), s)) for l in ids for t, s in sorted(H[l], key=lambda x: -H[l][x])[:8]]; X = [x for x in X if cst(x[1][0]) <= cap]
z = R.run([(R.deck(t), s, 0, A, l) for l, (t, s) in X], 200, seed0=31, tag='cg'); by = collections.defaultdict(list); [by[l].append((r['win'] / r['n'], x)) for (l, x), r in zip(X, z)]
for l in ids: by[l].sort(key=lambda y: -y[0])
p0 = {l: by[l][0][0] if by[l] else 0. for l in ids}; weak = [l for l in ids if p0[l] < LOW and by[l]]
print('%s 第 %d 關平均 %.1f%%；弱的 %s' % (time.strftime('%H:%M:%S'), A, 100 * sum(p0.values()) / len(ids), ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * p0[l]) for l in weak)), flush=True)
J = list({(l, c, tuple(t[:i]) + ((c, ''),) + tuple(t[i + 1:]), s) for l in weak for _, (t, s) in by[l][:3] for c in NEW for i in range(len(t))} | {(l, c, tuple(t) + ((c, ''),), s) for l in weak for _, (t, s) in by[l][:3] for c in NEW if len(t) < 8}); J = [j for j in J if cst(j[2]) <= cap]; n0 = len(J)
for n, m, sd in ((10, 5, 41), (60, 2, 42), (300, 1, 43)):
    late.idle(); z = R.run([(R.deck(t), s, 0, A, l) for l, c, t, s in J], n, seed0=sd, tag='cg'); q = collections.defaultdict(list); [q[j[:2]].append((r['win'] / r['n'] + .01 * (r['left_down'] - r['left_up']) * (n < 100), j)) for j, r in zip(J, z)]; J = [j for v in q.values() for _, j in sorted(v, key=lambda y: -y[0])[:m]]
late.idle(); b = {l: r['win'] / r['n'] for l, r in zip(weak, R.run([(R.deck(by[l][0][1][0]), by[l][0][1][1], 0, A, l) for l in weak], 600, seed0=43, tag='cg'))}; G = {c: {} for c in NEW}
for (l, c), v in q.items():
    d = pick.use(b[l]) - pick.use(pick.shrink(v[0][0], b[l], 300))
    if d > 0: G[c][l] = d
out = {c: round(100 * sum(g.values()) / len(ids), 2) for c, g in G.items()}; f = late.W / 'cardgain.json'; f.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
for c in sorted(out, key=lambda c: -out[c])[:12]: print('  %s 少用 %.2f 次：%s' % (c, out[c], ' '.join('%s%+.2f' % (R.ROG[l].get('name'), v) for l, v in sorted(G[c].items(), key=lambda y: -y[1])[:5])))
print('試了 %d 種放法，%.0f 秒' % (n0, time.time() - t0), flush=True)
