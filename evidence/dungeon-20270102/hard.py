"""只用現在手上的牌，替助手隊庫裡還弱的敵陣找隊（上一輪的爬坡搜尋 climb.py），找到的併進隊庫。
用法：python hard.py <評估關數> [每段秒數=8] [低於幾成才找=.9] [最多幾組=12] [只找這幾組，敵陣編號逗號分隔]　→ 寫到 plan/hard-<關數>.json（隨時可看，和之前找到的放在一起）；再用 seed.py 驗算、merge.py 併進助手（助手要先關）。
起點：助手隊庫裡這組敵陣的好隊、之前 hard.py 和 whatif.py 找到的隊、後段計畫裡現在湊得齊的隊。最花次數的先找。"""
import collections, json, os, random, sys, time
from pathlib import Path

import late                                                  # 換成這一輪的資料夾、溫度和電量的警戒
import rogsim as R, climb

A = int(sys.argv[1]); SECS = float(sys.argv[2]) if len(sys.argv) > 2 else 8; LOW = float(sys.argv[3]) if len(sys.argv) > 3 else .9; MOST = int(sys.argv[4]) if len(sys.argv) > 4 else 12
OUT = late.W / ('hard-%d.json' % A); KNOW = Path('E:/sanguo-you-ruhe/outputs/phone-native/dungeon/know.json'); t0 = time.time()
own = [tuple(x) for x in json.loads((late.W / 'run.json').read_text(encoding='utf-8'))['owned']]; O = dict(own); T = {tuple(map(int, k.split(','))): v for k, v in json.loads(KNOW.read_text(encoding='utf-8'))['T'].items()}
mine = lambda v: [(r[2] / r[3], r[0], r[1]) for r in v if r[3] >= 40 and all(O.get(c) == i for c, i in r[0])]
H = collections.defaultdict(list); [H[tuple(map(int, k.split(',')))].extend(v) for f in late.W.glob('hard-*.json') for k, v in json.loads(f.read_text(encoding='utf-8'))['T'].items()]
best = {l: max([p for p, *_ in mine(T.get((l, A), []) + H.get((l, A), []))] or [p * .9 for a in sorted({a for e, a in H if e == l}, key=lambda a: abs(a - A))[:1] for p, *_ in mine(H[(l, a)])] or [0]) for l in R.level_ids(A)}; ONLY = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else list(best); todo = sorted((l for l in best if best[l] < LOW and l in ONLY), key=lambda l: best[l])[:MOST]
d = json.loads((late.W / 'plan.json').read_text(encoding='utf-8')); S = collections.defaultdict(list)
for k in ('top', 'toph'): [S[int(l) % 1000].append((tuple(x[1]), x[2])) for l, v in d.get(k, {}).items() for x in v if all(c in O for c in x[1])]
for l, v in d['sh'].items(): [S[int(l) % 1000].append((tuple(t), sid)) for t, sid in v if all(c in O for c in t)]
res = json.loads(OUT.read_text(encoding='utf-8'))['T'] if OUT.exists() else {}
print('第 %d 關還弱的 %d 組：' % (A, len(todo)), ' '.join('%s%.0f' % (R.ROG[l].get('name'), 100 * best[l]) for l in todo), flush=True)
fits = lambda t, s: sum(R.cost(R.deck([(c, O[c])])) for c in t) <= R.cap(s)
for l in todo:
    z = sorted((x for D in (T, H) for (e, a), v in D.items() if e == l and abs(a - A) <= 40 for x in mine(v)), key=lambda x: -x[0])[:16]; extra = list(dict.fromkeys([(tuple(c for c, _ in t), s) for _, t, s in z] + S[l][:20])); extra = [x for x in extra if fits(x[0], A)]
    try: r = climb.climb(own, l, SECS, tag='hd', say=lambda *a, **k: None, steps=[A - 35, A - 18, A], extra=extra)
    except Exception as e: print('  %s 出錯：%r' % (R.ROG[l].get('name'), e), flush=True); continue
    X = list(dict.fromkeys((tuple(map(tuple, t)), s) for _, _, t, s in r)); w = R.run([(R.deck(t), s, 0, A, l) for t, s in X], 400, seed0=random.randrange(10 ** 6), tag='hd') if X else []
    g = sorted(((q['win'] / q['n'], t, s, q['win'], q['n']) for q, (t, s) in zip(w, X)), key=lambda x: -x[0]); res['%d,%d' % (l, A)] = [[[list(y) for y in t], s, k, n] for p, t, s, k, n in g if k] + [x for x in res.get('%d,%d' % (l, A), []) if (x[0], x[1]) not in [([list(y) for y in t], s) for _, t, s, *_ in g]][:6]; OUT.write_text(json.dumps(dict(T=res), ensure_ascii=False), encoding='utf-8')
    print('%s %s 原本 %.0f%% → %.0f%%（爬坡 %s）%s｜兵法%d %.0f 秒' % (time.strftime('%H:%M:%S'), R.ROG[l].get('name'), 100 * best[l], 100 * max([best[l]] + [x[0] for x in g]), ' '.join('%d:%.0f' % (x[0], 100 * x[1]) for x in r), '、'.join('%s%s' % (c, '[%s]' % i if i else '') for c, i in g[0][1]) if g else '', g[0][2] if g else 0, time.time() - t0), flush=True)
