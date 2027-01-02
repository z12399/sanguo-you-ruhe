"""新的一輪拿哪份「找隊的起點」比較快找到好隊（2027-01-02）：同一批隨機的牌、同一組敵陣，各用舊的和併進這週好隊的起點，打一樣多的場數，最後換沒用過的亂數比。
牌是照遊戲規則隨機走一輪抽出來的（thintest.draft），不是這週的牌，所以不會因為「剛好就是這週的隊」而佔便宜。
用法：python -X utf8 kbtest.py <舊 kb.json> <新 kb.json> <種子> <幾副牌> [搜尋幾輪]。用真的手機。"""
import collections, json, math, os, pathlib, random, sys, time
os.environ.setdefault('SG_WORK', 'E:/sanguo-you-ruhe/outputs/phone-native/dungeon-table'); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import rogsim as R, job, kb, know, picks, thintest as T
a, b, seed, n = *sys.argv[1:3], int(sys.argv[3]), int(sys.argv[4]); rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 2; AT = (45, 75, 110, 140, 175, 215, 260, 310, 360); job.TL.bg = True; t0 = time.time(); use = know.use; W = []
for q in range(n):
    H = T.draft(seed + q, lambda c, s: T.thin(s) if c in T.LATE else 0., ins=True, at=AT)[1]; W += [(X, l, H[X]) for X in AT for l in random.Random(seed + q + X).sample(R.level_ids(X), 2)]
res = []
for f in (a, b):
    kb.KB = kb.read(pathlib.Path(f)); kb.MINE = {}; K = know.Know(); K.T.clear(); K.eff.clear(); K.save = lambda *x, **k: None; random.seed(1)
    U = [collections.Counter({c: .05 + T.v(c, X) for c in o}) for X, l, o in W]; S = [kb.seeds(o, l, X, u, rng=random.Random(5)) for (X, l, o), u in zip(W, U)]
    O = K.sweep([(o, (l, X), [(K.fit(t, X), s) for t, s in z]) for (X, l, o), z in zip(W, S)], rounds, 36, 60, 'kt', C=None); res.append([K.top((l, X), o, 2) for X, l, o in W]); print('%4.0f 秒' % (time.time() - t0), f.split('/')[-1], '找完，平均起點 %.0f 隊' % (sum(map(len, S)) / len(S)), flush=True)
J = list(dict.fromkeys(((l, X), r[1], r[2]) for L in res for (X, l, o), v in zip(W, L) for r in v)); K.T.clear(); z = {}
for i in range(0, len(J), 40): z.update(zip(J[i:i + 40], (w for w, _ in K.rate(J[i:i + 40], 400, 2877, 'kt', keep=False))))
val = [[max((z[((l, X), r[1], r[2])] for r in v), default=0) for (X, l, o), v in zip(W, L)] for L in res]; d = [use(x) - use(y) for x, y in zip(*val)]; m = sum(d) / len(d)
for X in AT: k = [i for i, w in enumerate(W) if w[0] == X]; print('第 %3d 關：舊 %.1f%%　新 %.1f%%　每次少用 %+.3f' % (X, 100 * sum(val[0][i] for i in k) / len(k), 100 * sum(val[1][i] for i in k) / len(k), sum(d[i] for i in k) / len(k)))
print('合計 %d 組：舊 %.1f%%　新 %.1f%%　每次少用 %+.4f±%.4f；%.0f 秒' % (len(d), 100 * sum(val[0]) / len(d), 100 * sum(val[1]) / len(d), m, (sum((x - m) ** 2 for x in d) / len(d) / len(d)) ** .5, time.time() - t0))
with open(os.environ['SG_WORK'] + '/kbtest.jsonl', 'a', encoding='utf-8') as f: f.write(json.dumps(dict(seed=seed, n=n, rounds=rounds, X=[w[0] for w in W], l=[w[1] for w in W], old=val[0], new=val[1])) + '\n')
