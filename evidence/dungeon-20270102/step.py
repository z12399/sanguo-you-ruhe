"""只用現在手上的牌（銘文照現在裝的），把弱敵陣的好隊一步一步往上改：每一種單步改動（換位置、插隊、換任何一張卡、多帶或少帶一張、換兵法）全部試過，
取最好的再從那裡走下一步，直到沒有進步（上一輪 polish.py 的 climb1，只是不開換銘文）。比 hard.py 的隨機抽樣省場次，單一但關鍵的改動不會漏掉。
用法：python step.py <評估關數> [低於幾成才找=.95] [每組從幾隊出發=2] [只找這幾組，敵陣編號逗號分隔]　→ 找到的放進 plan/hard-<關數>.json；再用 seed.py 驗算、merge.py 併進助手。"""
import collections, json, sys, time
from pathlib import Path

import late                                                  # 換成這一輪的資料夾、溫度和電量的警戒
import rogsim as R, polish, pick

A = int(sys.argv[1]); LOW = float(sys.argv[2]) if len(sys.argv) > 2 else .95; NT = int(sys.argv[3]) if len(sys.argv) > 3 else 2; ONLY = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else R.level_ids(A); OUT = late.W / ('hard-%d.json' % A); t0 = time.time(); polish.TT = (A,)
O = dict(map(tuple, pick.read(late.W / 'run.json')['owned'])); load = lambda f: json.loads(f.read_text(encoding='utf-8'))['T'] if f.exists() else {}; H = collections.defaultdict(dict); cap = R.cap(A); c1 = {n: R.cost(R.deck([(n, i)])) for n, i in O.items()}
for D in [(pick.read(pick.KNOW) or {}).get('T', {})] + [load(f) for f in late.W.glob('hard-*.json')]:
    for k, v in D.items():
        l, a = map(int, k.split(','))
        if l in ONLY and abs(a - A) <= 40:
            for r in v:
                t = tuple(c for c, _ in r[0])
                if r[3] >= 40 and all(c in O for c in t) and sum(c1[c] for c in t) <= cap: H[l][(t, r[1])] = max(H[l].get((t, r[1]), 0), r[2] / r[3] - .002 * abs(a - A))
d = pick.read(late.W / 'plan.json')
for k in ('top', 'toph'): [H[int(l) % 1000].setdefault((tuple(x[1]), x[2]), .5) for l, v in d.get(k, {}).items() for x in v if int(l) % 1000 in ONLY and all(c in O for c in x[1]) and sum(c1[c] for c in x[1]) <= cap]
for l, v in d['sh'].items(): [H[int(l) % 1000].setdefault((tuple(t), s), .4) for t, s in v if int(l) % 1000 in ONLY and all(c in O for c in t) and sum(c1[c] for c in t) <= cap]
S = {}
for l in ONLY:                                               # 先用現在的銘文重打，挑出發的隊：第二隊要和第一隊差兩張以上
    X = [((tuple((c, O[c]) for c in t), s)) for t, s in sorted(H[l], key=lambda x: -H[l][x])[:60]]
    if not X: continue
    for q, m in ((20, 12), (200, 12)): late.idle(); z = polish.rate(X, l, q, 11 + q); X = [x for _, x in sorted(zip(z, X), key=lambda y: -(y[0][0] + .01 * y[0][1]))[:m]]; z = sorted(z, reverse=True)
    S[l] = [(z[0][0], X[0])] + [(0, x) for x in X[1:] if len({c for c, _ in x[0]} - {c for c, _ in X[0][0]}) >= 2][:NT - 1]
todo = sorted((l for l in S if S[l][0][0] < LOW), key=lambda l: S[l][0][0]); print('%s 第 %d 關：%s（%.0f 秒）' % (time.strftime('%H:%M:%S'), A, ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * S[l][0][0]) for l in todo), time.time() - t0), flush=True)
for l in todo:
    g = []
    for _, (t, s) in S[l]:
        late.idle(); p, u, s2, k = polish.climb1(t, s, l, O, {}); g.append((p, u, s2, k))
        if p >= .97: break
    g.sort(key=lambda x: -x[0]); res = load(OUT); k = '%d,%d' % (l, A); new = [[[list(y) for y in u], s2, round(1200 * p), 1200] for p, u, s2, _ in g if p > 0]; res[k] = new + [x for x in res.get(k, []) if (x[0], x[1]) not in [(y[0], y[1]) for y in new]][:6]; OUT.write_text(json.dumps(dict(T=res), ensure_ascii=False), encoding='utf-8')
    print('%s %s %.0f%% → %.0f%%（%s 步）%s｜兵法%d　%.0f 秒' % (time.strftime('%H:%M:%S'), R.ROG[l].get('name'), 100 * S[l][0][0], 100 * g[0][0], '、'.join(str(x[3]) for x in g), '、'.join(c + ('[%s]' % i if i else '') for c, i in g[0][1]), g[0][2], time.time() - t0), flush=True)
